"""Signed metric changes, backward rates and three-valued threshold decisions."""
from .shape_contracts import VALID
from .shape_temporal import contiguous
from math import isfinite


def change(value, reference):
    if value is None or reference is None:
        return dict(absolute=None, relative=None, status='NOT_EVALUATED', relative_status='NOT_EVALUATED')
    absolute = value-reference; relative = absolute/abs(reference) if reference else None
    return dict(absolute=absolute if isfinite(absolute) else None,
        relative=relative if relative is not None and isfinite(relative) else None,
        status='VALID' if isfinite(absolute) else 'NOT_EVALUATED',
        relative_status='NOT_APPLICABLE' if reference == 0 else 'VALID' if relative is not None and isfinite(relative) else 'NOT_EVALUATED')


def combine(values, rule):
    if rule == 'ANY': return True if True in values else None if None in values else False
    return False if False in values else None if None in values else True


def evaluate(bundle, references, config):
    frames = bundle['frames']; rows = []
    for i, (frame, reference) in enumerate(zip(frames, references)):
        population = frame['populations'][config.population]; evidence = {}
        for threshold in config.thresholds:
            name = threshold.indicator; ref = reference['metrics'][name]
            current = population['metrics'][name] if population['statuses'][name] in VALID else None
            base = ref['median'] if ref['status'] == 'VALID' and reference['temporal_valid'] else None
            delta = change(current, base); decisions = []; effective = None
            if threshold.absolute is not None: decisions.append(delta['absolute'] > threshold.absolute if delta['absolute'] is not None else None)
            if threshold.relative is not None: decisions.append(delta['relative'] > threshold.relative if delta['relative'] is not None else None)
            # Each enabled criterion must be evaluable. In particular a zero reference
            # never silently deactivates an enabled relative criterion.
            triggered = None if None in decisions else all(decisions)
            if base is not None and (threshold.relative is None or base != 0):
                effective = base+max([threshold.absolute or 0, abs(base)*(threshold.relative or 0)])
                if not isfinite(effective): effective = None
            rate = None
            if i and reference['temporal_valid'] and references[i-1]['temporal_valid'] and contiguous(frames[i-1], frame):
                previous = frames[i-1]['populations'][config.population]
                if current is not None and previous['statuses'][name] in VALID:
                    rate = (current-previous['metrics'][name])/((frame['clock_us']-frames[i-1]['clock_us'])/1e6)
                    if not isfinite(rate): rate = None
            evidence[name] = dict(value=current, reference=base, **delta, rate=rate, threshold=effective,
                triggered=triggered, denominator=population['denominators'][name], reference_count=ref['evaluable'])
        decision = combine([e['triggered'] for e in evidence.values()], config.combination)
        rows.append(dict(frame_index=i, period=frame['period'], frame=frame['frame'], ordinal=frame['ordinal'],
            clock_us=frame['clock_us'], timestamp=frame['timestamp'], segment=reference['segment'],
            relative_seconds=frame['relative_seconds'], decision=decision,
            status='NOT_EVALUATED' if decision is None else 'EVALUATED', indicators=evidence))
    return rows
