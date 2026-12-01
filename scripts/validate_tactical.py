"""F2.3 local reference validation. No downloads, analytical reruns or index builders."""
import argparse
from contextlib import ExitStack
from dataclasses import asdict
from pathlib import Path
import sys
import time
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from streamlit.testing.v1 import AppTest
from defensive_intelligence.catalog import cache_root, load_catalog, write_json_atomic
from defensive_intelligence.episode_catalog import episode_summary, selection_for_episode
from defensive_intelligence.episode_exports import export_episodes
from defensive_intelligence.episode_filters import default_filters, filtered_catalog, quick_counts, sort_episodes
from defensive_intelligence.episode_runtime import EpisodeCatalog, window_details
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.tracking_quality import peak_memory


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('match_id'); parser.add_argument('output', type=Path)
    args = parser.parse_args(); root = cache_root(); args.output.mkdir(parents=True, exist_ok=True)
    matches, manifest, tree, _ = load_catalog(root)
    result = dict(match_id=args.match_id, timings={}, cases={}, constraints={})
    def timed(name, function):
        start = time.perf_counter(); value = function(); result['timings'][name] = time.perf_counter()-start; return value
    with ExitStack() as stack:
        blocked = ['catalog.get_bytes', 'download.urlopen', 'tracking_download.urlopen', 'pose_download.urlopen',
            'replay_index.ensure_index', 'pose_cache.ensure_cache', 'pose_pipeline.run_pose',
            'contextual_pipeline.run_contextual']
        forbidden = [stack.enter_context(patch('defensive_intelligence.'+name, side_effect=AssertionError(name))) for name in blocked]
        runtime = timed('initial_catalog_open', lambda: EpisodeCatalog(args.match_id, manifest, tree, root))
        before = {k: dict(v) for k, v in runtime.sources.items()}
        result['initial_catalog_metrics'] = runtime.metrics
        data = runtime.data; rows = data['episodes']; counts = quick_counts(rows)
        result['cases']['A'] = dict(total=len(rows), categories=data['categories'])
        assert len(rows) == 483 and len(data['categories']) == 8
        assert counts['Defensive transitions'] == 2 and counts['Transitions & quick breaks'] == 11 and counts['Defensive blocks'] == 321
        result['cases']['B_C_D'] = counts
        transitions = filtered_catalog(rows, default_filters())
        assert [(r['phase_id'], r['period'], r['start_frame'], r['end_frame']) for r in transitions] == [(4, 1, 281, 435), (50, 1, 5438, 5549)]
        reused = timed('persistent_catalog_reopen_with_verification', lambda: EpisodeCatalog(args.match_id, manifest, tree, root))
        assert reused.metrics['reused']; del reused
        # From here onward no source hash scans are permitted. Existing database verification is allowed once per index.
        scan = stack.enter_context(patch('defensive_intelligence.episode_runtime.verified_source', side_effect=AssertionError('source rescan')))
        timed('warm_catalog_reuse', lambda: runtime.unchanged())
        timed('filter', lambda: filtered_catalog(rows, default_filters()))
        timed('sort', lambda: sort_episodes(rows, 'Detection coverage', True))
        row = transitions[0]
        selection = timed('selection', lambda: selection_for_episode(row, 2, 3))
        timed('summary', lambda: episode_summary(data, row, 2, 3))
        xy = timed('initial_index_open_xy', lambda: runtime.engine('xy'))
        pose = timed('initial_cache_open_pose', lambda: runtime.engine('full'))
        xyrows, xm = timed('selected_xy_window', lambda: window_details(xy, selection))
        prows, pm = timed('selected_pose_window', lambda: window_details(pose, selection))
        assert (xm['base_records'], xm['records'], pm['base_records'], pm['records']) == (154, 204, 385, 510)
        timed('first_xy_frame', lambda: xy.state(xyrows[0]))
        timed('first_pose_frame', lambda: pose.state(prows[0]))
        result['cases']['E'] = dict(selection=asdict(selection), xy=xm, pose=pm)
        sample = runtime.engine('sample'); phase397 = next(r for r in rows if r['phase_id'] == 397)
        sample_rows, sample_meta = window_details(sample, selection_for_episode(phase397, 0, 0))
        assert len(sample_rows) == 309 and any('SCI-008' in s for s in phase397['qc_issues'])
        assert data['availability']['pose_sample']['declared_sample']['phase_index'] == 406
        result['cases']['F'] = dict(original_phase=397, declared_sample_phase=406, window=sample_meta, issues=phase397['qc_issues'])
        partial = [r for r in rows if r['xy_coverage'] is not None and r['xy_coverage'] < 1 or
                   r['pose_coverage'] is not None and r['pose_coverage'] < 1]
        assert partial
        result['cases']['G'] = dict(partial_count=len(partial), example=partial[0])
        # Dynamic nearest phase to the observed beginning of any period, with preserved original boundaries.
        candidates = []
        for bound in xy.index.periods():
            candidates += [(r['start_seconds']-bound['first_us']/1e6, r) for r in rows
                if str(r['period']) == bound['period'] and r['selectable'] and r['duration_seconds'] < 50]
        _, boundary = min(candidates, key=lambda pair: pair[0])
        brow, bm = window_details(xy, selection_for_episode(boundary, 10, 0))
        assert bm['clipped_before_seconds'] > 0 and {r['period'] for r in brow} == {str(boundary['period'])}
        result['cases']['H'] = dict(episode_id=boundary['episode_id'], window=bm)
        at = AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'), default_timeout=45).run()
        def select(label): return next(x for x in at.selectbox if x.label == label)
        def button(label): return next(x for x in at.button if x.label == label)
        def check(): assert not at.exception and not at.error, ([str(x) for x in at.exception], [x.value for x in at.error])
        at.selectbox(key='selected_match_id').set_value(args.match_id).run()
        at.segmented_control(key='main_view').set_value('Match Replay, Body Pose & Tactical Explorer').run()
        at.segmented_control(key='explorer_view').set_value('Tactical Episode Explorer — F2.3').run()
        state = at.session_state['_tactical'][args.match_id]; state['runtime'] = runtime; at.run(); check()
        select('Select episode').set_value(row['episode_id']).run()
        select('Seconds before').set_value(2).run(); select('Seconds after').set_value(3).run()
        # Both index opens now reuse prepared objects; navigation may read bounded selected frames only.
        index_scans = [stack.enter_context(patch('defensive_intelligence.'+name, side_effect=AssertionError(name)))
                       for name in ('replay_index.fingerprint', 'pose_cache.fingerprint', 'pose_cache.pose_stream')]
        timed('warm_ui_open_xy', lambda: button('Open in Match Replay').click().run()); check()
        assert at.session_state['_replays'][args.match_id]['episode_metadata']['records'] == 204
        timed('back_to_catalog', lambda: button('Back to episode catalog').click().run()); check()
        assert select('Seconds before').value == 2 and select('Select episode').value == row['episode_id']
        timed('warm_ui_open_pose', lambda: button('Open in Body Pose Explorer').click().run()); check()
        assert at.session_state['_pose_replays'][(args.match_id, 'full')]['episode_metadata']['records'] == 510
        assert at.get('plotly_chart')
        button('Next episode').click().run(); check()
        assert at.session_state['_episode_selections'][args.match_id]['phase_id'] == 50
        button('Previous episode').click().run(); check()
        button('Back to episode catalog').click().run(); check()
        select('Quick filter').set_value('Defensive blocks').run(); check()
        select('Sort episodes').set_value('Duration').run(); check()
        button('Reset filters').click().run(); check()
        no_data = next((str(m['id']) for m in matches if str(m['id']) != args.match_id), None)
        if no_data:
            at.selectbox(key='selected_match_id').set_value(no_data).run(); check()
            result['cases']['J'] = dict(match_id=no_data, open_disabled=button('Open local episode catalog').disabled)
            at.selectbox(key='selected_match_id').set_value(args.match_id).run(); check()
        result['cases']['I'] = dict(source_rescans=scan.call_count, index_scans=sum(m.call_count for m in index_scans),
            downloads_or_builds=sum(m.call_count for m in forbidden), previous_next=True, filter_sort=True, return_state=True)
        assert not scan.called and not any(m.called for m in index_scans+forbidden)
        folder = export_episodes(data, transitions, row, default_filters(), 2, 3, root, dict(xy=xm, full=pm))
        result['exports_relative_to_cache'] = folder.relative_to(root).as_posix()
        result['export_bytes'] = sum(p.stat().st_size for p in folder.iterdir())
        result['source_hashes_before'] = {k: s['sha256'] for k, s in before.items()}
        result['source_hashes_after'] = {k: fingerprint(p)['sha256'] for k, p in runtime.paths.items()}
        assert result['source_hashes_before'] == result['source_hashes_after']
        result['peak_memory'] = peak_memory(); result['passed'] = True
        result['methodology'] = 'perf_counter wall seconds, local Windows process, OS file cache not purged. Initial verification separated from warm session navigation. Peak includes AppTest and report parsing.'
        write_json_atomic(args.output/'tactical-validation.json', result)
        print('PASS', len(rows), 'phases;', counts, flush=True)
        print(result['timings'], result['peak_memory'], flush=True)


if __name__ == '__main__': main()
