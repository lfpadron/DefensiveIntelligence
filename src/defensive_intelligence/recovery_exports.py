"""Authorized recovery tables, envelopes, real-frame SVGs and checksum manifest."""
import hashlib
import json
import time
from .catalog import cache_path, write_json_atomic
from .episode_runtime import digest
from .shape_exports import csv_bytes
from .shape_graphics import shape_svg, DEFAULT_LAYERS
from .shape_contracts import UNITS
from .recovery_navigation import envelope


def export_recovery(result, root, bundle=None, candidate_id=None):
    started = time.perf_counter()
    candidates = [c for c in result['candidates'] if candidate_id is None or c['candidate_id'] == candidate_id]
    if candidate_id and not candidates: raise ValueError('Unknown recovery candidate')
    identity = dict(analysis=result['cache_key'], candidate=candidate_id, export_version='1.0.0')
    folder = cache_path('derived/defensive-recovery-exports/'+digest(identity), root); folder.mkdir(parents=True, exist_ok=True)
    def rows(family):
        for c in candidates:
            common = dict(candidate_id=c['candidate_id'], match_id=result['selection']['match_id'], period=result['selection']['period'],
                analyzed_team=result['analyzed_team'], population=c['population'], frame_domain='xy', analysis_identity=result['cache_key'])
            if family == 'candidates': yield dict(common, **c['summary'], window=c['window']); continue
            if family == 'reference':
                yield dict(common, **c['reference']); continue
            for row in c[family]:
                if family == 'timeline':
                    for m, v in row['indicators'].items():
                        yield dict(common, **{k: x for k, x in row.items() if k != 'indicators'}, indicator=m, **v)
                else: yield common | row
    files = {}
    for suffix, family in [('candidates', 'candidates'), ('timeline', 'timeline'), ('reference', 'reference'),
        ('metrics', 'metrics'), ('observation-quality', 'observation_quality'), ('context', 'context')]:
        files['defensive-recovery-'+suffix+'.csv'] = csv_bytes(rows(family), ('candidate_id', 'frame', 'clock_us'))
    payloads = dict(summary=dict(candidates=[{k: c[k] for k in ('candidate_id', 'summary', 'window', 'intervals', 'indicator_results', 'population_comparison')} for c in candidates],
        eligibility='Unverified', workflow_status=result['workflow_status']), configuration={k: v for k, v in result.items() if k != 'candidates'})
    if candidate_id:
        c = candidates[0]; payloads['selected-candidate'] = envelope(result, c)
        if bundle:
            anchors = dict(onset=c['original_candidate']['start_index'], peak=c['original_candidate']['peak_index'],
                first_return=c['summary']['first_return_index'], confirmation=c['summary']['confirmation_index'],
                horizon=c['timeline'][-1]['frame_index'] if c['timeline'] else None,
                reference=c['reference']['metrics'][c['indicators'][0]]['representative'])
            for label, index in anchors.items():
                if index is not None:
                    files['defensive-recovery-'+label+'.svg'] = shape_svg(bundle, index, c['population'], DEFAULT_LAYERS).encode()
    for suffix, value in payloads.items(): files['defensive-recovery-'+suffix+'.json'] = (json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2)+'\n').encode()
    for name, raw in files.items():
        temp = folder/(name+'.part'); temp.write_bytes(raw); temp.replace(folder/name)
    write_json_atomic(folder/'manifest.json', dict(complete=True, identity=identity, provenance=result['identity'], units=UNITS,
        authorized_interval=result['selection'], denominators='See per-indicator metric and proportion denominators, frozen reference counts, and effective nominal clock slots',
        files={n: dict(size_bytes=len(b), sha256=hashlib.sha256(b).hexdigest()) for n, b in files.items()}, export_seconds=time.perf_counter()-started))
    return folder
