"""Navigation shell: only the selected module executes."""
from .navigation_labels import format_navigation, section_label
import importlib
from contextlib import nullcontext
from inspect import signature
import streamlit as st

from .acquisition_ui import dismiss, enter_view
from .catalog import cache_root
from . import catalog
from .match_ui import render_match_selector, render_selected_match
from .ui_state import remember_results
from .catalog_labels import catalog_pin_labels

MAIN_VIEWS = ['Data Quality Inspector','Match Replay, Body Pose & Tactical Explorer',
              '3 · Defensive Intelligence','Scientific Evaluation']
QUALITY_VIEWS = ['Match Catalog','Data Explorer','Data Integrity','Tracking Quality','Contextual Quality','Body Pose Quality']
EXPLORER_VIEWS = ['Match Replay — F2.1','Body Pose Explorer — F2.2','Tactical Episode Explorer — F2.3']
DEFENSIVE_VIEWS = ['Defensive Shape — F3.1', 'Defensive Breakdown — F3.2',
                   'Defensive Recovery — F3.3', 'Defensive Readiness — F3.4', 'Defensive Episode Intelligence — F3.5A', 'Tactical Workbench — F3.5B']


def render_match_section(module_name, function_name, manifest, tree, root):
    module = importlib.import_module(f'defensive_intelligence.{module_name}')
    renderer = getattr(module,function_name)
    try:
        signature(renderer).bind(manifest,tree,root)
    except TypeError:
        renderer = getattr(importlib.reload(module),function_name)
    renderer(manifest,tree,root)


def navigation(label, options, key):
    # A durable value survives removal of a secondary navigation widget.
    memory = '_nav_'+key
    if st.session_state.get(key) is None:
        st.session_state[key] = st.session_state.get(memory,options[0])
    value = st.segmented_control(label,options,key=key,selection_mode='single',width='stretch', format_func=lambda v: format_navigation(key, v))
    value = value or options[0]
    st.session_state[memory] = value
    return value


