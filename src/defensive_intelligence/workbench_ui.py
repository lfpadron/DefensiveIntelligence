"""One active perspective and one shared fragment for action, clock and evidence."""
from .navigation_labels import format_navigation, section_label
from dataclasses import replace
import json
import time
import streamlit as st
from .workbench_state import PERSPECTIVES,apply_graph_selection
from .workbench_navigation import VIEW,open_pending,return_origin,open_engine
from .workbench_graphics import action_figure,contextual_metrics,integrated_figure,metric_options
from .intelligence_memory import memory_snapshot
from .intelligence_contracts import ENGINES,COMPATIBLE,PARTIAL
from .guided_ui import candidate_labels, candidate_note, player_note
from .evidence_ui import show_context, show_listing, show_loaded


def render_workbench(mid,manifest,tree,root):
    st.subheader(section_label('F3.5B'))
    pending=st.session_state.get('_workbench_pending',{}).get(mid)
    model=st.session_state.get('_workbenches',{}).get(mid)
    with st.sidebar:
        open_clicked=st.button('Open selected Workbench episode',key='wb_open')
    if pending or open_clicked:
        t=time.perf_counter()
        try:
            model=open_pending(mid,manifest,tree,root)
            model['measurements'].append(dict(stage='Open Workbench',seconds=time.perf_counter()-t,**memory_snapshot()))
        except (OSError,ValueError,KeyError) as exc:st.error(str(exc));return
    if not model:
        if st.session_state.get('_episode_selections',{}).get(mid):
            st.info('Shared episode available. Choose Open selected Workbench episode in the sidebar.')
        return
    state=model['state'];runtime=model['runtime']
    with st.sidebar:
        with st.container(horizontal=True):
            st.button('Return to origin',on_click=return_origin,args=(mid,),key='wb_return')
            if st.button('Open episode evidence',key='wb_evidence'):
                from .intelligence_navigation import request_intelligence
                request_intelligence(mid,state.selection);st.rerun()
            if st.button('Open Readiness controls',key='wb_readiness'):
                open_engine(mid,'readiness');st.rerun()
        with st.expander(section_label('SB.4')):
            scope=st.selectbox('Workbench Body Pose source',['full','sample'],key='wb_scope_'+mid,persist_state='session')
            if st.button('Open existing Pose window',key='wb_pose_open'):
                try:
                    t=time.perf_counter();runtime.open_pose(scope)
                    model['measurements'].append(dict(stage='Open existing Pose window',seconds=time.perf_counter()-t,**memory_snapshot()))
                except (OSError,ValueError,KeyError) as exc:st.error(str(exc))
            population=st.selectbox('Metric population',['outfield','full_team','detected_outfield','detected_full_team'],key='wb_population_'+mid,persist_state='session')
            request=replace(runtime.request,population=population,candidate_id=None)
            context=st.container()
            if st.button('List existing Workbench results',key='wb_inventory'):
                model['inventory']={e:runtime.resolver.inventory(e,request) for e in ENGINES}
                model['listed_context']=(request,dict(runtime.resolver.sources))
                model['listed_issues']=dict(runtime.resolver.inventory_issues)
            with context:
                show_context(runtime.shape,request,runtime.resolver.sources,bool(model.get('inventory')))
            if model.get('inventory'):
                if model.get('listed_context')!=(request,runtime.resolver.sources):
                    st.warning('Earlier listing shown. Context changed. Use List existing Workbench results to refresh preliminary decisions.')
                chosen={}
                for e in ENGINES:
                    options={r['key']:r for r in model['inventory'][e] if r['status'] in (COMPATIBLE,PARTIAL)}
                    chosen[e]=st.selectbox(e.title()+' Workbench result',[None]+list(options),format_func=lambda k,options=options:'Not selected' if k is None else k[:12]+' · '+options[k]['status'],key='wb_result_'+e+'_'+mid,persist_state='session')
                    if chosen[e]:st.json(options[chosen[e]]['identity'],expanded=False)
                    show_listing(model['inventory'][e],model.get('listed_issues',{}).get(e,[]),chosen[e],runtime.evidence.get(e,{}).get('key'))
                if st.button('Load chosen Workbench evidence',key='wb_load'):
                    t=time.perf_counter()
                    runtime.load_results(chosen,population=population,candidate=None)
                    state.result_identities={e:r['key'] for e,r in runtime.evidence.items() if r.get('key')}
                    state.quality_references={e:dict(status=r['status'],sha256=r.get('sha256')) for e,r in runtime.evidence.items()}
                    model['measurements'].append(dict(stage='Load chosen results',seconds=time.perf_counter()-t,**memory_snapshot()))
            if runtime.evidence:show_loaded(runtime.request,runtime.evidence)
            st.caption('Existing results retain their own population, player cohort, anchor, scope and configuration. Missing results never trigger calculations.')
            candidates=[c['candidate_id'] for c in runtime.evidence.get('breakdown',{}).get('projection',{}).get('candidates',[])]
            if candidates:
                ckey='wb_candidate_'+mid
                if state.candidate in candidates:st.session_state[ckey]=state.candidate
                labels,uncertain=candidate_labels(runtime.evidence['breakdown']['projection']['candidates'])
                displayed=st.selectbox('Displayed candidate',[None]+candidates,key=ckey,format_func=labels.__getitem__,on_change=lambda:setattr(state,'candidate',st.session_state[ckey]))
                st.caption(candidate_note(displayed,uncertain))
            with st.container(horizontal=True):
                for engine in ('shape','breakdown','recovery'):
                    st.button('Open '+engine.title()+' controls',key='wb_engine_'+engine,on_click=open_engine,args=(mid,engine))
    with st.container(key='wb_presentation_'+mid):
        # Real browser measurements are about two server updates/second. Avoid
        # queuing 100 ms reruns while an initial Plotly/quality tree is arriving.
        from .operational_profiles import profile
        interval=max(profile(st.session_state.get('_resource_profile')).refresh_seconds,2*model.get('last_render_seconds',0.))
        st.fragment(run_every=interval if state.playing else None,key='wb_fragment_'+mid)(_workbench_panel)(model,mid)


