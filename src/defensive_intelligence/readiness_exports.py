"""Bounded metric tables, independent dimensions and reproducible provenance."""
import hashlib
import json
import time
from .catalog import write_json_atomic
from .episode_runtime import digest
from .shape_exports import csv_bytes


def export_readiness(result, root, visuals=None, *, source_root=None):
    from .artifact_contracts import export_portable
    # Existing tables/configuration already carry the scientific observations.
    # Export the portable provenance separately, without duplicating that large payload.
    provenance={k:result[k] for k in ('cache_key','identity','sources','selection','quality_reference') if k in result}
    provenance['representation_kind']='readiness-provenance; scientific observations are in the accompanying tables'
    portable=export_portable(provenance,source_root or root,destination=root)
    started = time.perf_counter(); identity = dict(analysis=result['cache_key'], export_version='2.1.0',portable_artifact=portable.artifact_id)
    folder = root/'derived'/'defensive-readiness-exports'/digest(identity); folder.mkdir(parents=True, exist_ok=True)
    families = {n: [] for n in ('by-frame', 'by-player', 'orientation', 'stance', 'movement', 'sensitivity', 'observation-quality', 'context')}
    for row in result['by_frame']:
        base = {k: row[k] for k in ('match_id', 'period', 'frame', 'frame_domain', 'clock_us', 'player_id', 'team_id')}
        base['analysis_identity'] = result['cache_key']
        families['by-frame'].append(base | {k: v for k, v in row.items() if k not in ('anatomy', 'context')})
        for metric, value in row['anatomy']['metrics'].items():
            kind = 'orientation' if metric.endswith(('_axis', '_front', '_difference', '_distance')) else 'stance'
            families[kind].append(base | dict(metric=metric, **value))
        families['observation-quality'].append(base | dict(is_detected=row['is_detected'], temporal_valid=row['temporal_valid'],
            player_status=row['player_status'], available_joints=row['anatomy']['available_joints'], issues=row['anatomy']['issues'],
            synchronization=row['synchronization'], cross_product_comparison=row['xy_comparison'],
            required_joints_and_p90={m: {k: v[k] for k in ('required_joints', 'available_joints', 'p90_mae_cm', 'status')} for m, v in row['anatomy']['metrics'].items()}))
        families['context'].append(base | row['context'])
    for player in result['by_player']:
        families['by-player'].append({k: v for k, v in player.items() if k != 'movement'})
        families['movement'].append(dict(player_id=player['player_id'], team_id=player['team_id'], **player['movement']))
    families['sensitivity'] = result['sensitivity']; files = {}
    for suffix, rows in families.items():
        files['defensive-readiness-'+suffix+'.csv'] = csv_bytes(rows, ('match_id', 'period', 'frame', 'player_id'))
    payloads = dict(summary=dict(summary=result['summary'], players=result['by_player'], window=result['window'], eligibility='Unverified'),
        configuration={k: v for k, v in result.items() if k not in ('by_frame', 'by_player', 'sensitivity', 'quality_reference')})
    for suffix, payload in payloads.items():
        files['defensive-readiness-'+suffix+'.json'] = (json.dumps(payload, ensure_ascii=False, allow_nan=False, indent=2)+'\n').encode()
    for name, svg in (visuals or {}).items():
        if name not in ('orientation-map', 'individual-pose'): raise ValueError('Unknown bounded visual export')
        files['defensive-readiness-'+name+'.svg'] = svg.encode('utf-8')
    for name, data in files.items():
        part = folder/(name+'.part'); part.write_bytes(data); part.replace(folder/name)
    write_json_atomic(folder/'manifest.json', dict(complete=True, identity=identity, provenance=result['identity'],
        portable_artifact=portable.plain(),
        selected_players=result['players'], authorized_selection=result['selection'], analytical_window=result['window'],
        anchor=result['anchor'], semantics=result['semantics'],
        units=dict(coordinates='m', p90_mae_cm='cm, provider estimate; not SD', angles='degrees', speed='m/s', angular_rate='degrees/s, noise-sensitive', clock='microseconds'),
        denominators='Per metric available/required joints; prior coverage uses requested pre-window nominal 25 Hz slots; path includes continuous edges only',
        files={name: dict(size_bytes=len(data), sha256=hashlib.sha256(data).hexdigest()) for name, data in files.items()}, seconds=time.perf_counter()-started))
    return folder
