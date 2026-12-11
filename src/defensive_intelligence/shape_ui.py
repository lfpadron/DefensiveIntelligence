"""Explicit selected-episode calculation and lightweight result-only exploration."""
from .navigation_labels import format_navigation, section_label
import time
import base64
import streamlit as st
from .contextual_contracts import EPV_FIELDS, PRESSURE_FIELDS, number
from .episode_selection import EpisodeSelection, parse_selection, publish_episode
from .shape_contracts import ShapeConfig, TEAM_MODES, POPULATIONS, METRICS, UNITS, analyzed_team
from .managed_runtime import ManagedShapeRuntime as ShapeRuntime
from .shape_graphics import shape_svg, temporal_figure, CHARTS, LAYERS, DEFAULT_LAYERS
from .shape_summaries import sensitivity
from .shape_exports import export_shape
from .tactical_ui import explorer_toolbar, request_view, state_for
from .replay_playback import Playback

VIEW = 'Defensive Shape — F3.1'


def chart_select(key, cursor_key, count):
    selection = st.session_state.get(key, {}).get('selection', {}).get('points', [])
    if selection:
        data = selection[-1].get('customdata') or []
        if data and isinstance(data[0], int) and 0 <= data[0] < count:
            st.session_state[cursor_key] = data[0]


def frame_step(key, delta, count):
    st.session_state[key] = min(count-1, max(0, int(st.session_state.get(key, 0))+delta))


def open_replay(mid, runtime):
    st.session_state.setdefault('_replays', {})[mid] = dict(engine=runtime.engine(), playback=Playback(),
        position=0, signature=None, exports=None, camera_revision=0)
    request_view('Match Replay — F2.1')


def custom_interval(runtime, mid):
    with st.expander(section_label('SH.XY'), expanded=False):
        st.caption('Original XY frame IDs and original timestamps. End is exclusive. The shared selection keeps XY and Body Pose domains distinct.')
        periods = [int(p['period']) for p in runtime.xy.index.periods() if p['period'] != 'unassigned']
        with st.form('shape_custom_'+mid):
            cols = st.columns(3)
            with cols[0]: period = st.selectbox('Custom period', periods)
            with cols[1]: first = st.number_input('Start XY frame', min_value=0, value=0, step=1)
            with cols[2]: end = st.number_input('End XY frame (exclusive)', min_value=0, value=1, step=1)
            cols = st.columns(2)
            with cols[0]: start_time = st.text_input('Start timestamp', '00:00:00.0')
            with cols[1]: end_time = st.text_input('End timestamp (exclusive)', '00:00:00.1')
            cols = st.columns(2)
            with cols[0]: before = st.number_input('Custom seconds before', min_value=0.0, max_value=600.0, value=0.0)
            with cols[1]: after = st.number_input('Custom seconds after', min_value=0.0, max_value=600.0, value=0.0)
            if st.form_submit_button('Use custom interval'):
                try:
                    selection = EpisodeSelection(mid, period, None, 'xy', first, end, start_time, end_time, before, after)
                    from .episode_selection import resolve_episode
                    resolve_episode(runtime.xy, selection)
                    publish_episode(st.session_state, selection); st.rerun()
                except (ValueError, OSError) as exc: st.error(str(exc))


