from copy import deepcopy
from dataclasses import replace
import json
import hashlib
import pytest
from test_breakdown import synthetic, run
from defensive_intelligence.breakdown_contracts import Threshold, ReferenceConfig
from defensive_intelligence.recovery_contracts import RecoveryConfig, workflow_status
from defensive_intelligence.recovery_reference import freeze
from defensive_intelligence.recovery_windows import plan
from defensive_intelligence.recovery_quality import prepare
from defensive_intelligence.recovery_detector import evaluate, band
from defensive_intelligence.recovery_metrics import scalar
from defensive_intelligence.recovery_exports import export_recovery
from defensive_intelligence.recovery_navigation import publish, envelope


def recovery(bundle=None, config=None, *, result=None, candidate=None, periods=()):
    b = bundle or synthetic(); r = result or run(b); c = candidate or r['candidates'][0]; cfg = config or RecoveryConfig()
    metrics = cfg.indicators or tuple(c['triggering_indicators'])
    ref, alt = freeze(r, b, c, metrics)
    return evaluate(r, b, c, cfg, plan(r, c, cfg, b['selection'], periods), ref,
        prepare(b, ref, alt, r['configuration']['population']))


def test_complete_return_confirmation_signed_anchors_and_stability():
    c = recovery(); s = c['summary']
    assert s['status'] == 'RECOVERY_CRITERION_MET'
    assert (s['first_return_index'], s['confirmation_index'], s['stability_seconds']) == (40, 45, 1.9)
    assert s['seconds_from_onset_to_first_return'] == 2
    assert s['seconds_from_candidate_confirmation_to_first_return'] == 1.5
    assert s['seconds_from_candidate_end_to_first_return'] == 0
    assert s['onset_uncertain'] and 'CENSORED_BY_SELECTION_LIMIT' in s['censoring']
    metric = c['metrics'][0]
    assert (metric['magnitude'], metric['proportion'], metric['residual']) == (24, 100, 0)


@pytest.mark.parametrize('scale,state', [(1.5, 'CENSORED_BY_SELECTION_LIMIT'), (1.03, 'RECOVERY_CRITERION_MET'), (.5, 'CENSORED_BY_SELECTION_LIMIT')])
def test_partial_complete_and_undershoot_symmetric(scale, state):
    c = recovery(synthetic([1]*20+[2]*20+[scale]*20))
    assert c['summary']['status'] == state
    assert c['timeline'][-1]['indicators']['hull_area']['proportion'] is not None


def test_upper_band_keeps_over_100_percent():
    c = recovery(synthetic([1]*20+[2]*20+[.5]*20), RecoveryConfig(band='upper'))
    assert c['summary']['status'] == 'RECOVERY_CRITERION_MET'
    assert c['metrics'][0]['proportion'] == 125


def test_return_not_confirmed_and_reexpansion():
    c = recovery(synthetic([1]*20+[2]*20+[1]*3+[2]*17))
    assert c['summary']['status'] == 'RETURN_OBSERVED_NOT_CONFIRMED'
    assert c['summary']['subsequent_excursions'] == 1
    assert c['intervals'][0]['stability_seconds'] == .2


def test_reentries_separate_and_post_confirmation_excursion():
    c = recovery(synthetic([1]*20+[2]*20+[1]*7+[2]*3+[1]*10))
    assert c['summary']['reentries'] == 1 and c['summary']['subsequent_excursions'] == 1
    assert [r['stability_seconds'] for r in c['intervals']] == [.6, .9]


@pytest.mark.parametrize('mode', ['fixed', 'rolling', 'selected'])
def test_frozen_reference_never_updates(mode):
    b = synthetic(); r = run(b, reference=ReferenceConfig(mode=mode))
    c = recovery(b, result=r)
    frozen = r['references'][r['candidates'][0]['start_index']]['metrics']['hull_area']
    assert c['reference']['metrics']['hull_area'] == frozen
    assert {x['indicators']['hull_area']['reference'] for x in c['timeline']} == {frozen['median']}


