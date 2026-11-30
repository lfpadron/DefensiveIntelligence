"""External episode-selection contract only. No catalogue, filters or tactical analysis."""
from dataclasses import asdict, dataclass
import hashlib
import json

from .contextual_contracts import clock_seconds, ticks
from .pose_cache import PoseAccess

FRAME_RATES = {'xy':10,'pose':25}
MAX_INDEX_INTEGER = 2**63-1


@dataclass(frozen=True)
class EpisodeSelection:
    match_id: str
    period: int
    phase_id: int | None
    frame_domain: str
    start_frame: int
    end_frame: int
    start_timestamp: str
    end_timestamp: str
    seconds_before: float = 0.0
    seconds_after: float = 0.0

    def __post_init__(self):
        if not isinstance(self.match_id,str) or not self.match_id.isdecimal():
            raise ValueError('Episode match_id must be a decimal identifier string')
        if type(self.period) is not int or self.period not in (1,2,3,4,5):
            raise ValueError('Episode requires an assigned period')
        if self.phase_id is not None and (type(self.phase_id) is not int or self.phase_id<0):
            raise ValueError('phase_id is the nonnegative original phase index, or null')
        if self.frame_domain not in FRAME_RATES:raise ValueError('Explicit frame_domain must be xy or pose')
        if any(type(v) is not int or v<0 for v in (self.start_frame,self.end_frame)) or self.start_frame>self.end_frame:
            raise ValueError('Episode frames must define an ordered half-open interval')
        start,end=clock_seconds(self.start_timestamp),clock_seconds(self.end_timestamp)
        if start is None or end is None or start>end:raise ValueError('Episode timestamps must be valid and ordered')
        for value in (self.seconds_before,self.seconds_after):
            if isinstance(value,bool) or not isinstance(value,(int,float)) or not 0<=value<=MAX_INDEX_INTEGER/1e6:
                raise ValueError('Episode margins must be finite nonnegative seconds')
        if (self.start_frame==self.end_frame)!=(start==end) or (start==end and not (self.seconds_before or self.seconds_after)):
            raise ValueError('An instantaneous event requires matching point boundaries and a nonempty padded interval')
        if (end>MAX_INDEX_INTEGER/1e6 or ticks(end)+ticks(self.seconds_after)>MAX_INDEX_INTEGER or
                max(self.start_frame,self.end_frame)*25>MAX_INDEX_INTEGER*10):
            raise ValueError('Episode bounds exceed the integer index representation')

    @property
    def token(self):
        return hashlib.sha256(json.dumps(asdict(self),sort_keys=True).encode()).hexdigest()


def parse_selection(value):
    if isinstance(value,EpisodeSelection):return value
    if not isinstance(value,dict):raise ValueError('EpisodeSelection or dictionary required')
    try:return EpisodeSelection(**value)
    except TypeError as exc:raise ValueError(f'Invalid episode selection fields: {exc}') from exc


def publish_episode(state, selection):
    """Call before rendering widgets or in a Streamlit callback. Share one match-scoped selection.

    Accepts the dataclass or its plain JSON-compatible dictionary. A same-match
    picker may also call during rendering without modifying the match widget.
    """
    selection=parse_selection(selection)
    state.setdefault('_episode_selections',{})[selection.match_id]=asdict(selection)
    if state.get('selected_match_id')!=selection.match_id:state['selected_match_id']=selection.match_id
    return selection.token


def clear_episode(state, match_id):
    state.get('_episode_selections',{}).pop(str(match_id),None)
    state.get('_moment_origins',{}).pop(str(match_id),None)


def map_boundary(frame, source_domain, target_domain):
    """Ceiling of the rational boundary; this is interval membership, not interpolation."""
    source_rate,target_rate=FRAME_RATES[source_domain],FRAME_RATES[target_domain]
    return (frame*target_rate+source_rate-1)//source_rate


def resolve_episode(engine, selection, *, source_index=None):
    selection=parse_selection(selection)
    if str(engine.index.mid)!=selection.match_id:raise ValueError('Episode belongs to a different match')
    engine.unchanged()
    target_domain='pose' if isinstance(engine.index,PoseAccess) else 'xy'
    source_index=source_index or (engine.index if selection.frame_domain==target_domain else (
        engine.xy_engine.index if target_domain=='pose' and engine.xy_engine is not None else None))
    if source_index is not None and (source_index.mid!=selection.match_id or
            ('pose' if isinstance(source_index,PoseAccess) else 'xy')!=selection.frame_domain):
        raise ValueError('Episode source index identity/domain differs')
    if source_index is not None:source_index.unchanged()
    start_us=ticks(clock_seconds(selection.start_timestamp));end_us=ticks(clock_seconds(selection.end_timestamp))
    warnings=[];anchors={}
    for name,frame,clock in [('start',selection.start_frame,start_us),('end',selection.end_frame,end_us)]:
        candidates=source_index.frame_rows(selection.period,frame) if source_index is not None else []
        if len(candidates)>1:raise ValueError(f'Episode {name} frame identity is ambiguous')
        if candidates and candidates[0]['clock_us'] is not None:
            if candidates[0]['clock_us']!=clock:raise ValueError(f'Episode {name} frame/timestamp conflict')
            anchors[name]='verified'
        else:
            anchors[name]='unavailable';warnings.append(f'Original {selection.frame_domain} {name} anchor unavailable; interval mapping is nominal')
    first=map_boundary(selection.start_frame,selection.frame_domain,target_domain)
    end=map_boundary(selection.end_frame,selection.frame_domain,target_domain)
    base=engine.index.frames(selection.period,first,end)
    # A converted boundary may lie between target frames. Do not call its first
    # observation simultaneous; retain only original frames and verify their clocks.
    if any(r['clock_us'] is not None and not start_us<=r['clock_us']<end_us for r in base):
        raise ValueError('Episode frame and clock intervals disagree in the target product')
    if selection.phase_id is not None:
        phases=[p for p in engine.context.phases if p['index']==selection.phase_id and p['period']==selection.period]
        if len(phases)>1:raise ValueError('Episode phase identity is ambiguous')
        if not phases:warnings.append('Phase ID unavailable in this period; no phase was invented')
        elif not phases[0]['interval_valid']:raise ValueError('Episode phase has an invalid interval')
        else:
            phase=phases[0];rate=FRAME_RATES[selection.frame_domain]
            if not (10*selection.start_frame<rate*phase['frame_end'] and 10*selection.end_frame>rate*phase['frame_start']):
                raise ValueError('Episode frame interval does not overlap the declared phase')
    padded_start=max(0,start_us-ticks(selection.seconds_before));padded_end=end_us+ticks(selection.seconds_after)
    if selection.seconds_before or selection.seconds_after:
        rows=engine.index.times(selection.period,padded_start/1e6,padded_end/1e6)
        if any(r['clock_us'] is None for r in base):
            raise ValueError('Episode padding requires clocks for all base observations')
        if not {r['ordinal'] for r in base}<={r['ordinal'] for r in rows}:
            raise ValueError('Padded clock selection lost an original episode frame')
    else:rows=base
    metadata=dict(schema_version=1,selection=asdict(selection),token=selection.token,
        target_frame_domain=target_domain,target_frame_rate_hz=FRAME_RATES[target_domain],
        mapped_start_frame=first,mapped_end_frame_exclusive=end,endpoint_verification=anchors,
        padded_start_us=padded_start,padded_end_us=padded_end,records=len(rows),base_records=len(base),
        interval_semantics='half-open; same period; original observations only; no interpolation or nearest-frame synchronization',warnings=warnings)
    return rows,metadata
