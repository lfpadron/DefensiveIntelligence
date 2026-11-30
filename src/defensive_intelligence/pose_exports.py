"""Explicit bounded selections; original JSONL bytes preserve numeric precision and nulls."""
from dataclasses import asdict
import csv
import hashlib
import io
import json
from decimal import Decimal
from uuid import uuid4

from .catalog import cache_path, write_json_atomic
from .pose_graphics import collective_svg, individual_svg, visible_players


def exact_json(value):
    """Emit Decimal as a JSON number, preserving source numeric precision in selected exports."""
    if isinstance(value,Decimal):
        if not value.is_finite():raise ValueError('Nonfinite source number')
        return str(value)
    if isinstance(value,dict):return '{'+','.join(json.dumps(k)+':'+exact_json(v) for k,v in value.items())+'}'
    if isinstance(value,(list,tuple)):return '['+','.join(exact_json(v) for v in value)+']'
    return json.dumps(value,ensure_ascii=False,allow_nan=False)


def export_pose(engine, descriptor, rows, view, root, *, player_id=None, episode=None):
    if not rows or len(rows)>engine.index.config.max_sequence_records:
        raise ValueError('Select a bounded nonempty sequence')
    if sum(r['length'] for r in rows)>64*1024**2: raise ValueError('Selection exceeds 64 MiB export limit')
    if any(r['period']!=descriptor['period'] for r in rows): raise ValueError('Export sequence crosses periods')
    engine.unchanged(); state=engine.state(descriptor)
    exact_record=json.loads(engine.index.raw_bytes(descriptor),parse_float=Decimal)
    selected = [p for p in visible_players(state,view) if player_id is None or p['player_id']==player_id]
    if player_id is not None and len(selected)!=1: raise ValueError('Selected player absent or ambiguous')
    table=[]
    for p in selected:
        matches=[o for o in exact_record['player_data'] if o.get('player_id')==p['player_id']]
        if len(matches)!=1:raise ValueError('Export player identity is ambiguous')
        joints=matches[0].get('joints') or {}
        for j in p['joints']:
            original=joints.get(j['joint']) if isinstance(joints,dict) else None
            table.append(dict(match_id=state['match_id'],period=state['period'],frame=state['frame'],timestamp=state['timestamp'],
                player_id=p['player_id'],team_id=p['team_id'],is_detected=p['original'].get('is_detected'),
                joint=j['joint'],present=j['present'],container=j['container'],available=j['available'],
                xyz=original.get('xyz') if isinstance(original,dict) else None,
                xyz_present=isinstance(original,dict) and 'xyz' in original,
                p90_mae_cm=original.get('p90_mae_cm') if isinstance(original,dict) else None,
                error_present=isinstance(original,dict) and 'p90_mae_cm' in original,
                error_status=j['error_status']))
    stream=io.StringIO(newline='')
    if table:
        writer=csv.DictWriter(stream,fieldnames=list(table[0]));writer.writeheader()
        for item in table:writer.writerow({k:exact_json(v) if k in ('xyz','p90_mae_cm') else v for k,v in item.items()})
    folder=cache_path('derived/pose-replay-exports/'+uuid4().hex,root);folder.mkdir(parents=True)
    contents={'collective.svg':collective_svg(state,view).encode(),'joints.csv':stream.getvalue().encode('utf-8-sig'),
        'joints.json':exact_json(table).encode()}
    if len(selected)==1: contents['individual-xz.svg']=individual_svg(selected[0],view).encode()
    files={}
    for name,data in contents.items():
        (folder/name).write_bytes(data);files[name]=dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
    digest=hashlib.sha256(); count=0
    with (folder/'sequence.jsonl').open('wb') as output:
        for row in rows:
            raw=engine.index.raw_bytes(row)
            if not raw.endswith(b'\n'): raw+=b'\n'
            output.write(raw);digest.update(raw);count+=len(raw)
    files['sequence.jsonl']=dict(bytes=count,sha256=digest.hexdigest())
    metadata=dict(match_id=engine.index.mid,scope=engine.scope,period=descriptor['period'],episode_selection=episode,
        frame=descriptor['frame'],timestamp=descriptor['timestamp'],selected_player_ids=[p['player_id'] for p in selected],
        sequence=dict(records=len(rows),first=rows[0]['frame'],last=rows[-1]['frame'],
                      content='Original complete frame records, all players; byte-exact numbers/nulls, newline normalized only at EOF'),
        units=dict(xyz='metres',p90_mae_cm='centimetres; provider estimate, not ground truth'),
        sources=engine.sources,view=asdict(view),transformations='Visual only: 2D y inversion; optional view rotation; 3D common centroid subtraction. Exported source coordinates unchanged.',
        static_individual_projection='Original XZ, yscreen=-Z; no centering/rotation',
        eligibility='Unverified',f14_reference=engine.quality.get('identity') if engine.quality else None,files=files)
    write_json_atomic(folder/'metadata.json',metadata)
    engine.unchanged();write_json_atomic(folder/'manifest.json',dict(complete=True,files=files))
    return folder
