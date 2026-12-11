"""Explicit local preparation and independent observation-aware posture views."""
from .navigation_labels import format_navigation, section_label
import base64
from dataclasses import asdict
import json
import streamlit as st
from .episode_selection import parse_selection, publish_episode
from .contextual_contracts import clock_seconds
from .readiness_contracts import ReadinessConfig
from .readiness_anchors import observed_anchor, historical_anchors, load_recovery
from .managed_runtime import ManagedReadinessRuntime as ReadinessRuntime
from .readiness_graphics import orientation_svg, individual_figure, timeline_figure
from .readiness_exports import export_readiness
from .readiness_navigation import publish, envelope, compatible_selection
from .pose_graphics import PoseView, CAMERAS, individual_svg
from .replay_playback import Playback
from .tactical_ui import request_view, explorer_toolbar

VIEW = 'Defensive Readiness — F3.4'


def model_for(mid):
    return st.session_state.setdefault('_readiness', {}).setdefault(mid, dict(epoch=0, exports=None))


def request_readiness(mid, selection=None, candidate_id=None, parent=None, recovery=None):
    model = model_for(mid)
    if selection is not None:
        previous = model.get('result', {}).get('selection')
        if compatible_selection(selection, previous): selection = previous
        elif parent is None:
            for key in ('parent_key', 'parent', 'candidate_id', 'recovery_key', 'recovery'): model.pop(key, None)
        publish_episode(st.session_state, selection)
    if parent is not None: model.update(parent_key=parent['cache_key'], candidate_id=candidate_id)
    if recovery is not None: model['recovery_key'] = recovery['cache_key']
    st.session_state['_requested_defensive_readiness'] = True


def register_pose(mid, runtime):
    key = (mid, runtime.pose.scope); models = st.session_state.setdefault('_pose_replays', {})
    if key not in models or models[key]['engine'] is not runtime.pose:
        models[key] = dict(engine=runtime.pose, playback=Playback(nominal_rate=25), position=0, signature=None, exports=None, camera_revision=0)


def anchors_for(runtime, selection, model):
    anchors = []; lo = round((clock_seconds(selection.start_timestamp)-selection.seconds_before)*1e6)
    hi = round((clock_seconds(selection.end_timestamp)+selection.seconds_after)*1e6)
    for phase in runtime.shape.phases:
        if phase['period'] == selection.period and phase['index'] == selection.phase_id:
            try: anchors.append(observed_anchor(runtime.shape.xy, 'xy', phase['frame_start'], selection.period, 'official_phase_start', 'Official phase start'))
            except ValueError: pass
    if model.get('parent'):
        anchors.extend(historical_anchors(model['parent'], model.get('recovery'), model.get('candidate_id')))
    for event in runtime.shape.events:
        if event['period'] != selection.period or not event['interval_valid']: continue
        clock = clock_seconds(event.get('time_start'))
        if clock is None or not lo <= round(clock*1e6) < hi: continue
        try:
            anchor = observed_anchor(runtime.shape.xy, 'xy', event['frame_start'], selection.period, 'dynamic_event_start',
                f'Dynamic Event {event["event_id"]} · {event["event_type"]}')
            if anchor.clock_us == round(clock*1e6): anchors.append(anchor)
        except ValueError: pass
    if model.get('explicit_anchor') is not None: anchors.append(model['explicit_anchor'])
    return [a for a in anchors if a.period == selection.period and lo <= a.clock_us < hi]


def open_inputs(mid, model, manifest, tree, root, scope):
    from .managed_runtime import ManagedShapeRuntime as ShapeRuntime
    from .managed_runtime import VerifiedBreakdownRuntime as BreakdownRuntime
    parent_model = st.session_state.get('_breakdowns', {}).get(mid, {})
    shape = parent_model['runtime'].shape if 'runtime' in parent_model else st.session_state.get('_shapes', {}).get(mid, {}).get('runtime')
    shape = shape or ShapeRuntime(mid, manifest, tree, root, catalog_pin=st.session_state.get('_catalog_pin'))
    previous = st.session_state.get('_pose_replays', {}).get((mid, scope), {}).get('engine')
    runtime = ReadinessRuntime(shape, manifest, tree, scope, pose=previous)
    model['runtime'] = runtime; register_pose(mid, runtime)
    if model.get('parent_key'):
        breakdown = parent_model.get('runtime') or BreakdownRuntime(shape)
        model['parent'] = breakdown.load(model['parent_key'])
        if model.get('recovery_key'): model['recovery'] = load_recovery(root, model['recovery_key'], model['parent'])


