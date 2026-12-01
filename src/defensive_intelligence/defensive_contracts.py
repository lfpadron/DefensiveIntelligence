"""Versioned common defensive-intelligence envelope, compatible with EpisodeSelection."""
from dataclasses import asdict
from .episode_selection import EpisodeSelection, publish_episode

SCHEMA_VERSION = '1.0.0'


def defensive_result(*, product, engine_version, selection, team, episode, configuration,
                     indicators, evidence, observation_quality, warnings, provenance, identity):
    """Shared envelope; domain products retain their own metric/evidence schemas."""
    from .episode_selection import parse_selection
    selection = parse_selection(selection)
    return dict(schema_version=SCHEMA_VERSION, product=product, engine_version=engine_version,
        eligibility='Unverified', match_id=selection.match_id, analyzed_team=team, period=selection.period,
        episode=episode, frame_domain=selection.frame_domain, interval=asdict(selection),
        configuration=configuration, indicators=indicators, evidence=evidence,
        observation_quality=observation_quality, warnings=warnings, provenance=provenance, analysis_identity=identity)


def shape_envelope(bundle):
    """Optional adapter; does not mutate or invalidate historical F3.1 results."""
    return defensive_result(product='Defensive Shape', engine_version=bundle['version'], selection=bundle['selection'],
        team=bundle['analyzed_team'], episode=dict(kind='Official SkillCorner Phase' if bundle['selection']['phase_id'] is not None else 'Selected XY interval',
            id=bundle['selection']['phase_id']), configuration=bundle['configuration'], indicators=list(bundle['units']),
        evidence=dict(shape_identity=bundle['cache_key'], summary=bundle['summary']),
        observation_quality='Per-frame, per-population F3.1 observation-quality records',
        warnings=['Descriptive observed geometry; effectiveness not established'], provenance=bundle['identity'], identity=bundle['cache_key'])


def timestamp(microseconds):
    seconds, micros = divmod(int(microseconds), 1_000_000)
    hours, remainder = divmod(seconds, 3600); minutes, seconds = divmod(remainder, 60)
    return f'{hours:02d}:{minutes:02d}:{seconds:02d}.{micros:06d}'


def candidate_selection(result, candidate, before=0.0, after=0.0):
    first = result['timeline'][candidate['start_index']]; last = result['timeline'][candidate['last_index']]
    return EpisodeSelection(str(result['selection']['match_id']), candidate['period'], None, 'xy',
        first['frame'], last['frame']+1, timestamp(first['clock_us']), timestamp(last['clock_us']+100_000), before, after)


def envelope(result, candidate):
    value = defensive_result(product='Defensive Breakdown', engine_version=result['version'],
        selection=candidate_selection(result, candidate), team=result['analyzed_team'],
        episode=dict(kind='Derived Breakdown Candidate', id=candidate['candidate_id'], parent_official_phase=result['selection']['phase_id']),
        configuration=result['configuration'], indicators=candidate['triggering_indicators'], evidence=candidate,
        observation_quality=candidate['observation_quality'], warnings=candidate['warnings'],
        provenance=result['identity'], identity=result['cache_key'])
    value.update(parent_selection=result['selection'],
        interval_semantics='Navigation includes the last observed XY slot; end_us is the separately documented evaluated candidate end or null')
    return value


def publish_candidate(state, result, candidate, before=0.0, after=0.0):
    selection = candidate_selection(result, candidate, before, after)
    token = publish_episode(state, selection)
    state.setdefault('_defensive_origins', {})[selection.match_id] = dict(envelope(result, candidate), navigation_token=token)
    return selection