@pytest.mark.parametrize('ref,mode,expected', [(0, 'relative', (None, None)), (0, 'absolute', (-.1, .1)), (8, 'relative', (7.2, 8.8)), (8, 'absolute', (7.9, 8.1))])
def test_band_zero_absolute_relative(ref, mode, expected):
    assert band(ref, RecoveryConfig(tolerance_mode=mode)) == expected


def test_insufficient_frozen_reference_not_repaired():
    b = synthetic(); r = run(b); r['references'][20]['metrics']['hull_area']['status'] = 'NOT_EVALUATED'
    c = recovery(b, result=r)
    assert c['summary']['status'] == 'NOT_EVALUATED'
    assert c['summary']['first_return_index'] is None


@pytest.mark.parametrize('rule,expected', [('ANY', 40), ('ALL', None)])
def test_any_all_distinct_indicators_and_return_before_formal_end(rule, expected):
    b = synthetic([1]*20+[2]*20+[(2, 1)]*20)
    r = run(b, thresholds=(Threshold('width'), Threshold('depth')), combination='ANY')
    c = recovery(b, RecoveryConfig(combination=rule), result=r)
    assert c['summary']['first_return_index'] == expected
    assert c['original_candidate']['peaks'].keys() == {'width', 'depth'}


def test_negative_candidate_end_delta_is_retained():
    b = synthetic([1]*20+[2]*20+[(2, 1)]*10+[1]*10)
    r = run(b, thresholds=(Threshold('width'), Threshold('depth')), combination='ANY')
    c = recovery(b, RecoveryConfig(indicators=('width',)), result=r)
    assert c['summary']['seconds_from_candidate_end_to_first_return'] == -1


def test_each_indicator_retains_its_own_peak_and_return():
    b = synthetic([1]*20+[(2, 1.5)]*10+[(1.5, 2)]*10+[(1, 2)]*10+[1]*10)
    r = run(b, thresholds=(Threshold('width'), Threshold('depth')), combination='ANY')
    c = recovery(b, result=r)
    assert c['original_candidate']['peaks']['depth']['frame_index'] == 20
    assert c['original_candidate']['peaks']['width']['frame_index'] == 30
    assert c['indicator_results']['depth']['first_return_index'] == 40
    assert c['indicator_results']['width']['first_return_index'] == 50
    assert c['indicator_results']['depth']['seconds_from_own_peak_to_first_return'] == 2


def test_gaps_never_join_persistence_and_unknown_crossing():
    b = synthetic(); r = run(b)
    for f in b['frames'][43:]: f['ordinal'] += 1
    c = recovery(b, RecoveryConfig(persistence_seconds=1.8), result=r)
    assert c['summary']['status'] == 'RETURN_OBSERVED_NOT_CONFIRMED'
    assert 'CENSORED_BY_DATA_GAP' in c['summary']['censoring']
    assert c['intervals'][1]['crossing_uncertain']


@pytest.mark.parametrize('cause', ['clock', 'empty', 'period'])
def test_invalid_observations_cannot_confirm(cause):
    b = synthetic(); r = run(b)
    for f in b['frames'][40:]:
        if cause == 'clock': f['clock_us'] = 4_000_000
        if cause == 'period': f['period'] = 2
        if cause == 'empty':
            for p in f['populations'].values(): p['metrics']['hull_area'] = None; p['statuses']['hull_area'] = 'NOT_EVALUATED'
    c = recovery(b, result=r)
    assert c['summary']['first_return_index'] is None
    assert 'CENSORED_BY_DATA_GAP' in c['summary']['censoring']


@pytest.mark.parametrize('later,state', [(False, 'CENSORED_BY_SOURCE_END'), (True, 'CENSORED_BY_PERIOD_END')])
def test_source_and_period_censoring(later, state):
    b = synthetic([1]*20+[2]*40)
    periods = [dict(period=1, last_us=5_900_000, first_ordinal=0, last_ordinal=59)]
    if later: periods.append(dict(period=2, last_us=10_000_000, first_ordinal=60, last_ordinal=100))
    c = recovery(b, periods=periods)
    assert c['summary']['status'] == state


