from copy import deepcopy
from dataclasses import replace
import json
import math
from types import SimpleNamespace
from unittest.mock import patch
import pytest
from defensive_intelligence.readiness_contracts import ReadinessConfig, EventAnchor
from defensive_intelligence.readiness_geometry import anatomical
from defensive_intelligence.readiness_circular import difference, summary, relative
from defensive_intelligence.readiness_sensitivity import sensitivity
from defensive_intelligence.readiness_temporal import dynamics, validity
from defensive_intelligence.readiness_movement import movement_edges, analyze_movement
from defensive_intelligence.readiness_context import relative_target
from defensive_intelligence.readiness_runtime import ReadinessRuntime
from defensive_intelligence.pose_replay_engine import PoseEngine
from defensive_intelligence.replay_context import ReplayContext
from defensive_intelligence.episode_selection import EpisodeSelection
from defensive_intelligence.readiness_navigation import envelope, publish, apply_cursor, compatible_selection
from defensive_intelligence.readiness_exports import export_readiness
from defensive_intelligence.readiness_graphics import individual_figure, timeline_figure, orientation_svg
from test_pose_replay import cached
from test_pose_quality import pose
from test_contextual import contextual_metadata


def body():
    points = dict(lShoulder=[-.2, 0, 1.6], rShoulder=[.2, 0, 1.6], lHip=[-.15, 0, .9], rHip=[.15, 0, .9],
        neck=[0, 0, 1.6], midHip=[0, 0, .9], lKnee=[-.15, 0, .5], rKnee=[.15, 0, .5],
        lAnkle=[-.15, 0, .1], rAnkle=[.15, 0, .1])
    return dict(player_id=1, x=0, y=0, is_detected=True,
        joints={j: dict(xyz=xyz, p90_mae_cm=0) for j, xyz in points.items()})


def metric(result, name): return result['metrics'][name]['value']


def test_anatomy_known_axes_stance_and_required_joints():
    r = anatomical(body(), ReadinessConfig())
    for name in ('shoulder_axis', 'hip_axis', 'torso_axis', 'torso_front'): assert metric(r, name) == pytest.approx(90)
    assert metric(r, 'shoulder_width_3d') == pytest.approx(.4)
    assert metric(r, 'torso_inclination') == 0
    assert metric(r, 'l_knee_angle') == 180 and metric(r, 'l_knee_flexion') == 0
    assert metric(r, 'ankle_separation_xy') == pytest.approx(.3)
    assert r['metrics']['torso_front']['required_joints'] == ['lShoulder', 'rShoulder', 'lHip', 'rHip']
    assert r['metrics']['torso_front']['p90_mae_cm']['lHip'] == 0


@pytest.mark.parametrize('degrees', [0, 30, 90, 179, 270, 359])
def test_rigid_rotation_translation_invariance(degrees):
    original = body(); moved = deepcopy(original); t = math.radians(degrees)
    for j in moved['joints'].values():
        x, y, z = j['xyz']; j['xyz'] = [10+x*math.cos(t)-y*math.sin(t), 4+x*math.sin(t)+y*math.cos(t), z+100]
    a, b = (anatomical(v, ReadinessConfig()) for v in (original, moved))
    for name in ('torso_inclination', 'shoulder_width_3d', 'l_knee_flexion', 'ankle_separation_xy'):
        assert metric(a, name) == pytest.approx(metric(b, name), abs=1e-6)
    assert difference((90+degrees)%360, metric(b, 'torso_front'))['absolute'] < 1e-8


@pytest.mark.parametrize('failure', ['missing', 'null', 'degenerate', 'nan', 'infinity', 'non_numeric'])
def test_unavailable_no_fabricated_orientation(failure):
    original = body()
    if failure == 'missing': del original['joints']['rShoulder']
    elif failure == 'null': original['joints'] = None
    else:
        original['joints']['rShoulder']['xyz'] = original['joints']['lShoulder']['xyz'] if failure == 'degenerate' else [dict(nan=float('nan'), infinity=float('inf'), non_numeric='x')[failure], 0, 1]
    result = anatomical(original, ReadinessConfig())
    assert metric(result, 'torso_front') is None and metric(result, 'torso_axis') is None
    json.dumps(result, allow_nan=False)


