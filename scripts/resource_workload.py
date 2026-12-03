"""Bounded, opt-in characterization of unchanged production functions."""
import argparse
from contextlib import ExitStack, contextmanager
import cProfile
from dataclasses import asdict
import gc
import importlib
import json
import os
from pathlib import Path
import sys
import time
import tracemalloc
from unittest.mock import patch
from resource_probe import PROJECT, Recorder, canonical, external_output, portable, save, scientific, redact_diagnostic_derivatives
sys.path.insert(0, str(PROJECT/'src'))

FORBIDDEN = ('urllib.request.urlopen', 'defensive_intelligence.catalog.urlopen',
    'defensive_intelligence.download.urlopen', 'defensive_intelligence.tracking_download.urlopen',
    'defensive_intelligence.pose_download.urlopen', 'defensive_intelligence.pose_cache.pose_stream',
    'defensive_intelligence.pose_replay_engine.ensure_cache', 'defensive_intelligence.replay_engine.ensure_index',
    'defensive_intelligence.recovery_runtime.calculate')


@contextmanager
def guards():
    with ExitStack() as stack:
        for name in FORBIDDEN:
            stack.enter_context(patch(name, side_effect=AssertionError('Forbidden diagnostic operation: '+name)))
        yield


class Calls:
    """Inclusive aggregate timers; no process snapshot for every hot call."""
    def __init__(self): self.rows = {}

    def wrap(self, name, original):
        def measured(*args, **kwargs):
            wall, cpu = time.perf_counter(), time.process_time()
            try: return original(*args, **kwargs)
            finally:
                row = self.rows.setdefault(name, dict(calls=0, wall_seconds=0., cpu_seconds=0.))
                row['calls'] += 1; row['wall_seconds'] += time.perf_counter()-wall; row['cpu_seconds'] += time.process_time()-cpu
        return measured

    @contextmanager
    def installed(self):
        targets = {
            'shape_runtime': ('verified_source', 'calculate'),
            'breakdown_runtime': ('analyze_prepared', 'build_references', 'evaluate', 'segment_candidates'),
            'recovery_runtime': ('freeze', 'prepare', 'evaluate'),
            'readiness_runtime': ('anatomical', 'dynamics', 'analyze_movement', 'sensitivity'),
            'workbench_runtime': ('frame_reference',),
        }
        with ExitStack() as stack:
            for module, names in targets.items():
                obj = importlib.import_module('defensive_intelligence.'+module)
                for name in names:
                    stack.enter_context(patch.object(obj, name, self.wrap(module+'.'+name, getattr(obj, name))))
            yield


def authorized(selection, reference):
    from defensive_intelligence.episode_selection import parse_selection
    from defensive_intelligence.intelligence_contracts import bounds
    a, b = parse_selection(selection), parse_selection(reference)
    if a != b or bounds(a) != bounds(b):
        raise ValueError('Only the explicitly supplied historical interval is authorized')
    return a


def compare(engine, result, keys, root, recorder, report):
    path = root/'derived'/('defensive-'+engine)/keys[engine]/'analysis.json'
    with recorder.stage(engine+'.historical_read'):
        raw = path.read_bytes()
    with recorder.stage(engine+'.historical_deserialization', bytes=len(raw)):
        previous = json.loads(raw)
    with recorder.stage(engine+'.exact_scientific_comparison'):
        old, new = canonical(scientific(previous)), canonical(scientific(result))
        report[engine] = dict(equal=old == new, baseline_digest=old, measured_digest=new,
            excluded_top_level_keys=['performance', 'catalog_context'],
            catalog_receipts=dict(historical=previous.get('catalog_context'), measured=result.get('catalog_context')))
        if old != new:
            report[engine]['different_top_level_fields'] = [k for k in set(previous)|set(result)
                if k not in ('performance', 'catalog_context') and canonical(previous.get(k)) != canonical(result.get(k))]
            raise AssertionError(report[engine])


