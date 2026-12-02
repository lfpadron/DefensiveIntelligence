"""Same-product target geometry with explicitly verified cross-product fallback."""
from .readiness_circular import direction, relative


def relative_target(state, player, anatomy, config):
    origin = player.get('xy'); target = None; product = 'Body Pose'; target_id = config.target_player
    if config.target == 'ball': target = state['ball']['xy']
    elif config.target in ('opponent', 'teammate'):
        candidates = [p for p in state['players'] if p['player_id'] == target_id and p['player_id'] != player['player_id']
            and p['team_id'] is not None and player['team_id'] is not None
            and ((p['team_id'] == player['team_id']) == (config.target == 'teammate'))]
        if len(candidates) == 1: target = candidates[0]['xy']
    if config.xy_fallback and config.target == 'ball' and (origin is None or target is None):
        sync = state['synchronization']; reference = player.get('xy_reference', {})
        if sync['status'] == 'verified' and reference.get('status') == 'verified':
            origin = reference['xy']; target = sync['xy_state']['ball']['xy']; product = 'XY Tracking at verified exact original clock'
    vector = [b-a for a, b in zip(origin, target)] if origin is not None and target is not None else None
    heading = direction(vector)
    return dict(kind=config.target, target_player=target_id, origin=origin, target=target, vector=vector, heading=heading,
        source=product, axial=relative(anatomy['metrics']['torso_axis']['value'], heading, True),
        directional=relative(anatomy['metrics']['torso_front']['value'], heading),
        meaning='Geometric alignment only; does not establish visual access, gaze, attention or intention')


def delivered_context(state, engine):
    frame = state['frame']; period = int(state['period'])
    context = engine.context.at(period, 2*frame//5, state['clock_us']) if frame is not None else dict(phases=[], events=[])
    return dict(tracking_possession=state['tracking_possession'], official_phases=context['phases'],
        dynamic_events=context['events'], association='Original phase interval by rational 25/10 membership; event clocks retain conflicts',
        warnings=context.get('warnings', []), epv_role='Delivered descriptive context only; not a readiness target or optimized outcome')
