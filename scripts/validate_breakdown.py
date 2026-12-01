"""Explicit local F3.2 cases, independent temporal verification and preservation."""
import argparse
from contextlib import ExitStack
from dataclasses import asdict, replace
import json
from math import isclose
from pathlib import Path
import sys
import time
from typing import Any, cast
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from defensive_intelligence.catalog import cache_root, load_catalog, local_path, write_json_atomic
from defensive_intelligence.contextual_contracts import clock_seconds
from defensive_intelligence.episode_catalog import selection_for_episode
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.shape_contracts import ShapeConfig, POPULATIONS, VALID
from defensive_intelligence.shape_runtime import ShapeRuntime
from defensive_intelligence.shape_graphics import shape_svg
from defensive_intelligence.breakdown_contracts import BreakdownConfig, ReferenceConfig, Threshold, INDICATORS
from defensive_intelligence.breakdown_runtime import BreakdownRuntime
from defensive_intelligence.breakdown_exports import export_breakdown
from defensive_intelligence.breakdown_graphics import timeline_figure
from defensive_intelligence.tracking_quality import peak_memory


def independent(bundle, result):
    """Direct clock filtering, sorted median and standalone run boundary calculation."""
    config = result['configuration']; ref = config['reference']
    pop = config['population']; origin = clock_seconds(bundle['selection']['start_timestamp'])
    expected = []; errors = []
    for i, frame in enumerate(bundle['frames']):
        t = frame['clock_us']/1e6; end = t if ref['mode'] == 'rolling' else origin
        start = end-ref['window_seconds']
        # Independent verification is deliberately limited to the continuous A/B/C cases.
        if i:
            previous = bundle['frames'][i-1]
            assert frame['clock_us']-previous['clock_us'] == 100_000 and frame['frame'] == previous['frame']+1
        decisions = []
        for threshold in config['thresholds']:
            metric = threshold['indicator']
            rows = [f for f in bundle['frames'] if start-1e-10 <= f['clock_us']/1e6 < end-1e-10
                and f['period'] == frame['period'] and f['populations'][pop]['statuses'][metric] in VALID] if t >= end-1e-10 else []
            values = sorted(f['populations'][pop]['metrics'][metric] for f in rows)
            enough = len(values) >= ref['min_frames'] and len(values)/(ref['window_seconds']*10) >= ref['min_coverage']
            actual = result['timeline'][i]['indicators'][metric]
            if enough and frame['populations'][pop]['statuses'][metric] in VALID:
                n = len(values); center = (values[(n-1)//2]+values[n//2])/2
                value = frame['populations'][pop]['metrics'][metric]; delta = value-center
                assert isclose(actual['reference'], center, rel_tol=1e-10, abs_tol=1e-9)
                assert isclose(actual['absolute'], delta, rel_tol=1e-10, abs_tol=1e-9)
                errors.append(abs(actual['absolute']-delta))
                hit = None if center == 0 and threshold['relative'] is not None else (
                    (threshold['absolute'] is None or delta > threshold['absolute']) and
                    (threshold['relative'] is None or delta/abs(center) > threshold['relative']))
            else: hit = None
            decisions.append(hit)
        if config['combination'] == 'ANY': hit = True if any(v is True for v in decisions) else None if any(v is None for v in decisions) else False
        else: hit = False if any(v is False for v in decisions) else None if any(v is None for v in decisions) else True
        assert hit is result['timeline'][i]['decision']; expected.append(hit)
    runs = []; first = None; confirmed = None
    for i in range(len(expected)+1):
        decision = expected[i] if i < len(expected) else None
        if decision is True:
            if first is None: first = i
            elapsed = (bundle['frames'][i]['clock_us']-bundle['frames'][first]['clock_us'])/1e6
            if confirmed is None and elapsed >= config['persistence_seconds']: confirmed = i
        elif first is not None:
            if confirmed is not None: runs.append((first, confirmed, i-1, i if decision is False else None))
            first = confirmed = None
    actual_runs = [(c['start_index'], c['confirmation_index'], c['last_index'], c['end_index']) for c in result['candidates']]
    assert runs == actual_runs
    return dict(compared_original_records=len(expected), numerical_comparisons=len(errors), maximum_absolute_error=max(errors, default=0),
        candidate_boundaries=runs, tolerance_absolute=1e-9, tolerance_relative=1e-10)


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('match_id'); parser.add_argument('output', type=Path)
    args = parser.parse_args(); root = cache_root(); args.output.mkdir(parents=True, exist_ok=True)
    report: dict[str, Any] = dict(match_id=args.match_id, cases={}, matrix=[], timings={}, constraints={})
    with ExitStack() as stack:
        guards = [stack.enter_context(patch('defensive_intelligence.'+name, side_effect=AssertionError(name))) for name in (
            'catalog.get_bytes', 'download.urlopen', 'tracking_download.urlopen', 'pose_download.urlopen',
            'replay_index.ensure_index', 'pose_cache.ensure_cache', 'pose_pipeline.run_pose',
            'contextual_pipeline.run_contextual', 'tracking_quality.analyze_tracking')]
        _, manifest, tree, _ = load_catalog(root)
        pose_paths = {local_path(args.match_id, kind, manifest, root) for kind in ('pose', 'pose_sample')}
        actual_open = Path.open
        def guarded_open(path, *a, **kw):
            if path in pose_paths or path.suffix in ('.zip', '.gz') or path.name == 'frames.sqlite': raise AssertionError('No Body Pose/archive access')
            return actual_open(path, *a, **kw)
        stack.enter_context(patch.object(Path, 'open', guarded_open))
        paths = {k: local_path(args.match_id, k, manifest, root) for k in ('match', 'tracking', 'events', 'phases')}
        assert all(p is not None and p.is_file() for p in paths.values()); paths = cast(dict[str, Path], paths)
        before = {k: fingerprint(p)['sha256'] for k, p in paths.items()}
        started = time.perf_counter(); shape = ShapeRuntime(args.match_id, manifest, tree, root)
        report['timings']['initial_xy_preparation_seconds'] = time.perf_counter()-started
        stack.enter_context(patch('defensive_intelligence.shape_runtime.verified_source', side_effect=AssertionError('Source rescan')))
        service = BreakdownRuntime(shape); rows = shape.data['episodes']; bundles = {}; results = {}
        fixed = BreakdownConfig(); rolling = replace(fixed, reference=ReferenceConfig(mode='rolling'))
        def run(label, row, config, before_seconds=0, after_seconds=0):
            selection = selection_for_episode(row, before_seconds, after_seconds)
            reads = shape.xy.index.reads; started = time.perf_counter()
            r = service.analyze(selection, ShapeConfig(), config); elapsed = time.perf_counter()-started
            b = service.bundle; assert b is not None
            folder = export_breakdown(r, root)
            results[label] = r; bundles[label] = b
            report['cases'][label] = dict(phase=row['phase_id'], period=row['period'], configuration=config.plain(),
                summary=r['summary'], candidates=[{k: c[k] for k in ('candidate_id', 'start_us', 'last_us', 'end_us', 'supported_seconds', 'end_known', 'truncated_right', 'warnings')} for c in r['candidates']],
                elapsed_seconds=elapsed, access=dict(service.last_access), performance=r['performance'], indexed_reads=shape.xy.index.reads-reads,
                export=str(folder.relative_to(root)), export_bytes=sum(p.stat().st_size for p in folder.iterdir()),
                identity=r['cache_key'], shape_identity=b['cache_key'])
            print(label, r['summary'], flush=True); return r
        phase = lambda number, period: next(r for r in rows if r['phase_id'] == number and r['period'] == period)
        a = run('A_phase4', phase(4, 1), fixed, 2, 3); assert len(bundles['A_phase4']['frames']) == 204
        run('B_phase50', phase(50, 1), rolling)
        for fraction in (.1, .5):
            run('B_sensitivity_'+str(fraction), phase(50, 1), replace(rolling,
                reference=ReferenceConfig(mode='rolling', window_seconds=3), thresholds=(Threshold('hull_area', relative=fraction),)))
        run('C_phase397', phase(397, 2), rolling)
        for category in ('high_block', 'medium_block', 'low_block'):
            row = next(r for r in rows if r['defensive_phase'] == category and r['selectable'] and 1 <= r['duration_seconds'] <= 40)
            run('D_'+category, row, rolling)
        e = run('E_incomplete', phase(251, 1), rolling)
        assert not e['candidates'] and e['summary']['status'] == 'NOT_EVALUATED'
        original = next(f for f in bundles['A_phase4']['frames'] if f['frame'] == 281)
        full = original['populations']['full_team']['metrics']['hull_area']; detected = original['populations']['detected_full_team']['metrics']['hull_area']
        assert isclose(full, 1577.7134, abs_tol=1e-8) and isclose(detected, 362.7824, abs_tol=1e-8)
        report['population_evidence'] = dict(frame=281, full_team_hull_area=full, detected_full_team_hull_area=detected,
            interpretation='Simultaneous population sensitivity, not temporal breakdown')
        selection = selection_for_episode(phase(4, 1), 2, 3)
        service.analyze(selection, ShapeConfig(), fixed); reads = shape.xy.index.reads
        # Geometry is now compatible and must never be calculated again during parameter/UI exploration.
        with patch('defensive_intelligence.shape_runtime.calculate', side_effect=AssertionError('Compatible geometry recalculated')), \
             patch.object(shape.xy.index, 'read', side_effect=AssertionError('Raw XY read during parameter change')):
            for mode in ('fixed', 'rolling'):
                for window in (1., 3., 5.):
                    for fraction in (.1, .2, .3, .5):
                        for persistence in (.5, 1., 2.):
                            config = replace(fixed, reference=ReferenceConfig(mode=mode, window_seconds=window),
                                thresholds=(Threshold('hull_area', relative=fraction),), persistence_seconds=persistence)
                            r = service.analyze(selection, ShapeConfig(), config)
                            report['matrix'].append(dict(mode=mode, window_seconds=window, relative=fraction, persistence=persistence,
                                **r['summary'], access=dict(service.last_access), identity=r['cache_key']))
                    print('matrix', mode, window, flush=True)
            for population in POPULATIONS:
                r = service.analyze(selection, ShapeConfig(), replace(fixed, population=population))
                report['population_evidence'][population] = r['summary']
            config = replace(fixed, thresholds=tuple(Threshold(m) for m in INDICATORS))
            all_indicators = service.analyze(selection, ShapeConfig(), config)
            report['all_indicators'] = dict(summary=all_indicators['summary'], identity=all_indicators['cache_key'])
            report['all_indicators']['independent'] = independent(bundles['A_phase4'], all_indicators)
            report['all_indicators']['candidates'] = all_indicators['candidates']
            report['all_indicators_export'] = str(export_breakdown(all_indicators, root).relative_to(root))
            selected = service.analyze(selection, ShapeConfig(), replace(fixed, reference=ReferenceConfig(mode='selected')))
            assert selected['summary'] == a['summary']
            service.analyze(selection, ShapeConfig(), fixed)
            service.analyze(selection, ShapeConfig(), fixed); report['timings']['warm_memory'] = dict(service.last_access)
            other = BreakdownRuntime(shape); other.analyze(selection, ShapeConfig(), fixed)
            report['timings']['warm_disk'] = dict(other.last_access)
            start = time.perf_counter(); timeline_figure(a, 'hull_area', 20)
            report['timings']['plotly_generation_seconds'] = time.perf_counter()-start
            start = time.perf_counter()
            for cursor in (20, 50, 80):
                svg = shape_svg(bundles['A_phase4'], cursor, 'outfield', ['Players', 'Centroid', 'Convex hull'])
            report['timings']['three_spatial_changes_seconds'] = time.perf_counter()-start
            (args.output/'phase4-selected-frame.svg').write_text(svg, encoding='utf-8')
        assert shape.xy.index.reads == reads
        report['independent'] = {label: independent(bundles[label], results[label]) for label in ('A_phase4', 'B_phase50', 'C_phase397')}
        after = {k: fingerprint(p)['sha256'] for k, p in paths.items()}; assert before == after
        report['original_hashes_before'] = before; report['original_hashes_after'] = after
        report['constraints'] = dict(no_transfers=all(g.call_count == 0 for g in guards), pose_reads=0,
            index_rebuilds=0, historical_quality_reruns=0, parameter_change_raw_reads=0, parameter_change_original_geometry_calculations=0)
        report['memory'] = peak_memory()
        report['timings']['scope'] = 'Derivative cold/warm explicitly labelled; OS cache not controlled; Python rendering is not browser FPS'
        write_json_atomic(args.output/'validation.json', report)
        print('PASS', len(report['matrix']), 'parameter scenarios; evidence', args.output, flush=True)


if __name__ == '__main__': main()
