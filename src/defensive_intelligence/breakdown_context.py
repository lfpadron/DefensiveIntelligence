"""Delivered context retained separately from geometric candidate definition."""
from .contextual_contracts import EPV_FIELDS, PRESSURE_FIELDS


def frame_context(frame):
    context = frame.get('context', {})
    events = context.get('events', [])
    fields = []
    for event in events:
        delivered = event.get('delivered_fields', {})
        fields.append(dict(event_id=event.get('event_id'),
            epv={k: v for k, v in delivered.items() if k in EPV_FIELDS},
            pressure={k: v for k, v in delivered.items() if k in PRESSURE_FIELDS}))
    return dict(frame=frame['frame'], period=frame['period'], clock_us=frame['clock_us'],
        analyzed_team=frame['analyzed_team'], tracking_possession=frame.get('tracking_possession'),
        tracking_group_team=frame.get('tracking_group_team'), tracking_player_team_inferred=frame.get('tracking_player_team_inferred'),
        phase_possession=frame.get('phase_possession', []), phases=context.get('phases', []), events=events,
        delivered_values=fields, warnings=list(dict.fromkeys([*frame.get('issues', []), *context.get('warnings', [])])))


def associate(candidates, contexts, quality):
    for candidate in candidates:
        indexes = range(candidate['start_index'], candidate['last_index']+1)
        phases = sorted({p['index'] for i in indexes for p in contexts[i]['phases'] if p.get('index') is not None})
        events = sorted({str(e.get('event_id')) for i in indexes for e in contexts[i]['events']})
        warnings = list(dict.fromkeys(w for i in indexes for w in quality[i]['issues']+contexts[i]['warnings']))
        candidate.update(official_phases=phases, event_ids=events, warnings=warnings,
            observation_quality='Warnings present' if warnings else 'No recorded warnings (not validated)',
            context_availability=dict(phase=bool(phases), events=bool(events),
                epv=any(v['epv'] for i in indexes for v in contexts[i]['delivered_values']),
                pressure=any(v['pressure'] for i in indexes for v in contexts[i]['delivered_values'])))
