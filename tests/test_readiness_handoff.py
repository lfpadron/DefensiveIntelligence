"""FIX-001: serialized historical results use the canonical indexed window."""
from copy import deepcopy
from dataclasses import asdict
import json
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from defensive_intelligence.episode_selection import EpisodeSelection
from defensive_intelligence.intelligence_contracts import COMPATIBLE, EpisodeRequest
from defensive_intelligence.managed_runtime import ManagedReadinessRuntime
from defensive_intelligence.pose_replay_engine import PoseEngine
from defensive_intelligence.readiness_contracts import EventAnchor, ReadinessConfig
from defensive_intelligence.readiness_runtime import ReadinessRuntime
from defensive_intelligence.replay_context import ReplayContext
from test_contextual import contextual_metadata
from test_pose_quality import pose
from test_pose_replay import cached
from test_readiness import body


@pytest.fixture
def historical(tmp_path, contextual_metadata):
    raw = []
    for i in range(75):
        p = pose(i); p['player_data'] = [body()]; raw.append(p)
    access, _, source, _ = cached(tmp_path, raw)
    engine = PoseEngine(access, contextual_metadata, ReplayContext('11'), {'pose_sample': source})
    engine.scope = 'sample'; engine.quality = None
    shape = SimpleNamespace(root=tmp_path, mid='11', sources={}, phases=[], events=[], unchanged=lambda: None)
    selection = EpisodeSelection('11', 1, None, 'pose', 5, 65, '00:00:00.2', '00:00:02.6', .2, .4)
    anchor = EventAnchor('11', 1, 1_000_000, 25, 'pose', 'explicit', 'Synthetic original anchor')
    # Fixture construction only. All handoff/navigation checks below forbid analyze.
    producer = ReadinessRuntime(shape, pose=engine)
    result = producer.analyze(selection, anchor, 100, [1], ReadinessConfig())
    result = json.loads((tmp_path/'derived/defensive-readiness'/result['cache_key']/'analysis.json').read_text())
    return ManagedReadinessRuntime(shape, pose=engine), selection, result


def test_serialized_handoff_canonical_window_and_warm_reuse(historical):
    runtime, selection, result = historical
    before = deepcopy(result)
    from defensive_intelligence.readiness_runtime import window_details
    def canonical(engine, value):
        assert isinstance(value, EpisodeSelection)
        assert asdict(value) == result['selection']
        return window_details(engine, value)
    with patch('defensive_intelligence.readiness_runtime.window_details', side_effect=canonical), \
         patch.object(ReadinessRuntime, 'analyze', side_effect=AssertionError('automatic analysis')), \
         patch('defensive_intelligence.pose_cache.pose_stream', side_effect=AssertionError('full scan')):
        rows, window = runtime.prepare(result['selection'])
        assert len(rows) == 75 and window['selection'] == asdict(selection)
        assert window['target_frame_domain'] == 'pose'
        reads = runtime.read_count
        assert runtime.prepare(selection) == (rows, window)
        assert runtime.read_count == reads == 75
        assert result == before


@pytest.mark.parametrize('change,reason', [
    ({'period': '1'}, 'assigned period'),
    ({'frame_domain': 'unknown'}, 'frame_domain'),
    ({'seconds_before': -1}, 'margins'),
    ({'unexpected_field': 1}, 'Invalid episode selection fields'),
    ({'match_id': '22'}, 'different match'),
    ({'start_timestamp': '00:00:00.24'}, 'frame/timestamp conflict'),
])
def test_invalid_or_incompatible_selection_rejected_without_state_loss(historical, change, reason):
    runtime, selection, result = historical
    runtime.prepare(selection)
    states = dict(runtime.states); token = runtime._window_token; reads = runtime.read_count
    value = dict(result['selection'], **change); before = deepcopy(value)
    with patch.object(ReadinessRuntime, 'analyze', side_effect=AssertionError('automatic analysis')):
        with pytest.raises(ValueError, match=reason): runtime.prepare(value)
    assert value == before and runtime.states == states
    assert runtime._window_token == token and runtime.read_count == reads


