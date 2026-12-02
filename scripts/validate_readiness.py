"""Explicit progressive local F3.4 validation. No download, archive rescan or builder."""
import argparse
from collections import Counter
from contextlib import ExitStack
from dataclasses import replace
import json
from pathlib import Path
import sys
import time
from typing import cast
from unittest.mock import patch
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from defensive_intelligence.catalog import cache_root, load_catalog, local_path, write_json_atomic
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.shape_runtime import ShapeRuntime
from defensive_intelligence.readiness_runtime import ReadinessRuntime
from defensive_intelligence.readiness_contracts import ReadinessConfig
from defensive_intelligence.readiness_anchors import observed_anchor
from defensive_intelligence.readiness_exports import export_readiness
from defensive_intelligence.readiness_graphics import orientation_svg
from defensive_intelligence.pose_graphics import individual_svg, PoseView
from defensive_intelligence.episode_selection import EpisodeSelection
from defensive_intelligence.defensive_contracts import timestamp
from defensive_intelligence.tracking_quality import peak_memory


def independent(result, runtime):
    """NumPy vector/complex arithmetic, independent of production geometry helpers."""
    errors = []; checks = 0
    def check(actual, expected, circular=False, axial=False):
        nonlocal checks
        checks += 1
        if expected is None: assert actual is None; return
        assert actual is not None
        error = abs(actual-expected)
        if circular:
            period = 180 if axial else 360; error = min(error%period, period-error%period)
        assert error < 1e-6+abs(expected)*1e-10, (actual, expected, error)
        errors.append(error)
    for row in result['by_frame']:
        state = runtime.states[row['ordinal']]
        found = [p for p in state['players'] if p['player_id'] == row['player_id']]
        raw = found[0]['original'].get('joints') if len(found) == 1 else None; raw = raw if isinstance(raw, dict) else {}
        points = {j: np.asarray(v['xyz'], dtype=float) for j, v in raw.items() if isinstance(v, dict) and isinstance(v.get('xyz'), list) and len(v['xyz']) == 3 and all(isinstance(x, (int, float)) and np.isfinite(x) for x in v['xyz'])}
        metrics = row['anatomy']['metrics']; headings = []
        def angle(a, b):
            if a is None or b is None or min(np.linalg.norm(a), np.linalg.norm(b)) < 1e-6: return None
            return float(np.degrees(np.arccos(np.clip(np.dot(a, b)/(np.linalg.norm(a)*np.linalg.norm(b)), -1, 1))))
        for part, left, right in [('shoulder', 'lShoulder', 'rShoulder'), ('hip', 'lHip', 'rHip')]:
            vector = points[right]-points[left] if left in points and right in points else None
            width = float(np.linalg.norm(vector[:2])) if vector is not None else None
            heading = float(np.degrees(np.arctan2(vector[0], -vector[1]))%360) if vector is not None and width is not None and width >= 1e-6 else None
            headings.append(heading); check(metrics[part+'_width_xy']['value'], width)
            check(metrics[part+'_width_3d']['value'], float(np.linalg.norm(vector)) if vector is not None else None)
            check(metrics[part+'_axis']['value'], heading%180 if heading is not None else None, True, True)
            check(metrics[part+'_front']['value'], heading if result['configuration']['front_convention'] == 'provider_estimate' else None, True)
        axis = front = None
        if all(h is not None for h in headings):
            headings = [float(h) for h in headings if h is not None]
            doubled = np.mean(np.exp(2j*np.radians(headings)))
            if abs(doubled) > 1e-12: axis = float(np.degrees(np.angle(doubled))/2%180)
            delta = abs((headings[1]-headings[0]+180)%360-180)
            if delta < 90 and result['configuration']['front_convention'] == 'provider_estimate':
                front = float(np.degrees(np.angle(np.mean(np.exp(1j*np.radians(headings)))))%360)
        check(metrics['torso_axis']['value'], axis, True, True); check(metrics['torso_front']['value'], front, True)
        torso = points['neck']-points['midHip'] if {'neck', 'midHip'} <= points.keys() else None
        check(metrics['torso_inclination']['value'], angle(torso, np.asarray([0, 0, 1])))
        for side in ('l', 'r'):
            names = [side+j for j in ('Hip', 'Knee', 'Ankle')]
            bend = angle(points[names[0]]-points[names[1]], points[names[2]]-points[names[1]]) if set(names) <= points.keys() else None
            check(metrics[side+'_knee_flexion']['value'], 180-bend if bend is not None else None)
        if {'lAnkle', 'rAnkle'} <= points.keys():
            vector = points['rAnkle']-points['lAnkle']; check(metrics['ankle_separation_xy']['value'], float(np.linalg.norm(vector[:2])))
        target = row['relative']['heading']
        expected = abs((target-front+180)%360-180) if target is not None and front is not None else None
        check(row['relative']['directional']['absolute'], expected)
    for player in result['by_player']:
        rows = [r for r in result['by_frame'] if r['player_id'] == player['player_id']]
        previous = None; edges = {}
        for row in rows:
            continuous = (previous is not None and previous['temporal_valid'] and row['temporal_valid'] and
                previous['period'] == row['period'] and row['frame'] == previous['frame']+1 and row['ordinal'] == previous['ordinal']+1 and row['clock_us']-previous['clock_us'] == 40_000)
            speed = float(np.linalg.norm(np.subtract(row['xy'], previous['xy']))/.04) if continuous and previous['xy'] is not None and row['xy'] is not None else None
            check(row['movement']['speed_mps'], speed)
            edges[row['clock_us']] = speed
            for field, modulus in [('torso_axis', 180), ('torso_front', 360)]:
                a = previous['anatomy']['metrics'][field]['value'] if continuous else None; b = row['anatomy']['metrics'][field]['value']
                delta = (b-a+modulus/2)%modulus-modulus/2 if a is not None and b is not None else None
                if delta is not None and abs(abs(delta)-modulus/2) <= 1e-9: delta = None
                check(row['dynamics'][field]['raw_rate_deg_s'], delta/.04 if delta is not None else None)
            previous = row
        for prefix, start, end in [('baseline', result['window']['pre_start_us'], result['anchor']['original']['clock_us']),
            ('post', result['anchor']['original']['clock_us'], result['window']['post_end_us'])]:
            chosen = [r for r in rows if start <= r['clock_us'] < end and r['temporal_valid']]
            for field, axial in [('axial_summary', True), ('directional_summary', False)]:
                values = [r['anatomy']['metrics']['torso_axis' if axial else 'torso_front']['value'] for r in chosen]
                values = [v for v in values if v is not None]; k = 2 if axial else 1
                vector = np.mean(np.exp(1j*k*np.radians(values))) if values else None
                mean = float(np.degrees(np.angle(vector))/k%(360/k)) if vector is not None and abs(vector) > 1e-12 else None
                check(player['movement'][prefix][field]['mean'], mean, True, axial)
                check(player['movement'][prefix][field]['resultant'], float(abs(vector)) if vector is not None else None)
            valid = [r for r in chosen if r['xy'] is not None]
            check(player['movement'][prefix]['net_displacement_m'], float(np.linalg.norm(np.subtract(valid[-1]['xy'], valid[0]['xy']))) if len(valid) >= 2 else None)
            path = [cast(float, edges[r['clock_us']])*.04 for r in chosen if edges[r['clock_us']] is not None and r['clock_us']-40_000 >= start]
            check(player['movement'][prefix]['path_length_m'], float(np.sum(path)) if path else None)
        # Independent sequential elapsed persistence, without production motion decisions.
        cfg = result['configuration']; anchor = result['anchor']['original']['clock_us']; motion = player['movement']
        prior = [cast(float, edges[r['clock_us']]) for r in rows if result['window']['pre_start_us']+40_000 <= r['clock_us'] < anchor and edges[r['clock_us']] is not None]
        baseline = float(np.median(prior)) if prior else None; check(motion['baseline']['median_speed_mps'], baseline)
        enough = baseline is not None and motion['baseline_coverage'] >= cfg['minimum_coverage'] and len(prior) >= 2
        active = first = confirmation = None; previous = None
        baseline_direction = motion['baseline']['direction_summary']['mean']
        for row in rows:
            if row['clock_us'] < anchor: continue
            speed = edges[row['clock_us']]; heading = row['movement']['direction']
            turn = abs((heading-baseline_direction+180)%360-180) if heading is not None and baseline_direction is not None else None
            eligible = enough and speed is not None and row['clock_us']-40_000 >= anchor
            decision = eligible and baseline is not None and (speed-baseline >= cfg['speed_change'] or (turn is not None and turn >= cfg['direction_change'] and speed >= cfg['moving_speed']))
            if decision:
                if active is None or previous is None or row['clock_us']-previous['clock_us'] != 40_000 or row['frame'] != previous['frame']+1: active = row['clock_us']
                if first is None: first = row['clock_us']
                if confirmation is None and row['clock_us']-active >= round(cfg['persistence_seconds']*1e6): confirmation = row['clock_us']
            else: active = None
            previous = row
        check(motion['first_change_us'], first); check(motion['confirmation_us'], confirmation)
        expected = 'NOT_EVALUATED' if not enough or motion['post']['supported_edges'] == 0 else 'MOVEMENT_CHANGE_OBSERVED' if confirmation is not None else 'CENSORED' if motion['censoring'] else 'MOVEMENT_ALREADY_STARTED' if baseline >= cfg['moving_speed'] else 'CHANGE_NOT_OBSERVED_WITHIN_WINDOW'
        assert motion['state'] == expected; checks += 1
    return dict(checks=checks, absolute_tolerance=1e-6, relative_tolerance=1e-10, maximum_error=max(errors, default=0), passed=True)


