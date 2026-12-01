"""Elapsed-clock persistence and gap-safe candidate grouping."""
from .episode_runtime import digest
from typing import Any


def segment_candidates(timeline, config, identity):
    runs = []; active: dict[str, Any] | None = None
    def close(end_index, reason):
        nonlocal active
        if active is None: return
        first, last = active['indexes'][0], active['indexes'][-1]
        a, b = timeline[first], timeline[last]
        duration = (b['clock_us']-a['clock_us'])/1e6
        if active['confirmation_index'] is not None:
            runs.append(dict(active, start_index=first, last_index=last, end_index=end_index,
                period=a['period'], segment=a['segment'], start_us=a['clock_us'], last_us=b['clock_us'],
                end_us=timeline[end_index]['clock_us'] if end_index is not None else None,
                supported_seconds=duration, end_reason=reason, end_known=end_index is not None,
                truncated_right=reason == 'selection_boundary', truncated_left=first == 0,
                start_unknown=first == 0 or timeline[first-1]['decision'] is None or timeline[first-1]['segment'] != a['segment']))
        active = None
    for i, row in enumerate(timeline):
        if active and row['segment'] != timeline[active['indexes'][-1]]['segment']: close(None, 'discontinuity')
        if row['decision'] is None: close(None, 'not_evaluated'); continue
        if row['decision'] is False: close(i, 'threshold_no_longer_exceeded'); continue
        if active is None: active = dict(indexes=[], confirmation_index=None)
        assert active is not None
        active['indexes'].append(i)
        if active['confirmation_index'] is None and row['clock_us']-timeline[active['indexes'][0]]['clock_us'] >= round(config.persistence_seconds*1e6):
            active['confirmation_index'] = i
    close(None, 'selection_boundary')
    groups = []
    for run in runs:
        previous = groups[-1][-1] if groups else None
        gap = ((run['start_us']-previous['end_us'])/1e6) if previous and previous['end_known'] else None
        merge = (previous and previous['segment'] == run['segment'] and previous['period'] == run['period']
            and gap is not None and gap < config.separation_seconds
            and all(r['decision'] is False for r in timeline[previous['end_index']:run['start_index']]))
        if merge: groups[-1].append(run)
        else: groups.append([run])
    candidates = []
    for group in groups:
        first, last = group[0], group[-1]; indexes = [i for r in group for i in r['indexes']]
        peaks = {}; triggering = []
        for threshold in config.thresholds:
            name = threshold.indicator
            if any(timeline[i]['indicators'][name]['triggered'] is True for i in indexes): triggering.append(name)
            eligible = [i for i in indexes if timeline[i]['indicators'][name]['absolute'] is not None]
            if eligible:
                peak = max(eligible, key=lambda i: timeline[i]['indicators'][name]['absolute'])
                peaks[name] = dict(frame_index=peak, frame=timeline[peak]['frame'], clock_us=timeline[peak]['clock_us'],
                    **timeline[peak]['indicators'][name], maximum_value=max(timeline[i]['indicators'][name]['value'] for i in eligible))
        preferred = next((t.indicator for t in config.thresholds if t.indicator in peaks and t.indicator in triggering), None)
        candidates.append(dict(candidate_id='dbc-'+digest(dict(analysis=identity, start=first['start_index'], last=last['last_index']))[:16],
            kind='Derived Breakdown Candidate', label='Defensive Breakdown Candidate',
            period=first['period'], segment=first['segment'], start_index=first['start_index'], last_index=last['last_index'],
            confirmation_index=first['confirmation_index'], end_index=last['end_index'],
            start_us=first['start_us'], last_us=last['last_us'], end_us=last['end_us'],
            supported_seconds=sum(r['supported_seconds'] for r in group), span_seconds=(last['last_us']-first['start_us'])/1e6,
            end_known=last['end_known'], end_reason=last['end_reason'], truncated_left=first['truncated_left'],
            truncated_right=last['truncated_right'], start_unknown=first['start_unknown'],
            runs=group, triggering_indicators=triggering, peaks=peaks, representative_peak_indicator=preferred,
            peak_index=peaks[preferred]['frame_index'] if preferred else first['start_index']))
    return candidates
