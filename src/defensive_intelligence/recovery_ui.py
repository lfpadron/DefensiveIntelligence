"""Explicit recovery configuration, stored results and synchronized navigation."""
from .navigation_labels import format_navigation, section_label
import base64
import json
from dataclasses import asdict, replace
import streamlit as st
from .breakdown_ui import model_for as breakdown_model, request_breakdown
from .managed_runtime import VerifiedBreakdownRuntime as BreakdownRuntime
from .recovery_runtime import RecoveryRuntime
from .recovery_contracts import RecoveryConfig, workflow_status, ANCHORS
from .recovery_windows import plan, bounds
from .recovery_graphics import timeline_figure
from .recovery_exports import export_recovery
from .recovery_navigation import publish
from .episode_selection import parse_selection, publish_episode
from .guided_ui import candidate_labels, candidate_note
from .shape_graphics import shape_svg, DEFAULT_LAYERS, LAYERS
from .shape_ui import open_replay, chart_select
from .breakdown_navigation import shape_view
from .shape_contracts import TEAM_MODES
from .tactical_ui import request_view

VIEW = 'Defensive Recovery — F3.3'


def model_for(mid):
    return st.session_state.setdefault('_recoveries', {}).setdefault(mid, dict(epoch=0, exports=None))


def request_recovery(mid):
    st.session_state['_requested_defensive_recovery'] = True


def open_from_breakdown(mid, candidate_id):
    source = breakdown_model(mid); model = model_for(mid)
    service = model.get('runtime')
    if service is None or service.breakdown is not source['runtime']: service = RecoveryRuntime(source['runtime'])
    parent = service.load_parent(source['result']['cache_key'])
    if model.get('parent', {}).get('cache_key') != parent['cache_key']:
        model.pop('result', None); model['exports'] = None; model['epoch'] += 1
    model.update(runtime=service, parent=parent, selected=[candidate_id], authorization=parent['selection'])
    publish_episode(st.session_state, parse_selection(parent['selection'])); request_recovery(mid)


def reset(mid):
    model_for(mid)['epoch'] += 1


def navigate(mid, target, candidate):
    model = model_for(mid); result = model['result']; service = model['runtime']
    if target == 'breakdown':
        publish_episode(st.session_state, parse_selection(result['parent_selection'])); request_breakdown(mid); return
    if target == 'catalog':
        publish_episode(st.session_state, parse_selection(result['parent_selection'])); request_view('Tactical Episode Explorer — F2.3'); return
    selection = publish(st.session_state, result, candidate)
    if target == 'replay': open_replay(mid, service.shape)
    elif target == 'shape':
        view = shape_view(model['bundle'], selection, service.shape)
        st.session_state.setdefault('_shapes', {}).setdefault(mid, {}).update(runtime=service.shape, bundle=view, exports=None)
        st.session_state['shape_mode_'+mid] = TEAM_MODES[1]; st.session_state['shape_team_'+mid] = result['analyzed_team']
        st.session_state['_requested_defensive_shape'] = True
    elif target == 'pose': request_view('Body Pose Explorer — F2.2')


