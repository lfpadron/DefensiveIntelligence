"""Descriptive summaries and observation-selection sensitivity, no inference."""
from math import floor, ceil
from statistics import mean, median, pstdev
from .shape_contracts import METRICS, POPULATIONS, UNITS, VALID


def quantile(values, q):
    ordered = sorted(values); h = (len(ordered)-1)*q
    return ordered[floor(h)]*(1-h+floor(h))+ordered[ceil(h)]*(h-floor(h))


def summarize(frames):
    rows = []
    for zone in ('all', 'before', 'official', 'after'):
        selected = [f for f in frames if zone == 'all' or f['zone'] == zone]
        for population in POPULATIONS:
            for metric in METRICS:
                values = [f['populations'][population]['metrics'][metric] for f in selected
                          if f['populations'][population]['statuses'][metric] in VALID]
                denoms = sorted({f['populations'][population]['denominators'][metric] for f in selected
                                if f['populations'][population]['statuses'][metric] in VALID})
                rows.append(dict(zone=zone, population=population, metric=metric, unit=UNITS[metric],
                    frames=len(selected), evaluable=len(values), non_evaluable=len(selected)-len(values),
                    coverage=len(values)/len(selected) if selected else None, per_frame_denominators=denoms,
                    mean=mean(values) if values else None, median=median(values) if values else None,
                    min=min(values) if values else None, max=max(values) if values else None,
                    population_sd=pstdev(values) if values else None,
                    percentiles={str(q): quantile(values, q/100) if values else None for q in (10, 25, 50, 75, 90)}))
    return rows


def sensitivity(frame):
    rows = []
    for population in ('full_team', 'outfield'):
        a, b = frame['populations'][population], frame['populations']['detected_'+population]
        for metric in METRICS:
            valid = a['statuses'][metric] in VALID and b['statuses'][metric] in VALID
            x, y = a['metrics'][metric], b['metrics'][metric]
            rows.append(dict(population=population, metric=metric, unit=UNITS[metric], all_valid=x, detected_only=y,
                all_status=a['statuses'][metric], detected_status=b['statuses'][metric],
                all_players=a['quality']['included'], detected_players=b['quality']['included'],
                status='VALID' if valid else 'NOT_EVALUATED', signed_difference=y-x if valid else None,
                absolute_difference=abs(y-x) if valid else None,
                relative_difference=abs(y-x)/abs(x) if valid and x != 0 else None,
                relative_status='NOT_EVALUATED' if not valid else 'NOT_APPLICABLE' if x == 0 else 'VALID'))
    return rows
