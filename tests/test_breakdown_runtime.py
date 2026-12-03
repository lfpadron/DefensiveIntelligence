import json
from pathlib import Path
from typing import cast
from unittest.mock import patch
from dataclasses import replace

import pytest
from streamlit.testing.v1 import AppTest

from defensive_intelligence.catalog import local_path
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.provenance import record_event, source_descriptor
from defensive_intelligence.replay_engine import open_replay
from defensive_intelligence.shape_runtime import ShapeRuntime
from defensive_intelligence.shape_contracts import ShapeConfig
from defensive_intelligence.episode_catalog import selection_for_episode
from defensive_intelligence.breakdown_runtime import BreakdownRuntime
from defensive_intelligence.breakdown_contracts import BreakdownConfig, Threshold
from defensive_intelligence.breakdown_navigation import shape_view, publish_for_view
from defensive_intelligence.defensive_contracts import candidate_selection, shape_envelope
from defensive_intelligence.breakdown_graphics import timeline_figure
from test_breakdown import synthetic
from test_contextual import write_csv, event, phase, frame
from test_replay_app import setup_catalog, select
from test_app import APP, view


@pytest.fixture
def breakdown_inputs(tmp_path):
    root = tmp_path/'external cache'; manifest = {}; tree = {'_source': {'revision': 'a'*40, 'revision_type': 'commit'}, 'tree': []}
    paths = {k: local_path('11', k, manifest, root) for k in ('match', 'tracking', 'events', 'phases')}
    assert all(p is not None for p in paths.values()); paths = cast(dict[str, Path], paths)
    paths['match'].parent.mkdir(parents=True)
    metadata = dict(id=11, pitch_length=105, pitch_width=68, home_team=dict(id=10), away_team=dict(id=20),
        match_periods=[dict(period=1, name='period_1', start_frame=0, end_frame=60)],
        players=[dict(id=i, team_id=10, short_name=str(i), number=i,
            player_role=dict(name='Goalkeeper' if i == 1 else 'Centre back', acronym='GK' if i == 1 else 'CB', position_group='Other' if i == 1 else 'Central Defender'),
            playing_time=dict(by_period=[dict(name='period_1', start_frame=0, end_frame=59)])) for i in range(1, 6)])
    paths['match'].write_text(json.dumps(metadata), encoding='utf-8')
    write_csv(paths['events'], [event(team_id='10')])
    write_csv(paths['phases'], [phase(index='4', frame_start='20', frame_end='60', time_start='00:02.0', time_end='00:06.0', team_in_possession_id='20')])
    original = synthetic(); records = []
    for f in original['frames']:
        ps = [dict(player_id=p['player_id'], x=p['xy'][0], y=p['xy'][1], is_detected=True) for p in f['populations']['full_team']['players']]
        records.append(frame(f['frame'], ps=ps))
    paths['tracking'].write_text('\n'.join(json.dumps(r) for r in records), encoding='utf-8')
    for path in paths.values():
        observed = fingerprint(path)
        tree['tree'].append(dict(path=path.relative_to(root).as_posix(), type='blob', size=observed['size_bytes'], sha=observed['git_blob_sha1']))
    source = source_descriptor('11', 'tracking', manifest, tree); source['expected'] = fingerprint(paths['tracking'])
    record_event(paths['tracking'].relative_to(root).as_posix(), root, source, {'status': 'PASS'}, event='download')
    open_replay('11', manifest, tree, root)  # Fixture setup only.
    return root, manifest, tree, paths


def prepared(inputs):
    root, manifest, tree, _ = inputs
    runtime = ShapeRuntime('11', manifest, tree, root)
    selection = selection_for_episode(runtime.data['episodes'][0], 2, 0)
    return runtime, selection


def test_runtime_disk_memory_parameter_reuse_no_original_rescan(breakdown_inputs, monkeypatch, tmp_path):
    shape, selection = prepared(breakdown_inputs); bundle = shape.analyze(selection, ShapeConfig()); reads = shape.xy.index.reads
    engine = BreakdownRuntime(shape)
    with patch('defensive_intelligence.shape_temporal.calculate', side_effect=AssertionError('Geometry recalculation')), \
         patch('defensive_intelligence.shape_runtime.calculate', side_effect=AssertionError('Geometry recalculation')), \
         patch.object(shape.xy.index, 'read', side_effect=AssertionError('Raw XY read')), \
         patch('defensive_intelligence.shape_runtime.verified_source', side_effect=AssertionError('Full source hash rescan')):
        result = engine.analyze(selection, ShapeConfig(), BreakdownConfig())
        assert result['candidates'] and engine.last_access['shape_reused'] == 'memory'
        assert engine.analyze(selection, ShapeConfig(), BreakdownConfig()) is result and engine.last_access['reused'] == 'memory'
        changed = engine.analyze(selection, ShapeConfig(), BreakdownConfig(thresholds=(Threshold('hull_area', relative=.3),)))
        assert changed['performance']['references_reused']
        another = BreakdownRuntime(shape)
        again = another.analyze(selection, ShapeConfig(), BreakdownConfig())
        assert again['cache_key'] == result['cache_key'] and another.last_access['reused'] == 'disk'
        assert result['cache_key'] in another.saved()
        elsewhere = tmp_path/'other cwd'; elsewhere.mkdir(); monkeypatch.chdir(elsewhere)
        loaded = another.load(result['cache_key']); assert loaded['summary'] == result['summary']
        assert another.bundle is not None and another.bundle['cache_key'] == bundle['cache_key'] and shape.xy.index.reads == reads


