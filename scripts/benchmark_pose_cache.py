"""Bounded sample-only cache comparison. Outputs derived evidence externally."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3
import statistics
import sys
import time
import tracemalloc
import zlib

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from defensive_intelligence.catalog import cache_root, local_path, load_catalog, write_json_atomic
from defensive_intelligence.pose_contracts import xyz
from defensive_intelligence.contextual_contracts import xy
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.tracking_quality import peak_memory


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('match_id')
    args = parser.parse_args()
    root = cache_root(); _, manifest, _, _ = load_catalog(root)
    source = local_path(args.match_id, 'pose_sample', manifest, root)
    if source is None or not source.is_file():raise ValueError('Already-local official sample required')
    before = fingerprint(source)
    folder = root / 'derived' / 'pose-cache-comparison' / before['sha256']
    folder.mkdir(parents=True, exist_ok=True)
    result = {'source': before, 'scope': 'sample only', 'variants': []}
    for block_size in (1, 25):
        path = folder / f'blocks-{block_size}.sqlite'
        if path.exists():
            path.unlink()  # This script owns only these explicitly named derived files.
        tracemalloc.start(); start = time.perf_counter(); descriptors = []; deltas = []
        count = joints_count = 0; centres = []
        with sqlite3.connect(path) as con, gzip.open(source, 'rb') as stream:
            con.execute('CREATE TABLE blocks (id INTEGER PRIMARY KEY, payload BLOB)')
            while True:
                lines = []
                for _ in range(block_size):
                    raw = stream.readline(4*1024**2+1)
                    if not raw: break
                    if len(raw)>4*1024**2: raise ValueError('Line limit')
                    record = json.loads(raw)
                    for player in record['player_data']:
                        js = player.get('joints')
                        if not isinstance(js, dict): continue
                        joints_count += len(js)
                        points = [p for j in js.values() if (p := xyz(j))]
                        if points and xy(player):
                            centre = tuple(statistics.mean(p[i] for p in points) for i in range(2))
                            centres.append(centre)
                            deltas.append(((centre[0]-player['x'])**2+(centre[1]-player['y'])**2)**.5)
                    lines.append(raw); count += 1
                if not lines: break
                block_id = len(descriptors)
                con.execute('INSERT INTO blocks VALUES (?,?)', (block_id, zlib.compress(b''.join(lines), 6)))
                descriptors.append((block_id, hashlib.sha256(lines[0]).hexdigest()))
        build = time.perf_counter()-start
        _, traced_peak = tracemalloc.get_traced_memory(); tracemalloc.stop()
        latencies = []
        with sqlite3.connect(path) as con:
            for bid, expected in descriptors:
                start = time.perf_counter()
                raw = zlib.decompress(con.execute('SELECT payload FROM blocks WHERE id=?',(bid,)).fetchone()[0])
                first = raw.splitlines(keepends=True)[0]
                assert hashlib.sha256(first).hexdigest() == expected
                json.loads(first)
                latencies.append(time.perf_counter()-start)
        result['variants'].append(dict(block_frames=block_size, build_seconds=build,
            bytes=path.stat().st_size, median_frame_ms=1000*statistics.median(latencies),
            python_peak_bytes=traced_peak, frames=count, joints=joints_count,
            centroid_to_pose_xy_median_m=statistics.median(deltas),
            centroid_to_pose_xy_max_m=max(deltas), centroid_x_range=[min(x[0] for x in centres),max(x[0] for x in centres)],
            centroid_y_range=[min(x[1] for x in centres),max(x[1] for x in centres)]))
    result['process_peak'] = peak_memory()
    result['original_unchanged'] = fingerprint(source) == before
    write_json_atomic(folder/'comparison.json', result)
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
