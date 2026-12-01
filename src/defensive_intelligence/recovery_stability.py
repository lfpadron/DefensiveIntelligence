"""Elapsed-time runs and explicit censoring, without filling missing observations."""
from .shape_temporal import contiguous


def runs(rows, persistence):
    output = []; active = None; previous = None
    for row in rows:
        continuous = contiguous(previous, row)
        if active is not None and (not continuous or row['decision'] is not True):
            active['exit_index'] = row['frame_index'] if continuous and row['decision'] is False else None
            active['exit_unknown'] = not continuous or row['decision'] is None
            active = None
        if row['decision'] is True:
            if active is None:
                active = dict(start_index=row['frame_index'], start_us=row['clock_us'],
                    crossing_uncertain=not continuous or previous is None or previous['decision'] is None,
                    confirmation_index=None, confirmation_us=None, exit_index=None, exit_unknown=True)
                output.append(active)
            active.update(last_index=row['frame_index'], last_us=row['clock_us'],
                stability_seconds=(row['clock_us']-active['start_us'])/1e6)
            if active['confirmation_index'] is None and row['clock_us']-active['start_us'] >= round(persistence*1e6):
                active.update(confirmation_index=row['frame_index'], confirmation_us=row['clock_us'])
        previous = row
    return output


def classify(rows, intervals, window, reference_evaluable):
    reasons = list(window.get('censoring', []))
    if not window['applicable']: return 'NOT_APPLICABLE', reasons
    if not reference_evaluable or not any(r['decision'] is not None for r in rows): return 'NOT_EVALUATED', reasons
    gap = (len(rows) != window['effective_slots'] or any(r['decision'] is None for r in rows)
        or any(not contiguous(a, b) for a, b in zip(rows, rows[1:]))
        or not rows or rows[0]['clock_us'] != window['start_us'])
    if gap: reasons.append('CENSORED_BY_DATA_GAP')
    if any(r['confirmation_index'] is not None for r in intervals): return 'RECOVERY_CRITERION_MET', reasons
    if intervals: return 'RETURN_OBSERVED_NOT_CONFIRMED', reasons
    return (reasons[0] if reasons else 'RECOVERY_NOT_OBSERVED_WITHIN_WINDOW'), reasons
