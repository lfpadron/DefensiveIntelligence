"""Signed independent scalar diagnostics, never a weighted recovery score."""
import math


def scalar(value, reference, peak, clock_us):
    p = peak.get('value') if peak else None
    tp = peak.get('clock_us') if peak else None
    valid = value is not None and reference is not None and p is not None
    denominator = p-reference if valid else None
    magnitude = p-value if valid else None
    elapsed = (clock_us-tp)/1e6 if clock_us is not None and tp is not None else None
    values = dict(magnitude=magnitude, proportion=100*magnitude/denominator if magnitude is not None and denominator else None,
        proportion_denominator=denominator, rate=magnitude/elapsed if valid and elapsed and elapsed > 0 else None,
        residual=value-reference if value is not None and reference is not None else None,
        elapsed_since_indicator_peak=elapsed)
    return {k: v if v is None or math.isfinite(v) else None for k, v in values.items()}


def temporal(candidate, timeline, first_us, confirmed_us, anchor_us):
    result = {}
    for name, field in [('onset', 'start_index'), ('candidate_confirmation', 'confirmation_index'),
                        ('representative_peak', 'peak_index'), ('candidate_end', 'end_index')]:
        i = candidate[field]; clock = timeline[i]['clock_us'] if i is not None else None
        result['seconds_from_'+name+'_to_first_return'] = (first_us-clock)/1e6 if first_us is not None and clock is not None else None
    result['seconds_to_confirmed_stability'] = (confirmed_us-anchor_us)/1e6 if confirmed_us is not None else None
    return result