def sample(args, root, manifest, tree):
    kinds = ('match', 'tracking', 'events', 'phases', 'pose_sample'); paths = {k: local_path(args.match_id, k, manifest, root) for k in kinds}
    before = {k: fingerprint(cast(Path, p)) for k, p in paths.items()}; started = time.perf_counter()
    shape = ShapeRuntime(args.match_id, manifest, tree, root); runtime = ReadinessRuntime(shape, manifest, tree, scope='sample')
    extent = runtime.pose.index.periods()[0]
    rows = runtime.pose.index.times(extent['period'], extent['first_us']/1e6, (extent['last_us']+40_000)/1e6)
    first, last = rows[0], rows[-1]
    selection = EpisodeSelection(args.match_id, int(first['period']), None, 'pose', first['frame'], last['frame']+1, timestamp(first['clock_us']), timestamp(last['clock_us']+40_000))
    runtime.prepare(selection)
    joint_entries = sum(len(p['original']['joints']) for state in runtime.states.values() for p in state['players'] if isinstance(p['original'].get('joints'), dict))
    assert len(rows) == 309 and joint_entries == 143637
    phases = Counter(p['index'] for s in runtime.states.values() for p in s['context']['phases'])
    middle = rows[len(rows)//2]; state = runtime.states[middle['ordinal']]
    team = next(p['team_id'] for p in state['players'] if p['available_joints'] > 0)
    players = sorted(p['player_id'] for p in state['players'] if p['team_id'] == team)
    anchor = observed_anchor(runtime.pose, 'pose', middle['frame'], int(middle['period']), 'explicit_pose', 'Official sample midpoint')
    cfg = ReadinessConfig(pre_seconds=6.2, post_seconds=6.2)
    output = runtime.analyze(selection, anchor, team, players, cfg); check = independent(output, runtime)
    data = [r for r in output['by_frame'] if r['frame'] == middle['frame']]
    player = next(p for p in state['players'] if p['player_id'] == players[0])
    visuals = {'orientation-map': orientation_svg(state, data), 'individual-pose': individual_svg(player, PoseView())}
    exported = export_readiness(output, root, visuals)
    axial = runtime.analyze(selection, anchor, team, players, replace(cfg, front_convention='axial_only'))
    assert all(r['anatomy']['metrics']['torso_front']['value'] is None for r in axial['by_frame'])
    before_reads = runtime.read_count
    with patch.object(runtime.pose, 'state', side_effect=AssertionError('Unexpected repeated pose observation read')):
        reused = runtime.analyze(selection, anchor, team, players, cfg); assert reused['cache_key'] == output['cache_key']
    assert runtime.read_count == before_reads
    after = {k: fingerprint(cast(Path, p)) for k, p in paths.items()}; assert before == after
    report = dict(stage='sample', passed=True, match_id=args.match_id, frames=len(rows), joint_dictionary_entries=joint_entries,
        declared_phase=manifest['sample'].get('phase_index'), observed_phases=dict(phases), analysis=output['cache_key'],
        summary=output['summary'], independent=check, axial_analysis=axial['cache_key'], exports=str(exported),
        performance=dict(total_seconds=time.perf_counter()-started, initial_pose_seconds=runtime.initial_seconds, analysis=output['performance'], reuse=runtime.last_access, peak_memory=peak_memory()),
        source_hashes_before=before, source_hashes_after=after, original_unchanged=True,
        gates=dict(integrity=True, geometry=True, sample_count=True), limitations=['Eligibility Unverified', 'SCI-008 declaration/observed phase discrepancy preserved', 'Visual review pending'])
    write_json_atomic(args.output/'sample-validation.json', report)
    print(json.dumps({k: report[k] for k in ('passed', 'frames', 'joint_dictionary_entries', 'observed_phases', 'analysis', 'independent', 'exports', 'performance')}, indent=2))


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('match_id'); parser.add_argument('output', type=Path)
    args = parser.parse_args(); root = cache_root(); args.output.mkdir(parents=True, exist_ok=True)
    with ExitStack() as stack:
        for target in ('urllib.request.urlopen', 'defensive_intelligence.catalog.urlopen', 'defensive_intelligence.download.urlopen',
            'defensive_intelligence.tracking_download.urlopen', 'defensive_intelligence.pose_download.urlopen', 'defensive_intelligence.pose_cache.ensure_cache',
            'defensive_intelligence.pose_replay_engine.ensure_cache', 'defensive_intelligence.replay_index.ensure_index',
            'defensive_intelligence.replay_engine.ensure_index', 'defensive_intelligence.pose_cache.pose_stream'):
            stack.enter_context(patch(target, side_effect=AssertionError('F3.4 forbids downloads, rebuilding or archive rescans')))
        _, manifest, tree, _ = load_catalog(root)
        sample(args, root, manifest, tree)


if __name__ == '__main__': main()
