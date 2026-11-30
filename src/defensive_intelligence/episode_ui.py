"""Consume shared external selections without implementing the future episode selector."""
import streamlit as st
from typing import Any
from .episode_selection import parse_selection, clear_episode, resolve_episode


def consume_episode(model: dict[str, Any]):
    engine=model['engine'];raw=st.session_state.get('_episode_selections',{}).get(engine.index.mid)
    if raw is None:
        model['episode_metadata']=None
        return None
    selection=parse_selection(raw)
    saved: dict[str, Any] | None=model.get('_resolved_episode')
    reference=None
    if selection.frame_domain=='pose':
        # Prefer a prepared full source, otherwise a prepared sample. No source is opened here.
        candidates=sorted(st.session_state.get('_pose_replays',{}).items(),key=lambda item:item[0][1]!='full')
        reference=next((m['engine'].index for (mid,_),m in candidates if mid==engine.index.mid and
            m['engine'].sources.get('match',{}).get('sha256')==engine.sources.get('match',{}).get('sha256')),None)
    if reference is not None:reference.unchanged()
    if saved is None or saved['token']!=selection.token or saved.get('reference') is not reference:
        rows,metadata=resolve_episode(engine,selection,source_index=reference)
        origin=st.session_state.get('_moment_origins',{}).get(engine.index.mid)
        if origin and origin['token']==selection.token:metadata['official_moment']=origin
        saved=dict(token=selection.token,rows=rows,metadata=metadata,reference=reference)
        model['_resolved_episode']=saved;model['playback'].playing=False;model['exports']=None
    model['episode_metadata']=saved['metadata']
    st.info(f"Shared episode · period {selection.period} · phase {selection.phase_id} · {selection.frame_domain.upper()} frames [{selection.start_frame}, {selection.end_frame}) · {selection.start_timestamp}–{selection.end_timestamp} · before/after {selection.seconds_before:g}/{selection.seconds_after:g}s")
    for warning in saved['metadata']['warnings']:st.warning(warning)
    st.caption(f"This explorer uses {saved['metadata']['target_frame_domain'].upper()} original frames; {len(saved['rows'])} observations in the selected interval. Converted boundaries do not imply exact XY/pose synchronization.")
    if st.button('Release shared episode',key='release_episode_'+saved['metadata']['target_frame_domain']):
        clear_episode(st.session_state,engine.index.mid);st.rerun()
    return saved['rows']
