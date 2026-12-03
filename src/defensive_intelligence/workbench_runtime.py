"""One selected window, existing indices and result projections; no scientific calculations."""
from collections import OrderedDict
from dataclasses import replace,asdict
import time
from typing import Any
from .episode_selection import parse_selection,resolve_episode
from .intelligence_contracts import EpisodeRequest,COMPATIBLE,PARTIAL,ENGINES
from .intelligence_resolver import EvidenceResolver,compatibility
from .intelligence_moments import build_moments,integrated_timeline
from .managed_runtime import ManagedShapeRuntime as ShapeRuntime
from .episode_runtime import digest
from .pose_replay_engine import open_pose


class PresentationResolver(EvidenceResolver):
    last_loaded: tuple|None=None
    def raw(self,engine,key):
        data=super().raw(engine,key);self.last_loaded=(engine,key,data);return data

    def take_loaded(self):
        loaded=self.last_loaded;self.last_loaded=None;return loaded


def frame_reference(rows,period,clock_us,domain,conflict=None):
    found=[r for r in rows if str(r['period'])==str(period) and r['clock_us']==clock_us]
    base=dict(domain=domain,requested_us=clock_us,effective_us=None,frame=None,period=period)
    if conflict:return dict(base,status='Temporal conflict',reason=conflict),None
    if len(found)>1:return dict(base,status='Temporal conflict',reason='Duplicate original clock'),None
    if not found:return dict(base,status='Unavailable observation',reason='No exact original source clock; no nearest substitution'),None
    r=found[0]
    return dict(base,status='Source-exclusive frame',effective_us=r['clock_us'],frame=r['frame'],ordinal=r['ordinal']),r


