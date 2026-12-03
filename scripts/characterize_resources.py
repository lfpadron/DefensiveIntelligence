"""Sequential bounded supervisor. Invoke one fresh normal or profiled run at a time."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
from resource_probe import PROJECT, difference, portable, save, snapshot


def terminate_owned(process):
    if process.poll() is not None: return
    if os.name == 'nt':
        subprocess.run(['taskkill', '/PID', str(process.pid), '/T', '/F'], capture_output=True, timeout=10)
    else: process.terminate()
    try: process.wait(timeout=10)
    except subprocess.TimeoutExpired: process.kill(); process.wait(timeout=5)


def supervise(command, output, deadline=180., ram_limit=1536*1024**2):
    """The worker creates its output and actual-Python PID handshake; never overwrite."""
    output = Path(output)
    if output.exists(): raise FileExistsError(output)
    process = subprocess.Popen(command, cwd=PROJECT, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    started = time.perf_counter(); samples = []; pid = None; reason = 'finished'; stdout = stderr = ''
    try:
        while process.poll() is None:
            if pid is None and (output/'pid.json').exists():
                try: pid = json.loads((output/'pid.json').read_text())['pid']
                except (ValueError, OSError): pass
            if pid:
                sample = snapshot(pid); sample['elapsed_seconds'] = time.perf_counter()-started; samples.append(sample)
                if sample['resident_bytes'] is not None and sample['resident_bytes'] > ram_limit:
                    reason = 'RAM_LIMIT_STOP'; break
            if time.perf_counter()-started > deadline: reason = 'TIME_LIMIT_STOP'; break
            time.sleep(.25)
    except KeyboardInterrupt:
        reason = 'USER_CANCELLED'
    finally:
        terminate_owned(process)
        rawout, rawerr = process.communicate(timeout=5)
        stdout = rawout.decode('utf-8', errors='replace'); stderr = rawerr.decode('utf-8', errors='replace')
        output.mkdir(parents=True, exist_ok=True)
        report = dict(launcher_pid=process.pid, actual_pid=pid, exit_code=process.returncode, reason=reason,
            terminated=True, wall_seconds=time.perf_counter()-started, interval_seconds=.25,
            ram_limit_bytes=ram_limit, deadline_seconds=deadline, samples=samples,
            totals=difference(samples[0], samples[-1]) if len(samples)>1 else None,
            stdout=portable(stdout), stderr=portable(stderr))
        save(output/'process.json', report)
    return report


def main():
    p = argparse.ArgumentParser(); p.add_argument('baseline', type=Path); p.add_argument('output', type=Path)
    p.add_argument('--profile', action='store_true'); p.add_argument('--presentation-only', action='store_true')
    a = p.parse_args()
    command = [sys.executable, str(PROJECT/'scripts/resource_workload.py'), str(a.baseline), str(a.output)]
    if a.profile: command.append('--profile')
    if a.presentation_only: command.append('--presentation-only')
    report = supervise(command, a.output)
    print(json.dumps({k:v for k,v in report.items() if k not in ('samples','stderr')}), flush=True)
    if report['stderr']: print(report['stderr'][-6000:])
    if report['reason'] != 'finished' or report['exit_code'] != 0: raise SystemExit(1)


if __name__ == '__main__': main()
