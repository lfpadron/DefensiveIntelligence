import csv
import hashlib
import json
from copy import deepcopy
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from defensive_intelligence.catalog import write_json_atomic
from defensive_intelligence.episode_catalog import build_catalog, episode_summary, selected_timeline, selection_for_episode
from defensive_intelligence.episode_exports import export_episodes
from defensive_intelligence.episode_filters import default_filters, filtered_catalog, quick_counts, sort_episodes, page_rows, neighbor
from defensive_intelligence.episode_quality import TABLES, read_report, load_reports
from defensive_intelligence.episode_runtime import EpisodeCatalog, window_details
from defensive_intelligence.replay_context import read_context
from defensive_intelligence.replay_engine import open_replay
from defensive_intelligence.pose_replay_engine import prepare_pose_cache
from test_contextual import contextual_inputs, contextual_metadata, phase, write_csv
from test_pose_quality import pose_inputs
from test_replay_app import setup_catalog, select
from test_app import APP, view, button
from test_episode_selection import engines, selection


def catalog(tmp_path, metadata, changes=None, reports=None):
    records = changes or [phase(), phase(index='1', team_out_of_possession_phase_type='future_category', period='2')]
    phases = read_context(write_csv(tmp_path/'phases.csv', records), '11', phases=True)
    return build_catalog('11', phases, metadata, reports=reports)


def test_official_phase_once_unknown_categories_and_roles(tmp_path, contextual_metadata):
    c = catalog(tmp_path, contextual_metadata)
    assert len(c['episodes']) == 2 and len({r['episode_id'] for r in c['episodes']}) == 2
    assert c['categories'] == {'defending_transition': 1, 'future_category': 1}
    row = c['episodes'][0]
    assert (row['possession_team'], row['defending_team']) == (100, 200)
    assert row['xy_available'] is None and row['pose_available'] is None
    assert row['defender_joint_coverage'] is None and row['qc_status'] == 'Unknown'
    assert quick_counts(c['episodes'])['Defensive transitions'] == 1


def test_duplicate_source_identity_visible_but_not_shared(tmp_path, contextual_metadata):
    c = catalog(tmp_path, contextual_metadata, [phase(), phase()])
    assert len(c['episodes']) == 2 and len({r['episode_id'] for r in c['episodes']}) == 2
    for r in c['episodes']:
        assert r['qc_status'] == 'Review'
        with pytest.raises(ValueError, match='ambiguous'): selection_for_episode(r)


def test_missing_team_and_invalid_phase_do_not_invent(tmp_path, contextual_metadata):
    c = catalog(tmp_path, contextual_metadata, [phase(team_in_possession_id='999', frame_end='-2')])
    row = c['episodes'][0]
    assert row['defending_team'] is None and row['duration_seconds'] is None and not row['selectable']
    incomplete = deepcopy(contextual_metadata); incomplete['home_team'] = {}
    row = catalog(tmp_path, incomplete, [phase(team_in_possession_id='')])['episodes'][0]
    assert row['possession_team'] is None and row['defending_team'] is None


def test_denominators_report_join_and_defender_separation(tmp_path, contextual_metadata):
    x = dict(phase_key=1, index=0, period=1, frame_start=0, frame_end=10, frames=8, usable_frames=6,
             expected_frame_slots=10, player_observations=20, detected=10, extrapolated=7, detection_unknown=3,
             detected_fraction=.5, ball_xy_frames=6, out_of_possession_observations=8, out_of_possession_detected=3)
    q = dict(phase_key=1, index=0, period=1, frames=20, expected_whole_phase_pose_slots=25,
             expected_slots_within_file_extent=20, player_observations=50, with_joints=30,
             valid_joint_xyz=800, joint_observations=870)
    d = dict(phase_key=1, team_id=200, player_observations=20, with_joints=5, detected=10, detected_with_joints=5)
    reports = {'xy': dict(tables={'phases': [x]}, provenance={}),
               'pose_full': dict(tables={'phases': [q], 'teams': [d]}, provenance={})}
    row = catalog(tmp_path, contextual_metadata, reports=reports)['episodes'][0]
    assert row['xy_coverage'] == .8 and row['usable_coverage'] == .6 and row['detection_coverage'] == .5
    assert row['pose_coverage'] == .8 and row['pose_container_coverage'] == .6
    assert row['defender_pose_coverage'] == .25 and row['defender_detected_pose_coverage'] == .5
    assert row['joint_valid_fraction'] == 800/870 and row['defender_joint_coverage'] is None
    x['frame_end'] = 9
    assert catalog(tmp_path, contextual_metadata, reports=reports)['episodes'][0]['xy_available'] is None


