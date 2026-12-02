"""Observation-only figures and dependency-free static SVG representations."""
from collections import defaultdict
from html import escape
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from .intelligence_projections import finite


def anatomy_figure(rows,layers,metrics=None,players=None):
    active=[r for r in rows if r['layer'] in layers and (not metrics or r['metric'] in metrics)
        and (not players or r.get('player_id') is None or r['player_id'] in players)]
    selected=[l for l in layers if any(r['layer']==l for r in active)]
    fig=make_subplots(rows=max(1,len(selected)),cols=1,shared_xaxes=True,subplot_titles=selected,vertical_spacing=.04)
    groups=defaultdict(list)
    for row in active: groups[(row['layer'],row['metric'],row.get('player_id'),row['unit'])].append(row)
    for (layer,metric,pid,unit),points in groups.items():
        # Markers deliberately do not bridge missing clocks, angular wraps or periods.
        fig.add_trace(go.Scatter(x=[r['clock_us']/1e6 for r in points],y=[r['value'] for r in points],mode='markers',
            name=f'{metric}'+(f' · {pid}' if pid else '')+f' [{unit}]',marker=dict(size=5),
            customdata=[[r['period'],r['frame_domain'],r['frame'],r.get('player_id'),r['provenance'],r['clock_us']] for r in points],
            hovertemplate='%{x}s · %{y}<br>P%{customdata[0]} %{customdata[1]} frame %{customdata[2]}<extra>%{fullData.name}</extra>'),
            row=selected.index(layer)+1,col=1)
    fig.update_layout(height=max(350,180*len(selected)),title='Anatomy of a Defensive Breakdown',showlegend=len(groups)<12)
    fig.update_xaxes(title_text='Original clock (s) · one period',row=max(1,len(selected)),col=1)
    return fig


def fingerprint_rows(fingerprint, view='Recovery Magnitude'):
    rows=[]
    for f in fingerprint:
        common=dict(indicator=f['indicator'],candidate_id=f['candidate_id'],source_key=f['source_key'])
        if view=='Recovery Magnitude':
            for m in f['metrics']:
                rows.append(dict(common,**{k:v for k,v in m.items() if k!='peak'},peak_value=m['peak']['value'],
                    metric_scope='Independent indicator value at combined anchor'))
        elif view=='Recovery Timing':
            rows.append(dict(common,scope='Individual',first_return_seconds=f['individual_seconds_to_first_return'],
                confirmation_seconds=f['individual_seconds_to_confirmation'],anchor_us=f['window'].get('start_us'),
                effective_seconds=f['window'].get('effective_seconds'),status=(f['individual'] or {}).get('status','Not evaluated')))
        elif view=='Stability':
            for interval in (f['individual'] or {}).get('intervals',[]):
                rows.append(dict(common,scope='Individual',**interval,persistence_required=f['persistence_seconds'],censoring=(f['individual'] or {}).get('censoring')))
        else:
            rows.append(dict(common,population=f['population'],coverage=f['combined'].get('coverage'),
                composition_conditioned=f['combined'].get('composition_conditioned'),warnings=f['warnings'],
                censoring=(f['individual'] or {}).get('censoring'),status=(f['individual'] or {}).get('status','Not evaluated')))
    return rows


def fingerprint_figure(fingerprint,view,metric='proportion'):
    rows=fingerprint_rows(fingerprint,view);fig=go.Figure()
    multiple=len({r['candidate_id'] for r in rows})>1
    def label(r):return r['indicator']+(f" · {r['candidate_id']}" if multiple else '')
    if view=='Recovery Magnitude':
        for anchor in dict.fromkeys(r['anchor'] for r in rows):
            group=[r for r in rows if r['anchor']==anchor]
            fig.add_trace(go.Bar(x=[label(r) for r in group],y=[r.get(metric) for r in group],name=anchor))
        fig.update_yaxes(title_text=metric+' [%]' if metric=='proportion' else metric+' [original unit]')
    elif view=='Recovery Timing':
        for m in ('first_return_seconds','confirmation_seconds'):
            fig.add_trace(go.Scatter(x=[label(r) for r in rows],y=[r[m] for r in rows],mode='markers',name=m))
        fig.update_yaxes(title_text='Seconds from recovery search anchor')
    elif view=='Stability':
        fig.add_trace(go.Bar(x=[label(r) for r in rows],y=[r['stability_seconds'] for r in rows],name='Observed individual runs'))
        fig.update_yaxes(title_text='Supported seconds')
    else:
        fig.add_trace(go.Bar(x=[label(r) for r in rows],y=[r['coverage'] for r in rows],name='Combined window coverage (shared context)'))
    fig.update_layout(title='Defensive Recovery Fingerprint · '+view,barmode='group',height=420)
    return fig


def matrix_figure(points):
    fig=go.Figure()
    for state in dict.fromkeys(p['state'] for p in points):
        group=[p for p in points if p['plot_eligible'] and p['state']==state]
        if not group:continue
        fig.add_trace(go.Scatter(x=[p['x'] for p in group],y=[p['y'] for p in group],mode='markers+text',
            text=[p['name'] for p in group],textposition='top center',name=state,marker=dict(size=12),
            customdata=[[p['player_id'],p['anchor']['period'],p['anchor']['clock_us'],p['source_key']] for p in group],
            hovertemplate='%{text}<br>%{x}° · %{y}<extra>%{fullData.name}</extra>'))
    first=points[0] if points else {}
    fig.update_layout(title='Defensive Readiness Matrix',height=450,
        xaxis_title=f"Prior {first.get('domain','')} orientation · {first.get('reference','')} (°)",yaxis_title=first.get('motion','Movement'))
    return fig


def static_svg(title,points,x_label,y_label):
    """Same exported observations, markers only, nulls omitted with explicit count."""
    valid=[p for p in points if finite(p.get('x')) and finite(p.get('y'))];w,h=1000,500
    xs=[p['x'] for p in valid];ys=[p['y'] for p in valid]
    xmin,xmax=(min(xs),max(xs)) if xs else (0,1);ymin,ymax=(min(ys),max(ys)) if ys else (0,1)
    def x(v):return 80+(v-xmin)/max(xmax-xmin,1e-9)*850
    def y(v):return 410-(v-ymin)/max(ymax-ymin,1e-9)*310
    text=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect width="100%" height="100%" fill="white"/><g font-family="sans-serif" fill="#183044"><text x="30" y="35" font-size="22">{escape(title)}</text><text x="30" y="65">{len(valid)} observations; {len(points)-len(valid)} unavailable. No interpolation. Eligibility: Unverified.</text><path d="M80 90V410H940" fill="none" stroke="#789"/>'
    for p in valid:text+=f'<circle cx="{x(p["x"]):.3f}" cy="{y(p["y"]):.3f}" r="4" fill="#087e8b"><title>{escape(str(p))}</title></circle>'
    text+=f'<text x="80" y="435">{xmin:g}</text><text x="880" y="435">{xmax:g}</text><text x="10" y="105">{ymax:g}</text><text x="10" y="410">{ymin:g}</text><text x="300" y="475">{escape(x_label)}</text><text x="80" y="85">{escape(y_label)}</text></g></svg>'
    return text
