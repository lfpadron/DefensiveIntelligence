"""Selected-interval derivative exports only, with hashes and explicit denominators."""
import csv
import hashlib
import io
import json
import time
from .catalog import cache_path, write_json_atomic
from .episode_runtime import digest
from .shape_contracts import METRICS, POPULATIONS, UNITS, VERSION
from .shape_graphics import shape_svg, DEFAULT_LAYERS
from .shape_summaries import sensitivity

IDENTIFIERS = ('match_id', 'period', 'frame', 'ordinal', 'timestamp', 'relative_seconds', 'segment', 'zone', 'phase_id', 'analyzed_team')


def csv_bytes(rows, empty_fields):
    rows = list(rows)
    fields = list(dict.fromkeys(k for row in rows for k in row)) if rows else list(empty_fields)
    stream = io.StringIO(newline=''); writer = csv.DictWriter(stream, fields); writer.writeheader()
    for row in rows:
        output = {}
        for k, v in row.items():
            if isinstance(v, (list, tuple, dict)): v = json.dumps(v, ensure_ascii=False, allow_nan=False)
            elif isinstance(v, str) and v.startswith(('=', '+', '-', '@')): v = "'"+v
            output[k] = v
        writer.writerow(output)
    return stream.getvalue().encode('utf-8-sig')


def export_rows(bundle, family):
    for frame in bundle['frames']:
        common = {k: frame[k] for k in IDENTIFIERS}
        common['analysis_identity'] = bundle['cache_key']
        if family == 'sensitivity':
            for row in sensitivity(frame): yield dict(common, **row)
            continue
        for population in POPULATIONS:
            r = frame['populations'][population]; base = dict(common, population=population)
            if family == 'frame':
                row = dict(base, **r['metrics'], ball_order=r['ball_order'],
                    tracking_possession=frame['tracking_possession'], phase_possession=frame['phase_possession'])
                for metric in METRICS:
                    row[metric+'_status'] = r['statuses'][metric]; row[metric+'_denominator'] = r['denominators'][metric]
                yield row
            elif family == 'quality': yield dict(base, **r['quality'])
            elif family == 'player':
                for p in r['players']: yield dict(base, record_type='player', **p, units='XY/radius/nearest/ball distances in metres')
                for a, b, distance in r['pairs']:
                    yield dict(base, record_type='unordered_pair', player_id=a, other_player_id=b, pair_distance=distance, units='m')


def export_shape(bundle, root, frame_index=0, population='full_team', layers=DEFAULT_LAYERS):
    started = time.perf_counter()
    identity = dict(analysis=bundle['cache_key'], frame_index=frame_index, population=population, layers=list(layers), version=VERSION)
    folder = cache_path('derived/defensive-shape-exports/'+digest(identity), root); folder.mkdir(parents=True, exist_ok=True)
    files = {}
    for name, family in [('by-frame', 'frame'), ('by-player', 'player'), ('observation-quality', 'quality'), ('sensitivity', 'sensitivity')]:
        files['defensive-shape-'+name+'.csv'] = csv_bytes(export_rows(bundle, family), (*IDENTIFIERS, 'population'))
    configuration = {k: bundle[k] for k in ('version', 'eligibility', 'selection', 'configuration', 'analyzed_team', 'populations',
        'units', 'sources', 'identity', 'cache_key', 'window', 'semantics', 'catalog_context')}
    configuration.update(export=identity, metric_denominators='Included players; pair metrics use n(n-1)/2; summaries use original selected record counts',
        quality_denominators='Detection / included; finite XY / eligible observed; expected coverage / metadata expected IDs, only if known',
        null_semantics='Blank CSV values are absent, never coerced to zero. Per-metric statuses distinguish causes.')
    for name, value in [('summary', dict(analysis_identity=bundle['cache_key'], rows=bundle['summary'], semantics=bundle['semantics'])),
                         ('configuration', configuration)]:
        files['defensive-shape-'+name+'.json'] = (json.dumps(value, ensure_ascii=False, allow_nan=False, indent=2)+'\n').encode()
    if bundle['frames']: files['defensive-shape-selected-frame.svg'] = shape_svg(bundle, frame_index, population, layers).encode()
    for name, raw in files.items():
        temporary = folder/(name+'.part'); temporary.write_bytes(raw); temporary.replace(folder/name)
    write_json_atomic(folder/'manifest.json', dict(identity=identity, complete=True, sources=bundle['sources'],
        implementation=bundle['identity']['implementation'], units=UNITS,
        files={k: dict(size_bytes=len(v), sha256=hashlib.sha256(v).hexdigest()) for k, v in files.items()},
        export_seconds=time.perf_counter()-started))
    return folder
