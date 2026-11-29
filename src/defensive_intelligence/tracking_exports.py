"""Portable aggregate exports, identified by input hashes, analyzer and configuration."""
from __future__ import annotations

import csv
import hashlib
import io
import json
from pathlib import Path
from .catalog import cache_path, write_json_atomic

TABLES = {'by-player': 'by_player', 'by-period': 'by_period', 'timeline': 'timeline', 'issues': 'issues'}


def report_identity(report):
    identity = {k: report[k] for k in ('analyzer_version', 'configuration', 'observed', 'source', 'metadata_source')}
    return hashlib.sha256(json.dumps(identity, sort_keys=True, allow_nan=False).encode()).hexdigest()


def summary_json(report):
    return json.dumps(report, indent=2, ensure_ascii=False, allow_nan=False).encode('utf-8')


def table_csv(report, key):
    context = {'match_id': report['match_id'], 'analyzer_version': report['analyzer_version'],
        'source_revision': report['source'].get('revision'), 'content_sha256': report['observed']['sha256'],
        'metadata_sha256': report['metadata_source'].get('sha256'),
        'complete': report['complete'], 'count_exact': report['count_exact'],
        'configuration_json': json.dumps(report['configuration'], sort_keys=True),
        'units_and_denominators_json': json.dumps(report['semantics'], sort_keys=True)}
    rows = report[key]
    fields = list(context) + sorted({k for row in rows for k in row} - context.keys())
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output, fieldnames=fields)
    writer.writeheader()
    for row in rows:
        writer.writerow(dict(context, **{k: json.dumps(v, ensure_ascii=False, allow_nan=False) if isinstance(v, (dict, list)) else v for k,v in row.items()}))
    return output.getvalue().encode('utf-8-sig')


def save_report(report, root: Path):
    key = report_identity(report)
    from uuid import uuid4
    folder = cache_path(f'derived/tracking-quality/{key}/{uuid4().hex}', root)
    folder.mkdir(parents=True, exist_ok=True)
    # Each file is individually atomic. A manifest is the completion marker for the set.
    from .tracking_download import publish_new
    import tempfile
    def outputs():
        yield 'tracking-quality-summary.json', summary_json(report)
        for name, table in TABLES.items():
            yield f'tracking-quality-{name}.csv', table_csv(report, table)
    for name, content in outputs():
        destination = folder / name
        with tempfile.NamedTemporaryFile(dir=folder, suffix='.part', delete=False) as target:
            temporary = Path(target.name); target.write(content)
        try:
            publish_new(temporary, destination)
        finally:
            temporary.unlink(missing_ok=True)
    manifest = {'identity': key, 'files': [p.name for p in folder.glob('tracking-quality-*')],
                'complete': report['complete'], 'count_exact': report['count_exact']}
    write_json_atomic(folder/'manifest.json', manifest)
    from .tracking_quality import peak_memory
    write_json_atomic(folder/'execution-metrics.json', {'process_peak_memory_after_export': peak_memory(),
                       'scope': 'Process lifetime high-water mark sampled after aggregate export; excludes subsequent UI rendering'})
    return folder
