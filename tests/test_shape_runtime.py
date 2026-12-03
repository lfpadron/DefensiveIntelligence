from dataclasses import replace
import json
from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from defensive_intelligence.episode_catalog import selection_for_episode
from defensive_intelligence.episode_selection import publish_episode
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.replay_engine import open_replay
from defensive_intelligence.shape_contracts import ShapeConfig
from defensive_intelligence.shape_runtime import ShapeRuntime
from defensive_intelligence.pose_replay_engine import verified_source
from test_contextual import contextual_inputs, contextual_metadata
from test_replay_app import setup_catalog, select
from test_app import APP, view


def local_runtime(inputs):
    root, manifest, tree, _ = inputs
    open_replay('11', manifest, tree, root)  # Fixture preparation only; F3.1 must never build.
    return ShapeRuntime('11', manifest, tree, root)


def test_runtime_only_four_sources_no_build_or_pose_reads(contextual_inputs, monkeypatch, tmp_path):
    root, manifest, tree, paths = contextual_inputs
    original = {k: fingerprint(p)['sha256'] for k, p in paths.items()}
    open_replay('11', manifest, tree, root)
    other = tmp_path/'different cwd'; other.mkdir(); monkeypatch.chdir(other)
    kinds = []
    def verify(mid, kind, *args):
        assert kind in ('match', 'tracking', 'events', 'phases'); kinds.append(kind)
        return verified_source(mid, kind, *args)
    with (patch('defensive_intelligence.shape_runtime.verified_source', side_effect=verify),
          patch('defensive_intelligence.replay_index.ensure_index', side_effect=AssertionError('No builder')),
          patch('defensive_intelligence.pose_cache.ensure_cache', side_effect=AssertionError('No Pose'))):
        runtime = ShapeRuntime('11', manifest, tree, root)
        selection = selection_for_episode(runtime.data['episodes'][0], 0, 0)
        bundle = runtime.analyze(selection, ShapeConfig())
        assert len(bundle['frames']) == 2 and runtime.metrics['pose_reads'] == 0
        reads = runtime.xy.index.reads
        assert runtime.analyze(selection, ShapeConfig()) is bundle and runtime.last_access['reused'] == 'memory'
        runtime.last_key = None; runtime.last_result = None
        again = runtime.analyze(selection, ShapeConfig())
        assert again['cache_key'] == bundle['cache_key'] and runtime.last_access['reused'] == 'disk'
        assert runtime.xy.index.reads == reads
        different = runtime.analyze(selection, ShapeConfig('User-selected team', 100))
        assert different['cache_key'] != bundle['cache_key']
    assert kinds == ['match', 'tracking', 'events', 'phases']
    assert {k: fingerprint(p)['sha256'] for k, p in paths.items()} == original


def test_missing_existing_index_never_builds(contextual_inputs):
    root, manifest, tree, _ = contextual_inputs
    with patch('defensive_intelligence.replay_index.ensure_index', side_effect=AssertionError('No builder')):
        with pytest.raises(ValueError, match='Existing XY index'): ShapeRuntime('11', manifest, tree, root)


def test_corrupt_derivative_and_changed_source(contextual_inputs):
    runtime = local_runtime(contextual_inputs)
    s = selection_for_episode(runtime.data['episodes'][0], 0, 0)
    bundle = runtime.analyze(s, ShapeConfig()); key = bundle['cache_key']
    path = runtime.root/'derived'/'defensive-shape'/key/'analysis.json'
    path.write_text('{}', encoding='utf-8'); runtime.last_key = None; runtime.last_result = None
    assert len(runtime.analyze(s, ShapeConfig())['frames']) == 2 and runtime.last_access['reused'] is None
    source = runtime.paths['events']; source.write_bytes(source.read_bytes()+b'\n')
    with pytest.raises(ValueError, match='changed'): runtime.analyze(s, ShapeConfig())