def choose_moment(model,key):
    ident=st.session_state[key]
    moment=next((m for m in model['runtime'].moments if m['moment_id']==ident),None)
    if moment:model['state'].choose_moment(moment)
    st.rerun()


def change_perspective(model,key):
    # Segmented controls permit deselecting the current option. Keep one active
    # perspective in that case; the next render restores its selected value.
    selected=st.session_state[key]
    if selected in PERSPECTIVES:model['state'].switch(selected)
    st.rerun()


def seek_timeline(model,key):
    # A delayed browser event from the former paused slider can arrive after
    # Play. Only the controller may own the clock while playback is active.
    state=model['state']
    if not state.playing:state.seek(round(st.session_state[key]*1e6))


def change_speed(model,key):
    state=model['state'];state.speed=st.session_state[key];state.playing=False
    st.rerun()


def graph_selected(model,key,kind):
    event=st.session_state.get(key,{})
    try:
        apply_graph_selection(model['state'],event,kind)
        model['last_graph_selection']=dict(kind=kind,event=dict(event),requested_us=model['state'].requested_us,player_id=model['state'].player_id,region=model['state'].region)
    except (ValueError,TypeError,KeyError) as exc:model['selection_error']=str(exc)
    st.rerun()


def playback_action(model,action):
    """Change playback before rendering, so a partial UI is never aborted mid-tree."""
    state=model['state'];runtime=model['runtime'];controller=model['controller']
    if action=='play':controller.start(state,time.perf_counter())
    elif action=='pause':state.playing=False
    elif action in ('previous','next'):controller.move(state,1 if action=='next' else -1,runtime.origin(state.domain))
    else:
        origin=runtime.origin(state.domain);_,hi=state.interval
        state.seek(origin if action=='start' else origin+((hi-1-origin)//state.step_us)*state.step_us)
    st.rerun()


def moment_action(model,action):
    state=model['state'];runtime=model['runtime']
    if action=='selected':
        if state.key_moment:state.choose_moment(state.key_moment)
    elif action=='bookmark':
        try:runtime.manual_moment(state)
        except ValueError as exc:model['selection_error']=str(exc)
    else:
        sign=1 if action=='next' else -1
        moments=[m for m in runtime.moments if m.get('clock_us') is not None and state.interval[0]<=m['clock_us']<=state.interval[1] and (m['clock_us']-state.requested_us)*sign>0]
        if moments:state.choose_moment(min(moments,key=lambda m:abs(m['clock_us']-state.requested_us)))
    st.rerun()


def release_references(model):
    model['state'].playing=False;model['runtime'].release()
    model['measurements'].append(dict(stage='Release',**memory_snapshot()));st.rerun()


def _workbench_panel(model,mid):
    started=time.perf_counter();state=model['state'];runtime=model['runtime'];controller=model['controller']
    ended=False
    if state.playing:
        controller.advance(state,time.perf_counter(),runtime.origin(state.domain))
        ended=not state.playing
    selection_error=model.pop('selection_error',None)
    warning=st.empty()
    if selection_error:warning.warning(selection_error)
    moments=[m for m in runtime.moments if m.get('clock_us') is not None and state.interval[0]<=m['clock_us']<=state.interval[1]]
    options={m['moment_id']:m for m in moments}
    st.caption(f"Match {mid} · period {state.period} · phase {state.selection['phase_id']} · margins {state.selection['seconds_before']:g}/{state.selection['seconds_after']:g}s · candidate {state.candidate or 'None'}")
    moment_key='wb_moment_'+mid
    if state.key_moment and state.key_moment.get('moment_id') in options:st.session_state[moment_key]=state.key_moment['moment_id']
    st.selectbox('Key moment',[None]+list(options),format_func=lambda k:'Manual source time' if k is None else f"[{options[k]['origin']}] {options[k]['kind']} · {options[k]['clock_us']/1e6:g}s · {options[k]['frame_domain']} {options[k]['frame']}"+(f" · {options[k]['indicator']}" if options[k].get('indicator') else ''),key=moment_key,on_change=choose_moment,args=(model,moment_key),persist_state='session')
    pkey='wb_perspective_'+mid
    if st.session_state.get(pkey)!=state.perspective:st.session_state[pkey]=state.perspective
    st.segmented_control('Perspective',PERSPECTIVES,key=pkey,on_change=change_perspective,args=(model,pkey),persist_state='session', format_func=lambda v: format_navigation('Perspective', v))
    labels={pid:(p.get('short_name') or p.get('last_name') or str(pid)) for pid,p in runtime.shape.xy.players.items() if pid is not None}
    with st.expander(section_label('F3.5B.6')):
        state.interaction=st.selectbox('Pitch selection mode',['Select region','Select player'],index=['Select region','Select player'].index(state.interaction),key='wb_interaction_'+mid,persist_state='session')
        player_key='wb_player_'+mid
        if state.player_id in labels:st.session_state[player_key]=state.player_id
        pid=st.selectbox('Workbench player',[None]+list(labels),format_func=lambda v:'No player selected' if v is None else f'{labels[v]} · {v}',key=player_key,on_change=lambda:setattr(state,'player_id',st.session_state[player_key]))
        if pid!=state.player_id:state.player_id=pid
        layers=['Players','Ball','Player IDs','Trails','Centroid','Convex hull','Bounding rectangle','shoulder','hip','axis','front','target','Player movement','Ball direction','Ball movement','Joint quality']
        state.layers=st.multiselect('Visual layers',layers,default=state.layers,key='wb_layers_'+mid,persist_state='session')
        preset=st.selectbox('Region preset',['Custom','Full pitch','Central third','Left half','Right half'],key='wb_region_preset_'+mid)
        if st.button('Apply region preset',key='wb_region_apply'):
            x,y=runtime.shape.xy.length/2,runtime.shape.xy.width/2
            selected={'Full pitch':None,'Central third':(-x/3,-y,x/3,y),'Left half':(-x,-y,0,y),'Right half':(0,-y,x,y)}
            if preset in selected:state.set_region(selected[preset])
        region=state.region or (-runtime.shape.xy.length/2,-runtime.shape.xy.width/2,runtime.shape.xy.length/2,runtime.shape.xy.width/2)
        if model.get('region_widget_bounds')!=region:
            for label,value in zip(('Minimum X','Minimum Y','Maximum X','Maximum Y'),region):st.session_state['wb_region_'+label+'_'+mid]=float(value)
            model['region_widget_bounds']=region
        with st.form('wb_region_form_'+mid):
            cols=st.columns(4)
            values=[c.number_input(label,key='wb_region_'+label+'_'+mid) for c,label in zip(cols,('Minimum X','Minimum Y','Maximum X','Maximum Y'))]
            if st.form_submit_button('Apply numeric region'):
                try:state.set_region(values)
                except ValueError as exc:st.error(str(exc))
        state.zoom_region=st.checkbox('Zoom to selected region',value=state.zoom_region,key='wb_zoom_'+mid,persist_state='session')
        with st.container(horizontal=True):
            if st.button('Reset zoom',key='wb_reset_zoom'):state.camera_revision+=1
            if st.button('Return to full pitch',key='wb_full_pitch'):state.set_region(None);state.camera_revision+=1
        state.camera=st.selectbox('Individual camera',['Oblique','Front (XZ)','Side (YZ)','Top (XY)'],key='wb_camera_'+mid,persist_state='session')
        sequence=st.checkbox('Show motion sequence (previous second)',key='wb_sequence_'+mid,persist_state='session')
        st.caption('Region mode: drag a rectangle. Player mode: select one marker, or draw a small box around one marker. The roster selector is always available. Region membership uses original XY anchors, including boundaries; zoom never changes metric populations.')
    snapshot=runtime.snapshot(state)
    availability=st.empty()
    if state.perspective=='Orientation View' and not runtime.readiness_at(snapshot):
        availability.info('Compatible orientation evidence is unavailable at this exact time. Open Readiness controls to choose an existing result or explicitly analyze a bounded window.')
    if state.perspective=='Individual Analysis':
        availability.info(player_note(snapshot,state.player_id,labels.get(state.player_id)))
        if snapshot and 'Some players have no available joints' in snapshot.get('warnings',[]):
            st.caption('Frame-wide quality · Some players have no available joints')
    st.plotly_chart(action_figure(runtime,state,snapshot,sequence),key='wb_action_'+mid,on_select=lambda:graph_selected(model,'wb_action_'+mid,'action'),selection_mode=('points','box'),
        config={'scrollZoom':False,'displaylogo':False},alt=state.perspective+' at the requested original clock; no interpolated observations')
    st.caption(f"Requested {state.requested_us/1e6:.3f}s · "+' · '.join(f"{d.upper()}: {r['status']} / frame {r['frame']} / effective {r['effective_us']/1e6 if r['effective_us'] is not None else 'unavailable'}" for d,r in state.source_references.items()))
    if state.perspective=='Orientation View':st.caption('Shoulder: gold · hip: purple · axial: dashed bidirectional line · estimated front: white endpoint · movement: pink arrow · ball target: mint line · ball displacement: white arrow. No gaze or visual-field estimate.')
    if state.region:st.caption('Active region (source metres): '+str(state.region))
    with st.container(horizontal=True):
        for label,action in [('Start','start'),('Previous frame','previous'),('Play','play'),('Pause','pause'),('Next frame','next'),('End','end')]:
            st.button(label,key='wb_'+action,disabled=(action=='play' and state.playing),on_click=playback_action,args=(model,action))
        state.speed=st.selectbox('Playback speed',[.25,.5,1.,2.,4.],index=[.25,.5,1.,2.,4.].index(state.speed),key='wb_speed_'+mid,persist_state='session',on_change=change_speed,args=(model,'wb_speed_'+mid))
    # Automatic updates must not be interpreted as a user seek. A separate
    # disabled widget has no callback while the shared controller owns the clock.
    slider_key=('wb_live_time_' if state.playing else 'wb_time_')+mid
    st.session_state[slider_key]=state.requested_us/1e6
    st.slider('Shared timeline (seconds)',state.interval[0]/1e6,state.interval[1]/1e6,step=.02,key=slider_key,disabled=state.playing,
        on_change=None if state.playing else seek_timeline,args=(model,slider_key),help='Pause to seek. Each product must supply an exact original observation.')
    with st.container(horizontal=True):
        for label,key,action in [('Previous key moment','wb_moment_-1','previous'),('Next key moment','wb_moment_1','next'),('Go to selected key moment','wb_go_moment','selected'),('Bookmark original frame','wb_manual','bookmark')]:
            st.button(label,key=key,on_click=moment_action,args=(model,action))
    st.caption(f"{'Playing' if state.playing else 'Paused'} · source step {state.step_us/1e6:g}s · measured server updates {controller.fps:.2f}/s · skipped nominal slots {controller.skipped}. Browser paint FPS is separate; missing source slots are never filled.")
    with st.expander(section_label('F3.5B.7'),expanded=False):
        quality=dict(source=state.domain,source_scope=getattr(runtime.pose,'scope',None) if state.domain=='pose' else 'tracking',references=state.source_references,
            revisions={k:s.get('revision') for k,s in runtime.resolver.sources.items()},warnings=runtime.errors,window=runtime.windows.get(state.domain),
            observed_players=len(snapshot['players']) if snapshot else None,available_joints=sum(p.get('available_joints',0) for p in snapshot['players']) if snapshot and state.domain=='pose' else None,
            detection={kind:sum(p['detection']==kind for p in snapshot['players']) for kind in ('detected','extrapolated','unknown')} if snapshot else {},
            observation_warnings=snapshot.get('warnings',snapshot.get('quality',{}).get('warnings',[])) if snapshot else [],
            selected_moment=state.key_moment,candidate_evidence=[c for c in runtime.evidence.get('recovery',{}).get('projection',{}).get('candidates',[]) if c['candidate_id']==state.candidate])
        st.json(quality,expanded=False)
        if state.domain=='pose':st.json(contextual_metrics(runtime,state,snapshot),expanded=False)
        st.caption('Integrity ≠ observation availability ≠ estimated error ≠ mathematical sensitivity ≠ scientific validity. SCI-008: sample declared 406 / observed 397. Phase 251 conflicting conversions remain rejected. No confidence score.')
    show=st.toggle('Show contextual analytics',value=False,key='wb_analytics_'+mid,persist_state='session')
    if show:
        kind=st.segmented_control('Analytics view',['Contextual metric','Anatomy','Recovery Fingerprint','Readiness Matrix','Observation details'],default='Contextual metric',key='wb_analytics_kind_'+mid,persist_state='session', format_func=lambda v: format_navigation('Analytics view', v))
        if kind=='Observation details':st.json(contextual_metrics(runtime,state,snapshot),expanded=False)
        else:
            if kind=='Contextual metric':
                metrics=metric_options(runtime,state)
                state.metric=st.selectbox('Active contextual metric',metrics,key='wb_metric_'+mid) if metrics else 'Unavailable'
            fig,eventkind=integrated_figure(runtime,state,kind or 'Contextual metric',state.metric)
            st.plotly_chart(fig,key='wb_context_'+mid,on_select=lambda:graph_selected(model,'wb_context_'+mid,eventkind),selection_mode=('points','box'),alt='Existing contextual evidence with a shared original-clock cursor')
            st.caption('Select one original point; a small selection box is also supported. Multiple-point selections do not choose an anchor automatically.')
            st.caption('Original executed metric population: '+runtime.request.population+'. Regional visibility does not change collective geometry. Missing compatible metrics require explicit engine controls.')
    with st.expander('Workbench exports and measurements',on_change='rerun') as panel:
        if st.button('Export Workbench snapshot',key='wb_export'):
            from .workbench_exports import export_workbench
            state.playing=False;t=time.perf_counter();model['exports']=export_workbench(runtime,state,snapshot)
            model['measurements'].append(dict(stage='Export',seconds=time.perf_counter()-t,**memory_snapshot()))
        if panel.open:
            if model.get('last_graph_selection'):st.json(model['last_graph_selection'],expanded=False)
            st.dataframe(model['measurements'][-50:]+runtime.measurements,alt='Separate latency and process-memory observations')
            if model.get('exports'):
                for path in sorted(model['exports'].iterdir()):st.download_button('Download '+path.name,path.read_bytes(),file_name=path.name,key='wb_download_'+path.name)
        st.button('Release Workbench references',key='wb_release',on_click=release_references,args=(model,))
    model['last_render_seconds']=time.perf_counter()-started
    if ended:st.rerun()
