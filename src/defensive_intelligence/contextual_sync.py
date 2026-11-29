"""Period-safe interval joins and streaming contextual tracking synchronization."""
from __future__ import annotations
from bisect import bisect_left, bisect_right
from collections import Counter,defaultdict
import hashlib
import json
import math
import statistics
import time
from .contextual_contracts import (ContextConfig,Issues,integer,number,clock_seconds,ticks,
                                   xy,fraction,event_absolute_xy)
from .tracking_quality import peak_memory


class PhaseIndex:
    """Sweep endpoints once; point lookup is O(log P + active overlap), no frame expansion."""
    def __init__(self, phases, config=None, match_id=None):
        self.config=config or ContextConfig();self.phases={p['phase_key']:p for p in phases}
        self.issues=Issues(self.config.max_examples);self.segments={};self.starts={}
        changes=defaultdict(lambda:defaultdict(lambda:[set(),set()]))
        for p in phases:
            start,end=p['frame_start'],p['frame_end'];period=p['period']
            if (match_id is not None and p['match_id']!=match_id) or period not in (1,2,3,4,5): continue
            if start is None or end is None or start<0 or end<=start or not p['interval_valid']: continue
            changes[period][start][1].add(p['phase_key']);changes[period][end][0].add(p['phase_key'])
        for period,points in changes.items():
            active=set();segments=[];positions=sorted(points)
            for i,point in enumerate(positions[:-1]):
                remove,add=points[point];active.difference_update(remove);active.update(add)
                if len(active)>self.config.max_active_phases: raise ValueError('Maximum active phase overlap exceeded')
                end=positions[i+1]
                keys=tuple(sorted(active));segments.append((point,end,keys))
                if len(keys)>1:
                    semantic={(self.phases[k]['team_in_possession_id'],self.phases[k]['offensive_phase'],self.phases[k]['defensive_phase']) for k in keys}
                    self.issues.add('incompatible_phase_overlap' if len(semantic)>1 else 'redundant_phase_overlap',
                        impact='ANALYTICAL' if len(semantic)>1 else 'CONTEXTUAL',
                        example={'period':period,'start':point,'end_exclusive':end,'phase_keys':keys})
            self.segments[period]=segments;self.starts[period]=[s[0] for s in segments]

    def at(self,period,frame):
        if period is None or frame is None: return ()
        segments=self.segments.get(period,());i=bisect_right(self.starts.get(period,()),frame)-1
        return segments[i][2] if i>=0 and frame<segments[i][1] else ()

    def segment_summary(self,metadata):
        result=[]
        for p in metadata.get('match_periods',[]):
            period,start,last=integer(p.get('period')),integer(p.get('start_frame')),integer(p.get('end_frame'))
            if start is None or last is None or last<start: continue
            # Preserve F1.2's metadata participation/end-frame convention. Phase ends
            # themselves remain exclusive, as demonstrated by the official tutorial.
            end=last+1
            counts=Counter()
            for a,b,keys in self.segments.get(period,[]):
                length=max(0,min(b,end)-max(a,start))
                if keys: counts['covered_frame_slots']+=length
                if len(keys)>1: counts['ambiguous_frame_slots']+=length
            result.append(dict(period=period,start_frame=start,metadata_last_frame=last,end_frame_exclusive=end,declared_frame_slots=end-start,
                metadata_endpoint_policy='INCLUSIVE_END_ASSUMPTION_REUSED_FROM_F1.2',
                covered_frame_slots=counts['covered_frame_slots'],ambiguous_frame_slots=counts['ambiguous_frame_slots'],
                without_phase_frame_slots=end-start-counts['covered_frame_slots'],
                without_phase_seconds=(end-start-counts['covered_frame_slots'])/self.config.nominal_fps,
                interpretation='OBSERVED_INTERVAL_UNION; absence is not confirmed data loss'))
        return result


