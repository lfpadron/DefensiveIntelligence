"""UX-001: global match context, offline AppTest regressions."""
from contextlib import ExitStack
from importlib import import_module, reload
import hashlib
import json
from unittest.mock import Mock, patch

import pytest
from streamlit.testing.v1 import AppTest

from defensive_intelligence.catalog import local_path, write_json_atomic
from defensive_intelligence.match_ui import SELECTED_MATCH_KEY
from test_app import APP, button, metric, view
from test_contextual import contextual_inputs, contextual_metadata
from test_pose_quality import pose_inputs


def choose(at, mid):
    at.selectbox(key=SELECTED_MATCH_KEY).set_value(mid).run()
    assert not at.exception and not at.error


def sidebar_text(at):
    return [item.value for item in at.sidebar.markdown] + [item.value for item in at.sidebar.caption]


@pytest.fixture
def explicit_work(monkeypatch):
    """Any attempted automatic work fails, even if the UI catches its exception."""
    targets = (
        'download.download_asset', 'contextual_ui.download_asset',
        'tracking_ui.resolve_tracking', 'tracking_ui.download_tracking',
        'pose_ui.resolve_pose', 'pose_ui.download_pose',
        'profiler.profile', 'provenance.inspect_asset',
        'tracking_ui.analyze_tracking', 'contextual_ui.run_contextual',
        'pose_ui.run_pose', 'pose_ui.load_saved_pose',
    )
    calls = []
    for target in targets:
        call = Mock(side_effect=AssertionError(f'Unexpected work: {target}'))
        monkeypatch.setattr('defensive_intelligence.' + target, call)
        calls.append(call)
    return calls


