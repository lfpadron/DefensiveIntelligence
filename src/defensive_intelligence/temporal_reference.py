"""Reusable retrospective median references on bounded F3.1 observations."""
from bisect import bisect_left
from collections import Counter, defaultdict
from statistics import median, pstdev
from .contextual_contracts import clock_seconds
from .shape_contracts import VALID
from .shape_temporal import contiguous


def temporal_validity(frames):
    clocks = Counter((f['period'], f['clock_us']) for f in frames if f['clock_us'] is not None)
    ids = Counter((f['period'], f['frame']) for f in frames if f['frame'] is not None)
    return [f['clock_us'] is not None and f['frame'] is not None and clocks[f['period'], f['clock_us']] == 1
            and ids[f['period'], f['frame']] == 1 for f in frames]


def build_references(bundle, population, metrics, config):
    frames = bundle['frames']; valid_time = temporal_validity(frames)
    groups = defaultdict(list); segments = []; segment = -1
    for i, f in enumerate(frames):
        if i == 0 or not valid_time[i] or not valid_time[i-1] or not contiguous(frames[i-1], f): segment += 1
        segments.append(segment)
        if valid_time[i]: groups[(f['period'], segment)].append((f['clock_us'], i))
    start = round(clock_seconds(bundle['selection']['start_timestamp'])*1e6)
    window = round(config.window_seconds*1e6)
    result = []; cache = {}
    for i, frame in enumerate(frames):
        now = frame['clock_us']; group = groups.get((frame['period'], segments[i]), [])
        if config.mode == 'rolling': a, b = (now-window, now) if now is not None else (None, None)
        elif config.mode == 'fixed': a, b = start-window, start
        else: a, b = start+round(config.start_offset*1e6), start+round(config.end_offset*1e6)
        eligible = valid_time[i] and b is not None and now >= b
        indexes = [j for _, j in group[bisect_left(group, (a, -1)):bisect_left(group, (b, -1))]] if eligible else []
        key = (a, b, tuple(indexes), eligible)
        if key not in cache:
            nominal = max(1, (b-a+99_999)//100_000) if a is not None and b is not None else 0
            composition = [sorted(p['player_id'] for p in frames[j]['populations'][population]['players']) for j in indexes]
            issues = []
            if not eligible: issues.append('Invalid/nonunique clock or reference has not ended; retrospective evaluation unavailable')
            if len(indexes) < nominal: issues.append('Reference clipped by selected interval, discontinuity or missing observations')
            if len({tuple(v) for v in composition}) > 1: issues.append('Player composition varies within reference')
            stats = {}
            for metric in metrics:
                selected = [j for j in indexes if frames[j]['populations'][population]['statuses'][metric] in VALID]
                values = [frames[j]['populations'][population]['metrics'][metric] for j in selected]
                coverage = len(selected)/nominal if nominal else 0.0
                enough = eligible and len(values) >= config.min_frames and coverage >= config.min_coverage
                center = median(values) if values else None
                representative = min(selected, key=lambda j: (abs(frames[j]['populations'][population]['metrics'][metric]-center), j)) if selected else None
                stats[metric] = dict(status='VALID' if enough else 'NOT_EVALUATED', median=center,
                    sd=pstdev(values) if values else None, mad=median(abs(v-center) for v in values) if values else None,
                    evaluable=len(selected), coverage=coverage, indexes=selected, representative=representative,
                    denominators=sorted({frames[j]['populations'][population]['denominators'][metric] for j in selected}))
            cache[key] = dict(population=population, requested_start_us=a, requested_end_us=b,
                minimum_frames=config.min_frames, minimum_coverage=config.min_coverage,
                available=len(indexes), nominal_slots=nominal, indexes=indexes,
                observed_start_us=frames[indexes[0]]['clock_us'] if indexes else None,
                observed_last_us=frames[indexes[-1]]['clock_us'] if indexes else None,
                compositions=[list(v) for v in sorted({tuple(c) for c in composition})],
                issues=issues, metrics=stats)
        result.append(dict(cache[key], frame_index=i, segment=segments[i], temporal_valid=valid_time[i]))
    return result
