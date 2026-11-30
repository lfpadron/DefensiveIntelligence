"""Explicit bounded exports outside the repository; original observations retained."""
import csv
from dataclasses import asdict
import json
from uuid import uuid4

from .catalog import cache_path, write_json_atomic
from .quality import fingerprint, utc_now
from .replay_graphics import render_svg


def export_replay(engine, descriptor, rows, config, root, *, episode=None):
    if len(rows)>engine.index.config.max_sequence_records:
        raise ValueError('Export sequence exceeds configured limit')
    if any(r['period']!=descriptor['period'] for r in rows):
        raise ValueError('Export sequence cannot cross periods')
    engine.unchanged(); state=engine.state(descriptor)
    folder=cache_path('derived/replay-exports/'+uuid4().hex,root); folder.mkdir(parents=True)
    trails=engine.trails(descriptor,config.trail_seconds) if config.player_trails or config.ball_trail else []
    (folder/'frame.svg').write_text(render_svg(state,config,trails),encoding='utf-8')
    with (folder/'frame.csv').open('w',encoding='utf-8-sig',newline='') as f:
        fields=['match_id','period','frame','timestamp','entity','player_id','team_id','name','number','x','y','z','is_detected','available']
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader()
        common={k:state[k] for k in ('match_id','period','frame','timestamp')}
        for p in state['players']:
            writer.writerow(dict(common,entity='player',**{k:p[k] for k in ('player_id','team_id','name','number')},
                **{k:p['original'].get(k) for k in ('x','y','z','is_detected')},available=p['xy'] is not None))
        ball=state['ball']['original'] or {}
        writer.writerow(dict(common,entity='ball',**{k:ball.get(k) for k in ('x','y','z','is_detected')},available=state['ball']['xy'] is not None))
    with (folder/'sequence.json').open('w',encoding='utf-8') as f:
        f.write('['); size=0
        for i,row in enumerate(rows):
            value=json.dumps(engine.raw(row),ensure_ascii=False,allow_nan=False)
            size+=len(value.encode('utf-8'))
            if size>64*1024*1024: raise ValueError('Sequence export exceeds 64 MiB limit; narrow interval')
            f.write((',' if i else '')+value)
        f.write(']\n')
    metadata=dict(schema_version=1,created_at_utc=utc_now(),match_id=engine.index.mid,episode_selection=episode,
        period=descriptor['period'],selected_frame=descriptor,sequence_records=len(rows),
        first_record=rows[0] if rows else None,last_record=rows[-1] if rows else None,
        units='metres',coordinates='Original centred XY; x length, y width. SVG y=-original y.',
        configuration=asdict(config),visual_transform='180 degree rotation' if config.rotate else 'none',
        data_transform='none; original records including empty observations; no interpolation',
        sources=engine.sources,eligibility='Unverified',quality_references={k:{a:b for a,b in v.items() if a!='report'} for k,v in engine.quality.items()})
    write_json_atomic(folder/'metadata.json',metadata)
    engine.unchanged()
    files={p.name:{k:v for k,v in fingerprint(p).items() if k in ('sha256','size_bytes')} for p in folder.iterdir()}
    write_json_atomic(folder/'manifest.json',dict(complete=True,files=files))
    return folder
