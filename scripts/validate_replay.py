"""Local-only F2.1 validation. Explicit case IDs are validation parameters, not engine rules."""
import argparse
import json
from pathlib import Path
import statistics
import sys
import time

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from defensive_intelligence.catalog import cache_root, load_catalog, write_json_atomic, local_path
from defensive_intelligence.quality import fingerprint, utc_now
from defensive_intelligence.replay_engine import open_replay
from defensive_intelligence.replay_graphics import ViewConfig, render_svg
from defensive_intelligence.replay_exports import export_replay
from defensive_intelligence.tracking_quality import peak_memory


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--match',required=True)
    parser.add_argument('--phase-a',type=int,required=True)
    parser.add_argument('--phase-b',type=int,required=True)
    parser.add_argument('--phase-c',type=int,required=True)
    args=parser.parse_args()
    root=cache_root()
    # Require a local catalog: do not permit load_catalog's initial network fallback.
    if not (root/'metadata/catalog.json').is_file(): raise ValueError('Local coherent catalog required')
    _,manifest,tree,_=load_catalog(root)
    engine=open_replay(args.match,manifest,tree,root)
    folder=root/'derived/replay-validation'/utc_now().replace(':','').replace('.','')
    folder.mkdir(parents=True)
    results=dict(match_id=args.match,created_at_utc=utc_now(),preparation=engine.metrics,cases={},performance={},quality_reused=list(engine.quality))
    from defensive_intelligence.replay_index import ensure_index
    _,results['fresh_index_build']=ensure_index(engine.index.source,args.match,engine.sources['tracking'],folder/'cold-index-check')
    phases=engine.context.phases
    cases={}
    for label,index in [('A',args.phase_a),('B',args.phase_b),('C',args.phase_c)]:
        phase=next(p for p in phases if p['index']==index)
        rows=engine.index.phase(phase)
        assert len(rows)==phase['frame_end']-phase['frame_start']
        assert all(r['period']==str(phase['period']) for r in rows)
        cases[label]=(rows,phase)
    for phase in phases:
        if phase['defensive_phase'] not in ('medium_block','low_block') or not phase['interval_valid']: continue
        rows=engine.index.phase(phase)
        coverage=sum(r['players']>=20 and r['ball'] for r in rows)/len(rows) if rows else 0
        if len(rows)>=50 and coverage>=.95:
            cases['D']=(rows,phase);break
    # Query sparse descriptors directly, without reading every tracking payload.
    # SQL aggregate locates one real empty interval; bounded payload retrieval follows.
    from contextlib import closing
    from defensive_intelligence.replay_index import _connect
    with closing(_connect(engine.index.database)) as db:
        first=dict(db.execute("SELECT * FROM records WHERE players=0 AND ball=0 AND period<>'unassigned' ORDER BY ordinal LIMIT 1").fetchone())
    empty=engine.index.frames(first['period'],first['frame'],first['frame']+10)
    empty=[r for r in empty if r['players']==0 and r['ball']==0]
    cases['E']=(empty,None)
    for label,(rows,phase) in cases.items():
        assert rows
        states=[engine.state(r) for r in rows]
        if label=='E':
            assert all(not s['players'] and s['ball']['xy'] is None for s in states)
            assert all(engine.trails(r)==[] for r in rows)
        row=rows[len(rows)//2];state=engine.state(row)
        config=ViewConfig(numbers=True,player_trails=True,ball_trail=True)
        artifact=export_replay(engine,row,rows,config,root)
        (folder/f'case-{label}.svg').write_text(render_svg(state,config,engine.trails(row)),encoding='utf-8')
        results['cases'][label]=dict(phase=phase,records=len(rows),first=rows[0],last=rows[-1],selected=row,
            observed_players=state['quality']['observed'],ball_available=state['ball']['xy'] is not None,
            usable_frame_fraction=sum(r['players']>=20 and r['ball'] for r in rows)/len(rows),exports=str(artifact.relative_to(root)))
    periods=[p for p in engine.index.periods() if p['period']!='unassigned']
    lower=max(periods[0]['first_us'],periods[1]['first_us'])/1e6
    upper=min(periods[0]['last_us'],periods[1]['last_us'])/1e6
    assert upper>lower
    results['cases']['F']=dict(overlapping_clock_seconds=[lower,upper],periods={})
    for period in periods[:2]:
        rows=engine.index.times(period['period'],lower,lower+1)
        assert rows and all(r['period']==period['period'] for r in rows)
        state=engine.state(rows[0])
        assert all(str(p['period'])==period['period'] for p in state['context']['phases'])
        (folder/f"case-F-period-{period['period']}.svg").write_text(render_svg(state),encoding='utf-8')
        results['cases']['F']['periods'][period['period']]=dict(frame=state['frame'],timestamp=state['timestamp'],phases=state['context']['phases'])
    engine.cache.clear();row=cases['A'][0][0]
    start=time.perf_counter();engine.state(row);cold=time.perf_counter()-start
    times=[]
    for _ in range(100):
        start=time.perf_counter();engine.state(row);times.append(time.perf_counter()-start)
    results['performance']['frame_seconds']=dict(application_cache_cold=cold,warm_median=statistics.median(times))
    for duration in (5,15,30,60):
        engine.cache.clear();samples=[]
        for run in range(2):
            start=time.perf_counter();rows=engine.index.times(1,27.1,27.1+duration)
            query=time.perf_counter()-start
            start=time.perf_counter()
            for r in rows: engine.state(r)
            samples.append(dict(query_seconds=query,decode_state_seconds=time.perf_counter()-start,records=len(rows),cache_entries=len(engine.cache)))
        results['performance'][f'sequence_{duration}s']=dict(cold=samples[0],repeat=samples[1])
    samples=[]
    for _ in range(100):
        start=time.perf_counter();render_svg(engine.state(row));samples.append(time.perf_counter()-start)
    results['performance']['svg_generation_median_seconds']=statistics.median(samples)
    results['performance']['peak_memory']=peak_memory()
    results['performance']['cache_definition']='Cold = empty application LRU; OS filesystem cache not purged. LRU bound 512 records. SVG CPU generation is not browser paint FPS.'
    results['originals_unchanged']=all(fingerprint(local_path(args.match,k,manifest,root))['sha256']==engine.sources[k]['sha256'] for k in engine.sources)
    assert results['originals_unchanged']
    results['sources']=engine.sources
    names=['A','B','C','D','E','F-period-1','F-period-2']
    cards=''.join(f'<section><h2>Case {name}</h2><img src="case-{name}.svg" alt="Replay validation case {name}"></section>' for name in names)
    (folder/'evidence.html').write_text('<!doctype html><meta charset="utf-8"><title>F2.1 replay validation</title>'
        '<style>body{font:16px sans-serif;background:#111b20;color:white;margin:20px}section{margin:20px 0}img{width:100%;max-width:1000px}h2{font-size:18px}</style>'
        '<h1>F2.1 · Local replay evidence</h1><p>Original XY metres · no interpolation · eligibility Unverified</p>'+cards,encoding='utf-8')
    write_json_atomic(folder/'results.json',results)
    print(json.dumps(dict(folder=str(folder),preparation=results['preparation'],performance=results['performance'],cases={k:v.get('records') for k,v in results['cases'].items()},quality_reused=results['quality_reused']),indent=2))


if __name__=='__main__': main()