def test_empty_start_single_selector_and_no_automatic_work(catalog_fixture, explicit_work):
    root, _, _ = catalog_fixture
    before = {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    assert not at.exception and not at.error
    assert at.session_state[SELECTED_MATCH_KEY] is None
    assert len(at.selectbox) == 1 and at.selectbox[0].value is None
    assert at.selectbox[0].label == 'Select match'
    assert any(x.value == 'Please select a match.' for x in at.info)
    assert '**SB.2 · Selected match:**' in sidebar_text(at)
    assert 'No match selected' in sidebar_text(at)
    assert [x.label for x in at.button] == ['Refresh online catalog']
    for mid in ('11', '22', '11', None):
        choose(at, mid)
        assert at.session_state[SELECTED_MATCH_KEY] == mid
        match_selectors = [x for x in at.selectbox if any('[11]' in option for option in x.options)]
        assert len(match_selectors) == 1
        assert not {'Tracking match', 'Contextual match', 'Body Pose match'} & {x.label for x in at.selectbox}
    assert 'No match selected' in sidebar_text(at)
    for call in explicit_work:
        call.assert_not_called()
    assert before == {p.relative_to(root): p.read_bytes() for p in root.rglob('*') if p.is_file()}


def test_sidebar_cached_score_names_date_and_no_score_fallback(catalog_fixture, explicit_work):
    root, snapshot, _ = catalog_fixture
    # Small local match metadata is the official schema used for scores.
    write_json_atomic(local_path('11', 'match', snapshot['manifest'], root), {
        'id': 11, 'home_team': {'name': 'Home Club'}, 'away_team': {'name': 'Away Club'},
        'home_team_score': 0, 'away_team_score': 2, 'date_time': '2025-03-04T18:30:00Z',
    })
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    choose(at, '11')
    assert 'Home Club 0 – Away Club 2' in sidebar_text(at)
    assert 'March 4, 2025' in sidebar_text(at) and 'Match ID: 11' in sidebar_text(at)
    assert at.sidebar.markdown[-2].value == 'Home Club 0 – Away Club 2'
    choose(at, '22')
    assert 'C vs. D' in sidebar_text(at)
    assert 'January 2, 2025' in sidebar_text(at) and 'Match ID: 22' in sidebar_text(at)
    assert not any('Home Club' in text or 'Match ID: 11' == text for text in sidebar_text(at))
    for call in explicit_work:
        call.assert_not_called()


@pytest.mark.parametrize('cached', [
    {'id': 11, 'home_team_score': 3},
    {'id': 11, 'home_team_score': None, 'away_team_score': 0},
    {'id': 22, 'home_team_score': 9, 'away_team_score': 9},
    None,
    'invalid JSON',
])
def test_incomplete_or_unusable_local_score_is_not_invented(catalog_fixture, cached):
    root, snapshot, _ = catalog_fixture
    path = local_path('11', 'match', snapshot['manifest'], root)
    path.write_text(cached if isinstance(cached, str) else json.dumps(cached), encoding='utf-8')
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    choose(at, '11')
    assert 'A vs. B' in sidebar_text(at)
    assert 'January 1, 2025' in sidebar_text(at)


def test_catalog_score_without_local_file_and_missing_date(catalog_fixture, explicit_work):
    root, snapshot, _ = catalog_fixture
    snapshot['matches'][1].update(home_team_score=1, away_team_score=0, date_time=None)
    write_json_atomic(root / 'metadata/catalog.json', snapshot)
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    choose(at, '22')
    assert 'C 1 – D 0' in sidebar_text(at)
    assert 'Date unavailable' in sidebar_text(at)
    for call in explicit_work:
        call.assert_not_called()


def test_refresh_preserves_selection_until_match_leaves_catalog(catalog_fixture, explicit_work):
    _, snapshot, _ = catalog_fixture
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    choose(at, '22')
    matches = list(reversed(snapshot['matches']))
    with patch('defensive_intelligence.catalog.load_catalog',
               return_value=(matches, snapshot['manifest'], snapshot['tree'], [])) as catalog:
        button(at, 'Refresh online catalog').click().run()
        assert catalog.call_args.kwargs['refresh'] is True
        assert at.session_state[SELECTED_MATCH_KEY] == '22'
        assert 'Match ID: 22' in sidebar_text(at)
        matches.pop(0)
        button(at, 'Refresh online catalog').click().run()
        assert at.session_state[SELECTED_MATCH_KEY] is None
        assert 'No match selected' in sidebar_text(at)
        assert any(x.value == 'Please select a match.' for x in at.info)
    assert not at.exception and not at.error
    for call in explicit_work:
        call.assert_not_called()


def test_empty_catalog_keeps_sidebar_indicator(catalog_fixture, explicit_work):
    with patch('defensive_intelligence.catalog.load_catalog', return_value=([], {}, {}, [])):
        at = AppTest.from_file(str(APP), default_timeout=20).run()
    assert not at.exception
    assert 'No match selected' in sidebar_text(at)
    assert any(x.value == 'Please select a match.' for x in at.info)
    assert [x.label for x in at.button] == ['Refresh online catalog']
    for call in explicit_work:
        call.assert_not_called()


def test_ready_local_data_still_requires_explicit_analysis(pose_inputs, explicit_work):
    root, manifest, tree, _, _ = pose_inputs
    write_json_atomic(root / 'metadata/catalog.json', {
        'matches': [{'id': 11}], 'manifest': manifest, 'tree': tree, 'source': tree['_source'],
    })
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    choose(at, '11')
    assert all(not button(at, label).disabled for label in (
        'Inspect selected file', 'Run quality inspection', 'Analyze complete XY tracking',
        'Analyze contextual quality', 'Analyze Body Pose quality'))
    at.run()
    assert not at.exception and not at.error
    for call in explicit_work:
        call.assert_not_called()


def test_shared_context_all_sections_and_persistence(catalog_fixture, explicit_work):
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    # Obsolete module-specific state must never override the global selection.
    for key in ('tracking_match', 'contextual_match', 'pose_match'):
        at.session_state[key] = '11'
    with ExitStack() as stack:
        paths = [stack.enter_context(patch('defensive_intelligence.' + module + '.local_path', wraps=local_path))
                 for module in ('tracking_ui', 'contextual_ui', 'pose_ui')]
        for mid in ('22', '11', '22'):
            for spy in paths:
                spy.reset_mock()
            choose(at, mid)
            for name in ('Tracking Quality','Contextual Quality','Body Pose Quality'):
                view(at,name)
            assert all(spy.called and {c.args[0] for c in spy.call_args_list} == {mid} for spy in paths)
            view(at,'Data Explorer')
            assets = next(d.value for d in at.dataframe if 'Path / file' in d.value)
            assert f'data/matches/{mid}/{mid}_match.json' in set(assets['Path / file'])
            assert f'Match ID: {mid}' in sidebar_text(at)
            for name,title in [('Tracking Quality','F1.2 · 4 · Tracking Quality'),('Contextual Quality','F1.3 · 5 · Contextual Data Quality'),('Body Pose Quality','F1.4 · 6 · Body Pose Quality')]:
                view(at,name)
                assert title in {x.value for x in at.subheader}
        for name,label in [('Tracking Quality','Tracking timeline interval (seconds)'), ('Contextual Quality','Contextual bin size (seconds)'), ('Body Pose Quality','Body Pose bin size (seconds)')]:
            view(at,name)
            next(x for x in at.selectbox if x.label == label).set_value(10).run()
            assert at.session_state[SELECTED_MATCH_KEY] == '22'
        at.run()
        assert at.selectbox(key=SELECTED_MATCH_KEY).value == '22'
        assert 'Match ID: 22' in sidebar_text(at)
    assert not at.exception and not at.error
    for call in explicit_work:
        call.assert_not_called()


def test_switch_hides_previous_results_without_clearing_them_or_reprocessing(pose_inputs):
    root, manifest, tree, paths, sample = pose_inputs
    write_json_atomic(root / 'metadata/catalog.json', {
        'matches': [{'id': mid, 'home_team': {'short_name': home}, 'away_team': {'short_name': away}}
                    for mid, home, away in ((11, 'A', 'B'), (22, 'C', 'D'))],
        'manifest': manifest, 'tree': tree, 'source': tree['_source'],
    })
    originals = {p: p.read_bytes() for p in [*paths.values(), sample]}
    at = AppTest.from_file(str(APP), default_timeout=30).run()
    choose(at, '11')
    for label in ('Inspect selected file', 'Run quality inspection', 'Analyze complete XY tracking',
                  'Analyze contextual quality', 'Analyze Body Pose quality'):
        button(at, label).click().run()
        assert not at.exception and not at.error
    keys = ('profile', 'quality', 'tracking_quality', 'contextual_quality', 'pose_quality')
    saved = {key: at.session_state[key] for key in keys}
    reports = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}
    metrics = ('Records', 'Quality status', 'Tracking quality status', 'Contextual quality status', 'Body Pose quality status')
    expected = {label: metric(at, label) for label in metrics}
    with ExitStack() as stack:
        calls = [stack.enter_context(patch('defensive_intelligence.' + target)) for target in (
            'profiler.profile', 'provenance.inspect_asset', 'tracking_ui.analyze_tracking',
            'contextual_ui.run_contextual', 'pose_ui.run_pose', 'pose_ui.load_saved_pose')]
        for mid in ('22', None):
            choose(at, mid)
            assert not set(metrics) & {x.label for x in at.metric}
            assert not any(x.label.startswith(('Export preview', 'Export quality', 'Export tracking',
                                              'Export contextual', 'Export body-pose'))
                           for x in at.get('download_button'))
            assert all(at.session_state[key] == value for key, value in saved.items())
        choose(at, '11')
        assert {label: metric(at, label) for label in metrics} == expected
        assert all(at.session_state[key] == value for key, value in saved.items())
        for call in calls:
            call.assert_not_called()
    assert all(p.read_bytes() == data for p, data in originals.items())
    assert reports == {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file()}