HARNESS = '''
import streamlit as st
from defensive_intelligence.intelligence_navigation import navigate, restore
from defensive_intelligence.readiness_ui import render_readiness
model = st.session_state['_intelligence']['11']
st.button('Open Defensive Readiness', on_click=navigate, args=('11','readiness',{}, {},model['shape'].root))
if st.session_state.get('_requested_defensive_readiness'):
    render_readiness('11', {}, {}, model['shape'].root)
st.button('Back to Defensive Episode Intelligence', on_click=restore, args=(st.session_state,'11'))
'''


def application(historical):
    runtime, selection, result = historical
    request = EpisodeRequest(asdict(selection), 100, configurations={'readiness': result['configuration']})
    model = dict(request=request, shape=runtime.shape, resolver=SimpleNamespace(raw=lambda *_: result),
                 evidence={'readiness': dict(status=COMPATIBLE, key=result['cache_key'])},
                 player_id=1, cursor=dict(period=1, clock_us=1_000_000))
    at = AppTest.from_string(HARNESS, default_timeout=30)
    at.session_state['_intelligence'] = {'11': model}
    at.session_state['_readiness'] = {'11': dict(epoch=0, runtime=runtime, exports=None)}
    at.session_state['_episode_selections'] = {'11': asdict(selection)}
    at.session_state['_catalog_pin'] = 'synthetic-catalog:synthetic-content'
    at.session_state['_moment_origins'] = {'11': dict(episode_id='synthetic-episode', frame_domain='pose')}
    return at.run()


def test_historical_navigation_six_panels_return_and_identity_without_analysis(historical):
    runtime, selection, result = historical; before = deepcopy(result)
    at = application(historical)
    episode = deepcopy(at.session_state['_moment_origins'])
    with patch.object(ReadinessRuntime, 'analyze', side_effect=AssertionError('automatic analysis')), \
         patch('defensive_intelligence.pose_cache.pose_stream', side_effect=AssertionError('full scan')):
        at.button[0].click().run()
        assert not at.exception and not at.error
        reads = runtime.read_count
        for panel in ('Orientation map', 'Individual Body Pose', 'Timeline', 'Player comparison', 'Quality and sensitivity', 'Exports'):
            at.segmented_control(key='readiness_panel_11').set_value(panel).run()
            assert not at.exception and not at.error
            assert runtime.read_count == reads
        assert next(b for b in at.button if b.label == 'Prepare readiness exports')
        next(b for b in at.button if b.label == 'Back to Defensive Episode Intelligence').click().run()
    assert at.session_state['_requested_defensive_intelligence']
    assert at.session_state['_episode_selections']['11'] == asdict(selection)
    assert at.session_state['_readiness']['11']['result'] is result and result == before
    assert at.session_state['_intelligence']['11']['request'].configurations == {'readiness': result['configuration']}
    assert at.session_state['_catalog_pin'] == 'synthetic-catalog:synthetic-content'
    assert at.session_state['_moment_origins'] == episode
    assert at.session_state['_readiness']['11']['exports'] is None


@pytest.mark.parametrize('change', [{'period': 'invalid'}, {'period': 2}, {'frame_domain': 'xy'}, {'seconds_after': 1}])
def test_malformed_or_incompatible_historical_selection_has_controlled_ui_error(historical, change):
    runtime, selection, result = historical
    at = application(historical); at.button[0].click().run()
    result['selection'].update(change)
    with patch.object(runtime, 'prepare', side_effect=AssertionError('must reject before preparation')), \
         patch.object(ReadinessRuntime, 'analyze', side_effect=AssertionError('automatic analysis')):
        at.run()
    assert not at.exception and at.error
    assert 'Cannot open historical Readiness selection:' in at.error[0].value
    assert at.session_state['_episode_selections']['11'] == asdict(selection)
    assert not at.segmented_control


def test_indexed_preparation_error_is_visible_without_recalculation(historical):
    runtime, _, _ = historical; at = application(historical)
    with patch.object(runtime, 'prepare', side_effect=ValueError('Episode frame/timestamp conflict')), \
         patch.object(ReadinessRuntime, 'analyze', side_effect=AssertionError('automatic analysis')):
        at.button[0].click().run()
    assert not at.exception
    assert 'Cannot prepare historical Readiness observations: Episode frame/timestamp conflict' == at.error[0].value
