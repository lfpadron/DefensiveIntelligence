import csv
import hashlib
import io
import json
from dataclasses import replace
import pytest

from defensive_intelligence.tracking_quality import TrackingConfig, analyze_tracking, seconds, finite
from defensive_intelligence.tracking_exports import save_report, summary_json, table_csv, report_identity


@pytest.fixture
def metadata():
    def player(pid, team, start, end, red=0):
        return {'id':pid,'team_id':team,'red_card':red,'short_name':str(pid),
                'playing_time':{'by_period':[] if start is None else [dict(name='period_1',start_frame=start,end_frame=end)]}}
    return {'id':11,'pitch_length':100,'pitch_width':60,'home_team':{'id':100},'away_team':{'id':200},
            'match_periods':[{'period':1,'name':'period_1'},{'period':2,'name':'period_2'}],
            'players':[player(1,100,0,1),player(2,100,2,3),player(3,200,0,1,1),player(4,200,None,None)]}


def player(pid=1, x=0., y=0., detected=True):
    return dict(player_id=pid,x=x,y=y,is_detected=detected)


def frame(n=0, period=1, ps=None, timestamp=None, **kwargs):
    return dict(frame=n,period=period,timestamp=timestamp or f'00:00:{n/10:05.2f}',
                player_data=ps if ps is not None else [player()],
                ball_data=dict(x=0.,y=0.,z=0.,is_detected=True),possession={'group':'home team','player_id':1},**kwargs)


def analyze(tmp_path, metadata, frames, **kwargs):
    path=tmp_path/'fixture with spaces.jsonl'
    path.write_text('\n'.join(json.dumps(x) if not isinstance(x,str) else x for x in frames)+'\n',encoding='utf-8')
    original=path.read_bytes()
    source={'revision':'a'*40,'expected':{'sha256':hashlib.sha256(original).hexdigest(),'size_bytes':len(original)}}
    report=analyze_tracking(path,metadata,source=source,**kwargs)
    assert path.read_bytes()==original
    assert report['original_unchanged'] is (True if report['complete'] else None)
    return report


def issue(report, rule): return next(x for x in report['issues'] if x['rule']==rule)


def test_temporal_duplicates_disorder_gaps_and_periods(tmp_path, metadata):
    r=analyze(tmp_path,metadata,[frame(0),frame(2),frame(2),frame(1),frame(20,period=2),frame(21,period=2)])
    assert r['counts']['total_frames']==6 and r['counts']['valid_frames']==6
    assert r['counts']['duplicate_frames']==1
    assert r['counts']['out_of_order_pairs']==1
    # Duplicate reset prevents a bridge in kinematics, but ordering is assessed on actual adjacent records.
    assert r['by_period'][0]['inferred_missing_grid_frames']==0
    assert r['by_period'][1]['inferred_missing_grid_frames']==0
    assert r['counts']['discontinuities']==1
    assert r['kinematics'][0]['pairs']==1  # Only frame20 ->21 in period2.
    assert r['count_exact']


def test_out_of_order_and_inferred_missing(tmp_path, metadata):
    r=analyze(tmp_path,metadata,[frame(0),frame(3),frame(2)])
    p=r['by_period'][0]
    assert p['out_of_order_pairs']==1 and p['inferred_missing_grid_frames']==1
    assert p['effective_frequency_hz']==pytest.approx(2/.3)
    assert not r['kinematics']


def test_unassigned_halftime_and_bad_cadence(tmp_path, metadata):
    blank=frame(2);blank['period']=None;blank['timestamp']=None
    r=analyze(tmp_path,metadata,[frame(0),blank,frame(3,period=2,timestamp='00:45:00.00'),frame(4,period=2,timestamp='00:45:01.00')])
    assert r['counts']['unassigned_period_frames']==1
    assert r['counts'].get('invalid_temporal_frames',0)==0
    assert r['counts']['discontinuities']==0 and r['counts']['cadence_mismatches']==1
    assert r['by_period'][2]['inferred_missing_grid_frames'] is None


def test_substitution_red_card_and_bench_denominators(tmp_path, metadata):
    r=analyze(tmp_path,metadata,[frame(0,ps=[player(1),player(3)]),frame(1,ps=[player(1),player(3)]),
                               frame(2,ps=[player(2)]),frame(3,ps=[player(2)])])
    rows={x['player_id']:x for x in r['by_player']}
    for pid in ['1','2','3']:
        assert rows[pid]['expected_frames']==2 and rows[pid]['interval_coverage_fraction']==1
        assert rows[pid]['presence_fraction']==.5
    assert rows['4']['expected_frames']==0 and rows['4']['interval_coverage_status']=='NOT_APPLICABLE'
    home=next(x for x in r['by_team'] if x['team']=='100')
    assert home['expected_player_frames']==4 and home['interval_coverage_fraction']==1
    assert sorted(x['unique_players'] for x in r['player_count_distribution'] if x['team']=='all')==[1,2]