def test_download_confirmations_do_not_cross_matches(catalog_fixture, monkeypatch):
    root, snapshot, _ = catalog_fixture
    snapshot['manifest']['matches']['22'] = {'file': 'raw/22.jsonl.zip'}
    write_json_atomic(root / 'metadata/catalog.json', snapshot)
    for setting in ('DI_TRACKING_MATCH_IDS', 'DI_CONTEXT_MATCH_IDS', 'DI_POSE_MATCH_IDS'):
        monkeypatch.setenv(setting, '11,22')
    def source(mid, *args):
        return {'match_id': mid, 'revision': 'a' * 40, 'expected': {'size_bytes': 999, 'sha256': 'b' * 64},
                'git_lfs_oid_sha256': 'b' * 64}
    with patch('defensive_intelligence.tracking_ui.resolve_tracking', side_effect=source), \
         patch('defensive_intelligence.pose_ui.resolve_pose', side_effect=source), ExitStack() as stack:
        transfers = [stack.enter_context(patch('defensive_intelligence.' + target)) for target in (
            'tracking_ui.download_tracking', 'contextual_ui.download_asset', 'pose_ui.download_pose')]
        at = AppTest.from_file(str(APP), default_timeout=20).run()
        at.session_state['pose_sample_approved'] = {'11': True, '22': True}
        choose(at, '11')
        for label in ('Prepare XY download', 'Prepare Body Pose download'):
            button(at, label).click().run()
        confirmations = ('I confirm downloading the full XY file for this match',
                         'Confirm downloading the Dynamic Events CSV for this match',
                         'I confirm this full Body Pose ZIP download')
        downloads = ('Download confirmed XY', 'Download contextual events CSV', 'Download confirmed Body Pose')
        for name,label in zip(('Tracking Quality','Contextual Quality','Body Pose Quality'),confirmations):
            view(at,name)
            next(x for x in at.checkbox if x.label == label).check().run()
        assert all(not button(at, label).disabled for label in downloads)
        choose(at, '22')
        assert button(at, 'Download contextual events CSV').disabled
        assert not {'Download confirmed XY', 'Download confirmed Body Pose'} & {x.label for x in at.button}
        for label in ('Prepare XY download', 'Prepare Body Pose download'):
            button(at, label).click().run()
        for name,label in zip(('Tracking Quality','Contextual Quality','Body Pose Quality'),confirmations):
            view(at,name)
            assert not next(x for x in at.checkbox if x.label == label).value
        assert all(button(at, label).disabled for label in downloads)
        assert not at.exception and not at.error
        for transfer in transfers:
            transfer.assert_not_called()


