from copy import deepcopy
from dataclasses import asdict, replace
import hashlib
import json

import pytest

from defensive_intelligence.breakdown_contracts import BreakdownConfig, ReferenceConfig, Threshold, from_plain
from defensive_intelligence.breakdown_runtime import analyze_prepared
from defensive_intelligence.breakdown_detectors import combine, change
from defensive_intelligence.breakdown_quality import DiagnosticGeometry
from defensive_intelligence.breakdown_exports import export_breakdown
from defensive_intelligence.defensive_contracts import candidate_selection, envelope, publish_candidate, timestamp
from defensive_intelligence.shape_contracts import POPULATIONS, UNITS
from defensive_intelligence.shape_geometry import geometry
from defensive_intelligence.temporal_reference import build_references


def synthetic(scales=None, *, mutate=None, ball=True):
    scales = scales or [1]*20+[2]*20+[1]*20
    frames = []
    for i, scale in enumerate(scales):
        sx, sy = scale if isinstance(scale, tuple) else (scale, scale)
        players = [dict(player_id=j+1, team_id=10, xy=[x*sx, y*sy], detection='detected', name=str(j+1), number=j+1)
            for j, (x, y) in enumerate([(-8, 0), (-2, -1), (-2, 1), (2, 1), (2, -1)])]
        if mutate: players = mutate(i, players)
        ball_record = dict(xy=[0, 0] if ball else None, detection='detected')
        populations = {}
        for pop in POPULATIONS:
            chosen = [p for p in players if ('outfield' not in pop or p['player_id'] != 1)
                and (not pop.startswith('detected') or p['detection'] == 'detected')]
            g = geometry(chosen, ball_record)
            g['quality'] = dict(included=len(chosen), detected=sum(p['detection'] == 'detected' for p in chosen),
                extrapolated=sum(p['detection'] == 'extrapolated' for p in chosen),
                unknown_detection=sum(p['detection'] == 'unknown' for p in chosen),
                expected_count=4 if 'outfield' in pop else 5, expected_coverage=len(chosen)/(4 if 'outfield' in pop else 5),
                missing_expected_ids=[], ball_available=ball, ball_detection='detected', issues=[])
            populations[pop] = g
        frames.append(dict(match_id='11', period=1, frame=i, ordinal=i, clock_us=i*100_000,
            timestamp=timestamp(i*100_000), relative_seconds=i/10-2, segment=0, zone='official' if i >= 20 else 'before',
            phase_id=4, analyzed_team=10, populations=populations, ball=ball_record, tracking_possession=None,
            tracking_group_team=None, tracking_player_team_inferred=None, phase_possession=[],
            context=dict(phases=[], events=[], warnings=[]), issues=[]))
    return dict(version='1.0.0', eligibility='Unverified', cache_key='synthetic-shape',
        selection=dict(match_id='11', period=1, phase_id=4, frame_domain='xy', start_frame=20, end_frame=len(scales),
            start_timestamp=timestamp(2_000_000), end_timestamp=timestamp(len(scales)*100_000), seconds_before=2.0, seconds_after=0.0),
        analyzed_team=10, frames=frames, sources={'tracking': {'sha256': 'fixture'}}, window={}, units=UNITS,
        pitch=dict(length_m=105, width_m=68), teams=[dict(id=10, name='A'), dict(id=20, name='B')], configuration={})


def run(bundle=None, **kwargs):
    return analyze_prepared(bundle or synthetic(), BreakdownConfig(**kwargs))[0]


def test_constant_geometry_is_evaluable_without_candidates():
    r = run(synthetic([1]*60))
    assert r['summary']['status'] == 'NO_CANDIDATES' and r['summary']['evaluable'] == 40
    assert r['timeline'][20]['indicators']['hull_area']['absolute'] == 0


def test_abrupt_expansion_clock_boundaries_confirmation_and_end():
    r = run(); c, = r['candidates']
    assert (c['start_index'], c['confirmation_index'], c['last_index'], c['end_index']) == (20, 25, 39, 40)
    assert c['supported_seconds'] == pytest.approx(1.9)
    e = r['timeline'][20]['indicators']['hull_area']
    assert (e['value'], e['reference'], e['absolute'], e['relative'], e['rate']) == (32, 8, 24, 3, 240)