def test_corrupt_saved_result_rejected_and_sources_preserved(breakdown_inputs):
    shape, selection = prepared(breakdown_inputs); engine = BreakdownRuntime(shape)
    before = {k: fingerprint(p)['sha256'] for k, p in shape.paths.items()}
    result = engine.analyze(selection, ShapeConfig(), BreakdownConfig())
    path = shape.root/'derived'/'defensive-breakdown'/result['cache_key']/'analysis.json'
    path.write_bytes(b'{}')
    with pytest.raises(ValueError, match='checksum'): engine.load(result['cache_key'])
    assert before == {k: fingerprint(p)['sha256'] for k, p in shape.paths.items()}


def test_candidate_shape_subset_navigation_bounds_and_graph_no_recalculation(breakdown_inputs):
    shape, selection = prepared(breakdown_inputs); engine = BreakdownRuntime(shape)
    r = engine.analyze(selection, ShapeConfig(), BreakdownConfig()); c = r['candidates'][0]
    contract = shape_envelope(engine.bundle)
    assert contract['product'] == 'Defensive Shape' and contract['frame_domain'] == 'xy' and contract['schema_version'] == '1.0.0'
    s = candidate_selection(r, c); reads = shape.xy.index.reads
    with patch('defensive_intelligence.shape_population.geometry', side_effect=AssertionError('Geometry recalculation')):
        subset = shape_view(engine.bundle, s, shape)
        assert len(subset['frames']) == 20 and subset['selection']['phase_id'] is None
        assert subset['configuration'] == dict(team_mode='User-selected team', team_id=10)
        for cursor in (0, 20, 59): assert len(timeline_figure(r, 'hull_area', cursor).data) >= 3
    assert shape.xy.index.reads == reads
    state = {}; model = {}
    with pytest.raises(ValueError, match='margins exceed'): publish_for_view(state, model, r, c, 10, 10)
    assert state == {}


def click(at, label):
    next(b for b in at.button if b.label == label).click().run()
    assert not at.exception, at.exception


def test_app_candidate_roundtrip_parameters_exports_and_reset(breakdown_inputs):
    setup_catalog(breakdown_inputs); shape, _ = prepared(breakdown_inputs)
    with patch('defensive_intelligence.shape_ui.ShapeRuntime', return_value=shape), \
         patch('defensive_intelligence.managed_runtime.ManagedShapeRuntime', return_value=shape), \
         patch.object(shape, 'analyze', wraps=shape.analyze) as geometry:
        at = AppTest.from_file(str(APP), default_timeout=30).run()
        at.selectbox(key='selected_match_id').set_value('11').run(); view(at, 'Tactical Episode Explorer — F2.3')
        click(at, 'Open catalog for Defensive Shape')
        select(at, 'Select episode').set_value(shape.data['episodes'][0]['episode_id']).run()
        at.button(key='official_open_breakdown').click().run()
        assert not at.exception and geometry.call_count == 0
        click(at, 'Detect breakdown candidates')
        model = at.session_state['_breakdowns']['11']; r = model['result']; reads = shape.xy.index.reads
        assert r['summary']['candidates'] == 1 and geometry.call_count == 1
        click(at, 'Confirmation'); assert not at.error
        at.multiselect(key='breakdown_layers_11').set_value(['Players', 'Centroid']).run()
        assert not at.exception and shape.xy.index.reads == reads and geometry.call_count == 1
        click(at, 'Open in Match Replay')
        shared = dict(at.session_state['_episode_selections']['11']); assert shared['phase_id'] is None
        click(at, 'Open candidate in Defensive Shape')
        assert at.segmented_control(key='defensive_view').value == 'Defensive Shape — F3.1'
        assert not at.error and len(at.get('image')) == 1 and geometry.call_count == 1
        click(at, 'Back to Defensive Breakdown')
        assert at.session_state['_episode_selections']['11'] == shared
        at.segmented_control(key='breakdown_panel_11').set_value('Exports').run(); click(at, 'Export selected candidate')
        assert len(at.get('download_button')) == 9
        click(at, 'Back to Tactical Episode Explorer'); assert at.session_state['_tactical']['11']['selected'] == shape.data['episodes'][0]['episode_id']
        click(at, 'Review derived analysis'); assert not at.error
        click(at, 'Reset exploration parameters')
        assert select(at, 'Analysis population').value == 'outfield' and geometry.call_count == 1


def test_app_no_automatic_analysis_and_missing_local_inputs(catalog_fixture):
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    at.selectbox(key='selected_match_id').set_value('11').run()
    at.segmented_control(key='main_view').set_value('3 · Defensive Intelligence').run()
    at.segmented_control(key='defensive_view').set_value('Defensive Breakdown — F3.2').run()
    assert not at.exception and not at.get('image')
    click(at, 'Open local XY inputs'); assert at.error