class EventMatcher:
    """Keep nearest/exact candidates only, not the tracking sequence or a Cartesian join."""
    def __init__(self,events,config,match_id):
        self.config=config;self.queries=[];self.by_frame=defaultdict(list);self.by_time=defaultdict(list)
        for event in events:
            for endpoint in ('start','end'):
                frame=event['frame_'+endpoint];seconds=event['time_'+endpoint+'_seconds'];period=event['period']
                usable=event['match_id']==match_id and period in (1,2,3,4,5) and event['interval_valid'] and (frame is not None and frame>=0 or seconds is not None)
                q=dict(event=event,endpoint=endpoint,usable=usable,exact_count=0,time_count=0,best_distance=None,exact=None,nearest=None)
                i=len(self.queries);self.queries.append(q)
                if not usable: continue
                if frame is not None and frame>=0:self.by_frame[(period,frame)].append(i)
                if seconds is not None:self.by_time[period].append((ticks(seconds),i))
        self.time_keys={}
        for p,pairs in self.by_time.items():
            pairs.sort();self.time_keys[p]=[x[0] for x in pairs]

    def consume(self,frame,phase_keys,players):
        period=integer(frame.get('period'));fid=integer(frame.get('frame'));sec=clock_seconds(frame.get('timestamp'))
        indices=set(self.by_frame.get((period,fid),()))
        candidates=[]
        if sec is not None and period in self.by_time:
            ts=ticks(sec);tolerance=ticks(self.config.tolerance_seconds);keys=self.time_keys[period]
            candidates=self.by_time[period][bisect_left(keys,ts-tolerance):bisect_right(keys,ts+tolerance)]
            indices.update(i for _,i in candidates)
        for i in indices:
            q=self.queries[i];event=q['event'];endpoint=q['endpoint']
            actor=players.get(event['player_id'],[]) if event['player_id'] is not None else []
            actor_point=xy(actor[0]) if len(actor)==1 else None
            ball=xy(frame.get('ball_data'))
            snapshot=dict(frame=fid,period=period,timestamp_seconds=sec,phase_keys=phase_keys,
                actor_count=len(actor),actor_xy=actor_point,actor_detected=actor[0].get('is_detected') if len(actor)==1 and type(actor[0].get('is_detected')) is bool else None,
                ball_xy_valid=ball is not None,ball_detected=frame.get('ball_data',{}).get('is_detected') if isinstance(frame.get('ball_data'),dict) and type(frame['ball_data'].get('is_detected')) is bool else None,
                players_observed=sum(len(v) for v in players.values()))
            if event['frame_'+endpoint] is not None and event['frame_'+endpoint]==fid:
                q['exact_count']+=1;q['exact']=snapshot
            if sec is not None and event['time_'+endpoint+'_seconds'] is not None:
                distance=abs(ticks(sec)-ticks(event['time_'+endpoint+'_seconds']))
                if distance<=ticks(self.config.tolerance_seconds):
                    if q['best_distance'] is None or distance<q['best_distance']:
                        q.update(best_distance=distance,time_count=1,nearest=snapshot)
                    elif distance==q['best_distance']:q['time_count']+=1

    def results(self,index,metadata):
        result=[]
        for q in self.queries:
            e=q['event'];endpoint=q['endpoint'];snapshot=None
            if not q['usable']: status,method='NOT_EVALUATED','unusable_reference'
            elif q['exact_count']:
                status='EXACT' if q['exact_count']==1 else 'AMBIGUOUS';method='period_frame'
                if q['exact_count']==1:snapshot=q['exact']
            elif q['time_count']:
                status='AMBIGUOUS' if q['time_count']>1 else 'EXACT' if q['best_distance']==0 else 'APPROXIMATE'
                method='period_time_fallback'
                if q['time_count']==1:snapshot=q['nearest']
            else:status,method='NOT_FOUND','no_candidate'
            # Phase membership is an independent interval lookup when frame is available.
            phase_frame=e['frame_'+endpoint] if q['usable'] else None
            if (phase_frame is None or phase_frame<0) and snapshot:phase_frame=snapshot['frame']
            phase_keys=index.at(e['period'],phase_frame)
            phase_status='UNIQUE' if len(phase_keys)==1 else 'AMBIGUOUS' if len(phase_keys)>1 else 'NOT_FOUND'
            if not q['usable']:phase_status='NOT_EVALUATED'
            spatial,spatial_status=event_absolute_xy(e,endpoint,metadata)
            distance=None
            actual_time=snapshot['timestamp_seconds'] if snapshot else None;event_time=e['time_'+endpoint+'_seconds']
            time_consistent=actual_time is None or event_time is None or ticks(actual_time)==ticks(event_time)
            if spatial and snapshot and snapshot['actor_xy'] and status=='EXACT' and time_consistent:
                distance=math.hypot(spatial['x']-snapshot['actor_xy'][0],spatial['y']-snapshot['actor_xy'][1])
                if not math.isfinite(distance):distance=None;spatial_status='NOT_EVALUATED: arithmetic overflow'
            elif spatial and not time_consistent:spatial_status='NOT_EVALUATED: frame and clock disagree'
            elif spatial:spatial_status='NOT_EVALUATED: no exact unique actor coordinates'
            result.append(dict(event_row=e['row_number'],event_id=e['event_id'],match_id=e['match_id'],period=e['period'],
                endpoint=endpoint,event_type=e['event_type'],team_id=e['team_id'],player_id=e['player_id'],
                reference_frame=e['frame_'+endpoint],reference_time_seconds=event_time,
                match_status=status,match_method=method,candidate_count=q['exact_count'] or q['time_count'],
                matched_frame=snapshot['frame'] if snapshot else None,
                time_delta_seconds=actual_time-event_time if actual_time is not None and event_time is not None else None,
                time_references_consistent=time_consistent if actual_time is not None and event_time is not None else None,
                actor_xy_valid=bool(snapshot and snapshot['actor_xy']),actor_present=bool(snapshot and snapshot['actor_count']),
                actor_detection='detected' if snapshot and snapshot['actor_detected'] is True else 'extrapolated' if snapshot and snapshot['actor_detected'] is False else 'unknown',
                ball_xy_valid=bool(snapshot and snapshot['ball_xy_valid']),
                tracking_usable=bool(snapshot and snapshot['actor_xy'] and snapshot['ball_xy_valid']),
                phase_status=phase_status,phase_keys=phase_keys,spatial_status=spatial_status,
                spatial_contract_confidence='UNRESOLVED_OBE_INTERPRETATION' if e['event_type']=='on_ball_engagement' else 'DOCUMENTED_RULE',
                original_event_xy=[e['original_coordinates'].get('x_'+endpoint),e['original_coordinates'].get('y_'+endpoint)],
                transformed_event_xy=spatial,spatial_difference_m=distance,
                has_epv=e['has_epv'],has_pressure=e['has_pressure'],has_pressure_or_difficulty=e['has_pressure_or_difficulty'],
                epv_values=e['epv_values'],pressure_values=e['pressure_values']))
        return result