def test_progressive_expansion_and_backward_rate():
    r = run(synthetic([1]*20+[1+.05*j for j in range(40)]), thresholds=(Threshold('width', relative=.2),))
    c, = r['candidates']
    assert c['start_index'] >= 24 and c['confirmation_index'] == c['start_index']+5
    assert r['timeline'][35]['indicators']['width']['rate'] == pytest.approx(1)


@pytest.mark.parametrize('scale,indicator,other', [((2, 1), 'depth', 'width'), ((1, 2), 'width', 'depth')])
def test_longitudinal_and_transverse_expansion(scale, indicator, other):
    b = synthetic([1]*20+[scale]*20+[1]*20)
    assert len(run(b, thresholds=(Threshold(indicator),))['candidates']) == 1
    assert run(b, thresholds=(Threshold(other),))['candidates'] == []


def test_individual_separation_keeps_player_identity():
    def isolate(i, players):
        if i >= 20: players[-1]['xy'] = [25, -1]
        return players
    r = run(synthetic([1]*60, mutate=isolate), thresholds=(Threshold('nearest_max'),))
    assert r['candidates']
    changes = r['observation_quality'][20]['player_changes']
    assert next(p for p in changes if p['player_id'] == 5 and p['indicator'] == 'nearest_distance')['absolute'] > 10


def test_ball_absence_is_not_zero_separation():
    r = run(synthetic(ball=False), thresholds=(Threshold('ball_nearest'),))
    assert r['summary']['status'] == 'NOT_EVALUATED' and not r['candidates']
    assert r['timeline'][30]['indicators']['ball_nearest']['value'] is None


@pytest.mark.parametrize('mode', ['fixed', 'rolling', 'selected'])
def test_reference_insufficiency(mode):
    r = run(reference=ReferenceConfig(mode=mode, window_seconds=100, start_offset=-100, min_frames=100))
    assert r['summary']['status'] == 'NOT_EVALUATED'


def test_zero_reference_keeps_absolute_without_division():
    b = synthetic([0]*20+[2]*40)
    relative = run(b, thresholds=(Threshold('width'),))
    assert relative['summary']['status'] == 'NOT_EVALUATED'
    e = relative['timeline'][20]['indicators']['width']
    assert e['absolute'] == 4 and e['relative'] is None and e['relative_status'] == 'NOT_APPLICABLE'
    assert run(b, thresholds=(Threshold('width', absolute=1, relative=None),))['candidates']


@pytest.mark.parametrize('mode', ['fixed', 'rolling', 'selected'])
def test_no_future_information_in_references(mode):
    b = synthetic(); cfg = ReferenceConfig(mode=mode)
    first = build_references(b, 'outfield', ['width'], cfg)
    b['frames'][40]['populations']['outfield']['metrics']['width'] = 999999
    second = build_references(b, 'outfield', ['width'], cfg)
    assert first[:41] == second[:41]
    for i, r in enumerate(second):
        assert all(b['frames'][j]['clock_us'] < b['frames'][i]['clock_us'] for j in r['indexes'])


def test_selected_reference_cannot_evaluate_before_its_end():
    r = run(reference=ReferenceConfig(mode='selected', start_offset=0, end_offset=1))
    assert all(row['decision'] is None for row in r['timeline'][:30])
    assert r['references'][30]['indexes'] == list(range(20, 30))


def test_absolute_relative_both_and_strict_thresholds():
    b = synthetic()
    assert not run(b, thresholds=(Threshold('width', absolute=2, relative=None),))['candidates']
    assert run(b, thresholds=(Threshold('width', absolute=1.9, relative=.5),))['candidates']
    assert not run(b, thresholds=(Threshold('width', absolute=1.9, relative=1),))['candidates']


def test_persistence_uses_elapsed_clock_not_row_count():
    b = synthetic([1]*20+[2]*5+[1]*35)
    assert not run(b, persistence_seconds=.5)['candidates']
    assert run(b, persistence_seconds=.4)['candidates'][0]['confirmation_index'] == 24


