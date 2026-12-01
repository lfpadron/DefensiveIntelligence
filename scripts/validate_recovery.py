"""Explicit local F3.3 validation, independent arithmetic and source preservation."""
import argparse
from contextlib import ExitStack
from dataclasses import replace
import itertools
import json
from math import isclose
from pathlib import Path
import sys
import time
from unittest.mock import patch
from typing import Any, cast
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from defensive_intelligence.catalog import cache_root, load_catalog, local_path, write_json_atomic
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.shape_runtime import ShapeRuntime
from defensive_intelligence.shape_contracts import VALID, POPULATIONS
from defensive_intelligence.breakdown_runtime import BreakdownRuntime
from defensive_intelligence.recovery_runtime import RecoveryRuntime
from defensive_intelligence.recovery_contracts import RecoveryConfig
from defensive_intelligence.recovery_exports import export_recovery
from defensive_intelligence.recovery_graphics import timeline_figure
from defensive_intelligence.shape_graphics import shape_svg, DEFAULT_LAYERS
from defensive_intelligence.tracking_quality import peak_memory


def independent(bundle, output):
    """Standalone sorted reference, arithmetic and elapsed-run calculation.

    This verifier targets the continuous real phase-4 window, independently of
    production band, metric, run, anchor and censoring functions.
    """
    errors = []; assertions = 0; config = output['configuration']
    def check(actual, expected):
        nonlocal assertions
        assertions += 1
        if expected is None: assert actual is None
        else:
            assert isclose(actual, expected, abs_tol=1e-9, rel_tol=1e-10), (actual, expected)
            errors.append(abs(actual-expected))
    for c in output['candidates']:
        pop = c['population']; ref = c['reference']; original = c['original_candidate']; expected_runs = []
        start = None; confirm = None; previous = None; first_return = None; first_confirmation = None
        decisions = []
        for row in c['timeline']:
            now = bundle['frames'][row['frame_index']]; booleans = []
            for metric, evidence in row['indicators'].items():
                vals = sorted(f['populations'][pop]['metrics'][metric] for f in bundle['frames']
                    if ref['requested_start_us'] <= f['clock_us'] < ref['requested_end_us']
                    and f['populations'][pop]['statuses'][metric] in VALID)
                n = len(vals); median = (vals[(n-1)//2]+vals[n//2])/2
                check(evidence['reference'], median)
                d = abs(median)*config['tolerance'] if config['tolerance_mode'] == 'relative' else config['tolerance']
                upper = median+d; lower = median-d if config['band'] == 'symmetric' else None
                check(evidence['upper'], upper); check(evidence['lower'], lower)
                v = now['populations'][pop]['metrics'][metric]; peak = original['peaks'][metric]
                check(evidence['magnitude'], peak['value']-v)
                denominator = peak['value']-median
                check(evidence['proportion'], 100*(peak['value']-v)/denominator if denominator else None)
                check(evidence['residual'], v-median)
                elapsed = (row['clock_us']-peak['clock_us'])/1e6
                check(evidence['rate'], (peak['value']-v)/elapsed if elapsed > 0 else None)
                booleans.append(v <= upper and (lower is None or v >= lower))
            decision = any(booleans) if config['combination'] == 'ANY' else all(booleans)
            assert decision is row['decision']; decisions.append(decision)
            if previous is not None:
                assert now['clock_us']-previous['clock_us'] == 100_000 and now['frame']-previous['frame'] == 1
            if decision:
                if start is None: start = row
                if first_return is None: first_return = row
                if confirm is None and now['clock_us']-start['clock_us'] >= round(config['persistence_seconds']*1e6):
                    confirm = row
                    if first_confirmation is None: first_confirmation = row
            elif start:
                assert previous is not None
                expected_runs.append((start['frame_index'], confirm['frame_index'] if confirm else None, previous['frame_index']))
                start = confirm = None
            previous = row
        if start:
            assert previous is not None
            expected_runs.append((start['frame_index'], confirm['frame_index'] if confirm else None, previous['frame_index']))
        assert expected_runs == [(r['start_index'], r['confirmation_index'], r['last_index']) for r in c['intervals']]
        for name, index_field in [('onset', 'start_index'), ('candidate_confirmation', 'confirmation_index'), ('representative_peak', 'peak_index'), ('candidate_end', 'end_index')]:
            idx = original[index_field]
            expected = (first_return['clock_us']-bundle['frames'][idx]['clock_us'])/1e6 if first_return and idx is not None else None
            check(c['summary']['seconds_from_'+name+'_to_first_return'], expected)
        check(c['summary']['seconds_to_confirmed_stability'], (first_confirmation['clock_us']-c['window']['start_us'])/1e6 if first_confirmation else None)
        censored = c['window']['effective_end_us'] < c['window']['requested_end_us']
        assert ('CENSORED_BY_SELECTION_LIMIT' in c['summary']['censoring']) == censored
        expected_state = ('RECOVERY_CRITERION_MET' if first_confirmation else 'RETURN_OBSERVED_NOT_CONFIRMED' if first_return
            else 'CENSORED_BY_SELECTION_LIMIT' if censored else 'RECOVERY_NOT_OBSERVED_WITHIN_WINDOW')
        assert c['summary']['status'] == expected_state
        for actual, expected in zip(c['intervals'], expected_runs):
            check(actual['stability_seconds'], (bundle['frames'][expected[2]]['clock_us']-bundle['frames'][expected[0]]['clock_us'])/1e6)
    return dict(numerical_comparisons=assertions, maximum_absolute_error=max(errors, default=0), absolute_tolerance=1e-9, relative_tolerance=1e-10,
        exact_decisions_runs_states_censoring=True)


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('match_id'); parser.add_argument('historical', type=Path); parser.add_argument('output', type=Path)
    args = parser.parse_args(); root = cache_root(); args.output.mkdir(parents=True, exist_ok=True)
    historical = json.loads(args.historical.read_text(encoding='utf-8'))
    assert historical['match_id'] == args.match_id
    report: dict[str, Any] = dict(match_id=args.match_id, cases={}, matrix=[], timings={}, independent=[])
    with ExitStack() as stack:
        guards = [stack.enter_context(patch('defensive_intelligence.'+name, side_effect=AssertionError(name))) for name in (
            'catalog.get_bytes', 'download.urlopen', 'tracking_download.urlopen', 'pose_download.urlopen', 'replay_index.ensure_index',
            'pose_cache.ensure_cache', 'pose_pipeline.run_pose', 'contextual_pipeline.run_contextual', 'tracking_quality.analyze_tracking')]
        _, manifest, tree, _ = load_catalog(root); actual_open = Path.open
        pose_paths = {local_path(args.match_id, k, manifest, root) for k in ('pose', 'pose_sample')}
        def guarded(path, *a, **kw):
            if path in pose_paths or path.suffix in ('.zip', '.gz') or path.name == 'frames.sqlite': raise AssertionError('Body Pose/archive access')
            return actual_open(path, *a, **kw)
        stack.enter_context(patch.object(Path, 'open', guarded))
        paths = {k: local_path(args.match_id, k, manifest, root) for k in ('match', 'tracking', 'events', 'phases')}
        assert all(p is not None and p.is_file() for p in paths.values()); paths = cast(dict[str, Path], paths)
        before = {k: fingerprint(p)['sha256'] for k, p in paths.items()}
        t = time.perf_counter(); shape = ShapeRuntime(args.match_id, manifest, tree, root)
        report['timings']['xy_inputs_seconds'] = time.perf_counter()-t
        breakdown = BreakdownRuntime(shape); service = RecoveryRuntime(breakdown)
        key = historical['all_indicators']['identity']; parent = service.load_parent(key)
        assert parent['candidates'] == historical['all_indicators']['candidates']
        assert len(parent['configuration']['thresholds']) == 16
        assert parent['configuration']['combination'] == 'ANY'
        assert parent['configuration']['reference']['window_seconds'] == 1
        assert parent['configuration']['persistence_seconds'] == .5
        assert all(t['relative'] == .2 for t in parent['configuration']['thresholds'])
        report['parent_analysis'] = key; report['parent_configuration'] = parent['configuration']
        ids = [c['candidate_id'] for c in parent['candidates']]; authorized = parent['selection']
        for name in ('shape_runtime.verified_source', 'recovery_runtime.calculate', 'shape_runtime.calculate', 'breakdown_runtime.analyze_prepared'):
            stack.enter_context(patch('defensive_intelligence.'+name, side_effect=AssertionError('Unexpected calculation/rescan '+name)))
        stack.enter_context(patch.object(shape.xy.index, 'read', side_effect=AssertionError('Raw XY read')))
        cfg = RecoveryConfig(); default = service.analyze(key, ids, cfg, authorized); bundle = service.bundle
        report['cases']['A_B'] = {c['candidate_id']: dict(summary=c['summary'], window=c['window'], metrics=c['metrics']) for c in default['candidates']}
        report['timings']['first_recovery'] = dict(service.last_access)
        report['independent'].append(independent(bundle, default))
        t = time.perf_counter()
        for tolerance, persistence, rule in itertools.product((.05, .1, .15, .2), (.5, 1, 2, 3), ('ALL', 'ANY')):
            r = service.analyze(key, ids, replace(cfg, tolerance=tolerance, persistence_seconds=persistence, combination=rule), authorized)
            report['matrix'].append(dict(configuration=r['configuration'], identity=r['cache_key'],
                candidates=[dict(candidate_id=c['candidate_id'], **c['summary']) for c in r['candidates']], access=dict(service.last_access)))
            report['independent'].append(independent(service.bundle, r))
        report['timings']['matrix_seconds'] = time.perf_counter()-t
        for horizon in (3, 5, 10, 15):
            r = service.analyze(key, ids, replace(cfg, horizon_seconds=horizon), authorized)
            report['cases']['H_'+str(horizon)] = [dict(candidate_id=c['candidate_id'], summary=c['summary'], window=c['window']) for c in r['candidates']]
            report['independent'].append(independent(service.bundle, r))
        for label, old_case in [('E_no_candidates', 'A_phase4'), ('F_incomplete', 'E_incomplete')]:
            prior_key = historical['cases'][old_case]['identity']; prior = service.load_parent(prior_key)
            assert not prior['candidates']
            r = service.analyze(prior_key, [], cfg, prior['selection'])
            assert r['candidates'] == []; report['cases'][label] = dict(workflow_status=r['workflow_status'], parent_summary=prior['summary'])
        r = service.analyze(key, ids, cfg, authorized); bundle = service.bundle
        assert bundle is not None
        service.analyze(key, ids, cfg, authorized); report['timings']['warm_memory'] = dict(service.last_access)
        other = RecoveryRuntime(breakdown); other.analyze(key, ids, cfg, authorized); report['timings']['warm_disk'] = dict(other.last_access)
        frame = next(f for f in bundle['frames'] if f['frame'] == parent['timeline'][parent['candidates'][0]['start_index']]['frame'])
        report['cases']['G_population'] = dict(frame=frame['frame'], populations={p: dict(hull_area=frame['populations'][p]['metrics']['hull_area'], quality=frame['populations'][p]['quality']) for p in POPULATIONS})
        t = time.perf_counter(); exports = [export_recovery(default, root)]
        for c in default['candidates']: exports.append(export_recovery(default, root, bundle, c['candidate_id']))
        report['timings']['exports_seconds'] = time.perf_counter()-t
        report['exports'] = [str(p.relative_to(root)) for p in exports]
        t = time.perf_counter()
        for c in default['candidates']:
            timeline_figure(c, c['indicators'][0], c['original_candidate']['start_index'])
            for i in (c['original_candidate']['start_index'], c['original_candidate']['peak_index']):
                shape_svg(bundle, i, c['population'], DEFAULT_LAYERS)
        report['timings']['plots_and_four_spatial_views_seconds'] = time.perf_counter()-t
        after = {k: fingerprint(p)['sha256'] for k, p in paths.items()}; assert before == after
        report.update(original_hashes_before=before, original_hashes_after=after,
            constraints=dict(guard_calls=sum(g.call_count for g in guards), body_pose_reads=0, raw_xy_reads=shape.xy.index.reads,
                source_hashes_only_at_open_and_preservation=True, automatic_extensions=0), memory=peak_memory())
        report['storage'] = {name: dict(files=len(list((root/'derived'/name).rglob('*.*'))),
            bytes=sum(p.stat().st_size for p in (root/'derived'/name).rglob('*') if p.is_file()))
            for name in ('defensive-recovery', 'defensive-recovery-exports', 'defensive-recovery-metrics')}
        write_json_atomic(args.output/'validation.json', report)
        print(json.dumps(dict(cases=report['cases']['A_B'], matrix=len(report['matrix']), timings=report['timings'], storage=report['storage'], memory=report['memory'])), flush=True)


if __name__ == '__main__': main()
