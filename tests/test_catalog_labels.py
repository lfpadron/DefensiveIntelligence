"""UX-002, clarified scope: catalog labels, not individual episode labels."""
from copy import deepcopy
from pathlib import Path
from unittest.mock import Mock

import pytest
from streamlit.testing.v1 import AppTest

from defensive_intelligence.catalog_labels import catalog_pin_labels

APP = Path(__file__).resolve().parents[1] / 'app.py'


def option(identity='a', content='b', unit='official phase source row'):
    return dict(pin=identity * 64 + ':' + content * 64,
                identity=dict(match_id='11', configuration=dict(unit=unit)))


def test_human_readable_catalog_labels_preserve_full_pin_and_order():
    rows = [option('f', 'c'), option('a', 'd')]
    before = deepcopy(rows)
    labels = catalog_pin_labels(rows)
    assert list(labels) == [None, rows[0]['pin'], rows[1]['pin']]
    assert labels[rows[0]['pin']] == 'Catalog 01 · Official phases · #ffffffffffff/cccccccccccc'
    assert labels[rows[1]['pin']] == 'Catalog 02 · Official phases · #aaaaaaaaaaaa/dddddddddddd'
    assert rows == before


@pytest.mark.parametrize('unit', [None, '', 'unrecognized', 'low_block'])
def test_unknown_catalog_type_is_not_invented_from_episode_categories(unit):
    row = option(unit=unit)
    assert 'Unknown catalog type' in catalog_pin_labels([row])[row['pin']]


@pytest.mark.parametrize('identity', [{}, {'configuration': None}, None])
def test_unavailable_catalog_metadata_is_explicit(identity):
    row = dict(option(), identity=identity)
    assert 'Unknown catalog type' in catalog_pin_labels([row])[row['pin']]


def test_automatic_is_still_none_and_an_empty_catalog_is_not_an_episode():
    assert catalog_pin_labels([]) == {None: 'Automatic · unique catalog or official phases'}


def test_same_identity_different_contents_remain_distinguishable():
    rows = [option('a', 'b'), option('a', 'c')]
    labels = catalog_pin_labels(rows)
    assert labels[rows[0]['pin']].endswith('#aaaaaaaaaaaa/bbbbbbbbbbbb')
    assert labels[rows[1]['pin']].endswith('#aaaaaaaaaaaa/cccccccccccc')


def test_formatter_does_not_read_sources_or_invent_episode_clock(monkeypatch):
    def forbidden(*args, **kwargs):
        pytest.fail('Formatting a catalog pin must not read data or run an analysis')
    monkeypatch.setattr(Path, 'open', forbidden)
    monkeypatch.setattr('builtins.open', forbidden)
    row = option()
    # These are episode/selection facts, not metadata for a whole catalog.
    row.update(period=2, start_timestamp='60:27.1', selection_start='60:22.1',
               defensive_phase='low_block', episode_id='11:p2:phase4:row5')
    before = deepcopy(row)
    label = catalog_pin_labels([row])[row['pin']]
    assert label == 'Catalog 01 · Official phases · #aaaaaaaaaaaa/bbbbbbbbbbbb'
    assert row == before


@pytest.mark.parametrize('period', [1, 2])
def test_real_app_format_change_preserves_pin_episode_and_navigation(catalog_fixture, monkeypatch, period):
    from defensive_intelligence import app_ui, catalog_selection, session_resources
    rows = [option('f', 'c'), option('a', 'd')]
    monkeypatch.setattr(catalog_selection, 'discover', lambda *args: (rows, []))
    # Simulate an existing session with the previous visible labels.
    monkeypatch.setattr(app_ui, 'catalog_pin_labels', lambda options: {
        None: 'Unique compatible catalog or official phases',
        **{r['pin']: r['pin'][:12] + ' · ' + r['pin'][65:77] for r in options},
    })
    released = Mock(wraps=session_resources.release_session)
    monkeypatch.setattr(session_resources, 'release_session', released)
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    at.selectbox(key='selected_match_id').set_value('11').run()
    key = '_catalog_choice_11'
    pin = rows[1]['pin']
    at.selectbox(key=key).set_value(pin).run()
    released.reset_mock()
    selection = dict(match_id='11', period=period, phase_id=4, frame_domain='xy',
                     start_frame=281, end_frame=300, start_timestamp='00:27.1',
                     end_timestamp='00:29.0', seconds_before=5, seconds_after=5)
    at.session_state['_episode_selections'] = {'11': deepcopy(selection)}
    at.session_state['episode_choice_11'] = f'11:p{period}:phase4:row5'
    monkeypatch.setattr(app_ui, 'catalog_pin_labels', catalog_pin_labels)
    at.run()
    assert not at.exception
    assert at.selectbox(key=key).options == list(catalog_pin_labels(rows).values())
    assert at.selectbox(key=key).value == pin
    assert at.session_state['_catalog_pin'] == pin
    for view in ['Scientific Evaluation', 'Data Quality Inspector']:
        at.segmented_control(key='main_view').set_value(view).run()
        assert not at.exception
        assert at.selectbox(key=key).value == pin
        assert at.session_state['selected_match_id'] == '11'
        assert at.session_state['_episode_selections']['11'] == selection
        assert at.session_state['episode_choice_11'] == f'11:p{period}:phase4:row5'
    released.assert_not_called()
    # An intentional pin change still follows the existing resource-release path.
    at.selectbox(key=key).set_value(rows[0]['pin']).run()
    assert not at.exception and released.call_count == 1
    assert at.session_state['_catalog_pin'] == rows[0]['pin']
    assert at.session_state['_episode_selections']['11'] == selection
    assert at.session_state['_resource_profile'] == 'Eco'
