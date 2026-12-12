"""Native, match-scoped episode catalogue and explicit indexed explorer handoffs."""
from .navigation_labels import section_label
import time
from typing import Any

import plotly.graph_objects as go
import streamlit as st

from .catalog import local_path
from .episode_catalog import episode_summary, selected_timeline, selection_for_episode
from .episode_exports import export_episodes
from .episode_filters import QUICK_FILTERS, SORTS, default_filters, filtered_catalog, quick_counts, page_rows, neighbor
from .episode_runtime import EpisodeCatalog, window_details, digest
from .episode_selection import publish_episode, clear_episode
from .guided_ui import sharing_note
from .replay_playback import Playback

VIEW = 'Tactical Episode Explorer — F2.3'


def state_for(mid):
    return st.session_state.setdefault('_tactical', {}).setdefault(mid, dict(
        filters=default_filters(), selected=None, before=5.0, after=5.0, epoch=0, windows={}, exports=None))


def request_view(name):
    st.session_state['_requested_explorer_view'] = name


def open_defensive_shape(mid, state, row):
    publish_episode(st.session_state, selection_for_episode(row, state['before'], state['after']))
    st.session_state['_requested_defensive_shape'] = True


def choose(mid, episode_id):
    state = state_for(mid); state['selected'] = episode_id; state['windows'] = {}; state['exports'] = None
    st.session_state[f'episode_choice_{mid}'] = episode_id


def move(mid, delta):
    state = state_for(mid)
    target = neighbor(state.get('filtered', []), state['selected'], delta)
    if target:
        choose(mid, target['episode_id'])
        publish_episode(st.session_state, selection_for_episode(target, state['before'], state['after']))


def clear(mid):
    clear_episode(st.session_state, mid); choose(mid, None)


def explorer_toolbar(mid):
    """Available even before an engine opens, so a missing product never traps navigation."""
    readiness = st.session_state.get('_readiness_origins', {}).get(mid)
    if readiness:
        from .episode_selection import parse_selection
        shared = st.session_state.get('_episode_selections', {}).get(mid)
        if shared and parse_selection(shared).token == readiness.get('navigation_token'):
            from .readiness_ui import request_readiness
            st.button('Back to Defensive Readiness', on_click=request_readiness, args=(mid,), key='back_readiness')
    recovery = st.session_state.get('_recovery_origins', {}).get(mid)
    if recovery:
        from .episode_selection import parse_selection
        shared_recovery = st.session_state.get('_episode_selections', {}).get(mid)
        if shared_recovery and parse_selection(shared_recovery).token == recovery.get('navigation_token'):
            from .recovery_ui import request_recovery
            st.caption('Defensive Recovery Candidate · '+recovery['episode']['id']+' · geometric criterion only')
            st.button('Back to Defensive Recovery', on_click=request_recovery, args=(mid,), key='back_recovery')
    state = st.session_state.get('_tactical', {}).get(mid)
    origin = st.session_state.get('_defensive_origins', {}).get(mid)
    if origin:
        from .episode_selection import parse_selection
        shared = st.session_state.get('_episode_selections', {}).get(mid)
        if shared and parse_selection(shared).token == origin.get('navigation_token'):
            from .breakdown_ui import request_breakdown, navigate_origin
            with st.container(horizontal=True):
                st.caption('Derived Breakdown Candidate · '+origin['episode']['id']+' · not an official phase')
                st.button('Back to Defensive Breakdown', on_click=request_breakdown, args=(mid,), key='back_breakdown')
                if st.session_state.get('_active_view') == 'Match Replay — F2.1':
                    if st.button('Open candidate in Defensive Shape', key='replay_candidate_shape'):
                        try: navigate_origin(mid); st.rerun()
                        except (OSError, ValueError, KeyError) as exc: st.error(str(exc))
    if state is None:
        st.button('Open tactical episode catalog', on_click=request_view, args=(VIEW,), key='open_catalog_link')
        return
    with st.container(horizontal=True):
        st.button('Back to episode catalog', on_click=request_view, args=(VIEW,), key='back_catalog')
        rows = state.get('filtered', [])
        for label, delta in [('Previous episode', -1), ('Next episode', 1)]:
            st.button(label, disabled=neighbor(rows, state['selected'], delta) is None,
                      on_click=move, args=(mid, delta), key='explorer_'+str(delta))
        st.button('Clear episode selection', on_click=clear, args=(mid,), key='explorer_clear')


