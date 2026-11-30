"""Integer-grid Body Pose / XY joins using bounded on-disk offset lookup."""
from collections import Counter,defaultdict
import hashlib
import json
from .contextual_contracts import integer,clock_seconds,ticks,xy,fraction
from .pose_stats import Distribution


class TrackingIndex:
    """Index frame identities and byte offsets, never retain tracking player data."""
    def __init__(self,path,config,progress=None,cancel=None):
        self.path=path;self.config=config;self.entries={};self.periods_by_frame=defaultdict(set)
        self.counts=Counter();digest=hashlib.sha256();size=path.stat().st_size
        with path.open('rb') as stream:
            while True:
                if cancel and cancel():raise InterruptedError('Tracking indexing cancelled')
                offset=stream.tell();raw=stream.readline(config.max_line_bytes+1)
                if not raw:break
                digest.update(raw)
                if len(raw)>config.max_line_bytes:raise ValueError('Tracking line limit exceeded')
                if not raw.strip():continue
                self.counts['records']+=1
                if self.counts['records']>config.max_frames:raise ValueError('Tracking frame limit exceeded')
                try:
                    row=json.loads(raw)
                    if not isinstance(row,dict):raise ValueError('Frame must be an object')
                except (ValueError,UnicodeError,RecursionError):
                    self.counts['malformed']+=1;continue
                fid,period=integer(row.get('frame')),integer(row.get('period'))
                if fid is None or fid<0:self.counts['invalid_identity']+=1;continue
                key=(period,fid)
                if key in self.entries:
                    previous,n=self.entries[key];self.entries[key]=(previous,n+1);self.counts['duplicates']+=1
                else:self.entries[key]=(offset,1)
                self.periods_by_frame[fid].add(period)
                if progress and self.counts['records']%2000==0:progress('index_xy',stream.tell(),size)
        self.sha256=digest.hexdigest();self.stream=path.open('rb')

    def get(self,period,frame):
        entry=self.entries.get((period,frame))
        if not entry:return None,'PERIOD_DISAGREEMENT' if frame in self.periods_by_frame else 'NOT_FOUND'
        offset,count=entry
        if count!=1:return None,'AMBIGUOUS'
        self.stream.seek(offset)
        return json.loads(self.stream.readline(self.config.max_line_bytes+1)),'NOMINAL'

    def close(self):self.stream.close()


def unique_players(frame):
    rows=frame.get('player_data')
    if not isinstance(rows,list):return {},set()
    grouped=defaultdict(list)
    for row in rows:
        if isinstance(row,dict):
            pid=integer(row.get('player_id'))
            if pid is not None:grouped[pid].append(row)
    return {pid:rows[0] for pid,rows in grouped.items() if len(rows)==1},{pid for pid,rows in grouped.items() if len(rows)>1}


