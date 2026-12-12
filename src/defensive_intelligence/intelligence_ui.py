"""Compact episode card; only the active visualization is rendered."""
from .navigation_labels import format_navigation, section_label
from dataclasses import asdict
import json
import time
import streamlit as st
from .episode_selection import parse_selection
from .intelligence_contracts import EpisodeRequest,ENGINES,COMPATIBLE,PARTIAL,NOT_APPLICABLE,integrated_contract,presentation_state
from .intelligence_resolver import EvidenceResolver,compatibility
from .intelligence_moments import build_moments,filter_moments,integrated_timeline,LAYERS
from .intelligence_graphics import anatomy_figure,fingerprint_figure,fingerprint_rows,matrix_figure
from .intelligence_projections import matrix_points
from .intelligence_navigation import VIEW,navigate
from .intelligence_memory import memory_snapshot
from .guided_ui import candidate_labels, candidate_note
from .evidence_ui import show_context, show_listing, show_loaded


def model_for(mid):return st.session_state.setdefault('_intelligence',{}).setdefault(mid,dict(evidence={},measurements=[]))


def open_evidence(mid,model,manifest,tree,root):
    from .managed_runtime import ManagedShapeRuntime as ShapeRuntime
    from .pose_replay_engine import verified_source
    from .catalog import local_path
    shape=st.session_state.get('_shapes',{}).get(mid,{}).get('runtime') or ShapeRuntime(mid,manifest,tree,root,catalog_pin=st.session_state.get('_catalog_pin'))
    sources=dict(shape.sources);stamps={}
    for kind in ('pose','pose_sample'):
        path=local_path(mid,kind,manifest,root)
        if path is not None and path.is_file():
            path,sources[kind],stamps[path]=verified_source(mid,kind,manifest,tree,root)
    model.update(shape=shape,resolver=EvidenceResolver(root,sources),source_stamps=stamps,evidence={},inventory=None)


def compact_table(rows):
    return [{k:json.dumps(v,ensure_ascii=False) if isinstance(v,(dict,list,tuple)) else v for k,v in r.items()} for r in rows]


def select_cursor(model,chart_key,matrix=False):
    points=st.session_state.get(chart_key,{}).get('selection',{}).get('points',[])
    if not points:return
    data=points[-1].get('customdata',[])
    if matrix and len(data)>=4:
        model['player_id']=data[0];model['cursor']=dict(period=data[1],clock_us=data[2]);return
    if len(data)>=6:
        model['cursor']=dict(period=data[0],clock_us=data[5],frame_domain=data[1],frame=data[2])
        if data[3] is not None:model['player_id']=data[3]