def render_recovery(mid, manifest, tree, root):
    st.subheader(section_label('F3.3'))
    st.caption('Frozen-reference geometry · fixed team and original population · Eligibility: Unverified')
    model = model_for(mid); source = breakdown_model(mid)
    if 'runtime' not in model:
        if 'runtime' in source: model['runtime'] = RecoveryRuntime(source['runtime'])
        elif st.button('Open local XY inputs for recovery', key='recovery_open_xy'):
            try:
                from .managed_runtime import ManagedShapeRuntime as ShapeRuntime
                shape = ShapeRuntime(mid, manifest, tree, root, catalog_pin=st.session_state.get('_catalog_pin')); source['runtime'] = BreakdownRuntime(shape)
                model['runtime'] = RecoveryRuntime(source['runtime'])
            except (OSError, ValueError, KeyError) as exc: st.error(str(exc))
    if 'runtime' not in model:
        st.info('Breakdown analysis not evaluated. Open local inputs, then load an already executed compatible analysis.'); return
    service = model['runtime']
    if st.button('List compatible breakdown analyses', key='recovery_list'):
        try:
            model['saved'] = service.breakdown.saved(); model['saved_labels'] = {}
            for saved in model['saved']:
                identity = json.loads((root/'derived'/'defensive-breakdown'/saved/'manifest.json').read_text(encoding='utf-8'))['identity']
                cfg = identity['configuration']; sel = identity['selection']
                model['saved_labels'][saved] = f'P{sel["period"]} · phase {sel["phase_id"]} · {cfg["population"]} · {len(cfg["thresholds"])} indicators · {cfg["reference"]["mode"]} · {saved[:10]}'
        except (OSError, ValueError) as exc: st.error(str(exc))
    if model.get('saved'):
        key = st.selectbox('Originating F3.2 analysis', model['saved'], key='recovery_parent_'+mid,
            format_func=lambda k: model.get('saved_labels', {}).get(k, k))
        if st.button('Load originating analysis', key='recovery_load'):
            try:
                parent = service.load_parent(key)
                model.update(parent=parent, authorization=parent['selection'], selected=[], exports=None)
                model.pop('result', None); model['epoch'] += 1
                source.update(runtime=service.breakdown, result=parent, bundle=service.bundle)
                source['defaults'] = parent['configuration']; source['epoch'] += 1
                source['sets'][key] = dict(result=parent, bundle=service.bundle)
                publish_episode(st.session_state, parse_selection(parent['selection']))
            except (OSError, ValueError, KeyError) as exc: st.error(str(exc))
    parent = model.get('parent'); st.info(workflow_status(parent))
    if parent is None or not parent['candidates']: return
    st.caption(f'Match {mid} · official phase {parent["selection"]["phase_id"]} · period {parent["selection"]["period"]} · fixed team {parent["analyzed_team"]} · {parent["configuration"]["population"]} · F3.2 {parent["cache_key"]}')
    p = f'rcfg_{mid}_{model["epoch"]}_'; st.button('Reset parameters', on_click=reset, args=(mid,), key='recovery_reset')
    ids = [c['candidate_id'] for c in parent['candidates']]
    with st.form(p+'form'):
        labels, uncertain = candidate_labels(parent['candidates'])
        chosen = st.multiselect('Breakdown candidates', ids, default=model.get('selected') or ids[:1], key=p+'candidates', persist_state='session', format_func=labels.__getitem__)
        st.caption(candidate_note(None, uncertain) + (' Uncertain onset · ' + ', '.join(k for k in ids if k in uncertain) if uncertain else ''))
        metrics = st.multiselect('Recovery indicators (empty = original triggers)', [t['indicator'] for t in parent['configuration']['thresholds']], key=p+'indicators', persist_state='session')
        cols = st.columns(3)
        with cols[0]: horizon = st.number_input('Search horizon (seconds)', min_value=.1, max_value=600.0, value=5.0, step=1.0, key=p+'horizon', persist_state='session')
        with cols[1]: mode = st.selectbox('Tolerance units', ['relative', 'absolute'], key=p+'mode', persist_state='session')
        with cols[2]: tolerance = st.number_input('Tolerance (fraction or original metric unit)', min_value=0.0, value=.1, step=.05, key=p+'tolerance', persist_state='session')
        st.caption('Exploratory scenarios: horizon 3 / 5 / 10 / 15 s; relative tolerance 0.05 / 0.10 / 0.15 / 0.20; persistence 0.5 / 1 / 2 / 3 s. Absolute tolerance applies in each selected indicator’s unit.')
        cols = st.columns(4)
        with cols[0]: band = st.selectbox('Recovery band', ['symmetric', 'upper'], key=p+'band', persist_state='session')
        with cols[1]: persistence = st.number_input('Persistence (seconds)', min_value=0.0, max_value=600.0, value=.5, step=.5, key=p+'persistence', persist_state='session')
        with cols[2]: rule = st.selectbox('Recovery combination', ['ALL', 'ANY'], key=p+'rule', persist_state='session')
        with cols[3]: anchor = st.selectbox('Search anchor', ANCHORS, key=p+'anchor', persist_state='session')
        submitted = st.form_submit_button('Analyze defensive recovery', key='recovery_analyze', type='primary')
    if submitted:
        try:
            if not chosen: raise ValueError('Select at least one original candidate')
            cfg = RecoveryConfig(tuple(metrics), horizon, tolerance, mode, band, persistence, rule, anchor)
            # Explicitly retained parent authorization survives narrower navigation.
            authorized = parse_selection(model['authorization'])
            model['result'] = service.analyze(parent['cache_key'], chosen, cfg, authorized)
            model.update(bundle=service.bundle, selected=chosen, exports=None, executed=cfg)
        except (OSError, ValueError, KeyError) as exc: st.error(str(exc))
    if 'result' not in model:
        st.info('Recovery analysis not evaluated. Submit the explicit analysis action.'); return
    result = model['result']
    st.caption('Displayed results use the last executed configuration. Parameter edits do not change them until submitted.')
    st.dataframe([dict(candidate_id=c['candidate_id'], state=c['summary']['status'],
        first_return_seconds=c['summary']['first_return_us']/1e6 if c['summary']['first_return_us'] is not None else None,
        confirmation_seconds=c['summary']['confirmation_us']/1e6 if c['summary']['confirmation_us'] is not None else None,
        stability_seconds=c['summary']['stability_seconds'], censoring=c['summary']['censoring']) for c in result['candidates']],
        hide_index=True, alt='Recovery states, original clock times, stability and independent censoring reasons')
    labels, uncertain = candidate_labels(result['candidates'])
    chosen_id = st.selectbox('Displayed recovery candidate', [c['candidate_id'] for c in result['candidates']], key='recovery_display_'+result['cache_key'][:12], persist_state='session', format_func=labels.__getitem__)
    st.caption(candidate_note(chosen_id, uncertain))
    candidate = next(c for c in result['candidates'] if c['candidate_id'] == chosen_id)
    summary = candidate['summary']
    st.markdown('**'+summary['status']+'**')
    columns = st.columns(4)
    values = [('First return (period s)', summary['first_return_us']/1e6 if summary['first_return_us'] is not None else None),
        ('Confirmation (period s)', summary['confirmation_us']/1e6 if summary['confirmation_us'] is not None else None),
        ('Return from peak (s)', summary['seconds_from_representative_peak_to_first_return']),
        ('Observed stability (s)', summary['stability_seconds'])]
    for column, (label, value) in zip(columns, values):
        column.metric(label, f'{value:.2f}' if value is not None else 'Unavailable')
    st.caption('First return is separate from persistence confirmation. Negative time from candidate end means the return preceded that formal multindicator end.')
    st.warning(candidate['summary']['interpretation'])
    st.json(dict(summary=candidate['summary'], window=candidate['window']), expanded=False)
    extension_ui(mid, model, candidate)
    if st.button('Open Defensive Readiness', key='recovery_open_readiness'):
        from .readiness_ui import request_readiness
        request_readiness(mid, result['selection'], candidate_id=candidate['candidate_id'], parent=model['parent'], recovery=result); st.rerun()
    with st.container(horizontal=True):
        for label, target in [('Open Defensive Shape', 'shape'), ('Open Defensive Breakdown', 'breakdown'), ('Open in Match Replay', 'replay'), ('Open in Body Pose Explorer', 'pose'), ('Back to Tactical Episode Explorer', 'catalog')]:
            available = bool(candidate['timeline']) if target in ('shape', 'replay', 'pose') else True
            if target == 'pose': available = available and any(k[0] == mid for k in st.session_state.get('_pose_replays', {}))
            if st.button(label, key='recovery_nav_'+target, disabled=not available):
                try: navigate(mid, target, candidate); st.rerun()
                except (OSError, ValueError, KeyError) as exc: st.error(str(exc))
    panel = st.segmented_control('Recovery panel', ['Timeline and space', 'Metrics and quality', 'Frozen reference', 'Context', 'Exports'], default='Timeline and space', key='recovery_panel_'+mid, persist_state='session', format_func=lambda v: format_navigation('Recovery panel', v))
    if panel == 'Timeline and space': spatial(model, candidate)
    elif panel == 'Metrics and quality':
        st.json(candidate['indicator_results'], expanded=False)
        st.dataframe(candidate['metrics'], alt='Independent magnitude, proportion, rate and residual by metric and temporal anchor')
        st.json(candidate['observation_quality'], expanded=False)
        st.dataframe(candidate['population_comparison'], alt='Separate-population temporal sensitivity to each onset-frozen reference')
        st.json(candidate['warnings'])
    elif panel == 'Frozen reference': st.json(candidate['reference'])
    elif panel == 'Context':
        st.caption('Original EPV and pressure are context only. No interpolation, OBE coordinates or criterion inputs.')
        st.json(candidate['context'], expanded=False)
    elif panel == 'Exports':
        if st.button('Export recovery analysis', key='recovery_export_all'): model['exports'] = export_recovery(result, root)
        if st.button('Export selected recovery and spatial views', key='recovery_export_selected'):
            model['exports'] = export_recovery(result, root, model['bundle'], chosen_id)
        if model.get('exports'):
            for path in sorted(model['exports'].iterdir()): st.download_button('Download '+path.name, path.read_bytes(), file_name=path.name, key='recdownload_'+path.name)
    with st.expander(section_label('F3.3.6')):
        st.json(dict(identity=result['identity'], preparation=result['performance'], last_access=service.last_access))


