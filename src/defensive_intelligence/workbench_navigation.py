"""Presentation handoffs keep the originating models and executed scientific identities intact."""
from dataclasses import asdict
from typing import Any
from .episode_selection import publish_episode,parse_selection
from .workbench_state import WorkbenchState,PlaybackController
from .workbench_runtime import WorkbenchRuntime

VIEW='Tactical Workbench — F3.5B'


def request_workbench(mid,selection=None):
    import streamlit as st
    raw=selection or st.session_state.get('_episode_selections',{}).get(mid)
    if raw is None:return
    origin=st.session_state.get('_active_view','Tactical Episode Explorer — F2.3')
    previous=st.session_state.get('_workbenches',{}).get(mid)
    s=parse_selection(raw)
    if previous and previous['state'].selection==asdict(s):state=previous['state'];state.playing=False
    else:state=WorkbenchState(asdict(s))
    state.origin=dict(view=origin,selection=asdict(s))
    keys={};borrowed={};shape=None;pose=None
    im=st.session_state.get('_intelligence',{}).get(mid,{})
    if origin=='Defensive Episode Intelligence — F3.5A' and im.get('request'):
        state.candidate=im['request'].candidate_id;state.player_id=im.get('player_id');keys={e:r['key'] for e,r in im.get('evidence',{}).items() if r.get('key')}
        cursor=im.get('cursor')
        if cursor:state.seek(cursor['clock_us'],cursor['period'])
        shape=im.get('shape')
    bm=st.session_state.get('_breakdowns',{}).get(mid,{})
    rm=st.session_state.get('_recoveries',{}).get(mid,{})
    readiness=st.session_state.get('_readiness',{}).get(mid,{})
    if 'Breakdown' in origin and bm.get('result'):
        keys.update(breakdown=bm['result']['cache_key'],shape=bm['result']['shape_identity']);state.candidate=bm.get('selected_candidate');shape=bm['runtime'].shape
        index=st.session_state.get('breakdown_'+mid+'_'+bm['result']['cache_key'][:12]+'_cursor')
        if index is not None:
            row=bm['result']['timeline'][index];state.seek(row['clock_us'],row['period'])
    if 'Recovery' in origin and rm.get('result'):
        result=rm['result'];keys.update(recovery=result['cache_key'],breakdown=result['identity']['parent_analysis'])
        state.candidate=st.session_state.get('recovery_display_'+result['cache_key'][:12]);shape=rm['runtime'].breakdown.shape if hasattr(rm['runtime'],'breakdown') else None
        index=st.session_state.get('rview_'+result['cache_key'][:12]+'_'+str(state.candidate)+'_cursor')
        if index is not None:
            row=rm['bundle']['frames'][index];state.seek(row['clock_us'],row['period'])
    if 'Readiness' in origin and readiness.get('result'):
        r=readiness['result'];keys['readiness']=r['cache_key'];state.player_id=readiness.get('player_id');state.candidate=r['anchor']['original'].get('candidate_id')
        state.seek(readiness.get('cursor_us',r['anchor']['original']['clock_us']),r['selection']['period'])
        shape=readiness['runtime'].shape;pose=readiness['runtime'].pose;borrowed['readiness']=r
    if shape is None:shape=st.session_state.get('_shapes',{}).get(mid,{}).get('runtime') or im.get('shape')
    st.session_state.setdefault('_workbench_pending',{})[mid]=dict(state=state,shape=shape,pose=pose,keys=keys,borrowed=borrowed)
    publish_episode(st.session_state,s);st.session_state['_requested_workbench']=True


def open_pending(mid,manifest,tree,root):
    import streamlit as st
    pending: Any=st.session_state.get('_workbench_pending',{}).pop(mid,None)
    if pending is None:
        raw=st.session_state.get('_episode_selections',{}).get(mid)
        if raw is None:raise ValueError('Select an official episode first')
        pending=dict(state=WorkbenchState(raw),shape=st.session_state.get('_shapes',{}).get(mid,{}).get('runtime'),pose=None,keys={},borrowed={})
    pending: dict[str,Any]=dict(pending)
    state: WorkbenchState=pending['state'];old=st.session_state.get('_workbenches',{}).get(mid)
    reusable=old and type(old['runtime']) is WorkbenchRuntime and old['runtime'].selection.token==parse_selection(state.selection).token
    runtime=old['runtime'] if reusable else WorkbenchRuntime(mid,manifest,tree,root,state.selection,catalog_pin=st.session_state.get('_catalog_pin'),shape=pending['shape'] or (old['runtime'].shape if old else None),pose=pending['pose'] or (old['runtime'].pose if old else None))
    if pending['pose'] and runtime.pose is None:runtime.open_pose(pending['pose'].scope)
    # Reuse explicit source result choices only; never search for a favourable default.
    if pending['keys'].get('readiness') and runtime.pose is None:
        runtime.open_pose(runtime.resolver.manifest('readiness',pending['keys']['readiness'])['identity']['scope'])
    if pending['keys']:
        runtime.load_results(pending['keys'],candidate=state.candidate,borrowed=pending['borrowed'])
    state.result_identities={e:r['key'] for e,r in runtime.evidence.items() if r.get('key')}
    model=dict(state=state,runtime=runtime,controller=PlaybackController(),exports=None,measurements=old.get('measurements',[]) if old else [])
    st.session_state.setdefault('_workbenches',{})[mid]=model;return model


def return_origin(mid):
    import streamlit as st
    state=st.session_state['_workbenches'][mid]['state'];state.playing=False
    publish_episode(st.session_state,state.origin.get('selection',state.selection))
    view=state.origin.get('view','Tactical Episode Explorer — F2.3')
    mapping={'Defensive Shape — F3.1':'shape','Defensive Breakdown — F3.2':'breakdown','Defensive Recovery — F3.3':'recovery','Defensive Readiness — F3.4':'readiness','Defensive Episode Intelligence — F3.5A':'intelligence'}
    if view in mapping:st.session_state['_requested_defensive_'+mapping[view]]=True
    else:st.session_state['_requested_explorer_view']='Tactical Episode Explorer — F2.3'


def open_engine(mid,engine):
    import streamlit as st
    model=st.session_state['_workbenches'][mid];state=model['state'];runtime=model['runtime'];state.playing=False
    publish_episode(st.session_state,state.selection)
    st.session_state.setdefault('_shapes',{}).setdefault(mid,{})['runtime']=runtime.shape
    st.session_state['_requested_defensive_'+engine]=True
