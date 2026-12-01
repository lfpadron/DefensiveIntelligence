from dataclasses import replace, asdict
from unittest.mock import patch
import json
import pytest
from streamlit.testing.v1 import AppTest
from test_breakdown_runtime import breakdown_inputs, prepared
from test_replay_app import setup_catalog, button
from test_app import APP
from defensive_intelligence.breakdown_runtime import BreakdownRuntime
from defensive_intelligence.breakdown_contracts import BreakdownConfig
from defensive_intelligence.shape_contracts import ShapeConfig
from defensive_intelligence.recovery_runtime import RecoveryRuntime
from defensive_intelligence.recovery_contracts import RecoveryConfig
from defensive_intelligence.recovery_navigation import publish


def configured(inputs):
    shape, selection = prepared(inputs); parent = BreakdownRuntime(shape)
    result = parent.analyze(selection, ShapeConfig(), BreakdownConfig())
    return RecoveryRuntime(parent), result, selection


def test_reuse_parameters_no_raw_reads_recalculation_or_transfers(breakdown_inputs, monkeypatch, tmp_path):
    service, parent, selection = configured(breakdown_inputs)
    ids = [c['candidate_id'] for c in parent['candidates']]
    with patch.object(service.shape.xy.index, 'read', side_effect=AssertionError('Raw read')), \
         patch('defensive_intelligence.recovery_runtime.calculate', side_effect=AssertionError('Recalculate')):
        r = service.analyze(parent['cache_key'], ids, RecoveryConfig(), selection)
        assert r['candidates'][0]['summary']['status'] == 'RECOVERY_CRITERION_MET'
        service.analyze(parent['cache_key'], ids, RecoveryConfig(tolerance=.2), selection)
        assert service.last_access['reference_seconds'] == service.last_access['quality_seconds'] == 0
        again = service.analyze(parent['cache_key'], ids, RecoveryConfig(), selection)
        assert again == r and service.last_access['reused'] == 'memory'
        another = RecoveryRuntime(service.breakdown)
        elsewhere = tmp_path/'other cwd'; elsewhere.mkdir(); monkeypatch.chdir(elsewhere)
        assert another.analyze(parent['cache_key'], ids, RecoveryConfig(), selection) == r
        assert another.last_access['reused'] == 'disk'


def test_corrupt_parent_derivative_rejected(breakdown_inputs):
    service, parent, selection = configured(breakdown_inputs)
    path = service.root/'derived'/'defensive-breakdown'/parent['cache_key']/'analysis.json'
    path.write_bytes(path.read_bytes()+b' ')
    with pytest.raises(ValueError, match='checksum'):
        service.analyze(parent['cache_key'], [parent['candidates'][0]['candidate_id']], RecoveryConfig(), selection)


def test_extension_only_missing_authorized_frames_and_warm_reuse(breakdown_inputs):
    shape, selection = prepared(breakdown_inputs)
    # Shorter original authorized parent, with candidate retained and known source tail.
    selection = replace(selection, phase_id=None, end_frame=43, end_timestamp='00:00:04.300000')
    parent = BreakdownRuntime(shape); r = parent.analyze(selection, ShapeConfig('User-selected team', 10), BreakdownConfig())
    service = RecoveryRuntime(parent); ids = [r['candidates'][0]['candidate_id']]
    cold = service.analyze(r['cache_key'], ids, RecoveryConfig(), selection)
    assert 'CENSORED_BY_SELECTION_LIMIT' in cold['candidates'][0]['summary']['censoring']
    extended = replace(selection, seconds_after=1.7)
    from defensive_intelligence.shape_temporal import calculate
    with patch('defensive_intelligence.recovery_runtime.calculate', wraps=calculate) as calc:
        output = service.analyze(r['cache_key'], ids, RecoveryConfig(), extended)
        assert calc.call_count == 1
        tail = calc.call_args.args[1]
        assert tail.start_frame == 43 and tail.end_frame == 60
        assert output['candidates'][0]['summary']['status'] == 'RECOVERY_CRITERION_MET'
        service.analyze(r['cache_key'], ids, RecoveryConfig(tolerance=.2), extended)
        assert calc.call_count == 1
    with pytest.raises(ValueError, match='match, period'):
        service.analyze(r['cache_key'], ids, RecoveryConfig(), replace(extended, period=2))


