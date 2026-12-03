"""Bounded paired export measurement; exact same historical result and table bytes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import types
from resource_probe import PROJECT,Recorder,external_output,save,canonical
from characterize_resources import supervise
sys.path.insert(0,str(PROJECT/'src'))


def worker(a):
    from defensive_intelligence.catalog import cache_root
    from defensive_intelligence.artifact_contracts import checksum
    from defensive_intelligence.readiness_exports import export_readiness
    root=cache_root();out=external_output(a.output,root);save(out/'pid.json',dict(pid=os.getpid()))
    baseline=json.loads(a.baseline.read_text(encoding='utf-8'));key=baseline['keys']['readiness']
    source=root/'derived/defensive-readiness'/key/'analysis.json'
    receipt=json.loads((source.parent/'manifest.json').read_text(encoding='utf-8'))
    assert checksum(source)==receipt['sha256']
    result=json.loads(source.read_text(encoding='utf-8'));original=canonical(result)
    code=subprocess.check_output(['git','show',a.reference_commit+':src/defensive_intelligence/readiness_exports.py'],cwd=PROJECT)
    legacy=types.ModuleType('defensive_intelligence._baseline_export');legacy.__package__='defensive_intelligence'
    exec(compile(code,'baseline_readiness_exports.py','exec'),legacy.__dict__)
    rec=Recorder()
    with rec.stage('before.same_historical_export'):before=legacy.export_readiness(result,out/'before')
    with rec.stage('after.same_historical_export'):after=export_readiness(result,out/'after',source_root=root)
    old=json.loads((before/'manifest.json').read_text(encoding='utf-8'));new=json.loads((after/'manifest.json').read_text(encoding='utf-8'))
    assert old['files']==new['files'] and canonical(result)==original
    portable=new['portable_artifact'];assert 'by_frame' not in json.loads((root/portable['logical_path']).read_text(encoding='utf-8'))['payload']
    report=dict(passed=True,reference_commit=a.reference_commit,baseline_implementation_sha256=hashlib.sha256(code).hexdigest(),
        same_scientific_table_and_configuration_checksums=True,scientific_payload_unchanged=True,stages=rec.rows,
        portable_provenance_bytes=(root/portable['logical_path']).stat().st_size,
        directory_bytes={name:sum(p.stat().st_size for p in (out/name).rglob('*') if p.is_file()) for name in ('before','after')})
    save(out/'comparison.json',report,root);print(json.dumps(dict(passed=True,portable_bytes=report['portable_provenance_bytes'])))


def main():
    p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('output',type=Path);p.add_argument('--reference-commit',required=True);p.add_argument('--worker',action='store_true');a=p.parse_args()
    if a.worker:return worker(a)
    r=supervise([sys.executable,str(Path(__file__).resolve()),str(a.baseline),str(a.output),'--reference-commit',a.reference_commit,'--worker'],a.output)
    print(json.dumps({k:v for k,v in r.items() if k not in ('samples','stdout','stderr')}))
    if r['stderr']:print(r['stderr'][-4000:])
    if r['reason']!='finished' or r['exit_code']!=0:raise SystemExit(1)


if __name__=='__main__':main()
