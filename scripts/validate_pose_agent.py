"""Drive the real local Streamlit agent API; no remote services or data downloads."""
import argparse
import json
from pathlib import Path
import time
import urllib.request


def nodes(node):
    yield node
    for child in node.get('children',[]):yield from nodes(child)


def main():
    parser=argparse.ArgumentParser();parser.add_argument('url');parser.add_argument('match_id')
    parser.add_argument('output',type=Path);parser.add_argument('--scope',default='sample',choices=['sample','full'])
    args=parser.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    protocol=json.load(urllib.request.urlopen(args.url+'/_stcore/agent/openapi.json'))
    assert protocol['info']['x-streamlit-agent-api']=='available'
    (args.output/'agent-openapi.json').write_text(json.dumps(protocol),encoding='utf-8')
    snapshot={};records=[]
    def request(label,**fields):
        nonlocal snapshot
        if snapshot:fields['session_id']=snapshot['session_id']
        start=time.perf_counter()
        req=urllib.request.Request(args.url+'/_stcore/agent/interact',data=json.dumps(fields).encode(),headers={'Content-Type':'application/json'})
        snapshot=json.load(urllib.request.urlopen(req,timeout=60))
        elapsed=time.perf_counter()-start
        exceptions=[n for n in nodes(snapshot.get('tree',{})) if n['type']=='exception']
        errors=[n for n in nodes(snapshot.get('tree',{})) if n['type']=='error']
        assert snapshot.get('status')=='ready' and not exceptions and not errors,(snapshot.get('status'),exceptions,errors)
        records.append(dict(action=label,seconds=elapsed,status=snapshot['status'],
            actions=snapshot['actions'],exceptions=exceptions,errors=errors,
            elements=[{k:v for k,v in n.items() if k!='children'} for n in nodes(snapshot['tree']) if n['type'] in ('caption','info','warning','markdown','metric','dataframe','image')]))
        (args.output/'agent-last-snapshot.json').write_text(json.dumps(snapshot,ensure_ascii=False),encoding='utf-8')
        print(label,round(elapsed,3),flush=True)
    def action(label):return next(a for a in snapshot['actions'] if a.get('label')==label)
    def set_value(label,value):request(label,widget_state={action(label)['key']:value})
    def click(label):request(label,trigger={'key':action(label)['key']})
    request('start')
    match=next(n for n in nodes(snapshot['tree']) if n.get('key')=='selected_match_id')
    label=next(v for v in match['props']['options'] if f'[{args.match_id}]' in v)
    set_value('Select match',label)
    set_value('Workspace','Match Replay, Body Pose & Tactical Explorer')
    set_value('Explorer view','Body Pose Explorer — F2.2')
    set_value('Body Pose source',args.scope)
    click('Open prepared Body Pose')
    if args.scope=='full':
        set_value('Pose sequence','Phase')
        phase=next(n for n in nodes(snapshot['tree']) if n.get('props',{}).get('label')=='Pose phase')
        candidate=next(v for v in phase['props']['options'] if v.startswith('4 ·'))
        set_value('Pose phase',candidate)
    click('Pose +1')
    set_value('Colour provider error',True)
    set_value('Collective pitch zoom',2.0)
    set_value('Pose view','Player skeleton (3D)')
    set_value('3D camera','Top (XY)')
    click('Reset 3D camera')
    set_value('Pose view','Player motion')
    click('Prepare pose exports')
    set_value('Explorer view','Match Replay — F2.1')
    click('Open local replay')
    click('Use shared Body Pose time')
    set_value('Explorer view','Body Pose Explorer — F2.2')
    set_value('Workspace','Data Quality Inspector')
    set_value('Quality view','Data Explorer')
    # The explorer defaults to the already-local small metadata file.
    click('Inspect selected file')
    set_value('Workspace','Match Replay, Body Pose & Tactical Explorer')
    result=dict(passed=True,scope=args.scope,steps=records)
    (args.output/'agent-results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print('PASS',len(records),'interactions')


if __name__=='__main__':main()
