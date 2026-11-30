"""Persistent, read-only JSONL access. SQLite stores offsets, never player payloads."""
from contextlib import closing
from dataclasses import dataclass, asdict
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import tempfile
import time

from .catalog import cache_path, write_json_atomic
from .contextual_contracts import integer, number, clock_seconds, ticks, xy
from .quality import fingerprint, _strict_json

INDEX_VERSION = 1


@dataclass(frozen=True)
class IndexConfig:
    max_line_bytes: int = 1024 * 1024
    max_records: int = 1_000_000
    max_sequence_records: int = 6001

    def __post_init__(self):
        if any(type(v) is not int or v <= 0 for v in asdict(self).values()):
            raise ValueError('Index limits must be positive integers')


def period_key(value):
    p = integer(value)
    return str(p) if p in (1, 2, 3, 4, 5) else 'unassigned'


def file_stamp(path):
    s = path.stat()
    return s.st_size, s.st_mtime_ns, s.st_ctime_ns


def _connect(path):
    connection = sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True)
    connection.row_factory = sqlite3.Row
    return connection


def index_identity(mid, observed, config):
    return dict(version=INDEX_VERSION, match_id=str(mid), sha256=observed['sha256'],
                size_bytes=observed['size_bytes'], configuration=asdict(config))


def ensure_index(path, mid, observed, root, config=None, *, progress=None, cancel=None):
    """Explicit build/reuse. Caller verifies provenance; build verifies the streamed hash."""
    config = config or IndexConfig()
    identity = index_identity(mid, observed, config)
    key = hashlib.sha256(json.dumps(identity, sort_keys=True).encode()).hexdigest()
    folder = cache_path(f'derived/replay-index/{key}', root)
    destination, receipt_path = folder/'offsets.sqlite', folder/'manifest.json'
    started = time.perf_counter()
    if fingerprint(path)['sha256'] != observed['sha256']:
        raise ValueError('Source hash differs from expected index input')
    if destination.is_file() and receipt_path.is_file():
        try:
            index = TrackingAccess(path, destination, observed, mid, config)
            return index, dict(reused=True, seconds=time.perf_counter()-started,
                               index_bytes=destination.stat().st_size, identity=key)
        except (ValueError, OSError, sqlite3.Error, KeyError, TypeError):
            pass  # Only a derived index is rebuilt; never replace the source.
    folder.mkdir(parents=True, exist_ok=True)
    before = file_stamp(path)
    if before[0] != observed['size_bytes']:
        raise ValueError('Source size changed before indexing')
    with tempfile.NamedTemporaryFile(dir=folder, suffix='.part', delete=False) as f:
        temporary = Path(f.name)
    connection = None
    try:
        connection = sqlite3.connect(temporary)
        connection.execute('PRAGMA journal_mode=DELETE')
        connection.execute('PRAGMA synchronous=FULL')
        connection.execute('CREATE TABLE metadata (value TEXT NOT NULL)')
        connection.execute('''CREATE TABLE records (
            ordinal INTEGER PRIMARY KEY, offset INTEGER NOT NULL, length INTEGER NOT NULL,
            line_sha256 TEXT NOT NULL, period TEXT NOT NULL, frame INTEGER,
            clock_us INTEGER, timestamp TEXT, valid INTEGER NOT NULL,
            players INTEGER NOT NULL, ball INTEGER NOT NULL)''')
        digest = hashlib.sha256(); count = 0; blanks = 0
        with path.open('rb') as source:
            while True:
                if cancel and cancel():
                    raise InterruptedError('Index construction cancelled')
                offset = source.tell(); raw = source.readline(config.max_line_bytes+1)
                if not raw:
                    break
                if len(raw) > config.max_line_bytes:
                    raise ValueError('Tracking line limit exceeded')
                digest.update(raw)
                if not raw.strip():
                    blanks += 1
                    continue
                if count >= config.max_records:
                    raise ValueError('Tracking index record limit exceeded')
                valid = True
                try:
                    record = _strict_json(raw.decode('utf-8'))
                    valid = isinstance(record, dict) and isinstance(record.get('player_data'), list)
                    valid = valid and all(isinstance(p, dict) for p in record['player_data'])
                except (ValueError, UnicodeError, RecursionError):
                    valid = False
                if not valid:
                    record = {}
                if 'match_id' in record and str(record['match_id']) != str(mid):
                    raise ValueError('Tracking record match identity differs')
                sec = clock_seconds(record.get('timestamp'))
                frame = integer(record.get('frame'))
                connection.execute('INSERT INTO records VALUES (?,?,?,?,?,?,?,?,?,?,?)',
                    (count, offset, len(raw), hashlib.sha256(raw).hexdigest(),
                     period_key(record.get('period')), frame if frame is not None and frame >= 0 else None,
                     ticks(sec) if sec is not None else None, record.get('timestamp') if isinstance(record.get('timestamp'), str) else None,
                     int(valid), len(record.get('player_data', [])), int(xy(record.get('ball_data')) is not None)))
                count += 1
                if progress and count % 2000 == 0:
                    progress(source.tell(), before[0])
        if file_stamp(path) != before or digest.hexdigest() != observed['sha256']:
            raise ValueError('Tracking changed or streamed hash differs; index not published')
        connection.execute('CREATE INDEX period_frame ON records(period,frame)')
        connection.execute('CREATE INDEX period_time ON records(period,clock_us)')
        connection.execute('CREATE INDEX period_order ON records(period,ordinal)')
        meta = dict(identity=identity, complete=True, records=count, blank_lines=blanks)
        connection.execute('INSERT INTO metadata VALUES (?)', (json.dumps(meta, sort_keys=True),))
        connection.commit(); connection.close(); connection = None
        with temporary.open('r+b') as f:
            os.fsync(f.fileno())
        # Replace derived data atomically; the source is never a destination.
        os.replace(temporary, destination)
        write_json_atomic(receipt_path, dict(meta, index_sha256=fingerprint(destination)['sha256']))
        index = TrackingAccess(path, destination, observed, mid, config)
        return index, dict(reused=False, seconds=time.perf_counter()-started,
                           index_bytes=destination.stat().st_size, identity=key)
    finally:
        if connection is not None:
            connection.close()
        temporary.unlink(missing_ok=True)
        Path(str(temporary)+'-journal').unlink(missing_ok=True)


