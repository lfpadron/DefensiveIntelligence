"""Original posture axes, separate angular domains and gap-preserving timelines."""
import math
from html import escape
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from .pose_graphics import collective_svg, PoseView, skeleton_figure
from .readiness_temporal import contiguous


def orientation_svg(state, records, layers=('shoulder', 'hip', 'axis', 'front', 'target')):
    svg = collective_svg(state, PoseView(joints=False, skeleton=False, players=tuple(r['player_id'] for r in records)))
    overlays = []
    for row in records:
        p = row['xy']; anatomy = row['anatomy']
        if p is None: continue
        for name, color in [('shoulder', '#ffcc66'), ('hip', '#b391ff')]:
            axis = anatomy['axes'][name]; centre, vector = axis['centre'], axis['vector']
            if name not in layers or centre is None or vector is None: continue
            # Draw the delivered transverse segment at original metre scale.
            a, b = ([centre[i]+sign*vector[i]/2 for i in (0, 1)] for sign in (-1, 1))
            overlays.append(f'<line x1="{a[0]}" y1="{-a[1]}" x2="{b[0]}" y2="{-b[1]}" stroke="{color}" stroke-width=".25"/>')
        for metric, layer, color, axial in [('torso_axis', 'axis', '#ffe37d', True), ('torso_front', 'front', '#f7f7ff', False)]:
            theta = anatomy['metrics'][metric]['value']
            if layer not in layers or theta is None: continue
            v = [2*math.cos(math.radians(theta)), 2*math.sin(math.radians(theta))]
            a = [p[i]-v[i] if axial else p[i] for i in (0, 1)]; b = [p[i]+v[i] for i in (0, 1)]
            overlays.append(f'<line x1="{a[0]}" y1="{-a[1]}" x2="{b[0]}" y2="{-b[1]}" stroke="{color}" stroke-width=".22" {"stroke-dasharray=\".4 .25\"" if axial else ""}/>')
            if not axial: overlays.append(f'<circle cx="{b[0]}" cy="{-b[1]}" r=".25" fill="{color}"/>')
        target = row['relative']['target']
        if 'target' in layers and target is not None:
            origin = row['relative']['origin']
            overlays.append(f'<line x1="{origin[0]}" y1="{-origin[1]}" x2="{target[0]}" y2="{-target[1]}" stroke="#7cf6d7" stroke-width=".1" stroke-dasharray=".5 .5"/>')
        value = row['relative']['directional']['absolute']; label = f'{row["player_id"]}: {value:.1f}°' if value is not None else f'{row["player_id"]}: unavailable'
        overlays.append(f'<text x="{p[0]+1}" y="{-p[1]-1}" font-size=".8" fill="white">{escape(label)}</text>')
    return svg.replace('</svg>', ''.join(overlays)+'</svg>')


def individual_figure(state, record, view=None):
    player = next((p for p in state['players'] if p['player_id'] == record['player_id']), None)
    view = view or PoseView(); fig = skeleton_figure([dict(frame=state['frame'], timestamp=state['timestamp'], period=state['period'], player=player)], view)
    origin = (fig.layout.meta or {}).get('origin_m', [0, 0, 0])
    for name, color in [('shoulder', '#ffcc66'), ('hip', '#b391ff'), ('torso', '#77efd0')]:
        axis = record['anatomy']['axes'][name]; centre, vector = axis['centre'], axis['vector']
        if centre is None or vector is None: continue
        points = [[centre[i]+s*vector[i]-origin[i] for i in range(3)] for s in ((-.5, .5) if name != 'torso' else (0, 1))]
        if view.rotate:
            points = [[-p[0], -p[1], p[2]] for p in points]
        fig.add_trace(go.Scatter3d(x=[p[0] for p in points], y=[p[1] for p in points], z=[p[2] for p in points],
            mode='lines', line=dict(color=color, width=8), name=name+' anatomical axis'))
    return fig


def timeline_figure(result, player_id, cursor_us=None):
    rows = [r for r in result['by_frame'] if r['player_id'] == player_id]
    first_position = next((r['xy'] for r in rows if r['xy'] is not None), None)
    fig = make_subplots(rows=7, cols=1, shared_xaxes=True, vertical_spacing=.035,
        subplot_titles=['Orientation (separate angular domains)', 'Relative target / shoulder–hip', 'Stance angles',
            'Original angular finite differences (noise-sensitive)', 'Observed speed', 'Distances (original metres)', 'Observation availability'])
    specs = [('Torso axial °', 1, lambda r: r['anatomy']['metrics']['torso_axis']['value'], 90),
        ('Estimated front °', 1, lambda r: r['anatomy']['metrics']['torso_front']['value'], 180),
        ('Target absolute difference °', 2, lambda r: r['relative']['directional']['absolute'], None),
        ('Shoulder–hip axial distance °', 2, lambda r: r['anatomy']['metrics']['shoulder_hip_axial_distance']['value'], None),
        ('Left knee flexion °', 3, lambda r: r['anatomy']['metrics']['l_knee_flexion']['value'], None),
        ('Right knee flexion °', 3, lambda r: r['anatomy']['metrics']['r_knee_flexion']['value'], None),
        ('Torso inclination °', 3, lambda r: r['anatomy']['metrics']['torso_inclination']['value'], None),
        ('Axial rate °/s', 4, lambda r: r['dynamics']['torso_axis']['raw_rate_deg_s'], None),
        ('Estimated-front rate °/s', 4, lambda r: r['dynamics']['torso_front']['raw_rate_deg_s'], None),
        ('Speed m/s', 5, lambda r: r['movement']['speed_mps'], None),
        ('Displacement from first observed position m', 6, lambda r: math.dist(first_position, r['xy']) if first_position is not None and r['xy'] is not None else None, None),
        ('Ankle separation XY m', 6, lambda r: r['anatomy']['metrics']['ankle_separation_xy']['value'], None),
        ('Available joints', 7, lambda r: len(r['anatomy']['available_joints']), None),
        ('Detected flag', 7, lambda r: 1 if r['is_detected'] is True else 0 if r['is_detected'] is False else None, None)]
    anchor = result['anchor']['original']['clock_us']
    for label, panel, value, wrap in specs:
        x = []; y = []; previous = None; prior_value = None
        for row in rows:
            v = value(row)
            if previous is not None and (not contiguous(previous, row) or (wrap and v is not None and prior_value is not None and abs(v-prior_value) > wrap)):
                x.append(None); y.append(None)
            x.append((row['clock_us']-anchor)/1e6); y.append(v); previous = row; prior_value = v
        fig.add_trace(go.Scatter(x=x, y=y, name=label, mode='lines+markers', marker_size=3, connectgaps=False), row=panel, col=1)
    fig.add_vline(x=0, line_dash='dash', line_color='#e9ad4f')
    if cursor_us is not None: fig.add_vline(x=(cursor_us-anchor)/1e6, line_color='#42c8b8')
    fig.update_xaxes(title_text='Seconds from original anchor; pre-window excludes t=0', row=7, col=1)
    fig.update_layout(height=1300, title='Descriptive posture and movement · Unverified', legend_orientation='h', uirevision=result['cache_key'])
    return fig
