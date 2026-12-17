"""Optional one-shot portable subprocess. No service, network calls or Streamlit dependency."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from uuid import uuid4

from .catalog import cache_path, write_json_atomic
from .pose_replay_engine import prepare_pose_cache


def launch(mid, scope, manifest, tree, root):
    folder=cache_path('derived/pose-replay-jobs/'+uuid4().hex,root);folder.mkdir(parents=True)
    request=folder/'request.json'
    write_json_atomic(request,dict(match_id=str(mid),scope=scope,manifest=manifest,tree=tree,root=str(root)))
    write_json_atomic(folder/'status.json',dict(state='queued',complete=False,heartbeat=time.time()))
    env=os.environ.copy()
    if getattr(sys, 'frozen', False):
        # Jobs can outlive the desktop window. Give the worker its own extraction.
        env['PYINSTALLER_RESET_ENVIRONMENT'] = '1'
    else:
        env['PYTHONPATH']=str(Path(__file__).resolve().parents[1])+os.pathsep+env.get('PYTHONPATH','')
    flags=subprocess.CREATE_NO_WINDOW if os.name=='nt' else 0
    with (folder/'worker.log').open('ab') as log:
        child=subprocess.Popen([sys.executable,'-m','defensive_intelligence.pose_worker',str(request)],
            stdin=subprocess.DEVNULL,stdout=log,stderr=log,env=env,creationflags=flags,start_new_session=os.name!='nt')
    write_json_atomic(folder/'process.json',dict(pid=child.pid))
    return folder


def run(request):
    folder=request.parent; args=json.loads(request.read_text(encoding='utf-8'))
    def progress(value): write_json_atomic(folder/'status.json',value)
    try:
        access,metrics=prepare_pose_cache(args['match_id'],args['scope'],args['manifest'],args['tree'],Path(args['root']),
            progress=progress,cancel=lambda:(folder/'cancel').exists())
        progress(dict(state='complete',complete=True,heartbeat=time.time(),metrics=metrics,
                      frames=access.meta['records'],joints=access.meta['joints'],database=str(access.database)))
    except BaseException as exc:
        progress(dict(state='cancelled' if isinstance(exc,InterruptedError) else 'failed',complete=False,
                      heartbeat=time.time(),error=str(exc)))
        raise


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('request',type=Path)
    run(parser.parse_args().request)
