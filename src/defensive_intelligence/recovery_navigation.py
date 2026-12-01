"""Additive F3.3 adapter to the existing common envelope and shared selection."""
from .defensive_contracts import defensive_result, timestamp
from .episode_selection import EpisodeSelection, publish_episode


def selection_for(result, candidate):
    rows = candidate['timeline']
    if not rows: raise ValueError('Recovery has no observed interval to navigate')
    first, last = rows[0], rows[-1]
    return EpisodeSelection(result['selection']['match_id'], result['selection']['period'], None, 'xy',
        first['frame'], last['frame']+1, timestamp(first['clock_us']), timestamp(last['clock_us']+100_000))


def envelope(result, candidate):
    selection = selection_for(result, candidate) if candidate['timeline'] else result['selection']
    value = defensive_result(product='Defensive Recovery', engine_version=result['version'], selection=selection,
        team=result['analyzed_team'], episode=dict(kind='Defensive Recovery Candidate', id=candidate['candidate_id'],
            parent_analysis=result['identity']['parent_analysis'], parent_official_phase=result['parent_selection']['phase_id']),
        configuration=result['configuration'], indicators=candidate['indicators'], evidence=candidate,
        observation_quality=candidate['observation_quality'], warnings=candidate['warnings'],
        provenance=result['identity'], identity=result['cache_key'])
    value.update(product_schema_version='1.0.0', authorized_selection=result['selection'],
        interval_semantics='Observed XY search slots; analytical horizon and candidate end remain separate evidence')
    return value


def publish(state, result, candidate):
    selection = selection_for(result, candidate); token = publish_episode(state, selection)
    state.setdefault('_recovery_origins', {})[selection.match_id] = dict(envelope(result, candidate), navigation_token=token)
    return selection