def synchronize(tracking_path,events,phases,metadata,config=None,progress=None):
    config=config or ContextConfig();started=time.perf_counter();mid=integer(metadata.get('id'))
    if mid is None:raise ValueError('Match metadata identity is required for synchronization')
    issues=Issues(config.max_examples);index=PhaseIndex(phases,config,mid);matcher=EventMatcher(events,config,mid)
    players={integer(p.get('id')):integer(p.get('team_id')) for p in metadata.get('players',[])}
    before=tracking_path.stat();digest=hashlib.sha256();bytes_read=0;counts=Counter();by_period=defaultdict(Counter)
    phase_stats={p['phase_key']:Counter() for p in phases};phase_team=defaultdict(Counter)
    team_period=defaultdict(Counter)
    known_teams={integer((metadata.get(role+'_team') or {}).get('id')) for role in ('home','away')}-{None}
    bins={};seen=set();complete=True;memory_before=peak_memory()
    with tracking_path.open('rb') as stream:
        while raw:=stream.readline(config.max_line_bytes+1):
            bytes_read+=len(raw);digest.update(raw)
            if len(raw)>config.max_line_bytes:
                issues.add('tracking_line_limit',status='NOT_EVALUATED',impact='CRITICAL');complete=False;break
            if not raw.strip():continue
            counts['frame_records']+=1
            try:
                frame=json.loads(raw)
                if not isinstance(frame,dict) or not isinstance(frame.get('player_data'),list) or any(not isinstance(p,dict) for p in frame['player_data']):raise ValueError('invalid frame structure')
            except (ValueError,UnicodeError,RecursionError):
                counts['malformed_frames']+=1;issues.add('malformed_tracking_frame',status='FAIL',impact='CRITICAL');continue
            fid,period=integer(frame.get('frame')),integer(frame.get('period'))
            sec=clock_seconds(frame.get('timestamp'));key=(period,fid)
            if fid is None or fid<0:
                issues.add('unusable_tracking_frame_id');counts['unusable_frame_ids']+=1;continue
            if len(seen)>=config.max_tracking_frames and key not in seen:
                issues.add('tracking_frame_limit',status='NOT_EVALUATED',impact='CRITICAL');complete=False;break
            phase_keys=index.at(period,fid)
            objects=defaultdict(list)
            for obj in frame['player_data']:objects[integer(obj.get('player_id'))].append(obj)
            matcher.consume(frame,phase_keys,objects)  # Duplicate frames still create ambiguous event matches.
            if key in seen:
                counts['duplicate_frame_records']+=1;issues.add('duplicate_tracking_frame');continue
            seen.add(key);counts['unique_frames']+=1
            period_key=period if period in (1,2,3,4,5) else 'unassigned'
            pc=by_period[period_key];pc['unique_frames']+=1
            ball_valid=xy(frame.get('ball_data')) is not None
            no_players=len(frame['player_data'])==0
            valid_player_points=sum(xy(p) is not None for p in frame['player_data'])
            both_usable=valid_player_points>0 and ball_valid
            status='unique' if len(phase_keys)==1 else 'ambiguous' if len(phase_keys)>1 else 'none'
            frame_counts=Counter(frames=1,empty_players=int(no_players),missing_ball_xy=int(not ball_valid),
                both_empty=int(no_players and not ball_valid),empty_players_only=int(no_players and ball_valid),
                missing_ball_only=int(not no_players and not ball_valid),ball_xy_frames=int(ball_valid),
                any_player_xy_frames=int(valid_player_points>0),usable_frames=int(both_usable),
                player_observations=len(frame['player_data']),player_xy_observations=valid_player_points)
            frame_counts['phase_'+status+'_frames']=1
            frame_counts['empty_players_phase_'+status]=int(no_players)
            per_team=defaultdict(Counter)
            for obj in frame['player_data']:
                flag=obj.get('is_detected');kind='detected' if flag is True else 'extrapolated' if flag is False else 'detection_unknown'
                frame_counts[kind]+=1
                team=players.get(integer(obj.get('player_id')),'unknown');per_team[team]['observations']+=1;per_team[team][kind]+=1
                per_team[team]['xy_observations']+=xy(obj) is not None
            for team in known_teams:
                tc=team_period[(period_key,team)];tc['unique_tracking_frames']+=1
                tc['frames_with_team_xy']+=per_team[team]['xy_observations']>0
                tc.update(per_team[team])
                if len(phase_keys)==1:
                    tc['unique_phase_frames']+=1
                    tc['in_possession_phase_frames' if index.phases[phase_keys[0]]['team_in_possession_id']==team else 'out_of_possession_phase_frames']+=1
            counts.update(frame_counts);pc.update(frame_counts)
            if len(phase_keys)==1:
                phase_stats[phase_keys[0]].update(frame_counts)
                for team,c in per_team.items():phase_team[(phase_keys[0],team)].update(c)
                possession=frame.get('possession') if isinstance(frame.get('possession'),dict) else {}
                group=possession.get('group');observed_team=integer((metadata.get('home_team' if group=='home team' else 'away_team') or {}).get('id')) if group in ('home team','away team') else None
                if observed_team is not None:
                    phase_stats[phase_keys[0]]['possession_comparable_frames']+=1
                    phase_stats[phase_keys[0]]['possession_team_disagreement_frames']+=observed_team!=index.phases[phase_keys[0]]['team_in_possession_id']
            elif len(phase_keys)>1:
                for phase_key in phase_keys:phase_stats[phase_key]['ambiguous_candidate_frames']+=1
            if sec is not None and period in (1,2,3,4,5):
                bin_key=(period,int(sec//config.bin_seconds))
                if bin_key not in bins and len(bins)>=config.max_bins:
                    issues.add('timeline_bin_limit',status='NOT_EVALUATED',impact='CRITICAL');complete=False;break
                row=bins.setdefault(bin_key,dict(period=period,bin_start_seconds=bin_key[1]*config.bin_seconds,bin_seconds=config.bin_seconds,
                    counts=Counter(),offensive_phases=Counter(),defensive_phases=Counter(),possession_groups=Counter(),event_types=Counter(),epv_events=0,pressure_events=0))
                row['counts'].update(frame_counts)
                if len(phase_keys)==1:
                    phase=index.phases[phase_keys[0]];row['offensive_phases'][phase['offensive_phase']]+=1;row['defensive_phases'][phase['defensive_phase']]+=1
                pos=frame.get('possession') if isinstance(frame.get('possession'),dict) else {}
                row['possession_groups'][str(pos.get('group') or 'unavailable')]+=1
            if progress and counts['frame_records']%1000==0:progress(bytes_read,before.st_size)
    for e in events:
        sec=e['time_'+config.event_anchor+'_seconds']
        if sec is None or e['match_id']!=mid:continue
        key=(e['period'],int(sec//config.bin_seconds))
        if key in bins:
            row=bins[key];row['event_types'][e['event_type']]+=1;row['epv_events']+=e['has_epv'];row['pressure_events']+=e['has_pressure']
        else:counts['events_without_timeline_bin']+=1
    matches=matcher.results(index,metadata)
    # No partial-stream result may certify that an unseen duplicate/closer candidate does not exist.
    if not complete:
        for m in matches:m['match_status']='NOT_EVALUATED';m['tracking_usable']=False
    anchors=[m for m in matches if m['endpoint']==config.event_anchor]
    for m in anchors:
        pc=by_period[m['period'] if m['period'] in (1,2,3,4,5) else 'unassigned']
        pc['events']+=1;pc['event_'+m['match_status'].lower()]+=1
        pc['event_phase_'+m['phase_status'].lower()]+=1;pc['tracking_usable_events']+=m['tracking_usable']
    time_differences=[];spatial_differences=[];spatial_by_type=[]
    def distribution(values):
        return {'count':len(values),'min':min(values) if values else None,'max':max(values) if values else None,
                'mean':statistics.fmean(values) if values else None,'median':statistics.median(values) if values else None}
    for endpoint in ('start','end'):
        selected=[m for m in matches if m['endpoint']==endpoint]
        values=[m['time_delta_seconds'] for m in selected if m['time_delta_seconds'] is not None]
        time_differences.append(dict(endpoint=endpoint,units='s',**distribution(values)))
        for detection in ('detected','extrapolated','unknown'):
            values=[m['spatial_difference_m'] for m in selected if m['actor_detection']==detection and m['spatial_difference_m'] is not None]
            spatial_differences.append(dict(endpoint=endpoint,actor_detection=detection,units='m',**distribution(values)))
            for typ in sorted({m['event_type'] for m in selected}):
                values=[m['spatial_difference_m'] for m in selected if m['event_type']==typ and m['actor_detection']==detection and m['spatial_difference_m'] is not None]
                spatial_by_type.append(dict(endpoint=endpoint,event_type=typ,actor_detection=detection,units='m',**distribution(values)))
    cohorts=[]
    for name,predicate in [('all',lambda r:True),('epv',lambda r:r['has_epv']),('pressure',lambda r:r['has_pressure']),
                           ('pressure_or_difficulty',lambda r:r['has_pressure_or_difficulty']),
                           ('epv_or_pressure',lambda r:r['has_epv'] or r['has_pressure'])]:
        selected=[r for r in anchors if predicate(r)];n=len(selected)
        usable=sum(r['tracking_usable'] for r in selected);unique_phase=sum(r['phase_status']=='UNIQUE' for r in selected)
        cohorts.append(dict(cohort=name,event_anchor=config.event_anchor,events=n,tracking_usable_events=usable,
            tracking_usable_fraction=fraction(usable,n),unique_phase_events=unique_phase,unique_phase_fraction=fraction(unique_phase,n),
            usable_and_unique_phase_events=sum(r['tracking_usable'] and r['phase_status']=='UNIQUE' for r in selected),
            exact_matches=sum(r['match_status']=='EXACT' for r in selected),approximate_matches=sum(r['match_status']=='APPROXIMATE' for r in selected)))
    phase_rows=[]
    for p in phases:
        stats=phase_stats[p['phase_key']];expected=p['expected_frame_slots']
        row=dict(p,**stats)
        for field in ('frames','usable_frames','any_player_xy_frames','ball_xy_frames','detected','extrapolated','detection_unknown','player_observations','ambiguous_candidate_frames'):row.setdefault(field,0)
        row['tracking_present_fraction']=fraction(row['frames'],expected)
        row['usable_coverage_fraction']=fraction(row['usable_frames'],expected)
        row['detected_fraction']=fraction(row['detected'],row['player_observations'])
        row['extrapolated_fraction']=fraction(row['extrapolated'],row['player_observations'])
        for role,team in [('in_possession',p['team_in_possession_id']),('out_of_possession',p['team_out_of_possession_id'])]:
            for metric in ('observations','detected','extrapolated','detection_unknown'):row[role+'_'+metric]=phase_team[(p['phase_key'],team)][metric]
        phase_rows.append(row)
    transitions=[p for p in phase_rows if p['defensive_phase']=='defending_transition' and p['match_id']==mid]
    values=[p['usable_coverage_fraction'] for p in transitions if p['usable_coverage_fraction'] is not None]
    scenarios=[dict(min_usable_coverage=t,qualifying_phases=sum(v>=t for v in values),evaluated_phases=len(values),
                    total_transition_phases=len(transitions),interpretation='DESCRIPTIVE_SCENARIO_NOT_SCIENTIFIC_SUFFICIENCY') for t in config.coverage_thresholds]
    timeline=[]
    for row in bins.values():
        row.update(row.pop('counts'))
        for field in ('offensive_phases','defensive_phases','possession_groups','event_types'):row[field]=dict(row[field])
        row['detected_fraction']=fraction(row.get('detected',0),row.get('player_observations',0))
        row['extrapolated_fraction']=fraction(row.get('extrapolated',0),row.get('player_observations',0))
        row['usable_fraction']=fraction(row.get('usable_frames',0),row.get('frames',0));timeline.append(row)
        row['nominal_bin_frame_slots']=config.bin_seconds*config.nominal_fps
        row['observed_tracking_fraction']=fraction(row.get('frames',0),row['nominal_bin_frame_slots'])
    for m in anchors:
        if m['match_status'] in ('NOT_FOUND','AMBIGUOUS'):issues.add('event_tracking_'+m['match_status'].lower(),example={'row':m['event_row'],'endpoint':m['endpoint']})
        if m['match_status']=='APPROXIMATE':issues.add('approximate_event_tracking',impact='CONTEXTUAL',example={'row':m['event_row'],'delta_seconds':m['time_delta_seconds']})
        if m['phase_status']=='AMBIGUOUS':issues.add('event_phase_ambiguous',example=m['event_row'])
    for m in matches:
        if m['time_references_consistent'] is False:
            issues.add('event_frame_clock_disagreement',impact='CONTEXTUAL',example={'row':m['event_row'],'endpoint':m['endpoint'],'delta_seconds':m['time_delta_seconds']})
    issues.rows.update(index.issues.rows)
    if counts['empty_players_only'] or counts['missing_ball_only']:issues.add('empty_frame_sets_differ',impact='CONTEXTUAL')
    elapsed=time.perf_counter()-started
    return dict(status=issues.status(),complete=complete,tracking_stream_sha256=digest.hexdigest() if complete else None,
        counts=dict(counts),empty_frame_equivalence=dict(evaluated_unique_frames=counts['unique_frames'],
        empty_player_frames=counts['empty_players'],missing_ball_xy_frames=counts['missing_ball_xy'],
        intersection_frames=counts['both_empty'],empty_player_only=counts['empty_players_only'],missing_ball_only=counts['missing_ball_only'],
        identical=not(counts['empty_players_only'] or counts['missing_ball_only']) if complete else None),
        event_associations=matches,event_match_counts=dict(Counter(m['match_status'] for m in anchors)),
        observed_time_differences=time_differences,observed_spatial_differences=spatial_differences,
        observed_spatial_differences_by_type=spatial_by_type,
        event_phase_counts=dict(Counter(m['phase_status'] for m in anchors)),cohorts=cohorts,
        by_period=[dict(period=p,**c) for p,c in by_period.items()],by_phase=phase_rows,timeline=sorted(timeline,key=lambda r:(r['period'],r['bin_start_seconds'])),
        by_team_period=[dict(period=p,team_id=t,**c,team_xy_fraction=fraction(c['frames_with_team_xy'],c['unique_tracking_frames']),
            phase_fraction=fraction(c['unique_phase_frames'],c['unique_tracking_frames'])) for (p,t),c in team_period.items()],
        transition_scenarios=scenarios,transition_coverage_distribution={'evaluated':len(values),'values':values,
            'min':min(values) if values else None,'median':statistics.median(values) if values else None,'max':max(values) if values else None},
        phase_intervals=index.segment_summary(metadata),issues=issues.result(),
        performance={'analysis_seconds':elapsed,'memory_before':memory_before,'memory_after':peak_memory()})
