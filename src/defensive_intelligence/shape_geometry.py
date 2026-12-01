"""Equal-weight observed-point geometry in original XY metres (methodology v1)."""
from math import dist, fsum, hypot, isfinite, sqrt
from statistics import mean, median, pstdev
from typing import Any
from .shape_contracts import METRICS


def convex_hull(points):
    """Andrew monotone chain; coincident vertices removed, player records retained."""
    points = sorted(set(tuple(p) for p in points))
    if len(points) < 2:
        return points
    def cross(o, a, b):
        return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    halves = []
    for ordered in (points, list(reversed(points))):
        half = []
        for p in ordered:
            while len(half) >= 2 and cross(half[-2], half[-1], p) <= 0:
                half.pop()
            half.append(p)
        halves.append(half[:-1])
    return halves[0]+halves[1]


def geometry(players, ball, *, unavailable=None):
    """Distinct identifiable players with finite XY only; no population inference."""
    if len({p['player_id'] for p in players}) != len(players):
        raise ValueError('Duplicate geometry player identities')
    if any(len(p['xy']) != 2 or not all(isfinite(v) for v in p['xy']) for p in players):
        raise ValueError('Geometry requires finite XY')
    n = len(players)
    status = unavailable or 'INSUFFICIENT_POPULATION'
    result: dict[str, Any] = dict(metrics={m: None for m in METRICS}, statuses={m: status for m in METRICS},
        denominators={m: n*(n-1)//2 if m.startswith('pair_') else n for m in METRICS}, players=[], pairs=[], geometry={}, ball_order=[])
    if unavailable or not n:
        return result
    def put(key, value, denominator=n):
        result['metrics'][key] = value
        result['statuses'][key] = ('VALID_ZERO' if value == 0 else 'VALID') if isfinite(value) else 'NOT_EVALUATED'
        if not isfinite(value): result['metrics'][key] = None
        result['denominators'][key] = denominator
    points = [p['xy'] for p in players]
    xs, ys = list(zip(*points))
    # Offset sums reduce cancellation when coordinates are translated far from origin.
    c = (xs[0]+fsum(x-xs[0] for x in xs)/n, ys[0]+fsum(y-ys[0] for y in ys)/n)
    radii = [dist(p, c) for p in points]
    width, depth = max(ys)-min(ys), max(xs)-min(xs)
    hull = convex_hull(points)
    area = abs(fsum((a[0]-hull[0][0])*(b[1]-hull[0][1])-(a[1]-hull[0][1])*(b[0]-hull[0][0])
                    for a, b in zip(hull, hull[1:]+hull[:1])))/2
    values = dict(width=width, depth=depth, rectangle_area=width*depth, hull_area=area,
        centroid_x=c[0], centroid_y=c[1], radius_mean=mean(radii), radius_median=median(radii),
        radius_max=max(radii), dispersion_rms=hypot(*radii)/sqrt(n),
        dispersion_x=hypot(*(x-c[0] for x in xs))/sqrt(n), dispersion_y=hypot(*(y-c[1] for y in ys))/sqrt(n))
    for k, v in values.items(): put(k, v)
    if len(hull) >= 3 and area > 0:
        put('hull_perimeter', fsum(dist(a, b) for a, b in zip(hull, hull[1:]+hull[:1])))
    else:
        result['statuses']['hull_perimeter'] = 'NOT_APPLICABLE'
        result['denominators']['hull_perimeter'] = n
    result['geometry'] = dict(centroid=c, bounds=[min(xs), min(ys), max(xs), max(ys)],
                              hull=hull, hull_kind='polygon' if area > 0 else 'segment' if len(hull) > 1 else 'point')
    neighbors = {p['player_id']: [] for p in players}
    for i, a in enumerate(players):
        for b in players[i+1:]:
            d = dist(a['xy'], b['xy'])
            result['pairs'].append([a['player_id'], b['player_id'], d])
            neighbors[a['player_id']].append((d, b['player_id']))
            neighbors[b['player_id']].append((d, a['player_id']))
    nearest = []
    for p, radius in zip(players, radii):
        candidates = neighbors[p['player_id']]
        d = min((v[0] for v in candidates), default=None)
        if d is not None: nearest.append(d)
        result['players'].append(dict(p, radius=radius, nearest_distance=d,
            nearest_ids=sorted(v[1] for v in candidates if v[0] == d),
            ball_distance=dist(p['xy'], ball['xy']) if ball['xy'] is not None else None))
    if n >= 2:
        distances = [p[2] for p in result['pairs']]
        put('pair_mean', mean(distances), len(distances)); put('pair_median', median(distances), len(distances))
        for suffix, fn in [('mean', mean), ('median', median), ('min', min), ('max', max), ('sd', pstdev)]:
            put('nearest_'+suffix, fn(nearest))
    if ball['xy'] is None:
        for m in ('ball_centroid', 'ball_nearest', 'ball_second'):
            result['statuses'][m] = 'MISSING_DATA'; result['denominators'][m] = n
    else:
        put('ball_centroid', dist(ball['xy'], c))
        ordered = sorted(result['players'], key=lambda p: (p['ball_distance'], p['player_id']))
        for rank, key in enumerate(('ball_nearest', 'ball_second')):
            if n > rank:
                p = ordered[rank]; put(key, p['ball_distance'])
                result['ball_order'].append(dict(rank=rank+1, player_id=p['player_id'], distance=p['ball_distance'],
                    detection=p['detection'], ball_detection=ball['detection'],
                    tied_ids=[q['player_id'] for q in ordered if q['ball_distance'] == p['ball_distance']]))
    return result
