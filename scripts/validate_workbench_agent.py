"""Actual Streamlit requests, with separate client/server memory and console checks."""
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
    protocol=json.load(urllib.request.urlopen(args.url+'/_stcore/agent/openapi.json'));assert protocol['info']['x-streamlit-agent-api']=='available'
    snapshot={};steps=[];sessions=[];log=args.output.parent/'streamlit.stderr.log'
    def request(label,**fields):
        nonlocal snapshot
        if snapshot:fields['session_id']=snapshot['session_id']
        t=time.perf_counter();req=urllib.request.Request(args.url+'/_stcore/agent/interact',data=json.dumps(fields).encode(),headers={'Content-Type':'application/json'})
        snapshot=json.load(urllib.request.urlopen(req,timeout=60))
        errors=[n for n in nodes(snapshot.get('tree',{})) if n['type'] in ('error','exception')]
        (args.output/'last-snapshot.json').write_text(json.dumps(snapshot),encoding='utf-8')
        assert snapshot.get('status')=='ready' and not errors,(label,errors)
        steps.append(dict(action=label,seconds=time.perf_counter()-t,server=memory_snapshot(args.server_pid),client=memory_snapshot()))
        text=log.read_text(encoding='utf-8');assert not any(t in text for t in ('Traceback','created with a default value','Serialization of dataframe')),(label,text[-2000:])
        print(label,flush=True);(args.output/'progress.json').write_text(json.dumps(dict(steps=steps,session_id=snapshot['session_id']),indent=2),encoding='utf-8')
    def action(label):return next(a for a in snapshot['actions'] if a.get('label')==label)
    def options(label):return next(n['props']['options'] for n in nodes(snapshot['tree']) if n.get('props',{}).get('label')==label)
    def change(label,value):request(label,widget_state={action(label)['key']:value})
    def click(label):request(label,trigger={'key':action(label)['key']})
    for session in range(2):
        snapshot={};request('Initial session '+str(session));sessions.append(snapshot['session_id'])
        change('Select match',next(x for x in options('Select match') if '['+data['match_id']+']' in x))
        change('Workspace','Match Replay, Body Pose & Tactical Explorer');change('Explorer view','Tactical Episode Explorer — F2.3')
        click('Open catalog for Defensive Shape');change('Select episode',next(x for x in options('Select episode') if x.startswith('Phase 4 ·')))
        change('Seconds before','2');change('Seconds after','3');click('Open Tactical Workbench')
        click('Open existing Pose window');click('List existing Workbench results')
        for engine,key in data['keys'].items():
            label=engine.title()+' Workbench result';change(label,next(x for x in options(label) if key[:12] in x))
        click('Load chosen Workbench evidence')
        for round_number in range(3):
            change('Key moment',next(x for x in options('Key moment') if 'Representative peak' in x and 'xy 296' in x))
            click('Go to selected key moment')
            change('Workbench player',next(x for x in options('Workbench player') if str(data['cases']['F']['player_id']) in x))
            change('Region preset','Central third');click('Apply region preset')
            for view in ('Tactical View','Orientation View','Regional Pose View','Individual Analysis','Regional Pose View','Tactical View'):
                change('Perspective',view)
                assert 'Requested 28.600s' in json.dumps(snapshot)
            click('Play');time.sleep(.7);request('Playback timer sample');click('Pause')
            captions=[n.get('props',{}).get('body') for n in nodes(snapshot['tree']) if n['type']=='caption'];steps[-1]['playback']=captions
            click('Next frame');click('Previous frame');click('Reset zoom');click('Return to full pitch')
            change('Show contextual analytics',True)
            for view in ('Anatomy','Recovery Fingerprint','Readiness Matrix','Observation details','Contextual metric'):change('Analytics view',view)
            change('Show contextual analytics',False)
            click('Return to origin');assert 'Tactical Episode Explorer' in json.dumps(snapshot);click('Back to Tactical Workbench')
        click('Export Workbench snapshot')
        # Populate the existing integrated model, then test every existing engine handoff.
        click('Open episode evidence');click('Open existing episode evidence');click('List saved episode results')
        for engine,key in data['keys'].items():
            label=engine.title()+' executed result';change(label,next(x for x in options(label) if key[:12] in x))
        click('Load selected episode results')
        click('Open Tactical Workbench');click('Return to origin')
        for target in ('Defensive Breakdown','Defensive Recovery','Defensive Readiness'):
            click('Open '+target);click('Open Tactical Workbench');click('Return to origin');click('Back to Defensive Episode Intelligence')
        click('Back to Tactical Workbench');click('Release Workbench references')
    (args.output/'agent-results.json').write_text(json.dumps(dict(passed=True,steps=steps,sessions=sessions,analysis_actions=0),indent=2),encoding='utf-8')
    print(json.dumps(dict(passed=True,steps=len(steps))))


if __name__=='__main__':main()
