"""Explicit F3.2 controls and result-only exploration, with durable shared state."""
from .navigation_labels import format_navigation, section_label
import base64
import json
from dataclasses import asdict
import time
import streamlit as st
from .breakdown_contracts import BreakdownConfig, ReferenceConfig, Threshold, INDICATORS, REFERENCE_MODES, from_plain
from .managed_runtime import VerifiedBreakdownRuntime as BreakdownRuntime
from .breakdown_exports import export_breakdown
from .breakdown_graphics import timeline_figure, catalog_rows
from .breakdown_navigation import publish_for_view, restore_parent, shape_view
from .defensive_contracts import envelope
from .episode_selection import parse_selection, publish_episode
from .shape_contracts import ShapeConfig, TEAM_MODES, POPULATIONS, UNITS, analyzed_team
from .shape_graphics import shape_svg, DEFAULT_LAYERS, LAYERS
from .shape_ui import custom_interval, chart_select, open_replay
from .tactical_ui import explorer_toolbar, state_for, request_view

VIEW = 'Defensive Breakdown — F3.2'


def model_for(mid):
    return st.session_state.setdefault('_breakdowns', {}).setdefault(mid, dict(sets={}, epoch=0, exports=None))


def request_breakdown(mid, selection=None):
    if selection is not None: publish_episode(st.session_state, selection)
    st.session_state['_requested_defensive_breakdown'] = True


def reset_parameters(mid):
    model = model_for(mid); model['epoch'] += 1; model.pop('defaults', None)


def choose_candidate(mid, prefix):
    selected = st.session_state.get(prefix+'_candidate')
    candidate = next((c for c in model_for(mid)['result']['candidates'] if c['candidate_id'] == selected), None)
    if candidate is not None: st.session_state[prefix+'_cursor'] = candidate['start_index']


def activate(mid, key):
    model = model_for(mid); saved = model['sets'][key]
    model['result'] = saved['result']; model['bundle'] = saved['bundle']; model['exports'] = None
    model['defaults'] = saved['result']['configuration']; model['epoch'] += 1
    model['selected_candidate'] = None
    restore_parent(st.session_state, mid, saved['result'])
    st.session_state['breakdown_mode_'+mid] = saved['bundle']['configuration']['team_mode']
    if saved['bundle']['configuration']['team_id'] is not None:
        st.session_state['breakdown_team_'+mid] = saved['bundle']['configuration']['team_id']
    request_breakdown(mid)


