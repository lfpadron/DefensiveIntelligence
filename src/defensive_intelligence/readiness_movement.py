"""Observed same-product motion, prior-only baseline and censored change timing."""
import math
from statistics import median
from .readiness_circular import direction, difference, summary
from .readiness_temporal import contiguous


def movement_edges(rows):
    previous = None
    for row in rows:
        vector = [b-a for a, b in zip(previous['xy'], row['xy'])] if previous and contiguous(previous, row) and previous['xy'] is not None and row['xy'] is not None else None
        distance = math.hypot(*vector) if vector is not None else None
        row['movement'] = dict(edge_distance_m=distance, speed_mps=distance/.04 if distance is not None else None,
            direction=direction(vector), edge_start_us=previous['clock_us'] if vector is not None and previous is not None else None,
            product='Body Pose delivered XY; provider interpolation retained')
        previous = row


def window_summary(rows, start, end):
    selected = [r for r in rows if r['clock_us'] is not None and start <= r['clock_us'] < end]
    edges = [r for r in selected if r['movement']['edge_start_us'] is not None and r['movement']['edge_start_us'] >= start]
    valid = [r for r in selected if r['temporal_valid'] and r['xy'] is not None]
    net = [b-a for a, b in zip(valid[0]['xy'], valid[-1]['xy'])] if len(valid) >= 2 else None
    speed = [r['movement']['speed_mps'] for r in edges]
    nominal = max(0, (end-start+39_999)//40_000)
    return dict(observations=len(selected), position_observations=len(valid), nominal_slots=nominal,
        position_coverage=len(valid)/nominal if nominal else None, net_vector=net,
        net_displacement_m=math.hypot(*net) if net is not None else None, displacement_direction=direction(net),
        path_length_m=math.fsum(r['movement']['edge_distance_m'] for r in edges) if edges else None,
        supported_edges=len(edges), supported_seconds=len(edges)*.04,
        median_speed_mps=median(speed) if speed else None,
        direction_summary=summary([r['movement']['direction'] for r in edges]),
        axial_summary=summary([r['anatomy']['metrics']['torso_axis']['value'] for r in selected if r['temporal_valid']], True),
        directional_summary=summary([r['anatomy']['metrics']['torso_front']['value'] for r in selected if r['temporal_valid']]),
        stance={m: dict(mean=(math.fsum(vals)/len(vals) if vals else None), evaluable=len(vals)) for m in
            ('torso_inclination', 'l_knee_flexion', 'r_knee_flexion', 'ankle_separation_xy')
            for vals in [[r['anatomy']['metrics'][m]['value'] for r in selected if r['temporal_valid'] and r['anatomy']['metrics'][m]['value'] is not None]]})


def analyze_movement(rows, anchor, window, config):
    t = anchor.clock_us; before = window_summary(rows, window['pre_start_us'], t)
    after = window_summary(rows, t, window['post_end_us'])
    # Coverage denominator for prior evidence remains the requested pre-window,
    # so clipping cannot turn an insufficient baseline into complete evidence.
    prior_coverage = before['position_observations']/max(1, math.ceil(config.pre_seconds*25))
    baseline = before['median_speed_mps']; baseline_direction = before['direction_summary']['mean']
    enough = baseline is not None and prior_coverage >= config.minimum_coverage and before['supported_edges'] >= 2
    existing = baseline >= config.moving_speed if enough else None
    first = None; confirmed = None; confirmed_start = None; active = None; previous = None; evidence = []
    post = [r for r in rows if r['clock_us'] is not None and t <= r['clock_us'] < window['post_end_us']]
    for row in post:
        motion = row['movement']; speed = motion['speed_mps']
        change = speed-baseline if enough and speed is not None else None
        turn = difference(baseline_direction, motion['direction'])
        eligible = enough and row['temporal_valid'] and motion['edge_start_us'] is not None and motion['edge_start_us'] >= t
        decision = (change >= config.speed_change or (turn['absolute'] is not None and turn['absolute'] >= config.direction_change and speed >= config.moving_speed)) if eligible else None
        if decision is True:
            if active is None or not contiguous(previous, row): active = row
            if first is None: first = row
            if confirmed is None and row['clock_us']-active['clock_us'] >= round(config.persistence_seconds*1e6):
                confirmed = row; confirmed_start = active
        else: active = None
        evidence.append(dict(frame=row['frame'], clock_us=row['clock_us'], speed_change_mps=change,
            direction_change=turn, changed=decision)); previous = row
    reasons = list(window['censoring'])
    if any(r['xy'] is None or not r['temporal_valid'] for r in post) or any(not contiguous(a, b) for a, b in zip(post, post[1:])):
        reasons.append('DATA_GAP_OR_UNAVAILABLE_POSITION')
    state = ('NOT_EVALUATED' if not enough or after['supported_edges'] == 0 else 'MOVEMENT_CHANGE_OBSERVED' if confirmed
        else 'CENSORED' if reasons else 'MOVEMENT_ALREADY_STARTED' if existing else 'CHANGE_NOT_OBSERVED_WITHIN_WINDOW')
    return dict(state=state, preexisting_movement=existing, baseline_coverage=prior_coverage, baseline=before, post=after,
        first_change_frame=first['frame'] if first else None, first_change_us=first['clock_us'] if first else None,
        confirmation_frame=confirmed['frame'] if confirmed else None, confirmation_us=confirmed['clock_us'] if confirmed else None,
        confirmed_change_start_frame=confirmed_start['frame'] if confirmed_start else None,
        confirmed_change_start_us=confirmed_start['clock_us'] if confirmed_start else None,
        seconds_to_confirmed_change_start=(confirmed_start['clock_us']-t)/1e6 if confirmed_start else None,
        seconds_to_observed_change=(first['clock_us']-t)/1e6 if first else None,
        seconds_to_confirmation=(confirmed['clock_us']-t)/1e6 if confirmed else None, censoring=list(dict.fromkeys(reasons)), evidence=evidence,
        prior_front_to_post_displacement=difference(before['directional_summary']['mean'], after['displacement_direction']),
        prior_axis_to_post_displacement=difference(before['axial_summary']['mean'], after['displacement_direction'], True),
        reorientation=difference(before['directional_summary']['mean'], after['directional_summary']['mean']),
        first_change_semantics='First threshold crossing, potentially transient; confirmed_change_start identifies the first persistence-confirmed run',
        interpretation='Operational observed motion change; not cognitive reaction time or proof of preparation')
