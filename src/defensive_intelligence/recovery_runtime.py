"""Provenance-bound F3.3 orchestration. No automatic F3.2 execution or source scans."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import time
from .catalog import cache_path, write_json_atomic
from .episode_runtime import digest
from .episode_selection import EpisodeSelection, parse_selection
from .defensive_contracts import timestamp
from .shape_contracts import ShapeConfig, TEAM_MODES
from .shape_temporal import calculate, contiguous
from .shape_runtime import MAX_RESULT_BYTES
from .recovery_contracts import VERSION, workflow_status
from .recovery_reference import freeze
from .recovery_windows import plan, bounds
from .recovery_quality import prepare
from .recovery_detector import evaluate

IMPLEMENTATION = ('recovery_contracts.py', 'recovery_reference.py', 'recovery_windows.py',
    'recovery_quality.py', 'recovery_detector.py', 'recovery_stability.py', 'recovery_metrics.py', 'recovery_runtime.py')


def implementation_hashes():
    return {n: hashlib.sha256(Path(__file__).with_name(n).read_bytes()).hexdigest() for n in IMPLEMENTATION}


class RecoveryRuntime:
    def __init__(self, breakdown):
        self.breakdown = breakdown; self.shape = breakdown.shape; self.root = breakdown.root
        self.mid = breakdown.mid; self.prepared = {}; self.results = {}; self.extensions = {}; self.last_access = {}
        self.bundle = None

    def load_parent(self, key):
        # Existing loader verifies source identities, implementation, parent hashes
        # and derivative completion. It cannot run breakdown or read raw XY.
        result = self.breakdown.load(key)
        self.bundle = self.breakdown.bundle
        return result

    def extend(self, result, authorized, through_us=None):
        """Calculate only missing authorized tail records, with fixed explicit team."""
        parent = self.breakdown.bundle; assert parent is not None
        lo, hi = bounds(authorized); parent_lo, parent_hi = bounds(result['selection'])
        if through_us is not None: hi = min(hi, through_us)
        if lo < parent_lo: raise ValueError('Recovery extension may not add preceding observations')
        if hi <= parent_hi: return parent
        key = digest(dict(parent=parent['cache_key'], authorization=asdict(parse_selection(authorized)), metrics_end_us=hi))
        if key in self.extensions: return self.extensions[key]
        path = cache_path('derived/defensive-recovery-metrics/'+key, self.root)
        try:
            if (path/'analysis.json').stat().st_size > MAX_RESULT_BYTES: raise ValueError('Oversize metrics derivative')
            raw = (path/'analysis.json').read_bytes(); receipt = json.loads((path/'manifest.json').read_text())
            if len(raw) <= MAX_RESULT_BYTES and receipt['sha256'] == hashlib.sha256(raw).hexdigest() and receipt['implementation'] == implementation_hashes():
                cached = json.loads(raw)
                if cached['cache_key'] == key and cached['sources'] == parent['sources']:
                    self.extensions[key] = cached; return cached
        except (OSError, ValueError, KeyError): pass
        selection = parse_selection(authorized)
        rows = self.shape.xy.index.times(selection.period, parent_hi/1e6, hi/1e6)
        if len(parent['frames'])+len(rows) > 6001: raise ValueError('Extended selection exceeds 6001-record bound')
        available = {f['ordinal']: f for cached in self.extensions.values()
            if cached.get('recovery_extension', {}).get('parent_shape_identity') == parent['cache_key']
            for f in cached['frames'] if f['clock_us'] is not None and parent_hi <= f['clock_us'] < hi}
        missing = [r for r in rows if r['ordinal'] not in available]; groups = []
        for row in missing:
            if not groups or not contiguous(groups[-1][-1], row): groups.append([])
            groups[-1].append(row)
        new = []
        for group in groups:
            first, last = group[0], group[-1]
            tail = EpisodeSelection(self.mid, selection.period, None, 'xy', first['frame'], last['frame']+1,
                timestamp(first['clock_us']), timestamp(last['clock_us']+100_000))
            extra = calculate(self.shape.xy, tail, ShapeConfig(TEAM_MODES[1], result['analyzed_team']))
            new.extend(extra['frames']); available.update({f['ordinal']: f for f in extra['frames']})
        frames = list(parent['frames'])+[available[r['ordinal']] for r in rows]
        bundle = dict(parent, frames=frames, cache_key=key, selection=asdict(selection),
            recovery_extension=dict(parent_shape_identity=parent['cache_key'], added_records=len(new), authorization=asdict(selection)))
        raw = json.dumps(bundle, allow_nan=False, separators=(',', ':')).encode()
        if len(raw) > MAX_RESULT_BYTES: raise ValueError('Extended metrics exceed 128 MiB bound')
        path.mkdir(parents=True, exist_ok=True); temporary = path/'analysis.json.part'; temporary.write_bytes(raw); temporary.replace(path/'analysis.json')
        write_json_atomic(path/'manifest.json', dict(sha256=hashlib.sha256(raw).hexdigest(), implementation=implementation_hashes()))
        self.extensions[key] = bundle; return bundle

    def analyze(self, parent_key, candidate_ids, config, authorized):
        started = time.perf_counter(); result = self.load_parent(parent_key)
        if len(set(candidate_ids)) != len(candidate_ids): raise ValueError('Repeated candidate identity')
        lookup = {c['candidate_id']: c for c in result['candidates']}
        if not set(candidate_ids) <= lookup.keys(): raise ValueError('Unknown originating candidate')
        # Plan before any new metric calculation; reject foreign authorization.
        periods = self.shape.xy.index.periods()
        windows = {cid: plan(result, lookup[cid], config, authorized, periods) for cid in candidate_ids}
        identity = dict(version=VERSION, implementation=implementation_hashes(), parent_analysis=parent_key,
            parent_identity=result['identity'], candidates=list(candidate_ids), configuration=config.plain(),
            authorization=asdict(parse_selection(authorized)), sources=result['sources'], team=result['analyzed_team'])
        key = digest(identity); folder = cache_path('derived/defensive-recovery/'+key, self.root)
        through = max((w['effective_end_us'] for w in windows.values() if w['applicable']), default=0)
        self.bundle = self.extend(result, authorized, through) if candidate_ids else self.breakdown.bundle
        metric_seconds = time.perf_counter()-started
        reused = None; output = self.results.get(key)
        if output: reused = 'memory'
        if output is None:
            try:
                path = folder/'analysis.json'
                if path.stat().st_size <= MAX_RESULT_BYTES:
                    raw = path.read_bytes(); receipt = json.loads((folder/'manifest.json').read_text())
                    if receipt['identity'] == identity and receipt['sha256'] == hashlib.sha256(raw).hexdigest():
                        output = json.loads(raw); reused = 'disk'
            except (OSError, ValueError, KeyError): pass
        reference_seconds = 0.0; quality_seconds = 0.0; detection_seconds = 0.0
        if output is None:
            candidates = []
            for cid in candidate_ids:
                candidate = lookup[cid]; metrics = config.indicators or tuple(candidate['triggering_indicators'])
                prep_key = (self.bundle['cache_key'], cid, metrics)
                if prep_key not in self.prepared:
                    t = time.perf_counter(); reference, alternatives = freeze(result, self.breakdown.bundle, candidate, metrics)
                    reference_seconds += time.perf_counter()-t; t = time.perf_counter()
                    quality = prepare(self.bundle, reference, alternatives, result['configuration']['population'])
                    quality_seconds += time.perf_counter()-t
                    self.prepared[prep_key] = reference, quality
                reference, quality = self.prepared[prep_key]; t = time.perf_counter()
                candidates.append(evaluate(result, self.bundle, candidate, config, windows[cid], reference, quality))
                detection_seconds += time.perf_counter()-t
            output = dict(version=VERSION, eligibility='Unverified', cache_key=key, identity=identity,
                selection=asdict(parse_selection(authorized)), parent_selection=result['selection'],
                analyzed_team=result['analyzed_team'], sources=result['sources'], configuration=config.plain(),
                population=result['configuration']['population'], candidates=candidates, workflow_status=workflow_status(result),
                performance=dict(metrics_seconds=metric_seconds, reference_seconds=reference_seconds,
                    quality_seconds=quality_seconds, detection_seconds=detection_seconds, total_seconds=time.perf_counter()-started))
            raw = json.dumps(output, allow_nan=False, separators=(',', ':')).encode()
            if len(raw) > MAX_RESULT_BYTES: raise ValueError('Recovery derivative exceeds 128 MiB bound')
            folder.mkdir(parents=True, exist_ok=True); temp = folder/'analysis.json.part'; temp.write_bytes(raw); temp.replace(folder/'analysis.json')
            write_json_atomic(folder/'manifest.json', dict(identity=identity, sha256=hashlib.sha256(raw).hexdigest(), complete=True))
        self.shape.unchanged(); self.results[key] = output
        self.last_access = dict(reused=reused, total_seconds=time.perf_counter()-started,
            reference_seconds=reference_seconds, quality_seconds=quality_seconds, detection_seconds=detection_seconds,
            derived_bytes=(folder/'analysis.json').stat().st_size)
        return output
