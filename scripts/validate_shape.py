"""F3.1 real XY reference cases, independent maths, preservation and performance."""
import argparse
from contextlib import ExitStack
from dataclasses import replace
from itertools import combinations
import json
from math import sqrt, isclose
from pathlib import Path
from statistics import mean, median, pstdev
import sys
import time
from unittest.mock import patch
from typing import Any, cast

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from defensive_intelligence.catalog import cache_root, load_catalog, local_path, write_json_atomic
from defensive_intelligence.contextual_contracts import clock_seconds
from defensive_intelligence.episode_catalog import selection_for_episode
from defensive_intelligence.episode_selection import EpisodeSelection
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.shape_contracts import ShapeConfig, POPULATIONS, VALID
from defensive_intelligence.shape_runtime import ShapeRuntime
from defensive_intelligence.shape_graphics import shape_svg, temporal_figure, LAYERS
from defensive_intelligence.shape_exports import export_shape
from defensive_intelligence.shape_summaries import sensitivity
from defensive_intelligence.tracking_quality import peak_memory


def independent(points, ball):
    """Supporting-edge enumeration + unshifted shoelace, direct second moments/distances.

    Independent of monotone-chain hull and engine centroid-distance implementation.
    This check uses ordinary finite real-frame populations with nondegenerate hulls.
    """
    def distance(a, b): return sqrt(sum((a[i]-b[i])**2 for i in (0, 1)))
    def cross(a, b, p): return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])
    unique = list(set(tuple(p) for p in points)); edges = []
    for a in unique:
        for b in unique:
            if a == b: continue
            if all(cross(a, b, p) >= 0 for p in unique) and all(
                (p[0]-a[0])*(p[0]-b[0])+(p[1]-a[1])*(p[1]-b[1]) <= 0
                for p in unique if cross(a, b, p) == 0): edges.append((a, b))
    n = len(points); cx = sum(p[0] for p in points)/n; cy = sum(p[1] for p in points)/n
    radii = [distance(p, (cx, cy)) for p in points]; pairs = [distance(a, b) for a, b in combinations(points, 2)]
    nearest = [min(distance(a, b) for j, b in enumerate(points) if j != i) for i, a in enumerate(points)] if n > 1 else []
    depth = max(p[0] for p in points)-min(p[0] for p in points)
    width = max(p[1] for p in points)-min(p[1] for p in points)
    values = dict(width=width, depth=depth, rectangle_area=width*depth,
        hull_area=abs(sum(a[0]*b[1]-a[1]*b[0] for a, b in edges))/2,
        hull_perimeter=sum(distance(a, b) for a, b in edges), centroid_x=cx, centroid_y=cy,
        radius_mean=mean(radii), radius_median=median(radii), radius_max=max(radii),
        dispersion_rms=sqrt(sum(x*x+y*y for x, y in points)/n-cx*cx-cy*cy),
        dispersion_x=sqrt(sum(x*x for x, _ in points)/n-cx*cx),
        dispersion_y=sqrt(sum(y*y for _, y in points)/n-cy*cy))
    if pairs: values.update(pair_mean=mean(pairs), pair_median=median(pairs))
    if nearest:
        values.update(nearest_mean=mean(nearest), nearest_median=median(nearest), nearest_min=min(nearest),
                      nearest_max=max(nearest), nearest_sd=pstdev(nearest))
    if ball is not None:
        ordered = sorted(distance(p, ball) for p in points)
        values.update(ball_centroid=distance(ball, (cx, cy)), ball_nearest=ordered[0])
        if n > 1: values['ball_second'] = ordered[1]
    return values


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('match_id'); parser.add_argument('output', type=Path)
    args = parser.parse_args(); root = cache_root(); args.output.mkdir(parents=True, exist_ok=True)
    result: dict[str, Any] = dict(match_id=args.match_id, cases={}, independent_checks=[], timings={}, constraints={})
    with ExitStack() as stack:
        blocked = ['catalog.get_bytes', 'download.urlopen', 'tracking_download.urlopen', 'pose_download.urlopen',
            'replay_index.ensure_index', 'pose_cache.ensure_cache', 'pose_pipeline.run_pose',
            'contextual_pipeline.run_contextual', 'tracking_quality.analyze_tracking']
        guards = [stack.enter_context(patch('defensive_intelligence.'+name, side_effect=AssertionError(name))) for name in blocked]
        _, manifest, tree, _ = load_catalog(root)
        pose_paths = {local_path(args.match_id, kind, manifest, root) for kind in ('pose', 'pose_sample')}
        actual_open = Path.open; opened = set()
        def guarded_open(path, *a, **kw):
            if path in pose_paths or path.suffix in ('.zip', '.gz') or path.name == 'frames.sqlite':
                raise AssertionError('F3.1 must not read Body Pose/archive: '+path.name)
            opened.add(path)
            return actual_open(path, *a, **kw)
        stack.enter_context(patch.object(Path, 'open', guarded_open))
        paths = {k: local_path(args.match_id, k, manifest, root) for k in ('match', 'tracking', 'events', 'phases')}
        assert all(p is not None and p.is_file() for p in paths.values())
        paths = cast(dict[str, Path], paths)
        before = {k: fingerprint(p)['sha256'] for k, p in paths.items()}
        start = time.perf_counter(); runtime = ShapeRuntime(args.match_id, manifest, tree, root)
        result['timings']['initial_preparation_seconds'] = time.perf_counter()-start
        result['initial_preparation'] = runtime.metrics
        no_rescan = stack.enter_context(patch('defensive_intelligence.shape_runtime.verified_source', side_effect=AssertionError('Source rescan')))
        rows = runtime.data['episodes']; bundles = {}; exports = {}
        def run(label, selection, config=ShapeConfig()):
            started = time.perf_counter(); b = runtime.analyze(selection, config)
            result['timings'][label] = dict(runtime.last_access, elapsed_seconds=time.perf_counter()-started,
                **{k: v for k, v in b['performance'].items() if k != 'per_frame_seconds'},
                frame_seconds_mean=mean(b['performance']['per_frame_seconds']) if b['frames'] else None,
                frame_seconds_max=max(b['performance']['per_frame_seconds']) if b['frames'] else None)
            start = time.perf_counter(); folder = export_shape(b, root)
            exports[label] = str(folder.relative_to(root)); result['timings'][label]['export_seconds'] = time.perf_counter()-start
            result['cases'][label] = dict(selection=b['selection'], fixed_team=b['analyzed_team'], window=b['window'],
                summary=[s for s in b['summary'] if s['zone'] == 'all'],
                quality_first=b['frames'][0]['populations']['full_team']['quality'] if b['frames'] else None)
            bundles[label] = b; print(label, len(b['frames']), 'frames', flush=True)
            return b
        def phase(index): return next(r for r in rows if r['phase_id'] == index)
        a = run('A', selection_for_episode(phase(4), 0, 0)); assert len(a['frames']) == 154
        run('B', selection_for_episode(phase(50), 0, 0))
        run('C', selection_for_episode(phase(397), 0, 0))
        result['cases']['C']['historical_issues'] = phase(397)['qc_issues']
        assert any('SCI-008' in s for s in phase(397)['qc_issues'])
        for category in ('high_block', 'medium_block', 'low_block'):
            row = next(r for r in rows if r['defensive_phase'] == category and r['selectable'] and 1 < r['duration_seconds'] < 40)
            run('D_'+category, selection_for_episode(row, 0, 0))
        e = run('E', selection_for_episode(phase(251), 0, 0))
        assert len(e['frames']) == 2
        assert any(not f['populations']['full_team']['geometry'] for f in e['frames'])
        f = run('F', selection_for_episode(phase(4), 2, 3))
        assert len(f['frames']) == 204 and {v['analyzed_team'] for v in f['frames']} == {a['analyzed_team']}
        # Pick an empty original indexed record already encountered in E. No match scan.
        empty = next(v for v in e['frames'] if not v['populations']['full_team']['players'] and v['ball']['xy'] is None)
        start = clock_seconds(empty['timestamp']); end = start+.1
        end_time = f'{int(end//3600):02d}:{int(end%3600//60):02d}:{end%60:06.3f}'
        custom = EpisodeSelection(args.match_id, empty['period'], None, 'xy', empty['frame'], empty['frame']+1, empty['timestamp'], end_time)
        g = run('G', custom, ShapeConfig('User-selected team', a['analyzed_team']))
        assert g['frames'] and all(not r['geometry'] and all(v is None for v in r['metrics'].values())
                                  for frame in g['frames'] for r in frame['populations'].values())
        mixed = next(v for b in bundles.values() for v in b['frames'] if v['populations']['full_team']['quality']['detected']
                     and v['populations']['full_team']['quality']['extrapolated'])
        result['cases']['H'] = dict(frame=mixed['frame'], period=mixed['period'], differences=sensitivity(mixed),
            populations={p: mixed['populations'][p]['quality'] for p in POPULATIONS})
        for label in ('A', 'B', 'C', 'D_high_block', 'D_medium_block', 'D_low_block'):
            b = bundles[label]
            for i in sorted({0, len(b['frames'])//2, len(b['frames'])-1}):
                frame = b['frames'][i]
                for pop in POPULATIONS:
                    r = frame['populations'][pop]
                    if r['geometry'].get('hull_kind') != 'polygon': continue
                    values = independent([p['xy'] for p in r['players']], frame['ball']['xy']); differences = {}
                    for metric, value in values.items():
                        if r['statuses'][metric] not in VALID: continue
                        actual = r['metrics'][metric]; differences[metric] = abs(value-actual)
                        assert isclose(value, actual, rel_tol=1e-10, abs_tol=1e-8), (label, frame['frame'], pop, metric, actual, value)
                    result['independent_checks'].append(dict(case=label, frame=frame['frame'], population=pop, differences=differences))
        # Warm memory and on-disk reuse, followed by visualization only.
        selection = selection_for_episode(phase(4), 2, 3)
        runtime.analyze(selection, ShapeConfig()); reads = runtime.xy.index.reads
        runtime.analyze(selection, ShapeConfig()); result['timings']['warm_memory'] = dict(runtime.last_access)
        runtime.last_key = None; runtime.last_result = None
        runtime.analyze(selection, ShapeConfig()); result['timings']['warm_disk'] = dict(runtime.last_access)
        start = time.perf_counter()
        for layers in (LAYERS, ('Players',), ('Centroid', 'Convex hull')): shape_svg(f, 0, 'full_team', layers)
        result['timings']['three_layer_changes_seconds'] = time.perf_counter()-start
        start = time.perf_counter()
        for i in range(min(20, len(f['frames']))): shape_svg(f, i, 'full_team')
        result['timings']['twenty_frame_navigation_seconds'] = time.perf_counter()-start
        assert runtime.xy.index.reads == reads
        for name, b in [('phase4-full-team', a), ('phase4-outfield', a), ('phase251-empty', g)]:
            population = 'outfield' if 'outfield' in name else 'full_team'
            (args.output/(name+'.svg')).write_text(shape_svg(b, 0, population), encoding='utf-8')
        assert no_rescan.call_count == 0 and all(g.call_count == 0 for g in guards)
        after = {k: fingerprint(p)['sha256'] for k, p in paths.items()}
        assert before == after
        result.update(exports=exports, hashes_before=before, hashes_after=after, peak_memory=peak_memory(),
            constraints=dict(no_downloads=True, no_index_builds=True, no_historical_analyses=True, no_pose_reads=True,
                originals_unchanged=True, no_source_rescans_during_analysis=True, visual_only_indexed_reads=0), passed=True)
        write_json_atomic(args.output/'validation.json', result)
        print('PASS', len(result['independent_checks']), 'independent population/frame checks', flush=True)


if __name__ == '__main__': main()