def navigate(mid, target):
    model = model_for(mid); result = model['result']; runtime = model['runtime']
    cursor = dict(period=result['selection']['period'], clock_us=model.get('cursor_us', result['anchor']['original']['clock_us']))
    publish(st.session_state, result, model.get('player_id'), cursor)
    if target == 'pose':
        register_pose(mid, runtime); st.session_state['pose_source_'+mid] = runtime.pose.scope
        st.session_state['pose_view_'+mid] = 'Individual 3D'
        if model.get('player_id') is not None: st.session_state[f'pose_individual_{mid}_{runtime.pose.scope}'] = model['player_id']
        st.session_state['_pose_replays'][(mid, runtime.pose.scope)]['_readiness_cursor'] = cursor
        request_view('Body Pose Explorer — F2.2')
    elif target == 'replay':
        from .shape_ui import open_replay
        open_replay(mid, runtime.shape); st.session_state['_replays'][mid]['_readiness_cursor'] = cursor
    elif target == 'catalog': request_view('Tactical Episode Explorer — F2.3')
    else: st.session_state['_requested_defensive_'+target] = True


def render_readiness(mid, manifest, tree, root):
    st.subheader(section_label('F3.4')); st.caption('Observable posture, orientation and movement · original Body Pose · Eligibility: Unverified')
    model = model_for(mid)
    raw = st.session_state.get('_episode_selections', {}).get(mid)
    if raw is None:
        st.info('Select an official episode or a compatible Breakdown/Recovery candidate first.')
        st.button('Open Tactical Episode Explorer', on_click=request_view, args=('Tactical Episode Explorer — F2.3',)); return
    try:
        selection = parse_selection(raw)
        if selection.match_id != str(mid): raise ValueError('Shared selection belongs to a different match')
        if model.get('_integrated_result') and model.get('result'):
            historical = parse_selection(model['result']['selection'])
            if not compatible_selection(historical, selection):
                raise ValueError('Historical Readiness selection differs from the shared selection')
    except (ValueError, KeyError, TypeError) as exc:
        st.error('Cannot open historical Readiness selection: '+str(exc)); return
    if model.get('selection_token') != selection.token:
        model.update(selection_token=selection.token, exports=None); model['epoch'] += 1
    st.caption(f'Match {mid} · period {selection.period} · phase {selection.phase_id} · {selection.frame_domain.upper()} [{selection.start_frame}, {selection.end_frame}) · margins {selection.seconds_before:g}/{selection.seconds_after:g}s')
    scope = st.selectbox('Readiness Body Pose source', ['full', 'sample'], key='readiness_scope_'+mid, persist_state='session')
    if st.button('Open existing local readiness inputs', key='readiness_open'):
        try:
            with st.spinner('Verifying existing local sources and indexes...'): open_inputs(mid, model, manifest, tree, root, scope)
        except (OSError, ValueError, KeyError) as exc: st.error(str(exc))
    runtime = model.get('runtime')
    if runtime is None or runtime.pose.scope != scope:
        st.info('Open the selected prepared local source. No data download or cache reconstruction is performed.'); return
    try:
        runtime.unchanged()
        # Re-entering from another candidate verifies its historical identity before use.
        if model.get('parent_key') and model.get('parent', {}).get('cache_key') != model['parent_key']:
            from .managed_runtime import VerifiedBreakdownRuntime as BreakdownRuntime
            model['parent'] = BreakdownRuntime(runtime.shape).load(model['parent_key'])
        if model.get('recovery_key') and model.get('recovery', {}).get('cache_key') != model['recovery_key']:
            model['recovery'] = load_recovery(root, model['recovery_key'], model['parent'])
    except (OSError, ValueError, KeyError) as exc: st.error(str(exc)); return
    p = f'readiness_{mid}_{model["epoch"]}_'
    if model.get('_integrated_result') and model.get('result') and compatible_selection(model['result']['selection'], selection):
        st.info('Showing the verified executed result selected in Defensive Episode Intelligence.')
        st.json(model['result']['configuration'], expanded=False)
        if st.button('Edit readiness analysis controls', key='readiness_edit_integrated'):
            model['_integrated_result'] = False; st.rerun()
        render_result(mid, model, root); return
    with st.expander(section_label('F3.4.7')):
        with st.form(p+'explicit'):
            domain = st.selectbox('Anchor frame domain', ['xy', 'pose']); frame = st.number_input('Original anchor frame', min_value=0, value=selection.start_frame, step=1)
            if st.form_submit_button('Use original frame anchor'):
                try: model['explicit_anchor'] = observed_anchor(runtime.pose if domain == 'pose' else runtime.shape.xy, domain, frame, selection.period, 'explicit_frame', f'Explicit {domain.upper()} {frame}')
                except ValueError as exc: st.error(str(exc))
    anchors = anchors_for(runtime, selection, model)
    if not anchors:
        st.info('No compatible observed anchor inside this selection. Use an explicit original frame.'); return
    labels = {str(i): a for i, a in enumerate(anchors)}
    chosen = st.selectbox('Temporal anchor', list(labels), format_func=lambda k: labels[k].label, key=p+'anchor', persist_state='session')
    anchor = labels[chosen]
    teams = {t['id']: t.get('name', str(t['id'])) for t in runtime.pose.teams}
    default_team = model.get('parent', {}).get('analyzed_team')
    if default_team not in teams:
        phase = next((x for x in runtime.shape.phases if x['index'] == selection.phase_id and x['period'] == selection.period), {})
        default_team = next((t for t in teams if t != phase.get('team_in_possession_id')), next(iter(teams)))
    team = st.selectbox('Fixed analyzed team', list(teams), index=None if p+'team' in st.session_state else list(teams).index(default_team), format_func=teams.__getitem__, key=p+'team', persist_state='session')
    players = {pid: f'{v.get("short_name") or v.get("last_name", "Player")} · {pid}' for pid, v in runtime.pose.players.items() if v.get('team_id') == team}
    with st.form(p+'parameters'):
        selected = st.multiselect('Analyzed players (one, several or full metadata team)', list(players), default=list(players), format_func=players.__getitem__, key=p+'players_'+str(team), persist_state='session')
        cols = st.columns(3)
        with cols[0]: pre = st.number_input('Pre-anchor seconds', .04, 30.0, 2.0, step=.2, key=p+'pre', persist_state='session')
        with cols[1]: post = st.number_input('Post-anchor seconds', .04, 30.0, 3.0, step=.2, key=p+'post', persist_state='session')
        with cols[2]: angular = st.selectbox('Retrospective angular window (s)', [.2, .5, 1.0], index=1, key=p+'angular', persist_state='session')
        front = st.selectbox('Orientation convention', ['provider_estimate', 'axial_only'], key=p+'front', persist_state='session')
        target = st.selectbox('Relative target', ['ball', 'opponent', 'teammate', 'movement', 'none'], key=p+'target', persist_state='session')
        target_player = st.selectbox('Target player (used only for player targets)', [None]+list(runtime.pose.players), key=p+'target_player', persist_state='session')
        fallback = st.checkbox('Allow XY ball fallback only at verified exact clocks', key=p+'fallback', persist_state='session')
        cols = st.columns(3)
        with cols[0]: speed = st.number_input('Exploratory speed increase (m/s)', 0.0, 20.0, .5, key=p+'speed', persist_state='session')
        with cols[1]: turn = st.number_input('Exploratory direction change (°)', 0.0, 180.0, 30.0, key=p+'turn', persist_state='session')
        with cols[2]: persistence = st.number_input('Observed change persistence (s)', 0.0, 10.0, .2, key=p+'persistence', persist_state='session')
        cols = st.columns(3)
        with cols[0]: moving = st.number_input('Prior moving-speed scenario (m/s)', 0.0, 20.0, .5, key=p+'moving', persist_state='session')
        with cols[1]: coverage = st.number_input('Minimum prior position coverage', 0.0, 1.0, .8, key=p+'coverage', persist_state='session')
        with cols[2]: magnitude = st.number_input('Hypothetical joint perturbation (m)', 0.0, 1.0, .05, key=p+'perturbation', persist_state='session')
        seed = st.number_input('Reproducible perturbation seed', min_value=0, value=42, step=1, key=p+'seed', persist_state='session')
        if st.form_submit_button('Analyze selected readiness window', type='primary'):
            try:
                cfg = ReadinessConfig(pre, post, angular, coverage, front, speed, turn, moving, persistence,
                    target, target_player, fallback, magnitude, seed)
                with st.spinner('Analyzing the bounded original observations...'):
                    model['result'] = runtime.analyze(selection, anchor, team, selected, cfg)
                model.update(exports=None, executed=dict(selection=selection.token, anchor=anchor.plain(), configuration=cfg.plain()))
            except (OSError, ValueError, KeyError) as exc: st.error(str(exc))
    result = model.get('result')
    if result is None: st.info('Analysis not evaluated. Select players and execute the bounded window.'); return
    if not compatible_selection(result['selection'], selection): st.warning('Stored result belongs to the previous selection. Execute the current selection before navigating.'); return
    if result['anchor']['original'] != anchor.plain() or result['analyzed_team'] != team or result['players'] != sorted(selected):
        st.warning('The anchor or player selection differs from the executed result. Analyze again to update the displayed evidence.')
    st.caption('Views and exports show the last explicitly executed configuration. Parameter changes take effect when Analyze is submitted.')
    render_result(mid, model, root)