def test_open_session_refreshes_legacy_ui_imports_without_losing_results(catalog_fixture, monkeypatch):
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    choose(at, '11')
    button(at, 'Inspect selected file').click().run()
    saved = at.session_state['profile']
    original_count = metric(at, 'Records')
    modules = ('tracking_ui', 'contextual_ui', 'pose_ui')

    def legacy_renderer(labels, selected, manifest, tree, root):
        raise AssertionError('A pre-UX-001 renderer must not be executed')

    # Reproduce app.py being updated while old module objects remain imported.
    for module_name in modules:
        module = import_module('defensive_intelligence.' + module_name)
        monkeypatch.setattr(module, 'render_' + module_name.removesuffix('_ui'), legacy_renderer)

    with patch('importlib.reload', wraps=reload) as refresh:
        for name in ('Tracking Quality','Contextual Quality','Body Pose Quality'):
            view(at,name)
        assert not at.exception and not at.error
        assert [c.args[0].__name__ for c in refresh.call_args_list] == [
            'defensive_intelligence.' + name for name in modules]
        assert at.session_state[SELECTED_MATCH_KEY] == '11'
        assert at.session_state['profile'] == saved
        assert metric(at, 'Records') == original_count
        for name,title in [('Tracking Quality','F1.2 · 4 · Tracking Quality'),('Contextual Quality','F1.3 · 5 · Contextual Data Quality'),('Body Pose Quality','F1.4 · 6 · Body Pose Quality')]:
            view(at,name)
            assert title in {x.value for x in at.subheader}
        assert len([x for x in at.selectbox if '[11]' in ' '.join(x.options)]) == 1
        view(at,'Tracking Quality')
        next(x for x in at.selectbox if x.label == 'Tracking timeline interval (seconds)').set_value(10).run()
        choose(at, '22')
        choose(at, '11')
        assert refresh.call_count == 3
        assert at.session_state['profile'] == saved
