"""Pure frozen-reference recovery analysis over bounded original F3.1 observations."""
import math
from typing import Any
from .shape_contracts import VALID, UNITS
from .temporal_reference import temporal_validity
from .breakdown_detectors import combine
from .recovery_metrics import scalar, temporal
from .recovery_stability import runs, classify


def band(reference, config):
    if reference is None or not math.isfinite(reference) or (reference == 0 and config.tolerance_mode == 'relative'):
        return None, None
    delta = config.tolerance if config.tolerance_mode == 'absolute' else abs(reference)*config.tolerance
    lower, upper = reference-delta, reference+delta
    if not math.isfinite(lower) or not math.isfinite(upper): return None, None
    return lower if config.band == 'symmetric' else None, upper


def evaluate(result, bundle, candidate, config, window, reference, prepared):
    population = result['configuration']['population']; metrics = list(reference['metrics'])
    validity = temporal_validity(bundle['frames']); rows: list[dict[str, Any]] = []
    for i, frame in enumerate(bundle['frames']):
        clock = frame['clock_us']
        if not window['applicable'] or clock is None or not window['start_us'] <= clock < window['effective_end_us']: continue
        if frame['period'] != candidate['period']: continue
        values = {}; current = frame['populations'][population]
        for metric in metrics:
            ref = reference['metrics'][metric]; r = ref['median'] if ref['status'] == 'VALID' else None
            v = current['metrics'][metric] if current['statuses'][metric] in VALID and validity[i] else None
            low, high = band(r, config)
            inside = (v <= high and (low is None or v >= low)) if high is not None and v is not None else None
            values[metric] = dict(value=v, reference=r, lower=low, upper=high, in_range=inside,
                unit=UNITS[metric], rate_unit=UNITS[metric]+'/s', proportion_unit='%', denominator=current['denominators'][metric],
                **scalar(v, r, candidate['peaks'].get(metric), clock))
        decision = combine([v['in_range'] for v in values.values()], config.combination)
        q = prepared['quality'][i]
        conditioned = q['composition_changed'] or (q.get('expected_coverage') is not None and q['expected_coverage'] < 1)
        rows.append(dict(frame_index=i, period=frame['period'], frame=frame['frame'], ordinal=frame['ordinal'],
            timestamp=frame['timestamp'], clock_us=clock, decision=decision, indicators=values,
            composition_conditioned=conditioned, temporal_valid=validity[i]))
    intervals = runs(rows, config.persistence_seconds)
    reference_evaluable = any(band(r['median'] if r['status'] == 'VALID' else None, config)[1] is not None for r in reference['metrics'].values())
    status, reasons = classify(rows, intervals, window, reference_evaluable)
    first = intervals[0] if intervals else None
    confirmed = next((r for r in intervals if r['confirmation_index'] is not None), None)
    first_us = first['start_us'] if first else None; confirmation_us = confirmed['confirmation_us'] if confirmed else None
    indexes = {r['frame_index'] for r in rows}
    conditioned = any(r['composition_conditioned'] and r['decision'] is True for r in rows)
    summary = dict(status=status, censoring=reasons, first_return_index=first['start_index'] if first else None,
        first_return_us=first_us, confirmation_index=confirmed['confirmation_index'] if confirmed else None,
        confirmation_us=confirmation_us, first_return_crossing_uncertain=first['crossing_uncertain'] if first else None,
        onset_uncertain=candidate['start_unknown'], stability_seconds=confirmed['stability_seconds'] if confirmed else first['stability_seconds'] if first else None,
        subsequent_excursions=sum(r['exit_index'] is not None for r in intervals), reentries=max(0, len(intervals)-1),
        available_records=len(rows), evaluable_records=sum(r['decision'] is not None for r in rows),
        coverage=sum(r['decision'] is not None for r in rows)/window['effective_slots'] if window.get('effective_slots') else None,
        coverage_denominator=window.get('effective_slots'), composition_conditioned=conditioned,
        interpretation='Composition-conditioned observable geometry; no confirmed defensive recovery' if conditioned else 'Geometric criterion only; tactical recovery not established',
        **temporal(candidate, result['timeline'], first_us, confirmation_us, window.get('start_us', 0)))
    summary['post_confirmation_stability_seconds'] = (confirmed['last_us']-confirmed['confirmation_us'])/1e6 if confirmed else None
    indicator_results = {}
    for metric in metrics:
        individual = [dict(row, decision=row['indicators'][metric]['in_range']) for row in rows]
        periods = runs(individual, config.persistence_seconds)
        ref = reference['metrics'][metric]
        available = band(ref['median'] if ref['status'] == 'VALID' else None, config)[1] is not None
        state, censored = classify(individual, periods, window, available)
        entry = periods[0] if periods else None
        stable = next((r for r in periods if r['confirmation_index'] is not None), None)
        peak = candidate['peaks'].get(metric)
        indicator_results[metric] = dict(status=state, censoring=censored, intervals=periods,
            first_return_index=entry['start_index'] if entry else None,
            confirmation_index=stable['confirmation_index'] if stable else None,
            seconds_from_own_peak_to_first_return=(entry['start_us']-peak['clock_us'])/1e6 if entry and peak else None,
            post_confirmation_stability_seconds=(stable['last_us']-stable['confirmation_us'])/1e6 if stable else None)
    metric_rows = []
    for label, idx in [('first_return', summary['first_return_index']), ('confirmation', summary['confirmation_index']),
                       ('last_observation', rows[-1]['frame_index'] if rows else None)]:
        row = next((r for r in rows if r['frame_index'] == idx), None)
        if row:
            metric_rows.extend(dict(anchor=label, frame=row['frame'], clock_us=row['clock_us'], indicator=m,
                peak=candidate['peaks'].get(m), **v) for m, v in row['indicators'].items())
    warnings = list(dict.fromkeys([*candidate.get('warnings', []), *[issue for i in indexes for issue in prepared['quality'][i]['issues']]]))
    return dict(candidate_id=candidate['candidate_id'], label='Defensive Recovery Candidate', original_candidate=candidate,
        population=population, indicators=metrics, reference=reference, window=window, summary=summary,
        timeline=rows, intervals=intervals, indicator_results=indicator_results, metrics=metric_rows, warnings=warnings,
        observation_quality=[prepared['quality'][i] for i in sorted(indexes)],
        context=[prepared['contexts'][i] for i in sorted(indexes)],
        population_comparison=[r for r in prepared['populations'] if r['frame_index'] in indexes])