@pytest.mark.parametrize('field', ['xy_coverage', 'detection_coverage', 'pose_coverage', 'ball_coverage', 'duration_seconds'])
@pytest.mark.parametrize('unknown', [True, False])
def test_optional_numeric_filters_distinguish_unknown_zero(tmp_path, contextual_metadata, field, unknown):
    rows = catalog(tmp_path, contextual_metadata)['episodes']
    rows[0][field] = 0; rows[1][field] = None
    config = default_filters(); config['quick'] = 'All tactical phases'
    config['ranges'][field] = dict(enabled=False, min=.1, max=1, include_unknown=unknown)
    assert len(filtered_catalog(rows, config)) == 2
    config['ranges'][field]['enabled'] = True
    assert filtered_catalog(rows, config) == ([rows[1]] if unknown else [])
    config['ranges'][field]['min'] = 0
    assert len(filtered_catalog(rows, config)) == (2 if unknown else 1)


@pytest.mark.parametrize('choice,expected', [('Any', 3), ('Available', 1), ('Unavailable', 1), ('Unknown', 1)])
def test_availability_filters(choice, expected):
    rows = [dict(episode_id=str(i), source_row=i, period=1, start_seconds=i, defensive_phase='defending_transition',
                 pose_available=v) for i, v in enumerate([True, False, None])]
    config = default_filters(); config['availability']['pose_available'] = choice
    assert len(filtered_catalog(rows, config)) == expected


def test_period_safe_sort_pagination_and_filtered_neighbors(tmp_path, contextual_metadata):
    rows = catalog(tmp_path, contextual_metadata)['episodes']
    rows[0]['start_seconds'] = 100; rows[1]['start_seconds'] = 0
    assert sort_episodes(rows)[0]['period'] == 1
    assert sort_episodes(rows, descending=True)[0]['period'] == 2
    assert page_rows(rows, 99)[1] == 0
    assert neighbor(rows, rows[0]['episode_id'], -1) is None
    assert neighbor(rows, rows[0]['episode_id'], 1) == rows[1]
    config = default_filters(); assert len(filtered_catalog(rows, config)) == 1
    config['categories']['period'] = [2]; assert filtered_catalog(rows, config) == []
    assert default_filters()['categories'] == {}  # reset is independent, not a mutated global


def report_fixture(tmp_path):
    folder = tmp_path/'report'; folder.mkdir()
    sources = {k: dict(sha256=k+'hash', revision='r') for k in ('match', 'phases', 'tracking', 'events')}
    identity = dict(version='1.0.0', revision='r', hashes={k: v['sha256'] for k, v in sources.items()}, configuration={})
    files = {}
    for name in TABLES['contextual-quality'].values():
        row = dict(match_id='11', source_revision='r', analyzer_version='1.0.0', count_exact='True',
                   input_sha256_json=json.dumps(identity['hashes']), units_and_denominators_json='{}', configuration_json='{}',
                   phase_key='1', index='0', period='1', frames='0')
        write_csv(folder/name, [row]); files[name] = dict(sha256=hashlib.sha256((folder/name).read_bytes()).hexdigest())
    receipt = dict(identity=identity, files=files, count_exact=True, original_unchanged=True)
    write_json_atomic(folder/'manifest.json', receipt)
    return folder, sources, receipt


@pytest.mark.parametrize('damage', ['source', 'revision', 'incomplete', 'checksum', 'missing', 'other_match', 'version', 'configuration'])
def test_incompatible_reports_are_not_reused(tmp_path, damage):
    folder, sources, receipt = report_fixture(tmp_path)
    if damage == 'source': sources['phases']['sha256'] = 'wrong'
    if damage == 'revision': receipt['identity']['revision'] = 'wrong'
    if damage == 'incomplete': receipt['count_exact'] = False
    if damage == 'checksum': (folder/'contextual-sync-by-phase.csv').write_text('changed')
    if damage == 'missing': del sources['tracking']
    if damage == 'version': receipt['identity']['version'] = 'future'
    if damage == 'configuration': receipt['identity']['configuration'] = {'bin_seconds': 999}
    write_json_atomic(folder/'manifest.json', receipt)
    with pytest.raises((ValueError, KeyError)):
        read_report(folder, '22' if damage == 'other_match' else '11', sources, 'contextual-quality')


