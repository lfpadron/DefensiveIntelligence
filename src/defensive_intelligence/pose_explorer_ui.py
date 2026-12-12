"""Conditional Body Pose views backed exclusively by a verified local compressed cache."""
from .navigation_labels import format_navigation, section_label
from dataclasses import asdict
import json
import time
import streamlit as streamlit

from .catalog import local_path
from .pose_exports import export_pose
from .pose_graphics import CAMERAS, PoseView, collective_svg, skeleton_figure, visible_players
from .pose_replay_engine import open_pose, shared_position, map_shared
from .pose_worker import launch
from .replay_playback import Playback
from .ui_state import persistent_streamlit as st


def _job_status(folder):
    status=json.loads((folder/'status.json').read_text(encoding='utf-8'))
    st.caption(f"Cache job: {status['state']} · {status.get('frames',0):,} frames · {status.get('joints',0):,} joints · heartbeat {max(0,time.time()-status['heartbeat']):.0f}s ago")
    if status.get('error'): st.error(status['error'])
    if status['state'] in ('queued','building'):
        if time.time()-status['heartbeat']>60:
            st.warning('No recent heartbeat. The job may have stopped; retry safely after checking its log. Incomplete caches are never opened.')
        if st.button('Cancel cache preparation',key='cancel_pose_job'):
            (folder/'cancel').touch();st.info('Cancellation requested; the original is preserved.')
    elif status['state']=='complete': st.success('Cache complete. Open prepared Body Pose to explore it.')


def render_pose_explorer(mid,manifest,tree,root):
    st.subheader(section_label('F2.2'))
    from .tactical_ui import explorer_toolbar
    explorer_toolbar(mid)
    st.caption('Local SkillCorner Body Pose · 25 Hz original frames · independent XY and 3D joints · Eligibility: Unverified')
    view_name=streamlit.segmented_control('Pose view',['Individual 3D','Collective','Motion sequence'],
        format_func=lambda v: format_navigation('Pose view', v),
        default=None if f'pose_view_{mid}' in streamlit.session_state else 'Individual 3D',key=f'pose_view_{mid}',persist_state='session',width='stretch') or 'Individual 3D'
    st.caption('Player skeleton (3D) shows one player: choose Individual player below, drag to rotate, and scroll to zoom.')
    full_path=local_path(mid,'pose',manifest,root)
    scope_key=f'pose_source_{mid}'
    default_scope=None if scope_key in streamlit.session_state else (1 if full_path is not None and full_path.is_file() else 0)
    scope=streamlit.selectbox('Body Pose source',['sample','full'],index=default_scope,
                             key=scope_key,persist_state='session')
    for (saved_mid,saved_scope),saved_model in st.session_state.get('_pose_replays',{}).items():
        if saved_mid!=mid or saved_scope!=scope:saved_model['playback'].playing=False
    kind='pose_sample' if scope=='sample' else 'pose'
    path=local_path(mid,kind,manifest,root)
    ready=path is not None and path.is_file()
    meta=local_path(mid,'match',manifest,root)
    ready=ready and meta is not None and meta.is_file()
    with st.container(horizontal=True):
        if st.button('Prepare local pose cache',disabled=not ready):
            try:
                st.session_state.setdefault('_pose_jobs',{})[(mid,scope)]=launch(mid,scope,manifest,tree,root)
            except (OSError,ValueError) as exc: st.error(f'Cache job could not start: {exc}')
        if st.button('Open prepared Body Pose',disabled=not ready,type='primary'):
            try:
                replay=st.session_state.get('_replays',{}).get(mid,{})
                with st.spinner('Verifying local sources and cache...'):
                    engine=open_pose(mid,scope,manifest,tree,root,xy_engine=replay.get('engine'))
                st.session_state.setdefault('_pose_replays',{})[(mid,scope)]=dict(engine=engine,
                    playback=Playback(nominal_rate=25),position=0,signature=None,exports=None,camera_revision=0)
            except (OSError,ValueError,KeyError) as exc: st.error(f'Body Pose unavailable: {exc}. Prepare its local cache if needed.')
    if not ready: st.info('Local metadata and this Body Pose source are required. This explorer never downloads data.')
    job=st.session_state.get('_pose_jobs',{}).get((mid,scope))
    if job is not None: streamlit.fragment(run_every=1)(_job_status)(job)
    model=st.session_state.get('_pose_replays',{}).get((mid,scope))
    if model is None:
        st.info('Open prepared Body Pose to show the player skeleton and Key moments (5 seconds before and after). Prepare the cache first only if it is missing.')
        return
    try:
        model['engine'].unchanged();_controls(model,root,view_name)
    except (OSError,ValueError,KeyError) as exc:
        model['playback'].playing=False;st.error(f'Body Pose selection unavailable: {exc}')


