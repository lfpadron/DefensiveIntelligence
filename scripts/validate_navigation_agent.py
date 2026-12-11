"""Bounded local UI inspection helper; no acquisition or analytical actions.

Import Client with an explicit localhost URL and external evidence directory.
This is not browser/visual evidence and never seeds application session state.
"""
import json
from pathlib import Path
import time
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from resource_probe import save


def nodes(node):
    yield node
    for child in node.get('children', []):
        yield from nodes(child)


class Client:
    def __init__(self, url, output, data_root):
        if urlparse(url).hostname not in ('127.0.0.1', 'localhost', '::1'):
            raise ValueError('Only an explicitly started localhost instance is allowed')
        self.url=url.rstrip('/');self.output=Path(output);self.data_root=data_root
        self.state=json.loads((self.output/'agent-last.json').read_text(encoding='utf-8'))
        progress=self.output/'agent-progress.json'
        self.steps=json.loads(progress.read_text(encoding='utf-8')) if progress.is_file() else []

    def node(self,label):
        matches=[n for n in nodes(self.state['tree']) if n.get('props',{}).get('label')==label and n.get('key')]
        if len(matches)!=1:raise ValueError((label,'Expected one current widget',len(matches)))
        return matches[0]

    def options(self,label):return self.node(label)['props']['options']

    def option(self,label,contains):
        matches=[value for value in self.options(label) if contains in value]
        if len(matches)!=1:raise ValueError((label,contains,matches))
        return matches[0]

    def request(self,label,**fields):
        fields['session_id']=self.state['session_id'];started=time.perf_counter()
        log_path=self.output/'server.stderr.log'
        log_offset=log_path.stat().st_size
        request=Request(self.url+'/_stcore/agent/interact',data=json.dumps(fields).encode(),headers={'Content-Type':'application/json'})
        with urlopen(request,timeout=60) as response:self.state=json.load(response)
        save(self.output/'agent-last.json',self.state,self.data_root)
        errors=[n for n in nodes(self.state.get('tree',{})) if n['type']=='exception']
        if self.state.get('status')!='ready' or errors:raise RuntimeError((label,errors,self.state.get('status')))
        with log_path.open('rb') as stream:
            stream.seek(log_offset)
            log=stream.read().decode('utf-8',errors='replace')
        if 'Traceback' in log:raise RuntimeError('Server traceback: '+log[-2000:])
        self.steps.append(dict(action=label,seconds=time.perf_counter()-started,status='ready',
            controls=[dict(type=n['type'],key=n.get('key'),props=n.get('props',{}),value=n.get('value'))
                for n in nodes(self.state['tree']) if n.get('key') or n['type']=='expander'],
            notices=[n.get('props',{}).get('body') for n in nodes(self.state['tree']) if n['type'] in ('error','warning','info')]))
        save(self.output/'agent-progress.json',self.steps,self.data_root)
        save(self.output/'agent-snapshots'/f'{len(self.steps):03d}.json',self.state,self.data_root)
        print(json.dumps(dict(step=len(self.steps),action=label,seconds=round(self.steps[-1]['seconds'],3),notices=self.steps[-1]['notices']),ensure_ascii=False),flush=True)

    def change(self,label,value):
        widget=self.node(label)
        if widget['props'].get('disabled'):raise ValueError('Disabled: '+label)
        if widget['props'].get('options') and value not in widget['props']['options']:raise ValueError('Not an observed option: '+str(value))
        self.request(label+' = '+str(value),widget_state={widget['key']:value})

    def click(self,label):
        forbidden=('download','analyze','calculate','detect breakdown','refresh online',
                   'prepare local pose cache','confirm extended shared')
        if any(word in label.lower() for word in forbidden):raise ValueError('Outside UX-003 actions: '+label)
        widget=self.node(label)
        if widget['props'].get('disabled'):raise ValueError('Disabled: '+label)
        self.request(label,trigger={'key':widget['key']})

    def summary(self):
        return dict(status=self.state['status'],actions=self.state['actions'],
            selections=[dict(label=n['props']['label'],value=n.get('value'),options=n['props'].get('options'))
                for n in nodes(self.state['tree']) if n['type'] in ('selectbox','segmented_control')],
            notices=[n.get('props',{}).get('body') for n in nodes(self.state['tree']) if n['type'] in ('error','warning','info')])