def test_verified_report_zero_and_missing_report_unknown(tmp_path):
    folder, sources, _ = report_fixture(tmp_path)
    result = read_report(folder, '11', sources, 'contextual-quality')
    assert result['tables']['phases'][0]['frames'] == 0
    assert result['provenance']['files']
    assert load_reports(tmp_path, '11', sources)[0] == {}


def test_whole_timeline_bins_period_and_original_resolution(tmp_path, contextual_metadata):
    row = catalog(tmp_path, contextual_metadata)['episodes'][0]
    bins = [dict(period=p, bin_start_seconds=s, bin_seconds=5, frames=40) for p, s in [(1, 0), (1, 5), (2, 0)]]
    result = selected_timeline(row, [], {'xy': {'tables': {'timeline': bins}}}, 0, 0)
    assert result['xy'] == [bins[0]] and result['xy'][0]['frames'] == 40
    assert selected_timeline(dict(row, start_seconds=None), [], {}) == {}


def test_indexed_window_preserves_period_clips_and_maps(tmp_path, contextual_metadata):
    xy, pose = engines(tmp_path, contextual_metadata)
    sel = selection(period=2, seconds_before=2, seconds_after=3)
    rows, info = window_details(xy, sel)
    assert {r['period'] for r in rows} == {'2'} and len(rows) == 10
    assert info['clipped_before_seconds'] == 1.9 and info['clipped_after_seconds'] == 2.3
    assert info['effective_observed_seconds'] == 1 and info['internal_gaps'] == []
    rows, info = window_details(pose, sel)
    assert len(rows) == 25 and info['mapped_start_frame'] == 3 and info['base_records'] == 5


def test_selected_internal_gap_is_reported_without_filling(tmp_path, contextual_metadata):
    from defensive_intelligence.replay_index import ensure_index
    from defensive_intelligence.replay_engine import ReplayEngine
    from defensive_intelligence.quality import fingerprint
    from test_contextual import frame
    path = tmp_path/'gapped.jsonl'
    path.write_text('\n'.join(json.dumps(frame(n)) for n in (0, 1, 4, 5)), encoding='utf-8')
    access, _ = ensure_index(path, '11', fingerprint(path), tmp_path)
    engine = ReplayEngine(access, contextual_metadata)
    from defensive_intelligence.episode_selection import EpisodeSelection
    chosen = EpisodeSelection('11', 1, None, 'xy', 0, 6, '00:00:00.00', '00:00:00.60')
    rows, detail = window_details(engine, chosen)
    assert len(rows) == 4 and detail['internal_gaps'] == [dict(start_us=200000, end_us=400000, missing_nominal_slots=2)]
    assert detail['effective_observed_seconds'] == .4


def test_catalog_missing_products_reuse_exports_no_rescan(contextual_inputs, monkeypatch, tmp_path):
    root, manifest, tree, paths = contextual_inputs
    before = {k: p.read_bytes() for k, p in paths.items()}
    monkeypatch.chdir(tmp_path)
    c = EpisodeCatalog('11', manifest, tree, root)
    assert c.data['episodes'][0]['pose_available'] is None and c.databases == {}
    with pytest.raises(ValueError, match='no cache was built'): c.engine('xy')
    with patch('defensive_intelligence.episode_runtime.build_catalog', side_effect=AssertionError('rebuild')):
        assert EpisodeCatalog('11', manifest, tree, root).metrics['reused']
    (c.folder/'catalog.json').write_text('corrupt derivative', encoding='utf-8')
    recovered = EpisodeCatalog('11', manifest, tree, root)
    assert not recovered.metrics['reused'] and recovered.data['episodes'] == c.data['episodes']
    row = c.data['episodes'][0]; config = default_filters()
    with patch('defensive_intelligence.episode_runtime.verified_source', side_effect=AssertionError('rescan')):
        rows = filtered_catalog(c.data['episodes'], config)
        summary = episode_summary(c.data, row, 2, 3)
        folder = export_episodes(c.data, rows, row, config, 2, 3, root)
    assert summary['selection']['seconds_before'] == 2
    assert json.loads((folder/'selection.json').read_text())['frame_domain'] == 'xy'
    with (folder/'catalog.csv').open(encoding='utf-8-sig', newline='') as f: exported = next(csv.DictReader(f))
    assert exported['pose_available'] == '' and exported['xy_expected'] == '10'
    assert 'units_and_denominators_json' in exported and len(list(folder.iterdir())) == 7
    assert all(p.read_bytes() == before[k] for k, p in paths.items())
    paths['phases'].write_text('changed')
    with pytest.raises(ValueError, match='changed'): c.unchanged()


