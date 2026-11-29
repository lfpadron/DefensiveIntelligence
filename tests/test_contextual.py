import csv
from dataclasses import replace
import hashlib
import io
import json
from pathlib import Path
import pytest
from defensive_intelligence.contextual_contracts import (ContextConfig,clock_seconds,event_absolute_xy,EPV_FIELDS,PRESSURE_FIELDS)
from defensive_intelligence.contextual_quality import analyze_events,analyze_phases
from defensive_intelligence.contextual_sync import PhaseIndex,synchronize
from defensive_intelligence.contextual_pipeline import run_contextual,save_contextual,table_csv,SUMMARIES,TABLES


@pytest.fixture
def contextual_metadata():
    return dict(id=11,pitch_length=100,pitch_width=60,home_team={'id':100},away_team={'id':200},
        home_team_side=['right_to_left','left_to_right'],players=[{'id':1,'team_id':100},{'id':2,'team_id':200}],
        match_periods=[dict(period=1,start_frame=0,end_frame=20),dict(period=2,start_frame=20,end_frame=40)])


def event(**kw):
    result=dict(event_id='e1',index='1',match_id='11',period='1',frame_start='0',frame_end='1',
        time_start='00:00.0',time_end='00:00.1',duration='0.1',event_type='player_possession',event_type_id='8',
        event_subtype='',event_subtype_id='',player_id='1',team_id='100',player_in_possession_id='',
        attacking_side='right_to_left',attacking_side_id='2',x_start='2',y_start='3',x_end='2',y_end='3',
        possession_epv_total='0.1',overall_pressure_start='low_pressure',overall_pressure_start_id='2')
    result.update(kw);return result


def phase(**kw):
    result=dict(index='0',match_id='11',period='1',frame_start='0',frame_end='10',time_start='00:00.0',time_end='00:01.0',duration='1',
        attacking_side='right_to_left',attacking_side_id='2',team_in_possession_id='100',
        team_in_possession_phase_type='transition',team_in_possession_phase_type_id='4',
        team_out_of_possession_phase_type='defending_transition',team_out_of_possession_phase_type_id='11')
    result.update(kw);return result


def frame(n=0,period=1,ts=None,ps=None,ball=True):
    return dict(frame=n,period=period,timestamp=ts or f'00:00:{n/10:05.2f}',
        player_data=ps if ps is not None else [dict(player_id=1,x=-2,y=-3,is_detected=True),dict(player_id=2,x=3,y=4,is_detected=False)],
        ball_data=dict(x=0,y=0,is_detected=True) if ball else dict(x=None,y=None,is_detected=None),possession={'group':'home team','player_id':1})


def write_csv(path,rows):
    fields=list(dict.fromkeys(k for row in rows for k in row))
    with path.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    return path


def engines(tmp_path,metadata,events=None,phases=None,frames=None,config=None):
    events_report=analyze_events(write_csv(tmp_path/'events.csv',events or [event()]),metadata,config)
    phases_report=analyze_phases(write_csv(tmp_path/'phases.csv',phases or [phase()]),metadata,config)
    path=tmp_path/'tracking.jsonl';path.write_text('\n'.join(json.dumps(f) for f in (frames if frames is not None else [frame(0),frame(1)])),encoding='utf-8')
    r=synchronize(path,events_report['events'],phases_report['phases'],metadata,config)
    return events_report,phases_report,r


def test_conditional_fields_no_false_missing_defects(tmp_path,contextual_metadata):
    r=analyze_events(write_csv(tmp_path/'e.csv',[event(),event(event_id='e2',event_type='passing_option',event_type_id='7',possession_epv_total='',overall_pressure_start='',overall_pressure_start_id='')]),contextual_metadata)
    c=next(x for x in r['field_coverage'] if x['event_type']=='passing_option' and x['field']=='possession_epv_total')
    assert c['applicable_records']==0 and c['expected_structural_missing']==1 and c['status']=='NOT_APPLICABLE'
    c=next(x for x in r['field_coverage'] if x['event_type']=='player_possession' and x['field']=='pass_epv_total')
    assert c['missing_class']=='UNKNOWN_MISSING_REASON' and not c['column_present']
    assert not any(x['rule'].startswith('missing_required') for x in r['issues'])


@pytest.mark.parametrize('field,value',[('possession_epv_total','nan'),('overall_pressure_start_id','5'),('overall_pressure_start','new_pressure')])
def test_conditional_invalid_values_and_unknown_categories(tmp_path,contextual_metadata,field,value):
    r=analyze_events(write_csv(tmp_path/'e.csv',[event(**{field:value})]),contextual_metadata)
    assert r['issues'] and r['events'][0]['has_pressure'] is (field=='possession_epv_total')


