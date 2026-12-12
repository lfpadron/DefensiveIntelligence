"""Explicit offline test profiles; local scientific validation is a separate workload."""
import argparse
import json
from pathlib import Path
import subprocess
import sys
import time

PROJECT=Path(__file__).resolve().parents[1]
PROFILES={
    'smoke':['tests/test_catalog.py','tests/test_operational_contracts.py','tests/test_research_contracts.py','tests/test_protocol_review.py'],
    'development':['tests/test_operational_contracts.py','tests/test_optimization_reuse.py','tests/test_workbench.py','tests/test_intelligence.py','tests/test_research_contracts.py','tests/test_protocol_review.py','tests/test_catalog_labels.py','tests/test_navigation_labels.py','tests/test_ui_inventory.py','tests/test_app.py','tests/test_match_selection_app.py','tests/test_pose_explorer_app.py','tests/test_readiness_handoff.py','tests/test_readiness.py','tests/test_guided_ui.py','tests/test_moment_picker.py'],
    'regression':['tests'],
}


def command(name,baseline=None,output=None):
    if name=='scientific-validation':
        if baseline is None or output is None: raise ValueError('Scientific validation requires explicit local baseline and fresh output')
        return [sys.executable,str(PROJECT/'scripts/validate_optimization.py'),str(baseline),str(output)]
    if name not in PROFILES: raise ValueError('Unknown test profile')
    return [sys.executable,'-m','pytest',*PROFILES[name],'-q']


def main():
    parser=argparse.ArgumentParser();parser.add_argument('profile',choices=[*PROFILES,'scientific-validation'])
    parser.add_argument('--output',type=Path,required=True);parser.add_argument('--baseline',type=Path)
    args=parser.parse_args()
    if args.output.resolve().is_relative_to(PROJECT): raise ValueError('Test evidence must be outside the repository')
    if args.output.exists(): raise FileExistsError('Use a fresh output directory')
    args.output.mkdir(parents=True)
    cmd=command(args.profile,args.baseline,args.output/'scientific')
    selected=[]
    if args.profile!='scientific-validation':
        collection=subprocess.run([sys.executable,'-m','pytest',*PROFILES[args.profile],'--collect-only','-q'],cwd=PROJECT,capture_output=True,text=True,encoding='utf-8')
        if collection.returncode: raise RuntimeError(collection.stdout+collection.stderr)
        selected=[line for line in collection.stdout.splitlines() if '::' in line]
        cmd+=['--junitxml='+str(args.output/'junit.xml')]
    started=time.perf_counter()
    with (args.output/'log.txt').open('w',encoding='utf-8') as log:
        result=subprocess.run(cmd,cwd=PROJECT,stdout=log,stderr=subprocess.STDOUT)
    report=dict(profile=args.profile,selected_tests=selected,seconds=time.perf_counter()-started,exit_code=result.returncode,
        scope='Full offline regression' if args.profile=='regression' else 'Not a substitute for Regression and Scientific Validation')
    (args.output/'profile.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(json.dumps({k:v for k,v in report.items() if k!='selected_tests'}));raise SystemExit(result.returncode)


if __name__=='__main__':main()
