"""Two sequential real Streamlit sessions, three rounds each; no browser claims."""
import argparse
import json
from pathlib import Path
import time
import urllib.error
import urllib.request
from urllib.parse import urlparse
from resource_probe import difference, save, snapshot
from validate_pose_agent import nodes


def main():
    p=argparse.ArgumentParser();p.add_argument('url');p.add_argument('baseline',type=Path);p.add_argument('output',type=Path)
    a=p.parse_args();baseline=json.loads(a.baseline.read_text(encoding='utf-8'));steps=[];state={};pid=None;rounds=[];sessions=[]
    if urlparse(a.url).hostname not in ('127.0.0.1','localhost','::1'):
        raise ValueError('Diagnostics may contact only the temporary localhost server')
    protocol=json.load(urllib.request.urlopen(a.url+'/_stcore/agent/openapi.json'))
    assert protocol['info']['x-streamlit-agent-api']=='available'
    save(a.output/'agent-protocol.json',protocol)
    def request(label,**fields):
        nonlocal state,pid
        if state:fields['session_id']=state['session_id']
        before=snapshot(pid) if pid else None;started=time.perf_counter()
        req=urllib.request.Request(a.url+'/_stcore/agent/interact',data=json.dumps(fields).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(req,timeout=60) as response:payload=response.read()
        elapsed=time.perf_counter()-started;state=json.loads(payload)
        errors=[n for n in nodes(state.get('tree',{})) if n['type'] in ('exception','error')]
        save(a.output/'last-agent-snapshot.json',state)
        assert state.get('status')=='ready' and not errors,(label,errors)
        pid=json.loads((a.output/'server-pid.json').read_text())['pid'];after=snapshot(pid)
        steps.append(dict(action=label,http_seconds=elapsed,response_bytes=len(payload),server=after,
            resource_delta=difference(before,after) if before else None,client=snapshot(),session=len(sessions),
            captions=[n.get('props',{}).get('body') for n in nodes(state['tree']) if n['type']=='caption' and
                      any(s in str(n.get('props',{}).get('body','')) for s in ('Requested','measured server updates'))]))
        log=(a.output/'server.stderr.log').read_text(encoding='utf-8')
        assert not any(word in log for word in ('Traceback','created with a default value','Serialization of dataframe')),log[-2000:]
        save(a.output/'agent-progress.json',dict(steps=steps,rounds=rounds))
    def action(label):return next(x for x in state['actions'] if x['label']==label)
    def options(label):return next(n['props']['options'] for n in nodes(state['tree']) if n.get('props',{}).get('label')==label)
    def change(label,value):request(label,widget_state={action(label)['key']:value})
    def click(label):request(label,trigger={'key':action(label)['key']})
    def reload_results():
        click('List existing Workbench results')
        for engine,key in baseline['keys'].items():
            label=engine.title()+' Workbench result';change(label,next(x for x in options(label) if key[:12] in x))
        click('Load chosen Workbench evidence')
    for session in range(2):
        state={};request('Initial session');sessions.append(state['session_id'])
        for number in range(3):
            before=snapshot(pid);started=time.perf_counter()
            if number:reload_results()
            moment=baseline['cases']['B']['Representative peak']['key_moment']
            original_tag=f"{moment['frame_domain']} {moment['frame']}"
            change('Key moment',next(x for x in options('Key moment') if 'Representative peak' in x and original_tag in x))
            click('Go to selected key moment')
            change('Workbench player',next(x for x in options('Workbench player') if str(baseline['cases']['F']['player_id']) in x))
            change('Region preset','Central third');click('Apply region preset');change('Zoom to selected region',True)
            for view in ('Tactical View','Orientation View','Regional Pose View','Individual Analysis'):change('Perspective',view)
            assert '1.0' in options('Playback speed')
            change('Playback speed','1.0')
            click('Play');time.sleep(.7);request('Playback timer sample');click('Pause')
            change('Show contextual analytics',True)
            for graph in ('Anatomy','Recovery Fingerprint','Readiness Matrix'):change('Analytics view',graph)
            change('Show contextual analytics',False);click('Reset zoom')
            click('Return to origin');click('Back to Tactical Workbench')
            loaded=snapshot(pid);click('Release Workbench references');released=snapshot(pid)
            rounds.append(dict(session=session,round=number,wall_seconds=time.perf_counter()-started,before=before,
                loaded=loaded,after_release=released))
            print('Session',session,'round',number,'finished',flush=True)
        before=snapshot(pid);old_id=state['session_id'];time.sleep(12)
        req=urllib.request.Request(a.url+'/_stcore/agent/interact',data=json.dumps(dict(session_id=old_id)).encode(),headers={'Content-Type':'application/json'})
        try:
            response=json.load(urllib.request.urlopen(req,timeout=30));raise AssertionError(('Session did not expire',response.get('status')))
        except urllib.error.HTTPError as error:
            response=json.load(error);assert response.get('error',{}).get('code')=='unknown_session',response
        steps.append(dict(action='Session expired by diagnostic TTL',session=session,before=before,server=snapshot(pid)))
    save(a.output/'agent-results.json',dict(passed=True,steps=steps,rounds=rounds,sessions=sessions,
        ttl_seconds=10,closures_verified=2,analysis_actions=0,concurrent_active_scenarios=1))
    print(dict(passed=True,steps=len(steps),rounds=len(rounds)),flush=True)


if __name__=='__main__':main()