def render_result(mid, model, root):
    result = model['result']; runtime = model['runtime']; key = result['cache_key']
    st.caption('Executed anchor: '+result['anchor']['original']['label']+' · '+result['anchor']['association'])
    st.info('Orientation toward a target does not establish that it was seen. Motion delay is not cognitive reaction time. All thresholds are exploratory.')
    st.json(dict(summary=result['summary'], window=result['window']), expanded=False)
    first_clock = min((r['clock_us'] for r in result['by_frame']), default=None)
    initial_player = next((r['player_id'] for r in result['by_frame'] if r['clock_us'] == first_clock and r['anatomy']['available_joints']), result['players'][0])
    pid = st.selectbox('Readiness player', result['players'], index=None if 'readiness_player_'+key in st.session_state else result['players'].index(initial_player),
        format_func=lambda v: f'{runtime.pose.players[v].get("short_name") or runtime.pose.players[v].get("last_name", "Player")} · {v}',
        key='readiness_player_'+key, persist_state='session'); model['player_id'] = pid
    rows = [r for r in result['by_frame'] if r['player_id'] == pid]
    if not rows: st.info('No original Pose observations inside the bounded window.'); return
    index = st.slider('Original Pose observation', 0, len(rows)-1, None if 'readiness_cursor_'+key in st.session_state else 0, key='readiness_cursor_'+key, persist_state='session') if len(rows) > 1 else 0
    record = rows[index]; model['cursor_us'] = record['clock_us']
    # Disk-reused analyses prepare only the same authorized indexed selection for raw visual inspection.
    try:
        if record['ordinal'] not in runtime.states: runtime.prepare(result['selection'])
        state = runtime.states[record['ordinal']]
    except (OSError, ValueError, KeyError) as exc:
        st.error('Cannot prepare historical Readiness observations: '+str(exc)); return
    st.caption(f'Pose {record["frame"]} · {record["timestamp"]} · {record["detection"]} · {len(record["anatomy"]["available_joints"])}/29 available joints · sync {record["synchronization"]["status"]}')
    with st.container(horizontal=True):
        for label, target in [('Open in Body Pose Explorer', 'pose'), ('Open in Match Replay', 'replay'), ('Open Defensive Shape', 'shape'), ('Open Defensive Breakdown', 'breakdown'), ('Open Defensive Recovery', 'recovery'), ('Back to Tactical Episode Explorer', 'catalog')]:
            st.button(label, key='readiness_nav_'+target, on_click=navigate, args=(mid, target))
    panel = st.segmented_control('Readiness view', ['Orientation map', 'Individual Body Pose', 'Timeline', 'Player comparison', 'Quality and sensitivity', 'Exports'], default='Orientation map', key='readiness_panel_'+mid, persist_state='session', format_func=lambda v: format_navigation('Readiness view', v))
    if panel == 'Orientation map':
        layers = st.multiselect('Orientation layers', ['shoulder', 'hip', 'axis', 'front', 'target'], default=['shoulder', 'hip', 'axis', 'front', 'target'], key='readiness_layers_'+mid, persist_state='session')
        svg = orientation_svg(state, [r for r in result['by_frame'] if r['ordinal'] == record['ordinal']], layers)
        st.image('data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode(), width='stretch')
        st.caption('Dashed double-ended line: axial orientation. White line with endpoint: estimated front. Colored short lines: original shoulder/hip segments. Green line: geometric target. No visual-field cone.')
    elif panel == 'Individual Body Pose':
        camera = st.selectbox('Readiness camera', list(CAMERAS), key='readiness_camera_'+mid, persist_state='session')
        quality = st.checkbox('Color joints by provider error scenario', key='readiness_joint_quality_'+mid, persist_state='session')
        names = st.checkbox('Show joint names', key='readiness_joint_names_'+mid, persist_state='session')
        if record['anatomy']['available_joints']:
            fig = individual_figure(state, record, PoseView(camera=camera, quality=quality, joint_labels=names))
            st.plotly_chart(fig, width='stretch', key='readiness_3d_'+key, alt='Original 29-joint skeleton with anatomical axes; missing joints stay absent')
        else: st.info('No original joints for this player at this frame. Choose another player or observation to inspect an available posture.')
        st.dataframe([dict(metric=k, **v) for k, v in record['anatomy']['metrics'].items()], hide_index=True, alt='Per-metric values, required and available joints, evaluability and provider errors')
        with st.expander(section_label('F3.4.2.1')):
            original = next((p['original'] for p in state['players'] if p['player_id'] == pid), None)
            if original is not None: st.json(original)
            else: st.info('No original player object at this frame.')
    elif panel == 'Timeline':
        st.plotly_chart(timeline_figure(result, pid, record['clock_us']), width='stretch', key='readiness_timeline_'+key, alt='Circular orientation, target, stance, movement and quality timeline; gaps and angle wraps interrupt lines')
        st.json(next(p['movement'] for p in result['by_player'] if p['player_id'] == pid), expanded=False)
    elif panel == 'Player comparison':
        st.dataframe([dict(player_id=p['player_id'], observations=p['observations'], evaluable_orientation=p['evaluable_orientation'],
            detected=p['detected_observations'], state=p['movement']['state'], prior_coverage=p['movement']['baseline_coverage'],
            prior_axial=p['movement']['baseline']['axial_summary'], post_axial=p['movement']['post']['axial_summary'],
            prior_stance=p['movement']['baseline']['stance'], post_stance=p['movement']['post']['stance'],
            prior_speed_mps=p['movement']['baseline']['median_speed_mps'], post_speed_mps=p['movement']['post']['median_speed_mps'],
            post_displacement_m=p['movement']['post']['net_displacement_m'], censoring=p['movement']['censoring']) for p in result['by_player']], hide_index=True,
            alt='Independent player dimensions and coverage; no composite score or ranking')
    elif panel == 'Quality and sensitivity':
        st.json(dict(observation=record, historical_quality=result['quality_reference'], performance=runtime.last_access), expanded=False)
        st.caption(result['semantics']['sensitivity'])
        st.dataframe([r for r in result['sensitivity'] if r['player_id'] == pid], alt='Controlled seeded perturbation scenarios; not calibrated error or confidence intervals')
    elif panel == 'Exports':
        if st.button('Prepare readiness exports', key='readiness_export'):
            player = next((p for p in state['players'] if p['player_id'] == pid), None)
            visuals = {'orientation-map': orientation_svg(state, [r for r in result['by_frame'] if r['ordinal'] == record['ordinal']])}
            if player is not None: visuals['individual-pose'] = individual_svg(player, PoseView())
            model['exports'] = export_readiness(result, root, visuals)
        if model.get('exports'):
            for path in sorted(model['exports'].iterdir()): st.download_button('Download '+path.name, path.read_bytes(), file_name=path.name, key='readiness_export_'+path.name)
        st.json(envelope(result), expanded=False)