def render_intelligence(mid,manifest,tree,root):
    started=time.perf_counter();model=model_for(mid)
    st.subheader(section_label('F3.5A'))
    st.caption('Four independent dimensions · original observations · Eligibility: Unverified')
    raw=st.session_state.get('_episode_selections',{}).get(mid)
    if raw is None:
        st.info('Select an official episode in Tactical Episode Explorer first. No analysis starts automatically.')
        from .tactical_ui import request_view
        st.button('Open Tactical Episode Explorer',on_click=request_view,args=('Tactical Episode Explorer — F2.3',));return
    selection=parse_selection(raw)
    st.caption(f'Match {mid} · period {selection.period} · phase {selection.phase_id} · {selection.frame_domain.upper()} [{selection.start_frame}, {selection.end_frame}) · margins {selection.seconds_before:g}/{selection.seconds_after:g}s')
    if st.button('Open existing episode evidence',key='intelligence_open'):
        try:
            with st.spinner('Verifying local source identities and existing indexes...'):open_evidence(mid,model,manifest,tree,root)
            model['measurements'].append(dict(stage='First opening',seconds=time.perf_counter()-started,**memory_snapshot()))
        except (OSError,ValueError,KeyError) as exc:st.error(str(exc))
    if 'resolver' not in model:st.info('Open existing local inputs explicitly. Historical results are loaded only when selected.');return
    try:
        model['shape'].unchanged()
        from .replay_index import file_stamp
        if any(file_stamp(p)!=s for p,s in model['source_stamps'].items()):raise ValueError('Source changed; reopen evidence')
    except (OSError,ValueError) as exc:st.error(str(exc));return
    teams={t['id']:t.get('name',str(t['id'])) for t in model['shape'].xy.teams}
    official=next((p for p in model['shape'].data['episodes'] if p['phase_id']==selection.phase_id and p['period']==selection.period),None)
    team_default=official['defending_team'] if official and official['defending_team'] in teams else next(iter(teams))
    team=st.selectbox('Episode analyzed team',list(teams),index=list(teams).index(team_default),format_func=teams.__getitem__,key='intelligence_team_'+mid,persist_state='session')
    population=st.selectbox('XY population context',['outfield','full_team','detected_outfield','detected_full_team'],key='intelligence_population_'+mid,persist_state='session')
    draft=EpisodeRequest(asdict(selection),team,population)
    context=st.container()
    if st.button('List saved episode results',key='intelligence_inventory'):
        model['inventory']={e:model['resolver'].inventory(e,draft) for e in ENGINES}
    inventory=model.get('inventory')
    with context:
        show_context(model['shape'],draft,model['resolver'].sources,bool(inventory))
    if inventory:
        with st.expander(section_label('F3.5A.7'),expanded=not bool(model['evidence'])):
            chosen={}
            for e in ENGINES:
                rows=[dict(r,**compatibility(e,r['identity'],draft,model['resolver'].sources)) for r in inventory[e]]
                lookup={r['key']:r for r in rows if r['status'] in (COMPATIBLE,PARTIAL)}
                def label(k,lookup=lookup):
                    if k is None:return 'Not selected'
                    i=lookup[k]['identity'];c=i['configuration'];a=i.get('anchor',{})
                    return f"{k[:12]} · {lookup[k]['status']} · "+(f"{a.get('kind')} {a.get('frame_domain')} {a.get('frame')} · {c.get('pre_seconds')}/{c.get('post_seconds')}s · {i.get('scope')}" if a else json.dumps(c,separators=(',',':'))[:160])
                chosen[e]=st.selectbox(e.title()+' executed result',[None]+list(lookup),format_func=label,key='intelligence_pick_'+e+'_'+mid,persist_state='session')
                if chosen[e]:st.json(lookup[chosen[e]]['identity'],expanded=False)
                show_listing(rows,model['resolver'].inventory_issues.get(e,[]),chosen[e],model['evidence'].get(e,{}).get('key'))
            ids=model.get('candidate_ids',[])
            labels,uncertain=model.get('candidate_display',({None:'None'},set()))
            cid=st.selectbox('Episode candidate context',[None]+ids,key='intelligence_candidate_'+mid,persist_state='session',
                             format_func=lambda k: labels.get(k,str(k)))
            if ids:st.caption(candidate_note(cid,uncertain))
            st.caption('Choose result identities explicitly. Readiness retains its own selected-player cohort, source scope, anchor and windows; XY population is a separate dimension.')
            if st.button('Load selected episode results',key='intelligence_load',type='primary'):
                request=EpisodeRequest(asdict(selection),team,population,cid,parents={e:k for e,k in chosen.items() if k})
                evidence={e:model['resolver'].resolve(e,chosen[e],request) for e in ENGINES}
                b=evidence['breakdown'].get('projection',{})
                if evidence['breakdown'].get('status') in (COMPATIBLE,PARTIAL) and not b.get('candidates'):
                    evidence['recovery']=dict(engine='recovery',status=NOT_APPLICABLE,reasons=['Executed Breakdown has no candidates'])
                if b.get('candidates'):
                    model['candidate_ids']=list(dict.fromkeys(model.get('candidate_ids',[])+[c['candidate_id'] for c in b['candidates']]))
                    added,unknown=candidate_labels(b['candidates'])
                    model['candidate_display']=({**labels,**added},uncertain | unknown)
                from .episode_runtime import digest
                token=(digest(request.plain()),tuple((e,id(r)) for e,r in evidence.items()))
                if model.get('_timeline_token')!=token:
                    moments=build_moments(request,model['shape'].data['episodes'],evidence)
                    model.update(request=request,evidence=evidence,moments=moments,timeline=integrated_timeline(evidence,moments,request),official=official,exports=None,_timeline_token=token)
                model['measurements'].append(dict(stage='Load selected results',loads=model['resolver'].loads,seconds=time.perf_counter()-started,**memory_snapshot()))
    evidence=model['evidence']
    if not evidence:st.info('No executed results selected. Choose identities and load them explicitly.');return
    request=model['request']
    if request.selection!=asdict(selection) or request.team_id!=team or request.population!=population:
        st.warning('Controls differ from the loaded episode. Load selected results to apply them; the displayed evidence keeps its executed context.')
    show_loaded(request,evidence)
    moment_controls(model,mid)
    with st.container(horizontal=True):
        for target,button_label in [('catalog','Tactical Episode Explorer'),('shape','Defensive Shape'),('breakdown','Defensive Breakdown'),('recovery','Defensive Recovery'),('readiness','Defensive Readiness'),('pose','Body Pose Explorer'),('replay','Match Replay')]:
            if st.button('Open '+button_label,key='intelligence_nav_'+target):
                try:navigate(mid,target,manifest,tree,root);st.rerun()
                except (OSError,ValueError,KeyError) as exc:st.error(str(exc))
    view=st.segmented_control('Episode intelligence view',['Overview','Shape','Breakdown','Recovery','Readiness','Observation Quality & Provenance'],default='Overview',key='intelligence_view_'+mid,persist_state='session', format_func=lambda v: format_navigation('Episode intelligence view', v))
    if view in ('Overview','Shape','Breakdown'):render_anatomy(model,mid,view)
    elif view=='Recovery':render_fingerprint(model,mid)
    elif view=='Readiness':render_matrix(model,mid)
    else:render_quality(model)
    with st.expander('Integrated exports and session measurements',on_change='rerun') as export_panel:
        if st.button('Prepare integrated episode exports',key='intelligence_export'):
            from .intelligence_exports import export_episode
            presentation=presentation_state(request.selection,candidate=request.candidate_id,anchor=model.get('cursor'),selected_player=model.get('player_id'),view_mode=view)
            contract=integrated_contract(request,evidence,model['official'] and {k:model['official'][k] for k in ('episode_id','phase_id','period')},presentation)
            model['exports']=export_episode(root,contract,model['timeline'],model['moments'],evidence)
            model['measurements'].append(dict(stage='Export',seconds=time.perf_counter()-started,**memory_snapshot()))
        if model.get('exports') and export_panel.open:
            for path in sorted(model['exports'].iterdir()):st.download_button('Download '+path.name,path.read_bytes(),file_name=path.name,key='intelligence_download_'+path.name)
        st.dataframe(model['measurements'],alt='Process memory and timed stages; peaks are process lifetime values')
        if st.button('Release integrated session references',key='intelligence_release'):
            count=model['resolver'].release()
            for key in ('evidence','moments','timeline','inventory'):model[key]={} if key=='evidence' else None
            model['measurements'].append(dict(stage='Release references',released=count,**memory_snapshot()));st.rerun()


