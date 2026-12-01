"""Auditable bounded CSV/JSON exports and optional candidate navigation envelope."""
import hashlib
import json
import time
from .catalog import cache_path, write_json_atomic
from .episode_runtime import digest
from .shape_exports import csv_bytes
from .defensive_contracts import envelope


def export_breakdown(result, root, candidate_id=None):
    started = time.perf_counter()
    chosen = [c for c in result['candidates'] if candidate_id is None or c['candidate_id'] == candidate_id]
    if candidate_id is not None and not chosen: raise ValueError('Unknown candidate identity')
    indexes = set(range(len(result['timeline']))) if candidate_id is None else set(range(chosen[0]['start_index'], chosen[0]['last_index']+1))
    identity = dict(analysis=result['cache_key'], candidate_id=candidate_id, export_version='1.0.0')
    folder = cache_path('derived/defensive-breakdown-exports/'+digest(identity), root); folder.mkdir(parents=True, exist_ok=True)
    common = dict(match_id=result['selection']['match_id'], analyzed_team=result['analyzed_team'], frame_domain='xy',
        analysis_identity=result['cache_key'], population=result['configuration']['population'])
    def rows(family):
        for i in sorted(indexes):
            row = result[family][i]
            if family == 'timeline':
                for metric, values in row['indicators'].items():
                    yield dict(common, **{k: v for k, v in row.items() if k not in ('indicators', 'status')},
                        evaluation_status=row['status'], indicator=metric, **values, units=result['units'][metric])
            elif family == 'references':
                for metric, values in row['metrics'].items():
                    yield dict(common, **{k: v for k, v in row.items() if k != 'metrics'}, indicator=metric,
                        metric_reference=values, units=result['units'][metric])
            else: yield dict(common, **row)
    files = {'defensive-breakdown-candidates.csv': csv_bytes((dict(common, **c) for c in chosen), ('candidate_id', 'period', 'start_us'))}
    for suffix, family in [('timeline', 'timeline'), ('reference', 'references'), ('observation-quality', 'observation_quality'), ('context', 'context')]:
        files['defensive-breakdown-'+suffix+'.csv'] = csv_bytes(rows(family), ('frame', 'clock_us', 'population'))
    configuration = {k: result[k] for k in ('version', 'eligibility', 'selection', 'configuration', 'analyzed_team', 'units', 'sources', 'identity', 'cache_key', 'window', 'semantics')}
    configuration.update(export=identity, scope='Selected candidate observations and their reference evidence within the authorized parent interval' if candidate_id else 'Entire explicitly selected padded interval',
        denominators='Metric denominator: players or unordered pairs; reference coverage: evaluable frames / nominal clock slots; analysis coverage: evaluable / selected records',
        null_semantics='Blank/null is unavailable, never zero. Candidate navigation endpoint is nominal and differs from unknown analytical end.')
    payloads = {'summary': dict(analysis_identity=result['cache_key'], parent_analysis_summary=result['summary'], exported_candidates=len(chosen),
        exported_observations=len(indexes), population_comparison=[r for r in result['population_comparison'] if r['frame_index'] in indexes]),
        'configuration': configuration}
    if candidate_id is not None: payloads['selected-candidate'] = envelope(result, chosen[0])
    for suffix, value in payloads.items():
        files['defensive-breakdown-'+suffix+'.json'] = (json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2)+'\n').encode()
    for name, raw in files.items():
        temporary = folder/(name+'.part'); temporary.write_bytes(raw); temporary.replace(folder/name)
    write_json_atomic(folder/'manifest.json', dict(complete=True, identity=identity, provenance=result['identity'],
        units=result['units'], authorized_interval=result['selection'],
        files={k: dict(size_bytes=len(v), sha256=hashlib.sha256(v).hexdigest()) for k, v in files.items()},
        export_seconds=time.perf_counter()-started))
    return folder
