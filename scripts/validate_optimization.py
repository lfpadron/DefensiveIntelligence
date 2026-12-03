"""F3.6B one-episode bounded validation; no additional scientific experiments."""
import argparse
from contextlib import ExitStack
from dataclasses import asdict
import json
import os
from pathlib import Path
import sys
import time
from unittest.mock import patch
from resource_probe import PROJECT,Recorder,canonical,scientific,external_output,save,redact_diagnostic_derivatives
from characterize_resources import supervise
sys.path.insert(0,str(PROJECT/'src'))


def run(baseline_path,output):
    from defensive_intelligence.catalog import cache_root,load_catalog
    from defensive_intelligence.catalog_selection import discover
    from defensive_intelligence.managed_runtime import ManagedShapeRuntime,VerifiedBreakdownRuntime,ManagedReadinessRuntime
    from defensive_intelligence.shape_contracts import ShapeConfig
    from defensive_intelligence.breakdown_runtime import BreakdownRuntime
    from defensive_intelligence.breakdown_contracts import from_plain as bconfig
    from defensive_intelligence.recovery_runtime import RecoveryRuntime
    from defensive_intelligence.recovery_contracts import from_plain as rconfig
    from defensive_intelligence.readiness_contracts import ReadinessConfig,EventAnchor
    from defensive_intelligence.readiness_exports import export_readiness
    from defensive_intelligence.pose_replay_engine import open_pose
    from defensive_intelligence.operational_profiles import PROFILES,bound_runtime
    from defensive_intelligence.artifact_contracts import reference
    from defensive_intelligence.incremental_task import TaskIdentity,Checkpoint
    from resource_workload import science,guards,Calls
    root=cache_root();out=external_output(output,root);save(out/'pid.json',dict(pid=os.getpid()))
    baseline=json.loads(baseline_path.read_text(encoding='utf-8'));keys=baseline['keys'];selection=baseline['cases']['A']['selection']
    from resource_audit import integrity
    audit=json.loads((baseline_path.parent/'final-audit.json').read_text(encoding='utf-8'))
    save(out/'integrity-before.json',integrity(baseline,audit,root),root)
    history={e:json.loads((root/'derived'/('defensive-'+e)/k/'analysis.json').read_text(encoding='utf-8')) for e,k in keys.items()}
    old_catalog=history['shape']['catalog_context'];rows,issues=discover(root,baseline['match_id'],history['shape']['identity']['sources'])
    chosen=[r for r in rows if r['sha256']==old_catalog['sha256'] and r['pin'].split(':')[0]==old_catalog['identity']]
    if len(chosen)!=1:raise ValueError('Historical experiment catalog pin cannot be reproduced unambiguously')
    pin=chosen[0]['pin'];report=dict(status='incomplete',equivalence={},catalog_pin=pin,catalog_discovery_count=len(rows),catalog_issues=issues,
        eligibility='Unverified',temperature='NOT_EVALUATED')
    rec=Recorder();calls=Calls();started=time.perf_counter()
    def shape_factory(*args,**kwargs):return ManagedShapeRuntime(*args,**kwargs,catalog_pin=pin)
    try:
        with guards(),calls.installed(),ExitStack() as stack:
            stack.enter_context(patch('defensive_intelligence.shape_runtime.ShapeRuntime',side_effect=shape_factory))
            stack.enter_context(patch('defensive_intelligence.breakdown_runtime.BreakdownRuntime',VerifiedBreakdownRuntime))
            stack.enter_context(patch('defensive_intelligence.readiness_runtime.ReadinessRuntime',ManagedReadinessRuntime))
            stack.enter_context(patch('defensive_intelligence.readiness_exports.export_readiness',side_effect=lambda result,destination,*a,**k:export_readiness(result,destination,*a,**k,source_root=root)))
            science(baseline,root,out,rec,report)
        # Same protected scientific engine, identical historical config, parent cold/warm.
        with guards():
            _,manifest,tree,_=load_catalog(root)
            shape=shape_factory(baseline['match_id'],manifest,tree,root)
            report['parent_comparison']={}
            for label,cls in [('before',BreakdownRuntime),('after',VerifiedBreakdownRuntime)]:
                parent=cls(shape);values=[]
                for n in range(4):
                    start=time.perf_counter();result=parent.load(keys['breakdown']);values.append(time.perf_counter()-start)
                    assert canonical(scientific(result))==canonical(scientific(history['breakdown']))
                report['parent_comparison'][label]=dict(cold_seconds=values[0],warm_seconds=values[1:],
                    payload_pair_loads=getattr(parent,'parent_loads',4),verified_memory_hits=getattr(parent,'parent_hits',0),
                    integrity_bytes=getattr(parent,'integrity_bytes',None))
            parent=VerifiedBreakdownRuntime(shape);recovery=RecoveryRuntime(parent)
            pose=open_pose(baseline['match_id'],'full',manifest,tree,root,build=False,xy_engine=shape.xy)
            readiness=ManagedReadinessRuntime(shape,pose=pose)
            identities={e:r['identity'] for e,r in history.items()};checks={}
            for name in PROFILES:
                with rec.stage('profiles.equivalence',profile=name):
                    for runtime in (shape,parent,recovery,readiness):bound_runtime(runtime,name)
                    i=identities['recovery'];j=identities['readiness']
                    outputs=dict(shape=shape.analyze(selection,ShapeConfig(**identities['shape']['configuration'])),
                        breakdown=parent.analyze(selection,ShapeConfig(**identities['shape']['configuration']),bconfig(identities['breakdown']['configuration'])),
                        recovery=recovery.analyze(keys['breakdown'],i['candidates'],rconfig(i['configuration']),selection),
                        readiness=readiness.analyze(selection,EventAnchor(**j['anchor']),j['team_id'],j['players'],ReadinessConfig(**j['configuration'])))
                    checks[name]={e:canonical(scientific(v))==canonical(scientific(history[e])) for e,v in outputs.items()}
                    assert all(checks[name].values()),checks[name]
            report['resource_profiles']=checks
            # Checkpoint only references already verified analyses; no batch execution.
            task=TaskIdentity(baseline['match_id'],selection,{e:i['configuration'] for e,i in identities.items()},shape.sources,
                {e:i['implementation'] for e,i in identities.items()})
            checkpoint=Checkpoint(root,task,checkpoint_root=out);checkpoint.start()
            for e,k in keys.items():
                path=root/'derived'/('defensive-'+e)/k/'analysis.json'
                checkpoint.commit_step(e,reference(path,root,identities[e]))
            checkpoint.cancel();checkpoint.commit_step('cancelled',reference(path,root,identities[e]))
            checkpoint=Checkpoint(root,task,checkpoint_root=out)
            checkpoint.start();checkpoint.complete(keys)
            report['checkpoint']=dict(task_id=task.key,state=checkpoint.data['state'],completed=list(checkpoint.data['completed']),cancelled_and_resumed=True)
        report['status']='passed'
    finally:
        report.update(wall_seconds=time.perf_counter()-started,stages=rec.rows,calls=calls.rows)
        report['privacy_redacted_derivatives']=redact_diagnostic_derivatives(out,root)
        save(out/'measurements.json',report,root)
        save(out/'integrity-after.json',integrity(baseline,audit,root),root)
        print(json.dumps(dict(status=report['status'],seconds=report['wall_seconds'])),flush=True)


def main():
    p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('output',type=Path);p.add_argument('--worker',action='store_true');a=p.parse_args()
    if a.worker:return run(a.baseline,a.output)
    result=supervise([sys.executable,str(Path(__file__).resolve()),str(a.baseline),str(a.output),'--worker'],a.output)
    print(json.dumps({k:v for k,v in result.items() if k not in ('samples','stdout','stderr')}))
    if result['stderr']:print(result['stderr'][-6000:])
    if result['reason']!='finished' or result['exit_code']!=0:raise SystemExit(1)


if __name__=='__main__':main()
