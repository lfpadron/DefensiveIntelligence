"""Display-only layers and gap-preserving temporal series. No metric recalculation."""
from html import escape
from math import floor
from statistics import mean
from .contextual_contracts import clock_seconds
from .replay_graphics import ViewConfig, render_svg, screen_xy
from .shape_contracts import VALID, UNITS

LAYERS = ('Players', 'Player IDs', 'Centroid', 'Bounding rectangle', 'Convex hull', 'Centroid radii',
          'Nearest teammate links', 'Ball', 'Nearest players to ball')
CHARTS = {'Width and depth': ('width', 'depth'), 'Hull area': ('hull_area',),
    'Centroid': ('centroid_x', 'centroid_y'), 'Dispersion': ('dispersion_rms', 'dispersion_x', 'dispersion_y'),
    'Spacing': ('pair_mean', 'pair_median', 'nearest_mean', 'nearest_median'),
    'Ball-relative': ('ball_centroid', 'ball_nearest', 'ball_second'),
    'Observation coverage': ('included', 'detected', 'extrapolated', 'unknown_detection', 'expected_count', 'expected_coverage', 'xy_availability')}
DEFAULT_LAYERS = ('Players', 'Centroid', 'Bounding rectangle', 'Convex hull', 'Ball')


def shape_svg(bundle, frame_index, population, layers=DEFAULT_LAYERS):
    frame = bundle['frames'][frame_index]; result = frame['populations'][population]
    points = result['players']; geo = result['geometry']; layers = set(layers)
    state = dict(frame, pitch=bundle['pitch'], teams=bundle['teams'],
                 players=points, ball=frame['ball'] if 'Ball' in layers else dict(xy=None, detection='unknown'))
    # Retain bounds from all observed selected points even when markers are hidden.
    base = render_svg(state, ViewConfig(identifiers='Player IDs' in layers, numbers=False, possession=False))
    if 'Players' not in layers:
        state['players'] = []
        empty = render_svg(state, ViewConfig(numbers=False, possession=False))
        # Reuse pitch sizing from the selected population; no clipping outside pitch.
        base = base[:base.index('<title>')]+empty[empty.index('<title>'):]
    shapes = []
    def line(a, b, color='#e2e8f0', dash=''):
        x, y = screen_xy(a); xx, yy = screen_xy(b)
        shapes.append(f'<path d="M {x} {y} L {xx} {yy}" fill="none" stroke="{color}" stroke-width=".28" stroke-dasharray="{dash}"/>')
    if geo:
        c = geo['centroid']
        if 'Convex hull' in layers and geo['hull_kind'] == 'polygon':
            coords = ' '.join(f'{x},{y}' for x, y in map(screen_xy, geo['hull']))
            shapes.append(f'<polygon points="{coords}" fill="#38bdf8" fill-opacity=".12" stroke="#38bdf8" stroke-width=".4"/>')
        if 'Bounding rectangle' in layers:
            x0, y0, x1, y1 = geo['bounds']
            shapes.append(f'<rect x="{x0}" y="{-y1}" width="{x1-x0}" height="{y1-y0}" fill="none" stroke="#facc15" stroke-width=".3" stroke-dasharray="1 .7"/>')
        if 'Centroid radii' in layers:
            for p in points: line(c, p['xy'], '#b6bdf4', '.5 .5')
        if 'Nearest teammate links' in layers:
            by_id = {p['player_id']: p for p in points}; seen = set()
            for p in points:
                for pid in p['nearest_ids']:
                    pair = tuple(sorted((pid, p['player_id'])))
                    if pair not in seen: line(p['xy'], by_id[pid]['xy'], '#fb7185'); seen.add(pair)
        if 'Nearest players to ball' in layers and frame['ball']['xy'] is not None:
            ids = {pid for p in result['ball_order'] for pid in p['tied_ids']}
            for p in points:
                if p['player_id'] in ids: line(p['xy'], frame['ball']['xy'], '#ffffff', '.4 .4')
        if 'Centroid' in layers:
            x, y = screen_xy(c)
            shapes.append(f'<path d="M {x-1.1} {y} H {x+1.1} M {x} {y-1.1} V {y+1.1}" stroke="#fef08a" stroke-width=".5"><title>Geometric centroid</title></path>')
    description = escape(f'{population}; {result["quality"]["included"]} players; observed XY geometry; detection circle, extrapolation dashed square, unknown diamond')
    # Geometry appears beneath original markers by insertion after pitch lines.
    insert = base.find('</g>')+4
    return base[:insert]+''.join(shapes)+base[insert:-6]+f'<desc>{description}</desc></svg>'


