"""Explicit local analysis/download entry point. Example: python -m ... --help."""
from __future__ import annotations

import argparse
import json
from .catalog import cache_root, load_catalog
from .tracking_inputs import load_tracking_inputs
from .tracking_download import download_tracking
from .tracking_quality import TrackingConfig, analyze_tracking
from .tracking_exports import save_report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--match', required=True)
    parser.add_argument('--bin-seconds', type=int, choices=(1,5,10), default=5)
    parser.add_argument('--download-confirmed', action='store_true', help='Explicit authorization to download XY for this match only')
    args = parser.parse_args()
    root = cache_root(); _, manifest, tree, _ = load_catalog(root)
    if args.download_confirmed:
        download_tracking(args.match, manifest, tree, root, allowed_match_ids={args.match}, confirmed=True)
    path, metadata, source, metadata_source = load_tracking_inputs(args.match, manifest, tree, root)
    report = analyze_tracking(path, metadata, config=TrackingConfig(bin_seconds=args.bin_seconds),
                              source=source, metadata_source=metadata_source)
    folder = save_report(report, root)
    print(json.dumps({'output_directory': str(folder), 'status': report['status'], 'counts': report['counts'],
                      'performance': report['performance'], 'export_metrics': json.loads((folder/'execution-metrics.json').read_text(encoding='utf-8')),
                      'original_unchanged': report['original_unchanged']}, indent=2))


if __name__ == '__main__':
    main()
