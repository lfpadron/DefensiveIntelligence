"""Explicit local preparation and nonblocking Streamlit replay fragments."""
from .navigation_labels import section_label
from dataclasses import asdict
import time
import streamlit as streamlit

from .catalog import local_path
from .ui_state import persistent_streamlit as st
from .replay_engine import open_replay
from .replay_graphics import ViewConfig, render_svg
from .replay_playback import Playback
from .replay_exports import export_replay


def render_replay(mid, manifest, tree, root):
    st.subheader(section_label('F2.1'))
    from .tactical_ui import explorer_toolbar
    explorer_toolbar(mid)
    ready = all((p:=local_path(mid,k,manifest,root)) and p.is_file() for k in ('match','tracking','events','phases'))
    st.caption('Local metadata · XY tracking · events · phases. Preparation verifies source hashes and builds or reuses an external index.')
    if st.button('Open local replay',disabled=not ready,type='primary'):
        try:
            with st.spinner('Verifying local inputs and preparing indexed access...'):
                engine = open_replay(mid,manifest,tree,root)
            models = st.session_state.setdefault('_replays',{})
            models[mid] = dict(engine=engine,playback=Playback(),position=0,signature=None,exports=None)
        except (OSError,ValueError,KeyError) as exc:
            st.error(f'Replay preparation failed: {exc}')
    if not ready:
        st.info('All four inputs must already be local. Replay does not download data.')
    model = st.session_state.get('_replays',{}).get(mid)
    if model is None:
        st.info('Open local replay to see Key moments and select an official interval with 5 seconds before and after.')
        return
    engine = model['engine']
    try:
        engine.unchanged()
        _replay_controls(model,root)
    except (OSError,ValueError,KeyError) as exc:
        model['playback'].playing=False
        st.error(f'Replay unavailable: {exc}')


