"""UX-004. Only synthetic observations and offline application fixtures."""
import ast
from copy import deepcopy
from dataclasses import asdict, replace
import hashlib
import json
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest
from test_app import view
from test_contextual import contextual_inputs, contextual_metadata
from test_pose_quality import pose_inputs
from test_pose_explorer_app import button
from test_replay_app import setup_catalog, select
from ui_ast import dump_ui_ast

from defensive_intelligence import evidence_ui as ui
from defensive_intelligence.episode_selection import EpisodeSelection, publish_episode, clear_episode
from defensive_intelligence.guided_ui import (
    candidate_labels, candidate_note, player_note, sample_phase_note, sharing_note,
)
from defensive_intelligence.intelligence_contracts import EpisodeRequest, MISSING
from defensive_intelligence.intelligence_projections import project
from defensive_intelligence.pose_replay_engine import open_pose

ROOT = Path(__file__).resolve().parents[1]
EPISODE = EpisodeSelection('22', 1, 9, 'xy', 30, 40, '00:02.0', '00:03.0', 2, 3)
CANDIDATE = dict(candidate_id='abc', start_us=61_200_000, end_us=63_000_000,
                 last_us=62_900_000, period=2, start_unknown=True)


def test_selector_options_keys_order_defaults_and_callbacks_against_pre_ux004_source():
    delta = json.loads((ROOT/'tests/fixtures/ux004-ui-delta.json').read_text())
    changed = {'Select breakdown candidate', 'Breakdown candidates', 'Displayed recovery candidate',
               'Episode candidate context', 'Fingerprint candidate', 'Displayed candidate'}
    seen = set()
    for module, pins in delta.items():
        tree = ast.parse((ROOT/'src/defensive_intelligence'/f'{module}.py').read_text(encoding='utf-8'))
        calls = []
        for n in ast.walk(tree):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in ('selectbox','multiselect','segmented_control'):
                if n.args and isinstance(n.args[0], ast.Constant) and n.args[0].value in changed:
                    seen.add(n.args[0].value)
                    assert any(k.arg == 'format_func' for k in n.keywords)
                    n.keywords = [k for k in n.keywords if k.arg != 'format_func']
                calls.append(dump_ui_ast(n))
        assert hashlib.sha256(json.dumps(calls).encode()).hexdigest() == pins['selectors'], module
    assert seen == changed


def test_first_evaluated_end_and_uncertainty_survive_recovery_wrapper():
    rows = [CANDIDATE, dict(candidate_id='xyz', original_candidate=dict(CANDIDATE, period=1, start_unknown=False))]
    original = deepcopy(rows)
    labels, uncertain = candidate_labels(rows)
    assert list(labels) == [None, 'abc', 'xyz'] and labels[None] == 'None'
    assert labels['abc'] == '2H · 01:01.2–01:03.0 · abc'
    assert labels['xyz'] == '1H · 01:01.2–01:03.0 · xyz'
    assert 'Onset uncertain' in candidate_note('abc', uncertain)
    assert 'Onset uncertain' not in candidate_note('xyz', uncertain)
    assert rows == original


def test_unknown_candidate_end_never_falls_back_to_last_true_or_recovery_window():
    labels, _ = candidate_labels([dict(CANDIDATE, end_known=False, start_us=3_600_000_000),
                                  dict(candidate_id='other', window={'start_us':0})])
    assert labels['abc'] == '2H · 60:00.0–Unavailable · abc'
    assert labels['other'] == 'Unknown · Unavailable–Unavailable · other'


def test_fingerprint_without_breakdown_retains_original_display_clock():
    c = dict(candidate_id='abc', original_candidate=CANDIDATE, timeline=[], context=[], intervals=[],
             summary={}, reference={}, window={'start_us':0}, observations=[], observation_quality=[],
             indicators=[], population='outfield', warnings=[])
    data = dict(cache_key='key', candidates=[c], selection=asdict(EPISODE),
                configuration=dict(combination='ANY', persistence_seconds=1))
    original = deepcopy(data)
    projected = project('recovery', data, EpisodeRequest(asdict(EPISODE), 1))
    assert candidate_labels(projected['candidates']) == candidate_labels([CANDIDATE])
    assert data == original


def test_selected_player_observation_is_independent_of_frame_warning():
    frame = dict(frame=127, clock_us=5_080_000, warnings=['Some players have no available joints'],
                 players=[dict(player_id=1, name='A', available_joints=29, detection='detected'),
                          dict(player_id=2, name='B', available_joints=0, detection='extrapolated')])
    original = deepcopy(frame)
    assert 'A · 1 · Pose frame 127 · match clock 5.080s · 29/29 joints · detected' in player_note(frame, 1)
    assert '0/29 joints · extrapolated. No original joints' in player_note(frame, 2)
    assert 'absent or ambiguous' in player_note(frame, 3)
    assert 'joint count unavailable' in player_note(frame, 3)
    assert frame == original


def test_missing_or_ambiguous_pose_is_not_a_zero_count():
    assert 'No exact Pose observation' in player_note(None, 22)
    assert 'No player selected' in player_note(None, None)
    frame = dict(players=[dict(player_id=1, available_joints=29)] * 2)
    assert 'absent or ambiguous' in player_note(frame, 1)
    assert '29/29' not in player_note(frame, 1)
    assert 'detection unavailable' in player_note(dict(players=frame['players'][:1]), 1)