def test_unexpected_conditional_value_and_unknown_semantics(tmp_path,contextual_metadata):
    r=analyze_events(write_csv(tmp_path/'e.csv',[event(event_type='passing_option',event_type_id='7',mystery='')]),contextual_metadata)
    assert any(x['rule']=='unexpected_conditional_value' for x in r['issues'])
    c=next(x for x in r['field_coverage'] if x['field']=='mystery')
    assert c['status']=='NOT_EVALUATED' and c['missing_unknown']==1


def test_duplicate_id_scoped_to_match_and_bad_metadata_ids(tmp_path,contextual_metadata):
    r=analyze_events(write_csv(tmp_path/'e.csv',[event(),event(),event(match_id='22'),event(event_id='e2',player_id='99')]),contextual_metadata)
    assert r['statistics']['duplicate_event_ids']==1
    assert {'unknown_player_id','match_id_mismatch'} <= {x['rule'] for x in r['issues']}


def test_unknown_type_and_no_metadata(tmp_path):
    r=analyze_events(write_csv(tmp_path/'e.csv',[event(event_type='future_event',event_type_id='100')]))
    assert r['by_type'][0]['event_type']=='future_event'
    assert all(x['applicable_records']==0 for x in r['field_coverage'])
    assert any(x['rule']=='metadata_unavailable' for x in r['issues'])


def test_malformed_csv_and_invalid_interval(tmp_path,contextual_metadata):
    p=write_csv(tmp_path/'e.csv',[event(frame_end='-1',duration='-1')])
    with p.open('a',encoding='utf-8') as f:f.write('wrong,width\n')
    r=analyze_events(p,contextual_metadata)
    assert r['statistics']['malformed_records']==1 and not r['events'][0]['interval_valid']


def test_no_temporal_reference_is_not_guessed(tmp_path,contextual_metadata):
    _,_,r=engines(tmp_path,contextual_metadata,events=[event(frame_start='',frame_end='',time_start='',time_end='')])
    assert r['event_match_counts']=={'NOT_EVALUATED':1}


def test_exact_frame_and_spatial_actor_matching(tmp_path,contextual_metadata):
    _,_,r=engines(tmp_path,contextual_metadata)
    assert r['event_match_counts']=={'EXACT':1}
    a=r['event_associations'][0]
    assert a['tracking_usable'] and a['spatial_difference_m']==0 and a['actor_detection']=='detected'
    assert a['transformed_event_xy']['x_pitch_fraction']==pytest.approx(.48)
    assert r['cohorts'][1]['tracking_usable_fraction']==1
    teams=r['by_team_period']
    assert len(teams)==2 and sum(x['observations'] for x in teams)==4
    assert all(x['unique_phase_frames']==2 and x['team_xy_fraction']==1 for x in teams)


@pytest.mark.parametrize('period',[1,2])
def test_overlapping_clocks_never_cross_periods(tmp_path,contextual_metadata,period):
    frames=[frame(10,1,'00:45:00.00'),frame(20,2,'00:45:00.00')]
    _,_,r=engines(tmp_path,contextual_metadata,events=[event(period=str(period),frame_start='',frame_end='',time_start='45:00.0',time_end='45:00.0')],frames=frames)
    a=r['event_associations'][0]
    assert a['match_status']=='EXACT' and a['matched_frame']==(10 if period==1 else 20)


def test_incompatible_period_and_match_not_joined(tmp_path,contextual_metadata):
    _,_,r=engines(tmp_path,contextual_metadata,events=[event(period='2'),event(event_id='x',match_id='22')],frames=[frame(0),frame(1)])
    assert r['event_match_counts']=={'NOT_FOUND':1,'NOT_EVALUATED':1}


@pytest.mark.parametrize('tolerance,expected',[(0,'NOT_FOUND'),(.1,'APPROXIMATE')])
def test_explicit_approximation(tmp_path,contextual_metadata,tolerance,expected):
    _,_,r=engines(tmp_path,contextual_metadata,events=[event(frame_start='99',frame_end='99',time_start='00:00.15',time_end='00:00.15')],frames=[frame(1)],config=ContextConfig(tolerance_seconds=tolerance))
    assert r['event_match_counts']=={expected:1}