def parameter_form(mid):
    model = model_for(mid); defaults = from_plain(model['defaults']) if model.get('defaults') else BreakdownConfig()
    p = f'bcfg_{mid}_{model["epoch"]}_'
    st.button('Reset exploration parameters', on_click=reset_parameters, args=(mid,))
    st.caption('Exploratory settings; no scientifically validated thresholds. All enabled absolute/relative criteria must hold per indicator. No weighted composite score.')
    with st.form(p+'form'):
        cols = st.columns(3)
        with cols[0]: population = st.selectbox('Analysis population', POPULATIONS, index=POPULATIONS.index(defaults.population), key=p+'population',
            format_func=lambda v: v.replace('_', ' ').capitalize())
        with cols[1]: mode = st.selectbox('Temporal reference', REFERENCE_MODES, index=REFERENCE_MODES.index(defaults.reference.mode), key=p+'reference',
            format_func=lambda v: {'fixed': 'Fixed before episode', 'rolling': 'Rolling retrospective median', 'selected': 'Selected retrospective interval'}[v])
        with cols[2]: window = st.number_input('Reference window (seconds)', min_value=.1, max_value=600.0, value=float(defaults.reference.window_seconds), step=.1, key=p+'window')
        st.caption('Window scenarios: 1 / 3 / 5 s. Fixed and selected references evaluate only after the reference ends. Reference data must fit inside the selected margins; no extra observations are fetched.')
        cols = st.columns(4)
        with cols[0]: a = st.number_input('Selected reference start offset (s)', value=float(defaults.reference.start_offset), key=p+'a')
        with cols[1]: b = st.number_input('Selected reference end offset (s)', value=float(defaults.reference.end_offset), key=p+'b')
        with cols[2]: minimum = st.number_input('Minimum reference frames', min_value=1, value=defaults.reference.min_frames, step=1, key=p+'min_frames')
        with cols[3]: coverage = st.number_input('Minimum reference coverage', min_value=0.0, max_value=1.0, value=defaults.reference.min_coverage, step=.1, key=p+'coverage')
        # All threshold controls remain available inside one form: changing indicators
        # cannot produce missing controls before the next submitted run.
        metrics = st.multiselect('Detection indicators', list(INDICATORS), default=[t.indicator for t in defaults.thresholds], format_func=lambda v: INDICATORS[v], key=p+'metrics')
        style = st.selectbox('Threshold criteria', ['Relative', 'Absolute', 'Both'],
            index=2 if any(t.absolute is not None and t.relative is not None for t in defaults.thresholds) else 1 if all(t.relative is None for t in defaults.thresholds) else 0,
            key=p+'style')
        relative = st.number_input('Relative increase (%)', min_value=0.0,
            value=100*next((t.relative for t in defaults.thresholds if t.relative is not None), .2), step=10.0, key=p+'relative')
        st.caption('Relative scenarios: 10 / 20 / 30 / 50%. Absolute thresholds below use each metric’s original unit; unused indicators are ignored.')
        with st.expander(section_label('F3.2.6'), expanded=False):
            absolute = {}
            for metric in INDICATORS:
                initial = next((t.absolute for t in defaults.thresholds if t.indicator == metric and t.absolute is not None), 0.0)
                absolute[metric] = st.number_input(INDICATORS[metric]+f' threshold ({UNITS[metric]})', min_value=0.0, value=float(initial), key=p+'abs_'+metric)
        cols = st.columns(3)
        with cols[0]: rule = st.selectbox('Indicator combination', ['ANY', 'ALL'], index=0 if defaults.combination == 'ANY' else 1, key=p+'rule')
        with cols[1]: persistence = st.number_input('Minimum persistence (seconds)', min_value=0.0, value=float(defaults.persistence_seconds), step=.5, key=p+'persistence')
        with cols[2]: separation = st.number_input('Minimum candidate separation (seconds)', min_value=0.0, value=float(defaults.separation_seconds), step=.1, key=p+'separation')
        submitted = st.form_submit_button('Detect breakdown candidates', type='primary')
    if not submitted: return None
    return BreakdownConfig(population, ReferenceConfig(mode, window, a, b, minimum, coverage),
        tuple(Threshold(m, absolute[m] if style != 'Relative' else None, relative/100 if style != 'Absolute' else None) for m in metrics), rule, persistence, separation)


def navigate(mid, target, candidate):
    model = model_for(mid); result, bundle, service = model['result'], model['bundle'], model['runtime']
    selection = publish_for_view(st.session_state, model, result, candidate, model.get('before', 0.0), model.get('after', 0.0))
    if target == 'replay': open_replay(mid, service.shape)
    elif target == 'shape':
        view = shape_view(bundle, selection, service.shape)
        st.session_state.setdefault('_shapes', {}).setdefault(mid, {}).update(runtime=service.shape, bundle=view, exports=None)
        st.session_state['shape_mode_'+mid] = TEAM_MODES[1]; st.session_state['shape_team_'+mid] = result['analyzed_team']
        st.session_state['_requested_defensive_shape'] = True
    else:
        # Routing only. No Pose object, archive or cache is opened here.
        request_view('Body Pose Explorer — F2.2')


def navigate_origin(mid):
    model = model_for(mid); origin = st.session_state['_defensive_origins'][mid]
    saved = model['sets'].get(origin['analysis_identity'])
    if saved is None: raise ValueError('Originating breakdown analysis unavailable in this session')
    model.update(result=saved['result'], bundle=saved['bundle'])
    candidate = next(c for c in model['result']['candidates'] if c['candidate_id'] == origin['episode']['id'])
    navigate(mid, 'shape', candidate)