def test_catalog_opens_existing_indices_without_builders(pose_inputs):
    root, manifest, tree, paths, sample = pose_inputs
    open_replay('11', manifest, tree, root); prepare_pose_cache('11', 'sample', manifest, tree, root)
    c = EpisodeCatalog('11', manifest, tree, root)
    with patch('defensive_intelligence.replay_index.ensure_index', side_effect=AssertionError('build')), \
         patch('defensive_intelligence.pose_cache.ensure_cache', side_effect=AssertionError('build')), \
         patch('defensive_intelligence.episode_runtime.verified_source', side_effect=AssertionError('rescan')):
        assert c.engine('xy').index.meta['records'] == 2
        assert c.engine('sample').index.meta['records'] == 2
        assert c.engine('sample') is c.engine('sample')


@pytest.mark.parametrize('missing', ['events', 'corrupt_xy_index'])
def test_independent_pose_remains_available_when_xy_cannot_open(pose_inputs, missing):
    root, manifest, tree, paths, sample = pose_inputs
    xy = open_replay('11', manifest, tree, root)
    prepare_pose_cache('11', 'sample', manifest, tree, root)
    if missing == 'events': paths['events'].unlink()
    else: xy.index.database.write_bytes(b'corrupt derived index')
    c = EpisodeCatalog('11', manifest, tree, root)
    body = c.engine('sample')
    assert body.xy_engine is None and body.warnings and body.quality is None
    rows, details = window_details(body, selection_for_episode(c.data['episodes'][0], 0, 0))
    assert len(rows) == 2 and details['endpoint_verification']['start'] == 'unavailable'


def test_app_catalog_filters_reset_handoff_return_and_missing_match(pose_inputs):
    root, manifest, tree, paths, sample = pose_inputs
    setup_catalog((root, manifest, tree, paths))
    open_replay('11', manifest, tree, root); prepare_pose_cache('11', 'sample', manifest, tree, root)
    at = AppTest.from_file(str(APP), default_timeout=30).run()
    at.selectbox(key='selected_match_id').set_value('11').run(); view(at, 'Tactical Episode Explorer — F2.3')
    button(at, 'Open local episode catalog').click().run()
    assert not at.exception and not at.error
    assert select(at, 'Quick filter').value == 'Defensive transitions'
    select(at, 'Select episode').select_index(0).run()
    select(at, 'Seconds before').set_value(2).run(); select(at, 'Seconds after').set_value(3).run()
    with patch('defensive_intelligence.episode_runtime.verified_source', side_effect=AssertionError('rescan')):
        button(at, 'Open in Match Replay').click().run()
        assert not at.exception and not at.error
        shared = at.session_state['_episode_selections']['11']
        assert shared['seconds_before'] == 2 and shared['seconds_after'] == 3
        button(at, 'Back to episode catalog').click().run()
        assert select(at, 'Seconds before').value == 2 and select(at, 'Select episode').value is not None
        select(at, 'Episode pose source').set_value('sample').run()
        button(at, 'Open in Body Pose Explorer').click().run()
        assert not at.exception and not at.error and len(at.get('plotly_chart')) == 1
        button(at, 'Back to episode catalog').click().run()
        select(at, 'Quick filter').set_value('Defensive blocks').run()
        assert any('No episodes match' in x.value for x in at.info)
        button(at, 'Reset filters').click().run()
        assert select(at, 'Quick filter').value == 'Defensive transitions'
    at.selectbox(key='selected_match_id').set_value('22').run()
    assert button(at, 'Open local episode catalog').disabled
    at.selectbox(key='selected_match_id').set_value('11').run()
    assert select(at, 'Seconds before').value == 2
    button(at, 'Clear episode selection').click().run()
    assert '11' not in at.session_state['_episode_selections'] and not at.exception