def test_unknown_duplicate_and_missing_player_ids(tmp_path, metadata):
    r=analyze(tmp_path,metadata,[frame(0,ps=[player(1),player(1),player(99),player(None)])])
    assert r['unique_players_observed']==2 and r['unknown_player_ids']==['99']
    assert r['counts']['player_observations']==4
    assert issue(r,'duplicate_player')['count']==1
    assert issue(r,'invalid_player_id')['count']==1
    assert next(x for x in r['by_player'] if x['player_id']=='1')['frames_present']==1


@pytest.mark.parametrize('bad',[None,'bad',True,float('inf'),float('nan')])
def test_bad_coordinates_and_detection_states(tmp_path, metadata,bad):
    r=analyze(tmp_path,metadata,[frame(0,ps=[player(1,x=bad,detected=None),player(2,detected=False),player(3,detected='true')])])
    assert r['counts']['player_detection_missing']==1 and r['counts']['player_detection_invalid']==1
    assert r['counts']['player_extrapolated']==1
    assert issue(r,'xy_missing' if bad is None else 'xy_invalid')['count']==1
    summary_json(r)  # Non-finite source values must not leak into exports.


def test_outside_pitch_is_contextual_and_uses_actual_dimensions(tmp_path, metadata):
    r=analyze(tmp_path,metadata,[frame(0,ps=[player(x=51)])])
    assert issue(r,'outside_pitch')['impact']=='CONTEXTUAL'
    assert issue(r,'outside_pitch')['status']=='WARNING'
    metadata.pop('pitch_width')
    r=analyze(tmp_path,metadata,[frame(0,ps=[player(x=51)])])
    assert issue(r,'outside_pitch')['status']=='NOT_EVALUATED'


def test_speed_acceleration_classes_and_no_gap_bridging(tmp_path, metadata):
    frames=[frame(0,ps=[player(x=0)]),frame(1,ps=[player(x=1)]),frame(2,ps=[player(x=4)]),
            frame(4,ps=[player(x=100)]),frame(5,ps=[player(x=101,detected=False)]),frame(6,ps=[player(x=102,detected=False)])]
    r=analyze(tmp_path,metadata,frames)
    rows={x['detection_class']:x for x in r['kinematics'] if x['kind']=='player'}
    assert rows['detected']['pairs']==2 and rows['detected']['max_speed_m_s']==pytest.approx(30)
    assert rows['detected']['max_acceleration_m_s2']==pytest.approx(200)
    assert rows['mixed']['pairs']==1 and rows['extrapolated']['pairs']==1
    assert issue(r,'speed_review')['count']==1 and issue(r,'acceleration_review')['count']==1
    assert issue(r,'speed_review')['status']=='WARNING'


def test_absent_entity_and_duplicate_entity_break_chain(tmp_path, metadata):
    r=analyze(tmp_path,metadata,[frame(0),frame(1,ps=[]),frame(2),frame(3,ps=[player(),player()]),frame(4)])
    assert not [x for x in r['kinematics'] if x['kind']=='player']


def test_null_possession_and_inconsistent_team(tmp_path, metadata):
    a=frame(0);a['possession']=None;a['ball_data']=None
    b=frame(1);b['possession']={'group':'away team','player_id':1}
    c=frame(2);c['possession']={'group':'home team','player_id':99}
    r=analyze(tmp_path,metadata,[a,b,c])
    assert issue(r,'possession_player_missing')['impact']=='INFORMATIONAL'
    assert issue(r,'possession_team_mismatch')['count']==1
    assert issue(r,'possession_player_unknown')['count']==1
    assert issue(r,'ball_missing')['count']==1


def test_malformed_frames_and_bounded_examples(tmp_path, metadata):
    r=analyze(tmp_path,metadata,['bad']*9+[{},frame(1)])
    assert r['counts']['malformed_frames']==10 and r['counts']['valid_frames']==1
    assert len(issue(r,'malformed_frame')['examples'])==5 and r['status']=='FAIL'


