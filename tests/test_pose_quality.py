import csv
import gzip
import io
import json
import math
from pathlib import Path
import pytest

from defensive_intelligence.pose_contracts import JOINTS,PoseConfig
from defensive_intelligence.pose_stats import Distribution
from defensive_intelligence.pose_sync import TrackingIndex
from defensive_intelligence.pose_quality import analyze_pose
from defensive_intelligence.pose_pipeline import run_pose,save_pose,TABLES,SUMMARIES
from defensive_intelligence.contextual_quality import analyze_events,analyze_phases
from test_contextual import contextual_metadata,contextual_inputs,frame,event,phase,write_csv


def pose(n=0,period=1,detected=True,joints=True,**kw):
    row=frame(n,period,ts=f'00:00:{n*.04:05.2f}')
    js={name:{'xyz':[i*.01,0.1,1.0],'p90_mae_cm':float(i+1)} for i,name in enumerate(JOINTS)} if joints else None
    row['player_data']=[{'player_id':1,'x':-2,'y':-3,'is_detected':detected,'joints':js}]
    row.update(kw);return row


def quality(tmp_path,metadata,rows,tracking=None,phase_rows=None,event_rows=None,config=None):
    config=config or PoseConfig()
    path=tmp_path/'pose.gz';path.write_bytes(gzip.compress(('\n'.join(json.dumps(r) for r in rows)+'\n').encode()))
    xy=tmp_path/'xy.jsonl';xy.write_text('\n'.join(json.dumps(r) for r in (tracking or [frame(0),frame(2)])),encoding='utf-8')
    phases=analyze_phases(write_csv(tmp_path/'phases.csv',phase_rows or [phase()]),metadata)['phases']
    events=analyze_events(write_csv(tmp_path/'events.csv',event_rows or [event()]),metadata)['events']
    index=TrackingIndex(xy,config)
    try:return analyze_pose(path,metadata,index,phases,events,config=config)
    finally:index.close()


def test_counts_and_conditional_joint_denominators(tmp_path,contextual_metadata):
    result=quality(tmp_path,contextual_metadata,[pose(),pose(1,joints=False,detected=False)])
    assert result['complete'] and result['crc_status']=='PASS'
    assert result['counts']['joint_entries_raw']==29 and result['unique_players']==1
    assert result['counts']['frames_without_joints']==1 and result['counts']['player_observations']==2
    for row in result['by_joint']:
        assert row['expected_detected_observations']==1 and row['valid_detected_fraction']==1
    assert result['by_player'][0]['detected_pose_fraction']==1


def test_missing_container_key_and_coordinate_are_separate(tmp_path,contextual_metadata):
    p=pose();del p['player_data'][0]['joints']['nose'];p['player_data'][0]['joints']['neck']['xyz']=None
    result=quality(tmp_path,contextual_metadata,[p,pose(1,joints=False)])
    by={r['joint']:r for r in result['by_joint']}
    assert by['nose']['detected_without_container']==1 and by['nose']['detected_missing_joint']==1
    assert by['neck']['xyz_absent']==1 and by['neck']['detected_missing_joint']==0
    assert by['lEye']['valid_detected_fraction']==.5


@pytest.mark.parametrize('bad',[None,[],[1,2],[1,2,float('nan')],[True,1,2],['bad',1,2]])
def test_invalid_xyz_not_available(tmp_path,contextual_metadata,bad):
    p=pose();p['player_data'][0]['joints']['lShoulder']['xyz']=bad
    r=quality(tmp_path,contextual_metadata,[p])
    assert r['by_player'][0]['shoulders_available_observations']==0
    c=next(x for x in r['by_joint'] if x['joint']=='lShoulder')
    assert c.get('xyz_invalid',0)+c.get('xyz_absent',0)==1


@pytest.mark.parametrize('bad',[None,-1,'nan',float('inf'),'not-number'])
def test_error_absent_or_invalid_does_not_invalidate_xyz(tmp_path,contextual_metadata,bad):
    p=pose();p['player_data'][0]['joints']['nose']['p90_mae_cm']=bad
    r=quality(tmp_path,contextual_metadata,[p]);c=next(x for x in r['by_joint'] if x['joint']=='nose')
    assert c['xyz_valid']==1 and c['error_cm']['count']==0
    assert c.get('error_absent',0)+c.get('error_invalid',0)==1