def test_target_geometry_does_not_infer_gaze_or_choose_front():
    b = body(); a = anatomical(b, ReadinessConfig())
    player = dict(player_id=1, team_id=100, xy=[0, 0], xy_reference=dict(status='verified', xy=[1, 0]))
    state = dict(ball=dict(xy=[0, 10]), players=[player], synchronization=dict(status='pose_only'))
    result = relative_target(state, player, a, ReadinessConfig())
    assert result['directional']['absolute'] == 0 and result['source'] == 'Body Pose'
    state['ball']['xy'] = None
    assert relative_target(state, player, a, ReadinessConfig(xy_fallback=True))['heading'] is None
    state['synchronization'] = dict(status='verified', xy_state=dict(ball=dict(xy=[11, 0])))
    result = relative_target(state, player, a, ReadinessConfig(xy_fallback=True))
    assert result['heading'] == 0 and result['origin'] == [1, 0]
    assert metric(a, 'torso_front') == 90


def test_readiness_apptest_views_parameters_and_pose_return(tmp_path, contextual_metadata, catalog_fixture):
    from dataclasses import asdict
    from streamlit.testing.v1 import AppTest
    from test_app import APP
    from test_replay_app import button
    raw = []
    for i in range(75):
        p = pose(i); p['player_data'] = [body()]; raw.append(p)
    access, _, source, _ = cached(tmp_path, raw)
    engine = PoseEngine(access, contextual_metadata, ReplayContext('11'), {'pose_sample': source}); engine.scope = 'sample'; engine.quality = None
    shape = SimpleNamespace(root=tmp_path, mid='11', sources={}, phases=[], events=[], unchanged=lambda: None)
    runtime = ReadinessRuntime(shape, pose=engine)
    selection = EpisodeSelection('11', 1, None, 'pose', 0, 75, '00:00:00', '00:00:03')
    anchor = EventAnchor('11', 1, 1_000_000, 25, 'pose', 'explicit', 'Fixture original anchor')
    at = AppTest.from_file(str(APP), default_timeout=30).run(); at.selectbox(key='selected_match_id').set_value('11').run()
    at.session_state['_episode_selections'] = {'11': asdict(selection)}
    at.session_state['_readiness'] = {'11': dict(epoch=0, runtime=runtime, explicit_anchor=anchor, exports=None)}
    at.session_state['readiness_scope_11'] = 'sample'
    at.segmented_control(key='main_view').set_value('3 · Defensive Intelligence').run()
    at.segmented_control(key='defensive_view').set_value('Defensive Readiness — F3.4').run()
    assert not at.exception
    button(at, 'Analyze selected readiness window').click().run()
    assert not at.exception and not at.error
    result = at.session_state['_readiness']['11']['result']; reads = runtime.read_count
    for view in ('Individual Body Pose', 'Timeline', 'Player comparison', 'Quality and sensitivity', 'Exports'):
        at.segmented_control(key='readiness_panel_11').set_value(view).run()
        assert not at.exception and runtime.read_count == reads
    button(at, 'Prepare readiness exports').click().run(); assert not at.exception
    at.slider(key='readiness_cursor_'+result['cache_key']).set_value(25).run()
    button(at, 'Open in Body Pose Explorer').click().run()
    assert not at.exception and at.session_state['_active_view'] == 'Body Pose Explorer — F2.2'
    assert at.session_state['_pose_replays'][('11', 'sample')]['position'] == 25
    button(at, 'Back to Defensive Readiness').click().run()
    assert not at.exception and at.session_state['_readiness']['11']['result'] is result


def test_axial_only_opposed_labels_and_bent_knee():
    b = body(); cfg = ReadinessConfig(front_convention='axial_only')
    assert metric(anatomical(b, cfg), 'torso_front') is None
    b['joints']['lHip'], b['joints']['rHip'] = b['joints']['rHip'], b['joints']['lHip']
    result = anatomical(b, ReadinessConfig())
    assert metric(result, 'torso_front') is None and metric(result, 'torso_axis') == pytest.approx(90)
    b = body(); b['joints']['lAnkle']['xyz'] = [-.15, .4, .5]
    assert metric(anatomical(b, ReadinessConfig()), 'l_knee_flexion') == pytest.approx(90)


def test_circular_wrap_axial_and_degenerate_resultants():
    assert difference(359, 1)['signed'] == 2
    assert difference(179, 1, True)['signed'] == 2
    assert difference(0, 180)['signed'] is None
    assert difference(0, 90, True)['signed'] is None
    assert summary([0, 180])['mean'] is None
    assert summary([0, 90], True)['mean'] is None
    assert difference(summary([359, 1])['mean'], 0)['absolute'] < 1e-9
    assert relative(0, 180, True)['alignment'] == 1
    assert relative(0, 180)['alignment'] == -1


def test_sensitivity_is_reproducible_and_does_not_mutate_original():
    b = body(); snapshot = deepcopy(b); cfg = ReadinessConfig()
    original = anatomical(b, cfg); a = sensitivity(b, original, cfg, 'fixture')
    assert a == sensitivity(b, original, cfg, 'fixture') and b == snapshot
    assert all(r['absolute_change'] < 1e-5 for r in a if r['pattern'] == 'common_translation')
    assert a != sensitivity(b, original, replace(cfg, perturbation_seed=7), 'fixture')
    b['is_detected'] = False
    assert anatomical(b, cfg)['metrics']['torso_front']['status'] == 'VALID'


