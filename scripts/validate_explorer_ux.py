"""Real HTTP smoke for visible skeleton controls and shared official moments."""
import argparse
import json
from pathlib import Path
import urllib.request
from validate_pose_agent import nodes


def main():
    p=argparse.ArgumentParser();p.add_argument('url');p.add_argument('match_id');p.add_argument('output',type=Path)
    args=p.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    protocol=json.load(urllib.request.urlopen(args.url+'/_stcore/agent/openapi.json'))
    assert protocol['info']['x-streamlit-agent-api']=='available'
    (args.output/'openapi.json').write_text(json.dumps(protocol),encoding='utf-8')
    snapshot={};steps=[]
    def request(label,**fields):
        nonlocal snapshot
        if snapshot:fields['session_id']=snapshot['session_id']
        req=urllib.request.Request(args.url+'/_stcore/agent/interact',data=json.dumps(fields).encode(),headers={'Content-Type':'application/json'})
        snapshot=json.load(urllib.request.urlopen(req,timeout=60))
        errors=[n for n in nodes(snapshot.get('tree',{})) if n['type'] in ('exception','error')]
        assert snapshot.get('status')=='ready' and not errors,(label,errors)
        elements=[{k:v for k,v in n.items() if k!='children'} for n in nodes(snapshot['tree']) if n['type'] in ('info','warning','caption','markdown')]
        steps.append(dict(action=label,status=snapshot['status'],elements=elements))
        (args.output/'last-snapshot.json').write_text(json.dumps(snapshot),encoding='utf-8')
        print(label,flush=True)
    def action(label):return next(a for a in snapshot['actions'] if a.get('label')==label)
    def set_value(label,value):request(label,widget_state={action(label)['key']:value})
    def click(label):request(label,trigger={'key':action(label)['key']})
    def options(label):return next(n['props']['options'] for n in nodes(snapshot['tree']) if n.get('props',{}).get('label')==label)
    def has_chart():return any(n['type']=='plotly_chart' for n in nodes(snapshot['tree']))
    def shared_caption():
        values=[str(n.get('props',{}).get('body','')) for n in nodes(snapshot['tree']) if n['type']=='info']
        return next(x for x in values if 'Shared episode' in x)
    request('start');set_value('Select match',next(v for v in options('Select match') if '['+args.match_id+']' in v))
    set_value('Workspace','Match Replay, Body Pose & Tactical Explorer')
    set_value('Explorer view','Body Pose Explorer — F2.2')
    assert options('Pose view')==['Player skeleton (3D)','Full pitch','Player motion']
    set_value('Body Pose source','full');click('Open prepared Body Pose');assert has_chart()
    moment_count=len(options('Select moment'));assert moment_count>0
    first=options('Select moment')[0];click('Open selected moment')
    pose_caption=shared_caption();assert 'before/after 5/5s' in pose_caption and has_chart()
    set_value('Pose view','Full pitch');assert any(n['type']=='image' for n in nodes(snapshot['tree']))
    set_value('Pose view','Player skeleton (3D)');assert has_chart()
    set_value('Explorer view','Match Replay — F2.1');click('Open local replay')
    assert shared_caption()==pose_caption and options('Select moment')[0]==first
    set_value('Moment list','Player possessions');click('Open selected moment')
    event_caption=shared_caption();assert 'before/after 5/5s' in event_caption
    set_value('Explorer view','Body Pose Explorer — F2.2');assert shared_caption()==event_caption
    # The first possession can be instantaneous. The real interval still has exact padding.
    click('Release shared episode');set_value('Moment list','Defensive transitions & quick breaks')
    click('Open selected moment');assert has_chart()
    result=dict(passed=True,moment_count=moment_count,first_moment=first,phase_caption=pose_caption,
        event_caption=event_caption,steps=steps)
    (args.output/'results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS',len(steps),'interactions;',moment_count,'official defensive moments')


if __name__=='__main__':main()