class PoseXYSync:
    def __init__(self,index,metadata,config):
        self.index=index;self.config=config;self.counts=Counter();self.periods=defaultdict(Counter)
        self.players=defaultdict(Counter);self.distances={};self.player_distances={};self.clocks=Distribution(scale=.001)
        self.teams={integer(p.get('id')):integer(p.get('team_id')) for p in metadata.get('players',[])}

    def _dist(self,container,key):
        if key not in container:container[key]=Distribution(scale=.001,step=self.config.histogram_relative_step,bins=self.config.histogram_bins)
        return container[key]

    def consume(self,pose):
        period=integer(pose.get('period'));fid=integer(pose.get('frame'))
        pc=self.periods[period if period in (1,2,3,4,5) else 'unassigned']
        def mark(name):self.counts[name]+=1;pc[name]+=1
        mark('pose_frames')
        result={'status':'NOT_ON_GRID','tracking_xy_ids':set(),'time_checked':False}
        if fid%5:mark('not_on_exact_grid');return result
        mark('nominal_grid_frames')
        if period not in (1,2,3,4,5):mark('unassigned_period');result['status']='NOT_EVALUATED';return result
        row,status=self.index.get(period,fid*2//5)
        result['status']=status
        if row is None:mark(status.lower());return result
        mark('nominal_with_tracking')
        ps,ts=clock_seconds(pose.get('timestamp')),clock_seconds(row.get('timestamp'))
        if ps is None or ts is None:mark('clock_unavailable');result['status']='CLOCK_UNAVAILABLE';return result
        delta=ticks(ps)-ticks(ts);self.clocks.add(abs(delta)/1_000_000)
        if delta:
            mark('clock_disagreement');result['status']='CLOCK_DISAGREEMENT';return result
        mark('time_checked_frames');result.update(status='TIME_CHECKED',time_checked=True)
        pp,pdup=unique_players(pose);tp,tdup=unique_players(row)
        mark('frames_with_duplicate_player_ids') if pdup or tdup else None
        common=pp.keys() & tp.keys()
        for pid in pp.keys()|tp.keys():
            key=(pid,period);c=self.players[key]
            if pid in pdup or pid in tdup:c['ambiguous_player_frames']+=1;continue
            c['nominal_time_checked_opportunities']+=1
            if pid not in common:
                field='pose_only_observations' if pid in pp else 'xy_only_observations'
                c[field]+=1;self.counts[field]+=1;pc[field]+=1;continue
            c['both_sources_observations']+=1;self.counts['both_sources_observations']+=1;pc['both_sources_observations']+=1
            pf,tf=pp[pid].get('is_detected'),tp[pid].get('is_detected')
            if type(pf) is bool and type(tf) is bool:
                c['flag_comparable']+=1;pc['flag_comparable']+=1;self.counts['flag_comparable']+=1
                if pf!=tf:c['flag_disagreements']+=1;pc['flag_disagreements']+=1;self.counts['flag_disagreements']+=1
            else:c['flag_unknown']+=1
            a,b=xy(pp[pid]),xy(tp[pid])
            if a and b:
                import math
                value=math.dist(a,b)
                if not math.isfinite(value):c['invalid_distance']+=1;continue
                detection='both_detected' if pf is True and tf is True else 'both_extrapolated' if pf is False and tf is False else 'mixed' if type(pf) is bool and type(tf) is bool else 'unknown'
                self._dist(self.distances,(period,detection)).add(value)
                self._dist(self.player_distances,key).add(value)
                c['xy_comparisons']+=1;result['tracking_xy_ids'].add(pid)
        return result

    def result(self,pose_duplicates=0):
        return {'counts':dict(self.counts),'tracking_index_counts':dict(self.index.counts),
                'unique_pose_population_certified':pose_duplicates==0,
                'population_policy':'first occurrence per period/frame; duplicate pose keys invalidate certification',
                'clock_absolute_difference_seconds':self.clocks.result(),
                'by_period':[dict(period=p,**c) for p,c in self.periods.items()],
                'by_player':[dict(player_id=pid,period=p,team_id=self.teams.get(pid),**c,
                    xy_difference_m=self.player_distances[(pid,p)].result() if (pid,p) in self.player_distances else None)
                    for (pid,p),c in self.players.items()],
                'xy_differences':[dict(period=p,detection=d,units='m',**stats.result()) for (p,d),stats in self.distances.items()]}


class PoseEventContext:
    """Both event endpoints; only exact 10/25-grid and checked clocks certify context."""
    def __init__(self,events,mid):
        self.rows=[];self.queries=defaultdict(list)
        for e in events:
            for endpoint in ('start','end'):
                f=e['frame_'+endpoint];period=e['period']
                status='NOT_FOUND'
                if e['match_id']!=mid or period not in (1,2,3,4,5) or not e['interval_valid'] or f is None or f<0:status='NOT_EVALUATED'
                elif f%2:status='NOT_ON_POSE_GRID'
                r=dict(event_id=e['event_id'],event_row=e['row_number'],event_type=e['event_type'],endpoint=endpoint,
                       period=period,player_id=e['player_id'],tracking_reference_frame=f,
                       reference_time_seconds=e['time_'+endpoint+'_seconds'],has_epv=e['has_epv'],has_pressure=e['has_pressure'],
                       pose_status=status,pose_candidates=0,pose_joints=False,shoulders=False,hips=False,head=False,
                       simultaneous_pose_tracking=False,phase_unique=False)
                self.rows.append(r)
                if status=='NOT_FOUND':self.queries[(period,f*5//2)].append(r)

    def consume(self,frame,availability,sync,phase_keys):
        key=(integer(frame.get('period')),integer(frame.get('frame')))
        for r in self.queries.get(key,()):
            r['pose_candidates']+=1
            if r['pose_candidates']>1:
                r.update(pose_status='AMBIGUOUS',pose_joints=False,shoulders=False,hips=False,head=False,simultaneous_pose_tracking=False);continue
            seconds=clock_seconds(frame.get('timestamp'));reference=r['reference_time_seconds']
            r['time_delta_seconds']=seconds-reference if seconds is not None and reference is not None else None
            if seconds is None or reference is None:r['pose_status']='CLOCK_UNAVAILABLE';continue
            if ticks(seconds)!=ticks(reference):r['pose_status']='CLOCK_DISAGREEMENT';continue
            r['pose_status']='TIME_CHECKED';a=availability.get(r['player_id'],{})
            r['pose_joints']=bool(a.get('joints'))
            for name in ('shoulders','hips','head'):r[name]=bool(a.get(name))
            r['simultaneous_pose_tracking']=bool(r['pose_joints'] and sync['time_checked'] and r['player_id'] in sync['tracking_xy_ids'])
            r['phase_unique']=len(phase_keys)==1

    def result(self,extents=None):
        if extents is not None:
            for r in self.rows:
                state=extents.get(r['period']);f=r['tracking_reference_frame']
                r['within_file_extent']=bool(state and f is not None and 2*state['first_frame']<=5*f<=2*state['last_frame'])
        cohorts=[]
        for endpoint in ('start','end'):
            for name,predicate in [('all',lambda r:True),('epv',lambda r:r['has_epv']),('pressure',lambda r:r['has_pressure']),
                                   ('epv_and_pressure',lambda r:r['has_epv'] and r['has_pressure'])]:
                all_rows=[r for r in self.rows if r['endpoint']==endpoint and predicate(r)]
                rows=[r for r in all_rows if r.get('within_file_extent',True)]
                both=sum(r['simultaneous_pose_tracking'] for r in rows)
                cohorts.append(dict(endpoint=endpoint,cohort=name,event_denominator=len(rows),
                    all_source_events=len(all_rows),outside_file_extent=len(all_rows)-len(rows),
                    on_pose_grid=sum(r['pose_status'] not in ('NOT_ON_POSE_GRID','NOT_EVALUATED') for r in rows),
                    time_checked=sum(r['pose_status']=='TIME_CHECKED' for r in rows),
                    pose_available=sum(r['pose_joints'] for r in rows),simultaneous_pose_tracking=both,
                    simultaneous_fraction=fraction(both,len(rows)),
                    simultaneous_with_unique_phase=sum(r['simultaneous_pose_tracking'] and r['phase_unique'] for r in rows)))
        return cohorts,self.rows