def test_app_shape_catalog_replay_roundtrip_and_visual_only_reuse(contextual_inputs, monkeypatch, tmp_path):
    root = setup_catalog(contextual_inputs); runtime = local_runtime(contextual_inputs)
    monkeypatch.chdir(tmp_path)
    with patch('defensive_intelligence.shape_ui.ShapeRuntime', return_value=runtime), \
         patch('defensive_intelligence.managed_runtime.ManagedShapeRuntime', return_value=runtime), \
         patch.object(runtime, 'analyze', wraps=runtime.analyze) as calculated:
        at = AppTest.from_file(str(APP), default_timeout=30).run()
        at.selectbox(key='selected_match_id').set_value('11').run()
        view(at, 'Tactical Episode Explorer — F2.3')
        next(b for b in at.button if b.label == 'Open catalog for Defensive Shape').click().run()
        assert not at.exception and calculated.call_count == 0
        row = runtime.data['episodes'][0]
        select(at, 'Select episode').set_value(row['episode_id']).run()
        next(b for b in at.button if b.label == 'Open Defensive Shape').click().run()
        assert at.segmented_control(key='main_view').value == '3 · Defensive Intelligence'
        select(at, 'Analyzed team mode').set_value('Phase defending team').run()
        next(b for b in at.button if b.label == 'Calculate defensive shape').click().run()
        assert not at.exception and not at.error and calculated.call_count == 1
        assert at.get('image')[0].value[0].startswith('data:image/svg+xml;base64,')
        bundle = at.session_state['_shapes']['11']['bundle']; reads = runtime.xy.index.reads
        select(at, 'Geometry population').set_value('detected_full_team').run()
        select(at, 'Temporal indicator').set_value('Observation coverage').run()
        select(at, 'Visual aggregation (seconds)').set_value(1).run()
        next(b for b in at.button if b.label == 'Next frame').click().run()
        assert not at.exception and calculated.call_count == 1 and runtime.xy.index.reads == reads
        for panel in ('Summary', 'Observation sensitivity', 'Context and quality', 'Exports'):
            at.segmented_control(key='shape_panel_11').set_value(panel).run(); assert not at.exception
        next(b for b in at.button if b.label == 'Export selected defensive shape').click().run()
        assert not at.exception and len(at.get('download_button')) == 8
        shared = dict(at.session_state['_episode_selections']['11'])
        filters = dict(at.session_state['_tactical']['11']['filters'])
        next(b for b in at.button if b.label == 'Open selection in Match Replay').click().run()
        assert not at.exception and at.segmented_control(key='explorer_view').value == 'Match Replay — F2.1'
        next(b for b in at.button if b.label == 'Back to episode catalog').click().run()
        assert not at.exception and at.session_state['_tactical']['11']['filters'] == filters
        assert at.session_state['_episode_selections']['11'] == shared
        assert bundle['selection']['seconds_before'] == bundle['selection']['seconds_after'] == 5


def test_app_missing_sources_no_automatic_work(catalog_fixture):
    at = AppTest.from_file(str(APP), default_timeout=20).run()
    at.selectbox(key='selected_match_id').set_value('11').run()
    at.segmented_control(key='main_view').set_value('3 · Defensive Intelligence').run()
    next(b for b in at.button if b.label == 'Open local XY inputs').click().run()
    assert not at.exception and at.error


def test_catalog_snapshot_is_historical_context_without_pose(contextual_inputs):
    from defensive_intelligence.catalog import write_json_atomic
    from defensive_intelligence.episode_runtime import digest
    from defensive_intelligence.shape_runtime import catalog_snapshot, source_identity
    runtime = local_runtime(contextual_inputs)
    sources = source_identity(runtime.sources)
    sources['pose'] = dict(sha256='historical-not-reverified', revision='old')
    identity = dict(match_id='11', sources=sources)
    folder = runtime.root/'derived'/'episode-catalog'/digest(identity); folder.mkdir(parents=True)
    write_json_atomic(folder/'catalog.json', runtime.data)
    write_json_atomic(folder/'manifest.json', dict(identity=identity, sha256=fingerprint(folder/'catalog.json')['sha256']))
    data, provenance = catalog_snapshot(runtime.root, '11', runtime.sources)
    assert data is not None and 'not opened or reverified' in provenance['scope']
    altered = {k: dict(v) for k, v in runtime.sources.items()}
    altered['tracking']['sha256'] = 'different'
    assert catalog_snapshot(runtime.root, '11', altered) == (None, None)
