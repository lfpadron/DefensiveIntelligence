"""Local evidence, never a downloader. Validation identifiers live only in this script."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
from pathlib import Path
import statistics
import sys
import time
from typing import Any

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from defensive_intelligence.catalog import cache_root, load_catalog, local_path, write_json_atomic
from defensive_intelligence.pose_cache import ensure_cache
from defensive_intelligence.pose_exports import export_pose
from defensive_intelligence.pose_graphics import PoseView, collective_svg, skeleton_figure, individual_svg
from defensive_intelligence.pose_replay_engine import open_pose, pose_source, prepare_pose_cache
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.tracking_quality import peak_memory


def timed(fn):
    start=time.perf_counter(); value=fn();return value,time.perf_counter()-start


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('scope',choices=['sample','full']);parser.add_argument('match_id')
    parser.add_argument('--build',action='store_true');parser.add_argument('--sample-evidence',type=Path)
    args=parser.parse_args();root=cache_root();_,manifest,tree,_=load_catalog(root)
    if args.scope=='full':
        if not args.sample_evidence: raise ValueError('Sample evidence required before full cache work')
        sample=json.loads(args.sample_evidence.read_text(encoding='utf-8'))
        if not sample.get('passed') or not sample.get('visual_review_passed'): raise ValueError('Stage A gate not satisfied')
    folder=root/'derived/pose-replay-validation'/datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    folder.mkdir(parents=True)
    kinds=('match','tracking','events','phases','pose_sample','pose')
    sources={k:local_path(args.match_id,k,manifest,root) for k in kinds}
    before={k:fingerprint(p) for k,p in sources.items() if p and p.is_file()}
    build=None
    if args.build:
        _,build=prepare_pose_cache(args.match_id,args.scope,manifest,tree,root,
            progress=lambda msg:write_json_atomic(folder/'progress.json',msg))
    engine,initial=timed(lambda:open_pose(args.match_id,args.scope,manifest,tree,root))
    report: dict[str, Any]=dict(match_id=args.match_id,scope=args.scope,folder=str(folder),sources_before=before,
        cache=engine.index.meta,metrics=dict(initial_seconds=initial,build=build),cases=[],passed=False)
    if args.scope=='sample':
        assert engine.index.meta['records']==309 and engine.index.meta['joints']==143637
        rows=engine.index.query('1');observed=Counter();sync=Counter();deltas=[]
        for row in rows:
            state=engine.state(row);sync[state['synchronization']['status']]+=1
            observed.update(p['index'] for p in state['context']['phases'])
            for p in state['players']:
                pts=[j['xyz'] for j in p['joints'] if j['available']]
                if pts and p['xy']:
                    centre=[statistics.mean(v[i] for v in pts) for i in range(2)]
                    deltas.append(((centre[0]-p['xy'][0])**2+(centre[1]-p['xy'][1])**2)**.5)
        assert max(deltas)<.001 and sync['verified']>0 and sync['pose_only']>0
        report.update(geometry=dict(max_centroid_delta_m=max(deltas),median_m=statistics.median(deltas),player_observations=len(deltas)),
                      synchronization=dict(sync),observed_phases=dict(observed),declared_phase=manifest['sample'].get('phase_index'))
        cases=[('sample',rows[len(rows)//2])]
        # Real sample recovery in a separate derived namespace. Never touch the working cache.
        path,source,_=pose_source(args.match_id,'sample',manifest,tree,root)
        recovery=root/'derived'/'pose-cache-recovery'
        cancelled=False
        try:ensure_cache(path,args.match_id,source,recovery,cancel=lambda:True)
        except InterruptedError:cancelled=True
        recovered,metrics=ensure_cache(path,args.match_id,source,recovery)
        assert cancelled and recovered.meta['records']==309
        (recovered.database.parent/'manifest.json').write_text('{"complete":false}',encoding='utf-8')
        rebuilt,metrics=ensure_cache(path,args.match_id,source,recovery)
        assert not metrics['reused'] and rebuilt.meta['joints']==143637
        report['recovery_passed']=True
    else:
        assert engine.index.meta['records']==153252 and engine.index.meta['joints']==44680735
        cases=[]
        for label,number in [('A',4),('B',50),('C',397)]:
            phase=next(p for p in engine.context.phases if p['index']==number)
            rows=engine.index.phase(phase);cases.append((label,rows[len(rows)//2]))
        phase=next(p for p in engine.context.phases if p['interval_valid'] and p['defensive_phase'] in ('medium_block','low_block') and p['frame_end']-p['frame_start']>=50)
        rows=engine.index.phase(phase);cases.append(('D',rows[len(rows)//2]))
        for label,where in [('E','players>0 AND joints=0'),('F','players=0 AND joints=0'),
                            ('G',"period='1' AND frame%5=0 AND joints>0"),('H',"period='1' AND frame%5!=0 AND joints>0")]:
            # LIMIT selection explicitly requests one example, not a complete population count.
            from defensive_intelligence.replay_index import _connect
            from contextlib import closing
            with closing(_connect(engine.index.database)) as db:
                ordinal=db.execute('SELECT ordinal FROM records WHERE '+where+' ORDER BY ordinal LIMIT 1').fetchone()[0]
            cases.append((label,engine.index.query('ordinal=?',(ordinal,))[0]))
        found=None
        for p in engine.index.periods():
            if p['period']=='unassigned':continue
            for start in range(p['first_frame'],p['last_frame']+1,1000):
                for row in engine.index.frames(p['period'],start,start+1000):
                    if row['frame']%5:continue
                    state=engine.state(row)
                    if any(player['xy_reference']['flag_difference'] for player in state['players']):found=row;break
                if found:break
            if found:break
        assert found;cases.append(('I',found))
        for period in ('1','2'):
            rows=engine.index.times(period,2700,2700.04)
            assert len(rows)==1;cases.append(('J-period-'+period,rows[0]))
    first_state=engine.state(cases[0][1]);pid=next(p['player_id'] for p in first_state['players'] if p['available_joints'])
    evidence=[]
    for label,row in cases:
        engine.cache.clear();engine.index.blocks.clear()
        state,cold=timed(lambda:engine.state(row));_,warm=timed(lambda:engine.state(row))
        svg,render=timed(lambda:collective_svg(state,PoseView(xy_overlay=True,quality=True)))
        (folder/f'{label}-collective.svg').write_text(svg,encoding='utf-8')
        player=next((p for p in state['players'] if p['available_joints']),None)
        details=dict(case=label,period=state['period'],frame=state['frame'],timestamp=state['timestamp'],
            phases=[p['index'] for p in state['context']['phases']],players=len(state['players']),joints=sum(p['available_joints'] for p in state['players']),
            synchronization=state['synchronization']['status'],flags_differ=sum(bool(p['xy_reference']['flag_difference']) for p in state['players']),
            cold_state_ms=cold*1000,warm_state_ms=warm*1000,collective_svg_ms=render*1000)
        if player:
            (folder/f'{label}-individual.svg').write_text(individual_svg(player),encoding='utf-8')
            fig,render3d=timed(lambda:skeleton_figure([dict(frame=state['frame'],timestamp=state['timestamp'],player=player)]))
            fig.write_html(folder/f'{label}-3d.html',include_plotlyjs=True)
            details.update(player_id=player['player_id'],individual_3d_ms=render3d*1000)
        evidence.append(f'<h2>{label}: period {state["period"]}, frame {state["frame"]}</h2><img src="{label}-collective.svg" width="100%">')
        report['cases'].append(details)
    if args.scope=='full':
        by={c['case']:c for c in report['cases']}
        assert by['A']['phases']==[4] and by['B']['phases']==[50] and by['C']['phases']==[397]
        assert by['E']['players']>0 and by['E']['joints']==0 and by['F']['players']==0
        assert by['G']['synchronization']=='verified' and by['H']['synchronization']=='pose_only' and by['I']['flags_differ']>0
        assert by['J-period-1']['frame']!=by['J-period-2']['frame']
    report['queries']=[]
    anchor=cases[0][1];start=anchor['clock_us']/1e6;period=anchor['period']
    for seconds in (5,15,30,60):
        rows,cold=timed(lambda:engine.index.times(period,start,start+seconds));_,warm=timed(lambda:engine.index.times(period,start,start+seconds))
        selected,player_seconds=timed(lambda:engine.index.player_times(period,pid,start,start+seconds))
        report['queries'].append(dict(seconds=seconds,frames=len(rows),cold_ms=cold*1000,warm_ms=warm*1000,player_ms=player_seconds*1000,player_frames=len(selected)))
    rows=engine.index.times(period,start,start+5)
    motion=engine.motion(rows,pid,8);figure,elapsed=timed(lambda:skeleton_figure(motion))
    figure.write_html(folder/'motion.html',include_plotlyjs=True);report['metrics']['motion_3d_seconds']=elapsed
    export=export_pose(engine,anchor,rows,PoseView(),root,player_id=pid)
    report['export']=str(export)
    (folder/'evidence.html').write_text('<html><body style="background:#13202b;color:white;font:18px sans-serif">'+''.join(evidence)+'</body></html>',encoding='utf-8')
    report['sources_after']={k:fingerprint(p) for k,p in sources.items() if p and p.is_file()}
    assert before==report['sources_after'];report['originals_unchanged']=True
    report['metrics']['process_peak']=peak_memory();report['passed']=True
    write_json_atomic(folder/'results.json',report)
    print(json.dumps(dict(folder=str(folder),passed=True,counts=[engine.index.meta['records'],engine.index.meta['joints']],cases=report['cases'],metrics=report['metrics']),indent=2))


if __name__=='__main__':main()