def moment_controls(model,mid):
    with st.expander(section_label('F3.5A.8')):
        rows=model['moments'];kinds=sorted({r['kind'] for r in rows})
        chosen=st.multiselect('Moment types',kinds,key='intelligence_moment_types_'+mid,persist_state='session')
        team=st.selectbox('Moment team filter',[None]+sorted({r['team_id'] for r in rows if r.get('team_id') is not None}),key='intelligence_moment_team_'+mid,persist_state='session')
        availability=st.multiselect('Moment availability',sorted({r['availability'] for r in rows}),key='intelligence_moment_availability_'+mid,persist_state='session')
        episode=st.selectbox('Moment episode filter',[None]+sorted({r['episode_id'] for r in rows if r.get('episode_id') is not None}),key='intelligence_moment_episode_'+mid,persist_state='session')
        filtered=filter_moments(rows,kinds=chosen,team=team,period=model['request'].selection['period'],episode=episode,availability=availability)
        lookup={r['moment_id']:r for r in filtered}
        key=st.selectbox('Key moment',[None]+list(lookup),format_func=lambda k:'Choose a moment' if k is None else f"{lookup[k]['kind']} · {lookup[k]['clock_us']/1e6:g}s · {lookup[k]['frame_domain']} {lookup[k]['frame']} · {lookup[k].get('indicator') or ''}",key='intelligence_moment_'+mid,persist_state='session')
        if st.button('Use selected moment',disabled=key is None,key='intelligence_use_moment'):
            m=lookup[key];model['cursor']={k:m[k] for k in ('period','clock_us','frame_domain','frame')};model['moment_id']=key
        st.dataframe(compact_table(filtered),hide_index=True,alt='Original phases and derived key moments, uncertainty and frame domains')
        observed={(r['period'],r['frame_domain'],r['frame'],r['clock_us']):r for r in model['timeline'] if r['layer'] in ('Shape indicators','Readiness metrics')}
        options=list(observed)
        value=st.selectbox('Observed original frame',[None]+options,format_func=lambda v:'No manual frame' if v is None else f'P{v[0]} · {v[1]} {v[2]} · {v[3]/1e6:g}s',key='intelligence_frame_'+mid,persist_state='session')
        if st.button('Use original observation',disabled=value is None,key='intelligence_use_frame') and value is not None:
            r=observed[value];model['cursor']={k:r[k] for k in ('period','clock_us','frame_domain','frame')}
            model['moments']=build_moments(model['request'],model['shape'].data['episodes'],model['evidence'],user_frame=r)
            model['timeline']=integrated_timeline(model['evidence'],model['moments'],model['request'])
    if model.get('cursor'):st.caption('Selected original evidence: '+json.dumps(model['cursor']))