def reset(mid):
    state = state_for(mid); state['filters'] = default_filters(); state['epoch'] += 1; state['exports'] = None


def filters_ui(mid, state, rows):
    config = state['filters']; prefix = f'tactical_{mid}_{state["epoch"]}_'
    counts = quick_counts(rows)
    config['quick'] = st.selectbox('Quick filter', list(QUICK_FILTERS),
        index=list(QUICK_FILTERS).index(config['quick']), format_func=lambda v: f'{v} ({counts[v]})',
        key=prefix+'quick', persist_state='session')
    with st.expander(section_label('F2.3.2.1'), expanded=False):
        st.caption('No quality cutoff is active by default. Unknown values are separate from measured zero.')
        columns = st.columns(3)
        for i, (field, label) in enumerate([('defending_team', 'Defending team'), ('period', 'Period'),
                ('defensive_phase', 'Defensive category'), ('offensive_phase', 'Offensive category'), ('qc_status', 'Quality status')]):
            options = sorted({r[field] for r in rows if r[field] is not None}, key=str)
            if any(r[field] is None for r in rows): options.append(None)
            with columns[i % 3]:
                config['categories'][field] = st.multiselect(label, options,
                    default=[v for v in config['categories'].get(field, []) if v in options],
                    format_func=lambda v: 'Unknown' if v is None else str(v), key=prefix+field, persist_state='session')
        for field, label in [('duration_seconds', 'Duration (seconds)'), ('xy_coverage', 'XY coverage'),
                             ('detection_coverage', 'Detection coverage'), ('pose_coverage', 'Pose coverage'), ('ball_coverage', 'Ball coverage')]:
            saved = config['ranges'].get(field, {})
            enabled = st.checkbox('Filter '+label, value=saved.get('enabled', False), key=prefix+field+'_enabled', persist_state='session')
            rule: dict[str, Any] = dict(saved, enabled=enabled)
            if enabled:
                cols = st.columns(3); upper = 86400.0 if field == 'duration_seconds' else 1.0
                with cols[0]: rule['min'] = st.number_input('Minimum '+label, min_value=0.0, max_value=upper, value=float(saved.get('min', 0)), key=prefix+field+'_min', persist_state='session')
                with cols[1]: rule['max'] = st.number_input('Maximum '+label, min_value=0.0, max_value=upper, value=float(saved.get('max', upper)), key=prefix+field+'_max', persist_state='session')
                with cols[2]: rule['include_unknown'] = st.checkbox('Include unknown '+label, value=saved.get('include_unknown', True), key=prefix+field+'_unknown', persist_state='session')
                if rule['min'] > rule['max']: st.warning('Minimum exceeds maximum; only explicitly included unknowns can match.')
            config['ranges'][field] = rule
        cols = st.columns(4)
        choices = ['Any', 'Available', 'Unavailable', 'Unknown']
        for i, (field, label) in enumerate([('ball_available', 'Ball availability'), ('pose_available', 'Pose availability'),
                                           ('epv_available', 'EPV availability'), ('pressure_available', 'Pressure availability')]):
            with cols[i]: config['availability'][field] = st.selectbox(label, choices,
                index=choices.index(config['availability'].get(field, 'Any')), key=prefix+field, persist_state='session')
        st.button('Reset filters', on_click=reset, args=(mid,))
    cols = st.columns(3)
    with cols[0]: config['sort'] = st.selectbox('Sort episodes', list(SORTS), index=list(SORTS).index(config['sort']), key=prefix+'sort', persist_state='session')
    with cols[1]: config['descending'] = st.checkbox('Descending order', value=config['descending'], key=prefix+'descending', persist_state='session')
    with cols[2]: size = st.selectbox('Rows per page', [10, 25, 50], index=1, key=prefix+'size', persist_state='session')
    return config, size