@pytest.mark.parametrize('rule,expected', [('ANY', True), ('ALL', False)])
def test_indicator_combination(rule, expected):
    r = run(synthetic([1]*20+[(2, 1)]*40), thresholds=(Threshold('width'), Threshold('depth')), combination=rule)
    assert bool(r['candidates']) is expected


@pytest.mark.parametrize('values,rule,expected', [([True, None], 'ANY', True), ([False, None], 'ANY', None),
    ([False, None], 'ALL', False), ([True, None], 'ALL', None)])
def test_three_valued_combination(values, rule, expected):
    assert combine(values, rule) is expected


def test_right_truncation_has_unknown_end_and_nominal_navigation_only():
    r = run(synthetic([1]*20+[2]*40)); c, = r['candidates']
    assert c['truncated_right'] and not c['end_known'] and c['end_us'] is None
    s = candidate_selection(r, c)
    assert s.end_frame == 60 and s.phase_id is None and s.frame_domain == 'xy'
    assert c['supported_seconds'] == 3.9


def test_empty_frame_breaks_candidate_and_cannot_be_bridged():
    b = synthetic([1]*20+[2]*40, mutate=lambda i, p: [] if i == 30 else p)
    r = run(b, reference=ReferenceConfig(mode='rolling', window_seconds=3, min_coverage=.2), separation_seconds=100)
    for c in r['candidates']:
        assert not c['start_index'] < 30 < c['last_index']
    assert r['timeline'][30]['decision'] is None


@pytest.mark.parametrize('alter', ['frame_gap', 'clock_overlap', 'period', 'missing_clock'])
def test_discontinuities_never_join_candidates(alter):
    b = synthetic([1]*20+[2]*40)
    if alter == 'frame_gap': b['frames'][30]['frame'] = 999
    elif alter == 'clock_overlap': b['frames'][30]['clock_us'] = b['frames'][29]['clock_us']
    elif alter == 'period':
        for f in b['frames'][30:]: f['period'] = 2
    else: b['frames'][30]['clock_us'] = None
    r = run(b, separation_seconds=100)
    assert all(not c['start_index'] < 30 < c['last_index'] for c in r['candidates'])
    assert all(ref['requested_end_us'] is None or all(b['frames'][j]['period'] == b['frames'][i]['period'] for j in ref['indexes']) for i, ref in enumerate(r['references']))


def test_minimum_separation_groups_only_evaluated_false_gap():
    b = synthetic([1]*20+[2]*10+[1]*2+[2]*10+[1]*18)
    r = run(b, separation_seconds=.3)
    c, = r['candidates']; assert len(c['runs']) == 2 and c['supported_seconds'] == 1.8
    assert c['span_seconds'] == 2.1


def test_substitution_composition_common_players_not_temporal_motion():
    def substitute(i, p):
        if i >= 20: p[-1]['player_id'] = 6
        return p
    r = run(synthetic([1]*60, mutate=substitute))
    assert not r['candidates']
    q = r['observation_quality'][20]; assert q['composition_changed']
    common = q['common_players']['hull_area']
    assert common['ids'] == [2, 3, 4] and common['pairs'] == 3 and common['absolute'] == 0


def test_departure_retains_unknown_quality_without_inventing_player():
    b = synthetic([1]*60, mutate=lambda i, p: p[:-1] if i >= 20 else p)
    for f in b['frames'][20:]:
        f['populations']['outfield']['quality'].update(expected_count=None, expected_coverage=None, missing_expected_ids=None)
    r = run(b)
    assert r['observation_quality'][20]['included'] == 3
    assert r['observation_quality'][20]['expected_coverage'] is None and not r['candidates']


def test_detection_flags_and_population_sensitivity_not_temporal_breakdown():
    def flags(i, p):
        p[-1]['detection'] = 'extrapolated'; p[-2]['detection'] = 'unknown'; return p
    r = run(synthetic([1]*60, mutate=flags))
    assert not r['candidates']
    q = r['observation_quality'][30]
    assert q['extrapolated'] == q['unknown_detection'] == 1
    assert all(x['absolute'] in (0, None) for x in r['population_comparison'])
    values = {x['population']: x['value'] for x in r['population_comparison'] if x['frame_index'] == 30}
    assert values['full_team'] != values['detected_full_team']