def _controls(model,root,view_name):
    engine=model['engine'];periods=engine.index.periods()
    if not periods: st.info('No original frames in this cache.');return
    from .moment_picker import render_moment_picker
    render_moment_picker(model)
    from .episode_ui import consume_episode
    episode_rows=consume_episode(model)
    shared=st.session_state.get('_shared_replay',{}).get(engine.index.mid,{}).get('XY')
    if episode_rows is None and shared and shared['source']=='XY':
        st.caption(f"Shared XY position: period {shared['period']} · clock {shared['clock_us']} µs. Original frame identifiers are separate.")
        if st.button('Use shared XY time'):
            target=map_shared(engine.index,shared)
            if target is None: st.warning('No unique exact pose clock in this period. Select a pose interval independently.')
            else:
                model['handoff']=target;model['signature']=None;model['playback'].playing=False
    # A handoff is explicit and remains a one-frame interval until cleared.
    target=model.get('handoff')
    if episode_rows is not None:
        rows=episode_rows
    elif target:
        st.info('Using the exact shared time. Clear it to choose another interval.')
        if st.button('Clear shared time'): model.pop('handoff');st.rerun()
        rows=[target]
    else:
        period=st.selectbox('Pose period',sorted([p['period'] for p in periods],key=lambda p:(p=='unassigned',p)),key=engine.scope)
        bounds=next(p for p in periods if p['period']==period)
        mode=st.selectbox('Pose sequence',['Time window','Phase','Frame interval'],key=engine.scope)
        if mode=='Time window':
            if period=='unassigned' or bounds['first_us'] is None:
                st.info('Select a frame interval for unassigned periods or missing clocks.');return
            lo,hi=bounds['first_us']/1e6,bounds['last_us']/1e6+.04
            window=st.slider('Pose time window (seconds, end exclusive)',min_value=lo,max_value=hi,
                value=(lo,min(lo+5,hi)),step=.04,key=engine.scope+period)
            rows=engine.index.times(period,*window)
        elif mode=='Phase':
            phases={p['phase_key']:p for p in engine.context.phases if str(p['period'])==period and p['interval_valid']
                and 2*bounds['last_frame']>=5*p['frame_start'] and 2*bounds['first_frame']<5*p['frame_end']}
            if not phases: st.info('No phases overlap this local pose source.');return
            key=st.selectbox('Pose phase',list(phases),format_func=lambda k:f"{phases[k]['index']} · {phases[k]['defensive_phase']}",key=engine.scope)
            rows=engine.index.phase(phases[key])
        else:
            lo,hi=bounds['first_frame'],bounds['last_frame']
            if lo is None: rows=engine.index.query('period=?',(period,))
            else:
                first=st.number_input('First pose frame',min_value=lo,max_value=hi,value=lo,step=1,key=engine.scope+period)
                last=st.number_input('Last pose frame (exclusive)',min_value=lo,max_value=hi+1,value=min(lo+125,hi+1),step=1,key=engine.scope+period)
                rows=engine.index.frames(period,first,last)
    signature=(model['episode_metadata']['token'] if model.get('episode_metadata') else None,tuple(r['ordinal'] for r in rows))
    selection_changed=signature!=model['signature']
    if selection_changed:
        model.update(signature=signature,position=0,exports=None);model['playback'].playing=False
        if view_name=='Individual 3D' and episode_rows is None:
            model['position']=next((i for i,r in enumerate(rows) if r.get('joints',0)>0),0)
            if model['position']:st.caption('Opened the first frame with joint data inside this interval.')
    from .readiness_navigation import apply_cursor
    apply_cursor(model, rows)
    if not rows:
        st.info('No original pose frames in this interval. The sample covers only a short interval; choose full and open its prepared cache to inspect other moments.')
        return
    teams={t.get('id'):t.get('name',str(t.get('id'))) for t in engine.teams}
    selected_teams=st.multiselect('Pose teams',list(teams),format_func=teams.get)
    labels={pid:f"{p.get('short_name') or p.get('last_name','Player')} · #{p.get('number','?')} · {pid}" for pid,p in engine.players.items() if pid is not None and (not selected_teams or p.get('team_id') in selected_teams)}
    selected_players=st.multiselect('Pose players',list(labels),format_func=labels.get)
    options=selected_players or list(labels)
    current=engine.state(rows[model['position']])
    available_ids=[p['player_id'] for p in current['players'] if p['available_joints'] and p['player_id'] in options]
    available=next(iter(available_ids),None)
    player_id=None
    if view_name!='Collective' and options:
        player_key=f'pose_individual_{engine.index.mid}_{engine.scope}'
        previous=st.session_state.get(player_key)
        if previous not in options or (selection_changed and previous not in available_ids and available is not None):
            st.session_state[player_key]=available if available is not None else options[0]
        player_id=streamlit.selectbox('Individual player',options,format_func=lambda pid:labels[pid],key=player_key,persist_state='session')
        if selection_changed and previous is not None and previous!=player_id:
            st.caption('Selected a player with joint data at this interval start. You can choose another player.')
    with st.expander(section_label('F2.2.4'),expanded=False):
        values={}
        for key,label,default in [('labels','Player labels',True),('joints','Joint markers',True),('skeleton','Skeleton segments',True),
            ('xy_overlay','Verified XY overlay',False),('ball','Body Pose ball',True),('rotate','Rotate pose view 180 degrees',False),
            ('quality','Colour provider error',False),('center','Centre 3D view',True),('joint_labels','Joint labels',False)]:
            values[key]=st.checkbox(label,value=default)
        threshold=st.number_input('Provider error review threshold (cm)',min_value=0.0,max_value=1000.0,value=20.0,step=5.0)
        camera=st.selectbox('3D camera',list(CAMERAS))
        zoom=st.slider('Collective pitch zoom',min_value=1.0,max_value=15.0,value=1.0,step=.5,
                       help='Zoom around the first selected player, or the visible group centre. Source coordinates are unchanged.')
        if st.button('Reset 3D camera'): model['camera_revision']+=1
    config=PoseView(**values,teams=tuple(selected_teams),players=tuple(selected_players),error_threshold_cm=threshold,
                    camera=camera,camera_revision=model['camera_revision'],pitch_zoom=zoom)
    model['configuration']=asdict(config)
    speed=st.selectbox('Pose playback speed',[.25,.5,1.0,2.0,4.0],index=2)
    step=st.number_input('Pose step (seconds at nominal 25 Hz)',min_value=.04,max_value=60.0,value=1.0,step=.04)
    postures=st.slider('Postures in motion overlay',min_value=2,max_value=25,value=8) if view_name=='Motion sequence' else 1
    playback=model['playback']
    if playback.playing and speed!=playback.speed: playback.start(time.perf_counter(),model['position'],speed)
    streamlit.fragment(run_every=.2 if playback.playing else None)(_player)(model,rows,config,view_name,player_id,speed,step,postures,root)
    with st.expander(section_label('F2.2.5')):
        st.json(dict(engine.metrics,scope=engine.scope,complete_frames=engine.index.meta['records'],
            complete_joint_entries=engine.index.meta['joints'],block_reads=engine.index.reads,memory_blocks=len(engine.index.blocks),sources=engine.sources))
        st.json(engine.quality['identity'] if engine.quality else {'F1.4':'Compatible report unavailable; no analysis was rerun'})
        if engine.xy_engine: st.json({k:{a:b for a,b in v.items() if a!='report'} for k,v in engine.xy_engine.quality.items()})


