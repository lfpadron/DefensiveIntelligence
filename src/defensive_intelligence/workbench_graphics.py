"""Presentation adapters over existing SVG/Plotly renderers and verified original metrics."""
import base64
import math
import re
from collections import Counter
import plotly.graph_objects as go
from .pose_graphics import PoseView,collective_svg,skeleton_figure,individual_svg
from .readiness_graphics import orientation_svg,individual_figure
from .replay_graphics import render_svg,ViewConfig
from .workbench_state import in_region
from .intelligence_graphics import anatomy_figure,fingerprint_figure,fingerprint_rows,matrix_figure
from .intelligence_projections import matrix_points
from .intelligence_projections import timeline_row


def metric_options(runtime,state):
    if state.domain=='xy':return sorted({r['metric'] for r in runtime.timeline if r['layer']=='Shape indicators'})
    rows=runtime.visual_rows.get('readiness',{})
    if not rows:return []
    record=next(iter(rows.values()))
    return sorted(record['anatomy']['metrics'])+['speed_mps','movement_direction','ball_relative_axial','ball_relative_directional','torso_axis_rate','torso_front_rate']


def contextual_series(runtime,state,metric):
    if state.domain=='xy':return runtime.timeline
    output=[];key=runtime.evidence.get('readiness',{}).get('key')
    for row in runtime.visual_rows.get('readiness',{}).values():
        if state.player_id is not None and row['player_id']!=state.player_id:continue
        item=row['anatomy']['metrics'].get(metric)
        if item:value,unit,status=item['value'],item['unit'],item['status']
        else:
            value=None;unit='degrees';status='NOT_EVALUATED'
            if metric=='speed_mps':value=row['movement'].get('speed_mps');unit='m/s'
            elif metric=='movement_direction':value=row['movement'].get('direction')
            elif metric.startswith('ball_relative_') and row['relative']['kind']=='ball':value=row['relative'][metric.removeprefix('ball_relative_')]['signed']
            elif metric in ('torso_axis_rate','torso_front_rate'):value=row['dynamics'][metric.removesuffix('_rate')]['raw_rate_deg_s'];unit='degrees/s'
            if value is not None:status='EVALUABLE'
        output.append(timeline_row('Readiness metrics',row,metric,value,unit,key,'pose',player_id=row['player_id'],status=status,temporal_valid=row['temporal_valid']))
    return output


def shape_overlay(svg,geometry,layers):
    if not geometry:return svg
    extra=[]
    if 'Convex hull' in layers and geometry.get('hull_kind')=='polygon':
        points=' '.join(f'{p[0]},{-p[1]}' for p in geometry['hull'])
        extra.append(f'<polygon points="{points}" fill="#38bdf8" fill-opacity=".12" stroke="#38bdf8" stroke-width=".3"/>')
    if 'Bounding rectangle' in layers:
        x0,y0,x1,y1=geometry['bounds'];extra.append(f'<rect x="{x0}" y="{-y1}" width="{x1-x0}" height="{y1-y0}" fill="none" stroke="#facc15" stroke-width=".3" stroke-dasharray="1 .7"/>')
    if 'Centroid' in layers:
        x,y=geometry['centroid'];extra.append(f'<path d="M {x-1} {-y} H {x+1} M {x} {-y-1} V {-y+1}" stroke="#fef08a" stroke-width=".4"/>')
    return svg.replace('</svg>',''.join(extra)+'</svg>')


def add_direction(svg,origin,angle,color,label):
    if origin is None or angle is None:return svg
    v=[2.5*math.cos(math.radians(angle)),2.5*math.sin(math.radians(angle))];x,y=origin;a,b=x+v[0],y+v[1]
    wings=[(a-.6*math.cos(math.radians(angle+q)),b-.6*math.sin(math.radians(angle+q))) for q in (-30,30)]
    return svg.replace('</svg>',f'<g stroke="{color}" stroke-width=".23" fill="none"><title>{label}</title><path d="M{x} {-y} L{a} {-b} M{wings[0][0]} {-wings[0][1]} L{a} {-b} L{wings[1][0]} {-wings[1][1]}"/></g></svg>')


