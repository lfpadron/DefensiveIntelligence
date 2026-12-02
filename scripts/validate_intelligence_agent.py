"""Real server interaction evidence; no analysis buttons or data transfers."""
import argparse
import json
from pathlib import Path
import sys
import time
import urllib.request
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from defensive_intelligence.intelligence_memory import memory_snapshot
from validate_pose_agent import nodes


def main():
    p=argparse.ArgumentParser();p.add_argument('url');p.add_argument('validation',type=Path);p.add_argument('server_pid',type=int);p.add_argument('output',type=Path)
    args=p.parse_args();args.output.mkdir(parents=True,exist_ok=True);data=json.loads(args.validation.read_text(encoding='utf-8'))
    protocol=json.load(urllib.request.urlopen(args.url+'/_stcore/agent/openapi.json'))
    assert protocol['info']['x-streamlit-agent-api']=='available';(args.output/'openapi.json').write_text(json.dumps(protocol),encoding='utf-8')
    snapshot={};steps=[]
    def request(label,**fields):
        nonlocal snapshot
        if snapshot:fields['session_id']=snapshot['session_id']
        t=time.perf_counter();req=urllib.request.Request(args.url+'/_stcore/agent/interact',data=json.dumps(fields).encode(),headers={'Content-Type':'application/json'})
        snapshot=json.load(urllib.request.urlopen(req,timeout=60))
        errors=[n for n in nodes(snapshot.get('tree',{})) if n['type'] in ('error','exception')]
        (args.output/'last-snapshot.json').write_text(json.dumps(snapshot),encoding='utf-8')
        assert snapshot.get('status')=='ready' and not errors,(label,errors)
        steps.append(dict(action=label,seconds=time.perf_counter()-t,server=memory_snapshot(args.server_pid),validation=memory_snapshot()))
        log=args.output.parent/'streamlit-final.stderr.log'
        log_text=log.read_text(encoding='utf-8')
        assert not any(text in log_text for text in ('Traceback','created with a default value','Serialization of dataframe')),label
        print(label,flush=True)
        (args.output/'progress.json').write_text(json.dumps(dict(steps=steps,session_id=snapshot['session_id']),indent=2),encoding='utf-8')
    def action(label):return next(a for a in snapshot['actions'] if a.get('label')==label)
    def element(label):return next(n for n in nodes(snapshot['tree']) if n.get('props',{}).get('label')==label)
    def options(label):return element(label)['props']['options']
    def change(label,value):request(label,widget_state={action(label)['key']:value})
    def click(label):request(label,trigger={'key':action(label)['key']})
    request('Initial')
    change('Select match',next(x for x in options('Select match') if '['+data['match_id']+']' in x))
    change('Workspace','Match Replay, Body Pose & Tactical Explorer');change('Explorer view','Tactical Episode Explorer — F2.3')
    click('Open catalog for Defensive Shape');change('Select episode',next(x for x in options('Select episode') if x.startswith('Phase 4 ·')))
    change('Seconds before','2');change('Seconds after','3');click('Open Defensive Episode Intelligence');click('Open existing episode evidence');click('List saved episode results')
    for engine,key in data['cases']['A']['keys'].items():change(engine.title()+' executed result',next(x for x in options(engine.title()+' executed result') if key[:12] in x))
    click('Load selected episode results')
    for view in ('Shape','Breakdown','Recovery','Readiness','Observation Quality & Provenance','Overview'):
        change('Episode intelligence view',view)
        if view=='Recovery':
            for v in ('Recovery Timing','Stability','Observation Quality','Recovery Magnitude'):change('Fingerprint view',v)
        if view=='Readiness':
            change('Prior orientation domain','directional');change('Prior orientation domain','axial')
            change('Subsequent movement metric','net_displacement_m');change('Subsequent movement metric','seconds_to_confirmation')
            eligible=next(p for p in data['cases']['E']['points'] if p['plot_eligible'])
            change('Evidence player',str(eligible['player_id']));click('Select player evidence')
    change('Key moment',next(x for x in options('Key moment') if 'Representative peak' in x and 'xy 296' in x));click('Use selected moment')
    click('Prepare integrated episode exports')
    for target in ('Defensive Shape','Defensive Breakdown','Defensive Recovery','Defensive Readiness','Body Pose Explorer','Match Replay'):
        click('Open '+target)
        click('Back to Defensive Episode Intelligence')
    # Explicit candidate selection refreshes projections only, never engines.
    change('Episode candidate context',data['cases']['B']['candidate']);click('Load selected episode results')
    # Literal integrated route, in addition to the return-path checks above.
    click('Open Defensive Shape');change('Defensive view','Defensive Breakdown — F3.2')
    click('Open Defensive Recovery');click('Open Defensive Readiness')
    click('Open in Body Pose Explorer');change('Explorer view','Match Replay — F2.1');click('Back to Defensive Episode Intelligence')
    assert 'margins 2/3s' in json.dumps(snapshot)
    click('Open Tactical Episode Explorer');click('Back to Defensive Episode Intelligence')
    change('Episode intelligence view','Readiness')
    click('Release integrated session references')
    (args.output/'agent-results.json').write_text(json.dumps(dict(passed=True,steps=steps,session_id=snapshot['session_id'],analysis_actions=0),indent=2),encoding='utf-8')
    print(json.dumps(dict(passed=True,steps=len(steps))))


if __name__=='__main__':main()