def test_complete_horizon_no_return_distinct_from_selection_censoring():
    c = recovery(synthetic([1]*20+[2]*40), RecoveryConfig(horizon_seconds=3))
    assert c['summary']['status'] == 'RECOVERY_NOT_OBSERVED_WITHIN_WINDOW'
    assert not c['summary']['censoring']


def test_unknown_end_anchor_not_applicable():
    c = recovery(synthetic([1]*20+[2]*40), RecoveryConfig(anchor='end_index'))
    assert c['summary']['status'] == 'NOT_APPLICABLE' and c['timeline'] == []


def test_composition_missing_players_unknown_flags_and_common_players():
    def mutate(i, ps):
        if i >= 40:
            ps = ps[:-1]; ps[0]['detection'] = 'unknown'; ps[1]['detection'] = 'extrapolated'
        return ps
    b = synthetic(mutate=mutate); c = recovery(b, RecoveryConfig(band='upper'))
    q = c['observation_quality'][-1]
    assert c['summary']['composition_conditioned'] and 'no confirmed defensive recovery' in c['summary']['interpretation']
    assert q['composition_changed'] and q['extrapolated'] == 1
    assert q['common_players']['hull_area']['players'] == 3
    assert len({r['population'] for r in c['population_comparison']}) == 4


def test_substitution_keeps_fixed_population_and_ids():
    def mutate(i, ps):
        if i >= 40: ps[-1]['player_id'] = 99
        return ps
    c = recovery(synthetic(mutate=mutate))
    assert c['summary']['composition_conditioned']
    assert 99 in c['observation_quality'][-1]['included_ids']
    assert 99 not in c['observation_quality'][-1]['common_players']['hull_area']['ids']


def test_no_ball_and_no_candidates_workflow():
    assert workflow_status(None) == 'Breakdown analysis not evaluated'
    assert workflow_status(run(synthetic([1]*60))) == 'No breakdown candidates'
    assert workflow_status(run()) == 'Compatible candidates available'
    b = synthetic(ball=False); r = run(b, thresholds=(Threshold('hull_area'), Threshold('ball_centroid')))
    c = recovery(b, RecoveryConfig(indicators=('ball_centroid',)), result=r)
    assert c['summary']['status'] == 'NOT_EVALUATED'


def test_scalar_zero_denominator_and_signed_magnitude():
    assert scalar(2, 1, dict(value=1, clock_us=0), 1_000_000)['proportion'] is None
    assert scalar(3, 1, dict(value=2, clock_us=0), 1_000_000)['proportion'] == -100


def test_exports_contract_and_shared_xy_selection(tmp_path):
    b = synthetic(); c = recovery(b)
    r = dict(version='1.0.0', cache_key='fixture', selection=b['selection'], parent_selection=b['selection'],
        analyzed_team=10, configuration=RecoveryConfig().plain(), sources=b['sources'],
        identity=dict(parent_analysis='parent'), workflow_status='Compatible candidates available', candidates=[c])
    folder = export_recovery(r, tmp_path, b, c['candidate_id'])
    manifest = json.loads((folder/'manifest.json').read_text())
    assert len(list(folder.glob('*.csv'))) == 6
    for name, value in manifest['files'].items(): assert hashlib.sha256((folder/name).read_bytes()).hexdigest() == value['sha256']
    e = envelope(r, c); state = {}; s = publish(state, r, c)
    assert e['schema_version'] == '1.0.0' and e['product'] == 'Defensive Recovery'
    assert s.frame_domain == 'xy' and state['_episode_selections']['11']['frame_domain'] == 'xy'


@pytest.mark.parametrize('kw', [dict(horizon_seconds=0), dict(horizon_seconds=601), dict(tolerance=float('nan')), dict(persistence_seconds=-1), dict(indicators=('fake',)), dict(combination='SCORE')])
def test_invalid_configuration(kw):
    with pytest.raises(ValueError): RecoveryConfig(**kw)