def derived_catalog(mid):
    """Show only already-executed sets, separately from the official phase catalog."""
    model = model_for(mid)
    st.markdown('### '+section_label('F2.3.1'))
    st.caption('Separate from Official SkillCorner Phases. Only explicitly executed analyses are listed; no whole-match detection runs here.')
    if not model['sets']:
        st.info('No breakdown analysis has been executed in this session. Open Defensive Breakdown to detect candidates or load a saved analysis.')
        st.button('Open Defensive Breakdown', on_click=request_breakdown, args=(mid,), key='derived_open_empty')
        return
    options = list(model['sets'])
    key = st.selectbox('Executed breakdown analysis', options, format_func=lambda k: f'P{model["sets"][k]["result"]["selection"]["period"]} · parent phase {model["sets"][k]["result"]["selection"]["phase_id"]} · {model["sets"][k]["result"]["summary"]["candidates"]} candidates · {k[:10]}',
        key='derived_set_'+mid, persist_state='session')
    r = model['sets'][key]['result']; st.dataframe(catalog_rows(r), hide_index=True, alt='Already executed derived breakdown candidates; official phases unchanged')
    if not r['candidates']: st.info(r['summary']['status'].replace('_', ' '))
    st.button('Review derived analysis', on_click=activate, args=(mid, key))


def render_breakdown(mid, manifest, tree, root):
    st.subheader(section_label('F3.2'))
    st.caption('Defensive Breakdown Candidates · observed geometry, not confirmed tactical errors · Eligibility: Unverified')
    explorer_toolbar(mid); model = model_for(mid)
    existing = st.session_state.get('_shapes', {}).get(mid, {}).get('runtime')
    if model.get('runtime') is None and existing is not None: model['runtime'] = BreakdownRuntime(existing)
    if st.button('Open local XY inputs', key='breakdown_open_xy', type='primary'):
        try:
            from .managed_runtime import ManagedShapeRuntime as ShapeRuntime
            shape = ShapeRuntime(mid, manifest, tree, root, catalog_pin=st.session_state.get('_catalog_pin')); model['runtime'] = BreakdownRuntime(shape)
            # A newly verified source set must not display a result from an older
            # runtime, even when match/selection/configuration happen to match.
            for field in ('result', 'bundle', 'saved', 'saved_labels'): model.pop(field, None)
            model['sets'] = {}; model['exports'] = None
            st.session_state.setdefault('_shapes', {}).setdefault(mid, {})['runtime'] = shape
            state_for(mid)['runtime'] = shape
        except (OSError, ValueError, KeyError) as exc: st.error(str(exc))
    service = model.get('runtime')
    if service is None:
        st.info('Open existing local XY inputs or use the XY-only tactical catalog. Detection is explicit and bounded by your episode selection.'); return
    try: service.shape.unchanged()
    except (OSError, ValueError) as exc: st.error(str(exc)); return
    saved_controls(mid, service)
    custom_interval(service.shape, mid)
    shared = st.session_state.get('_episode_selections', {}).get(mid)
    selection = parse_selection(shared) if shared else None
    origin = st.session_state.get('_defensive_origins', {}).get(mid)
    if selection and origin and origin.get('navigation_token') == selection.token and model.get('result', {}).get('cache_key') == origin['analysis_identity']:
        st.caption('Shared navigation currently points to a derived candidate. Detection settings below retain its parent analysis interval.')
        selection = parse_selection(model['result']['selection'])
    if selection is None:
        st.info('Select an official episode in the tactical catalog, or publish a custom XY interval above.'); return
    st.caption(f'Analysis selection · phase {selection.phase_id if selection.phase_id is not None else "custom/derived"} · P{selection.period} · XY [{selection.start_frame}, {selection.end_frame}) · margins −{selection.seconds_before:g} / +{selection.seconds_after:g} s')
    cols = st.columns(2)
    with cols[0]: mode = st.selectbox('Analyzed team mode', TEAM_MODES, index=0 if selection.phase_id is not None else 1, key='breakdown_mode_'+mid, persist_state='session')
    with cols[1]:
        team = None
        if mode == TEAM_MODES[1]:
            team = st.selectbox('Analyzed team', [t['id'] for t in service.shape.xy.teams],
                format_func=lambda v: next((t.get('name') or str(v) for t in service.shape.xy.teams if t['id'] == v), str(v)), key='breakdown_team_'+mid, persist_state='session')
        else:
            try: st.caption('Fixed phase defending team: '+str(analyzed_team(service.shape.metadata, service.shape.phases, selection, ShapeConfig())))
            except ValueError as exc: st.warning(str(exc))
    team_config = ShapeConfig(mode, team)
    try:
        config = parameter_form(mid)
        if config is not None:
            with st.spinner('Reusing selected XY metrics and detecting exploratory candidates...'):
                result = service.analyze(selection, team_config, config)
            model.update(result=result, bundle=service.bundle, exports=None, selected_candidate=None)
            model['defaults'] = config.plain()
            model['sets'][result['cache_key']] = dict(result=result, bundle=service.bundle)
    except (OSError, ValueError, KeyError) as exc: st.error(f'Breakdown analysis unavailable: {exc}')
    result = model.get('result')
    if result is None: return
    if result['selection'] != asdict(selection) or model['bundle']['configuration'] != team_config.plain():
        st.info('The selection or analyzed team differs from the saved result. Detect explicitly to analyze it; previous analyses remain available in the derived catalog.'); return
    render_result(mid, model, root)


