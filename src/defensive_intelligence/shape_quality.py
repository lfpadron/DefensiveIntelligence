"""Observation counts and coverage only; no geometry, weighting or confidence score."""
from collections import Counter


def observation_quality(state, *, chosen, candidates, finite, expected, unknown, duplicates, other_team,
                        goalkeepers, unresolved, excluded_goalkeepers, outfield, unavailable):
    included = {p['player_id'] for p in chosen}
    matched = sorted(included & set(expected)) if expected is not None else None
    flags = Counter(p['detection'] for p in chosen)
    issues = list(state['quality']['warnings'])
    if unavailable: issues.append('Goalkeeper exclusion not evaluable from explicit static metadata roles')
    if duplicates: issues.append('Ambiguous player identity excluded')
    if unknown: issues.append('Unassignable player observations excluded; team membership unknown')
    if expected is None: issues.append('Expected population unavailable; no fixed roster denominator')
    unexpected = sorted(included-set(expected)) if expected is not None else None
    if unexpected: issues.append('Observed IDs outside declared inclusive participation windows retained')
    return dict(included=len(chosen), eligible_observations=len(candidates), excluded=len(candidates)-len(chosen),
        unknown_identity_observations=len(unknown), duplicate_identity_observations=len(duplicates), other_team_observations=other_team,
        unknown_ids=unknown, duplicate_ids=duplicates, detected=flags['detected'], extrapolated=flags['extrapolated'],
        unknown_detection=flags['unknown'], detection_fraction=flags['detected']/len(chosen) if chosen else None,
        xy_valid=len(finite), xy_denominator=len(candidates), xy_availability=len(finite)/len(candidates) if candidates else None,
        expected_count=len(expected) if expected is not None else None, expected_ids=expected, matched_expected_ids=matched,
        expected_coverage=len(matched or []) / len(expected) if expected else None,
        expected_coverage_status='NOT_EVALUATED' if expected is None else 'NOT_APPLICABLE' if not expected else 'VALID',
        missing_expected_ids=sorted(set(expected)-included) if expected is not None else None, unexpected_ids=unexpected,
        goalkeeper_ids=goalkeepers, unresolved_role_ids=unresolved,
        goalkeeper_exclusion_status=unavailable or ('VALID' if outfield else 'NOT_APPLICABLE'), excluded_goalkeepers=excluded_goalkeepers,
        ball_available=state['ball']['xy'] is not None, ball_detection=state['ball']['detection'], issues=issues)
