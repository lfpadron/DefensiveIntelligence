"""Small descriptive exports; no original tracking/pose payloads or joint sequences."""
import csv
import hashlib
import io
import json

from .catalog import write_json_atomic
from .episode_catalog import episode_summary
from .episode_runtime import digest


def csv_bytes(rows, catalog):
    fields = list(catalog['episodes'][0]) if catalog['episodes'] else ['episode_id', 'match_id']
    fields += ['catalog_identity', 'source_hashes_json', 'units_and_denominators_json', 'field_origin']
    stream = io.StringIO(newline=''); writer = csv.DictWriter(stream, fields); writer.writeheader()
    for row in rows:
        output = dict(row, catalog_identity=catalog['identity'],
            source_hashes_json={k: s['sha256'] for k, s in catalog.get('provenance', {}).items()},
            units_and_denominators_json=catalog['units_and_denominators'],
            field_origin='Original phase identifiers/categories/bounds; other fields derived or report-derived; blank=unknown')
        for key, value in output.items():
            if isinstance(value, (dict, list)): output[key] = json.dumps(value, sort_keys=True, ensure_ascii=False)
            elif isinstance(value, str) and value.startswith(('=', '+', '-', '@')): output[key] = "'"+value
        writer.writerow(output)
    return stream.getvalue().encode('utf-8-sig')


def export_episodes(catalog, filtered, selected, config, before, after, root, windows=None):
    summary = episode_summary(catalog, selected, before, after) if selected else None
    if summary is not None: summary['indexed_windows'] = windows or {}
    identity = dict(catalog=catalog['identity'], filters=config,
                    selected=selected['episode_id'] if selected else None, before=before, after=after, windows=windows or {})
    folder = root/'derived'/'episode-exports'/digest(identity); folder.mkdir(parents=True, exist_ok=True)
    files = {'catalog.csv': csv_bytes(catalog['episodes'], catalog), 'filtered-catalog.csv': csv_bytes(filtered, catalog)}
    for name, value in [('selected-episode.json', summary), ('filters.json', config),
                        ('selection.json', summary['selection'] if summary else None),
                        ('provenance.json', dict(identity=identity, sources=catalog.get('provenance', {}),
                            reports=catalog['reports'], tracking_quality_reference=catalog.get('tracking_quality_reference'),
                            units_and_denominators=catalog['units_and_denominators']))]:
        files[name] = (json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False)+'\n').encode()
    for name, raw in files.items():
        path = folder/name
        temporary = folder/(name+'.part'); temporary.write_bytes(raw); temporary.replace(path)
    write_json_atomic(folder/'manifest.json', dict(identity=identity,
        files={k: dict(size_bytes=len(v), sha256=hashlib.sha256(v).hexdigest()) for k, v in files.items()}))
    return folder