def test_error_thresholds_are_scenarios_and_quantiles_bounded():
    d=Distribution(thresholds=(10,20));values=[1,10,20,1000]
    for value in values:d.add(value)
    r=d.result();assert r['mean']==pytest.approx(sum(values)/4)
    assert r['median_lower']<=10<=r['median_upper']
    assert [x['within'] for x in r['thresholds']]==[2,3] and r['count']==4
    huge=Distribution();huge.add(1e308);assert huge.result()['p90'] is None


def test_duplicate_disordered_frames_and_period_breaks(tmp_path,contextual_metadata):
    rows=[pose(0),pose(5),pose(5),pose(2),pose(50,period=2)]
    r=quality(tmp_path,contextual_metadata,rows)
    assert r['counts']['duplicate_frames']==1 and r['counts']['unique_frames']==4
    p=next(x for x in r['by_period'] if x['period']==1)
    assert p['grid_gap_slots']==4 and p['out_of_order_frames']==1
    assert not r['sync']['unique_pose_population_certified']


def test_duplicate_player_unknown_id_and_empty_frame(tmp_path,contextual_metadata):
    p=pose();p['player_data']*=2
    unknown=pose(1);unknown['player_data'][0]['player_id']=99
    r=quality(tmp_path,contextual_metadata,[p,unknown,pose(2,player_data=[])])
    assert r['counts']['duplicate_player_ids']==1 and r['unknown_player_ids']==[99]
    assert r['counts']['empty_players']==1


def test_joints_on_extrapolated_player_retained_as_context(tmp_path,contextual_metadata):
    r=quality(tmp_path,contextual_metadata,[pose(detected=False)])
    assert r['counts']['joint_entries_raw']==29
    assert r['by_joint'][0]['expected_detected_observations']==0
    assert any(x['rule']=='joints_without_detected_flag' for x in r['issues'])


def test_anatomical_consecutive_change_candidate_not_correction(tmp_path,contextual_metadata):
    p=pose(1);p['player_data'][0]['joints']['lShoulder']['xyz'][0]+=1
    r=quality(tmp_path,contextual_metadata,[pose(),p])
    segment=next(x for x in r['anatomy'] if x['segment']=='shoulder_width')
    assert segment['length_m']['count']==2 and segment['consecutive_length_change_m']['count']==1
    assert segment['review_candidates']==1 and segment['left_right_semantic_validation']=='NOT_EVALUATED'


def test_exact_integer_grid_clock_and_player_comparison(tmp_path,contextual_metadata):
    r=quality(tmp_path,contextual_metadata,[pose(i) for i in range(6)])
    c=r['sync']['counts'];assert c['nominal_grid_frames']==2 and c['time_checked_frames']==2 and c['not_on_exact_grid']==4
    assert c['both_sources_observations']==2 and c['xy_only_observations']==2
    assert r['sync']['xy_differences'][0]['max']==0


def test_clock_overlap_never_crosses_period_and_disagreement_excludes_spatial(tmp_path,contextual_metadata):
    p=pose(0,period=2,timestamp='00:45:00.00')
    r=quality(tmp_path,contextual_metadata,[p],tracking=[frame(0,1,'00:45:00.00')])
    assert r['sync']['counts']['period_disagreement']==1 and not r['sync']['xy_differences']
    r=quality(tmp_path,contextual_metadata,[pose(timestamp='00:00:00.04')])
    assert r['sync']['counts']['clock_disagreement']==1 and not r['sync']['xy_differences']


def test_flag_and_xy_discrepancies_are_described(tmp_path,contextual_metadata):
    p=pose(detected=False);p['player_data'][0]['x']+=.3
    r=quality(tmp_path,contextual_metadata,[p])
    assert r['sync']['counts']['flag_disagreements']==1
    assert r['sync']['xy_differences'][0]['max']==pytest.approx(.3)


def test_rational_phase_edges_and_no_double_roles(tmp_path,contextual_metadata):
    r=quality(tmp_path,contextual_metadata,[pose(i) for i in range(2,6)],phase_rows=[phase(frame_start='1',frame_end='2')])
    p=r['by_phase'][0]
    assert p['expected_whole_phase_pose_slots']==2 and p['frames']==2
    assert p['player_observations']==2 and r['counts']['player_observations']==4


