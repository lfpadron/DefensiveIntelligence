"""Bounded descriptor-only planning; authorization is separate from observations."""
from .contextual_contracts import clock_seconds
from .episode_selection import parse_selection


def bounds(selection):
    s = parse_selection(selection)
    return (round((clock_seconds(s.start_timestamp)-s.seconds_before)*1e6),
            round((clock_seconds(s.end_timestamp)+s.seconds_after)*1e6))


def plan(result, candidate, config, authorized, periods=()):
    s = parse_selection(authorized); parent = parse_selection(result['selection'])
    if s.match_id != parent.match_id or s.period != parent.period or s.frame_domain != 'xy':
        raise ValueError('Authorization must retain match, period and XY frame domain')
    anchor = candidate[config.anchor]
    if anchor is None: return dict(applicable=False, reason='Selected candidate end anchor is unknown')
    start = result['timeline'][anchor]['clock_us']; requested = start+round(config.horizon_seconds*1e6)
    lo, hi = bounds(s)
    if not lo <= start < hi: raise ValueError('Search anchor is outside the shared authorized selection')
    limit = hi; reasons = []
    period = next((p for p in periods if str(p['period']) == str(s.period)), None)
    if period and period['last_us'] is not None:
        source_limit = period['last_us']+100_000
        if source_limit < requested and source_limit <= limit:
            later = any(p['first_ordinal'] > period['last_ordinal'] for p in periods)
            reasons.append('CENSORED_BY_PERIOD_END' if later else 'CENSORED_BY_SOURCE_END')
        limit = min(limit, source_limit)
    if hi < requested and (not period or hi < period['last_us']+100_000):
        reasons.append('CENSORED_BY_SELECTION_LIMIT')
    end = min(requested, limit)
    return dict(applicable=True, anchor_index=anchor, start_us=start, requested_end_us=requested,
        effective_end_us=end, requested_seconds=config.horizon_seconds, effective_seconds=max(0, end-start)/1e6,
        authorized_start_us=lo, authorized_end_us=hi, censoring=reasons,
        requested_slots=(requested-start+99_999)//100_000, effective_slots=max(0, (end-start+99_999)//100_000),
        extra_requested_us=max(0, requested-hi))
