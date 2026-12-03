"""Serializable presentation state. No analytical identity depends on these fields."""
from dataclasses import asdict,dataclass,field
import math
from .episode_selection import parse_selection
from .intelligence_contracts import bounds

VERSION='1.0.0'
PERSPECTIVES=('Tactical View','Orientation View','Regional Pose View','Individual Analysis')


@dataclass
class WorkbenchState:
    selection: dict
    schema_version: str=VERSION
    candidate: str|None=None
    key_moment: dict|None=None
    requested_us: int|None=None
    source_references: dict=field(default_factory=dict)
    playing: bool=False
    speed: float=1.0
    perspective: str='Tactical View'
    player_id: int|None=None
    region: tuple|None=None
    zoom_region: bool=True
    layers: list=field(default_factory=lambda:['Players','Ball','Centroid','Convex hull','Bounding rectangle','shoulder','hip','axis','front','Player movement','Ball direction'])
    metric: str='width'
    result_identities: dict=field(default_factory=dict)
    quality_references: dict=field(default_factory=dict)
    origin: dict=field(default_factory=dict)
    camera: str='Oblique'
    camera_revision: int=0
    interaction: str='Select region'

    def __post_init__(self):
        if self.schema_version!=VERSION:raise ValueError('Unsupported Workbench state version')
        self.selection=asdict(parse_selection(self.selection))
        if self.perspective not in PERSPECTIVES:raise ValueError('Unknown perspective')
        if self.requested_us is None:self.requested_us=self.interval[0]
        self.seek(self.requested_us)
        self.set_region(self.region)

    @property
    def interval(self):return bounds(self.selection)
    @property
    def domain(self):return 'xy' if self.perspective=='Tactical View' else 'pose'
    @property
    def period(self):return self.selection['period']
    @property
    def step_us(self):return 100_000 if self.domain=='xy' else 40_000

    def seek(self,clock_us,period=None):
        if period is not None and int(period)!=self.period:raise ValueError('Cross-period cursor rejected')
        if type(clock_us) is not int or not self.interval[0]<=clock_us<=self.interval[1]:
            raise ValueError('Cursor outside the authorized interval')
        self.requested_us=clock_us;self.playing=False;self.source_references={}

    def choose_moment(self,moment):
        self.seek(moment['clock_us'],moment['period']);self.key_moment=dict(moment)
        if moment.get('candidate_id'):self.candidate=moment['candidate_id']

    def switch(self,perspective):
        if perspective not in PERSPECTIVES:raise ValueError('Unknown perspective')
        self.perspective=perspective;self.playing=False

    def set_region(self,region):
        if region is not None:
            if len(region)!=4 or not all(isinstance(x,(int,float)) and math.isfinite(x) for x in region):raise ValueError('Finite rectangular bounds required')
            if region[0]>=region[2] or region[1]>=region[3]:raise ValueError('Region must have positive area')
            region=tuple(float(x) for x in region)
        self.region=region

    def plain(self):return asdict(self)


def in_region(player,region):
    """Inclusive original product XY anchor. Joints never substitute a missing anchor."""
    xy=player.get('xy')
    return xy is not None and (region is None or region[0]<=xy[0]<=region[2] and region[1]<=xy[1]<=region[3])


def apply_graph_selection(state,event,kind):
    selection=event.get('selection',{})
    if kind=='action' and selection.get('box'):
        box=selection['box'][-1];xs=box.get('x',[]);ys=box.get('y',[])
        if state.interaction=='Select region':
            if len(xs)==2 and len(ys)==2:state.set_region((min(xs),min(ys),max(xs),max(ys)))
            return
    points=selection.get('points',[])
    if not points:return
    if len(points)!=1:raise ValueError('Select exactly one original point to navigate or select a player')
    data=points[-1].get('customdata') or []
    if kind=='action' and data and data[0]=='player':state.player_id=int(data[1])
    elif kind=='timeline' and len(data)>=6:
        state.seek(int(data[5]),data[0])
        if data[3] is not None:state.player_id=int(data[3])
    elif kind=='matrix' and len(data)>=3:
        state.seek(int(data[2]),data[1]);state.player_id=int(data[0]);state.switch('Individual Analysis')
    elif kind=='fingerprint' and len(data)>=3 and data[2] is not None:state.seek(int(data[2]),data[0])


class PlaybackController:
    """Wall-time progression on the active source grid; gaps remain empty slots."""
    def __init__(self):self.started=None;self.anchor_us=0;self.updates=0;self.skipped=0;self.elapsed=0.0
    def start(self,state,now):
        if state.speed not in (.25,.5,1.,2.,4.):raise ValueError('Unsupported speed')
        self.started=now;self.anchor_us=state.requested_us;self.updates=0;self.skipped=0;self.elapsed=0.;state.playing=True
    def move(self,state,direction,origin_us):
        step=state.step_us;t=state.requested_us
        index=math.floor((t-origin_us)/step)+1 if direction>0 else math.ceil((t-origin_us)/step)-1
        value=origin_us+index*step
        lo,hi=state.interval
        if lo<=value<hi:state.seek(value)
        else:state.playing=False
    def advance(self,state,now,origin_us):
        if not state.playing or self.started is None:return
        self.elapsed=max(0,now-self.started)
        target=self.anchor_us+int(self.elapsed*state.speed*1e6);lo,hi=state.interval;step=state.step_us
        value=origin_us+math.floor((min(target,hi-1)-origin_us)/step)*step
        value=max(lo,value)
        if value>state.requested_us:
            self.skipped+=max(0,(value-state.requested_us)//step-1);state.requested_us=value;self.updates+=1
        if target>=hi:state.playing=False
    @property
    def fps(self):return self.updates/self.elapsed if self.elapsed else 0.
