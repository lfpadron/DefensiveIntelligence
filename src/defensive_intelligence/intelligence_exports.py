"""Episode-scoped external exports, deterministic checksums and original references."""
import csv
import hashlib
import json
from pathlib import Path
from .episode_runtime import digest
from .intelligence_graphics import fingerprint_rows, static_svg
from .intelligence_projections import matrix_points


def csv_write(path,rows):
    fields=list(dict.fromkeys(k for row in rows for k in row)) or ['status']
    with path.open('w',encoding='utf-8',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
        for row in rows:writer.writerow({k:json.dumps(v,ensure_ascii=False,allow_nan=False) if isinstance(v,(dict,list,tuple)) else v for k,v in row.items()})


def export_episode(root,contract,timeline,moments,evidence,*,static=True):
    identity=digest(dict(contract=contract,projection_version='1.0.0',static=static))
    folder=Path(root)/'derived'/'defensive-episode-exports'/identity;folder.mkdir(parents=True,exist_ok=True)
    fingerprint=evidence.get('recovery',{}).get('projection',{}).get('fingerprint',[])
    matrix=evidence.get('readiness',{}).get('projection',{}).get('matrix',[])
    quality=[q for e in evidence.values() for q in e.get('projection',{}).get('quality',[])]
    payloads={'defensive-episode-summary.json':contract,
        'defensive-episode-provenance.json':dict(results=contract['results'],integrity='Verified derivative checksums and original source identities',
            observation='Per-metric evidence; not a global confidence percentage',scientific_validity='Unverified'),
        'defensive-episode-configuration.json':dict(versions={e:v.get('identity',{}).get('version') for e,v in evidence.items()},
            executed={e:v.get('identity',{}).get('configuration') for e,v in evidence.items()},presentation=contract['presentation'])}
    for name,data in payloads.items():(folder/name).write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf-8')
    for name,rows in [('defensive-episode-timeline',timeline),('defensive-episode-key-moments',moments),
        ('defensive-recovery-fingerprint',fingerprint),('defensive-readiness-matrix',matrix),('defensive-episode-observation-quality',quality)]:csv_write(folder/(name+'.csv'),rows)
    if static:
        # Separate lanes and original points; no common scientific normalization.
        lanes=list(dict.fromkeys(r['layer'] for r in timeline))
        plots={'anatomy-of-a-defensive-breakdown':static_svg('Anatomy · original observation availability',
            [dict(x=r['clock_us']/1e6,y=lanes.index(r['layer']) if r['value'] is not None else None,layer=r['layer'],frame=r['frame'],domain=r['frame_domain']) for r in timeline],
            'Original clock (s)', 'Layer index; original named layers and values in timeline CSV'),
            'defensive-recovery-fingerprint':static_svg('Recovery proportion · independent indicators at original anchors',
            [dict(x=i,y=r.get('proportion'),indicator=r['indicator'],anchor=r['anchor']) for i,r in enumerate(fingerprint_rows(fingerprint))],
            'Indicator/anchor observation (see CSV)', 'Recovery proportion (%) · unbounded'),
            'defensive-readiness-matrix':static_svg('Defensive Readiness Matrix · axial',
            [dict(x=p['x'] if p['plot_eligible'] else None,y=p['y'],player=p['player_id']) for p in matrix_points(matrix)],
            'Prior axial angle to post displacement (degrees)','Observed confirmation time (s)')}
        for name,svg in plots.items():(folder/(name+'.svg')).write_text(svg,encoding='utf-8')
    files={p.name:dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size) for p in folder.iterdir() if p.name!='manifest.json'}
    (folder/'manifest.json').write_text(json.dumps(dict(schema_version='1.0.0',export_identity=identity,complete=True,files=files,
        sources={e:{k:v for k,v in ref.items() if k in ('key','sha256','status','identity')} for e,ref in evidence.items()},
        null_semantics='Empty CSV cell/JSON null is unavailable, not zero',historical_outputs_modified=False),indent=2),encoding='utf-8')
    return folder
