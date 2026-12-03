"""Session-local ownership and bounded retention; never delete persistent artifacts."""
from .operational_profiles import bound_runtime

MODEL_KEYS=('_shapes','_breakdowns','_recoveries','_readiness','_intelligence','_workbenches',
    '_replays','_pose_replays','_tactical','_workbench_pending')


def release_session(state, mid=None):
    """Remove all aliases owned by this session; other session dictionaries are untouched.

    Scientific choices, navigation, episode and widget values survive. Runtime objects
    are session-owned, never st.cache_resource globals. Reopening is explicit.
    """
    released=0
    for name in MODEL_KEYS:
        models=state.get(name,{})
        for key in list(models):
            match=key[0] if isinstance(key,tuple) else key
            if mid is None or str(match)==str(mid):
                model=models.pop(key)
                for attr in ('state','playback'):
                    obj=model.get(attr)
                    if obj is not None and hasattr(obj,'playing'): obj.playing=False
                released+=1
    for key in ('_results_by_match','_shared_replay'):
        if mid is None: state.pop(key,None)
        else: state.get(key,{}).pop(mid,None)
    # Saved quality views can hold an entire report independently of model aliases.
    for key in ('profile','quality','tracking_quality','contextual_quality','pose_quality'):
        value=state.get(key)
        if value and (mid is None or str(value[0])==str(mid)): state.pop(key,None)
    return released


def maintain_session(state, mid, profile_name):
    previous=state.get('_resource_match')
    if previous is not None and previous!=mid:
        # Keep one return context, as required by the approved navigation contract.
        # Drop source observations/derived working caches, not executed choices.
        seen=set()
        def trim(obj):
            if obj is None or id(obj) in seen:return
            seen.add(id(obj))
            for attr in ('shape','xy','pose','breakdown','xy_engine'):trim(getattr(obj,attr,None))
            for attr in ('cache','states','geometry'):
                value=getattr(obj,attr,None)
                if isinstance(value,dict):value.clear()
        for name in MODEL_KEYS:
            for key,model in state.get(name,{}).items():
                match=key[0] if isinstance(key,tuple) else key
                if str(match)==str(previous):
                    for attr in ('runtime','engine','shape'):trim(model.get(attr))
        state.get('_workbench_pending',{}).pop(previous,None)
    history=state.setdefault('_resource_match_history',[])
    if mid is not None:
        if mid in history:history.remove(mid)
        history.append(mid)
    while len(history)>2:release_session(state,history.pop(0))
    state['_resource_match']=mid
    for name in MODEL_KEYS:
        for key,model in state.get(name,{}).items():
            match=key[0] if isinstance(key,tuple) else key
            if str(match)!=str(mid): continue
            for attr in ('runtime','engine','shape'): bound_runtime(model.get(attr),profile_name)
            for attr in ('measurements',):
                if isinstance(model.get(attr),list): model[attr][:]=model[attr][-64:]
    return profile_name