def saved_controls(mid, service):
    with st.expander(section_label('F3.2.5')):
        model = model_for(mid)
        if st.button('List saved analyses', key='breakdown_list_saved'):
            model['saved'] = service.saved()
            labels = {}
            for key in model['saved']:
                identity = json.loads((service.root/'derived'/'defensive-breakdown'/key/'manifest.json').read_text(encoding='utf-8'))['identity']
                c = identity['configuration']; s = identity['selection']
                labels[key] = f'P{s["period"]} · phase {s["phase_id"]} · {c["population"]} · {len(c["thresholds"])} indicators · {c["reference"]["mode"]} {c["reference"]["window_seconds"]:g}s · {key[:10]}'
            model['saved_labels'] = labels
        options = model.get('saved', [])
        if options:
            key = st.selectbox('Saved analysis identity', options, format_func=lambda k: model.get('saved_labels', {}).get(k, k), key='breakdown_saved_'+mid)
            if st.button('Load saved analysis'):
                try:
                    result = service.load(key)
                    model['sets'][key] = dict(result=result, bundle=service.bundle)
                    activate(mid, key); st.rerun()
                except (OSError, ValueError, KeyError) as exc: st.error(str(exc))


def render_result(mid, model, root):
    result = model['result']; summary = result['summary']; population = result['configuration']['population']
    st.markdown('### '+section_label('F3.2.7'))
    st.caption(f'{summary["candidates"]} candidates · {summary["evaluable"]}/{summary["records"]} evaluable original records · fixed team {result["analyzed_team"]} · {population.replace("_", " ")}')
    st.caption('Displayed results use the last executed configuration. Parameter edits take effect only when Detect breakdown candidates is submitted. Supported duration excludes unknown terminal time.')
    if summary['status'] == 'NOT_EVALUATED': st.warning('Analysis not evaluable: insufficient references or observations. This does not establish absence of candidates.')
    elif not result['candidates']: st.info('No candidates under this configuration among evaluable observations.')
    rows = catalog_rows(result)
    cols = st.columns(3)
    with cols[0]: indicator_filter = st.selectbox('Candidate indicator filter', ['All', *[t['indicator'] for t in result['configuration']['thresholds']]], key='breakdown_filter_'+mid, persist_state='session')
    with cols[1]: ending = st.selectbox('Candidate end filter', ['All', 'Known end', 'Unknown end'], key='breakdown_end_'+mid, persist_state='session')
    with cols[2]: sort = st.selectbox('Candidate sort', ['Start time', 'Supported duration descending'], key='breakdown_sort_'+mid, persist_state='session')
    candidates = [c for c in result['candidates'] if (indicator_filter == 'All' or indicator_filter in c['triggering_indicators'])
        and (ending == 'All' or c['end_known'] == (ending == 'Known end'))]
    candidates.sort(key=lambda c: c['start_us'] if sort == 'Start time' else -c['supported_seconds'])
    lookup = {c['candidate_id']: c for c in candidates}; by_id = {r['candidate_id']: r for r in rows}
    st.dataframe([by_id[c['candidate_id']] for c in candidates], hide_index=True, alt='Filtered geometric candidate catalog with per-indicator peak units and observation warnings')
    candidate = None; prefix = 'breakdown_'+mid+'_'+result['cache_key'][:12]
    if candidates:
        from .guided_ui import candidate_labels, candidate_note
        labels, uncertain = candidate_labels(candidates)
        chosen = st.selectbox('Select breakdown candidate', list(lookup), key=prefix+'_candidate', persist_state='session', format_func=labels.__getitem__,
            on_change=choose_candidate, args=(mid, prefix))
        st.caption(candidate_note(chosen, uncertain))
        candidate = lookup[chosen]; model['selected_candidate'] = chosen
        cols = st.columns(2)
        with cols[0]: model['before'] = st.number_input('Candidate seconds before', min_value=0.0, value=0.0, step=1.0, key=prefix+'_before', persist_state='session')
        with cols[1]: model['after'] = st.number_input('Candidate seconds after', min_value=0.0, value=0.0, step=1.0, key=prefix+'_after', persist_state='session')
        st.caption('Candidate margins must remain inside the analyzed parent selection. The official catalog margins are preserved separately.')
        with st.container(horizontal=True):
            for label, target in [('Open in Match Replay', 'replay'), ('Open Defensive Shape', 'shape'), ('Open in Body Pose Explorer', 'pose')]:
                available = target != 'pose' or any(k[0] == mid for k in st.session_state.get('_pose_replays', {}))
                if st.button(label, disabled=not available, key=prefix+'_'+target):
                    try: navigate(mid, target, candidate); st.rerun()
                    except (OSError, ValueError, KeyError) as exc: st.error(str(exc))
        st.caption('Body Pose navigation is available only for an already-open explorer. F3.2 never opens Pose files or prepares its cache.')
        if st.button('Open Defensive Readiness', key='breakdown_open_readiness'):
            from .readiness_ui import request_readiness
            request_readiness(mid, result['selection'], candidate_id=chosen, parent=result); st.rerun()
        if st.button('Open Defensive Recovery', key='breakdown_open_recovery'):
            try:
                from .recovery_ui import open_from_breakdown
                open_from_breakdown(mid, chosen); st.rerun()
            except (OSError, ValueError, KeyError) as exc: st.error(str(exc))
    elif result['candidates']: st.info('No candidates match these display filters.')
    st.button('Back to Tactical Episode Explorer', on_click=request_view, args=('Tactical Episode Explorer — F2.3',))
    panel = st.segmented_control('Breakdown panel', ['Timeline and space', 'Evidence and quality', 'Context', 'Exports'], default='Timeline and space', key='breakdown_panel_'+mid, persist_state='session', format_func=lambda v: format_navigation('Breakdown panel', v))
    if panel == 'Timeline and space': spatial_temporal(mid, model, result, candidate, prefix)
    elif panel == 'Evidence and quality':
        st.json(result['summary']); st.json(candidate if candidate else {})
        st.dataframe([dict(frame=q['frame'], included=q['included'], detected=q['detected'], extrapolated=q['extrapolated'],
            unknown=q['unknown_detection'], expected_coverage=q['expected_coverage'], composition_changed=q['composition_changed']) for q in result['observation_quality']],
            hide_index=True, alt='Observation counts, expected coverage and composition changes')
        index = st.number_input('Evidence frame position', min_value=0, max_value=max(0, len(result['timeline'])-1), value=0, step=1, key=prefix+'_evidence')
        if result['timeline']:
            st.json(result['observation_quality'][index]); st.json(result['references'][index])
            st.dataframe([r for r in result['population_comparison'] if r['frame_index'] == index], hide_index=True,
                alt='Each population compared temporally against its own reference, not against ground truth')
    elif panel == 'Context':
        st.caption('Delivered phase/event and EPV/pressure values; no interpolation or use in candidate definition. OBE coordinates are not interpreted.')
        indexes = range(candidate['start_index'], candidate['last_index']+1) if candidate else range(len(result['context']))
        st.json([result['context'][i] for i in indexes])
    elif panel == 'Exports':
        st.caption('Exports remain within the parent analyzed interval. Candidate exports retain applicable preceding reference evidence and a versioned navigation contract.')
        if st.button('Export breakdown analysis'): model['exports'] = export_breakdown(result, root)
        if st.button('Export selected candidate', disabled=candidate is None) and candidate is not None:
            model['exports'] = export_breakdown(result, root, candidate['candidate_id'])
        if model.get('exports'):
            for path in sorted(model['exports'].iterdir()): st.download_button('Download '+path.name, path.read_bytes(), file_name=path.name, key='breakdown_download_'+path.name)
        if candidate: st.json(envelope(result, candidate))
    with st.expander(section_label('F3.2.8')):
        st.json(dict(configuration=result['configuration'], identity=result['identity'], calculation=result['performance'], last_access=model['runtime'].last_access,
            visual_seconds=model.get('visual_seconds'), semantics=result['semantics']))