def series(speeds, angles=None):
    result = []; x = 0
    for i, speed in enumerate(speeds):
        x += speed*.04; anatomy = anatomical(body(), ReadinessConfig())
        if angles:
            anatomy['metrics']['torso_axis']['value'] = angles[i]%180
            anatomy['metrics']['torso_front']['value'] = angles[i]%360
        result.append(dict(period=1, frame=i, ordinal=i, clock_us=i*40_000, xy=[x, 0], anatomy=anatomy, temporal_valid=True))
    return result


def test_retrospective_windows_no_future_no_wrap_no_gap_bridge():
    cfg = ReadinessConfig(); rows = series([1]*40, [359+i for i in range(40)])
    dynamics(rows, cfg)
    assert rows[1]['dynamics']['torso_front']['raw_rate_deg_s'] == pytest.approx(25)
    assert rows[20]['dynamics']['torso_front']['window_rate_deg_s'] == pytest.approx(25)
    assert rows[20]['dynamics']['torso_front']['retrospective_supported_seconds'] == .48
    prior = deepcopy(rows[20]); rows[21]['anatomy']['metrics']['torso_front']['value'] = 99; dynamics(rows, cfg)
    assert rows[20] == prior
    rows[20]['clock_us'] += 1; dynamics(rows, cfg)
    assert rows[20]['dynamics']['torso_front']['raw_rate_deg_s'] is None
    assert rows[21]['dynamics']['torso_front']['raw_rate_deg_s'] is None
    rows[1]['clock_us'] = rows[0]['clock_us']; assert validity(rows)[:2] == [False, False]


@pytest.mark.parametrize('before,after,censor,expected', [(0, 0, [], 'CHANGE_NOT_OBSERVED_WITHIN_WINDOW'),
    (1, 1, [], 'MOVEMENT_ALREADY_STARTED'), (0, 2, [], 'MOVEMENT_CHANGE_OBSERVED'),
    (0, 0, ['AUTHORIZED_SELECTION_END'], 'CENSORED')])
def test_movement_states_and_strict_prior_baseline(before, after, censor, expected):
    rows = series([before]*25+[after]*25); movement_edges(rows)
    cfg = ReadinessConfig(pre_seconds=1, post_seconds=1)
    anchor = EventAnchor('11', 1, 1_000_000, 25, 'pose', 'explicit', 'test')
    result = analyze_movement(rows, anchor, dict(pre_start_us=0, post_end_us=2_000_000, censoring=censor), cfg)
    assert result['state'] == expected and result['baseline']['median_speed_mps'] == pytest.approx(before)
    assert result['preexisting_movement'] == (before >= .5)
    if expected == 'MOVEMENT_CHANGE_OBSERVED':
        assert result['seconds_to_observed_change'] == .04
        assert result['seconds_to_confirmation'] == .24


def test_missing_baseline_not_reaction_and_gaps_not_zero_motion():
    rows = series([0]*50); rows[:25] = [dict(r, xy=None) for r in rows[:25]]; movement_edges(rows)
    r = analyze_movement(rows, EventAnchor('11', 1, 1_000_000, 25, 'pose', 'explicit', 'test'),
        dict(pre_start_us=0, post_end_us=2_000_000, censoring=[]), ReadinessConfig(pre_seconds=1, post_seconds=1))
    assert r['state'] == 'NOT_EVALUATED' and r['baseline']['net_displacement_m'] is None
    assert r['seconds_to_observed_change'] is None


