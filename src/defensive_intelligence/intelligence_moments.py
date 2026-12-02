"""Official and derived moments share clocks, never interchangeable frame IDs."""
from .contextual_contracts import clock_seconds
from .episode_runtime import digest
from .intelligence_projections import inside, moment, timeline_row, finite

LAYERS = ('Official phases', 'Shape indicators', 'Breakdown candidates', 'Candidate moments',
          'Recovery moments', 'Recovery stability', 'Readiness metrics', 'Dynamic Events',
          'EPV and pressure observations', 'Observation availability and quality')


def build_moments(request, official_rows, evidence, user_frame=None):
    output = []
    selected_episode = next((r['episode_id'] for r in official_rows if r['period']==request.selection['period'] and r['phase_id']==request.selection['phase_id']),None)
    for phase in official_rows:
        if phase['period'] != request.selection['period']: continue
        for edge in ('start','end'):
            seconds = phase.get(edge+'_seconds')
            if seconds is None: continue
            row = dict(period=phase['period'], clock_us=round(seconds*1e6), frame=phase[edge+'_frame'])
            if inside(row,request):
                output.append(dict(moment('Official phase '+edge,row,'SkillCorner phases'), origin='Official',
                    episode_id=phase['episode_id'], phase_id=phase['phase_id'], team_id=phase['defending_team'],
                    boundary_semantics='Original half-open phase boundary', availability='Original catalog boundary'))
    for e in evidence.values():
        for m in e.get('projection',{}).get('moments',[]):
            output.append(dict(m, team_id=request.team_id, episode_id=selected_episode, availability=e['status']))
    # Dynamic event fields remain endpoint observations, never carried forward.
    known = {}
    for e in evidence.values():
        for r in e.get('projection',{}).get('timeline',[]):
            if r['frame_domain']=='xy': known.setdefault((r['period'],r['frame']),set()).add(r['clock_us'])
    seen = set()
    for e in evidence.values():
        for ctx in e.get('projection',{}).get('context',[]):
            for event in ctx.get('events',[]):
                for edge in ('start','end'):
                    frame = event.get('frame_'+edge); seconds = clock_seconds(event.get('time_'+edge)); period=event.get('period')
                    identity=(event.get('event_id'),period,edge,frame)
                    if identity in seen or seconds is None: continue
                    seen.add(identity); clock=round(seconds*1e6)
                    row=dict(frame=frame,clock_us=clock,period=period)
                    if not inside(row,request): continue
                    clocks=known.get((period,frame),set()); agrees=clocks=={clock}
                    output.append(dict(moment('Dynamic event '+edge,row,'SkillCorner Dynamic Events'),origin='Official',
                        event_id=event.get('event_id'), event_type=event.get('event_type'),team_id=event.get('team_id'),
                        episode_id=selected_episode, temporal_association='Exact original XY clock' if agrees else 'Unverified or conflicting original clock',
                        uncertain=not agrees, availability='Original endpoint',delivered_fields=event.get('delivered_fields',{}),warnings=event.get('warnings',[])))
    if user_frame:
        if not inside(user_frame,request): raise ValueError('User frame outside authorized interval')
        output.append(dict(moment('User-selected frame',user_frame,user_frame['provenance'],domain=user_frame['frame_domain']),
            origin='User',team_id=request.team_id,availability='Original observation'))
    for row in output: row['moment_id']=digest(row)[:20]
    return sorted(output,key=lambda r:(r['period'],r['clock_us'],r['kind'],r.get('indicator') or ''))


def filter_moments(rows, *, kinds=None, team=None, period=None, episode=None, availability=None):
    return [r for r in rows if (not kinds or r['kind'] in kinds) and (team is None or r.get('team_id')==team)
        and (period is None or r['period']==period) and (episode is None or r.get('episode_id')==episode)
        and (not availability or r.get('availability') in availability)]


def integrated_timeline(evidence,moments,request):
    rows=[]
    for e in evidence.values():
        rows.extend(e.get('projection',{}).get('timeline',[]))
        for q in e.get('projection',{}).get('quality',[]):
            rows.append(timeline_row('Observation availability and quality',q,
                'available_joints' if q['frame_domain']=='pose' else 'expected_coverage',
                len(q['available_joints']) if q['frame_domain']=='pose' else q.get('expected_coverage'),'count' if q['frame_domain']=='pose' else 'fraction',e['key'],q['frame_domain'],player_id=q.get('player_id')))
    for m in moments:
        layer=('Official phases' if m['kind'].startswith('Official') else 'Dynamic Events' if m['kind'].startswith('Dynamic')
            else 'Recovery moments' if m['kind'].startswith(('Recovery','Subsequent')) else 'Candidate moments')
        rows.append(dict(timeline_row(layer,m,m['kind'],1,'moment',m['provenance'],m['frame_domain']),
            uncertain=m.get('uncertain'),moment_id=m['moment_id'],candidate_id=m.get('candidate_id'),value_kind='Original' if m['origin']=='Official' else 'Derived'))
        if layer=='Dynamic Events':
            for field,value in m.get('delivered_fields',{}).items():
                if 'epv' not in field.lower() and 'pressure' not in field.lower(): continue
                endpoint='start' if m['kind'].endswith('start') else 'end'
                if field.endswith('_start') and endpoint!='start':continue
                if field.endswith('_end') and endpoint!='end':continue
                if not field.endswith(('_start','_end')) and endpoint!='start':continue
                try: numeric=float(value)
                except (TypeError,ValueError): numeric=None
                rows.append(dict(timeline_row('EPV and pressure observations',m,field,numeric if finite(numeric) else None,
                    'delivered',m['provenance']),value_kind='Original',delivered_value=value,uncertain=m['uncertain'],
                    association='Named original endpoint' if field.endswith(('_start','_end')) else 'Event-level field attached to event start; no measurement timestamp inferred'))
    return [r for r in rows if inside(r,request)]