def test_events_odd_grid_and_temporal_conflicts_not_simultaneous(tmp_path,contextual_metadata):
    r=quality(tmp_path,contextual_metadata,[pose(i) for i in range(6)],event_rows=[event(frame_start='1',time_start='00:00.1'),event(event_id='x',frame_start='0',time_start='00:00.04')])
    assert r['event_associations'][0]['pose_status']=='NOT_ON_POSE_GRID'
    assert r['event_associations'][2]['pose_status']=='CLOCK_DISAGREEMENT'
    assert not any(x['simultaneous_pose_tracking'] for x in r['event_associations'])


def test_resource_limit_never_certifies_partial_file(tmp_path,contextual_metadata):
    r=quality(tmp_path,contextual_metadata,[pose(),pose(1),pose(2)],config=PoseConfig(max_frames=2))
    assert not r['complete'] and not r['count_exact'] and r['status']=='FAIL'


@pytest.fixture
def pose_inputs(contextual_inputs):
    from defensive_intelligence.quality import fingerprint
    from defensive_intelligence.catalog import local_path
    root,manifest,tree,paths=contextual_inputs
    manifest.update(frame_rate_fps=25,tracking_frame_rate_fps=10,
                    sample={'file':'sample.jsonl.gz','match_id':11,'pose_frames':2,'joint_observations':58})
    sample=local_path('11','pose_sample',manifest,root);sample.parent.mkdir(parents=True)
    sample.write_bytes(gzip.compress(('\n'.join(json.dumps(pose(i)) for i in range(2))+'\n').encode()))
    info=fingerprint(sample);tree['tree'].append({'path':sample.relative_to(root).as_posix(),'type':'blob','size':info['size_bytes'],'sha':info['git_blob_sha1']})
    return root,manifest,tree,paths,sample


def test_pipeline_sample_stage_a_exports_and_portability(pose_inputs,tmp_path,monkeypatch):
    root,m,t,paths,sample=pose_inputs;before=sample.read_bytes();monkeypatch.chdir(tmp_path)
    bundle=run_pose('11',m,t,root);folder=save_pose(bundle,root)
    assert bundle['stage_a']['approved'] and bundle['original_unchanged'] and sample.read_bytes()==before
    assert all((folder/name).exists() for name in [*TABLES,*SUMMARIES])
    with (folder/'body-pose-quality-by-joint.csv').open(encoding='utf-8-sig',newline='') as f:rows=list(csv.DictReader(f))
    assert len(rows)==29 and rows[0]['source_scope']=='sample' and rows[0]['pose_source_revision']=='a'*40


def test_sample_count_mismatch_blocks_stage_a(pose_inputs):
    root,m,t,_,_=pose_inputs;m['sample']['joint_observations']=999
    assert not run_pose('11',m,t,root)['stage_a']['approved']


def test_sample_phase_label_disagreement_preserves_observed_interval(pose_inputs):
    root,m,t,_,_=pose_inputs;m['sample']['phase_index']=77
    r=run_pose('11',m,t,root)
    assert r['stage_a']['approved'] and r['stage_a']['observed_phase_indices']==[0]
    assert any(x['rule']=='sample_phase_reference_difference' for x in r['quality']['issues'])


def test_histogram_merge_preserves_counts_bins_and_thresholds():
    one=Distribution(thresholds=(3,7));a=Distribution(thresholds=(3,7));b=Distribution(thresholds=(3,7))
    for x in range(10):one.add(x);(a if x%2 else b).add(x)
    a.merge(b)
    assert list(a.counts)==list(one.counts) and a.result()['thresholds']==one.result()['thresholds']
    assert a.result()['mean']==pytest.approx(one.result()['mean'])


def test_ambiguous_tracking_identity_excludes_comparison(tmp_path,contextual_metadata):
    r=quality(tmp_path,contextual_metadata,[pose()],tracking=[frame(0),frame(0)])
    assert r['sync']['counts']['ambiguous']==1 and not r['sync']['xy_differences']


def test_cancelled_analysis_preserves_sources(pose_inputs):
    root,m,t,paths,sample=pose_inputs;before=sample.read_bytes()
    with pytest.raises(InterruptedError):run_pose('11',m,t,root,cancel=lambda:True)
    assert sample.read_bytes()==before and not (root/'derived/body-pose-quality').exists()


def test_saved_report_hash_is_verified(pose_inputs):
    from defensive_intelligence.pose_pipeline import load_saved_pose
    root,m,t,_,_=pose_inputs;folder=save_pose(run_pose('11',m,t,root),root)
    (folder/'body-pose-analysis.json').write_bytes(b'{}')
    with pytest.raises(ValueError,match='integrity'):load_saved_pose('11','sample',root)
