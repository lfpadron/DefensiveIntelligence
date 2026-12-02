"""Authorized bounded real F3.4 cases after the sample geometry/integrity gate."""
import argparse
from collections import Counter
from contextlib import ExitStack
from dataclasses import replace
import itertools
import json
from pathlib import Path
import sys
import time
from typing import Any, cast
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from defensive_intelligence.catalog import cache_root, load_catalog, local_path, write_json_atomic
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.shape_runtime import ShapeRuntime
from defensive_intelligence.breakdown_runtime import BreakdownRuntime
from defensive_intelligence.readiness_runtime import ReadinessRuntime, implementation_hashes
from defensive_intelligence.readiness_contracts import ReadinessConfig
from defensive_intelligence.readiness_anchors import observed_anchor, historical_anchors, load_recovery
from defensive_intelligence.readiness_exports import export_readiness
from defensive_intelligence.readiness_graphics import orientation_svg, individual_figure, timeline_figure
from defensive_intelligence.pose_graphics import individual_svg, PoseView
from defensive_intelligence.episode_selection import EpisodeSelection
from defensive_intelligence.episode_catalog import selection_for_episode
from defensive_intelligence.defensive_contracts import timestamp
from defensive_intelligence.tracking_quality import peak_memory
from validate_readiness import independent


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('match_id'); parser.add_argument('parent_key'); parser.add_argument('recovery_key'); parser.add_argument('output', type=Path)
    args = parser.parse_args(); root = cache_root(); args.output.mkdir(parents=True, exist_ok=True)
    sample = json.loads((args.output/'sample-validation.json').read_text(encoding='utf-8'))
    sample_result = json.loads((root/'derived'/'defensive-readiness'/sample['analysis']/'analysis.json').read_text(encoding='utf-8'))
    assert sample['passed'] and all(sample['gates'].values()) and sample_result['identity']['implementation'] == implementation_hashes(), 'Current sample gate required'
    report: dict[str, Any] = dict(match_id=args.match_id, sample_gate=sample['analysis'], cases={}, matrix=[], independent=[], timings={})
    with ExitStack() as stack:
        for target in ('urllib.request.urlopen', 'defensive_intelligence.catalog.urlopen', 'defensive_intelligence.download.urlopen',
            'defensive_intelligence.tracking_download.urlopen', 'defensive_intelligence.pose_download.urlopen',
            'defensive_intelligence.pose_cache.ensure_cache', 'defensive_intelligence.pose_replay_engine.ensure_cache',
            'defensive_intelligence.replay_index.ensure_index', 'defensive_intelligence.replay_engine.ensure_index',
            'defensive_intelligence.pose_cache.pose_stream', 'defensive_intelligence.shape_runtime.calculate',
            'defensive_intelligence.breakdown_runtime.analyze_prepared', 'defensive_intelligence.recovery_runtime.calculate'):
            stack.enter_context(patch(target, side_effect=AssertionError('Forbidden full rescan, download, cache rebuild or historical reanalysis: '+target)))
        _, manifest, tree, _ = load_catalog(root)
        paths = {k: local_path(args.match_id, k, manifest, root) for k in ('match', 'tracking', 'events', 'phases', 'pose_sample', 'pose')}
        assert all(p is not None for p in paths.values())
        report['sources_before'] = {k: fingerprint(cast(Path, p)) for k, p in paths.items()}
        started = time.perf_counter(); shape = ShapeRuntime(args.match_id, manifest, tree, root)
        parent = BreakdownRuntime(shape).load(args.parent_key); recovery = load_recovery(root, args.recovery_key, parent)
        runtime = ReadinessRuntime(shape, manifest, tree, scope='full')
        report['timings']['initial_sources_and_indexes_seconds'] = time.perf_counter()-started
        report['historical'] = dict(parent_key=parent['cache_key'], recovery_key=recovery['cache_key'], compatible=True)
        anchors = historical_anchors(parent, recovery); cfg = ReadinessConfig(); selection = parent['selection']; team = parent['analyzed_team']
        prepared, _ = runtime.prepare(selection); initial = runtime.states[prepared[0]['ordinal']]
        defenders = sorted(p['player_id'] for p in initial['players'] if p['team_id'] == team and p['xy'] is not None)
        assert defenders
        def run(label, selected, anchor, fixed_team, players, config=cfg, export=False):
            print('START '+label, flush=True); start = time.perf_counter()
            result = runtime.analyze(selected, anchor, fixed_team, players, config)
            # Also populate raw visual observations when the derivative was reused from disk.
            runtime.prepare(selected); verification = independent(result, runtime); report['independent'].append(dict(case=label, **verification))
            case = dict(identity=result['cache_key'], anchor=anchor.plain(), window=result['window'], summary=result['summary'],
                players=result['by_player'], access=dict(runtime.last_access), seconds=time.perf_counter()-start)
            if export:
                t = time.perf_counter(); ordinal = min(result['by_frame'], key=lambda r: abs(r['clock_us']-anchor.clock_us))['ordinal'] if result['by_frame'] else None
                visuals = {}
                if ordinal is not None:
                    current = runtime.states[ordinal]; chosen = [r for r in result['by_frame'] if r['ordinal'] == ordinal]
                    visuals['orientation-map'] = orientation_svg(current, chosen)
                    player = next((p for p in current['players'] if p['player_id'] == players[0]), None)
                    if player: visuals['individual-pose'] = individual_svg(player, PoseView())
                    # Plotly serialization tests rendering against original states, including all joint axes.
                    render_start = time.perf_counter()
                    individual_figure(current, chosen[0]).to_json(); timeline_figure(result, players[0]).to_json()
                    case['figure_serialization_seconds'] = time.perf_counter()-render_start
                case['export_folder'] = str(export_readiness(result, root, visuals)); case['export_seconds'] = time.perf_counter()-t
            report['cases'][label] = case
            write_json_atomic(args.output/'full-validation-progress.json', dict(report, passed=False, progress_only=True))
            print('PASS '+label, flush=True); return result
        phase = next(p for p in shape.phases if p['index'] == parent['selection']['phase_id'] and p['period'] == parent['selection']['period'])
        official = observed_anchor(shape.xy, 'xy', phase['frame_start'], phase['period'], 'official_phase_start', 'Official phase start')
        first = run('A_phase4_defending_team', selection, official, team, defenders, export=True)
        report['population_basis'] = 'Fixed defenders with delivered XY in first authorized Pose observation; no roster substitution during analysis'
        candidate_ids = [c['candidate_id'] for c in parent['candidates']]
        for number, cid in enumerate(candidate_ids):
            for kind in ('breakdown_onset', 'breakdown_confirmation', 'breakdown_representative_peak', 'breakdown_end'):
                anchor = next(a for a in anchors if a.candidate_id == cid and a.kind == kind)
                run(('B' if number == 0 else 'C')+'_'+kind, selection, anchor, team, defenders[:3], export=kind == 'breakdown_representative_peak')
        for anchor in anchors:
            if anchor.kind.startswith('recovery_'): run('D_'+anchor.kind, selection, anchor, team, defenders[:3], export=True)
        assert not any(a.kind == 'recovery_confirmation' for a in anchors), 'Historical validation expectation, not a business rule'
        episodes = shape.data['episodes']
        episode = next(e for e in episodes if e['phase_id'] == 397 and e['period'] == 2)
        selected = selection_for_episode(episode, 0, 0); anchor = observed_anchor(shape.xy, 'xy', episode['start_frame'], 2, 'official_phase_start', 'Observed sample correspondence phase')
        ids = sorted(p for p, m in runtime.pose.players.items() if m['team_id'] == episode['defending_team'])[:3]
        run('E_phase397', selected, anchor, episode['defending_team'], ids, replace(cfg, post_seconds=5.2), export=True)
        sample_runtime = ReadinessRuntime(shape, manifest, tree, scope='sample'); sample_rows, _ = sample_runtime.prepare(sample_result['selection'])
        full_rows, _ = runtime.prepare(sample_result['selection']); full_by_frame = {r['frame']: r for r in full_rows}; matches = 0
        for row in sample_rows:
            a = sample_runtime.states[row['ordinal']]; b = runtime.states[full_by_frame[row['frame']]['ordinal']]
            assert a['clock_us'] == b['clock_us'] and a['period'] == b['period']
            assert [p['original'] for p in a['players']] == [p['original'] for p in b['players']]; matches += 1
        report['sample_full_correspondence'] = dict(exact_frames=matches, original_player_objects_identical=True, observed_phase=397)
        for category in ('high_block', 'medium_block', 'low_block'):
            e = next(e for e in episodes if e['defensive_phase'] == category and e['selectable'] and 1 <= (e['duration_seconds'] or 0) <= 15 and e['defending_team'] is not None)
            selected = selection_for_episode(e, 2, 3); anchor = observed_anchor(shape.xy, 'xy', e['start_frame'], e['period'], 'official_phase_start', category)
            ids = sorted(p for p, m in runtime.pose.players.items() if m['team_id'] == e['defending_team'])[:3]
            run('F_'+category, selected, anchor, e['defending_team'], ids)
        e = next(e for e in episodes if e['phase_id'] == 251 and e['period'] == 1)
        selected = selection_for_episode(e, 2, 0); anchor = observed_anchor(shape.xy, 'xy', e['start_frame'], 1, 'official_phase_start', 'Incomplete source boundary')
        ids = sorted(p for p, m in runtime.pose.players.items() if m['team_id'] == e['defending_team'])[:3]
        try:
            runtime.prepare(selected)
        except ValueError as exc:
            report['phase251_mapping_rejection'] = str(exc)
            # Source frames 75601/75602 have regressed clocks. Retain them as
            # anomalies, and explicitly select the consistent preceding window.
            bound = runtime.pose.index.frame_rows(1, 75600)[0]
            start = runtime.pose.index.frame_rows(1, bound['frame']-52)[0]
            selected = EpisodeSelection(args.match_id, 1, 251, 'pose', start['frame'], bound['frame'], timestamp(start['clock_us']), timestamp(bound['clock_us']))
            anchor = observed_anchor(runtime.pose, 'pose', bound['frame']-2, 1, 'explicit_frame', 'Consistent original Pose boundary before regressed clocks')
            report['phase251_anomalous_descriptors'] = [{k: r[k] for k in ('frame', 'period', 'clock_us', 'timestamp')} for r in runtime.pose.index.frames(1, 75600, 75603)]
        missing = run('G_incomplete_source', selected, anchor, e['defending_team'], ids)
        assert all(p['movement']['state'] in ('NOT_EVALUATED', 'CENSORED') for p in missing['by_player'])
        report['quality_counts'] = dict(no_joint_player_observations=sum(not r['anatomy']['available_joints'] for r in missing['by_frame']),
            empty_frames=sum(not s['players'] for s in runtime.states.values()),
            exact_sync=sum(r['synchronization']['status'] == 'verified' for r in first['by_frame']),
            pose_only=sum(r['synchronization']['status'] == 'pose_only' for r in first['by_frame']),
            detection_flag_differences=sum(bool((r['xy_comparison'] or {}).get('flag_difference')) for r in first['by_frame']))
        unassigned = runtime.pose.index.frames('unassigned', 0, 25)
        report['unassigned_boundary_observations'] = [dict(frame=r['frame'], clock_us=r['clock_us'], period=r['period'],
            players=len(runtime.pose.raw(r)['record']['player_data']), evaluability='No valid period/clock anchor; not analyzed') for r in unassigned]
        report['period_clock_overlap'] = {str(period): [{k: r[k] for k in ('frame', 'period', 'clock_us')} for r in
            runtime.pose.index.query('period=? AND clock_us=?', (str(period), 2_900_000_000))] for period in (1, 2)}
        t = time.perf_counter(); read_count = runtime.read_count
        for cid, window, magnitude in itertools.product(candidate_ids, (.2, .5, 1.0), (0.0, .02, .05)):
            anchor = next(a for a in anchors if a.candidate_id == cid and a.kind == 'breakdown_representative_peak')
            with patch.object(runtime.pose, 'state', side_effect=AssertionError('Matrix re-read original observation')):
                result = runtime.analyze(selection, anchor, team, defenders[:2], replace(cfg, angular_window=window, perturbation_m=magnitude))
            report['matrix'].append(dict(candidate=cid, configuration=result['configuration'], identity=result['cache_key'],
                summary=result['summary'], maxima={pattern: max((r['absolute_change'] for r in result['sensitivity'] if r['pattern'] == pattern and r['absolute_change'] is not None), default=None) for pattern in cfg.perturbation_patterns}, access=dict(runtime.last_access)))
        assert runtime.read_count == read_count; report['timings']['matrix_seconds'] = time.perf_counter()-t
        with patch.object(runtime.pose, 'state', side_effect=AssertionError('Reuse re-read')):
            runtime.analyze(selection, official, team, defenders, cfg)
            report['timings']['warm_reuse'] = dict(runtime.last_access)
        report['sources_after'] = {k: fingerprint(cast(Path, p)) for k, p in paths.items()}
        assert report['sources_before'] == report['sources_after']; report['original_unchanged'] = True
        report['peak_memory'] = peak_memory(); report['passed'] = True
        report['storage'] = {name: dict(files=len(files), size_bytes=sum(p.stat().st_size for p in files)) for name in
            ('defensive-readiness', 'defensive-readiness-exports', 'pose-replay', 'replay-index', 'defensive-recovery')
            for files in [[p for p in (root/'derived'/name).rglob('*') if p.is_file()]]}
        write_json_atomic(args.output/'full-validation.json', report)
        print(json.dumps(dict(passed=True, cases=len(report['cases']), matrix=len(report['matrix']), independent_checks=sum(r['checks'] for r in report['independent']), peak_memory=report['peak_memory'], timings=report['timings']), indent=2))


if __name__ == '__main__': main()
