"""Composition and common-player diagnostics from stored F3.1 coordinates only."""
from statistics import median
from .shape_contracts import VALID, POPULATIONS
from .shape_geometry import geometry
from .breakdown_detectors import change


class DiagnosticGeometry:
    def __init__(self, bundle):
        self.bundle = bundle; self.cache = {}; self.calculations = 0

    def subset(self, index, population, ids):
        frame = self.bundle['frames'][index]; original = frame['populations'][population]
        if set(ids) == {p['player_id'] for p in original['players']}: return original
        key = (index, population, tuple(sorted(ids)))
        if key not in self.cache:
            self.cache[key] = geometry([p for p in original['players'] if p['player_id'] in ids], frame['ball'])
            self.calculations += 1
        return self.cache[key]


def common_changes(bundle, index, population, reference, diagnostics):
    current = bundle['frames'][index]['populations'][population]
    ids = {p['player_id'] for p in current['players']}; output = {}
    for metric, ref in reference['metrics'].items():
        common = set(ids)
        for j in ref['indexes']:
            common.intersection_update(p['player_id'] for p in bundle['frames'][j]['populations'][population]['players'])
        if not ref['indexes']: common.clear()
        value = None; baseline = None; count = 0
        if ref['status'] == 'VALID' and common:
            now = diagnostics.subset(index, population, common)
            prior = [diagnostics.subset(j, population, common) for j in ref['indexes']]
            values = [r['metrics'][metric] for r in prior if r['statuses'][metric] in VALID]
            count = len(values)
            if count == len(prior) and now['statuses'][metric] in VALID:
                value = now['metrics'][metric]; baseline = median(values)
        output[metric] = dict(ids=sorted(common), players=len(common), pairs=len(common)*(len(common)-1)//2,
            reference_frames=count, original_reference_frames=ref['evaluable'], value=value, reference=baseline,
            **change(value, baseline))
    return output


def player_changes(bundle, index, population, reference):
    current = bundle['frames'][index]['populations'][population]; result = []
    for p in current['players']:
        for field in ('radius', 'nearest_distance', 'ball_distance'):
            # Only preceding observations within the reference are applicable.
            values = [q[field] for j in reference['indexes'] for q in bundle['frames'][j]['populations'][population]['players']
                      if q['player_id'] == p['player_id'] and q.get(field) is not None]
            enough = (len(values) >= reference['minimum_frames'] and reference['nominal_slots'] > 0
                and len(values)/reference['nominal_slots'] >= reference['minimum_coverage'])
            result.append(dict(player_id=p['player_id'], indicator=field, value=p.get(field),
                reference_count=len(values), reference_available=reference['available'],
                nearest_ids=p.get('nearest_ids', []), detection=p['detection'],
                **change(p.get(field), median(values) if enough else None)))
    return result


def observation_rows(bundle, references, population, diagnostics):
    rows = []
    for i, (frame, reference) in enumerate(zip(bundle['frames'], references)):
        r = frame['populations'][population]; ids = sorted(p['player_id'] for p in r['players'])
        changed = any(ids != group for group in reference['compositions'])
        issues = list(dict.fromkeys([*frame['issues'], *r['quality']['issues'], *reference['issues']]))
        if changed: issues.append('Current/reference player composition differs; change is not attributable solely to motion')
        if r['quality']['extrapolated']: issues.append('Extrapolated player positions included')
        if r['quality']['unknown_detection']: issues.append('Unknown player detection flags included')
        if not r['quality']['ball_available']: issues.append('Ball coordinates unavailable')
        rows.append(dict(frame_index=i, frame=frame['frame'], clock_us=frame['clock_us'], population=population,
            included_ids=ids, composition_changed=changed, **dict(r['quality'], issues=issues),
            ball_order=r['ball_order'], common_players=common_changes(bundle, i, population, reference, diagnostics),
            player_changes=player_changes(bundle, i, population, reference)))
    return rows


def population_comparison(bundle, references_by_population):
    rows = []
    for i, frame in enumerate(bundle['frames']):
        for population in POPULATIONS:
            r = frame['populations'][population]
            for metric, ref in references_by_population[population][i]['metrics'].items():
                value = r['metrics'][metric] if r['statuses'][metric] in VALID else None
                base = ref['median'] if ref['status'] == 'VALID' else None
                rows.append(dict(frame_index=i, population=population, indicator=metric,
                    included=r['quality']['included'], value=value, reference=base, **change(value, base)))
    return rows
