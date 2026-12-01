"""Bounded indexed episode calculation; independent of Streamlit and Body Pose."""
from dataclasses import asdict
from collections import Counter
import time
from .contextual_contracts import clock_seconds
from .episode_runtime import window_details
from .episode_selection import parse_selection
from .shape_contracts import VERSION, UNITS, POPULATIONS, analyzed_team
from .shape_population import PopulationSelector
from .shape_summaries import summarize


def contiguous(a, b):
    return (a is not None and a['period'] == b['period'] and a['frame'] is not None and b['frame'] is not None
            and b['frame'] == a['frame']+1 and b['ordinal'] == a['ordinal']+1
            and a['clock_us'] is not None and b['clock_us'] is not None and b['clock_us']-a['clock_us'] == 100_000)


def calculate(engine, selection, config):
    selection = parse_selection(selection)
    if selection.frame_domain != 'xy':
        raise ValueError('Defensive Shape requires an explicit XY selection; use catalog XY boundaries')
    started = time.perf_counter()
    team = analyzed_team(engine.metadata, engine.context.phases, selection, config)
    selector = PopulationSelector(engine.metadata, team)
    rows, window = window_details(engine, selection)
    retrieval = time.perf_counter()-started
    frames = []; previous = None; segment = -1; per_frame = []
    frame_counts = Counter(r['frame'] for r in rows)
    start, end = clock_seconds(selection.start_timestamp), clock_seconds(selection.end_timestamp)
    reads_before = engine.index.reads
    for row in rows:
        frame_started = time.perf_counter(); state = engine.state(row)
        if not contiguous(previous, row):
            segment += 1
            if previous is not None:
                state['quality']['warnings'].append('Original frame/ordinal/clock discontinuity; temporal line breaks here')
        if row['clock_us'] is None: state['quality']['warnings'].append('Original timestamp unavailable; no relative time invented')
        if row['frame'] is None or frame_counts[row['frame']] > 1:
            state['quality']['warnings'].append('Missing/duplicate XY frame identity; original record ordinal retained')
        clock = row['clock_us']/1e6 if row['clock_us'] is not None else None
        zone = 'official' if clock is None or start <= clock < end else 'before' if clock < start else 'after'
        populations = {name: selector.select(state, name) for name in POPULATIONS}
        frames.append(dict(match_id=selection.match_id, period=selection.period, frame=row['frame'], ordinal=row['ordinal'],
            timestamp=row['timestamp'], clock_us=row['clock_us'], relative_seconds=clock-start if clock is not None else None,
            segment=segment, zone=zone, phase_id=selection.phase_id, analyzed_team=team, populations=populations,
            ball={k: state['ball'][k] for k in ('xy', 'detection')}, tracking_possession=state['tracking_possession'],
            tracking_group_team=state['tracking_group_team'], tracking_player_team_inferred=state['tracking_player_team_inferred'],
            phase_possession=state['phase_possession'], context=state['context'], issues=state['quality']['warnings']))
        previous = row; per_frame.append(time.perf_counter()-frame_started)
    computation = time.perf_counter()-started-retrieval
    summary_started = time.perf_counter(); summary = summarize(frames)
    engine.unchanged()
    return dict(version=VERSION, eligibility='Unverified', selection=asdict(selection), configuration=config.plain(), analyzed_team=team,
        populations=list(POPULATIONS), units=UNITS, sources=engine.sources, window=window,
        pitch=dict(length_m=engine.length, width_m=engine.width), teams=engine.teams, frames=frames, summary=summary,
        semantics=dict(coordinates='Original XY metres, no direction normalization', interval='half-open, original observations only',
            quantiles='Linear h=(N-1)q, p10/25/50/75/90', dispersion='Population SD; divisor N',
            sensitivity='Diagnostic of observation selection, not ground-truth error or equivalent full structure',
            scientific_sufficiency='Not established; compactness is not effectiveness'),
        performance=dict(sequence_retrieval_seconds=retrieval, frame_calculation_seconds=computation,
            per_frame_seconds=per_frame, summary_seconds=time.perf_counter()-summary_started,
            total_seconds=time.perf_counter()-started, indexed_reads=engine.index.reads-reads_before))
