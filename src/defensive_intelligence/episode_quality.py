"""Bounded, checksum-verified adapters for historical F1 aggregate reports."""
import csv
import hashlib
import io
import json

from .contextual_contracts import number

COMMON = {'match_id', 'source_revision', 'github_revision', 'pose_source_revision',
          'source_scope', 'analyzer_version', 'count_exact', 'configuration_json',
          'input_sha256_json', 'units_and_denominators_json'}
TABLES = {
    'contextual-quality': {
        'phases': 'contextual-sync-by-phase.csv', 'timeline': 'contextual-timeline.csv',
        'events': 'contextual-event-associations.csv', 'issues': 'contextual-sync-issues.csv'},
    'body-pose-quality': {
        'phases': 'body-pose-quality-by-phase.csv', 'teams': 'body-pose-quality-by-team-phase.csv',
        'timeline': 'body-pose-quality-timeline.csv', 'issues': 'body-pose-quality-issues.csv'},
}
# No spatial event columns are imported into the episode application.
EXCLUDED = {'original_event_xy', 'transformed_event_xy', 'spatial_difference_m'}


def value(raw):
    if raw == '' or raw is None: return None
    if raw in ('True', 'False'): return raw == 'True'
    if raw.startswith(('[', '{')):
        try: return json.loads(raw)
        except ValueError: return raw
    numeric = number(raw)
    return numeric if numeric is not None else raw


def read_report(folder, mid, sources, family, scope=None):
    """Require all historical inputs to be locally verified, not just a matching filename."""
    manifest_path = folder/'manifest.json'
    if manifest_path.stat().st_size > 1024**2: raise ValueError('Report manifest limit')
    raw_manifest = manifest_path.read_bytes(); receipt = json.loads(raw_manifest)
    ident = receipt['identity']; hashes = ident['hashes']
    version = ident.get('version', ident.get('analyzer_version'))
    if version != '1.0.0': raise ValueError('Unsupported historical analyzer version')
    if receipt.get('count_exact') is not True or receipt.get('original_unchanged') is not True:
        raise ValueError('Report is not exact and complete')
    required = {'match', 'phases', 'events', 'tracking'}
    if family == 'body-pose-quality': required.add('pose' if scope == 'full' else 'pose_sample')
    if not required <= hashes.keys() or any(
            sources.get(k, {}).get('sha256') != v for k, v in hashes.items()):
        raise ValueError('Report input hashes differ or a local input is unavailable')
    revision = sources['match']['revision']
    if ident.get('revision', ident.get('github_revision')) != revision:
        raise ValueError('Report revision differs')
    if family == 'body-pose-quality':
        kind = 'pose' if scope == 'full' else 'pose_sample'
        if ident.get('scope') != scope or ident.get('pose_source_revision') != sources.get(kind, {}).get('revision'):
            raise ValueError('Report pose scope/revision differs')
    tables = {}; denominators = {}; stamps = {}
    for key, name in TABLES[family].items():
        path = folder/name
        if path.stat().st_size > 64*1024**2: raise ValueError('Report table limit')
        raw = path.read_bytes(); digest = hashlib.sha256(raw).hexdigest()
        if digest != receipt['files'][name]['sha256']: raise ValueError('Report checksum differs')
        rows = []
        for i, row in enumerate(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')))):
            if i >= 100000: raise ValueError('Report row limit')
            if (str(row['match_id']) != str(mid) or row['count_exact'] != 'True' or
                    json.loads(row['input_sha256_json']) != hashes or
                    row.get('analyzer_version') != version or
                    json.loads(row['configuration_json']) != ident['configuration'] or
                    row.get('source_revision', row.get('github_revision')) != revision):
                raise ValueError('Report row identity differs')
            if scope is not None and (row.get('source_scope') != scope or row.get('pose_source_revision') != ident['pose_source_revision']):
                raise ValueError('Report row pose identity differs')
            denominators[key] = json.loads(row['units_and_denominators_json'])
            rows.append({k: value(v) for k, v in row.items() if k not in COMMON | EXCLUDED})
        tables[key] = rows; stamps[name] = digest
    return dict(identity=ident, tables=tables, provenance=dict(
        manifest_sha256=hashlib.sha256(raw_manifest).hexdigest(), files=stamps,
        identity=ident, units_and_denominators=denominators))


def load_reports(root, mid, sources):
    reports = {}; notices = []
    for name, family, scope in [('xy', 'contextual-quality', None),
                                ('pose_full', 'body-pose-quality', 'full'),
                                ('pose_sample', 'body-pose-quality', 'sample')]:
        candidates = sorted((root/'derived'/family).glob('*/*/manifest.json'),
                            key=lambda p: p.stat().st_mtime_ns, reverse=True)
        for path in candidates:
            try:
                report = read_report(path.parent, mid, sources, family, scope)
            except (OSError, ValueError, KeyError, TypeError):
                continue
            reports[name] = report; break
        if name not in reports: notices.append(f'{name}: compatible verified report unavailable; indicators remain unknown')
    return reports, notices
