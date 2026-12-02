"""Additive episode contract; presentation choices never alter analytical identities."""
from dataclasses import asdict, dataclass, field
from collections import Counter
from typing import Any
import hashlib
from pathlib import Path
from .episode_selection import parse_selection
from .contextual_contracts import clock_seconds

VERSION = '1.0.0'
ENGINES = ('shape', 'breakdown', 'recovery', 'readiness')
COMPATIBLE = 'Compatible result available'
PARTIAL = 'Partially compatible result'
INCOMPATIBLE = 'Incompatible result'
MISSING = 'Missing result'
NOT_EVALUATED = 'Not evaluated'
NOT_APPLICABLE = 'Not applicable'


def bounds(selection):
    s = parse_selection(selection)
    start, end = clock_seconds(s.start_timestamp), clock_seconds(s.end_timestamp)
    if start is None or end is None: raise ValueError('Original clocks are required')
    return round((start-s.seconds_before)*1e6), round((end+s.seconds_after)*1e6)


@dataclass(frozen=True)
class EpisodeRequest:
    selection: dict
    team_id: int
    population: str = 'outfield'
    candidate_id: str | None = None
    players: tuple[int, ...] = ()
    anchor: dict | None = None
    configurations: dict = field(default_factory=dict)
    parents: dict = field(default_factory=dict)

    def __post_init__(self):
        s = parse_selection(self.selection)
        if bounds(s)[1] <= bounds(s)[0]: raise ValueError('Empty authorized clock interval')

    def plain(self): return asdict(self)


def presentation_state(selection, **values):
    """F3.5B state schema only: no playback controller or regional UI."""
    s = parse_selection(selection)
    result = dict(schema_version=VERSION, match_id=s.match_id, episode=asdict(s),
        candidate=None, anchor=None, playback_position=None, xy_frame_reference=None,
        pose_frame_reference=None, selected_player=None, selected_region=None,
        view_mode='Overview', active_metrics=[], observation_quality={})
    result.update(values); return result


def integrated_contract(request, evidence, official=None, presentation=None):
    s = parse_selection(request.selection)
    adapters={name:hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest() for name in
        ('intelligence_contracts.py','intelligence_resolver.py','intelligence_projections.py','intelligence_moments.py','intelligence_graphics.py','intelligence_exports.py')}
    return dict(schema_version=VERSION, adapter_version=VERSION, adapter_hashes=adapters, eligibility='Unverified',
        match_id=s.match_id, period=s.period, analyzed_team=request.team_id,
        official_episode=official or dict(phase_id=s.phase_id,period=s.period), derived_candidate=request.candidate_id,
        original_interval=asdict(s), margins=dict(before=s.seconds_before, after=s.seconds_after),
        requested_interval_us=bounds(s), frame_domains=['xy', 'pose'],
        selected_players=list(request.players), anchor=request.anchor,
        observation_evidence={e:compact_observation_evidence(evidence.get(e,{})) for e in ENGINES},
        results={e: {k:v for k,v in evidence.get(e, dict(engine=e, status=NOT_EVALUATED)).items() if k != 'projection'} for e in ENGINES},
        presentation=presentation or presentation_state(s),
        interpretation='Four independent descriptive dimensions; no composite score or scientific validation')


def compact_observation_evidence(reference):
    """Explicit quality/censoring in the contract, without observation tables."""
    projection=reference.get('projection',{})
    quality=projection.get('quality',[])
    issues=Counter(str(issue) for row in quality for issue in row.get('issues',[]))
    statuses=Counter(str(row['status']) for row in projection.get('timeline',[]) if row.get('status') is not None)
    candidates=[dict(candidate_id=c['candidate_id'],start_uncertain=c.get('start_unknown'),
        summary=c.get('summary',{}),window=c.get('window')) for c in projection.get('candidates',[])]
    players=[dict(player_id=p['player_id'],anchor=p['anchor'],state=p['movement']['state'],
        censoring=p['movement']['censoring'],available_orientation=p['available_orientation'],
        observations=p['observations']) for p in projection.get('matrix',[])]
    warnings={f['candidate_id']:f['warnings'] for f in projection.get('fingerprint',[])}
    return dict(availability=reference.get('status',NOT_EVALUATED),
        historical_summary=projection.get('summary'),quality_observations=len(quality),
        issue_counts=dict(issues),metric_status_counts=dict(statuses),candidates=candidates,
        players=players,warnings=warnings,
        count_semantics='Counts describe projected observations/metric values, not independent samples or a confidence score')
