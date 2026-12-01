"""Result-only timeline and real representative-frame selection."""
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from .breakdown_contracts import INDICATORS
from .contextual_contracts import clock_seconds
from .shape_contracts import UNITS


def timeline_figure(result, metric, cursor=0):
    figure = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[.76, .24], vertical_spacing=.12)
    timeline = result['timeline']; start = clock_seconds(result['selection']['start_timestamp'])
    for key, label in [('value', INDICATORS[metric]), ('reference', 'Reference median'), ('threshold', 'Value threshold')]:
        xs, ys, custom = [], [], []; previous = None
        for row in timeline:
            if previous is not None and row['segment'] != previous: xs.append(None); ys.append(None); custom.append(None)
            xs.append(row['relative_seconds']); ys.append(row['indicators'][metric][key]); custom.append([row['frame_index']])
            previous = row['segment']
        figure.add_trace(go.Scatter(x=xs, y=ys, customdata=custom, name=label, mode='lines+markers',
            marker=dict(size=3), connectgaps=False, line=dict(dash='dash' if key != 'value' else 'solid'),
            hovertemplate='%{x:.2f} s · %{y:.4g}<extra>%{fullData.name}</extra>'), row=1, col=1)
    for candidate in result['candidates']:
        end = candidate['end_us'] if candidate['end_known'] else candidate['last_us']
        figure.add_vrect(x0=candidate['start_us']/1e6-start, x1=end/1e6-start,
            fillcolor='#eab308', opacity=.12, line_width=0, row=1, col=1)
    for field, label, symbol in [('start_index', 'Start', 'triangle-up'), ('confirmation_index', 'Confirmed', 'diamond'),
                                  ('peak_index', 'Indicator peak', 'star'), ('end_index', 'Evaluated end', 'triangle-down')]:
        indexes = ([c['peaks'][metric]['frame_index'] for c in result['candidates'] if metric in c['peaks']]
            if field == 'peak_index' else [c[field] for c in result['candidates'] if c[field] is not None])
        figure.add_trace(go.Scatter(x=[timeline[i]['relative_seconds'] for i in indexes],
            y=[timeline[i]['indicators'][metric]['value'] for i in indexes], customdata=[[i] for i in indexes],
            mode='markers', name=label, marker=dict(symbol=symbol, size=10)), row=1, col=1)
    quality = result['observation_quality']
    for field, label in [('included', 'Included'), ('detected', 'Detected'), ('extrapolated', 'Extrapolated')]:
        figure.add_trace(go.Scatter(x=[r['relative_seconds'] for r in timeline], y=[q[field] for q in quality],
            customdata=[[i] for i in range(len(timeline))], mode='markers', name=label, marker=dict(size=4)), row=2, col=1)
    for condition, label, symbol in [(lambda i: quality[i]['composition_changed'], 'Composition differs', 'x'),
                                    (lambda i: timeline[i]['decision'] is None, 'Not evaluated', 'square-open')]:
        indexes = [i for i in range(len(timeline)) if condition(i)]
        figure.add_trace(go.Scatter(x=[timeline[i]['relative_seconds'] for i in indexes], y=[0]*len(indexes),
            customdata=[[i] for i in indexes], mode='markers', name=label, marker=dict(symbol=symbol, size=7)), row=2, col=1)
    bounds = set()
    for context in result['context']:
        for phase in context['phases']:
            for name in ('time_start', 'time_end'):
                seconds = clock_seconds(phase.get(name))
                if seconds is not None: bounds.add(seconds-start)
    times = [r['relative_seconds'] for r in timeline if r['relative_seconds'] is not None]
    if times:
        for bound in sorted(bounds):
            if min(times) <= bound <= max(times): figure.add_vline(x=bound, line_dash='dot', line_color='#94a3b8', row=1, col=1)
        x = timeline[cursor]['relative_seconds']
        if x is not None: figure.add_vline(x=x, line_color='#d97706')
    figure.update_yaxes(title_text=UNITS[metric], row=1, col=1)
    figure.update_yaxes(title_text='Players', row=2, col=1)
    figure.update_xaxes(title_text='Relative time (s)', row=2, col=1)
    figure.update_layout(height=600, margin=dict(l=10, r=10, t=115, b=40),
        legend=dict(orientation='h', y=1.22, x=0, font=dict(size=10)), clickmode='event+select')
    return figure


def catalog_rows(result):
    rows = []
    for c in result['candidates']:
        name = c['representative_peak_indicator']; peak = c['peaks'].get(name, {})
        rows.append(dict(candidate_id=c['candidate_id'], period=c['period'], start_time=result['timeline'][c['start_index']]['timestamp'],
            supported_duration_s=c['supported_seconds'], span_s=c['span_seconds'], triggering_indicators=', '.join(c['triggering_indicators']),
            peak_indicator=name, peak_absolute_change=peak.get('absolute'), peak_unit=UNITS.get(name),
            official_phase=', '.join(map(str, c['official_phases'])), observation_quality=c['observation_quality'],
            context_availability=', '.join(k for k, v in c['context_availability'].items() if v) or 'Unavailable',
            end='Evaluated threshold end' if c['end_known'] else 'Unknown · '+c['end_reason']))
    return rows
