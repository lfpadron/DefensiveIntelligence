"""F3.5A validation of existing local evidence; IDs are command-line validation inputs."""
import argparse
from contextlib import ExitStack
from dataclasses import replace
import gc
import hashlib
import json
from pathlib import Path
import sys
import time
from typing import Any
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from defensive_intelligence.catalog import cache_root,load_catalog,local_path
from defensive_intelligence.shape_runtime import ShapeRuntime
from defensive_intelligence.pose_replay_engine import verified_source,open_pose
from defensive_intelligence.intelligence_resolver import EvidenceResolver,compatibility
from defensive_intelligence.intelligence_contracts import EpisodeRequest,COMPATIBLE,PARTIAL,INCOMPATIBLE,integrated_contract
from defensive_intelligence.intelligence_projections import matrix_points
from defensive_intelligence.intelligence_moments import build_moments,integrated_timeline
from defensive_intelligence.intelligence_graphics import anatomy_figure,matrix_figure,fingerprint_figure
from defensive_intelligence.intelligence_exports import export_episode
from defensive_intelligence.intelligence_memory import memory_snapshot
from defensive_intelligence.episode_selection import resolve_episode
from defensive_intelligence.episode_catalog import selection_for_episode


def sha(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()


def main():
    p=argparse.ArgumentParser();p.add_argument('match_id');p.add_argument('breakdown');p.add_argument('recovery');p.add_argument('readiness_validation',type=Path);p.add_argument('hull');p.add_argument('output',type=Path)
    args=p.parse_args();root=cache_root();args.output.mkdir(parents=True,exist_ok=True)
    report: dict[str,Any]=dict(match_id=args.match_id,cases={},measurements=[],sources_before={},historical_before={},notes=[])
    def measure(stage,started):report['measurements'].append(dict(stage=stage,seconds=time.perf_counter()-started,**memory_snapshot()))
    with ExitStack() as stack:
        for target in ('urllib.request.urlopen','defensive_intelligence.catalog.urlopen','defensive_intelligence.download.urlopen',
            'defensive_intelligence.tracking_download.urlopen','defensive_intelligence.pose_download.urlopen',
            'defensive_intelligence.shape_runtime.calculate','defensive_intelligence.breakdown_runtime.analyze_prepared',
            'defensive_intelligence.recovery_runtime.calculate','defensive_intelligence.readiness_runtime.ReadinessRuntime.analyze',
            'defensive_intelligence.pose_cache.pose_stream','defensive_intelligence.pose_replay_engine.ensure_cache',
            'defensive_intelligence.replay_engine.ensure_index'):
            stack.enter_context(patch(target,side_effect=AssertionError('Unauthorized analysis/download/rebuild: '+target)))
        t=time.perf_counter();_,manifest,tree,_=load_catalog(root)
        paths={k:local_path(args.match_id,k,manifest,root) for k in ('match','tracking','events','phases','pose','pose_sample')}
        report['sources_before']={k:sha(v) for k,v in paths.items()}
        shape=ShapeRuntime(args.match_id,manifest,tree,root);sources=dict(shape.sources)
        for kind in ('pose','pose_sample'):_,sources[kind],_=verified_source(args.match_id,kind,manifest,tree,root)
        resolver=EvidenceResolver(root,sources);measure('Cold source verification / first integrated opening',t)
        hist=json.loads(args.readiness_validation.read_text(encoding='utf-8'))['cases']
        b=resolver.manifest('breakdown',args.breakdown)['identity'];req=EpisodeRequest(b['selection'],b['team'])
        assert req.selection['match_id']==args.match_id
        report['selection']=req.selection;report['baseline']='88a02c5d96161dda8472b1276744c81be7323618'
        def load(engine,key,request):
            path=resolver.folder(engine,key)/'analysis.json';report['historical_before'].setdefault(engine+'/'+key,sha(path))
            t=time.perf_counter();ref=resolver.resolve(engine,key,request);measure('Load '+engine+' '+key[:12],t)
            assert ref['status'] in (COMPATIBLE,PARTIAL),ref
            return ref
        t=time.perf_counter();inventory={e:resolver.inventory(e,req) for e in ('shape','breakdown','recovery','readiness')}
        assert resolver.loads==0;measure('Manifest-only inventory',t)
        keys=dict(shape=b['shape_identity'],breakdown=args.breakdown,recovery=args.recovery,readiness=hist['A_phase4_defending_team']['identity'])
        evidence={e:load(e,k,req) for e,k in keys.items()}
        moments=build_moments(req,shape.data['episodes'],evidence);timeline=integrated_timeline(evidence,moments,req)
        report['cases']['A']=dict(statuses={e:r['status'] for e,r in evidence.items()},keys=keys,xy_frames=len({r['frame'] for r in timeline if r['layer']=='Shape indicators'}))
        assert report['cases']['A']['xy_frames']==204
        candidates=evidence['breakdown']['projection']['candidates'];a,candidate_b=candidates[:2]
        anchors={m['kind']:m['frame'] for m in moments if m.get('candidate_id')==a['candidate_id'] and m['kind'] in ('Candidate onset','Candidate confirmation','Representative peak','Evaluated end')}
        assert list(anchors.values()) and anchors=={'Candidate onset':281,'Candidate confirmation':286,'Representative peak':296,'Evaluated end':300}
        report['cases']['B']=dict(candidate=a['candidate_id'],anchors=anchors,start_uncertain=a['start_unknown']);assert a['start_unknown']
        fp=[f for f in evidence['recovery']['projection']['fingerprint'] if f['candidate_id']==a['candidate_id']]
        expected={'nearest_median':118.301954,'ball_centroid':85.797638,'ball_second':113.695584}
        observed={f['indicator']:next(m['proportion'] for m in f['metrics'] if m['anchor']=='first_return') for f in fp}
        assert all(abs(observed[k]-v)<1e-6 for k,v in expected.items())
        combined=fp[0]['combined'];assert combined['first_return_us']==31300000 and combined['confirmation_us'] is None and combined['stability_seconds']==.1
        assert combined['seconds_from_representative_peak_to_first_return']==2.7
        report['cases']['C']=dict(combined=combined,proportions=observed,tolerance=1e-6,
            individual_times={f['indicator']:{k:f[k] for k in ('individual_seconds_to_first_return','individual_seconds_to_confirmation')} for f in fp})
        second=next(c for c in evidence['recovery']['projection']['candidates'] if c['candidate_id']==candidate_b['candidate_id'])
        assert 'CENSORED_BY_SELECTION_LIMIT' in second['summary']['censoring'];report['cases']['D']=second
        points=matrix_points(evidence['readiness']['projection']['matrix'])
        report['cases']['E']=dict(players=len(points),jointly_evaluable=sum(p['plot_eligible'] for p in points),
            confirmed_changes=sum(p['state']=='MOVEMENT_CHANGE_OBSERVED' for p in points),points=points)
        # Warm visualization and filtering uses only projections.
        reads=resolver.loads;t=time.perf_counter()
        for _ in range(3):
            anatomy_figure(timeline,['Candidate moments','Recovery moments']);matrix_figure(points);fingerprint_figure(fp,'Recovery Timing')
        assert resolver.loads==reads;report['view_reload_count']=resolver.loads-reads;measure('Warm views / player-domain selection',t)
        t=time.perf_counter();assert resolver.resolve('readiness',keys['readiness'],req) is evidence['readiness'];measure('Warm verified projection reuse',t)
        t=time.perf_counter();folder=export_episode(root,integrated_contract(req,evidence),timeline,moments,evidence);measure('Integrated export',t)
        report['exports']=str(folder.relative_to(root));report['export_bytes']=sum(p.stat().st_size for p in folder.iterdir())
        for label,case_key in [('F','E_phase397'),('G','G_incomplete_source')]:
            key=hist[case_key]['identity'];ident=resolver.manifest('readiness',key)['identity'];request=EpisodeRequest(ident['selection'],ident['team_id'])
            ref=load('readiness',key,request)
            report['cases'][label]=dict(identity=key,status=ref['status'],selection=ident['selection'],scope=ident['scope'],summary=ref['projection']['summary'])
        phase397=next(x for x in shape.data['episodes'] if x['phase_id']==397 and x['period']==2)
        report['cases']['F']['official_issues']=phase397['qc_issues'];report['cases']['F']['pose_scope']=phase397.get('pose_scope')
        report['cases']['F']['pose_by_scope']=phase397['pose_by_scope']
        assert any('SCI-008' in issue for issue in phase397['qc_issues'])
        phase251=next(x for x in shape.data['episodes'] if x['phase_id']==251 and x['period']==1)
        pose=open_pose(args.match_id,'full',manifest,tree,root,build=False,xy_engine=shape.xy)
        try:resolve_episode(pose,selection_for_episode(phase251));raise AssertionError('Expected conflicting clock rejection')
        except ValueError as exc:report['cases']['G']['original_conversion_rejected']=str(exc)
        # No candidates: retain independent Shape and Readiness; recovery is not applicable.
        hull=load('breakdown',args.hull,req);assert not hull['projection']['candidates']
        report['cases']['H']=dict(breakdown=hull['projection']['summary'],recovery='Not applicable',shape=evidence['shape']['status'],readiness=evidence['readiness']['status'])
        i=resolver.manifest('readiness',hist['B_breakdown_representative_peak']['identity'])['identity']
        tests=dict(population=compatibility('breakdown',b,replace(req,population='detected_outfield'),resolver.sources),
            anchor=compatibility('readiness',i,replace(req,anchor={'different':True}),resolver.sources),
            configuration=compatibility('readiness',i,replace(req,configurations={'readiness':{}}),resolver.sources),
            interval=compatibility('breakdown',b,replace(req,selection=dict(req.selection,seconds_after=4)),resolver.sources))
        assert all(tests[k]['status']==INCOMPATIBLE for k in ('population','anchor','configuration'));assert tests['interval']['status']==PARTIAL
        report['cases']['I']=tests
        report['cases']['J']='Real server navigation is recorded separately by the agent API validation.'
        report['cases']['K']=dict(loads=resolver.loads,bytes_read=resolver.bytes_read,projection_sizes={k:len(json.dumps(v).encode()) for k,v in evidence.items()},
            engine_calls=0,downloads=0,rebuilds=0,view_reload_count=report['view_reload_count'])
        report['notes'].append('Cold means new resolver/process; OS filesystem cache uncontrolled. Body Pose phase-251 verification queried an existing index, with no raw posture scan.')
        # Include recursively verified dependencies in preservation audit.
        for engine,key in resolver.verified:
            report['historical_before'].setdefault(engine+'/'+key,resolver.manifest(engine,key)['sha256'])
        report['historical_after']={key:sha(root/'derived'/('defensive-'+key.split('/')[0])/key.split('/')[1]/'analysis.json') for key in report['historical_before']}
        report['sources_after']={k:sha(v) for k,v in paths.items()}
        assert report['historical_before']==report['historical_after'];assert report['sources_before']==report['sources_after'];report['cases']['L']=dict(originals_unchanged=True,historical_unchanged=True)
        report['storage']={name:dict(files=sum(1 for p in (root/'derived'/name).rglob('*') if p.is_file()),bytes=sum(p.stat().st_size for p in (root/'derived'/name).rglob('*') if p.is_file())) for name in
            ('defensive-shape','defensive-breakdown','defensive-recovery','defensive-readiness','defensive-readiness-exports','defensive-episode-exports','pose-replay','replay-index')}
        t=time.perf_counter();resolver.release();del evidence,timeline,moments,fp,points;gc.collect();measure('Release integration references (other engine/session references may remain)',t)
        report['passed']=True;(args.output/'validation.json').write_text(json.dumps(report,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf-8')
        print(json.dumps(dict(passed=True,cases=list(report['cases']),measurements=report['measurements'],exports=report['exports']),indent=2))


if __name__=='__main__':main()
