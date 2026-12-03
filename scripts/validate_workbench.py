"""Read-only real-data validation; all historical identifiers are input parameters."""
import argparse
from contextlib import ExitStack
from dataclasses import asdict
import gc
import json
from pathlib import Path
import sys
import time
from unittest.mock import patch
from typing import Any
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from validate_intelligence import sha
from defensive_intelligence.catalog import cache_root,load_catalog,local_path
from defensive_intelligence.workbench_runtime import WorkbenchRuntime
from defensive_intelligence.workbench_state import WorkbenchState,PlaybackController,PERSPECTIVES,apply_graph_selection
from defensive_intelligence.workbench_graphics import action_figure,action_svg,contextual_metrics,integrated_figure,metric_options
from defensive_intelligence.workbench_exports import export_workbench
from defensive_intelligence.episode_catalog import selection_for_episode
from defensive_intelligence.intelligence_contracts import COMPATIBLE,PARTIAL
from defensive_intelligence.intelligence_memory import memory_snapshot


def main():
    parser=argparse.ArgumentParser();parser.add_argument('historical_validation',type=Path);parser.add_argument('output',type=Path)
    args=parser.parse_args();baseline=json.loads(args.historical_validation.read_text(encoding='utf-8'));root=cache_root()
    args.output.mkdir(parents=True,exist_ok=True);mid=baseline['match_id'];keys=baseline['cases']['A']['keys']
    report: dict[str,Any]=dict(match_id=mid,keys=keys,cases={},measurements=[],initial_memory=memory_snapshot())
    def measured(stage,t):report['measurements'].append(dict(stage=stage,seconds=time.perf_counter()-t,**memory_snapshot()))
    with ExitStack() as guards:
        for target in ('urllib.request.urlopen','defensive_intelligence.catalog.urlopen','defensive_intelligence.download.urlopen',
            'defensive_intelligence.tracking_download.urlopen','defensive_intelligence.pose_download.urlopen',
            'defensive_intelligence.shape_runtime.calculate','defensive_intelligence.breakdown_runtime.analyze_prepared',
            'defensive_intelligence.recovery_runtime.calculate','defensive_intelligence.readiness_runtime.ReadinessRuntime.analyze',
            'defensive_intelligence.pose_cache.pose_stream','defensive_intelligence.pose_replay_engine.ensure_cache','defensive_intelligence.replay_engine.ensure_index'):
            guards.enter_context(patch(target,side_effect=AssertionError('Forbidden full scan/download/calculation: '+target)))
        _,manifest,tree,_=load_catalog(root)
        paths={k:local_path(mid,k,manifest,root) for k in baseline['sources_before']}
        history={k:root/'derived'/('defensive-'+k.split('/')[0])/k.split('/')[1]/'analysis.json' for k in baseline['historical_before']}
        report['sources_before']={k:sha(p) for k,p in paths.items()};report['historical_before']={k:sha(p) for k,p in history.items()}
        assert report['sources_before']==baseline['sources_before'];assert report['historical_before']==baseline['historical_before']
        t=time.perf_counter();runtime=WorkbenchRuntime(mid,manifest,tree,root,baseline['selection']);state=WorkbenchState(asdict(runtime.selection));measured('Cold open / source verification / XY window',t)
        assert len(runtime.rows['xy'])==204
        report['cases']['A']=dict(selection=state.selection,xy_records=len(runtime.rows['xy']))
        t=time.perf_counter();runtime.open_pose('full');measured('Cold existing full Pose window',t)
        t=time.perf_counter();runtime.load_results(keys);measured('First compatible evidence / bounded projections',t)
        assert all(r['status'] in (COMPATIBLE,PARTIAL) for r in runtime.evidence.values()),runtime.evidence
        candidate=baseline['cases']['B']['candidate'];state.candidate=candidate
        anchors={}
        for kind,frame in baseline['cases']['B']['anchors'].items():
            m=next(m for m in runtime.moments if m.get('candidate_id')==candidate and m['kind']==kind)
            state.choose_moment(m);runtime.snapshot(state);assert state.source_references['xy']['frame']==frame
            anchors[kind]=state.plain()
        assert anchors['Candidate onset']['key_moment']['uncertain'];report['cases']['B']=anchors
        fig,_=integrated_figure(runtime,state,'Recovery Fingerprint')
        anchor=next(list(d) for trace in fig.data for d in trace.customdata if d[2]==baseline['cases']['C']['combined']['first_return_us'])
        apply_graph_selection(state,{'selection':{'points':[{'customdata':anchor}]}},'fingerprint');runtime.snapshot(state)
        assert state.source_references['xy']['frame']==323
        report['cases']['C']=dict(state=state.plain(),combined=baseline['cases']['C']['combined'])
        state.choose_moment(next(m for m in runtime.moments if m.get('candidate_id')==candidate and m['kind']=='Representative peak'))
        state.switch('Regional Pose View');snapshot=runtime.snapshot(state)
        records=runtime.readiness_at(snapshot);evaluable=next(r for r in records if r['anatomy']['metrics']['torso_axis']['value'] is not None)
        player=next(p for p in snapshot['players'] if p['player_id']==evaluable['player_id'])
        state.player_id=player['player_id'];x,y=player['xy'];state.set_region((x-12,y-12,x+12,y+12))
        target=(state.requested_us,state.player_id,state.region);roundtrip=[];report['exports']={}
        for view in (*PERSPECTIVES,'Regional Pose View','Tactical View'):
            t=time.perf_counter();state.switch(view);snapshot=runtime.snapshot(state);figure=action_figure(runtime,state,snapshot);measured('Perspective '+view,t)
            assert (state.requested_us,state.player_id,state.region)==target
            roundtrip.append(dict(perspective=view,references=state.source_references,traces=len(figure.data)))
            (args.output/(view.replace(' ','-')+'.svg')).write_text(action_svg(runtime,state,snapshot),encoding='utf-8')
            t=time.perf_counter();folder=export_workbench(runtime,state,snapshot);measured('Export '+view,t);report['exports'][view]=str(folder.relative_to(root))
        report['cases']['D']=roundtrip
        before=dict(contextual_metrics(runtime,state,snapshot)['metrics'])
        state.switch('Regional Pose View');snapshot=runtime.snapshot(state);regional=contextual_metrics(runtime,state,snapshot)
        assert regional['players']>1 and regional['with_joints']>0
        report['cases']['E']=regional
        state.switch('Individual Analysis');apply_graph_selection(state,{'selection':{'points':[{'customdata':['player',player['player_id']]}]}},'action')
        assert state.player_id==target[1];assert len(action_figure(runtime,state,snapshot,True).data)>0
        report['cases']['F']=dict(player_id=state.player_id,metrics=metric_options(runtime,state),original_record=evaluable)
        missing=next(p for p in snapshot['players'] if not p['available_joints']);state.player_id=missing['player_id']
        assert 'No original joints' in action_figure(runtime,state,snapshot).layout.annotations[0].text
        report['cases']['G']=dict(player=missing['player_id'],frame=snapshot['frame'],joints=missing['available_joints'])
        state.player_id=target[1];state.switch('Tactical View');assert contextual_metrics(runtime,state,runtime.snapshot(state))['metrics']==before
        report['cases']['H']=baseline['cases']['D'];assert 'CENSORED_BY_SELECTION_LIMIT' in report['cases']['H']['summary']['censoring']
        loads=runtime.resolver.loads;queries=runtime.window_queries;t=time.perf_counter()
        for round_number in range(3):
            for view in PERSPECTIVES:
                state.switch(view);state.set_region(target[2]);state.player_id=target[1];runtime.snapshot(state)
                action_figure(runtime,state,runtime.snapshot(state));integrated_figure(runtime,state,'Anatomy')
                controller=PlaybackController();controller.start(state,time.perf_counter());end=time.perf_counter()+.6
                while time.perf_counter()<end:
                    controller.advance(state,time.perf_counter(),runtime.origin(state.domain));action_figure(runtime,state,runtime.snapshot(state))
                state.playing=False;report['measurements'].append(dict(stage='Playback '+view,round=round_number,updates=controller.updates,server_update_hz=controller.fps,skipped=controller.skipped,**memory_snapshot()))
                state.seek(target[0])
        measured('Warm repeated presentation / playback / graph',t)
        assert loads==runtime.resolver.loads and queries==runtime.window_queries
        report['cases']['M']=dict(additional_full_result_reads=runtime.resolver.loads-loads,additional_window_queries=runtime.window_queries-queries,downloads=0,rebuilds=0,full_scans=0,state_cache=len(runtime.states))
        for phase in (397,251):
            episode=next(e for e in runtime.shape.data['episodes'] if e['phase_id']==phase)
            other=WorkbenchRuntime(mid,manifest,tree,root,selection_for_episode(episode),shape=runtime.shape,pose=runtime.pose)
            if phase==397:
                full_count=len(other.rows['pose']);other.open_pose('sample')
                assert any('SCI-008' in w for w in episode['qc_issues'])
                report['cases']['I']=dict(issues=episode['qc_issues'],full_count=full_count,sample_count=len(other.rows['pose']),scopes=episode['pose_by_scope'])
            else:
                assert other.errors.get('pose');report['cases']['J']=dict(errors=other.errors,xy_count=len(other.rows['xy']),pose_count=len(other.rows['pose']))
        report['cases']['K']='Offline missing-source and missing-result tests plus initial XY-only real opening'
        report['cases']['L']='Actual Streamlit navigation is recorded separately'
        t=time.perf_counter();runtime.release();gc.collect();measured('Release presentation references',t)
        report['sources_after']={k:sha(p) for k,p in paths.items()};report['historical_after']={k:sha(p) for k,p in history.items()}
        assert report['sources_before']==report['sources_after'];assert report['historical_before']==report['historical_after'];report['cases']['N']=dict(originals=6,historical=len(history),unchanged=True)
        report['storage']={name:dict(files=sum(p.is_file() for p in (root/'derived'/name).rglob('*')),bytes=sum(p.stat().st_size for p in (root/'derived'/name).rglob('*') if p.is_file())) for name in ('tactical-workbench-exports','defensive-shape','defensive-breakdown','defensive-recovery','defensive-readiness','pose-replay','replay-index')}
        report['passed']=True;report['final_memory']=memory_snapshot();(args.output/'validation.json').write_text(json.dumps(report,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')
        print(json.dumps(dict(passed=True,cases=list(report['cases']),measurements=report['measurements'],storage=report['storage']),indent=2))


if __name__=='__main__':main()