def _replay_controls(model, root):
    engine = model['engine']; periods = engine.index.periods()
    from .moment_picker import render_moment_picker
    render_moment_picker(model)
    from .episode_ui import consume_episode
    episode_rows=consume_episode(model)
    from .pose_replay_engine import map_shared
    shared=st.session_state.get('_shared_replay',{}).get(engine.index.mid,{}).get('Body Pose')
    if episode_rows is None and shared and shared['source']=='Body Pose':
        st.caption(f"Shared Body Pose time: period {shared['period']} · clock {shared['clock_us']} µs. Original frame IDs are separate.")
        if st.button('Use shared Body Pose time'):
            target=map_shared(engine.index,shared)
            if target is None:
                st.warning('No unique exact XY clock in this period. Keep or select an independent XY interval.')
            else:
                model['handoff']=target;model['playback'].playing=False
    if not periods:
        st.warning('No indexed records.'); return
    if episode_rows is not None:
        rows=episode_rows
        period=str(model['episode_metadata']['selection']['period']);mode='Shared episode'
    else:
        selectors=st.columns(3)
        with selectors[0]:
            period = st.selectbox('Replay period',sorted([p['period'] for p in periods],key=lambda p:(p=='unassigned',p)))
        bounds = next(p for p in periods if p['period']==period)
        with selectors[1]:
            mode = st.selectbox('Replay sequence',['Time window','Phase','Frame interval'])
        phases = {p['phase_key']:p for p in engine.context.phases if str(p['period'])==period and p['interval_valid']}
        if mode=='Phase':
            if not phases: st.info('No valid phases in this period.'); return
            with selectors[2]:
                key = st.selectbox('Replay phase',list(phases),format_func=lambda k:f"{phases[k]['index']} · {phases[k]['defensive_phase']} · [{phases[k]['frame_start']}, {phases[k]['frame_end']})")
            rows = engine.index.phase(phases[key])
        elif mode=='Time window':
            if period=='unassigned' or bounds['first_us'] is None:
                st.info('Use a frame interval for unassigned period or missing clocks.'); return
            lo,hi=bounds['first_us']/1e6,bounds['last_us']/1e6+.1
            window=st.slider('Replay time window (seconds, end exclusive)',min_value=lo,max_value=hi,
                             value=(lo,min(lo+15,hi)),step=.1,key='window_'+period)
            rows=engine.index.times(period,*window)
        else:
            lo,hi=bounds['first_frame'],bounds['last_frame']
            if lo is None:
                rows=engine.index.query('period=?',(period,))
            else:
                first=st.number_input('First frame (inclusive)',min_value=lo,max_value=hi,value=lo,step=1,key='first_'+period)
                last=st.number_input('Last frame (exclusive)',min_value=lo,max_value=hi+1,value=min(lo+150,hi+1),step=1,key='last_'+period)
                rows=engine.index.frames(period,first,last)
    signature=(period,mode,tuple(r['ordinal'] for r in rows),model['episode_metadata']['token'] if model.get('episode_metadata') else None)
    if episode_rows is None and model.get('handoff'):
        st.info('Using exact Body Pose time. Clear it to use the selected XY interval.')
        if st.button('Clear shared Body Pose time'): model.pop('handoff');st.rerun()
        rows=[model['handoff']]
        signature=('handoff',rows[0]['ordinal'])
    if signature!=model['signature']:
        model.update(signature=signature,position=0,exports=None)
        model['playback'].playing=False
    from .readiness_navigation import apply_cursor
    apply_cursor(model, rows)
    if not rows: st.info('No original records in this interval.'); return
    with st.expander(section_label('F2.1.1'),expanded=False):
        labels = {pid:f"{p.get('short_name') or p.get('last_name','Player')} · #{p.get('number','?')} · {pid}" for pid,p in engine.players.items() if pid is not None}
        selected = st.multiselect('Selected players',list(labels),format_func=labels.get)
        choices={}
        for field,label,default in [('identifiers','Player identifiers',False),('names','Player names',False),('numbers','Shirt numbers',True),
            ('extrapolated','Show extrapolated players',True),('player_trails','Player trails',False),('ball_trail','Ball trail',False),
            ('selection','Selected player highlight',True),('possession','Possession information',True),('phase','Phase information',True),
            ('events','Associated events',True),('quality','Quality indicators',True),('rotate','Rotate view 180 degrees',False)]:
            choices[field]=st.checkbox(label,value=default)
        seconds=st.slider('Trail window (seconds)',min_value=.1,max_value=10.0,value=2.0,step=.1)
    config=ViewConfig(**choices,selected=tuple(selected),trail_seconds=seconds)
    model['configuration']=asdict(config)
    speed_controls=st.columns(2)
    with speed_controls[0]: speed=st.selectbox('Playback speed',[.25,.5,1.0,2.0,4.0],index=2)
    with speed_controls[1]: step=st.number_input('Step interval (seconds at nominal 10 Hz)',min_value=.1,max_value=60.0,value=1.0,step=.1)
    if model['playback'].playing and speed!=model['playback'].speed:
        model['playback'].start(time.perf_counter(),model['position'],speed)
    streamlit.fragment(run_every=.2 if model['playback'].playing else None)(_player)(model,rows,config,speed,step,root)
    with st.expander(section_label('F2.1.3')):
        st.json(dict(engine.metrics, indexed_records=engine.index.meta['records'], random_record_reads=engine.index.reads,
                     cached_records=len(engine.cache), sequence_records=len(rows), sources=engine.sources))
        st.json({k:{a:b for a,b in v.items() if a!='report'} for k,v in engine.quality.items()})
        if len(engine.quality)<2: st.warning('One or more compatible F1.2/F1.3 reports unavailable; no automatic analysis was run.')