def test_candidates_without_context_survive_with_explicit_availability():
    c = run()['candidates'][0]
    assert c['official_phases'] == [] and c['context_availability'] == dict(phase=False, events=False, epv=False, pressure=False)


def test_context_values_do_not_define_candidates():
    b = synthetic(); original = run(b)
    for f in b['frames']:
        f['context']['events'] = [dict(event_id='1', delivered_fields={'epv': '999'})]
        f['issues'] = ['Possession conflict']
    changed = run(b)
    assert original['timeline'] == changed['timeline']
    assert changed['candidates'][0]['event_ids'] == ['1']
    assert 'Possession conflict' in changed['candidates'][0]['warnings']


def test_parameter_change_reuses_reference_and_common_geometry(monkeypatch):
    b = synthetic(); result, prepared = analyze_prepared(b, BreakdownConfig())
    monkeypatch.setattr('defensive_intelligence.breakdown_runtime.build_references', lambda *a: pytest.fail('Reference recalculation'))
    monkeypatch.setattr('defensive_intelligence.breakdown_quality.geometry', lambda *a: pytest.fail('Diagnostic recalculation'))
    again, _ = analyze_prepared(b, BreakdownConfig(thresholds=(Threshold('hull_area', relative=.3),)), prepared=prepared)
    assert again['performance']['references_reused'] and again['cache_key'] != result['cache_key']
    assert again['performance']['diagnostic_geometry_calculations'] == 0


def test_common_subset_cache_reuses_existing_geometry():
    b = synthetic(); diagnostics = DiagnosticGeometry(b)
    first = diagnostics.subset(20, 'outfield', {2, 3, 4})
    assert diagnostics.subset(20, 'outfield', {4, 3, 2}) is first and diagnostics.calculations == 1


def test_exports_hashes_selected_bounds_and_shared_contract(tmp_path, monkeypatch):
    r = run(); c = r['candidates'][0]; state = {}
    selection = publish_candidate(state, r, c, 2, 3)
    assert state['_episode_selections']['11'] == asdict(selection)
    assert state['_defensive_origins']['11']['episode']['kind'] == 'Derived Breakdown Candidate'
    assert envelope(r, c)['parent_selection']['phase_id'] == 4
    monkeypatch.chdir(tmp_path)
    folder = export_breakdown(r, tmp_path/'external')
    assert len(list(folder.iterdir())) == 8
    receipt = json.loads((folder/'manifest.json').read_text())
    for name, expected in receipt['files'].items():
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest() == expected['sha256']
    selected = export_breakdown(r, tmp_path/'external', c['candidate_id'])
    summary = json.loads((selected/'defensive-breakdown-summary.json').read_text())
    assert summary['exported_observations'] == 20
    assert (selected/'defensive-breakdown-selected-candidate.json').is_file()


@pytest.mark.parametrize('factory', [lambda: Threshold('width', -1), lambda: Threshold('width', None, None),
    lambda: ReferenceConfig(window_seconds=float('nan')), lambda: ReferenceConfig(min_coverage=2),
    lambda: BreakdownConfig(combination='SUM'), lambda: BreakdownConfig(persistence_seconds=-1)])
def test_invalid_configuration_rejected(factory):
    with pytest.raises(ValueError): factory()


def test_configuration_roundtrip():
    config = BreakdownConfig(thresholds=(Threshold('width', 1, None), Threshold('depth', None, .3)))
    assert from_plain(json.loads(json.dumps(config.plain()))) == config


def test_nonfinite_relative_change_remains_unavailable():
    result = change(1e308, 1e-308)
    assert result['absolute'] == 1e308 and result['relative'] is None
    assert result['relative_status'] == 'NOT_EVALUATED'


def test_representative_peak_uses_triggering_indicator_with_explicit_unit():
    r = run(synthetic([1]*20+[(2, 1)]*40), thresholds=(Threshold('width'), Threshold('depth')))
    assert r['candidates'][0]['representative_peak_indicator'] == 'depth'