class WorkbenchRuntime:
    def __init__(self,mid,manifest,tree,root,selection,*,shape=None,pose=None,catalog_pin=None):
        self.mid=str(mid);self.root=root;self.manifest=manifest;self.tree=tree
        self.shape=shape or ShapeRuntime(mid,manifest,tree,root,catalog_pin=catalog_pin);self.pose=pose
        self.resolver=PresentationResolver(root,pose.sources if pose else self.shape.sources)
        self.selection=parse_selection(selection);self.rows={};self.windows={};self.errors={};self.states=OrderedDict()
        self.evidence={};self.visual_rows={};self.moments=[];self.timeline=[];self.measurements=[];self.window_queries=0
        self.presentation_limit=6;self.timeline_rebuilds=0;self._timeline_token=None;self._visual_tokens={};self._batch=False
        phase=next((p for p in self.shape.data['episodes'] if p['phase_id']==self.selection.phase_id and p['period']==self.selection.period),{})
        team=phase.get('defending_team') or self.shape.xy.teams[0]['id']
        self.request=EpisodeRequest(self.selection.__dict__,team);self.prepare();self.rebuild_moments()

    def prepare(self):
        for domain,engine in [('xy',self.shape.xy),('pose',self.pose)]:
            if engine is None or domain in self.rows:continue
            t=time.perf_counter()
            try:self.rows[domain],self.windows[domain]=resolve_episode(engine,asdict(self.selection))
            except ValueError as exc:self.rows[domain]=[];self.errors[domain]=str(exc)
            self.window_queries+=1;self.measurements.append(dict(stage='Indexed '+domain+' window',seconds=time.perf_counter()-t,records=len(self.rows[domain])))

    def open_pose(self,scope):
        if self.pose is None or self.pose.scope!=scope:
            self.pose=open_pose(self.mid,scope,self.manifest,self.tree,self.root,build=False,xy_engine=self.shape.xy)
            self.rows.pop('pose',None);self.windows.pop('pose',None);self.errors.pop('pose',None);self.states.clear()
            self.resolver=PresentationResolver(self.root,self.pose.sources)
            # A scope change never relabels loaded Readiness evidence.
            if self.evidence.get('readiness',{}).get('identity',{}).get('scope')!=scope:
                self.evidence.pop('readiness',None);self.visual_rows.pop('readiness',None)
        self.prepare();self.rebuild_moments()

    def origin(self,domain):return min((r['clock_us'] for r in self.rows.get(domain,[]) if r['clock_us'] is not None),default=self.request_bounds[0])
    @property
    def request_bounds(self):
        from .intelligence_contracts import bounds
        return bounds(asdict(self.selection))

    def snapshot(self,state):
        self.shape.unchanged()
        if self.pose:self.pose.unchanged()
        refs={};descriptors={}
        for domain in ('xy','pose'):
            refs[domain],descriptors[domain]=frame_reference(self.rows.get(domain,[]),state.period,state.requested_us,domain,self.errors.get(domain))
        a,b=descriptors['xy'],descriptors['pose']
        if a and b:
            status='Verified exact association' if a['frame'] is not None and b['frame'] is not None and 5*a['frame']==2*b['frame'] else 'Temporal conflict'
            for ref in refs.values():ref['status']=status
        state.source_references=refs;domain=state.domain;row=descriptors[domain]
        if row is None:return None
        key=(domain,row['ordinal'])
        if key not in self.states:
            engine=self.shape.xy if domain=='xy' else self.pose
            if engine is None:return None
            self.states[key]=engine.state(row)
            while len(self.states)>self.presentation_limit:self.states.popitem(last=False)
        self.states.move_to_end(key)
        return self.states[key]

    def load_results(self,keys,*,population=None,candidate=None,borrowed=None):
        """Validate the explicitly chosen family, including its cross-result parents."""
        self.request=replace(self.request,parents={e:k for e,k in keys.items() if k})
        self._batch=True
        try:
            for engine in ENGINES:
                self.load_result(engine,keys.get(engine),population=population,candidate=candidate,borrowed=(borrowed or {}).get(engine))
        finally:self._batch=False
        self.rebuild_moments()

    def load_result(self,engine,key,*,population=None,candidate=None,borrowed=None):
        request=replace(self.request,population=population or self.request.population,candidate_id=candidate)
        self.resolver.last_loaded=None
        ref=self.resolver.resolve(engine,key,request);self.evidence[engine]=ref;self.request=request
        if ref['status'] in (COMPATIBLE,PARTIAL) and engine in ('shape','readiness'):
            visual_token=(key,ref['sha256'],request.population,self.request_bounds)
            if self._visual_tokens.get(engine)==visual_token:
                self.resolver.last_loaded=None
                if not self._batch:self.rebuild_moments()
                return ref
            loaded=self.resolver.take_loaded()
            # Retain the payload verified by the resolver, never an unchecked mutable
            # borrowed object merely because it advertises the same scientific key.
            data=loaded[2] if loaded else None
            if data is None:data=self.resolver.raw(engine,key)
            lo,hi=self.request_bounds
            if engine=='shape':
                self.visual_rows[engine]={(r['period'],r['frame'],r['clock_us']):dict(r['populations'][request.population]) for r in data['frames'] if lo<=r['clock_us']<hi}
            else:
                self.visual_rows[engine]={(r['period'],r['frame'],r['clock_us'],r['player_id']):{k:v for k,v in r.items() if k!='context'} for r in data['by_frame'] if lo<=r['clock_us']<hi}
            self._visual_tokens[engine]=visual_token
        elif ref['status'] not in (COMPATIBLE,PARTIAL):
            self.visual_rows.pop(engine,None);self._visual_tokens.pop(engine,None)
        self.resolver.last_loaded=None
        if not self._batch:self.rebuild_moments()
        return ref

    def rebuild_moments(self):
        token=(digest(self.request.plain()),tuple((e,id(r)) for e,r in self.evidence.items()))
        if token==self._timeline_token:return
        self.moments=build_moments(self.request,self.shape.data['episodes'],self.evidence)
        self.timeline=integrated_timeline(self.evidence,self.moments,self.request)
        self._timeline_token=token;self.timeline_rebuilds+=1

    def manual_moment(self,state):
        ref,_=frame_reference(self.rows.get(state.domain,[]),state.period,state.requested_us,state.domain,self.errors.get(state.domain))
        if ref['frame'] is None:raise ValueError('An exact original observation is required')
        row=dict(period=state.period,clock_us=state.requested_us,frame=ref['frame'],frame_domain=state.domain,provenance='Existing indexed '+state.domain+' observation')
        moment=next(m for m in build_moments(self.request,[],{},row) if m['origin']=='User')
        self.moments=[m for m in self.moments if m['origin']!='User']+[moment]
        state.choose_moment(moment)

    def shape_at(self,snapshot):
        if snapshot is None:return None
        r=snapshot['provenance']['original_record'];return self.visual_rows.get('shape',{}).get((int(r['period']),r['frame'],r['clock_us']))

    def readiness_at(self,snapshot):
        if snapshot is None:return []
        if self.evidence.get('readiness',{}).get('identity',{}).get('scope')!=getattr(self.pose,'scope',None):return []
        prefix=(int(snapshot['period']),snapshot['frame'],snapshot['clock_us'])
        return [r for k,r in self.visual_rows.get('readiness',{}).items() if k[:3]==prefix and r['temporal_valid']]

    def motion(self,state,seconds=1.,max_postures=5):
        if self.pose is None:return []
        rows=[r for r in self.rows.get('pose',[]) if state.requested_us-int(seconds*1e6)<=r['clock_us']<=state.requested_us]
        return self.pose.motion(rows,state.player_id,max_postures) if rows else []

    def trails(self,state):
        """Existing replay renderer receives segments constrained to this authorized window."""
        rows=[r for r in self.rows.get('xy',[]) if state.requested_us-1_000_000<=r['clock_us']<=state.requested_us]
        result=[];previous=None
        for row in rows:
            current=self.shape.xy.state(row)
            if previous and row['frame']==previous[0]['frame']+1 and row['clock_us']-previous[0]['clock_us']==100_000:
                prior={p['player_id']:p for p in previous[1]['players']}
                for p in current['players']:
                    q=prior.get(p['player_id'])
                    if q and q['xy'] is not None and p['xy'] is not None:result.append(dict(entity=str(p['player_id']),start=q['xy'],end=p['xy'],detection=p['detection'],team_id=p['team_id']))
            previous=(row,current)
        return result

    def release(self):
        self.states.clear();self.visual_rows.clear();self.evidence.clear();self.timeline=[];self.moments=[];self.resolver.release()
        self._timeline_token=None;self._visual_tokens.clear();self.resolver.last_loaded=None