def timeline_figure(row, timeline):
    figure = go.Figure()
    figure.add_trace(go.Scatter(x=[row['start_seconds'], row['end_seconds']], y=['Official phase']*2,
                               mode='lines+markers', line=dict(width=9), name='Original phase'))
    for family in ('xy', 'pose_full', 'pose_sample'):
        for b in timeline.get(family, []):
            start = b['bin_start_seconds']; count = b.get('frames')
            color = {'xy': '#60a5fa', 'pose_full': '#c084fc', 'pose_sample': '#fbbf24'}[family]
            if count is None or count == 0: color = '#737373'
            figure.add_trace(go.Scatter(x=[start, start+b['bin_seconds']], y=[family+' bins']*2,
                mode='lines', line=dict(width=7, color=color), showlegend=False,
                text=[f'Whole original bin: {count} frames; usable={b.get("usable_fraction")}; pose containers={b.get("with_joints")}']*2,
                hovertemplate='%{text}<extra></extra>'))
    from .contextual_contracts import clock_seconds
    for category, events in [('Event starts', timeline.get('events', []))]:
        if events: figure.add_trace(go.Scatter(x=[clock_seconds(e['time_start']) for e in events], y=[category]*len(events),
            text=[f'{e["event_type"]} · {e["event_id"]}' for e in events], mode='markers', name=category))
    for label, field in [('EPV at event start', 'has_epv'), ('Pressure at event start', 'has_pressure')]:
        points = [e for e in timeline.get('associations', []) if e.get('endpoint') == 'start' and e.get(field) is True]
        if points: figure.add_trace(go.Scatter(x=[e['reference_time_seconds'] for e in points], y=[label]*len(points),
            mode='markers', text=[e['event_id'] for e in points], name=label))
    conflicts = [e for e in timeline.get('associations', []) if e.get('time_references_consistent') is False]
    if conflicts: figure.add_trace(go.Scatter(x=[e['reference_time_seconds'] for e in conflicts], y=['Temporal warnings']*len(conflicts),
        mode='markers', marker=dict(color='#c2410c', symbol='x'), text=[str(e.get('event_id')) for e in conflicts], name='Temporal warnings'))
    figure.update_layout(height=250, margin=dict(l=5, r=5, t=10, b=5), xaxis_title='Original match clock (seconds), selected period only',
                         showlegend=False, uirevision=row['episode_id'])
    return figure


def open_explorer(runtime, state, row, domain):
    selection = selection_for_episode(row, state['before'], state['after'])
    engine = runtime.engine(domain); rows, details = window_details(engine, selection)
    state['windows'][domain] = details
    if not rows: raise ValueError('No original frames in this prepared source and episode; selection remains in catalog')
    publish_episode(st.session_state, selection)
    if domain == 'xy':
        models = st.session_state.setdefault('_replays', {}); key = runtime.mid
    else:
        models = st.session_state.setdefault('_pose_replays', {}); key = (runtime.mid, domain)
        st.session_state[f'pose_source_{runtime.mid}'] = domain
    if key not in models or models[key]['engine'] is not engine:
        models[key] = dict(engine=engine, playback=Playback(nominal_rate=10 if domain == 'xy' else 25),
                           position=0, signature=None, exports=None, camera_revision=0)
    models[key]['playback'].playing = False; models[key].pop('handoff', None)
    request_view('Match Replay — F2.1' if domain == 'xy' else 'Body Pose Explorer — F2.2')