def _player(model,rows,config,view_name,player_id,speed,step,postures,root):
    engine=model['engine'];playback=model['playback']
    try:
        engine.unchanged()
        if playback.playing:
            model['position']=playback.advance(time.perf_counter(),len(rows))
            if not playback.playing: st.rerun()
        with st.container(horizontal=True):
            for label,delta in [('Pose first',0),('Pose − step',-max(1,round(step*25))),('Pose −1',-1),
                ('Pose play / pause',None),('Pose +1',1),('Pose + step',max(1,round(step*25))),('Pose last',len(rows)-1)]:
                if st.button(label,disabled=delta is None and rows[0]['period']=='unassigned'):
                    if delta is None:
                        if playback.playing: playback.playing=False
                        else: playback.start(time.perf_counter(),model['position'],speed)
                    else:
                        playback.playing=False;model['position']=delta if label in ('Pose first','Pose last') else max(0,min(len(rows)-1,model['position']+delta))
                    st.rerun()
        jump_key=f"pose_jump_{engine.scope}_{rows[0]['period']}_{rows[0]['ordinal']}_{rows[-1]['ordinal']}"
        with st.form(jump_key):
            target=st.number_input('Original pose frame',min_value=0,value=max(0,rows[model['position']]['frame'] or 0),step=1,key=jump_key)
            if st.form_submit_button('Go to pose frame'):
                matches=[i for i,r in enumerate(rows) if r['frame']==target]
                if len(matches)!=1: st.warning('Frame absent or ambiguous in this interval; adjust the selection.')
                else: model['position']=matches[0];playback.playing=False;st.rerun()
        start=time.perf_counter();row=rows[model['position']];state=engine.state(row)
        st.session_state.setdefault('_shared_replay',{}).setdefault(engine.index.mid,{})['Body Pose']=shared_position(state,'Body Pose')
        st.markdown(f"**Pose period {state['period']} · frame {state['frame']} · {state['timestamp']}** · record {model['position']+1}/{len(rows)}")
        sync=state['synchronization']
        st.caption(f"XY synchronization: {sync['status']} · {sync['reason']} · nominal XY frame {sync['tracking_frame']}")
        visible=visible_players(state,config)
        if view_name=='Collective':
            st.image(collective_svg(state,config),width='stretch',alt='Original Body Pose skeletons and player positions on the match pitch')
        else:
            candidates=[p for p in visible if p['player_id']==player_id]
            chosen=candidates[0] if len(candidates)==1 else None
            from .guided_ui import player_note
            st.info(player_note(state, player_id, (engine.players.get(player_id) or {}).get('short_name')))
            if view_name=='Motion sequence':
                # The selected interval is explicit; postures are individual observations, never connected across time.
                poses=engine.motion(rows,player_id,postures)
                st.caption('Original records sampled evenly across the selected interval; opacity increases with time. No interpolation or lines between postures.')
                st.dataframe([dict(frame=p['frame'],timestamp=p['timestamp'],available_joints=p['player']['available_joints'] if p['player'] else 0) for p in poses],hide_index=True,alt='Selected original postures including unavailable observations')
            else: poses=[dict(frame=state['frame'],timestamp=state['timestamp'],player=chosen)]
            if any(p['player'] and p['player']['available_joints'] for p in poses):
                st.plotly_chart(skeleton_figure(poses,config),key='pose_3d',config={'displaylogo':False,'scrollZoom':True},
                    width='stretch',alt='Original player joints in 3D; drag to rotate and scroll to zoom')
            else: st.info('No available joints for this player and selection. No skeleton is invented or carried forward.')
            if chosen:
                st.caption(f"Player {chosen['player_id']} · {chosen['name']} · {chosen['detection']} · {chosen['available_joints']}/29 available joints · joints container: {chosen['joint_container']}")
                st.dataframe([{k:j[k] for k in ('joint','present','container','available','xyz','p90_mae_cm','error_status')} for j in chosen['joints']],hide_index=True,alt='All original joint coordinates, availability and provider error estimates')
            else: st.info('Selected player absent or ambiguous in this frame; no pose carried forward.')
        model['render_seconds']=time.perf_counter()-start
        st.caption('Orange: home / anatomical left · blue: away / anatomical right · purple: anatomical centre. Circle: detected · square: extrapolated · diamond: unknown. Yellow cross: verified independent XY reference. Ball source: Body Pose.')
        st.caption('Error colours: green ≤ threshold, pink > threshold, grey unavailable. 3D cross: above threshold; diamond: error unavailable. Provider p90 is an estimate, not measured ground truth. No high-error joints are removed.')
        st.caption('Joint XY is already in pitch coordinates. Z is relative to the player centroid, not height above grass. Camera presets use pitch axes; they do not estimate body orientation.')
        st.caption(f"Nominal data: 25 Hz · measured server updates: {playback.fps:.2f}/s · skipped records: {playback.skipped} · {'Playing' if playback.playing else 'Paused'} · render submission {model['render_seconds']*1000:.1f} ms. Browser paint rate is separate.")
        for warning in state['warnings']:
            st.warning('Frame-wide quality · '+warning if warning == 'Some players have no available joints' else warning)
        if state['context']['phases']:
            st.dataframe([{k:p.get(k) for k in ('index','period','defensive_phase','frame_start','frame_end')} for p in state['context']['phases']],hide_index=True,alt='Official phases mapped using the exact 25 to 10 Hz frame relationship')
        with st.expander(section_label('F2.2.6')):
            st.dataframe([dict(player_id=p['player_id'],detection=p['detection'],joints=p['available_joints'],container=p['joint_container'],
                xy_status=p['xy_reference']['status'],xy_distance_m=p['xy_reference']['distance_m'],flags_differ=p['xy_reference']['flag_difference']) for p in visible],
                hide_index=True,alt='Observed joint availability and verified XY product differences')
        st.caption('Sequence export contains complete original frames for this interval, including all players. Joint exports follow the current player selection.')
        if st.button('Prepare pose exports'):
            model['exports']=export_pose(engine,row,rows,config,root,player_id=player_id if view_name!='Collective' else None,
                episode=model.get('episode_metadata'))
        if model['exports']:
            folder=model['exports']
            for path in sorted(folder.iterdir()):
                if path.name=='manifest.json': continue
                st.download_button('Download '+path.name,path.read_bytes(),file_name=path.name,key='pose_export_'+path.name)
    except (OSError,ValueError,KeyError) as exc:
        playback.playing=False;st.error(f'Body Pose display unavailable: {exc}')
