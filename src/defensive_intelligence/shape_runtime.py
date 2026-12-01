"""Explicit XY-only preparation and reproducible external interval derivatives."""
import hashlib
import json
from pathlib import Path
import time
from .catalog import cache_path, write_json_atomic
from .episode_catalog import build_catalog
from .episode_runtime import digest, index_path
from .episode_selection import parse_selection
from .pose_replay_engine import verified_source
from .quality import fingerprint
from .replay_context import ReplayContext, read_context, saved_quality
from .replay_engine import ReplayEngine
from .replay_index import TrackingAccess, file_stamp
from .shape_contracts import VERSION, POPULATIONS
from .shape_temporal import calculate

MAX_RESULT_BYTES = 128*1024**2  # Operational bound, not a scientific sufficiency criterion.
IMPLEMENTATION = ('shape_contracts.py', 'shape_geometry.py', 'shape_population.py', 'shape_quality.py', 'shape_summaries.py',
    'shape_temporal.py', 'shape_runtime.py', 'episode_selection.py', 'episode_runtime.py',
    'replay_engine.py', 'replay_context.py', 'contextual_contracts.py', 'replay_index.py')


def implementation_hashes():
    return {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in IMPLEMENTATION}


def source_identity(sources):
    return {k: {f: v for f, v in s.items() if f in ('sha256', 'git_blob_sha1', 'size_bytes', 'revision', 'revision_type', 'url')}
            for k, s in sources.items()}


def catalog_snapshot(root, mid, sources):
    for path in sorted((root/'derived'/'episode-catalog').glob('*/catalog.json'), key=lambda p: p.stat().st_mtime_ns, reverse=True):
        try:
            if path.stat().st_size > 32*1024**2: continue
            receipt = json.loads((path.parent/'manifest.json').read_text(encoding='utf-8'))
            identity = receipt['identity']
            if identity['match_id'] != str(mid): continue
            if any(any(identity['sources'].get(k, {}).get(f) != s.get(f) for f in ('sha256', 'revision')) for k, s in sources.items()): continue
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest() != receipt['sha256']: continue
            data = json.loads(raw)
            if data.get('match_id') != str(mid): continue
            return data, dict(sha256=receipt['sha256'], identity=digest(identity),
                scope='Historical F2.3 context; four XY/context sources matched. Pose sources not opened or reverified in F3.1.')
        except (OSError, ValueError, KeyError, TypeError): continue
    return None, None


class ShapeRuntime:
    """Never invokes an index builder, archive iterator, download or historical analyzer."""
    def __init__(self, mid, manifest, tree, root):
        started = time.perf_counter(); self.mid, self.root = str(mid), Path(root)
        self.sources, self.paths, self.stamps = {}, {}, {}
        for kind in ('match', 'tracking', 'events', 'phases'):
            path, source, stamp = verified_source(mid, kind, manifest, tree, root)
            self.sources[kind] = source; self.paths[kind] = path; self.stamps[path] = stamp
        if len({s['revision'] for s in self.sources.values()}) != 1: raise ValueError('Source revisions differ')
        if self.paths['match'].stat().st_size > 16*1024**2: raise ValueError('Metadata size limit')
        self.metadata = json.loads(self.paths['match'].read_text(encoding='utf-8'))
        if str(self.metadata.get('id')) != self.mid: raise ValueError('Metadata match differs')
        self.phases = read_context(self.paths['phases'], mid, phases=True)
        self.events = read_context(self.paths['events'], mid)
        self.context = ReplayContext(mid, self.phases, self.events)
        database = index_path(mid, self.sources['tracking'], self.root)
        if not database.is_file(): raise ValueError('Existing XY index required; F3.1 does not rebuild indexes')
        self.databases = {'xy': database}
        index = TrackingAccess(self.paths['tracking'], database, self.sources['tracking'], mid)
        self.xy = ReplayEngine(index, self.metadata, self.context, source_identity(self.sources))
        self.xy.input_stamps = self.stamps
        self.xy.quality = saved_quality(self.root, self.sources)
        self.data, self.catalog_provenance = catalog_snapshot(self.root, mid, self.sources)
        self.reports = {}; self.notices = ['XY-only F3.1 session: Body Pose is not opened. Historical catalog quality is context, not a new assessment.']
        if self.data is None:
            self.data = build_catalog(self.mid, self.phases, self.metadata, self.events, reports={}, availability={})
            self.data.update(provenance=source_identity(self.sources), availability={}, reports={})
            self.data['identity'] = digest(dict(sources=source_identity(self.sources), scope='XY-only official phase fallback'))
            self.notices.append('Compatible catalog snapshot unavailable; official phase rows reused without historical coverage claims.')
        self.metrics = dict(initial_preparation_seconds=time.perf_counter()-started, pose_reads=0,
            catalog_snapshot=self.catalog_provenance, source_hashes={k: s['sha256'] for k, s in self.sources.items()})
        self.last_result = None; self.last_key = None; self.last_access = {}
        self.unchanged()

    def engine(self, domain='xy'):
        if domain != 'xy': raise ValueError('F3.1 runtime opens XY only; use the explicit F2.3 catalog for Body Pose')
        self.unchanged(); return self.xy

    def unchanged(self):
        if any(file_stamp(p) != s for p, s in self.stamps.items()): raise ValueError('Source changed; reopen and verify XY inputs')
        self.xy.unchanged()

    def analyze(self, selection, config):
        selection = parse_selection(selection); self.unchanged(); started = time.perf_counter()
        if selection.match_id != self.mid: raise ValueError('Selection match differs')
        identity = dict(version=VERSION, match_id=self.mid, sources=source_identity(self.sources),
            selection=selection.__dict__, configuration=config.plain(), populations=list(POPULATIONS),
            implementation=implementation_hashes())
        key = digest(identity)
        folder = cache_path('derived/defensive-shape/'+key, self.root)
        path = folder/'analysis.json'
        reused = None
        if self.last_key == key:
            result = self.last_result; reused = 'memory'
        else:
            result = None
            try:
                if path.stat().st_size <= MAX_RESULT_BYTES:
                    receipt = json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
                    raw = path.read_bytes()
                    if receipt['identity'] == identity and receipt['complete'] is True and hashlib.sha256(raw).hexdigest() == receipt['sha256']:
                        result = json.loads(raw); reused = 'disk'
            except (OSError, ValueError, KeyError, TypeError): pass
        if result is None:
            result = calculate(self.xy, selection, config)
            result.update(identity=identity, cache_key=key, catalog_context=self.catalog_provenance)
            raw = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode('utf-8')
            if len(raw) > MAX_RESULT_BYTES: raise ValueError('Selected result exceeds 128 MiB operational limit; select a shorter interval')
            folder.mkdir(parents=True, exist_ok=True)
            temporary = folder/'analysis.json.part'
            temporary.write_bytes(raw); temporary.replace(path)
            write_json_atomic(folder/'manifest.json', dict(identity=identity, complete=True, sha256=fingerprint(path)['sha256']))
        self.unchanged(); self.last_result, self.last_key = result, key
        self.last_access = dict(reused=reused, seconds=time.perf_counter()-started, derived_bytes=path.stat().st_size, key=key)
        return result