def render_tactical(mid, manifest, tree, root):
    st.subheader(section_label('F2.3'))
    st.caption('One episode per official phase · descriptive data availability · Eligibility: Unverified')
    state = state_for(mid)
    ready = all((p := local_path(mid, k, manifest, root)) and p.is_file() for k in ('match', 'phases'))
    if st.button('Open local episode catalog', disabled=not ready, type='primary'):
        try:
            with st.spinner('Verifying local sources and reusing historical reports...'):
                runtime = EpisodeCatalog(mid, manifest, tree, root)
            state['runtime'] = runtime; state['exports'] = None; state['windows'] = {}
        except (OSError, ValueError, KeyError) as exc: st.error(f'Catalog unavailable: {exc}')
    if st.button('Open catalog for Defensive Shape', disabled=not ready,
                 help='Verify existing XY/context inputs and reuse the catalog. Body Pose is not opened.'):
        try:
            from .managed_runtime import ManagedShapeRuntime as ShapeRuntime
            with st.spinner('Opening the XY-only catalog session...'):
                runtime = ShapeRuntime(mid, manifest, tree, root, catalog_pin=st.session_state.get('_catalog_pin'))
            state['runtime'] = runtime; state['exports'] = None; state['windows'] = {}
            shape = st.session_state.setdefault('_shapes', {}).setdefault(mid, {})
            shape['runtime'] = runtime; shape.pop('bundle', None); shape.pop('exports', None)
        except (OSError, ValueError, KeyError) as exc: st.error(f'XY catalog unavailable: {exc}')
    if 'runtime' not in state:
        st.info('Local match metadata and phases are required. Opening verifies local sources once; no download or quality analysis runs.')
        return
    runtime = state['runtime']
    try: runtime.unchanged()
    except (OSError, ValueError) as exc: st.error(str(exc)); return
    from .breakdown_ui import derived_catalog
    derived_catalog(mid)
    st.markdown('### '+section_label('F2.3.2'))
    catalog = runtime.data; rows = catalog['episodes']
    for notice in runtime.notices: st.caption(notice)
    config, size = filters_ui(mid, state, rows)
    started = time.perf_counter(); filtered = filtered_catalog(rows, config); state['filtered'] = filtered
    state['filter_seconds'] = time.perf_counter()-started
    st.caption(f'{len(filtered)} of {len(rows)} official phases · quick-filter counts describe the whole catalog before advanced filters')
    if not filtered:
        st.info('No episodes match these filters. No fallback category was selected. Reset or adjust filters to continue.')
    else:
        page = st.selectbox('Catalog page', list(range((len(filtered)-1)//size+1)), format_func=lambda p: str(p+1), key=f'episode_page_{mid}_{len(filtered)}_{size}')
        visible, _ = page_rows(filtered, page, size)
        columns = ['episode_id', 'period', 'start_timestamp', 'duration_seconds', 'defending_team', 'defensive_phase',
                   'xy_coverage', 'detection_coverage', 'pose_available', 'qc_status']
        st.dataframe([{k: r[k] for k in columns} for r in visible], hide_index=True, width='stretch',
                     column_config={'episode_id': 'Episode ID', 'period': 'Period', 'start_timestamp': 'Start',
                        'duration_seconds': st.column_config.NumberColumn('Duration (s)', format='%.2f'),
                        'defending_team': 'Defender', 'defensive_phase': 'Defensive phase',
                        'xy_coverage': st.column_config.NumberColumn('XY coverage', format='%.3f'),
                        'detection_coverage': st.column_config.NumberColumn('Detection coverage', format='%.3f'),
                        'pose_available': 'Pose available', 'qc_status': 'QC status'},
                     alt='Paginated official phases with unknown values separate from zero')
        options = [r['episode_id'] for r in filtered]; lookup = {r['episode_id']: r for r in filtered}
        key = f'episode_choice_{mid}'
        if st.session_state.get(key) not in options: st.session_state[key] = None
        selected = st.selectbox('Select episode', options, index=None, key=key, persist_state='session',
            format_func=lambda v: f'Phase {lookup[v]["phase_id"]} · P{lookup[v]["period"]} · {lookup[v]["start_timestamp"]} · {lookup[v]["defensive_phase"]}')
        if selected != state.get('_last_choice'):
            state['selected'] = selected; state['_last_choice'] = selected; state['windows'] = {}; state['exports'] = None
    row = next((r for r in rows if r['episode_id'] == state['selected']), None)
    with st.container(horizontal=True):
        for label, delta in [('Previous episode', -1), ('Next episode', 1)]:
            st.button(label, disabled=neighbor(filtered, state['selected'], delta) is None, on_click=move, args=(mid, delta))
        st.button('Clear episode selection', on_click=clear, args=(mid,))
    if row is not None:
        render_summary(runtime, state, row)
    else:
        st.caption('No local episode selected. ' + sharing_note(None, st.session_state.get('_episode_selections', {}).get(mid)))
    export_signature = digest(dict(filters=config, selected=state['selected'], before=state['before'],
                                   after=state['after'], windows=state['windows']))
    if state.get('export_signature') != export_signature: state['exports'] = None
    if st.button('Prepare episode exports'):
        state['exports'] = export_episodes(catalog, filtered, row, config, state['before'], state['after'], root, state['windows'])
        state['export_signature'] = export_signature
    if state['exports']:
        for path in sorted(state['exports'].iterdir()):
            st.download_button('Download '+path.name, path.read_bytes(), file_name=path.name, key='episode_export_'+path.name)
    with st.expander(section_label('F2.3.4')):
        st.json(dict(runtime.metrics, filter_seconds=state['filter_seconds'], source_provenance=catalog['provenance'],
                     product_availability=catalog['availability'], report_provenance=catalog['reports']))


def render_summary(runtime, state, row):
    st.markdown('### '+section_label('F2.3.3'))
    st.markdown(f'**Phase {row["phase_id"]} · period {row["period"]} · {row["defensive_phase"]}**')
    duration = f'{row["duration_seconds"]:g}' if row['duration_seconds'] is not None else 'unknown'
    st.caption(f'Possession: {row["possession_team"]} · defending: {row["defending_team"]} · offensive category: {row["offensive_phase"]} · original duration: {duration} s')
    st.caption(f'Original XY frames [{row["start_frame"]}, {row["end_frame"]}) · {row["start_timestamp"]}–{row["end_timestamp"]} · QC: {row["qc_status"]}')
    st.dataframe([dict(product='XY, all teams', observed=row['xy_available'], expected=row['xy_expected'],
        coverage=row['xy_coverage'], denominator='Original XY slots'),
        dict(product='Usable XY', observed=row['xy_usable'], expected=row['xy_expected'], coverage=row['usable_coverage'], denominator='Original XY slots; player + ball'),
        dict(product='Pose frames ('+str(row['pose_scope'])+')', observed=row['pose_frames'], expected=row['pose_expected'], coverage=row['pose_coverage'], denominator='Whole-phase pose slots'),
        dict(product='Defender pose containers', observed=row['defender_with_joints'], expected=row['defender_pose_observations'], coverage=row['defender_pose_coverage'], denominator='Observed defender player objects')],
        hide_index=True, width='stretch', alt='Selected phase coverage with explicit numerators and denominators')
    availability_labels = {True: 'Available', False: 'Unavailable', None: 'Unknown'}
    st.caption(f'EPV: {availability_labels[row["epv_available"]]} · pressure: {availability_labels[row["pressure_available"]]}. An absent plotted signal does not establish zero without a compatible report.')
    for issue in row['qc_issues']: st.warning(issue)
    cols = st.columns(2)
    for i, field in enumerate(('before', 'after')):
        with cols[i]:
            previous = state[field]
            choice = st.selectbox('Seconds '+field, [0, 2, 3, 5, 10, 'Custom'], index=3,
                                  key=f'episode_margin_{runtime.mid}_{field}', persist_state='session')
            seconds = st.number_input('Custom seconds '+field, min_value=0.0, max_value=600.0, value=float(previous),
                key=f'episode_custom_{runtime.mid}_{field}', persist_state='session') if choice == 'Custom' else float(choice)
            state[field] = seconds
            if previous != seconds: state['windows'] = {}; state['exports'] = None
    local = selection_for_episode(row, state['before'], state['after']) if row['selectable'] else None
    shared = st.session_state.get('_episode_selections', {}).get(runtime.mid)
    st.info(f"Selected locally · {row['episode_id']} · before/after {state['before']:g}/{state['after']:g}s. "
            + sharing_note(local, shared))
    if local:
        st.caption('Select episode and margin edits stay local. Open in Match Replay, Open Defensive Episode Intelligence '
                   'or Open Tactical Workbench publishes this selection. Previous episode and Next episode also share their selection.')
    requested_duration = f'{row["duration_seconds"]+state["before"]+state["after"]:g}' if row['duration_seconds'] is not None else 'unknown'
    st.caption(f'Requested window: {requested_duration} s. Indexed limits still apply (XY 6001 / pose 1501 records); no preview truncation.')
    timeline = selected_timeline(row, runtime.events, runtime.reports, state['before'], state['after'])
    if timeline:
        st.plotly_chart(timeline_figure(row, timeline), width='stretch', key='episode_timeline',
                        alt='Selected official phase, original aggregate availability bins and dynamic event starts')
        st.caption('Bins retain original resolution and whole-bin counts: blue XY, purple full pose, gold sample; grey means zero or unknown (see hover). Overlaps are not apportioned. Missing tracks mean unavailable reports, not zero coverage.')
    with st.expander(section_label('F2.3.3.1')):
        st.json(episode_summary(runtime.data, row, state['before'], state['after']))
        st.json(timeline)
        st.json({k: r['tables'].get('issues', []) for k, r in runtime.reports.items()})
        st.caption('Issue lists above are source-wide report issues. Examples are bounded and do not certify absence in other phases. SCI-001..012 remain open, including SCI-008 sample declared phase versus observed mapping.')
    pose_scope = st.selectbox('Episode pose source', ['full', 'sample'], key=f'episode_pose_scope_{runtime.mid}', persist_state='session')
    with st.container(horizontal=True):
        if st.button('Open Defensive Shape', disabled=not row['selectable'] or 'xy' not in runtime.databases):
            open_defensive_shape(runtime.mid, state, row); st.rerun()
        if st.button('Open Defensive Breakdown', disabled=not row['selectable'] or 'xy' not in runtime.databases, key='official_open_breakdown'):
            from .breakdown_ui import request_breakdown
            request_breakdown(runtime.mid, selection_for_episode(row, state['before'], state['after'])); st.rerun()
        if st.button('Open Defensive Readiness', disabled=not row['selectable'], key='official_open_readiness'):
            from .readiness_ui import request_readiness
            request_readiness(runtime.mid, selection_for_episode(row, state['before'], state['after'])); st.rerun()
        if st.button('Open Defensive Episode Intelligence', disabled=not row['selectable'], key='official_open_intelligence'):
            from .intelligence_navigation import request_intelligence
            request_intelligence(runtime.mid, selection_for_episode(row, state['before'], state['after'])); st.rerun()
        if st.button('Open Tactical Workbench', disabled=not row['selectable'], key='official_open_workbench'):
            from .workbench_navigation import request_workbench
            request_workbench(runtime.mid, selection_for_episode(row,state['before'],state['after']));st.rerun()
        if st.button('Inspect indexed window', disabled=not row['selectable']):
            for domain in ('xy', pose_scope):
                try:
                    _, state['windows'][domain] = window_details(runtime.engine(domain), selection_for_episode(row, state['before'], state['after']))
                except (OSError, ValueError, KeyError) as exc: state['windows'][domain] = dict(unavailable=str(exc))
        for label, domain in [('Open in Match Replay', 'xy'), ('Open in Body Pose Explorer', pose_scope)]:
            if st.button(label, disabled=not row['selectable'] or domain not in runtime.databases):
                try:
                    open_explorer(runtime, state, row, domain); st.rerun()
                except (OSError, ValueError, KeyError) as exc: st.warning(str(exc))
    if pose_scope not in runtime.databases: st.info('Prepared Body Pose source unavailable. This episode remains selectable; no cache is automatically prepared.')
    if state['windows']:
        st.json(state['windows'])
    else: st.caption('Inspect indexed window to verify effective bounds, source/period clipping and internal gaps. Catalogue coverage comes from historical reports, not a new sequence scan.')
