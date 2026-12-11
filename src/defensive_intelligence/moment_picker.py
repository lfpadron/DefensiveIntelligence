"""Visible selection of delivered SkillCorner intervals; no inferred importance or metrics."""
from .navigation_labels import section_label
import streamlit as st
from typing import Any

from .contextual_contracts import clock_seconds
from .episode_selection import EpisodeSelection,publish_episode,resolve_episode

GROUPS = {
    'Defensive transitions & quick breaks': ('phase', ('defending_transition','defending_quick_break')),
    'All official phases': ('phase', ()),
    'On-ball engagements': ('event', ('on_ball_engagement',)),
    'Off-ball runs': ('event', ('off_ball_run',)),
    'Player possessions': ('event', ('player_possession',)),
    'Passing options': ('event', ('passing_option',)),
}


def moments(context, group):
    kind,types=GROUPS[group]
    source=context.phases if kind=='phase' else [r for rows in context.events.values() for r in rows]
    result: list[dict[str, Any]]=[]
    for row in source:
        category=row.get('defensive_phase') if kind=='phase' else row.get('event_type')
        start,end=clock_seconds(row.get('time_start')),clock_seconds(row.get('time_end'))
        if not row['interval_valid'] or start is None or end is None or start>end:continue
        if types and category not in types:continue
        result.append(dict(kind=kind,row=row,category=category))
    return sorted(result,key=lambda m:(m['row']['period'],m['row']['frame_start'],m['row'].get('phase_key',m['row'].get('event_key'))))


def selection_for(mid, moment, before=5.0, after=5.0):
    row=moment['row']
    return EpisodeSelection(str(mid),row['period'],row['index'] if moment['kind']=='phase' else None,
        'xy',row['frame_start'],row['frame_end'],row['time_start'],row['time_end'],before,after)


def label(moment, engine):
    row=moment['row'];kind=moment['kind']
    identity=f"Phase {row['index']}" if kind=='phase' else f"Event {row['event_id']}"
    player=engine.players.get(row.get('player_id'),{})
    suffix=(' · '+(player.get('short_name') or player.get('last_name') or str(row['player_id']))) if row.get('player_id') is not None else ''
    return f"P{row['period']} · {row['time_start']}–{row['time_end']} · {identity} · {moment['category'].replace('_',' ')}{suffix}"


def render_moment_picker(model):
    engine=model['engine'];mid=engine.index.mid
    with st.container(border=True):
        st.subheader(section_label('F2.M'))
        st.caption('Select an official phase or event and open its interval with 5 seconds before and after. Shared by Match Replay and Body Pose. Categories are supplied by SkillCorner; no importance score is inferred.')
        group=st.selectbox('Moment list',list(GROUPS),key=f'moment_group_{mid}',persist_state='session')
        cache=model.setdefault('_moment_lists',{})
        if group not in cache:cache[group]=moments(engine.context,group)
        items=cache[group]
        if not items:st.info('No official moments in this category. Try another list.');return
        options=list(range(len(items)))
        selected=st.selectbox('Select moment',options,format_func=lambda i:label(items[i],engine),
            key=f'moment_choice_{mid}_{group}',persist_state='session')
        margins=st.columns(2)
        with margins[0]:
            before=st.number_input('Seconds before moment',min_value=0.0,max_value=30.0,value=5.0,step=1.0,
                key=f'moment_before_{mid}',persist_state='session')
        with margins[1]:
            after=st.number_input('Seconds after moment',min_value=0.0,max_value=30.0,value=5.0,step=1.0,
                key=f'moment_after_{mid}',persist_state='session')
        st.caption(f'{len(items):,} official intervals in this list. Original phase/event frame identifiers use the XY grid (10 Hz).')
        if st.button('Open selected moment',type='primary'):
            try:
                item=items[selected];selection=selection_for(mid,item,before,after)
                rows,_=resolve_episode(engine,selection)
                if not rows:
                    st.warning('This local source has no frames for that moment. For Body Pose, choose full and open its prepared cache; the sample covers only a short interval.')
                    return
                publish_episode(st.session_state,selection)
                st.session_state.setdefault('_moment_origins',{})[mid]=dict(token=selection.token,
                    label=label(item,engine),kind=item['kind'],original=dict(item['row']))
                model.pop('handoff',None);st.rerun()
            except (ValueError,OSError,KeyError) as exc:
                st.warning(f'Cannot open this official interval: {exc}')
        active=st.session_state.get('_moment_origins',{}).get(mid)
        if active:st.caption('Active moment: '+active['label'])
