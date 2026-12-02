"""Additive F3.4 envelope and exact-clock handoffs; historical schemas unchanged."""
from .defensive_contracts import defensive_result
from .episode_selection import publish_episode, parse_selection
from .contextual_contracts import clock_seconds


def compatible_selection(a, b):
    if a is None or b is None: return False
    a, b = parse_selection(a), parse_selection(b)
    fields = ('match_id', 'period', 'phase_id', 'frame_domain', 'start_frame', 'end_frame', 'seconds_before', 'seconds_after')
    return all(getattr(a, f) == getattr(b, f) for f in fields) and all(
        clock_seconds(getattr(a, f)) == clock_seconds(getattr(b, f)) for f in ('start_timestamp', 'end_timestamp'))


def envelope(result):
    value = defensive_result(product='Defensive Readiness', engine_version=result['version'], selection=result['selection'],
        team=result['analyzed_team'], episode=dict(kind='Observed posture around original anchor', id=result['anchor']['original']['candidate_id'],
            parent_official_phase=result['selection']['phase_id']), configuration=result['configuration'],
        indicators=['orientation', 'stance', 'movement', 'observation_quality'],
        evidence=dict(summary=result['summary'], anchor=result['anchor'], window=result['window'], players=result['by_player']),
        observation_quality=dict(semantics=result['semantics'], historical_reference=result['quality_reference']),
        warnings=['Observable posture is not gaze, perception, cognitive readiness or tactical success'], provenance=result['identity'], identity=result['cache_key'])
    value.update(product_schema_version='1.0.0', pose_frame_domain='pose', anchor_frame_domain=result['anchor']['original']['frame_domain'])
    return value


def publish(state, result, player_id=None, cursor=None):
    token = publish_episode(state, result['selection'])
    state.setdefault('_readiness_origins', {})[result['selection']['match_id']] = dict(envelope(result),
        navigation_token=token, selected_player=player_id, cursor=cursor)


def apply_cursor(model, rows):
    cursor = model.pop('_readiness_cursor', None)
    if cursor is None: return
    matches = [i for i, row in enumerate(rows) if str(row['period']) == str(cursor['period']) and row['clock_us'] == cursor['clock_us']]
    model['readiness_cursor_status'] = 'EXACT_CLOCK' if len(matches) == 1 else 'NO_EXACT_CLOCK_IN_TARGET_PRODUCT'
    if len(matches) == 1: model['position'] = matches[0]
