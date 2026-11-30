"""Lossless compressed blocks with indexed descriptors; never extract the ZIP."""
from collections import OrderedDict
from contextlib import closing
from dataclasses import asdict, dataclass
import hashlib
import json
import os
from pathlib import Path
import shutil
import sqlite3
import tempfile
import time
import zlib

from .catalog import cache_path, write_json_atomic
from .contextual_contracts import integer, clock_seconds, ticks
from .pose_io import pose_stream
from .quality import fingerprint, _strict_json
from .replay_index import TrackingAccess, _connect, file_stamp, period_key
from .tracking_quality import peak_memory

VERSION = 1


@dataclass(frozen=True)
class CacheConfig:
    block_frames: int = 25
    block_bytes: int = 4*1024**2
    max_line_bytes: int = 4*1024**2
    max_records: int = 1_000_000
    max_uncompressed_bytes: int = 8*1024**3
    max_sequence_records: int = 1501
    memory_blocks: int = 8
    compression: int = 6

    def __post_init__(self):
        if any(type(v) is not int or v < 1 for v in asdict(self).values()):
            raise ValueError('Cache limits must be positive integers')
        if self.compression > 9 or self.max_line_bytes > self.block_bytes:
            raise ValueError('Invalid compression or block/line limit')


def identity(mid, source, config):
    return dict(version=VERSION, match_id=str(mid), sha256=source['sha256'],
        size_bytes=source['size_bytes'], revision=source.get('revision'),
        manifest_revision=source.get('manifest_revision'), configuration=asdict(config))


def cache_folder(mid, source, root, config=None):
    value = identity(mid, source, config or CacheConfig())
    key = hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()
    return cache_path('derived/pose-replay/'+key, root)