def spatial_temporal(mid, model, result, candidate, prefix):
    if not result['timeline']: return
    metric = st.selectbox('Timeline indicator', [t['indicator'] for t in result['configuration']['thresholds']], format_func=lambda v: INDICATORS[v], key=prefix+'_indicator')
    cursor_key = prefix+'_cursor'; count = len(result['timeline'])
    if cursor_key not in st.session_state: st.session_state[cursor_key] = candidate['start_index'] if candidate else 0
    with st.container(horizontal=True):
        if candidate:
            for field, label in [('start_index', 'Candidate start'), ('confirmation_index', 'Confirmation'), ('peak_index', 'Representative peak'), ('end_index', 'Evaluated end')]:
                if st.button(label, disabled=candidate[field] is None, key=prefix+'_'+field): st.session_state[cursor_key] = candidate[field]
        cursor = st.number_input('Breakdown frame position', min_value=0, max_value=count-1, step=1, key=cursor_key, persist_state='session')
    started = time.perf_counter(); figure = timeline_figure(result, metric, cursor)
    chart_key = prefix+'_chart'
    st.plotly_chart(figure, key=chart_key, on_select=lambda: chart_select(chart_key, cursor_key, count), selection_mode='points',
        alt='Original indicator, retrospective reference, threshold, candidate boundaries and observation availability')
    st.caption('Click a temporal point to move the spatial cursor. Dotted grey lines: official phase boundaries. Amber shading: candidate spans; grouped false gaps remain documented. Stars mark the displayed indicator’s peak change.')
    if candidate: st.caption('Candidate representative peak indicator: '+INDICATORS[candidate['representative_peak_indicator']]+' (first triggering indicator in the configured order).')
    layers = st.multiselect('Breakdown spatial layers', LAYERS, default=list(DEFAULT_LAYERS), key='breakdown_layers_'+mid, persist_state='session')
    ref = result['references'][cursor]['metrics'][metric]
    representative = ref['representative'] if ref['status'] == 'VALID' else None
    for column, index, label in zip(st.columns(2), [representative, cursor], ['Reference representative · original frame', 'Selected original frame']):
        with column:
            st.markdown('**'+label+'**')
            if index is None: st.info('Reference not evaluable. No aggregate formation is invented.'); continue
            frame = model['bundle']['frames'][index]; pop = result['configuration']['population']
            svg = shape_svg(model['bundle'], index, pop, layers)
            st.image('data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode(), width='stretch', alt=f'{label}, XY frame {frame["frame"]}, observed {pop} geometry')
            value = frame['populations'][pop]['metrics'][metric]
            display = f'{value:.4g}' if value is not None else 'Unavailable'
            st.caption(f'XY {frame["frame"]} · {frame["timestamp"]} · {frame["populations"][pop]["quality"]["included"]} players · {INDICATORS[metric]}: {display} {UNITS[metric]}')
    st.caption('The reference median is a statistic; its displayed real frame is the closest observed value, not an equivalent synthetic formation. Circle: detected; dashed square: extrapolated; diamond: unknown.')
    model['visual_seconds'] = time.perf_counter()-started
