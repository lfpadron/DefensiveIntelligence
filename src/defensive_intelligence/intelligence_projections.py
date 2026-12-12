"""Bounded descriptive projections of existing evidence; never call an analyzer."""
from collections import Counter
import math
from .intelligence_contracts import bounds
from .readiness_circular import summary as circular_summary, difference


def finite(value): return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def compact_quality(row):
    keys=('frame_index','frame','clock_us','period','population','included','detected','extrapolated',
        'unknown_detection','included_ids','expected_coverage','composition_changed','missing_expected_ids',
        'xy_availability','ball_available','issues','expected_count','goalkeeper_exclusion_status')
    return {k:v for k,v in row.items() if k in keys}


def inside(row, request):
    lo, hi = bounds(request.selection)
    return row.get('period', request.selection['period']) == request.selection['period'] and finite(row.get('clock_us')) and lo <= row['clock_us'] < hi


def moment(kind, row, source, *, candidate=None, indicator=None, uncertain=False, domain='xy', **extra):
    return dict(kind=kind, clock_us=row.get('clock_us'), frame=row.get('frame'), frame_domain=domain,
        period=row.get('period'), provenance=source, candidate_id=candidate, indicator=indicator,
        origin='Derived', uncertain=uncertain, **extra)


def timeline_row(engine, row, metric, value, unit, source, domain='xy', **extra):
    return dict(layer=engine, metric=metric, value=value, unit=unit, clock_us=row.get('clock_us'),
        period=row.get('period'), frame=row.get('frame'), frame_domain=domain, provenance=source,
        resolution_seconds=.04 if domain == 'pose' else .1, value_kind='Derived', **extra)


def recovery_fingerprint(result, request):
    output = []
    for c in result['candidates']:
        if request.candidate_id and c['candidate_id'] != request.candidate_id: continue
        by_index = {r['frame_index']: r for r in c['timeline']}
        common = dict(candidate_id=c['candidate_id'], population=c['population'], configuration=result['configuration'],
            source_key=result['cache_key'], window=c['window'], combined=c['summary'],
            persistence_seconds=result['configuration']['persistence_seconds'],
            combination=result['configuration']['combination'], quality=dict(observations=len(c['observation_quality']),
                detected_range=[min((q.get('detected',0) for q in c['observation_quality']),default=0),max((q.get('detected',0) for q in c['observation_quality']),default=0)],
                extrapolated_range=[min((q.get('extrapolated',0) for q in c['observation_quality']),default=0),max((q.get('extrapolated',0) for q in c['observation_quality']),default=0)]),warnings=c['warnings'])
        for name in c['indicators']:
            individual = c['indicator_results'].get(name)
            first = by_index.get((individual or {}).get('first_return_index'))
            confirmed = by_index.get((individual or {}).get('confirmation_index'))
            metrics = [m for m in c['metrics'] if m['indicator'] == name and inside(m, request)]
            # Magnitudes are at the original combined/last anchors; individual times stay separate.
            output.append(dict(common, indicator=name, reference=c['reference'].get('metrics', {}).get(name),
                reference_origin={k:c['reference'].get(k) for k in ('frozen_at_frame','frozen_at_us','requested_start_us','requested_end_us','observed_start_us','observed_last_us','population','configuration')},
                metrics=metrics, individual=individual, individual_first_return=first and {k:first[k] for k in ('frame','clock_us','period')},
                individual_confirmation=confirmed and {k:confirmed[k] for k in ('frame','clock_us','period')},
                individual_seconds_to_confirmation=(confirmed['clock_us']-c['window']['start_us'])/1e6 if confirmed else None,
                individual_seconds_to_first_return=(first['clock_us']-c['window']['start_us'])/1e6 if first else None,
                timing_semantics='Individual deltas from original recovery search anchor; combined times remain separate'))
    return output