def series_points(frames, population, metric, bin_seconds=0):
    """Actual observations per contiguous valid segment; never bridge absent values."""
    if bin_seconds not in (0, .5, 1, 2, 5, 10): raise ValueError('Unsupported visual aggregation')
    points = []; bucket = []; prior = None; previous_key = None
    def flush():
        if bucket:
            points.append(dict(x=mean(p[1] for p in bucket), y=mean(p[2] for p in bucket),
                frame_index=bucket[0][0], count=len(bucket), first_frame=frames[bucket[0][0]]['frame'],
                last_frame=frames[bucket[-1][0]]['frame']))
            bucket.clear()
    for i, frame in enumerate(frames):
        result = frame['populations'][population]; x = frame['relative_seconds']
        y = result['metrics'].get(metric) if metric in UNITS else result['quality'].get(metric)
        valid = x is not None and y is not None and (metric not in UNITS or result['statuses'][metric] in VALID)
        if not valid:
            flush(); points.append(None); prior = None; previous_key = None; continue
        key = (frame['segment'], floor(x/bin_seconds) if bin_seconds else i)
        if prior is not None and frame['segment'] != prior:
            flush(); points.append(None)
        elif key != previous_key: flush()
        bucket.append((i, x, y)); prior = frame['segment']; previous_key = key
    flush()
    return points


def temporal_figure(bundle, population, group, bin_seconds=0, cursor=0):
    import plotly.graph_objects as go
    figure = go.Figure()
    for metric in CHARTS[group]:
        points = series_points(bundle['frames'], population, metric, bin_seconds)
        fraction = metric in ('xy_availability', 'expected_coverage')
        label = {'unknown_detection': 'unknown', 'extrapolated': 'extrap.', 'expected_count': 'expected',
                 'expected_coverage': 'expected fraction', 'xy_availability': 'XY fraction'}.get(metric, metric)
        figure.add_trace(go.Scatter(x=[p['x'] if p else None for p in points], y=[p['y'] if p else None for p in points],
            customdata=[[p['frame_index'], p['count'], p['first_frame'], p['last_frame']] if p else [None]*4 for p in points],
            mode='lines+markers', marker=dict(size=4), name=label, connectgaps=False, yaxis='y2' if fraction else 'y',
            hovertemplate=metric+': %{y:.4f}<br>Relative %{x:.2f} s<br>N=%{customdata[1]} · frames %{customdata[2]}–%{customdata[3]}<extra></extra>'))
    duration = clock_seconds(bundle['selection']['end_timestamp'])-clock_seconds(bundle['selection']['start_timestamp'])
    for x, label in [(0, 'Official start' if bundle['selection']['phase_id'] is not None else 'Interval start'),
                     (duration, 'Official end' if bundle['selection']['phase_id'] is not None else 'Interval end')]:
        figure.add_vline(x=x, line_dash='dash', line_color='#94a3b8', annotation_text=label)
    if bundle['frames'] and bundle['frames'][cursor]['relative_seconds'] is not None:
        figure.add_vline(x=bundle['frames'][cursor]['relative_seconds'], line_color='#f59e0b')
    figure.update_layout(height=360, margin=dict(l=10, r=10, t=90, b=55), clickmode='event+select',
        xaxis_title='Relative time (s)',
        yaxis_title='Player count' if group == 'Observation coverage' else 'm²' if group == 'Hull area' else 'm',
        yaxis2=dict(title='Fraction', overlaying='y', side='right', range=[0, 1]),
        uirevision=bundle['cache_key']+population+group,
        legend=dict(orientation='h', x=0, y=1.1, yanchor='bottom', font=dict(size=10)))
    return figure
