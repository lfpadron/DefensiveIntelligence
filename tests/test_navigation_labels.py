"""UX-003 presentation references must not become application identities."""
from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock

import pytest
from streamlit.testing.v1 import AppTest

from defensive_intelligence.navigation_labels import (
    DOCUMENT_ONLY, GROUP_PARENTS, GROUPS, SECTIONS, format_navigation, section_label,
)

APP = Path(__file__).resolve().parents[1] / 'app.py'


def test_unique_references_and_existing_parents():
    ids = [ident for rows in GROUPS.values() for ident, _, _ in rows] + list(SECTIONS)
    assert len(ids) == len(set(ids))
    for group, parent in GROUP_PARENTS.items():
        assert group in GROUPS
        assert parent is None or parent in ids
    for parent, _ in SECTIONS.values():
        assert parent is None or parent in ids
    assert {'F3.5A', 'F3.5B', 'F3.5A.4.1', 'F3.5B.4'} <= set(ids)


@pytest.mark.parametrize('group', GROUPS)
def test_prefixes_preserve_original_option_values_order_and_english(group):
    before = deepcopy(GROUPS[group])
    for ident, value, visible in before:
        if ident == 'F3': visible = 'Defensive Intelligence'
        elif group == 'defensive_view': visible = visible.removesuffix(' — '+ident)
        assert format_navigation(group, value) == f'{ident} · {visible}'
    assert GROUPS[group] == before


@pytest.mark.parametrize('group,value,expected', [
    ('main_view', '3 · Defensive Intelligence', 'F3 · Defensive Intelligence'),
    ('defensive_view', 'Defensive Shape — F3.1', 'F3.1 · Defensive Shape'),
    ('defensive_view', 'Defensive Breakdown — F3.2', 'F3.2 · Defensive Breakdown'),
    ('defensive_view', 'Defensive Recovery — F3.3', 'F3.3 · Defensive Recovery'),
    ('defensive_view', 'Defensive Readiness — F3.4', 'F3.4 · Defensive Readiness'),
    ('defensive_view', 'Defensive Episode Intelligence — F3.5A', 'F3.5A · Defensive Episode Intelligence'),
    ('defensive_view', 'Tactical Workbench — F3.5B', 'F3.5B · Tactical Workbench'),
])
def test_f3_labels_show_each_reference_once(group, value, expected):
    assert format_navigation(group, value) == expected
    assert value in [raw for _, raw, _ in GROUPS[group]]


def test_formatting_has_no_data_access_or_visibility_dependent_numbering(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail('Navigation formatting must not access data')
    monkeypatch.setattr('builtins.open', forbidden)
    monkeypatch.setattr(Path, 'open', forbidden)
    assert format_navigation('Perspective', 'Individual Analysis').startswith('F3.5B.4 · ')
    assert format_navigation('Analytics view', 'Readiness Matrix').startswith('F3.5B.5.4 · ')
    # Calling only the last conditional section cannot renumber it.
    assert format_navigation('Perspective', 'Individual Analysis').startswith('F3.5B.4 · ')
    assert section_label('SB.4') == 'SB.4 · Sources and executed results'


def test_implicit_lazy_widget_labels_are_preserved():
    for ident in DOCUMENT_ONLY:
        assert section_label(ident) == SECTIONS[ident][1]


def test_existing_shell_options_are_unchanged():
    from defensive_intelligence import app_ui
    for group, values in [('main_view', app_ui.MAIN_VIEWS), ('quality_view', app_ui.QUALITY_VIEWS),
                          ('explorer_view', app_ui.EXPLORER_VIEWS), ('defensive_view', app_ui.DEFENSIVE_VIEWS)]:
        assert values == [value for _, value, _ in GROUPS[group]]


def test_live_format_update_preserves_shared_selection_pin_and_navigation(catalog_fixture, monkeypatch):
    from defensive_intelligence import app_ui, catalog_selection, session_resources
    from test_catalog_labels import option
    rows = [option('f', 'c'), option('a', 'd')]
    monkeypatch.setattr(catalog_selection, 'discover', lambda *args: (rows, []))
    monkeypatch.setattr(app_ui, 'format_navigation', lambda group, value: value)
    released = Mock(wraps=session_resources.release_session)
    monkeypatch.setattr(session_resources, 'release_session', released)
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    at.selectbox(key='selected_match_id').set_value('11').run()
    at.selectbox(key='_catalog_choice_11').set_value(rows[1]['pin']).run()
    at.segmented_control(key='main_view').set_value(app_ui.MAIN_VIEWS[1]).run()
    at.segmented_control(key='explorer_view').set_value(app_ui.EXPLORER_VIEWS[1]).run()
    at.segmented_control(key='pose_view_11').set_value('Motion sequence').run()
    selection = dict(match_id='11', period=1, phase_id=4, frame_domain='xy',
                     start_frame=281, end_frame=300, start_timestamp='00:27.1',
                     end_timestamp='00:29.0', seconds_before=5, seconds_after=5)
    at.session_state['_episode_selections'] = {'11': deepcopy(selection)}
    released.reset_mock()
    monkeypatch.setattr(app_ui, 'format_navigation', format_navigation)
    at.run()
    assert not at.exception
    assert at.segmented_control(key='main_view').value == app_ui.MAIN_VIEWS[1]
    assert at.segmented_control(key='explorer_view').value == app_ui.EXPLORER_VIEWS[1]
    for destination in [app_ui.MAIN_VIEWS[3], app_ui.MAIN_VIEWS[0], app_ui.MAIN_VIEWS[1]]:
        at.segmented_control(key='main_view').set_value(destination).run()
        assert not at.exception
        assert at.session_state['selected_match_id'] == '11'
        assert at.session_state['_episode_selections']['11'] == selection
        assert at.selectbox(key='_catalog_choice_11').value == rows[1]['pin']
    assert at.segmented_control(key='pose_view_11').value == 'Motion sequence'
    assert len([s for s in at.selectbox if s.key == 'selected_match_id']) == 1
    assert at.session_state['_resource_profile'] == 'Eco'
    released.assert_not_called()
