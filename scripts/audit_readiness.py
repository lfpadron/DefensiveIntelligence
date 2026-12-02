"""Final local preservation, cache inventory and explicit cold/warm access audit."""
import argparse
from contextlib import ExitStack
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
from typing import Any
from unittest.mock import patch
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/'src'))
from defensive_intelligence.catalog import cache_root, load_catalog, local_path, write_json_atomic
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.shape_runtime import ShapeRuntime
from defensive_intelligence.breakdown_runtime import BreakdownRuntime
from defensive_intelligence.readiness_runtime import ReadinessRuntime, implementation_hashes
from defensive_intelligence.readiness_contracts import ReadinessConfig, EventAnchor
from defensive_intelligence.readiness_graphics import orientation_svg, individual_figure, timeline_figure
from defensive_intelligence.tracking_quality import peak_memory


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('match_id'); parser.add_argument('output', type=Path)
    args = parser.parse_args(); root = cache_root(); project = Path(__file__).resolve().parents[1]
    validation = json.loads((args.output/'full-validation.json').read_text(encoding='utf-8'))
    report: dict[str, Any] = dict(match_id=args.match_id, passed=False, storage={}, preservation={}, performance={})
    with ExitStack() as stack:
        for target in ('urllib.request.urlopen', 'defensive_intelligence.catalog.urlopen', 'defensive_intelligence.download.urlopen',
            'defensive_intelligence.pose_download.urlopen', 'defensive_intelligence.tracking_download.urlopen',
            'defensive_intelligence.pose_cache.ensure_cache', 'defensive_intelligence.pose_replay_engine.ensure_cache',
            'defensive_intelligence.replay_engine.ensure_index', 'defensive_intelligence.replay_index.ensure_index',
            'defensive_intelligence.pose_cache.pose_stream'):
            stack.enter_context(patch(target, side_effect=AssertionError('Audit forbids transfer, archive scan or cache reconstruction')))
        _, manifest, tree, _ = load_catalog(root)
        for kind, original in validation['sources_before'].items():
            path = local_path(args.match_id, kind, manifest, root); assert path is not None
            final = fingerprint(path); assert final == original
            report['preservation'][kind] = final
        t = time.perf_counter(); shape = ShapeRuntime(args.match_id, manifest, tree, root)
        parent = BreakdownRuntime(shape).load(validation['historical']['parent_key'])
        runtime = ReadinessRuntime(shape, manifest, tree, scope='full')
        report['performance']['cold_source_and_index_open_seconds'] = time.perf_counter()-t
        runtime.prepare(parent['selection']); report['performance']['cold_window'] = dict(runtime.last_preparation)
        runtime.prepare(parent['selection']); report['performance']['warm_window'] = dict(runtime.last_preparation)
        case = validation['cases']['A_phase4_defending_team']
        source_result = json.loads((root/'derived'/'defensive-readiness'/case['identity']/'analysis.json').read_text(encoding='utf-8'))
        anchor_fields: dict[str, Any] = dict(case['anchor'], censoring=tuple(case['anchor']['censoring']))
        config_fields: dict[str, Any] = dict(source_result['configuration'], perturbation_patterns=tuple(source_result['configuration']['perturbation_patterns']))
        anchor = EventAnchor(**anchor_fields); cfg = ReadinessConfig(**config_fields)
        with patch.object(runtime.pose, 'state', side_effect=AssertionError('Warm analysis read observations')):
            result = runtime.analyze(parent['selection'], anchor, parent['analyzed_team'], source_result['players'], cfg)
            report['performance']['disk_result_reuse'] = dict(runtime.last_access)
            runtime.analyze(parent['selection'], anchor, parent['analyzed_team'], source_result['players'], cfg)
            report['performance']['memory_result_reuse'] = dict(runtime.last_access)
        report['performance']['original_cold_calculation'] = source_result['performance']
        frame = next(r for r in result['by_frame'] if r['anatomy']['available_joints'])
        state = runtime.states[frame['ordinal']]; t = time.perf_counter()
        orientation_svg(state, [r for r in result['by_frame'] if r['ordinal'] == frame['ordinal']])
        report['performance']['orientation_svg_seconds'] = time.perf_counter()-t; t = time.perf_counter()
        individual_figure(state, frame).to_json(); report['performance']['individual_figure_seconds'] = time.perf_counter()-t; t = time.perf_counter()
        timeline_figure(result, frame['player_id']).to_json(); report['performance']['timeline_figure_seconds'] = time.perf_counter()-t
    compatible = []; current = implementation_hashes()
    for receipt_path in (root/'derived'/'defensive-readiness').glob('*/manifest.json'):
        receipt = json.loads(receipt_path.read_text(encoding='utf-8')); analysis = receipt_path.parent/'analysis.json'
        if receipt['identity']['implementation'] != current: continue
        assert receipt['complete'] and hashlib.sha256(analysis.read_bytes()).hexdigest() == receipt['sha256']
        compatible.append(dict(identity=receipt_path.parent.name, bytes=analysis.stat().st_size, sha256=receipt['sha256']))
    report['compatible_results'] = compatible
    for folder in sorted(root.iterdir()):
        if not folder.is_dir(): continue
        subfolders = sorted(folder.iterdir()) if folder.name == 'derived' else [folder]
        for subfolder in subfolders:
            if not subfolder.is_dir(): continue
            files = [p for p in subfolder.rglob('*') if p.is_file()]
            report['storage'][str(subfolder.relative_to(root))] = dict(files=len(files), bytes=sum(p.stat().st_size for p in files))
    report['git_status'] = subprocess.check_output(['git', 'status', '--short'], cwd=project, text=True)
    report['git_head'] = subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=project, text=True).strip()
    report['peak_memory'] = peak_memory(); report['passed'] = True
    write_json_atomic(args.output/'final-audit.json', report)
    print(json.dumps(dict(passed=True, original_sources=len(report['preservation']), compatible_results=len(compatible),
        performance=report['performance'], peak_memory=report['peak_memory'], storage=report['storage']), indent=2))


if __name__ == '__main__': main()