def test_nearest_tie_and_duplicate_frame_are_ambiguous(tmp_path,contextual_metadata):
    _,_,r=engines(tmp_path,contextual_metadata,events=[event(frame_start='',frame_end='',time_start='00:00.15',time_end='00:00.15')],frames=[frame(1),frame(2)],config=ContextConfig(tolerance_seconds=.1))
    assert r['event_match_counts']=={'AMBIGUOUS':1}
    _,_,r=engines(tmp_path,contextual_metadata,frames=[frame(0),frame(0)])
    assert r['event_match_counts']=={'AMBIGUOUS':1} and r['counts']['unique_frames']==1


def test_exact_frame_precedes_time_fallback(tmp_path,contextual_metadata):
    _,_,r=engines(tmp_path,contextual_metadata,events=[event(frame_start='0',time_start='00:00.1')],frames=[frame(0),frame(1)])
    assert r['event_associations'][0]['matched_frame']==0
    assert r['event_associations'][0]['time_delta_seconds']==pytest.approx(-.1)
    assert r['event_associations'][0]['spatial_difference_m'] is None
    assert any(x['rule']=='event_frame_clock_disagreement' for x in r['issues'])


def test_half_open_boundaries_and_paired_roles_count_once(tmp_path,contextual_metadata):
    p=analyze_phases(write_csv(tmp_path/'p.csv',[phase(),phase(index='1',frame_start='10',frame_end='20')]),contextual_metadata)
    index=PhaseIndex(p['phases'])
    assert index.at(1,9)==(1,) and index.at(1,10)==(2,) and index.at(1,20)==()
    summary=index.segment_summary(contextual_metadata)[0]
    assert summary['declared_frame_slots']==21 and summary['without_phase_frame_slots']==1
    assert not index.issues.result()
    _,_,r=engines(tmp_path,contextual_metadata,frames=[frame(0),frame(1)])
    assert r['by_phase'][0]['frames']==2 and r['counts']['phase_unique_frames']==2


@pytest.mark.parametrize('different,rule',[(False,'redundant_phase_overlap'),(True,'incompatible_phase_overlap')])
def test_phase_overlaps_are_classified(tmp_path,contextual_metadata,different,rule):
    second=phase(index='1',frame_start='5',frame_end='15')
    if different:second.update(team_in_possession_phase_type='create',team_in_possession_phase_type_id='1',team_out_of_possession_phase_type='medium_block',team_out_of_possession_phase_type_id='9')
    _,p,r=engines(tmp_path,contextual_metadata,phases=[phase(),second],frames=[frame(5)],events=[event(frame_start='5',frame_end='5')])
    assert rule in {x['rule'] for x in p['issues']}
    assert r['counts']['phase_ambiguous_frames']==1 and r['event_phase_counts']=={'AMBIGUOUS':1}
    assert sum(x['frames'] for x in r['by_phase'])==0
    assert p['interval_segments'][0]['covered_frame_slots']==15


def test_gaps_and_empty_frame_set_equivalence(tmp_path,contextual_metadata):
    _,_,r=engines(tmp_path,contextual_metadata,frames=[frame(0,ps=[],ball=False),frame(1),frame(10,ps=[],ball=False)])
    eq=r['empty_frame_equivalence']
    assert eq['identical'] and eq['empty_player_frames']==2 and eq['intersection_frames']==2
    assert r['counts']['empty_players_phase_unique']==1 and r['counts']['empty_players_phase_none']==1
    assert r['by_phase'][0]['detected']==1 and r['by_phase'][0]['extrapolated']==1
    _,_,r=engines(tmp_path,contextual_metadata,frames=[frame(0,ps=[],ball=True)])
    assert r['empty_frame_equivalence']['identical'] is False


def test_transition_scenarios_not_fixed_sufficiency(tmp_path,contextual_metadata):
    _,_,r=engines(tmp_path,contextual_metadata,frames=[frame(i) for i in range(5)],config=ContextConfig(coverage_thresholds=(.4,.6)))
    assert [x['qualifying_phases'] for x in r['transition_scenarios']]==[1,0]
    assert r['transition_coverage_distribution']['median']==.5


def test_obe_uses_possession_direction_not_defender_direction(contextual_metadata):
    e=dict(event_type='on_ball_engagement',period=1,team_id=200,player_in_possession_id=1,
           attacking_side='left_to_right',x_start=2,y_start=3)
    point,status=event_absolute_xy(e,'start',contextual_metadata)
    assert point['x']==-2 and point['y']==-3
    e['attacking_side']='right_to_left'
    assert event_absolute_xy(e,'start',contextual_metadata)[0] is None