def action_svg(runtime,state,snapshot):
    if snapshot is None:return '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="450"><text x="40" y="80">No exact observation at the requested time. No interpolation.</text></svg>'
    if state.perspective=='Individual Analysis':
        player=next((p for p in snapshot['players'] if p['player_id']==state.player_id),None)
        return individual_svg(player,PoseView(quality='Joint quality' in state.layers)) if player and player['available_joints'] else '<svg xmlns="http://www.w3.org/2000/svg" width="800" height="450"><text x="40" y="80">Selected player: original joints unavailable.</text></svg>'
    if state.perspective=='Tactical View':
        config=ViewConfig(identifiers='Player IDs' in state.layers,numbers=False,selected=(state.player_id,),possession=False,player_trails='Trails' in state.layers)
        visual=dict(snapshot,players=snapshot['players'] if 'Players' in state.layers else [],ball=snapshot['ball'] if 'Ball' in state.layers else dict(xy=None))
        svg=render_svg(visual,config,runtime.trails(state) if 'Trails' in state.layers else [])
        row=runtime.shape_at(snapshot);svg=shape_overlay(svg,row and row.get('geometry'),state.layers)
    elif state.perspective=='Orientation View':
        records=runtime.readiness_at(snapshot)
        layers=[name for name in ('shoulder','hip','axis','front','target') if name in state.layers]
        svg=orientation_svg(snapshot,records,layers)
        for row in records:
            if 'Player movement' in state.layers:svg=add_direction(svg,row['xy'],row['movement']['direction'],'#ff7fa7','Observed player displacement, separate from body orientation')
            if 'Ball direction' in state.layers and snapshot['ball']['xy'] is not None and row['xy'] is not None:
                a,b=row['xy'],snapshot['ball']['xy'];svg=svg.replace('</svg>',f'<path d="M{a[0]} {-a[1]} L{b[0]} {-b[1]}" stroke="#6ef3d1" stroke-width=".12" stroke-dasharray=".4 .4"/></svg>')
        if 'Ball movement' in state.layers:
            rows=[r for r in runtime.rows.get('pose',[]) if r['clock_us']==state.requested_us-40_000]
            if len(rows)==1 and rows[0]['frame']==snapshot['frame']-1:
                prior=runtime.pose.state(rows[0])['ball']['xy'];current=snapshot['ball']['xy']
                if prior is not None and current is not None and prior!=current:
                    angle=math.degrees(math.atan2(current[1]-prior[1],current[0]-prior[0]));svg=add_direction(svg,current,angle,'#ffffff','Original ball displacement over 0.04 seconds')
    else:
        players=[p for p in snapshot['players'] if in_region(p,state.region)]
        svg=collective_svg(dict(snapshot,players=players),PoseView(labels='Player IDs' in state.layers,quality='Joint quality' in state.layers,ball='Ball' in state.layers))
    if state.region:
        x0,y0,x1,y1=state.region;svg=svg.replace('</svg>',f'<rect x="{x0}" y="{-y1}" width="{x1-x0}" height="{y1-y0}" fill="none" stroke="#fda4af" stroke-width=".35" stroke-dasharray="1 .6"/></svg>')
        if state.perspective=='Regional Pose View' and state.zoom_region:svg=re.sub(r'viewBox="[^"]+"',f'viewBox="{x0} {-y1} {x1-x0} {y1-y0}"',svg,count=1)
    return svg


def action_figure(runtime,state,snapshot,sequence=False):
    if state.perspective=='Individual Analysis' and snapshot is not None:
        player=next((p for p in snapshot['players'] if p['player_id']==state.player_id),None)
        view=PoseView(camera=state.camera,camera_revision=state.camera_revision,quality='Joint quality' in state.layers)
        record=next((r for r in runtime.readiness_at(snapshot) if r['player_id']==state.player_id),None)
        if sequence:fig=skeleton_figure(runtime.motion(state),view)
        elif record:fig=individual_figure(snapshot,record,view)
        else:fig=skeleton_figure([dict(frame=snapshot['frame'],timestamp=snapshot['timestamp'],player=player)],view)
        if player is None or not player['available_joints']:fig.add_annotation(text='No original joints for this player at this time',x=.5,y=.5,xref='paper',yref='paper',showarrow=False)
        fig.update_layout(height=480);return fig
    svg=action_svg(runtime,state,snapshot);match=re.search(r'viewBox="([^"]+)"',svg)
    if match:lx,top,w,h=map(float,match.group(1).split());bottom=-(top+h);upper=-top
    else:lx,top,w,h,bottom,upper=-60,-40,120,80,-40,40
    fig=go.Figure();fig.add_layout_image(dict(source='data:image/svg+xml;base64,'+base64.b64encode(svg.encode()).decode(),xref='x',yref='y',x=lx,y=upper,sizex=w,sizey=h,sizing='stretch',layer='below'))
    if snapshot is not None and (state.perspective!='Tactical View' or 'Players' in state.layers):
        players=[p for p in snapshot['players'] if p['xy'] is not None and (state.perspective!='Regional Pose View' or in_region(p,state.region))]
        for detection in ('detected','extrapolated','unknown'):
            group=[p for p in players if p['detection']==detection]
            if not group:continue
            fig.add_trace(go.Scatter(x=[p['xy'][0] for p in group],y=[p['xy'][1] for p in group],mode='markers',
                marker=dict(size=[10 if p['player_id']==state.player_id else 3 if state.perspective=='Regional Pose View' and p.get('available_joints') else 8 for p in group],color=['#fff176' if p['player_id']==state.player_id else '#ffac51' if p['team_id']==snapshot['teams'][0]['id'] else '#68caff' for p in group],symbol={'detected':'circle','extrapolated':'square-open','unknown':'diamond-open'}[detection]),
                text=[p['name'] for p in group],customdata=[['player',p['player_id']] for p in group],name=detection,
                hovertemplate='%{text} · ID %{customdata[1]}<br>Original XY %{x}, %{y}<extra>%{fullData.name}</extra>'))
    fig.update_layout(height=480,margin=dict(l=5,r=5,t=15,b=5),xaxis=dict(range=[lx,lx+w],visible=False),
        yaxis=dict(range=[bottom,upper],visible=False,scaleanchor='x'),dragmode='select',clickmode='event+select',
        uirevision=str((state.perspective,state.region,state.zoom_region,state.camera_revision)),legend=dict(orientation='h',y=1.02),plot_bgcolor='#102d25')
    return fig