def ensure_cache(path, mid, source, root, config=None, *, member=None, progress=None, cancel=None):
    """Explicit source verification + reuse or atomic build. Crash recovery restarts.

    SQLite's OS lock prevents simultaneous writers and is released on process death.
    Incomplete temporary files never qualify as a usable cache.
    """
    config = config or CacheConfig(); path = Path(path)
    folder = cache_folder(mid, source, root, config); folder.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter(); before = file_stamp(path)
    if fingerprint(path)['sha256'] != source['sha256'] or before[0] != source['size_bytes']:
        raise ValueError('Body Pose source integrity mismatch; original preserved')
    try:
        access = PoseAccess(path, folder/'frames.sqlite', source, mid, config)
        return access, dict(reused=True, seconds=time.perf_counter()-started,
                            cache_bytes=access.database.stat().st_size)
    except (OSError, ValueError, sqlite3.Error, KeyError, TypeError):
        pass
    with closing(sqlite3.connect(folder/'writer.sqlite', timeout=0)) as lock:
        try:
            lock.execute('BEGIN IMMEDIATE')
        except sqlite3.OperationalError as exc:
            raise ValueError('Another cache build owns this source; wait or cancel it') from exc
        cancel_path = folder/'cancel'; cancel_path.unlink(missing_ok=True)
        temporary = None
        def status(state, **details):
            message = dict(state=state, complete=state=='complete', pid=os.getpid(),
                           heartbeat=time.time(), seconds=time.perf_counter()-started, **details)
            write_json_atomic(folder/'status.json', message)
            if progress: progress(message)
        def cancelled():
            return cancel_path.exists() or (cancel is not None and cancel())
        try:
            # Conservative reserve for compressed data, indexes, journal and atomic publication.
            reserve = max(64*1024**2, source['size_bytes']*3)
            if shutil.disk_usage(folder).free < reserve:
                raise ValueError('Insufficient free space for cache and publication reserve')
            status('building', frames=0, joints=0, bytes_read=0)
            with tempfile.NamedTemporaryFile(dir=folder, suffix='.part', delete=False) as output:
                temporary = Path(output.name)
            count = joints = total = blanks = block_id = 0
            pending = []; pending_bytes = 0; digest = hashlib.sha256()
            with closing(sqlite3.connect(temporary)) as db:
                db.execute('PRAGMA journal_mode=DELETE')
                db.execute('CREATE TABLE metadata (value TEXT NOT NULL)')
                db.execute('CREATE TABLE blocks (id INTEGER PRIMARY KEY, raw_bytes INTEGER, sha256 TEXT, payload BLOB)')
                db.execute('''CREATE TABLE records (ordinal INTEGER PRIMARY KEY, block_id INTEGER,
                    offset INTEGER, length INTEGER, line_sha256 TEXT, period TEXT, frame INTEGER,
                    clock_us INTEGER, timestamp TEXT, valid INTEGER, players INTEGER, joints INTEGER,
                    player_ids TEXT)''')
                def flush():
                    nonlocal block_id, pending, pending_bytes
                    if not pending: return
                    raw = b''.join(pending)
                    db.execute('INSERT INTO blocks VALUES (?,?,?,?)',
                        (block_id, len(raw), hashlib.sha256(raw).hexdigest(), zlib.compress(raw, config.compression)))
                    block_id += 1; pending = []; pending_bytes = 0
                with pose_stream(path, member=member, max_uncompressed_bytes=config.max_uncompressed_bytes) as (stream, info):
                    while True:
                        if cancelled(): raise InterruptedError('Body Pose cache cancelled safely')
                        raw = stream.readline(config.max_line_bytes+1)
                        if not raw: break
                        total += len(raw); digest.update(raw)
                        if len(raw)>config.max_line_bytes or total>config.max_uncompressed_bytes:
                            raise ValueError('Body Pose uncompressed resource limit exceeded')
                        if not raw.strip(): blanks += 1; continue
                        if count >= config.max_records: raise ValueError('Body Pose record limit exceeded')
                        record = _strict_json(raw.decode('utf-8'))
                        if not isinstance(record, dict) or not isinstance(record.get('player_data'), list):
                            raise ValueError('Malformed Body Pose frame; no complete cache published')
                        if 'match_id' in record and str(record['match_id']) != str(mid):
                            raise ValueError('Body Pose match identity mismatch')
                        players = record['player_data']
                        if len(players)>256 or any(not isinstance(p,dict) for p in players):
                            raise ValueError('Invalid or excessive player observations')
                        if pending_bytes+len(raw)>config.block_bytes or len(pending)>=config.block_frames: flush()
                        n = sum(len(p['joints']) for p in players if isinstance(p.get('joints'),dict))
                        sec = clock_seconds(record.get('timestamp'))
                        db.execute('INSERT INTO records VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?)',
                            (count, block_id, pending_bytes, len(raw), hashlib.sha256(raw).hexdigest(),
                             period_key(record.get('period')), integer(record.get('frame')),
                             ticks(sec) if sec is not None else None, record.get('timestamp'), 1,
                             len(players), n, json.dumps([integer(p.get('player_id')) for p in players])))
                        pending.append(raw); pending_bytes += len(raw); count += 1; joints += n
                        if count % 500 == 0:
                            db.commit()
                            if shutil.disk_usage(folder).free < max(config.block_bytes*4, 16*1024**2):
                                raise ValueError('Free disk reserve exhausted during cache build')
                            status('building', frames=count, joints=joints, bytes_read=total)
                flush()
                if info is not None and total != info['uncompressed_bytes']:
                    raise ValueError('Incomplete ZIP member')
                expected_records=source.get('expected',{}).get('records')
                if expected_records is not None and count!=expected_records:
                    raise ValueError('Body Pose record count differs from the source reference')
                if cancelled(): raise InterruptedError('Body Pose cache cancelled safely')
                if file_stamp(path)!=before or fingerprint(path)['sha256']!=source['sha256']:
                    raise ValueError('Original changed while building cache')
                meta = dict(identity=identity(mid,source,config), complete=True, records=count,
                    joints=joints, blank_lines=blanks, uncompressed_bytes=total,
                    uncompressed_sha256=digest.hexdigest(), blocks=block_id, crc_status='PASS',
                    original_unchanged=True, build_seconds=time.perf_counter()-started)
                db.execute('INSERT INTO metadata VALUES (?)',(json.dumps(meta),))
                db.execute('CREATE INDEX frame_lookup ON records (period,frame)')
                db.execute('CREATE INDEX clock_lookup ON records (period,clock_us)')
                db.commit()
            with temporary.open('r+b') as output: output.flush(); os.fsync(output.fileno())
            database_hash = fingerprint(temporary)['sha256']
            temporary.replace(folder/'frames.sqlite'); temporary = None
            write_json_atomic(folder/'manifest.json',dict(meta, database_sha256=database_hash))
            status('complete', frames=count, joints=joints, bytes_read=total)
            access = PoseAccess(path,folder/'frames.sqlite',source,mid,config)
            return access, dict(reused=False, seconds=time.perf_counter()-started,
                                cache_bytes=access.database.stat().st_size,process_peak=peak_memory())
        except BaseException as exc:
            status('cancelled' if isinstance(exc,InterruptedError) else 'failed', error=str(exc))
            raise
        finally:
            if temporary is not None: temporary.unlink(missing_ok=True)