def render_shape(mid, manifest, tree, root):
    st.subheader(section_label('F3.1'))
    st.caption('Observed XY geometry · Eligibility: Unverified · compactness does not establish defensive effectiveness')
    explorer_toolbar(mid)
    model = st.session_state.setdefault('_shapes', {}).setdefault(mid, {})
    if st.button('Open local XY inputs', type='primary'):
        try:
            with st.spinner('Verifying existing XY/context sources and index...'):
                model['runtime'] = ShapeRuntime(mid, manifest, tree, root, catalog_pin=st.session_state.get('_catalog_pin'))
            model.pop('bundle', None); model.pop('exports', None)
            # Reuse the existing catalog filters; this runtime only enables XY handoffs.
            tactical = state_for(mid)
            if 'runtime' not in tactical: tactical['runtime'] = model['runtime']
        except (OSError, ValueError, KeyError) as exc: st.error(str(exc))
    runtime = model.get('runtime')
    if runtime is None:
        st.info('Open the existing local XY inputs once, then select a catalog episode or a custom interval. No calculation starts automatically.')
        return
    try: runtime.unchanged()
    except (OSError, ValueError) as exc: st.error(str(exc)); return
    custom_interval(runtime, mid)
    shared = st.session_state.get('_episode_selections', {}).get(mid)
    selection = parse_selection(shared) if shared else None
    if selection:
        st.caption(f'Shared selection: phase {selection.phase_id if selection.phase_id is not None else "custom"} · P{selection.period} · '
            f'{selection.frame_domain.upper()} [{selection.start_frame}, {selection.end_frame}) · '
            f'{selection.start_timestamp}–{selection.end_timestamp} · margins −{selection.seconds_before:g} / +{selection.seconds_after:g} s')
    else: st.info('Choose an episode from the catalog, or publish a custom interval above.')
    cols = st.columns(2)
    with cols[0]: mode = st.selectbox('Analyzed team mode', TEAM_MODES,
        index=None if 'shape_mode_'+mid in st.session_state else 0 if selection and selection.phase_id is not None else 1,
        key='shape_mode_'+mid, persist_state='session')
    if mode is None:
        st.info('Select an analyzed-team mode to continue.'); return
    teams = runtime.xy.teams
    def team_name(v):
        return next((t.get('name') or t.get('short_name') or str(v) for t in teams if t['id'] == v), str(v))
    with cols[1]:
        if mode == TEAM_MODES[1]:
            team = st.selectbox('Analyzed team', [t['id'] for t in teams], format_func=team_name,
                key='shape_team_'+mid, persist_state='session')
        else:
            team = None
            try:
                resolved = analyzed_team(runtime.metadata, runtime.phases, selection, ShapeConfig()) if selection else None
                st.caption('Phase defending team: '+team_name(resolved) if resolved is not None else 'Select an official phase to establish its defending team.')
            except ValueError as exc: st.warning(str(exc))
    config = ShapeConfig(mode, team if mode == TEAM_MODES[1] else None)
    if st.button('Calculate defensive shape', disabled=selection is None, type='primary'):
        try:
            with st.spinner('Calculating the selected original XY interval...'):
                model['bundle'] = runtime.analyze(selection, config)
            model['exports'] = None
        except (OSError, ValueError, KeyError) as exc: st.error(f'Shape calculation unavailable: {exc}')
    bundle = model.get('bundle')
    if bundle is None: return
    if selection is None or bundle['selection'] != selection.__dict__ or bundle['configuration'] != config.plain():
        st.info('Selection or analyzed-team configuration changed. Calculate to show compatible results.'); return
    st.caption(f'Fixed analyzed team: {bundle["analyzed_team"]} · {len(bundle["frames"])} original XY records · '
        f'last calculation access: {runtime.last_access.get("reused") or "computed"}. Consecutive frames are correlated.')
    window = bundle['window']
    if window['effective_start_us'] is not None:
        st.caption(f'Observed interval in P{selection.period}: [{window["effective_start_us"]/1e6:g}, {window["effective_end_us"]/1e6:g}) clock seconds · '
            f'clipped before/after {window["clipped_before_seconds"]:g}/{window["clipped_after_seconds"]:g} s · '
            f'{len(window["internal_gaps"])} internal clock gaps. Bounds do not imply uninterrupted coverage.')
    with st.container(horizontal=True):
        st.button('Open selection in Match Replay', on_click=open_replay, args=(mid, runtime))
        st.button('Return to episode catalog', on_click=request_view, args=('Tactical Episode Explorer — F2.3',))
    population = st.selectbox('Geometry population', POPULATIONS, format_func=lambda v: v.replace('_', ' ').capitalize(),
        key='shape_population_'+mid, persist_state='session')
    st.caption('Detected-only is a diagnostic subset, not an estimate equivalent to the full structure. Roles use explicit metadata; unknown goalkeeper exclusion stays unevaluated.')
    if not bundle['frames']:
        st.warning('No original XY records in this interval. No geometry or zero-valued metrics were invented.')
        result_controls(model, bundle, runtime, root, 0, population, DEFAULT_LAYERS); return
    cursor_key = 'shape_cursor_'+mid+'_'+bundle['cache_key']
    count = len(bundle['frames'])
    if cursor_key not in st.session_state: st.session_state[cursor_key] = 0
    with st.container(horizontal=True, vertical_alignment='bottom'):
        st.button('Previous frame', on_click=frame_step, args=(cursor_key, -1, count), disabled=st.session_state[cursor_key] == 0)
        st.button('Next frame', on_click=frame_step, args=(cursor_key, 1, count), disabled=st.session_state[cursor_key] == count-1)
        cursor = st.number_input('Frame position', min_value=0, max_value=count-1, step=1, key=cursor_key)
    frame = bundle['frames'][cursor]; r = frame['populations'][population]
    st.caption(f'XY frame {frame["frame"]} · original {frame["timestamp"]} · {frame["zone"]} interval · {r["quality"]["included"]} included players')
    panel = st.segmented_control('Shape panel', ['Spatial and temporal', 'Summary', 'Observation sensitivity', 'Context and quality', 'Exports'],
        default='Spatial and temporal', key='shape_panel_'+mid, persist_state='session', format_func=lambda v: format_navigation('Shape panel', v))
    layers = model.get('layers', list(DEFAULT_LAYERS))
    if panel == 'Spatial and temporal':
        columns = st.columns([1, 1])
        with columns[0]:
            layers = st.multiselect('Spatial layers', LAYERS, default=list(DEFAULT_LAYERS), key='shape_layers_'+mid, persist_state='session')
            model['layers'] = layers; start = time.perf_counter()
            svg = shape_svg(bundle, cursor, population, layers)
            st.image('data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode(), width='stretch',
                alt=f'{population} observed XY geometry for frame {frame["frame"]}, with selected spatial layers')
            model['layer_seconds'] = time.perf_counter()-start
            st.caption('Circle: detected · dashed square: extrapolated · diamond: unknown. Cross: centroid. Yellow dashed rectangle; blue hull. X/Y remain original metres.')
            if not r['geometry']: st.info('No evaluable geometry for this frame/population; see quality and metric statuses.')
            st.dataframe([dict(metric=k, value=r['metrics'][k], status=r['statuses'][k], unit=UNITS[k])
                          for k in ('width', 'depth', 'hull_area', 'dispersion_rms')], hide_index=True,
                         alt='Selected-frame geometry values and availability statuses')
        with columns[1]:
            group = st.selectbox('Temporal indicator', list(CHARTS), key='shape_chart_'+mid, persist_state='session')
            aggregation = st.selectbox('Visual aggregation (seconds)', [0, .5, 1, 2, 5, 10],
                format_func=lambda v: 'Original frames' if v == 0 else f'{v:g} s · mean of available observations', key='shape_bin_'+mid, persist_state='session')
            chart_key = 'shape_chart_selection_'+mid
            st.plotly_chart(temporal_figure(bundle, population, group, aggregation, cursor), key=chart_key, width='stretch',
                on_select=lambda: chart_select(chart_key, cursor_key, count), selection_mode='points',
                alt='Gap-preserving temporal geometry with interval boundaries and selected-frame cursor')
            st.caption('Select a plotted point to move the spatial cursor. An aggregate selects its first original frame; hover shows its count and range. Gaps and missing values break lines.')
    elif panel == 'Summary':
        zone = st.selectbox('Summary interval', ['all', 'official', 'before', 'after'])
        st.dataframe([s for s in bundle['summary'] if s['population'] == population and s['zone'] == zone],
            hide_index=True, alt='Descriptive metric summaries, denominators, coverage and linear percentiles')
        st.caption('Population SD; linear percentiles h=(N−1)q. No independent-observation, significance or causal interpretation.')
    elif panel == 'Observation sensitivity':
        base = population.removeprefix('detected_')
        st.dataframe([s for s in sensitivity(frame) if s['population'] == base], hide_index=True,
            alt='All-valid versus detected-only diagnostic differences with status and player counts')
        st.caption('Absolute and relative differences describe selection sensitivity. Zero all-valid denominator makes the relative difference not applicable. This is not ground-truth error.')
    elif panel == 'Context and quality':
        events = frame['context']['events']
        availability = {}
        for name, fields in [('EPV', EPV_FIELDS), ('Pressure', PRESSURE_FIELDS)]:
            present = sum(any(number(e['delivered_fields'].get(k)) is not None for k in fields) for e in events)
            availability[name] = f'{present}/{len(events)} associated event candidates have finite delivered fields' if events else 'No associated event at this frame; availability not evaluated'
        st.caption(' · '.join(f'{k}: {v}' for k, v in availability.items()))
        st.json(dict(quality=r['quality'], tracking_possession=frame['tracking_possession'], tracking_group_team=frame['tracking_group_team'],
            tracking_player_team_inferred=frame['tracking_player_team_inferred'], phase_possession=frame['phase_possession'],
            fixed_analyzed_team=frame['analyzed_team'], ball=frame['ball'], phases=frame['context']['phases'],
            events=frame['context']['events'], issues=frame['issues'], context_warnings=frame['context']['warnings']))
        st.caption('Event endpoints/interior candidates retain F1.3 uncertainty. Delivered EPV/pressure fields are context only, not continuous signals or a relationship with geometry. No OBE position is used.')
        st.dataframe([dict(metric=m, value=r['metrics'][m], unit=UNITS[m], status=r['statuses'][m], denominator=r['denominators'][m]) for m in METRICS],
            hide_index=True, alt='All selected-frame metrics with explicit statuses and denominators')
    elif panel == 'Exports': result_controls(model, bundle, runtime, root, cursor, population, layers)
    with st.expander(section_label('F3.1.6')):
        st.json(dict(window=bundle['window'], sources=bundle['sources'], initial_preparation=runtime.metrics,
            calculation=bundle['performance'], last_access=runtime.last_access, layer_seconds=model.get('layer_seconds'),
            implementation=bundle['identity']['implementation'], catalog_context=bundle['catalog_context']))


def result_controls(model, bundle, runtime, root, cursor, population, layers):
    if st.button('Export selected defensive shape'):
        try:
            runtime.unchanged(); model['exports'] = export_shape(bundle, root, cursor, population, layers)
            model['export_selection'] = dict(frame_index=cursor, population=population, layers=list(layers))
        except (OSError, ValueError) as exc: st.error(str(exc))
    if model.get('exports'):
        st.caption(f'Exported static selection: {model["export_selection"]}. Export again to update it.')
        for path in sorted(model['exports'].iterdir()):
            st.download_button('Download '+path.name, path.read_bytes(), file_name=path.name, key='shape_export_'+path.name)