def readiness_matrix(result, request):
    """One player/anchor row. Existing metrics plus explicit prior relative circular summaries."""
    anchor = result['anchor']['original']; config = result['configuration']; output = []
    for p in result['by_player']:
        if request.players and p['player_id'] not in request.players: continue
        rows = [r for r in result['by_frame'] if r['player_id'] == p['player_id'] and r['temporal_valid']
            and result['window']['pre_start_us'] <= r['clock_us'] < anchor['clock_us']]
        movement = p['movement']; prior = movement['baseline']
        angular = {}
        for domain, name in [('axial', 'torso_axis'), ('directional', 'torso_front')]:
            values = [r['anatomy']['metrics'][name]['value'] for r in rows]
            count = sum(v is not None for v in values)
            coverage = count/max(1, math.ceil(config['pre_seconds']*25))
            own = prior['axial_summary' if domain == 'axial' else 'directional_summary']
            relative_values=[r['relative'][domain]['signed'] for r in rows]
            relative = circular_summary(relative_values, domain == 'axial')
            relative_coverage=sum(v is not None for v in relative_values)/max(1, math.ceil(config['pre_seconds']*25))
            relative_absolute=difference(0,relative['mean'],domain=='axial')['absolute']
            post = movement['prior_axis_to_post_displacement' if domain == 'axial' else 'prior_front_to_post_displacement']
            angular[domain] = dict(prior_mean=own['mean'], relative_mean=relative['mean'],
                relative_absolute=relative_absolute,relative_coverage=relative_coverage,minimum_coverage=config['minimum_coverage'],
                prior_to_post_displacement=post['absolute'], coverage=coverage, observations=count,
                status='EVALUABLE' if coverage >= config['minimum_coverage'] and own['mean'] is not None else 'NOT_EVALUABLE')
        output.append(dict(player_id=p['player_id'], name=p['name'], team_id=p['team_id'],
            source_key=result['cache_key'], anchor=anchor, window=result['window'], configuration=config,
            angular=angular, target=config['target'], target_player=config['target_player'],
            movement={k:v for k,v in movement.items() if k != 'evidence'},
            sensitivity=[s for s in result['sensitivity'] if s.get('player_id') == p['player_id']],
            detected=p['detected_observations'], extrapolated_with_joints=p['extrapolated_with_joints'],
            available_orientation=p['evaluable_orientation'], observations=p['observations']))
    return output


def matrix_points(rows, domain='axial', reference='post_displacement', motion='seconds_to_confirmation'):
    if domain not in ('axial', 'directional'): raise ValueError('Select exactly one angular domain')
    if motion not in ('seconds_to_confirmation', 'seconds_to_observed_change', 'seconds_to_confirmed_change_start',
                      'net_displacement_m', 'median_speed_mps'): raise ValueError('Unknown movement metric')
    output = []
    for row in rows:
        angle = row['angular'][domain]; m = row['movement']; reasons = []
        if reference == 'post_displacement': x = angle['prior_to_post_displacement']
        elif reference == 'pitch_axis': x = angle['prior_mean']
        elif reference in ('ball', 'opponent', 'teammate'):
            x = angle['relative_absolute'] if row['target'] == reference else None
            if row['target'] != reference: reasons.append('Requested target was not evaluated in this result')
            if angle['relative_coverage'] < angle['minimum_coverage']:reasons.append('Insufficient prior relative-target coverage')
        else: raise ValueError('Unknown geometric reference')
        y = m['post'].get(motion) if motion in ('net_displacement_m', 'median_speed_mps') else m.get(motion)
        if angle['status'] != 'EVALUABLE': reasons.append('Insufficient prior angular coverage')
        if x is None: reasons.append('Orientation unavailable')
        if y is None: reasons.append('Movement metric unavailable; no zero substitution')
        output.append(dict(player_id=row['player_id'], name=row['name'], x=x, y=y, domain=domain,
            reference=reference, motion=motion, plot_eligible=not reasons, reasons=reasons,
            state=m['state'], preexisting_movement=m['preexisting_movement'], censoring=m['censoring'],
            angular_coverage=angle['coverage'], anchor=row['anchor'], source_key=row['source_key']))
    return output


