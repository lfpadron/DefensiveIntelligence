"""Original 25 Hz continuity and strictly retrospective circular windows."""
from collections import Counter
import math
from .readiness_circular import difference, summary


def contiguous(a, b):
    return (a is not None and a['period'] == b['period'] and a['frame'] is not None and b['frame'] == a['frame']+1
        and b['ordinal'] == a['ordinal']+1 and a['clock_us'] is not None and b['clock_us'] is not None
        and b['clock_us']-a['clock_us'] == 40_000 and a.get('temporal_valid', True) and b.get('temporal_valid', True))


def validity(frames):
    clocks = Counter((r['period'], r['clock_us']) for r in frames); ids = Counter((r['period'], r['frame']) for r in frames)
    return [r['clock_us'] is not None and r['frame'] is not None and clocks[r['period'], r['clock_us']] == 1
        and ids[r['period'], r['frame']] == 1 for r in frames]


def dynamics(rows, config):
    previous = None; segment = []
    for row in rows:
        continuous = contiguous(previous, row)
        if not continuous: segment = []
        segment.append(row); clock = row['clock_us']; temporal = {}
        for metric, axial in [('torso_axis', True), ('torso_front', False)]:
            current = row['anatomy']['metrics'][metric]['value']
            prior = previous['anatomy']['metrics'][metric]['value'] if previous and continuous else None
            delta = difference(prior, current, axial)
            # A missing angle breaks its own metric window even when positions continue.
            history = []
            for item in reversed(segment):
                value = item['anatomy']['metrics'][metric]['value']
                if value is None or not item['temporal_valid'] or clock is None: break
                if clock-item['clock_us'] > round(config.angular_window*1e6): break
                history.append(item)
            history.reverse(); samples = [r['anatomy']['metrics'][metric]['value'] for r in history]
            span = (history[-1]['clock_us']-history[0]['clock_us'])/1e6 if history else 0
            endpoint = difference(samples[0], samples[-1], axial) if samples else difference(None, None, axial)
            temporal[metric] = dict(change=delta, raw_rate_deg_s=delta['signed']/.04 if delta['signed'] is not None else None,
                retrospective_summary=summary(samples, axial), retrospective_supported_seconds=span,
                window_rate_deg_s=endpoint['signed']/span if endpoint['signed'] is not None and span >= math.floor(config.angular_window*25+1e-9)/25-1e-9 and span > 0 else None,
                effective_requested_span_seconds=math.floor(config.angular_window*25+1e-9)/25,
                window_seconds=config.angular_window, window_semantics='Retrospective including current observation; original values unchanged',
                warning='Finite-difference orientation rates are noise-sensitive; not validated physical turn rates')
        row['dynamics'] = temporal; previous = row