def science(baseline, root, out, recorder, report):
    from defensive_intelligence.catalog import load_catalog
    from defensive_intelligence.shape_runtime import ShapeRuntime
    from defensive_intelligence.shape_contracts import ShapeConfig
    from defensive_intelligence.breakdown_runtime import BreakdownRuntime
    from defensive_intelligence.breakdown_contracts import from_plain as breakdown_config
    from defensive_intelligence.recovery_runtime import RecoveryRuntime
    from defensive_intelligence.recovery_contracts import from_plain as recovery_config
    from defensive_intelligence.readiness_runtime import ReadinessRuntime
    from defensive_intelligence.readiness_contracts import ReadinessConfig, EventAnchor
    from defensive_intelligence.pose_replay_engine import open_pose
    keys = baseline['keys']; selection = baseline['cases']['A']['selection']
    identities = {e: json.loads((root/'derived'/('defensive-'+e)/k/'manifest.json').read_text(encoding='utf-8'))['identity'] for e,k in keys.items()}
    for identity in identities.values(): authorized(identity.get('selection', identity.get('authorization')), selection)
    with recorder.stage('sources.catalog_metadata'): _, manifest, tree, _ = load_catalog(root)
    with recorder.stage('sources.shape_initialization_and_integrity'): shape = ShapeRuntime(baseline['match_id'], manifest, tree, root)
    configs = dict(shape=ShapeConfig(**identities['shape']['configuration']), breakdown=breakdown_config(identities['breakdown']['configuration']),
                   recovery=recovery_config(identities['recovery']['configuration']), readiness=ReadinessConfig(**identities['readiness']['configuration']))
    shape.root = out
    with recorder.stage('shape.fresh_calculation_and_derivative'): bundle = shape.analyze(selection, configs['shape'])
    compare('shape', bundle, keys, root, recorder, report['equivalence'])
    for n in range(3):
        with recorder.stage('shape.memory_reuse', repetition=n): assert shape.analyze(selection, configs['shape']) is bundle
    from defensive_intelligence.shape_exports import export_shape
    with recorder.stage('shape.export_and_figure'): export_shape(bundle, out)
    shape.root = root
    breakdown = BreakdownRuntime(shape); breakdown.root = out
    with recorder.stage('breakdown.fresh_calculation_and_derivative'): result = breakdown.analyze(selection, configs['shape'], configs['breakdown'])
    compare('breakdown', result, keys, root, recorder, report['equivalence'])
    for n in range(3):
        with recorder.stage('breakdown.memory_reuse', repetition=n): assert breakdown.analyze(selection, configs['shape'], configs['breakdown']) is result
    from defensive_intelligence.breakdown_exports import export_breakdown
    with recorder.stage('breakdown.export_and_figure'): export_breakdown(result, out)
    breakdown.root = root
    recovery = RecoveryRuntime(breakdown); recovery.root = out
    identity = identities['recovery']
    with recorder.stage('recovery.fresh_calculation_and_derivative'):
        result = recovery.analyze(keys['breakdown'], identity['candidates'], configs['recovery'], selection)
    compare('recovery', result, keys, root, recorder, report['equivalence'])
    for n in range(3):
        with recorder.stage('recovery.memory_reuse_including_parent_validation', repetition=n):
            assert recovery.analyze(keys['breakdown'], identity['candidates'], configs['recovery'], selection) is result
    from defensive_intelligence.recovery_exports import export_recovery
    with recorder.stage('recovery.export_and_figure'): export_recovery(result, out, recovery.bundle)
    report['recovery_extension'] = bool(recovery.extensions)
    del result, recovery, breakdown; gc.collect()
    with recorder.stage('sources.pose_initialization_and_integrity'):
        pose = open_pose(baseline['match_id'], 'full', manifest, tree, root, build=False, xy_engine=shape.xy)
    with recorder.stage('readiness.runtime_preparation'):
        readiness = ReadinessRuntime(shape, pose=pose); readiness.root = out
    identity = identities['readiness']; anchor = EventAnchor(**identity['anchor'])
    with recorder.stage('readiness.fresh_calculation_and_derivative'):
        result = readiness.analyze(selection, anchor, identity['team_id'], identity['players'], configs['readiness'])
    compare('readiness', result, keys, root, recorder, report['equivalence'])
    report['readiness_internal_stages'] = result['performance']; report['readiness_index_reads'] = readiness.read_count
    for n in range(3):
        with recorder.stage('readiness.memory_reuse', repetition=n):
            assert readiness.analyze(selection, anchor, identity['team_id'], identity['players'], configs['readiness']) is result
    from defensive_intelligence.readiness_exports import export_readiness
    with recorder.stage('readiness.export'): export_readiness(result, out)
    del result, readiness; gc.collect()
    presentation(baseline, root, out, recorder, report, shape, pose)