def render_anatomy(model,mid,view):
    rows=model['timeline'];defaults=['Candidate moments','Recovery moments','Breakdown candidates'] if view!='Shape' else ['Shape indicators']
    layers=st.multiselect('Timeline layers',list(LAYERS),default=defaults,key='intelligence_layers_'+view+'_'+mid,persist_state='session')
    metrics=sorted({r['metric'] for r in rows if r['layer'] in layers})
    selected=st.multiselect('Timeline metrics',metrics,default=metrics[:6] if view=='Shape' else metrics,key='intelligence_metrics_'+view+'_'+mid,persist_state='session')
    missing=[l for l in layers if not any(r['layer']==l for r in rows)]
    for layer in missing:st.info(layer+': no compatible observations loaded.')
    fig=anatomy_figure(rows,layers,selected)
    key='intelligence_anatomy_'+mid
    st.plotly_chart(fig,key=key,on_select=lambda:select_cursor(model,key),selection_mode='points',alt='Original-clock episode timeline; markers preserve missing observations and frame domains')
    st.caption('Markers only: no interpolation. XY resolution 0.1 s; Body Pose 0.04 s. Shared clocks do not imply synchronized neighbouring frames. Click an observation to select its original cursor.')


def render_fingerprint(model,mid):
    fp=model['evidence'].get('recovery',{}).get('projection',{}).get('fingerprint',[])
    if not fp:st.info('Recovery Fingerprint: no compatible recovery evidence loaded.');return
    labels,uncertain=candidate_labels(model['evidence']['recovery']['projection'].get('candidates',[]))
    candidate=st.selectbox('Fingerprint candidate',list(dict.fromkeys(f['candidate_id'] for f in fp)),key='intelligence_fingerprint_candidate_'+mid,persist_state='session',
                           format_func=lambda k: labels.get(k,str(k)))
    st.caption(candidate_note(candidate,uncertain))
    fp=[f for f in fp if f['candidate_id']==candidate]
    view=st.segmented_control('Fingerprint view',['Recovery Magnitude','Recovery Timing','Stability','Observation Quality'],default='Recovery Magnitude',key='intelligence_fingerprint_'+mid,persist_state='session', format_func=lambda v: format_navigation('Fingerprint view', v))
    metric=st.selectbox('Magnitude measure',['proportion','magnitude','residual','reference'],key='intelligence_magnitude_'+mid,persist_state='session') if view=='Recovery Magnitude' else 'proportion'
    st.plotly_chart(fingerprint_figure(fp,view,metric),alt='Independent recovery indicator magnitudes, timing or stability without a composite score')
    st.dataframe(compact_table(fingerprint_rows(fp,view)),hide_index=True,alt='Independent indicator evidence and original reference anchors')
    combined={f['candidate_id']:dict(summary=f['combined'],window=f['window'],combination=f['combination']) for f in fp}
    st.json(dict(combined_criterion=combined),expanded=False)
    st.caption('Individual times and combined ANY/ALL times are distinct. Proportions may be below zero or above 100%; 100% does not establish tactical effectiveness.')