class PoseAccess(TrackingAccess):
    """Reuse bounded descriptor queries; payload reads use compressed blocks, never ZIP offsets."""
    def __init__(self, path, database, source, mid, config=None):
        self.source = Path(path); self.database = Path(database); self.mid = str(mid)
        self.block_config = config or CacheConfig()
        self.config = self.block_config; self.reads = 0; self.blocks = OrderedDict()
        manifest_path = self.database.parent/'manifest.json'
        if manifest_path.stat().st_size > 1024**2: raise ValueError('Cache manifest limit')
        meta = json.loads(manifest_path.read_text(encoding='utf-8'))
        if meta.get('complete') is not True or meta['identity'] != identity(mid,source,self.config):
            raise ValueError('Incomplete or stale cache')
        if fingerprint(self.database)['sha256'] != meta['database_sha256']:
            raise ValueError('Cache checksum failed')
        with closing(_connect(self.database)) as db:
            embedded = json.loads(db.execute('SELECT value FROM metadata').fetchone()[0])
            if any(meta.get(k)!=v for k,v in embedded.items()): raise ValueError('Cache metadata differs')
            if db.execute('SELECT count(*) FROM records').fetchone()[0]!=meta['records']:
                raise ValueError('Cache row count differs')
            if db.execute('PRAGMA quick_check').fetchone()[0]!='ok': raise ValueError('Cache integrity failed')
        self.meta = meta; self.stamp = file_stamp(self.source); self.database_stamp = file_stamp(self.database)
        if self.stamp[0] != source['size_bytes']: raise ValueError('Source size differs')

    def unchanged(self):
        super().unchanged()
        if file_stamp(self.database)!=self.database_stamp: raise ValueError('Body Pose cache changed; reopen it')

    def raw_bytes(self, descriptor):
        self.unchanged(); bid = descriptor['block_id']
        if bid not in self.blocks:
            with closing(_connect(self.database)) as db:
                row = db.execute('SELECT * FROM blocks WHERE id=?',(bid,)).fetchone()
            if row is None or not 0 < row['raw_bytes'] <= self.block_config.block_bytes:
                raise ValueError('Invalid compressed block bounds')
            decoder = zlib.decompressobj()
            data = decoder.decompress(row['payload'], row['raw_bytes']+1)
            if len(data)!=row['raw_bytes'] or not decoder.eof or decoder.unused_data or hashlib.sha256(data).hexdigest()!=row['sha256']:
                raise ValueError('Compressed block integrity failed')
            self.blocks[bid] = data; self.reads += 1
            if len(self.blocks)>self.block_config.memory_blocks: self.blocks.popitem(last=False)
        self.blocks.move_to_end(bid)
        raw = self.blocks[bid][descriptor['offset']:descriptor['offset']+descriptor['length']]
        if len(raw)!=descriptor['length'] or hashlib.sha256(raw).hexdigest()!=descriptor['line_sha256']:
            raise ValueError('Cached frame integrity failed')
        return raw

    def read(self, descriptor):
        record = _strict_json(self.raw_bytes(descriptor).decode('utf-8'))
        if integer(record.get('frame'))!=descriptor['frame'] or period_key(record.get('period'))!=descriptor['period']:
            raise ValueError('Cached frame identity differs')
        return dict(descriptor=descriptor,record=record)

    def phase(self, phase):
        if str(phase['match_id'])!=self.mid or not phase['interval_valid']:
            raise ValueError('Phase identity or interval invalid')
        # Integer ceil; never interchange the original 10 Hz and 25 Hz identifiers.
        return self.frames(phase['period'], (5*phase['frame_start']+1)//2, (5*phase['frame_end']+1)//2)

    def player_times(self, period, player_id, start, end):
        rows = self.times(period,start,end)
        return [r for r in rows if player_id in json.loads(r['player_ids'])]