def test_runtime_indexed_reuse_exportable_and_authorization(tmp_path, contextual_metadata):
    raw = []
    for i in range(75):
        p = pose(i); p['player_data'] = [body()]; raw.append(p)
    access, _, source, _ = cached(tmp_path, raw)
    engine = PoseEngine(access, contextual_metadata, ReplayContext('11'), {'pose_sample': source}); engine.scope = 'sample'; engine.quality = None
    shape = SimpleNamespace(root=tmp_path, mid='11', sources={}, unchanged=lambda: None)
    runtime = ReadinessRuntime(shape, pose=engine)
    selection = EpisodeSelection('11', 1, None, 'pose', 0, 75, '00:00:00', '00:00:03')
    anchor = EventAnchor('11', 1, 1_000_000, 25, 'pose', 'explicit', 'test')
    cfg = ReadinessConfig(pre_seconds=1, post_seconds=1)
    result = runtime.analyze(selection, anchor, 100, [1], cfg)
    assert result['summary']['original_pose_frames'] == 50 and result['summary']['selected_interval_pose_frames'] == 75
    assert result['by_player'][0]['movement']['state'] == 'CHANGE_NOT_OBSERVED_WITHIN_WINDOW'
    with patch.object(engine, 'state', side_effect=AssertionError('re-read')):
        assert runtime.analyze(selection, anchor, 100, [1], cfg) is result
        changed = runtime.analyze(selection, anchor, 100, [1], replace(cfg, angular_window=1))
        assert changed['cache_key'] != result['cache_key'] and runtime.last_access['geometry_calculations'] == 0
    assert runtime.last_access['pose_observation_reads'] == 0
    with pytest.raises(ValueError, match='outside'):
        runtime.analyze(selection, replace(anchor, clock_us=4_000_000), 100, [1], cfg)
    with pytest.raises(ValueError, match='clock conflicts'):
        runtime.analyze(selection, replace(anchor, clock_us=1_000_001), 100, [1], cfg)
    with pytest.raises(ValueError, match='fixed analyzed team'):
        runtime.analyze(selection, anchor, 200, [1], cfg)
    json.dumps(result, allow_nan=False)
    exported = export_readiness(result, tmp_path)
    receipt = json.loads((exported/'manifest.json').read_text())
    assert len([n for n in receipt['files'] if n.endswith('.csv')]) == 8
    assert receipt['selected_players'] == [1] and receipt['authorized_selection']['frame_domain'] == 'pose'
    state = {}; publish(state, result, 1, {'period': 1, 'clock_us': 1_000_000})
    assert envelope(result)['schema_version'] == '1.0.0' and envelope(result)['anchor_frame_domain'] == 'pose'
    target = dict(_readiness_cursor={'period': 1, 'clock_us': 1_000_000}, position=0)
    apply_cursor(target, [dict(period=1, clock_us=0), dict(period=2, clock_us=1_000_000)])
    assert target['position'] == 0 and target['readiness_cursor_status'] == 'NO_EXACT_CLOCK_IN_TARGET_PRODUCT'


def test_semantically_equal_timestamps_preserve_selection():
    a = EpisodeSelection('11', 1, 4, 'xy', 10, 20, '00:01.0', '00:02.0', 2, 3)
    b = replace(a, start_timestamp='00:00:01.000000', end_timestamp='00:00:02.000000')
    assert a.token != b.token and compatible_selection(a, b)
    assert not compatible_selection(a, replace(b, seconds_after=5))
    assert not compatible_selection(a, replace(b, period=2))


def test_transient_crossing_and_confirmed_run_have_separate_onsets():
    rows = series([0]*25+[2, 2, 0, 0, 0]+[2]*20); movement_edges(rows)
    r = analyze_movement(rows, EventAnchor('11', 1, 1_000_000, 25, 'pose', 'explicit', 'test'),
        dict(pre_start_us=0, post_end_us=2_000_000, censoring=[]), ReadinessConfig(pre_seconds=1, post_seconds=1))
    assert r['first_change_us'] == 1_040_000
    assert r['confirmed_change_start_us'] == 1_200_000 and r['confirmation_us'] == 1_400_000


def test_missing_orientation_and_period_change_break_derivatives():
    rows = series([1]*30); rows[5]['anatomy']['metrics']['torso_front']['value'] = None
    rows[10]['period'] = 2; dynamics(rows, ReadinessConfig()); movement_edges(rows)
    for index in (5, 6, 10, 11): assert rows[index]['dynamics']['torso_front']['raw_rate_deg_s'] is None
    assert rows[10]['movement']['speed_mps'] is None and rows[11]['movement']['speed_mps'] is None


@pytest.mark.parametrize('configuration', [dict(pre_seconds=0), dict(post_seconds=31), dict(angular_window=.01),
    dict(minimum_coverage=1.1), dict(speed_change=float('nan')), dict(perturbation_m=float('inf')),
    dict(front_convention='ball_facing'), dict(target='gaze'), dict(perturbation_patterns=('unknown',))])
def test_bounded_finite_explicit_configuration(configuration):
    with pytest.raises(ValueError): ReadinessConfig(**configuration)


def test_error_metadata_does_not_convert_provider_p90_to_confidence():
    b = body(); b['joints']['lHip']['p90_mae_cm'] = -1; b['joints']['rHip']['p90_mae_cm'] = float('nan')
    result = anatomical(b, ReadinessConfig())
    assert result['metrics']['torso_front']['error_status']['lHip'] == 'missing_or_invalid'
    assert result['metrics']['torso_front']['p90_mae_cm']['rHip'] is None
    assert metric(result, 'torso_front') == 90
    json.dumps(result, allow_nan=False)
