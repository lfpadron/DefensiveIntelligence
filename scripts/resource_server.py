"""Own one temporary localhost server; sample and stop only its process tree."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time
from characterize_resources import terminate_owned
from resource_probe import PROJECT, external_output, portable, save, snapshot
sys.path.insert(0, str(PROJECT/'src'))
from defensive_intelligence.catalog import cache_root


def main():
    p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('output',type=Path);p.add_argument('--port',type=int,default=8507)
    a=p.parse_args();root=cache_root();out=external_output(a.output,root)
    command=[sys.executable,'-m','streamlit','run','scripts/resource_streamlit.py','--server.headless=true',
        '--server.address=127.0.0.1','--server.port='+str(a.port),'--server.enableAgentApi=true',
        '--browser.gatherUsageStats=false','--server.fileWatcherType=none','--server.agentSessionTTL=10',
        '--server.agentMaxSessions=2','--',str(a.baseline),str(out)]
    samples=[];started=time.perf_counter();reason='USER_STOP';pid=None
    with (out/'server.stdout.log').open('w',encoding='utf-8') as stdout, (out/'server.stderr.log').open('w',encoding='utf-8') as stderr:
        process=subprocess.Popen(command,cwd=PROJECT,stdout=stdout,stderr=stderr)
        save(out/'launcher.json',dict(pid=process.pid,port=a.port))
        print('Temporary localhost server started; use stop-request.json for owned cleanup.',flush=True)
        try:
            while process.poll() is None and not (out/'stop-request.json').exists():
                if (out/'server-pid.json').exists():
                    try:pid=json.loads((out/'server-pid.json').read_text())['pid']
                    except (ValueError,OSError):pass
                if pid:
                    s=snapshot(pid);s['elapsed_seconds']=time.perf_counter()-started;samples.append(s)
                    if s['resident_bytes'] is not None and s['resident_bytes']>1536*1024**2:
                        reason='RAM_LIMIT_STOP';break
                if time.perf_counter()-started>1200:reason='TIME_LIMIT_STOP';break
                time.sleep(.25)
        except KeyboardInterrupt:reason='CANCELLED'
        finally:terminate_owned(process)
    for name in ('server.stdout.log','server.stderr.log'):
        path=out/name;path.write_text(portable(path.read_text(encoding='utf-8'),root),encoding='utf-8')
    save(out/'server-process.json',dict(launcher_pid=process.pid,actual_pid=pid,exit_code=process.returncode,
        stopped=True,reason=reason,wall_seconds=time.perf_counter()-started,samples=samples),root)
    print(dict(stopped=True,reason=reason,samples=len(samples)),flush=True)


if __name__=='__main__':main()
