"""Compatible shared candidate navigation and metric-only Shape views."""
from dataclasses import asdict
from .contextual_contracts import clock_seconds
from .defensive_contracts import publish_candidate
from .episode_runtime import digest, window_details
from .episode_selection import publish_episode
from .shape_contracts import ShapeConfig, TEAM_MODES
from .shape_summaries import summarize


def shape_view(bundle, selection, shape_runtime):
    """Subset already-calculated original metrics, never recompute player geometry."""
    rows, window = window_details(shape_runtime.xy, selection)
    ordinals = {r['ordinal'] for r in rows}; available = {f['ordinal'] for f in bundle['frames']}
    if not ordinals <= available: raise ValueError('Candidate margins exceed the analyzed parent interval; reduce margins or explicitly analyze that interval')
    start, end = clock_seconds(selection.start_timestamp), clock_seconds(selection.end_timestamp)
    frames = [dict(f, phase_id=None, relative_seconds=f['clock_us']/1e6-start if f['clock_us'] is not None else None,
        zone='before' if f['clock_us'] is not None and f['clock_us']/1e6 < start else
             'after' if f['clock_us'] is not None and f['clock_us']/1e6 >= end else 'official')
        for f in bundle['frames'] if f['ordinal'] in ordinals]
    identity = dict(parent_shape=bundle['cache_key'], selection=asdict(selection), scope='Stored F3.1 subset view')
    return dict(bundle, selection=asdict(selection), frames=frames, window=window, summary=summarize(frames),
        configuration=ShapeConfig(TEAM_MODES[1], bundle['analyzed_team']).plain(),
        cache_key=digest(identity), identity=dict(bundle['identity'], view=identity))


def restore_parent(state, mid, result):
    publish_episode(state, result['selection']); state.get('_defensive_origins', {}).pop(mid, None)


def publish_for_view(state, model, result, candidate, before=0.0, after=0.0):
    # Bound optional navigation margins by the already authorized parent selection.
    start = candidate['start_us']; end = candidate['last_us']+100_000
    parent = result['selection']; parent_start = max(0, clock_seconds(parent['start_timestamp'])-parent['seconds_before'])*1e6
    parent_end = (clock_seconds(parent['end_timestamp'])+parent['seconds_after'])*1e6
    if start-before*1e6 < parent_start or end+after*1e6 > parent_end:
        raise ValueError('Candidate margins exceed the analyzed parent interval; reduce them or explicitly analyze a larger interval')
    selection = publish_candidate(state, result, candidate, before, after)
    model['selected_candidate'] = candidate['candidate_id']
    return selection