@pytest.mark.parametrize('limit,value',[('max_unique_frames',1),('max_line_bytes',10),('max_timeline_bins',1)])
def test_limits_never_claim_complete_count(tmp_path,metadata,limit,value):
    config=replace(TrackingConfig(),**{limit:value})
    r=analyze(tmp_path,metadata,[frame(0),frame(100)],config=config)
    assert not r['complete'] and not r['count_exact']
    assert issue(r,'resource_limit')['status']=='NOT_EVALUATED'


@pytest.mark.parametrize('bins',[1,5,10])
def test_exports_identity_and_configurable_timeline(tmp_path,metadata,bins):
    r=analyze(tmp_path,metadata,[frame(0),frame(10),frame(60)],config=TrackingConfig(bin_seconds=bins))
    assert all(x['bin_seconds']==bins for x in r['timeline'])
    data=list(csv.DictReader(io.StringIO(table_csv(r,'timeline').decode('utf-8-sig'))))
    assert data[0]['source_revision']=='a'*40 and 'units_and_denominators_json' in data[0]
    root=tmp_path/'external cache'; folder=save_report(r,root)
    assert folder.is_relative_to(root)
    assert len(list(folder.glob('tracking-quality-*')))==5
    assert json.loads((folder/'tracking-quality-summary.json').read_text(encoding='utf-8'))['count_exact']
    original_key=report_identity(r);r['configuration']['bin_seconds']=99
    assert report_identity(r)!=original_key


def test_no_interval_claim_without_metadata(tmp_path, metadata):
    metadata['players'][0].pop('playing_time')
    r=analyze(tmp_path,metadata,[frame(0)])
    row=next(x for x in r['by_player'] if x['player_id']=='1')
    assert row['expected_frames'] is None and row['interval_coverage_fraction'] is None
    team=next(x for x in r['by_team'] if x['team']=='100')
    assert team['interval_coverage_fraction'] is None and not team['intervals_known']


def test_external_mutation_is_detected(tmp_path,metadata):
    path=tmp_path/'changing.jsonl'
    path.write_text('\n'.join(json.dumps(frame(i)) for i in range(1001)),encoding='utf-8')
    def mutate(n,total):
        if n<total:
            with path.open('r+b') as f: f.write(b'[')
    r=analyze_tracking(path,metadata,progress=mutate)
    assert r['complete'] and not r['count_exact'] and r['original_unchanged'] is False
    assert issue(r,'original_unchanged')['status']=='FAIL'


def test_content_expectation_mismatch(tmp_path,metadata):
    path=tmp_path/'wrong expectation.jsonl';path.write_text(json.dumps(frame()),encoding='utf-8')
    r=analyze_tracking(path,metadata,source={'expected':{'sha256':'f'*64}})
    assert r['status']=='FAIL' and issue(r,'expected_content')['status']=='FAIL'


def test_finite_extreme_coordinates_do_not_break_json_export(tmp_path,metadata):
    r=analyze(tmp_path,metadata,[frame(0,ps=[player(x=-1e308)]),frame(1,ps=[player(x=1e308)])])
    assert issue(r,'kinematics_nonfinite')['count']==1
    summary_json(r)


def test_aggregate_numeric_overflow_keeps_finite_means(tmp_path,metadata):
    r=analyze(tmp_path,metadata,[frame(0,ps=[player(x=0)]),frame(1,ps=[player(x=1e307)]),frame(2,ps=[player(x=2e307)])])
    row=next(x for x in r['kinematics'] if x['kind']=='player')
    assert row['speed_sum_m_s'] is None and finite(row['mean_speed_m_s'])
    summary_json(r)


def test_entity_namespace_cannot_collide_with_unknown_string_id(tmp_path,metadata):
    r=analyze(tmp_path,metadata,[frame(0,ps=[player('__ball__')]),frame(1,ps=[player('__ball__',x=1)])])
    assert r['counts']['player_compatible_pairs']==1 and r['counts']['ball_compatible_pairs']==1
    assert {x['kind'] for x in r['kinematics']}=={'player','ball'}


def test_timestamp_and_numeric_edge_cases():
    assert seconds('00:45:00.10')==2700.1
    for value in [None,'bad','00:60:00','00:00:nan','-1:00:00']:
        assert seconds(value) is None
    assert not finite(True) and not finite(10**1000)


@pytest.mark.parametrize('config',[{'bin_seconds':2},{'expected_fps':0},{'max_players':1.5},{'player_speed_review_m_s':float('nan')}])
def test_invalid_configuration(config):
    with pytest.raises(ValueError): TrackingConfig(**config)