class TrackingAccess:
    """Connections are short-lived and read-only, safe across Streamlit rerun threads."""
    def __init__(self, source, database, observed, mid, config=None):
        self.source, self.database = Path(source), Path(database)
        self.observed, self.mid = observed, str(mid)
        self.config = config or IndexConfig()
        receipt = json.loads((self.database.parent/'manifest.json').read_text(encoding='utf-8'))
        expected = index_identity(mid, observed, self.config)
        if receipt.get('identity') != expected or receipt.get('complete') is not True:
            raise ValueError('Incomplete or incompatible replay index')
        if fingerprint(self.database)['sha256'] != receipt.get('index_sha256'):
            raise ValueError('Replay index checksum differs')
        with closing(_connect(self.database)) as db:
            meta = json.loads(db.execute('SELECT value FROM metadata').fetchone()[0])
            count = db.execute('SELECT count(*) FROM records').fetchone()[0]
            if meta != {k:v for k,v in receipt.items() if k != 'index_sha256'} or count != meta['records']:
                raise ValueError('Replay index completion metadata differs')
            if db.execute('PRAGMA quick_check').fetchone()[0] != 'ok':
                raise ValueError('SQLite index integrity failed')
        self.stamp = file_stamp(self.source)
        if self.stamp[0] != observed['size_bytes']:
            raise ValueError('Source no longer matches index')
        self.meta = meta
        self.reads = 0

    def unchanged(self):
        if file_stamp(self.source) != self.stamp:
            raise ValueError('Source changed; reopen and verify replay before continuing')

    def query(self, where, params=(), *, limit=None):
        self.unchanged()
        cap = self.config.max_sequence_records if limit is None else limit
        if cap > self.config.max_sequence_records or cap < 1:
            raise ValueError('Sequence limit exceeds configured bound')
        with closing(_connect(self.database)) as db:
            rows = [dict(r) for r in db.execute('SELECT * FROM records WHERE '+where+' ORDER BY ordinal LIMIT ?', (*params,cap+1))]
        if len(rows) > cap:
            raise ValueError('Selected sequence exceeds record limit; narrow the interval')
        return rows

    def periods(self):
        self.unchanged()
        with closing(_connect(self.database)) as db:
            return [dict(r) for r in db.execute('''SELECT period, count(*) AS records,
                min(frame) AS first_frame,max(frame) AS last_frame,min(clock_us) AS first_us,
                max(clock_us) AS last_us,min(ordinal) AS first_ordinal,max(ordinal) AS last_ordinal
                FROM records GROUP BY period ORDER BY min(ordinal)''')]

    def frame_rows(self, period, frame):
        return self.query('period=? AND frame=?', (period_key(period),frame))

    def frame(self, period, frame):
        rows = self.frame_rows(period, frame)
        if len(rows) > 1:
            raise ValueError('Ambiguous frame identity; select an original record ordinal')
        return self.read(rows[0]) if rows else None

    def frames(self, period, start, end):
        if start > end:
            raise ValueError('Reversed frame interval')
        return self.query('period=? AND frame>=? AND frame<?', (period_key(period),start,end))

    def times(self, period, start_seconds, end_seconds):
        if (period_key(period) == 'unassigned' or number(start_seconds) is None or
            number(end_seconds) is None or start_seconds > end_seconds):
            raise ValueError('Time intervals require a known period and ordered bounds')
        return self.query('period=? AND clock_us>=? AND clock_us<?',
                          (period_key(period),ticks(start_seconds),ticks(end_seconds)))

    def phase(self, phase):
        if str(phase['match_id']) != self.mid or not phase['interval_valid']:
            raise ValueError('Phase does not belong to this verified match/interval')
        return self.frames(phase['period'],phase['frame_start'],phase['frame_end'])

    def read(self, descriptor):
        self.unchanged()
        with self.source.open('rb') as source:
            source.seek(descriptor['offset']); raw = source.read(descriptor['length'])
        self.reads += 1
        if len(raw) != descriptor['length'] or hashlib.sha256(raw).hexdigest() != descriptor['line_sha256']:
            raise ValueError('Indexed record bytes differ; source or index is stale')
        self.unchanged()
        try:
            record = _strict_json(raw.decode('utf-8')) if descriptor['valid'] else None
        except (ValueError, UnicodeError, RecursionError) as exc:
            raise ValueError('Indexed record cannot be decoded') from exc
        frame = integer(record.get('frame')) if record is not None else None
        frame = frame if frame is not None and frame >= 0 else None
        if record is not None and (frame != descriptor['frame'] or
                                  period_key(record.get('period')) != descriptor['period']):
            raise ValueError('Indexed identity differs from original record')
        return dict(descriptor=descriptor, record=record)