def extension_ui(mid, model, candidate):
    window = candidate['window']
    if not window.get('extra_requested_us'): return
    current = parse_selection(model['authorization']); _, hi = bounds(current)
    proposed = window['requested_end_us']; extra = (proposed-hi)/1e6
    if extra <= 0:
        st.info('Extension authorized. Submit Analyze defensive recovery to evaluate the extended interval.'); return
    st.warning(f'Requested search exceeds the authorized selection by {extra:.3f} s. Extra requested interval: {hi/1e6:.3f}–{proposed/1e6:.3f} s in period {current.period}. No extra metrics have been read.')
    if st.button('Confirm extended shared selection', key='recovery_confirm_extension'):
        extended = replace(current, seconds_after=current.seconds_after+extra)
        model['authorization'] = asdict(extended); publish_episode(st.session_state, extended)
        st.success('Extended interval explicitly authorized. Submit Analyze defensive recovery to calculate only missing metrics.')


def spatial(model, candidate):
    if not candidate['timeline']: return
    p = 'rview_'+model['result']['cache_key'][:12]+'_'+candidate['candidate_id']; cursor_key = p+'_cursor'
    metric = st.selectbox('Recovery timeline indicator', candidate['indicators'], key=p+'_metric', persist_state='session')
    original = candidate['original_candidate']; bundle = model['bundle']
    anchors = {'Reference representative': candidate['reference']['metrics'][metric]['representative'], 'Candidate onset': original['start_index'],
        'Indicator peak': original['peaks'].get(metric, {}).get('frame_index'), 'First return': candidate['summary']['first_return_index'],
        'Recovery confirmation': candidate['summary']['confirmation_index'], 'Horizon last observation': candidate['timeline'][-1]['frame_index']}
    if cursor_key not in st.session_state: st.session_state[cursor_key] = candidate['timeline'][0]['frame_index']
    with st.container(horizontal=True):
        for label, index in anchors.items():
            if st.button(label, key=p+label, disabled=index is None): st.session_state[cursor_key] = index
    cursor = st.number_input('Recovery frame position', min_value=0, max_value=len(bundle['frames'])-1, step=1, key=cursor_key, persist_state='session')
    chart_key = p+'_chart'
    st.plotly_chart(timeline_figure(candidate, metric, cursor), key=chart_key, on_select=lambda: chart_select(chart_key, cursor_key, len(bundle['frames'])), selection_mode='points', alt='Frozen-reference band, candidate, return, confirmation, stability, gaps and population changes')
    layers = st.multiselect('Recovery spatial layers', LAYERS, default=list(DEFAULT_LAYERS), key='recovery_layers', persist_state='session')
    for column, label, index in zip(st.columns(2), ['Real reference representative', 'Selected original frame'], [anchors['Reference representative'], cursor]):
        with column:
            st.markdown('**'+label+'**')
            if index is None: st.info('Reference unavailable; no aggregate formation is invented.'); continue
            frame = bundle['frames'][index]; pop = frame['populations'][candidate['population']]
            if not pop['players']: st.info('Geometry unavailable for this observation.'); continue
            st.image('data:image/svg+xml;base64,'+base64.b64encode(shape_svg(bundle, index, candidate['population'], layers).encode()).decode(), width='stretch', alt=label+' with separate detected and extrapolated player symbols')
            st.caption(f'XY {frame["frame"]} · {frame["timestamp"]} · {pop["quality"]["included"]} players')