def render_matrix(model,mid):
    rows=model['evidence'].get('readiness',{}).get('projection',{}).get('matrix',[])
    if not rows:st.info('Readiness Matrix: no compatible readiness evidence loaded.');return
    domain=st.segmented_control('Prior orientation domain',['axial','directional'],default='axial',key='intelligence_domain_'+mid,persist_state='session') or 'axial'
    reference=st.selectbox('Geometric reference',['post_displacement','ball','opponent','teammate','pitch_axis'],key='intelligence_reference_'+mid,persist_state='session')
    motion=st.selectbox('Subsequent movement metric',['seconds_to_confirmation','seconds_to_observed_change','seconds_to_confirmed_change_start','net_displacement_m','median_speed_mps'],key='intelligence_motion_'+mid,persist_state='session')
    players=st.multiselect('Matrix players',[r['player_id'] for r in rows],default=[r['player_id'] for r in rows],key='intelligence_players_'+mid,persist_state='session')
    points=matrix_points([r for r in rows if r['player_id'] in players],domain,reference,motion)
    key='intelligence_matrix_'+mid
    st.plotly_chart(matrix_figure(points),key=key,on_select=lambda:select_cursor(model,key,True),selection_mode='points',alt='Identifiable player and anchor observations with separate unavailable and censored counts')
    st.caption(f"Jointly evaluable points: {sum(p['plot_eligible'] for p in points)} / {len(points)} selected; {len(rows)-len(points)} players explicitly filtered. Censored observations: {sum(bool(p['censoring']) for p in points)}.")
    reasons={reason:sum(reason in p['reasons'] for p in points) for reason in dict.fromkeys(reason for p in points for reason in p['reasons'])}
    if reasons:st.caption('Unavailable observations (reasons may overlap): '+json.dumps(reasons))
    st.dataframe(compact_table(points),hide_index=True,alt='All selected players including missing angles, missing times, preexisting movement and censoring')
    pid=st.selectbox('Evidence player',[r['player_id'] for r in rows],key='intelligence_player_'+mid,persist_state='session')
    if st.button('Select player evidence',key='intelligence_select_player'):model['player_id']=pid
    row=next(r for r in rows if r['player_id']==pid)
    st.json(dict(anchor=row['anchor'],window=row['window'],configuration=row['configuration'],angular=row['angular'],sensitivity=row['sensitivity']),expanded=False)
    st.caption('Existing anchor/window configurations are chosen above. Unavailable targets require an explicit calculation in Readiness. No regression, significance test or confirmed scientific association is implied.')


def render_quality(model):
    st.warning('Integrity, observation quality, mathematical sensitivity and scientific validity are distinct. No global confidence percentage is calculated.')
    for engine,ref in model['evidence'].items():
        with st.expander(engine.title()+' evidence',on_change='rerun') as exp:
            if exp.open:
                st.json({k:v for k,v in ref.items() if k!='projection'},expanded=False)
                p=ref.get('projection',{})
                st.json(dict(window=p.get('effective_window'),semantics=p.get('semantics'),historical_quality=p.get('quality_reference')),expanded=False)
                st.dataframe(compact_table(p.get('quality',[])),alt=engine.title()+' observation-level coverage, population and quality evidence')
    st.caption('SCI-001–022 remain open. SCI-008: declared sample phase 406 versus observed 397. Phase 251 retains conflicting original frame/clock mapping; conversion is rejected, not repaired.')
