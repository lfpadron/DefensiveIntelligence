"""Display stored recovery evidence; no metric or criterion recalculation."""
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from .shape_temporal import contiguous


def timeline_figure(candidate, metric, cursor):
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, row_heights=[.76, .24], vertical_spacing=.09)
    rows = candidate['timeline']; x = []; values = []; refs = []; low = []; high = []; custom = []; previous = None
    for row in rows:
        if previous and not contiguous(previous, row):
            x.append(None); values.append(None); refs.append(None); low.append(None); high.append(None); custom.append([None])
        v = row['indicators'][metric]; x.append(row['clock_us']/1e6); values.append(v['value']); refs.append(v['reference'])
        low.append(v['lower']); high.append(v['upper']); custom.append([row['frame_index']]); previous = row
    for label, data in [('Original value', values), ('Frozen reference', refs), ('Band lower', low), ('Band upper', high)]:
        fig.add_trace(go.Scatter(x=x, y=data, name=label, mode='lines+markers' if label == 'Original value' else 'lines',
            customdata=custom, connectgaps=False), row=1, col=1)
    original = candidate['original_candidate']
    fig.add_vrect(x0=original['start_us']/1e6, x1=(original['end_us'] or original['last_us'])/1e6, fillcolor='orange', opacity=.12, line_width=0, row=1, col=1)
    for run in candidate['intervals']:
        fig.add_vrect(x0=run['start_us']/1e6, x1=run['last_us']/1e6, fillcolor='green', opacity=.12, line_width=0, row=1, col=1)
    markers = [('Indicator peak', original['peaks'].get(metric, {}).get('frame_index')),
        ('First return', candidate['summary']['first_return_index']), ('Confirmation', candidate['summary']['confirmation_index'])]
    for label, index in markers:
        row = next((r for r in rows if r['frame_index'] == index), None)
        if row:
            fig.add_trace(go.Scatter(x=[row['clock_us']/1e6], y=[row['indicators'][metric]['value']], name=label,
                mode='markers', marker=dict(size=13, symbol='star'), customdata=[[index]]), row=1, col=1)
        elif label == 'Indicator peak' and metric in original['peaks']:
            peak = original['peaks'][metric]
            fig.add_trace(go.Scatter(x=[peak['clock_us']/1e6], y=[peak['value']], name=label+' (before search anchor)',
                mode='markers', marker=dict(size=13, symbol='star'), customdata=[[index]]), row=1, col=1)
    for field, label in [('included', 'Players'), ('detected', 'Detected'), ('extrapolated', 'Extrapolated'), ('composition_changed', 'Composition changed')]:
        fig.add_trace(go.Scatter(x=[q['clock_us']/1e6 for q in candidate['observation_quality']],
            y=[int(q[field]) for q in candidate['observation_quality']], name=label, mode='markers'), row=2, col=1)
    for context in candidate['context']:
        if context.get('context_changed'): fig.add_vline(x=context['clock_us']/1e6, line_dash='dot', line_color='grey', row=1, col=1)
    selected = next((r for r in rows if r['frame_index'] == cursor), None)
    if selected: fig.add_vline(x=selected['clock_us']/1e6, line_color='gold', row=1, col=1)
    if candidate['window']['applicable']: fig.add_vline(x=candidate['window']['effective_end_us']/1e6, line_dash='dash', line_color='grey', row=1, col=1)
    fig.update_layout(height=610, margin=dict(t=100), legend=dict(orientation='h', y=1.2))
    fig.update_xaxes(title_text='Original period clock (s)', row=2, col=1)
    return fig
