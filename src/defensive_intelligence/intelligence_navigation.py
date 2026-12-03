"""Explicit handoffs through existing models; stable integrated return state."""
from .episode_selection import publish_episode,parse_selection
from .intelligence_contracts import COMPATIBLE,MISSING,NOT_EVALUATED,NOT_APPLICABLE

VIEW = 'Defensive Episode Intelligence — F3.5A'


def request_intelligence(mid,selection=None):
    import streamlit as st
    if selection is not None: publish_episode(st.session_state,selection)
    st.session_state['_requested_defensive_intelligence']=True


def restore(state,mid):
    model=state.get('_intelligence',{}).get(mid,{})
    if model.get('request'):publish_episode(state,model['request'].selection)
    state['_requested_defensive_intelligence']=True


def navigate(mid,target,manifest,tree,root):
    import streamlit as st
    from .tactical_ui import request_view,state_for
    from .shape_ui import open_replay
    model=st.session_state['_intelligence'][mid];request=model['request'];resolver=model['resolver'];shape=model['shape']
    publish_episode(st.session_state,request.selection)
    st.session_state.setdefault('_intelligence_origins',{})[mid]=True
    cursor=model.get('cursor') or dict(period=request.selection['period'],clock_us=None)
    if target=='catalog':
        state_for(mid).setdefault('runtime',shape);request_view('Tactical Episode Explorer — F2.3');return
    if target=='replay':
        open_replay(mid,shape);st.session_state['_replays'][mid]['_readiness_cursor']=cursor;return
    if target in ('shape','breakdown','recovery','readiness') and model['evidence'].get(target,{}).get('status',NOT_EVALUATED) in (MISSING,NOT_EVALUATED,NOT_APPLICABLE):
        # Open the existing engine controls; only its explicit analysis action may calculate.
        st.session_state.setdefault('_shapes',{}).setdefault(mid,{})['runtime']=shape
        st.session_state['_requested_defensive_'+target]=True
        return
    if target in ('pose','readiness'):
        ref=model['evidence'].get('readiness',{})
        if ref.get('status')!=COMPATIBLE:raise ValueError('Select a fully compatible Readiness result for this handoff')
        from .readiness_ui import model_for,open_inputs,register_pose
        rm=model_for(mid);data=resolver.raw('readiness',ref['key']);scope=data['identity']['scope']
        st.session_state.setdefault('_shapes',{}).setdefault(mid,{})['runtime']=shape
        if rm.get('runtime') is None or rm['runtime'].pose.scope!=scope:open_inputs(mid,rm,manifest,tree,root,scope)
        rm.update(result=data,selection_token=parse_selection(data['selection']).token,
            explicit_anchor=None,exports=None)
        from .readiness_contracts import EventAnchor
        rm['explicit_anchor']=EventAnchor(**data['anchor']['original'])
        pid=model.get('player_id') or data['players'][0];rm['player_id']=pid
        st.session_state['readiness_scope_'+mid]=scope
        rm['_integrated_result']=True
        st.session_state['readiness_player_'+data['cache_key']]=pid
        rows=[r for r in data['by_frame'] if r['player_id']==pid]
        exact=[i for i,r in enumerate(rows) if r['period']==cursor['period'] and r['clock_us']==cursor['clock_us']]
        if len(exact)==1:st.session_state['readiness_cursor_'+data['cache_key']]=exact[0]
        if target=='readiness':st.session_state['_requested_defensive_readiness']=True;return
        register_pose(mid,rm['runtime']);st.session_state['pose_source_'+mid]=scope
        st.session_state['pose_view_'+mid]='Individual 3D';st.session_state[f'pose_individual_{mid}_{scope}']=pid
        st.session_state['_pose_replays'][(mid,scope)]['_readiness_cursor']=cursor
        request_view('Body Pose Explorer — F2.2');return
    ref=model['evidence'].get(target,{})
    if ref.get('status')!=COMPATIBLE:raise ValueError('Select a fully compatible result before opening this engine')
    if target=='shape':
        st.session_state.setdefault('_shapes',{}).setdefault(mid,{}).update(runtime=shape,bundle=resolver.raw('shape',ref['key']),exports=None)
    else:
        from .breakdown_ui import model_for as breakdown_model
        from .managed_runtime import VerifiedBreakdownRuntime as BreakdownRuntime
        bm=breakdown_model(mid);service=bm.get('runtime') or BreakdownRuntime(shape)
        parent_key=ref['key'] if target=='breakdown' else ref['identity']['parent_analysis']
        if bm.get('result',{}).get('cache_key')!=parent_key:
            parent=service.load(parent_key)
            bm.update(runtime=service,result=parent,bundle=service.bundle,defaults=parent['configuration'],exports=None)
            bm['sets'][parent_key]=dict(result=parent,bundle=service.bundle);bm['epoch']+=1
        if request.candidate_id:
            st.session_state['breakdown_'+mid+'_'+parent_key[:12]+'_candidate']=request.candidate_id
            st.session_state['breakdown_filter_'+mid]='All';st.session_state['breakdown_end_'+mid]='All'
            bm['selected_candidate']=request.candidate_id
        if target=='recovery':
            from .recovery_runtime import RecoveryRuntime
            from .recovery_ui import model_for as recovery_model
            rm=recovery_model(mid);runtime=rm.get('runtime') or RecoveryRuntime(service);runtime.bundle=bm['bundle']
            data=resolver.raw('recovery',ref['key'])
            rm.update(runtime=runtime,parent=bm['result'],bundle=bm['bundle'],authorization=request.selection,
                selected=[request.candidate_id] if request.candidate_id else [c['candidate_id'] for c in data['candidates']],result=data,exports=None)
            if request.candidate_id:st.session_state['recovery_display_'+data['cache_key'][:12]]=request.candidate_id
    st.session_state['_requested_defensive_'+target]=True