def test_empty_candidate_set_no_metrics_or_fabricated_recovery(breakdown_inputs):
    service, parent, selection = configured(breakdown_inputs)
    result = parent
    with patch('defensive_intelligence.recovery_runtime.calculate', side_effect=AssertionError('Metrics')):
        output = service.analyze(result['cache_key'], [], RecoveryConfig(), selection)
        assert output['candidates'] == []


def test_longer_horizon_only_calculates_additional_missing_tail(breakdown_inputs):
    shape, selection = prepared(breakdown_inputs)
    selection = replace(selection, phase_id=None, end_frame=43, end_timestamp='00:00:04.300000')
    parent = BreakdownRuntime(shape); r = parent.analyze(selection, ShapeConfig('User-selected team', 10), BreakdownConfig())
    service = RecoveryRuntime(parent); ids = [r['candidates'][0]['candidate_id']]
    from defensive_intelligence.shape_temporal import calculate
    with patch('defensive_intelligence.recovery_runtime.calculate', wraps=calculate) as calc:
        service.analyze(r['cache_key'], ids, RecoveryConfig(horizon_seconds=3), replace(selection, seconds_after=10))
        assert calc.call_args.args[1].start_frame == 43 and calc.call_args.args[1].end_frame == 50
        service.analyze(r['cache_key'], ids, RecoveryConfig(horizon_seconds=3.5), replace(selection, seconds_after=10))
        assert calc.call_count == 2
        assert calc.call_args.args[1].start_frame == 50 and calc.call_args.args[1].end_frame == 55


def test_apptest_recovery_navigation_parameters_layers_export(breakdown_inputs):
    service, parent, selection = configured(breakdown_inputs)
    setup_catalog(breakdown_inputs)
    at = AppTest.from_file(str(APP), default_timeout=30).run()
    at.selectbox(key='selected_match_id').set_value('11').run()
    at.session_state['_breakdowns'] = {'11': dict(runtime=service.breakdown, result=parent, bundle=service.breakdown.bundle,
        sets={parent['cache_key']: dict(result=parent, bundle=service.breakdown.bundle)}, epoch=0, exports=None)}
    at.session_state['_episode_selections'] = {'11': asdict(selection)}
    at.segmented_control(key='main_view').set_value('3 · Defensive Intelligence').run()
    at.segmented_control(key='defensive_view').set_value('Defensive Breakdown — F3.2').run()
    button(at, 'Open Defensive Recovery').click().run()
    assert not at.exception
    assert any('Recovery analysis not evaluated' in i.value for i in at.info)
    button(at, 'Analyze defensive recovery').click().run()
    assert not at.exception
    model = at.session_state['_recoveries']['11']; result = model['result']; count = service.shape.xy.index.reads
    button(at, 'First return').click().run()
    assert not at.exception
    at.multiselect(key='recovery_layers').set_value(['players']).run()
    assert service.shape.xy.index.reads == count
    button(at, 'Open in Match Replay').click().run()
    assert not at.exception
    button(at, 'Back to Defensive Recovery').click().run()
    assert model['result'] is result and not at.exception
    at.segmented_control(key='recovery_panel_11').set_value('Exports').run()
    button(at, 'Export selected recovery and spatial views').click().run()
    assert not at.exception and (model['exports']/'manifest.json').is_file()
    button(at, 'Open Defensive Breakdown').click().run()
    assert not at.exception


def test_body_pose_route_contract_fixture_without_product_io(breakdown_inputs):
    service, parent, selection = configured(breakdown_inputs)
    r = service.analyze(parent['cache_key'], [parent['candidates'][0]['candidate_id']], RecoveryConfig(), selection)
    state = {}; shared = publish(state, r, r['candidates'][0])
    assert shared.frame_domain == 'xy' and shared.period == 1
    # Existing synchronization contract transforms the domain only in the target;
    # navigation itself never substitutes Pose frame IDs or opens Pose data.
    from defensive_intelligence.recovery_ui import navigate
    with patch('defensive_intelligence.recovery_ui.model_for', return_value=dict(result=r, runtime=service)), \
         patch('defensive_intelligence.recovery_ui.st.session_state', state), \
         patch('defensive_intelligence.recovery_ui.request_view') as route:
        navigate('11', 'pose', r['candidates'][0])
        route.assert_called_once_with('Body Pose Explorer — F2.2')