def test_absent_player_stays_selected_when_stepping_inside_interval(pose_inputs):
    root, manifest, tree, paths, _ = pose_inputs
    setup_catalog((root, manifest, tree, paths))
    open_pose('11', 'sample', manifest, tree, root, build=True)
    app = AppTest.from_file(str(ROOT/'app.py'), default_timeout=30).run()
    app.selectbox(key='selected_match_id').set_value('11').run()
    view(app, 'Body Pose Explorer — F2.2')
    button(app, 'Open prepared Body Pose').click().run()
    select(app, 'Individual player').set_value(2).run()
    button(app, 'Pose +1').click().run()
    assert not app.exception and not app.get('plotly_chart')
    assert select(app, 'Individual player').value == 2
    assert any('Pose frame 1' in i.value and 'Player absent or ambiguous' in i.value for i in app.info)


def test_context_uses_opened_pin_sources_and_original_anchors():
    request = EpisodeRequest(asdict(EPISODE), 7)
    shape = SimpleNamespace(catalog_provenance=dict(pin='a'*64+':'+'b'*64),
        xy=SimpleNamespace(teams=[dict(id=7,name='Blue')]),
        data=dict(episodes=[dict(phase_id=9,period=1,episode_id='episode-one')]))
    text = ' '.join(ui.context_lines(shape, request, {'pose':{'revision':'rev'}}))
    for part in ('aaaaaaaaaaaa/bbbbbbbbbbbb','episode-one','XY [30, 40)','00:02.0–00:03.0',
                 '2/3s','Blue (7)','outfield','pose rev'):
        assert part in text
    del shape.catalog_provenance
    other = replace(request, selection=asdict(replace(EPISODE, period=2)))
    text = ' '.join(ui.context_lines(shape, other, {}))
    assert 'catalog unavailable' in text and 'episode unavailable' in text and 'episode-one' not in text


@pytest.mark.parametrize('status', [ui.COMPATIBLE, ui.PARTIAL, ui.INCOMPATIBLE])
def test_result_decisions_are_forwarded_with_id_and_reasons(status):
    row = dict(key='f'*64, status=status, reasons=['given reason', 'other reason'])
    assert ui.result_line(row) == 'f'*12+' · '+status+' · given reason · other reason'
    assert ui.decision_row(row)['Full ID'] == row['key']


def test_preliminary_listing_missing_and_unknown_are_distinct():
    with patch.object(ui, 'st') as st:
        ui.show_listing([], [], None)
        st.caption.assert_called_once_with(ui.NOT_FOUND)
        st.reset_mock()
        failed = dict(key='x'*64,status=ui.INCOMPATIBLE,reason='manifest rejected')
        ui.show_listing([], [failed], None, failed['key'])
        assert 'manifest rejected' in st.caption.call_args.args[0]
        assert ui.NOT_FOUND not in str(st.mock_calls)
        ui.show_loaded(EpisodeRequest(asdict(EPISODE), 7),
                       {'shape':dict(status=MISSING,reasons=['No result selected'])})
        row = st.dataframe.call_args.args[0][0]
        assert ui.UNKNOWN in row['Decision and reasons'] and ui.NOT_FOUND not in str(row)
        assert 'Load verification' in st.caption.call_args.args[0]


def test_local_vs_shared_compares_period_frames_and_margins_without_publishing():
    state = {}
    assert 'No shared' in sharing_note(EPISODE, None)
    publish_episode(state, EPISODE)
    original = deepcopy(state)
    raw = state['_episode_selections']['22']
    assert 'Published' in sharing_note(EPISODE, raw)
    for changes in (dict(period=2), dict(start_frame=31), dict(seconds_before=0), dict(seconds_after=4)):
        assert 'differs' in sharing_note(replace(EPISODE, **changes), raw)
    assert 'Shared context' in sharing_note(None, raw)
    assert 'unavailable' in sharing_note(EPISODE, {})
    assert original == state
    clear_episode(state, '22')
    assert not state['_episode_selections'].get('22')


def test_direct_analytical_navigation_guides_without_publishing(catalog_fixture):
    app = AppTest.from_file(str(ROOT/'app.py'), default_timeout=30).run()
    app.selectbox(key='selected_match_id').set_value('11').run()
    app.segmented_control(key='main_view').set_value('3 · Defensive Intelligence').run()
    for view in ('Defensive Episode Intelligence — F3.5A','Tactical Workbench — F3.5B'):
        app.segmented_control(key='defensive_view').set_value(view).run()
        assert not app.exception
        assert any('No shared episode' in i.value and 'Open in Match Replay' in i.value for i in app.info)
        assert '_episode_selections' not in app.session_state or not app.session_state['_episode_selections']


def test_phase_note_requires_sample_and_existing_issue_and_preserves_indices():
    bundle = dict(scope='sample', stage_a=dict(declared_phase_index=7, observed_phase_indices=[5,6], phase_key=900),
                  quality=dict(issues=[dict(rule='sample_phase_reference_difference')]))
    original = deepcopy(bundle)
    text = sample_phase_note(bundle)
    assert 'declared 7 · observed 5, 6' in text and '900' not in text
    assert 'F1.4.1' in text and 'stage_a' in text and 'F1.4.4' in text
    assert sample_phase_note(dict(bundle,scope='full')) is None
    assert sample_phase_note(dict(bundle,quality={'issues':[]})) is None
    assert sample_phase_note({}) is None
    assert 'unavailable' in sample_phase_note(dict(bundle,stage_a=None))
    assert original == bundle
