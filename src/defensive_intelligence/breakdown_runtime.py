"""Explicit selected-interval orchestration, reusable F3.1 and external derivatives."""
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import time
from typing import Any
from .catalog import cache_path, write_json_atomic
from .episode_runtime import digest
from .shape_contracts import POPULATIONS
from .shape_runtime import MAX_RESULT_BYTES, source_identity, implementation_hashes as shape_implementation_hashes
from .temporal_reference import build_references
from .breakdown_contracts import VERSION, units
from .breakdown_detectors import evaluate
from .breakdown_segments import segment_candidates
from .breakdown_quality import DiagnosticGeometry, observation_rows, population_comparison
from .breakdown_context import frame_context, associate

IMPLEMENTATION = ('breakdown_contracts.py', 'temporal_reference.py', 'breakdown_detectors.py',
    'breakdown_segments.py', 'breakdown_quality.py', 'breakdown_context.py', 'breakdown_runtime.py', 'defensive_contracts.py')


def implementation_hashes():
    return {name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in IMPLEMENTATION}


def analyze_prepared(bundle, config, *, prepared: dict[str, Any] | None = None, identity=None):
    """Pure bounded analysis; `prepared` permits references/diagnostics to be reused."""
    started = time.perf_counter()
    identity = identity or dict(version=VERSION, shape_identity=bundle['cache_key'], configuration=config.plain(),
        sources=bundle['sources'], selection=bundle['selection'], team=bundle['analyzed_team'], implementation=implementation_hashes())
    key = digest(identity)
    metrics = [t.indicator for t in config.thresholds]
    prep_key = digest(dict(shape=bundle['cache_key'], reference=asdict(config.reference), population=config.population, metrics=metrics))
    reused = prepared is not None and prepared.get('key') == prep_key
    if not reused:
        references = {p: build_references(bundle, p, metrics, config.reference) for p in POPULATIONS}
        reference_seconds = time.perf_counter()-started
        diagnostics = DiagnosticGeometry(bundle)
        quality = observation_rows(bundle, references[config.population], config.population, diagnostics)
        comparison = population_comparison(bundle, references)
        context_start = time.perf_counter(); contexts = [frame_context(f) for f in bundle['frames']]
        context_seconds = time.perf_counter()-context_start
        prepared = dict(key=prep_key, references=references, quality=quality, comparison=comparison, contexts=contexts,
            reference_seconds=reference_seconds, context_seconds=context_seconds,
            diagnostic_geometry_calculations=diagnostics.calculations, preparation_seconds=time.perf_counter()-started)
    detection_start = time.perf_counter()
    assert prepared is not None
    reference = prepared['references'][config.population]
    timeline = evaluate(bundle, reference, config)
    candidates = segment_candidates(timeline, config, key)
    detection_seconds = time.perf_counter()-detection_start
    context_start = time.perf_counter(); associate(candidates, prepared['contexts'], prepared['quality'])
    association_seconds = time.perf_counter()-context_start
    evaluated = sum(r['decision'] is not None for r in timeline)
    summary = dict(records=len(timeline), evaluable= evaluated, non_evaluable=len(timeline)-evaluated,
        coverage=evaluated/len(timeline) if timeline else None, candidates=len(candidates),
        supported_exceedance_seconds=sum(c['supported_seconds'] for c in candidates),
        status='NOT_EVALUATED' if not evaluated else 'CANDIDATES_FOUND' if candidates else 'NO_CANDIDATES',
        coverage_denominator='All original records in the explicitly selected padded interval; fixed-reference context is included as not evaluated',
        indicator_maxima={m: max((r['indicators'][m]['value'] for r in timeline if r['indicators'][m]['value'] is not None), default=None) for m in metrics})
    result = dict(version=VERSION, eligibility='Unverified', cache_key=key, identity=identity, selection=bundle['selection'],
        analyzed_team=bundle['analyzed_team'], configuration=config.plain(), sources=bundle['sources'],
        shape_identity=bundle['cache_key'], units=units(), window=bundle['window'], candidates=candidates,
        timeline=timeline, references=reference, observation_quality=prepared['quality'],
        population_comparison=prepared['comparison'], context=prepared['contexts'], summary=summary,
        performance=dict(references_reused=reused, reference_seconds=0.0 if reused else prepared['reference_seconds'],
            preparation_seconds=0.0 if reused else prepared['preparation_seconds'], detection_seconds=detection_seconds,
            context_seconds=(0.0 if reused else prepared['context_seconds'])+association_seconds,
            diagnostic_geometry_calculations=0 if reused else prepared['diagnostic_geometry_calculations'],
            total_seconds=time.perf_counter()-started),
        semantics=dict(candidate='Exploratory geometric candidate, not confirmed tactical error',
            reference='Strictly retrospective; selected interval only; no bridging gaps',
            persistence='Elapsed original clock between true observations, no inferred terminal duration',
            null='Unavailable is never zero', composition='Common-player intersection is diagnostic, not full-team ground truth',
            recovery='Threshold end is not defensive recovery', context='Delivered EPV/pressure are not detector inputs'))
    return result, prepared