def _player(model, rows, config, speed, step, root):
    engine=model['engine']; playback=model['playback']
    try:
        engine.unchanged()
        if playback.playing:
            model['position']=playback.advance(time.perf_counter(),len(rows))
            if not playback.playing: st.rerun()
        cols=st.columns(7)
        actions=[('First frame',0),('Back step',-max(1,round(step*10))),('Previous frame',-1),
                 ('Play / Pause',None),('Next frame',1),('Forward step',max(1,round(step*10))),('Last frame',len(rows)-1)]
        for col,(label,delta) in zip(cols,actions):
            display={'First frame':'First','Back step':'− step','Previous frame':'−1','Next frame':'+1','Forward step':'+ step','Last frame':'Last'}.get(label,label)
            if col.button(display,help=label,disabled=label=='Play / Pause' and rows[0]['period']=='unassigned'):
                if delta is None:
                    if playback.playing: playback.playing=False
                    else: playback.start(time.perf_counter(),model['position'],speed)
                    st.rerun()
                else:
                    playback.playing=False
                    model['position']=delta if label in ('First frame','Last frame') else max(0,min(len(rows)-1,model['position']+delta))
                    st.rerun()
        # Form prevents each typed digit from triggering navigation.
        with st.form('goto_'+engine.index.mid):
            position=st.number_input('Sequence record (original order, zero based)',min_value=0,max_value=len(rows)-1,value=model['position'],step=1,
                                     key='goto_'+engine.index.mid+'_'+str(rows[0]['ordinal'])+'_'+str(rows[-1]['ordinal']))
            if st.form_submit_button('Go to record'):
                model['position']=position; playback.playing=False
                st.rerun()
        with st.expander(section_label('F2.1.2')):
            with st.form('frame_jump_'+engine.index.mid):
                frame=st.number_input('Original frame number',min_value=0,value=max(0,rows[model['position']]['frame'] or 0),step=1)
                if st.form_submit_button('Go to frame'):
                    positions=[i for i,r in enumerate(rows) if r['frame']==frame]
                    if len(positions)==1:
                        model['position']=positions[0];playback.playing=False;st.rerun()
                    else:
                        st.warning('Frame absent or ambiguous in this sequence; choose an original record ordinal or adjust the interval.')
        started=time.perf_counter(); row=rows[model['position']]; state=engine.state(row)
        from .pose_replay_engine import shared_position
        st.session_state.setdefault('_shared_replay',{}).setdefault(engine.index.mid,{})['XY']=shared_position(dict(state,clock_us=row['clock_us']),'XY')
        trails=engine.trails(row,config.trail_seconds) if config.player_trails or config.ball_trail else []
        svg=render_svg(state,config,trails)
        st.markdown(f"**Period {state['period']} · frame {state['frame']} · {state['timestamp']}** · record {model['position']+1}/{len(rows)}")
        st.image(svg,width='stretch')
        model['render_seconds']=time.perf_counter()-started
        st.caption('Circle: detected · dashed square: extrapolated · diamond: unknown · white: ball. Orange: home · blue: away. Original centred metres; no automatic direction changes.')
        st.caption(f"Nominal data: 10 Hz · measured server updates: {playback.fps:.2f}/s · omitted records during playback: {playback.skipped} · {'Playing' if playback.playing else 'Paused'} · render submission: {model['render_seconds']*1000:.1f} ms")
        st.caption('Playback selects existing records at nominal spacing; gaps remain visible in the original clock. Browser paint rate is separate from server update rate.')
        if config.quality:
            st.write({k:v for k,v in state['quality'].items() if k!='warnings'})
            for warning in state['quality']['warnings']: st.warning(warning)
        if config.possession:
            st.write(dict(tracking_possession=state['tracking_possession'],tracking_group_team=state['tracking_group_team'],tracking_player_team_inferred=state['tracking_player_team_inferred'],phase_possession=state['phase_possession']))
        if config.phase: st.dataframe(state['context']['phases'],hide_index=True)
        if config.events:
            st.caption('Event start/end: exact period and frame. Interior candidates lie between recorded endpoints; active-state semantics are not certified. Delivered EPV/pressure fields are not interpolated.')
            st.json(state['context']['events'],expanded=False)
        if st.button('Prepare replay exports'):
            playback.playing=False
            model['exports']=export_replay(engine,row,rows,config,root,episode=model.get('episode_metadata'))
            st.rerun()
        if model.get('exports'):
            st.caption('Prepared export snapshot: '+str(model['exports']))
            for name,mime in [('frame.svg','image/svg+xml'),('frame.csv','text/csv'),('sequence.json','application/json'),('metadata.json','application/json')]:
                st.download_button('Download '+name,(model['exports']/name).read_bytes(),file_name=name,mime=mime,key='export_'+name)
    except (OSError,ValueError,KeyError) as exc:
        playback.playing=False; st.error(f'Replay stopped: {exc}')