def project(engine, result, request):
    key = result['cache_key']; timeline = []; moments = []; quality = []; candidates = []; context = []
    if engine == 'shape':
        for row in result['frames']:
            if not inside(row, request): continue
            pop = row['populations'][request.population]
            for metric, value in pop['metrics'].items():
                timeline.append(timeline_row('Shape indicators', row, metric, value, result['units'].get(metric), key,
                    status=pop['statuses'][metric], population=request.population))
            quality.append(dict(engine=engine, frame=row['frame'], clock_us=row['clock_us'], period=row['period'],
                frame_domain='xy', population=request.population, **compact_quality(pop['quality'])))
        context = [r['context'] for r in result['frames'] if inside(r, request)]
    elif engine == 'breakdown':
        for row in result['timeline']:
            if inside(row, request): timeline.append(timeline_row('Breakdown candidates', row, 'Combined threshold decision', row['decision'], 'boolean', key))
        for c in result['candidates']:
            if request.candidate_id and c['candidate_id'] != request.candidate_id: continue
            candidates.append({k:v for k,v in c.items() if k not in ('runs','context','population_comparison','observation_quality')})
            for field, label in [('start_index','Candidate onset'), ('confirmation_index','Candidate confirmation'),
                                 ('peak_index','Representative peak'), ('end_index','Evaluated end')]:
                idx = c.get(field)
                if idx is not None:
                    moments.append(moment(label, result['timeline'][idx], key, candidate=c['candidate_id'],
                        uncertain=c['start_unknown'] if field=='start_index' else False))
            for name, peak in c['peaks'].items():
                if peak.get('frame') is not None: moments.append(moment('Indicator peak', dict(peak, period=c['period']), key,
                    candidate=c['candidate_id'], indicator=name))
        context = result['context']; quality = [dict(compact_quality(q), engine=engine, period=request.selection['period'], frame_domain='xy') for q in result['observation_quality'] if inside(q,request)]
    elif engine == 'recovery':
        for c in result['candidates']:
            if request.candidate_id and c['candidate_id'] != request.candidate_id: continue
            # Preserve the original Breakdown clock for a Recovery-only display.
            # Recovery window bounds describe a different interval.
            original = c.get('original_candidate') or {}
            candidates.append(dict(candidate_id=c['candidate_id'], summary=c['summary'], window=c['window'], reference=c['reference'],
                original_candidate={k:original.get(k) for k in ('period','start_us','end_us','end_known','start_unknown')}))
            by_index = {r['frame_index']:r for r in c['timeline']}
            for field, label in [('first_return_index', 'Recovery first return'), ('confirmation_index', 'Recovery confirmation')]:
                row = by_index.get(c['summary'].get(field))
                if row: moments.append(moment(label, row, key, candidate=c['candidate_id'], censoring=c['summary']['censoring']))
            for i, interval in enumerate(c['intervals']):
                for field, label in [('exit_index','Subsequent excursion'), ('start_index','Recovery reentry')]:
                    if field == 'start_index' and i == 0: continue
                    row = by_index.get(interval.get(field))
                    if row: moments.append(moment(label, row, key, candidate=c['candidate_id'], uncertain=interval.get('exit_unknown',False)))
            for row in c['timeline']:
                if inside(row, request): timeline.append(timeline_row('Recovery stability', row, c['candidate_id'], row['decision'], 'boolean', key))
            quality.extend(dict(compact_quality(q), engine=engine, period=request.selection['period'], frame_domain='xy') for q in c['observation_quality'] if inside(q,request))
            context.extend(c['context'])
    else:
        for row in result['by_frame']:
            if not inside(row, request) or (request.players and row['player_id'] not in request.players): continue
            for metric in ('torso_axis', 'torso_front', 'torso_inclination', 'ankle_separation_xy'):
                item = row['anatomy']['metrics'][metric]
                timeline.append(timeline_row('Readiness metrics', row, metric, item['value'], item['unit'], key, 'pose',
                    player_id=row['player_id'], status=item['status'], temporal_valid=row['temporal_valid']))
            quality.append(dict(engine=engine, period=row['period'], frame=row['frame'], frame_domain='pose', clock_us=row['clock_us'],
                player_id=row['player_id'], detection=row['detection'], available_joints=row['anatomy']['available_joints'],
                joint_error={m:{k:v for k,v in x.items() if k in ('p90_mae_cm','error_status','required_joints')} for m,x in row['anatomy']['metrics'].items() if m in ('torso_axis','torso_front','torso_inclination','ankle_separation_xy')},
                issues=row['anatomy']['issues'], synchronization=row['synchronization'], temporal_valid=row['temporal_valid']))
    moments = [m for m in moments if inside(m,request)]
    # Retain each delivered event once, not its repeated per-frame association payload.
    events={}
    for ctx in context:
        for event in ctx.get('events',[]):
            events[(event.get('period'),event.get('event_id'),event.get('frame_start'),event.get('frame_end'))]=event
    context=[dict(events=list(events.values()))] if events else []
    return dict(engine=engine, selection=result['selection'], effective_window=result.get('window'),
        configuration=result['configuration'], summary=result.get('summary',{}), candidates=candidates,
        timeline=timeline, moments=moments, quality=quality, context=context,
        fingerprint=recovery_fingerprint(result, request) if engine=='recovery' else [],
        matrix=readiness_matrix(result, request) if engine=='readiness' else [],
        quality_reference=result.get('quality_reference'), semantics=result.get('semantics', {}))