class BreakdownRuntime:
    def __init__(self, shape_runtime):
        self.shape = shape_runtime; self.root = shape_runtime.root; self.mid = shape_runtime.mid
        self.bundle = None; self.prepared = None; self.last_result = None; self.last_access = {}

    def saved(self):
        """Explicit, small-manifest inventory. Never calculate unrequested episodes."""
        self.shape.unchanged(); found = []
        for path in sorted((self.root/'derived'/'defensive-breakdown').glob('*/manifest.json')):
            try:
                if path.stat().st_size > 1024**2: continue
                receipt = json.loads(path.read_text(encoding='utf-8')); identity = receipt['identity']
                if (receipt['complete'] is True and identity['selection']['match_id'] == self.mid
                    and identity['sources'] == source_identity(self.shape.sources)
                    and identity['implementation'] == implementation_hashes()
                    and digest(identity) == path.parent.name): found.append(path.parent.name)
            except (OSError, ValueError, KeyError, TypeError): continue
        return found

    def load(self, key):
        started = time.perf_counter()
        if key not in self.saved(): raise ValueError('Saved analysis is unavailable or incompatible with current verified inputs/code')
        def read(folder):
            path = folder/'analysis.json'
            if path.stat().st_size > MAX_RESULT_BYTES: raise ValueError('Derivative exceeds operational size limit')
            receipt = json.loads((folder/'manifest.json').read_text(encoding='utf-8')); raw = path.read_bytes()
            if receipt.get('complete') is not True or hashlib.sha256(raw).hexdigest() != receipt['sha256']:
                raise ValueError('Derivative checksum or completion differs')
            value = json.loads(raw)
            if value['identity'] != receipt['identity'] or value['cache_key'] != folder.name: raise ValueError('Derivative identity differs')
            return value
        result = read(self.root/'derived'/'defensive-breakdown'/key)
        shape_key = result['shape_identity']
        if not isinstance(shape_key, str) or len(shape_key) != 64 or any(c not in '0123456789abcdef' for c in shape_key):
            raise ValueError('Invalid parent shape identity')
        bundle = read(self.root/'derived'/'defensive-shape'/shape_key)
        if (bundle['identity']['implementation'] != shape_implementation_hashes()
            or bundle['sources'] != result['sources'] or bundle['selection'] != result['selection']):
            raise ValueError('Parent shape derivative is incompatible')
        self.shape.unchanged(); self.bundle = bundle; self.last_result = result
        self.last_access = dict(reused='saved disk', total_seconds=time.perf_counter()-started, metrics_preparation_seconds=0.0)
        return result

    def analyze(self, selection, team_config, config):
        started = time.perf_counter(); self.shape.unchanged()
        bundle = self.shape.analyze(selection, team_config); self.bundle = bundle
        metric_seconds = time.perf_counter()-started
        identity = dict(version=VERSION, shape_identity=bundle['cache_key'], configuration=config.plain(),
            sources=bundle['sources'], selection=bundle['selection'], team=bundle['analyzed_team'], implementation=implementation_hashes())
        key = digest(identity); folder = cache_path('derived/defensive-breakdown/'+key, self.root)
        path = folder/'analysis.json'; result = None; reused = None
        if self.last_result is not None and self.last_result['cache_key'] == key:
            result = self.last_result; reused = 'memory'
        else:
            try:
                if path.stat().st_size <= MAX_RESULT_BYTES:
                    receipt = json.loads((folder/'manifest.json').read_text(encoding='utf-8')); raw = path.read_bytes()
                    if receipt['complete'] is True and receipt['identity'] == identity and receipt['sha256'] == hashlib.sha256(raw).hexdigest():
                        result = json.loads(raw); reused = 'disk'
            except (OSError, ValueError, KeyError, TypeError): pass
        if result is None:
            result, self.prepared = analyze_prepared(bundle, config, prepared=self.prepared, identity=identity)
            raw = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode()
            if len(raw) > MAX_RESULT_BYTES: raise ValueError('Breakdown derivative exceeds 128 MiB operational limit; select a shorter interval')
            folder.mkdir(parents=True, exist_ok=True); temporary = folder/'analysis.json.part'
            temporary.write_bytes(raw); temporary.replace(path)
            write_json_atomic(folder/'manifest.json', dict(complete=True, identity=identity, sha256=hashlib.sha256(raw).hexdigest()))
        self.shape.unchanged(); self.last_result = result
        self.last_access = dict(reused=reused, shape_reused=self.shape.last_access.get('reused'),
            metrics_preparation_seconds=metric_seconds, total_seconds=time.perf_counter()-started, derived_bytes=path.stat().st_size)
        return result