def contextual_metrics(runtime,state,snapshot):
    shape=runtime.shape_at(snapshot) if state.perspective=='Tactical View' else None
    if shape:return dict(scope='Original analyzed team/population; region never changes these metrics',population=runtime.request.population,metrics=shape['metrics'],quality=shape['quality'])
    if state.perspective=='Tactical View':return dict(status='Compatible Shape observation unavailable',population=runtime.request.population)
    if snapshot is None:return dict(status='No exact source observation')
    if state.perspective=='Regional Pose View':
        players=[p for p in snapshot['players'] if in_region(p,state.region)]
        return dict(scope='Regional descriptive observations, not team metrics',region=state.region,players=len(players),with_joints=sum(bool(p['available_joints']) for p in players),
            joint_observations=sum(p['available_joints'] for p in players),detections=dict(Counter(p['detection'] for p in players)),
            players_without_xy=sum(p['xy'] is None for p in snapshot['players']),synchronization=snapshot.get('synchronization',{}).get('status'),
            joint_errors=[dict(player_id=p['player_id'],available=p['available_joints'],errors=[{k:j[k] for k in ('joint','p90_mae_cm','error_status')} for j in p['joints'] if j['available']]) for p in players])
    records=runtime.readiness_at(snapshot)
    chosen=[r for r in records if state.player_id is None or r['player_id']==state.player_id]
    summaries=runtime.evidence.get('readiness',{}).get('projection',{}).get('matrix',[])
    return dict(status='Existing executed Readiness evidence' if chosen else 'Compatible Readiness observation unavailable',
        records=[{k:r[k] for k in ('player_id','frame','clock_us','anatomy','relative','dynamics','movement','synchronization')} for r in chosen],
        player_summaries=[r for r in summaries if r['player_id']==state.player_id])


def integrated_figure(runtime,state,kind,metric=None):
    if kind=='Anatomy':
        fig=anatomy_figure(runtime.timeline,['Candidate moments','Recovery moments','Breakdown candidates'])
        fig.add_vline(x=state.requested_us/1e6,line_color='#facc15');return fig,'timeline'
    if kind=='Readiness Matrix':
        return matrix_figure(matrix_points(runtime.evidence.get('readiness',{}).get('projection',{}).get('matrix',[]))),'matrix'
    if kind=='Recovery Fingerprint':
        fp=runtime.evidence.get('recovery',{}).get('projection',{}).get('fingerprint',[])
        fp=[f for f in fp if not state.candidate or f['candidate_id']==state.candidate]
        if fp and not state.candidate:fp=[f for f in fp if f['candidate_id']==fp[0]['candidate_id']]
        fig=fingerprint_figure(fp,'Recovery Magnitude');rows=fingerprint_rows(fp)
        for trace in fig.data:
            matches=[r for r in rows if r['anchor']==trace.name]
            trace.customdata=[[r.get('period',state.period),'xy',r.get('clock_us')] for r in matches]
        return fig,'fingerprint'
    layer='Shape indicators' if state.perspective=='Tactical View' else 'Readiness metrics'
    fig=anatomy_figure(contextual_series(runtime,state,metric or state.metric),[layer],[metric or state.metric],[state.player_id] if state.player_id else None)
    fig.add_vline(x=state.requested_us/1e6,line_color='#facc15');fig.update_layout(height=300,title='Contextual metric · original observations');return fig,'timeline'
