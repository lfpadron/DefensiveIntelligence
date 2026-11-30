"""Incremental Body Pose QC; aggregate counters and bounded distributions only."""
from collections import Counter,defaultdict
import json
import time
import zipfile
from .contextual_contracts import Issues,integer,number,clock_seconds,ticks,fraction
from .contextual_sync import PhaseIndex
from .pose_contracts import PoseConfig,JOINTS,SEGMENTS,GROUPS,xyz,distance
from .pose_io import pose_stream
from .pose_stats import Distribution
from .pose_sync import PoseXYSync,PoseEventContext
from .tracking_quality import peak_memory


def analyze_pose(path,metadata,tracking_index,phases,events,*,member=None,config=None,progress=None,cancel=None):
    config=config or PoseConfig();started=time.perf_counter();issues=Issues(config.max_examples)
    counts=Counter();periods=defaultdict(Counter);groups=defaultdict(Counter);phase_counts=defaultdict(Counter)
    timeline=defaultdict(Counter);seen=set();players_seen=set();unknown=set();extents={};previous={}
    joint_counts=defaultdict(Counter);joint_errors={};group_errors={};phase_errors={};anatomy={};prior_segments={}
    phase_teams=defaultdict(Counter)
    metadata_players={integer(p.get('id')):p for p in metadata.get('players',[])};mid=integer(metadata.get('id'))
    if mid is None:raise ValueError('Match metadata identity required')
    # Scale all phase endpoints by five and pose queries by two: exact integer inequalities.
    scaled=[dict(p,frame_start=p['frame_start']*5 if p['frame_start'] is not None else None,
                 frame_end=p['frame_end']*5 if p['frame_end'] is not None else None) for p in phases]
    phase_index=PhaseIndex(scaled,match_id=mid)
    sync=PoseXYSync(tracking_index,metadata,config);context=PoseEventContext(events,mid)
    def distribution(scale=.1,thresholds=()):
        return Distribution(scale=scale,step=config.histogram_relative_step,bins=config.histogram_bins,thresholds=thresholds)
    def add_error(container,key,value,bucket=None):
        if key not in container:container[key]=distribution(thresholds=config.error_thresholds_cm)
        container[key].add(value,bucket)
    error_template=distribution()
    complete=False;read_bytes=0;archive_info=None
    try:
        with pose_stream(path,member=member,max_uncompressed_bytes=config.max_uncompressed_bytes) as (stream,archive_info):
            while raw:=stream.readline(config.max_line_bytes+1):
                if cancel and cancel():raise InterruptedError('Pose analysis cancelled')
                read_bytes+=len(raw)
                if read_bytes>config.max_uncompressed_bytes or len(raw)>config.max_line_bytes:
                    raise ValueError('Pose decompressed byte/line limit exceeded')
                if not raw.strip():continue
                counts['frame_records']+=1
                if counts['frame_records']>config.max_frames:raise ValueError('Pose frame limit exceeded')
                try:
                    row=json.loads(raw)
                    if not isinstance(row,dict) or not isinstance(row.get('player_data'),list) or any(not isinstance(p,dict) for p in row['player_data']):
                        raise ValueError('Invalid frame/player structure')
                except (ValueError,UnicodeError,RecursionError):
                    counts['malformed_frames']+=1;issues.add('malformed_pose_frame',status='FAIL',impact='INTEGRITY');continue
                counts['valid_frames']+=1
                fid,period=integer(row.get('frame')),integer(row.get('period'))
                if 'match_id' in row and integer(row['match_id'])!=mid:
                    issues.add('pose_match_identity_mismatch',status='FAIL',impact='INTEGRITY');continue
                if fid is None or fid<0:
                    counts['invalid_frame_identity']+=1;issues.add('invalid_pose_frame_identity');continue
                key=(period,fid)
                if key in seen:
                    counts['duplicate_frames']+=1;issues.add('duplicate_pose_frame',example={'period':period,'frame':fid})
                    context.consume(row,{},dict(time_checked=False,tracking_xy_ids=set()),())
                    continue
                seen.add(key);counts['unique_frames']+=1
                period_key=period if period in (1,2,3,4,5) else 'unassigned'
                pc=periods[period_key];pc['frames']+=1
                if period_key=='unassigned':counts['frames_without_period']+=1
                seconds=clock_seconds(row.get('timestamp'))
                if seconds is None:pc['frames_without_timestamp']+=1
                state=extents.setdefault(period_key,{'first_frame':fid,'last_frame':fid,'first_seconds':seconds,'last_seconds':seconds})
                state['first_frame']=min(state['first_frame'],fid);state['last_frame']=max(state['last_frame'],fid)
                if seconds is not None:
                    state['first_seconds']=seconds if state['first_seconds'] is None else min(seconds,state['first_seconds'])
                    state['last_seconds']=seconds if state['last_seconds'] is None else max(seconds,state['last_seconds'])
                last=previous.get(period_key)
                if last:
                    delta=fid-last[0]
                    if delta<0:pc['out_of_order_frames']+=1;issues.add('out_of_order_pose_frame',example=key)
                    elif delta>1 and period_key!='unassigned':pc['grid_gap_slots']+=delta-1;pc['discontinuities']+=1
                    if seconds is not None and last[1] is not None:
                        dt=ticks(seconds)-ticks(last[1])
                        if dt<=0:pc['nonincreasing_clocks']+=1
                        if period_key!='unassigned' and dt!=delta*40000:pc['frame_clock_step_disagreements']+=1
                previous[period_key]=(fid,seconds)
                if len(row['player_data'])>config.max_players_per_frame:raise ValueError('Players-per-frame limit exceeded')
                frame_counts=Counter(frames=1,empty_players=int(not row['player_data']))
                identities=Counter(integer(p.get('player_id')) for p in row['player_data'])
                duplicates={p for p,n in identities.items() if p is not None and n>1}
                if duplicates:counts['duplicate_player_ids']+=len(duplicates);issues.add('duplicate_player_id_in_pose_frame',example=key)
                counts['player_records']+=len(row['player_data'])
                counts['joint_entries_raw']+=sum(len(p['joints']) for p in row['player_data'] if isinstance(p.get('joints'),dict))
                phase_keys=phase_index.at(period,fid*2)
                phase_key=phase_keys[0] if len(phase_keys)==1 else None
                frame_counts['phase_unique_frames' if phase_key is not None else 'phase_ambiguous_frames' if phase_keys else 'phase_absent_frames']+=1
                available={};has_frame_joints=False
                for player in row['player_data']:
                    pid=integer(player.get('player_id'))
                    if pid is None:counts['missing_player_id']+=1;issues.add('missing_pose_player_id');continue
                    if pid in duplicates:continue
                    players_seen.add(pid)
                    if len(players_seen)>config.max_players:raise ValueError('Unique player limit exceeded')
                    if pid not in metadata_players:unknown.add(pid)
                    group_key=(pid,period_key);gc=groups[group_key]
                    gc['player_observations']+=1;frame_counts['player_observations']+=1
                    tc=phase_teams[(phase_key,metadata_players.get(pid,{}).get('team_id'))] if phase_key is not None else Counter()
                    tc['player_observations']+=1
                    flag=player.get('is_detected');label='detected' if flag is True else 'extrapolated' if flag is False else 'detection_unknown'
                    gc[label]+=1;frame_counts[label]+=1;tc[label]+=1
                    joints=player.get('joints');has_joints=isinstance(joints,dict) and bool(joints)
                    for c in (gc,frame_counts,tc):
                        c['with_joints' if has_joints else 'without_joints']+=1
                        c[label+'_with_joints' if has_joints else label+'_without_joints']+=1
                    if joints is not None and not isinstance(joints,dict):issues.add('invalid_joints_container',example={'frame':fid,'player':pid})
                    if has_joints and flag is not True:issues.add('joints_without_detected_flag',impact='CONTEXTUAL',example={'frame':fid,'player':pid})
                    points={}
                    if has_joints:
                        has_frame_joints=True
                        for name,joint in joints.items():
                            if name not in JOINTS:counts['unknown_joint_entries']+=1;issues.add('unknown_joint_name',status='NOT_EVALUATED',example=name);continue
                            jk=(pid,period_key,name)
                            counters=(joint_counts[jk],)
                            point=xyz(joint)
                            for c in counters:
                                c['present']+=1;c['present_detected']+=flag is True
                                if point is not None:c['xyz_valid']+=1;c['xyz_valid_detected']+=flag is True
                                elif not isinstance(joint,dict) or joint.get('xyz') is None:c['xyz_absent']+=1
                                else:c['xyz_invalid']+=1
                            counts['known_joint_observations']+=1;frame_counts['joint_observations']+=1
                            if point is not None:points[name]=point;frame_counts['valid_joint_xyz']+=1
                            raw_error=joint.get('p90_mae_cm') if isinstance(joint,dict) else None
                            error=number(raw_error)
                            for c in counters:
                                if raw_error is None:c['error_absent']+=1
                                elif error is None or error<0:c['error_invalid']+=1
                            if error is not None and error>=0:
                                bucket=error_template.bucket(error)
                                add_error(joint_errors,jk,error,bucket)
                                if phase_key is not None:add_error(phase_errors,phase_key,error,bucket)
                    availability={'joints':bool(points)}
                    for group_name,names in GROUPS.items():
                        good=all(name in points for name in names);availability[group_name]=good
                        gc[group_name+'_available_observations']+=good;frame_counts[group_name+'_available_observations']+=good
                        tc[group_name+'_available_observations']+=good
                    available[pid]=availability
                    for segment,(a,b) in SEGMENTS.items():
                        if a not in points or b not in points:continue
                        length=distance(points[a],points[b])
                        if length is None:issues.add('nonfinite_anatomical_distance');continue
                        ak=(pid,period_key,segment)
                        if ak not in anatomy:anatomy[ak]={'length':distribution(.001),'change':distribution(.001),'review_candidates':0,'zero_length':0}
                        item=anatomy[ak];item['length'].add(length);item['zero_length']+=length==0
                        prev=prior_segments.get(ak)
                        if prev and fid==prev[0]+1 and seconds is not None and prev[1] is not None and ticks(seconds)-ticks(prev[1])==40000:
                            change=abs(length-prev[2]);item['change'].add(change)
                            if change>config.segment_change_review_m:
                                item['review_candidates']+=1
                                issues.add('segment_length_change_candidate',impact='CONTEXTUAL',example={'frame':fid,'player':pid,'segment':segment,'change_m':change})
                        prior_segments[ak]=(fid,seconds,length)
                frame_counts['frames_without_joints']=int(not has_frame_joints)
                counts.update(frame_counts);pc.update({k:v for k,v in frame_counts.items() if k!='frames'})
                if phase_key is not None:phase_counts[phase_key].update(frame_counts)
                if seconds is not None and period_key!='unassigned':
                    bk=(period_key,int(seconds//config.bin_seconds))
                    if bk not in timeline and len(timeline)>=config.max_bins:raise ValueError('Timeline bin limit exceeded')
                    timeline[bk].update(frame_counts)
                joined=sync.consume(row);context.consume(row,available,joined,phase_keys)
                if progress and counts['frame_records']%250==0:
                    progress('analyze_pose',read_bytes,archive_info['uncompressed_bytes'] if archive_info else None)
            complete=True
    except (OSError,ValueError,EOFError,zipfile.BadZipFile) as exc:
        if isinstance(exc,InterruptedError):raise
        issues.add('pose_stream_failure',status='FAIL',impact='INTEGRITY',example=f'{type(exc).__name__}: {exc}')
    if unknown:issues.add('unknown_pose_player_ids',count=len(unknown),example=sorted(unknown)[:config.max_examples])
    issues.rows.update(phase_index.issues.rows)
    # Merge sufficient statistics once; do not update redundant histograms for
    # every joint observation in the hot streaming loop.
    for (pid,period,name),stats in list(joint_errors.items()):
        overall=(None,'all',name);group_key=(pid,period)
        if overall not in joint_errors:joint_errors[overall]=distribution(thresholds=config.error_thresholds_cm)
        if group_key not in group_errors:group_errors[group_key]=distribution(thresholds=config.error_thresholds_cm)
        joint_errors[overall].merge(stats);group_errors[group_key].merge(stats)
    for (pid,period,name),counter in list(joint_counts.items()):joint_counts[(None,'all',name)].update(counter)
    global_observations=Counter()
    for c in groups.values():global_observations.update(c)
    joint_rows=[]
    for pid,period in [(None,'all'),*groups]:
        base=global_observations if pid is None else groups[(pid,period)]
        for name in JOINTS:
            key=(pid,period,name);c=joint_counts[key];error=joint_errors.get(key)
            joint_rows.append(dict(scope='overall' if pid is None else 'player_period',player_id=pid,period=period,
                team_id=metadata_players.get(pid,{}).get('team_id'),joint=name,**c,
                expected_detected_observations=base['detected'],detected_without_container=base['detected_without_joints'],
                detected_missing_joint=base['detected_with_joints']-c['present_detected'],
                valid_detected_fraction=fraction(c['xyz_valid_detected'],base['detected']),
                error_cm=error.result() if error else distribution(thresholds=config.error_thresholds_cm).result()))
    player_rows=[]
    for row in joint_rows:
        if row['scope']!='overall':continue
        for field,rule in [('xyz_invalid','invalid_joint_coordinates'),('error_invalid','invalid_joint_error_estimate')]:
            if row.get(field):issues.add(rule,count=row[field],example=row['joint'])
    for (pid,period),c in groups.items():
        player_rows.append(dict(player_id=pid,period=period,team_id=metadata_players.get(pid,{}).get('team_id'),**c,
            detected_pose_fraction=fraction(c['detected_with_joints'],c['detected']),
            all_observation_pose_fraction=fraction(c['with_joints'],c['player_observations']),
            error_cm=group_errors[(pid,period)].result() if (pid,period) in group_errors else None))
    period_rows=[]
    for period,c in periods.items():
        state=extents[period];duration=(state['last_seconds']-state['first_seconds']) if state['last_seconds'] is not None and state['first_seconds'] is not None else None
        period_rows.append(dict(period=period,**c,**state,observed_duration_seconds=duration,
            effective_hz=(c['frames']-1)/duration if duration and period!='unassigned' else None))
    phase_rows=[]
    for p in phases:
        c=phase_counts[p['phase_key']];state=extents.get(p['period']);a,b=p['frame_start'],p['frame_end']
        whole=(b*5+1)//2-(a*5+1)//2 if a is not None and b is not None and b>=a else None
        expected=max(0,min((b*5+1)//2,state['last_frame']+1)-max((a*5+1)//2,state['first_frame'])) if whole is not None and state else 0
        phase_rows.append(dict(phase_key=p['phase_key'],index=p['index'],period=p['period'],offensive_phase=p['offensive_phase'],
            defensive_phase=p['defensive_phase'],team_in_possession_id=p['team_in_possession_id'],team_out_of_possession_id=p['team_out_of_possession_id'],
            expected_whole_phase_pose_slots=whole,expected_slots_within_file_extent=expected,**c,
            observed_pose_frame_fraction=fraction(c['frames'],expected),detected_joint_container_fraction=fraction(c['detected_with_joints'],c['detected']),
            error_cm=phase_errors[p['phase_key']].result() if p['phase_key'] in phase_errors else None))
    anatomical_rows=[dict(player_id=pid,period=period,team_id=metadata_players.get(pid,{}).get('team_id'),segment=segment,
        length_m=values['length'].result(),consecutive_length_change_m=values['change'].result(),
        review_candidates=values['review_candidates'],zero_length_candidates=values['zero_length'],
        review_threshold_m=config.segment_change_review_m,left_right_semantic_validation='NOT_EVALUATED')
        for (pid,period,segment),values in anatomy.items()]
    cohorts,event_rows=context.result(extents)
    if not complete:
        for r in event_rows:r.update(pose_status='NOT_EVALUATED',simultaneous_pose_tracking=False)
        cohorts=[]
    return dict(status=issues.status(),complete=complete,count_exact=complete,counts=dict(counts),
        unique_players=len(players_seen),player_ids=sorted(players_seen),unknown_player_ids=sorted(unknown),
        archive=archive_info,crc_status='PASS' if complete else 'NOT_VERIFIED',uncompressed_bytes_read=read_bytes,
        by_joint=[r for r in joint_rows if r['scope']=='overall'],joint_coverage=joint_rows,
        by_player=player_rows,by_period=period_rows,by_phase=phase_rows,
        by_team_phase=[dict(phase_key=k,team_id=t,**c,detected_pose_fraction=fraction(c['detected_with_joints'],c['detected'])) for (k,t),c in phase_teams.items()],
        timeline=[dict(period=p,bin_start_seconds=b*config.bin_seconds,bin_seconds=config.bin_seconds,**c,
            detected_pose_fraction=fraction(c['detected_with_joints'],c['detected'])) for (p,b),c in sorted(timeline.items())],
        anatomy=anatomical_rows,sync=sync.result(counts['duplicate_frames']),contextual_coverage=cohorts,event_associations=event_rows,
        issues=issues.result(),performance={'processing_seconds':time.perf_counter()-started,'process_peak':peak_memory()})