@pytest.mark.parametrize('metadata',[{}, {'pitch_length':None,'pitch_width':60}])
def test_spatial_unknown_metadata_not_guessed(metadata):
    assert event_absolute_xy({'x_start':2,'y_start':3},'start',metadata)[0] is None


def test_missing_actor_or_ball_excludes_usable_cohort(tmp_path,contextual_metadata):
    _,_,r=engines(tmp_path,contextual_metadata,frames=[frame(0,ball=False)])
    assert r['event_associations'][0]['match_status']=='EXACT' and not r['event_associations'][0]['tracking_usable']
    assert r['cohorts'][1]['tracking_usable_fraction']==0


def test_stream_limit_does_not_certify_matches(tmp_path,contextual_metadata):
    _,_,r=engines(tmp_path,contextual_metadata,frames=[frame(0),frame(1)],config=ContextConfig(max_tracking_frames=1))
    assert not r['complete'] and r['event_associations'][0]['match_status']=='NOT_EVALUATED'


@pytest.mark.parametrize('text,result',[('45:00.1',2700.1),('01:00:00.2',3600.2),('96:45.0',5805),('00:60',None),(None,None)])
def test_contextual_clock_formats(text,result):assert clock_seconds(text)==result


@pytest.mark.parametrize('kw',[{'bin_seconds':3},{'tolerance_seconds':-1},{'tolerance_seconds':float('nan')},{'coverage_thresholds':(1.1,)},{'event_anchor':'middle'}])
def test_contextual_config_validation(kw):
    with pytest.raises(ValueError):ContextConfig(**kw)


@pytest.fixture
def contextual_inputs(tmp_path,contextual_metadata):
    from defensive_intelligence.catalog import local_path
    from defensive_intelligence.quality import fingerprint
    from defensive_intelligence.provenance import record_event,source_descriptor
    root=tmp_path/'external cache';manifest={};revision='a'*40
    tree={'_source':{'revision':revision,'revision_type':'commit'},'tree':[]}
    paths={k:local_path('11',k,manifest,root) for k in ('match','events','phases','tracking')}
    paths['match'].parent.mkdir(parents=True)
    paths['match'].write_text(json.dumps(contextual_metadata),encoding='utf-8')
    write_csv(paths['events'],[event()]);write_csv(paths['phases'],[phase()])
    paths['tracking'].write_text('\n'.join(json.dumps(frame(n)) for n in range(2)),encoding='utf-8')
    for kind,path in paths.items():
        observed=fingerprint(path)
        tree['tree'].append(dict(path=path.relative_to(root).as_posix(),type='blob',size=observed['size_bytes'],sha=observed['git_blob_sha1']))
    source=source_descriptor('11','tracking',manifest,tree);source['expected']={k:v for k,v in fingerprint(paths['tracking']).items() if k!='git_blob_sha1'}
    record_event(paths['tracking'].relative_to(root).as_posix(),root,source,{'status':'PASS'},event='download')
    return root,manifest,tree,paths


def test_pipeline_exports_preservation_and_other_cwd(contextual_inputs,tmp_path,monkeypatch):
    root,m,t,paths=contextual_inputs;before={k:p.read_bytes() for k,p in paths.items()}
    other=tmp_path/'other working directory';other.mkdir();monkeypatch.chdir(other)
    bundle=run_contextual('11',m,t,root);folder=save_contextual(bundle,root)
    assert bundle['original_unchanged'] and bundle['count_exact']
    assert all(p.read_bytes()==before[k] for k,p in paths.items())
    assert all((folder/name).exists() for name in [*SUMMARIES,*TABLES])
    rows=list(csv.DictReader(io.StringIO(table_csv(bundle,'sync','by_phase').decode('utf-8-sig'))))
    assert rows[0]['source_revision']=='a'*40 and 'units_and_denominators_json' in rows[0]


def test_incompatible_revisions_refused(contextual_inputs):
    from defensive_intelligence.provenance import record_event,source_descriptor
    root,m,t,paths=contextual_inputs
    s=source_descriptor('11','events',m,t);s['revision']='b'*40
    record_event(paths['events'].relative_to(root).as_posix(),root,s,{'status':'PASS'},event='download')
    with pytest.raises(ValueError,match='revisions'):run_contextual('11',m,t,root)


def test_corrupt_original_never_overwritten(contextual_inputs):
    root,m,t,paths=contextual_inputs;paths['events'].write_bytes(b'altered original')
    with pytest.raises(ValueError,match='integrity'):run_contextual('11',m,t,root)
    assert paths['events'].read_bytes()==b'altered original'