def main(project_root):
    st.set_page_config(page_title='Defensive Intelligence',layout='wide',page_icon='⚽')
    compact=st.session_state.get('_requested_workbench') or (st.session_state.get('main_view')==MAIN_VIEWS[2] and st.session_state.get('defensive_view')==DEFENSIVE_VIEWS[5])
    if not compact:
        st.header('⚽ Defensive Intelligence')
        st.caption('SkillCorner Open Data · quality and match replay · Eligibility: Unverified')
    try:
        root = cache_root()
    except (ValueError, OSError) as exc:
        dismiss()
        st.error(str(exc))
        return
    with st.sidebar:
        st.header(section_label('SB.1')); st.code(str(root),language=None)
        st.caption('Override this path with the DI_DATA_DIR environment variable.')
        refresh = st.button('Refresh online catalog',help='Explicitly refresh the small source catalog')
        st.caption('Data stays local. No automatic tracking or Body Pose downloads.')
        st.markdown('[Official dataset](https://github.com/SkillCorner/opendata)')
    matches,manifest,tree,warnings = catalog.load_catalog(root,refresh=refresh)
    for warning in warnings: st.warning(warning)
    if not matches:
        dismiss()
        render_selected_match(None,manifest,root)
        st.error("No match catalog available. Check your connection and select 'Refresh online catalog'.")
        st.info('Please select a match.'); return
    with st.sidebar if compact else nullcontext():
        mid = render_match_selector(matches)
    match = next((m for m in matches if str(m['id'])==mid),None)
    render_selected_match(match,manifest,root)
    from .operational_profiles import PROFILES,profile
    from .session_resources import maintain_session,release_session
    from .catalog_selection import discover
    resource_name=st.session_state.get('_resource_profile',profile().name)
    if mid:
        with st.sidebar.expander(section_label('SB.3')):
            resource_name=st.selectbox('Resource profile',list(PROFILES),index=list(PROFILES).index(profile().name),key='_resource_profile',persist_state='session')
            st.caption('Operational limits only. Scientific parameters and precision are unchanged.')
            options,_=discover(root,mid)
            pin_labels=catalog_pin_labels(options)
            pin=st.selectbox('Episode catalog pin',[None]+[r['pin'] for r in options],
                format_func=pin_labels.__getitem__,
                help='Choose a saved catalog for this match. Catalog numbers are list positions, not episode IDs or dates. The final reference identifies the saved catalog and its content. Automatic selection still requires a unique compatible catalog, or uses official phases when none exists.',
                key='_catalog_choice_'+mid,persist_state='session')
            applied=st.session_state.setdefault('_applied_catalog_pins',{})
            previous=applied.get(mid,pin)
            if previous!=pin:release_session(st.session_state,mid)
            st.session_state['_catalog_pin']=pin;applied[mid]=pin
            if st.button('Release session memory',key='_release_session_memory'):
                count=release_session(st.session_state)
                st.success(f'Released {count} session model references. Reopen local evidence when needed.')
    maintain_session(st.session_state,mid,resource_name)
    remember_results(mid)
    if st.session_state.pop('_requested_defensive_shape', False):
        st.session_state['main_view'] = MAIN_VIEWS[2]
        st.session_state['_nav_main_view'] = MAIN_VIEWS[2]
        st.session_state['defensive_view'] = DEFENSIVE_VIEWS[0]
        st.session_state['_nav_defensive_view'] = DEFENSIVE_VIEWS[0]
    if st.session_state.pop('_requested_defensive_breakdown', False):
        st.session_state['main_view'] = MAIN_VIEWS[2]
        st.session_state['_nav_main_view'] = MAIN_VIEWS[2]
        st.session_state['defensive_view'] = DEFENSIVE_VIEWS[1]
        st.session_state['_nav_defensive_view'] = DEFENSIVE_VIEWS[1]
    if st.session_state.pop('_requested_defensive_recovery', False):
        st.session_state['main_view'] = MAIN_VIEWS[2]
        st.session_state['_nav_main_view'] = MAIN_VIEWS[2]
        st.session_state['defensive_view'] = DEFENSIVE_VIEWS[2]
        st.session_state['_nav_defensive_view'] = DEFENSIVE_VIEWS[2]
    if st.session_state.pop('_requested_defensive_readiness', False):
        st.session_state['main_view'] = MAIN_VIEWS[2]
        st.session_state['_nav_main_view'] = MAIN_VIEWS[2]
        st.session_state['defensive_view'] = DEFENSIVE_VIEWS[3]
        st.session_state['_nav_defensive_view'] = DEFENSIVE_VIEWS[3]
    if st.session_state.pop('_requested_defensive_intelligence', False):
        st.session_state['main_view'] = MAIN_VIEWS[2]
        st.session_state['_nav_main_view'] = MAIN_VIEWS[2]
        st.session_state['defensive_view'] = DEFENSIVE_VIEWS[4]
        st.session_state['_nav_defensive_view'] = DEFENSIVE_VIEWS[4]
    requested = st.session_state.pop('_requested_explorer_view', None)
    if requested in EXPLORER_VIEWS:
        st.session_state['main_view'] = MAIN_VIEWS[1]
        st.session_state['_nav_main_view'] = MAIN_VIEWS[1]
        st.session_state['explorer_view'] = requested
        st.session_state['_nav_explorer_view'] = requested
    if st.session_state.pop('_requested_workbench', False):
        st.session_state['main_view']=MAIN_VIEWS[2];st.session_state['_nav_main_view']=MAIN_VIEWS[2]
        st.session_state['defensive_view']=DEFENSIVE_VIEWS[5];st.session_state['_nav_defensive_view']=DEFENSIVE_VIEWS[5]
    with st.sidebar if compact else nullcontext():
        main_view = navigation('Workspace',MAIN_VIEWS,'main_view')
        if main_view==MAIN_VIEWS[0]:
            view = navigation('Quality view',QUALITY_VIEWS,'quality_view')
        elif main_view==MAIN_VIEWS[1]:
            view = navigation('Explorer view',EXPLORER_VIEWS,'explorer_view')
        elif main_view==MAIN_VIEWS[2]:
            view = navigation('Defensive view', DEFENSIVE_VIEWS, 'defensive_view')
        else:
            view = main_view
    st.session_state['_active_view'] = view
    enter_view(match, view)
    if mid and view in DEFENSIVE_VIEWS and not st.session_state.get('_episode_selections', {}).get(mid):
        st.info('No shared episode available. Go to F2 → F2.3 · Tactical Episode Explorer, select an episode and margins, '
                'then choose Open in Match Replay, Open Defensive Episode Intelligence or Open Tactical Workbench to share it.')
    if mid and view in DEFENSIVE_VIEWS[1:5] and st.session_state.get('_episode_selections',{}).get(mid):
        from .workbench_navigation import request_workbench
        st.button('Open Tactical Workbench',on_click=request_workbench,args=(mid,),key='open_workbench')
    if mid and view!=DEFENSIVE_VIEWS[5] and st.session_state.get('_workbenches',{}).get(mid):
        st.button('Back to Tactical Workbench',on_click=lambda:st.session_state.__setitem__('_requested_workbench',True),key='back_workbench')
    if mid and view != DEFENSIVE_VIEWS[4] and st.session_state.get('_intelligence_origins', {}).get(mid):
        from .intelligence_navigation import restore
        st.button('Back to Defensive Episode Intelligence', on_click=restore,
            args=(st.session_state, mid), key='back_intelligence')
    # Leaving replay or changing match pauses playback but preserves compatible state.
    for saved_mid,model in st.session_state.get('_replays',{}).items():
        if saved_mid!=mid or view!=EXPLORER_VIEWS[0]: model['playback'].playing=False
    for (saved_mid,scope),model in st.session_state.get('_pose_replays',{}).items():
        if saved_mid!=mid or view!=EXPLORER_VIEWS[1]: model['playback'].playing=False
    for saved_mid,model in st.session_state.get('_workbenches',{}).items():
        if saved_mid!=mid or view!=DEFENSIVE_VIEWS[5]:model['state'].playing=False
    if view=='Match Catalog':
        from .quality_ui import render_catalog
        render_catalog(matches,manifest,tree,root,project_root)
        if mid is None: st.info('Please select a match.')
    elif mid is None:
        st.info('Please select a match.')
    elif view in ('Data Explorer','Data Integrity'):
        from .quality_ui import render_asset
        render_asset(mid,manifest,tree,root,view)
    elif view in ('Tracking Quality','Contextual Quality','Body Pose Quality'):
        module,function = {'Tracking Quality':('tracking_ui','render_tracking'),
            'Contextual Quality':('contextual_ui','render_contextual'),
            'Body Pose Quality':('pose_ui','render_pose')}[view]
        render_match_section(module,function,manifest,tree,root)
    elif view==EXPLORER_VIEWS[0]:
        from .replay_ui import render_replay
        render_replay(mid,manifest,tree,root)
    elif view==EXPLORER_VIEWS[1]:
        from .pose_explorer_ui import render_pose_explorer
        render_pose_explorer(mid,manifest,tree,root)
    elif view==EXPLORER_VIEWS[2]:
        from .tactical_ui import render_tactical
        render_tactical(mid,manifest,tree,root)
    elif view==DEFENSIVE_VIEWS[0]:
        from .shape_ui import render_shape
        render_shape(mid,manifest,tree,root)
    elif view==DEFENSIVE_VIEWS[1]:
        from .breakdown_ui import render_breakdown
        render_breakdown(mid,manifest,tree,root)
    elif view==DEFENSIVE_VIEWS[2]:
        from .recovery_ui import render_recovery
        render_recovery(mid,manifest,tree,root)
    elif view==DEFENSIVE_VIEWS[3]:
        from .readiness_ui import render_readiness
        render_readiness(mid,manifest,tree,root)
    elif view==DEFENSIVE_VIEWS[4]:
        from .intelligence_ui import render_intelligence
        render_intelligence(mid,manifest,tree,root)
    elif view==DEFENSIVE_VIEWS[5]:
        from .workbench_ui import render_workbench
        render_workbench(mid,manifest,tree,root)
    else:
        st.subheader(view)
        st.info('Future increment — not implemented in F3.4.')
    remember_results(mid)
    maintain_session(st.session_state,mid,resource_name)