def presentation(baseline, root, out, recorder, report, shape=None, pose=None):
    from defensive_intelligence.catalog import load_catalog
    from defensive_intelligence.workbench_runtime import WorkbenchRuntime
    from defensive_intelligence.workbench_state import WorkbenchState, PlaybackController, PERSPECTIVES
    from defensive_intelligence.workbench_graphics import action_figure, action_svg, integrated_figure
    from defensive_intelligence.workbench_exports import export_workbench
    _, manifest, tree, _ = load_catalog(root)
    selection = baseline['cases']['A']['selection']
    with recorder.stage('workbench.initialize_indexed_xy_window'):
        runtime = WorkbenchRuntime(baseline['match_id'], manifest, tree, root, selection, shape=shape, pose=pose)
    with recorder.stage('workbench.open_existing_pose_window'): runtime.open_pose('full')
    with recorder.stage('intelligence.resolve_deserialize_project'):
        runtime.load_results(baseline['keys'])
    report['intelligence_resolution'] = runtime.resolver.timings
    from defensive_intelligence.intelligence_contracts import COMPATIBLE, PARTIAL
    assert all(r['status'] in (COMPATIBLE, PARTIAL) for r in runtime.evidence.values()), {k:v['status'] for k,v in runtime.evidence.items()}
    for n in range(3):
        with recorder.stage('intelligence.projection_reuse', repetition=n): runtime.load_results(baseline['keys'])
    state = WorkbenchState(asdict(runtime.selection))
    state.choose_moment(baseline['cases']['B']['Representative peak']['key_moment'])
    state.player_id = baseline['cases']['F']['player_id']; state.set_region(baseline['cases']['E']['region'])
    state.result_identities = baseline['keys']; target = state.requested_us
    assert target is not None
    reads, queries = runtime.resolver.loads, runtime.window_queries
    report['playback'] = []; report['figures'] = []
    for view in PERSPECTIVES:
        state.switch(view); state.seek(target)
        with recorder.stage('workbench.temporal_resolution_and_observation', view=view): snapshot = runtime.snapshot(state)
        with recorder.stage('workbench.plotly_geometry_and_construction', view=view): figure = action_figure(runtime, state, snapshot)
        with recorder.stage('workbench.plotly_serialization', view=view): payload = figure.to_json()
        with recorder.stage('workbench.svg_geometry_and_construction', view=view): svg = action_svg(runtime, state, snapshot)
        report['figures'].append(dict(view=view, plotly_bytes=len(payload.encode()), svg_bytes=len(svg.encode())))
        (out/(view.replace(' ', '-')+'.svg')).write_text(svg, encoding='utf-8')
        for speed in (1., 4.):
            state.seek(target); state.speed = speed; controller = PlaybackController(); started = time.perf_counter(); controller.start(state, started)
            with recorder.stage('workbench.server_only_playback', view=view, speed=speed):
                while time.perf_counter()-started < .7 and state.playing:
                    controller.advance(state, time.perf_counter(), runtime.origin(state.domain))
                    action_svg(runtime, state, runtime.snapshot(state))
                state.playing = False
            assert state.requested_us is not None
            report['playback'].append(dict(view=view, speed=speed, wall_seconds=time.perf_counter()-started,
                updates=controller.updates, skipped_slots=controller.skipped, server_update_hz=controller.fps,
                effective_source_seconds=(state.requested_us-target)/1e6))
        state.seek(target)
        for graph in ('Anatomy', 'Recovery Fingerprint', 'Readiness Matrix'):
            with recorder.stage('workbench.contextual_figure', view=view, graph=graph): integrated_figure(runtime, state, graph)
    report['reuse'] = dict(additional_full_result_reads=runtime.resolver.loads-reads,
        additional_window_queries=runtime.window_queries-queries, presentation_states=len(runtime.states),
        xy_window_records=len(runtime.rows['xy']), pose_window_records=len(runtime.rows['pose']))
    assert report['reuse']['additional_full_result_reads'] == report['reuse']['additional_window_queries'] == 0
    runtime.root = out
    with recorder.stage('workbench.export'): export_workbench(runtime, state, runtime.snapshot(state))
    with recorder.stage('workbench.release'): runtime.release(); gc.collect()


def main():
    p = argparse.ArgumentParser(); p.add_argument('baseline', type=Path); p.add_argument('output', type=Path)
    p.add_argument('--profile', action='store_true'); p.add_argument('--presentation-only', action='store_true')
    a = p.parse_args()
    from defensive_intelligence.catalog import cache_root
    root = cache_root(); out = external_output(a.output, root)
    save(out/'pid.json', dict(pid=os.getpid(), parent_pid=os.getppid()))
    baseline = json.loads(a.baseline.read_text(encoding='utf-8'))
    recorder = Recorder(); calls = Calls(); report = dict(profiled=a.profile, equivalence={}, status='incomplete', eligibility='Unverified')
    profiler = cProfile.Profile(); started = time.perf_counter()
    if a.profile: tracemalloc.start(); profiler.enable()
    try:
        with guards(), calls.installed():
            if a.presentation_only: presentation(baseline, root, out, recorder, report)
            else: science(baseline, root, out, recorder, report)
        report['status'] = 'passed'
    finally:
        if a.profile:
            profiler.disable(); report['python_traced_bytes'], report['python_traced_peak_bytes'] = tracemalloc.get_traced_memory()
            rows = []
            for entry in profiler.getstats():
                code = entry.code
                rows.append(dict(file='built-in' if isinstance(code,str) else portable(code.co_filename,root),
                    line=0 if isinstance(code,str) else code.co_firstlineno, function=code if isinstance(code,str) else code.co_name,
                    primitive_calls=entry.callcount-entry.reccallcount, total_calls=entry.callcount,
                    own_seconds=entry.inlinetime, cumulative_seconds=entry.totaltime))
            save(out/'profile.json', sorted(rows, key=lambda r:-float(r['cumulative_seconds'])), root)
            save(out/'allocations.json', [dict(location=portable(str(s.traceback), root), bytes=s.size, count=s.count) for s in tracemalloc.take_snapshot().statistics('lineno')[:100]], root)
            tracemalloc.stop()
        report.update(wall_seconds=time.perf_counter()-started, stages=recorder.rows, calls=calls.rows)
        report['privacy_redacted_derivatives'] = redact_diagnostic_derivatives(out, root)
        save(out/'measurements.json', report, root)
        print(json.dumps(dict(status=report['status'], seconds=report['wall_seconds'], stages=len(recorder.rows))), flush=True)


if __name__ == '__main__': main()
