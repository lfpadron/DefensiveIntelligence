"""Pure visual transforms. Joint XY is already on the pitch; Z is not grass height."""
from dataclasses import asdict, dataclass
from html import escape
import json
import math
import re
import plotly.graph_objects as go

from .pose_contracts import SKELETON
from .replay_graphics import ViewConfig, render_svg, screen_xy


@dataclass(frozen=True)
class PoseView:
    teams: tuple = ()
    players: tuple = ()
    labels: bool = True
    joints: bool = True
    skeleton: bool = True
    xy_overlay: bool = False
    ball: bool = True
    rotate: bool = False
    quality: bool = False
    error_threshold_cm: float = 20.0
    center: bool = True
    joint_labels: bool = False
    camera: str = 'Oblique'
    camera_revision: int = 0
    pitch_zoom: float = 1.0

    def __post_init__(self):
        if not math.isfinite(self.error_threshold_cm) or self.error_threshold_cm<0:
            raise ValueError('Error threshold must be finite nonnegative cm')
        if not 1<=self.pitch_zoom<=15: raise ValueError('Pitch zoom outside visual bounds')


def visible_players(state, view):
    return [p for p in state['players'] if (not view.teams or p['team_id'] in view.teams)
            and (not view.players or p['player_id'] in view.players)]


def quality_color(joint, threshold):
    if joint['error_status']!='valid': return '#bdbdbd'
    return '#ef5b75' if joint['p90_mae_cm']>threshold else '#54cda0'


def anatomy_color(name):
    return '#f5a742' if name.startswith('l') else '#68baff' if name.startswith('r') else '#cc94ef'


def collective_svg(state, view=None):
    view = view or PoseView(); players = visible_players(state,view)
    # Large position markers would occlude metre-scale skeletons. Keep full markers only for absent poses.
    background = dict(state,players=[p for p in players if not p['available_joints']],ball=state['ball'] if view.ball else dict(xy=None))
    svg = render_svg(background,ViewConfig(numbers=view.labels,rotate=view.rotate,possession=False))
    items = ['<g aria-label="Original Body Pose joints, in pitch metres">']
    team_ids = [t.get('id') for t in state['teams']]
    for player in players:
        color = '#ffac51' if player['team_id']==team_ids[0] else '#68caff' if len(team_ids)>1 and player['team_id']==team_ids[1] else '#e4c7ff'
        js = {j['joint']:j for j in player['joints'] if j['available']}
        if js and player['xy']:
            x,y=screen_xy(player['xy'],view.rotate)
            if player['detection']=='detected':items.append(f'<circle cx="{x}" cy="{y}" r="{.16/min(4,view.pitch_zoom)}" fill="{color}"/>')
            elif player['detection']=='extrapolated':items.append(f'<rect x="{x-.2}" y="{y-.2}" width=".4" height=".4" fill="none" stroke="{color}" stroke-width=".08"/>')
            else:items.append(f'<path d="M {x} {y-.2} L {x+.2} {y} L {x} {y+.2} L {x-.2} {y} Z" fill="none" stroke="{color}" stroke-width=".08"/>')
            if view.labels:items.append(f'<text x="{x+.8}" y="{y-.8}" font-family="sans-serif" font-size="{1.2/math.sqrt(view.pitch_zoom)}" fill="white">{escape(str(player["number"] if player["number"] is not None else player["player_id"]))}</text>')
        if view.skeleton:
            for a,b in SKELETON:
                if a in js and b in js:
                    pa,pb = screen_xy(js[a]['xyz'][:2],view.rotate),screen_xy(js[b]['xyz'][:2],view.rotate)
                    items.append(f'<path d="M {pa[0]} {pa[1]} L {pb[0]} {pb[1]}" stroke="{color}" stroke-width="{.13/min(4,view.pitch_zoom)}" fill="none"/>')
        if view.joints:
            for name,j in js.items():
                x,y = screen_xy(j['xyz'][:2],view.rotate)
                c = quality_color(j,view.error_threshold_cm) if view.quality else color
                title = escape(f"Player {player['player_id']} · {name} · XYZ {j['xyz']} · p90 {j['p90_mae_cm']} cm")
                items.append(f'<circle cx="{x}" cy="{y}" r="{.09/min(3,view.pitch_zoom)}" fill="{c}"><title>{title}</title></circle>')
        reference = player['xy_reference']
        if view.xy_overlay and reference['status']=='verified' and reference['xy']:
            x,y = screen_xy(reference['xy'],view.rotate)
            items.append(f'<path d="M {x-.6} {y} H {x+.6} M {x} {y-.6} V {y+.6}" stroke="#fff27a" stroke-width=".18"><title>Verified XY reference; separate product</title></path>')
    items.append('</g>')
    svg=svg.replace('</svg>',''.join(items)+'</svg>')
    if view.pitch_zoom==1:
        # Preserve out-of-pitch joint observations too, even when the XY anchor is inside.
        match=re.search(r'viewBox="([^"]+)"',svg)
        if match is None:raise ValueError('Pitch SVG has no viewport')
        box=[float(v) for v in match.group(1).split()]
        points=[screen_xy(j['xyz'][:2],view.rotate) for p in players for j in p['joints'] if j['available']]
        left=min([box[0]]+[p[0]-2 for p in points]);top=min([box[1]]+[p[1]-2 for p in points])
        right=max([box[0]+box[2]]+[p[0]+2 for p in points]);bottom=max([box[1]+box[3]]+[p[1]+2 for p in points])
        svg=re.sub(r'viewBox="[^"]+"',f'viewBox="{left} {top} {right-left} {bottom-top}"',svg,count=1)
    if view.pitch_zoom>1:
        points=[screen_xy(p['xy'],view.rotate) for p in players if p['xy']]
        centre=points[0] if view.players and points else tuple(sum(p[i] for p in points)/len(points) for i in range(2)) if points else (0,0)
        width=(state['pitch']['length_m']+10)/view.pitch_zoom;height=(state['pitch']['width_m']+12)/view.pitch_zoom
        svg=re.sub(r'viewBox="[^"]+"',f'viewBox="{centre[0]-width/2} {centre[1]-height/2} {width} {height}"',svg,count=1)
    return svg


CAMERAS = {'Oblique':dict(x=1.5,y=-1.5,z=1), 'Front (XZ)':dict(x=0,y=-2.5,z=.1),
           'Side (YZ)':dict(x=2.5,y=0,z=.1),'Top (XY)':dict(x=0,y=0,z=2.5)}


def skeleton_figure(postures, view=None):
    view = view or PoseView()
    all_points = [j['xyz'] for p in postures if p['player'] for j in p['player']['joints'] if j['available']]
    first = next((p['player'] for p in postures if p['player'] and p['player']['available_joints']),None)
    initial = [j['xyz'] for j in first['joints'] if j['available']] if first else []
    origin = tuple(sum(p[i] for p in initial)/len(initial) for i in range(3)) if initial and view.center else (0,0,0)
    figure = go.Figure()
    for i,posture in enumerate(postures):
        player = posture['player']
        if player is None: continue
        js = {j['joint']:j for j in player['joints'] if j['available']}
        if not js: continue
        def transformed(name):
            p = js[name]['xyz']; v = tuple(p[k]-origin[k] for k in range(3))
            return (-v[0],-v[1],v[2]) if view.rotate else v
        opacity = .25+.75*(i+1)/max(1,len(postures))
        label = f"{posture['timestamp']} · frame {posture['frame']}"
        if view.skeleton:
            for group, color in (('left','#f5a742'),('right','#68baff'),('centre','#cc94ef')):
                coords = [[],[],[]]
                for a,b in SKELETON:
                    segment_group = 'left' if a.startswith('l') or b.startswith('l') else 'right' if a.startswith('r') or b.startswith('r') else 'centre'
                    if segment_group!=group or a not in js or b not in js: continue
                    for k in range(3): coords[k].extend([transformed(a)[k],transformed(b)[k],None])
                figure.add_trace(go.Scatter3d(x=coords[0],y=coords[1],z=coords[2],mode='lines',
                    line=dict(color=color,width=5),opacity=opacity,name=label+' · '+group,
                    legendgroup=str(i),showlegend=group=='centre',hoverinfo='skip'))
        if view.joints:
            names = list(js); points = [transformed(name) for name in names]
            colors = [quality_color(js[n],view.error_threshold_cm) if view.quality else anatomy_color(n) for n in names]
            symbols = ['diamond' if js[n]['error_status']!='valid' else 'x' if view.quality and js[n]['p90_mae_cm']>view.error_threshold_cm else 'circle' for n in names]
            figure.add_trace(go.Scatter3d(x=[p[0] for p in points],y=[p[1] for p in points],z=[p[2] for p in points],
                mode='markers+text' if view.joint_labels else 'markers',text=names,textposition='top center',
                marker=dict(size=4,color=colors,symbol=symbols),opacity=opacity,
                customdata=[[str(js[n]['xyz']),str(js[n]['p90_mae_cm']),js[n]['error_status']] for n in names],
                hovertemplate='%{text}<br>Original XYZ: %{customdata[0]} m<br>Provider p90: %{customdata[1]} cm<br>%{customdata[2]}<extra>'+escape(label)+'</extra>',
                name=label,showlegend=False))
    figure.update_layout(height=560,margin=dict(l=0,r=0,t=30,b=0),
        title='Original postures · '+('shared visual centre' if view.center else 'source coordinates'),
        scene=dict(aspectmode='data',xaxis_title='X (m)',yaxis_title='Y (m)',zaxis_title='Z (m; not height above grass)',
            camera=dict(eye=CAMERAS.get(view.camera,CAMERAS['Oblique'])),dragmode='orbit'),
        uirevision=f'{view.camera}-{view.camera_revision}-{view.center}-{view.rotate}',
        meta=dict(origin_m=origin,rotation_degrees=180 if view.rotate else 0,view=asdict(view),
                  available_points=len(all_points),transform_scope='visual only; one shared origin for entire motion sequence'))
    return figure


def individual_svg(player, view=None):
    """Offline static XZ projection; interactive 3D PNG export is supplied by Plotly's toolbar."""
    view = view or PoseView(); js = {j['joint']:j for j in player['joints'] if j['available']}
    points = [(j['xyz'][0],-j['xyz'][2]) for j in js.values()]
    lo = min([p[0] for p in points] or [0])-.3; hi=max([p[0] for p in points] or [1])+.3
    top=min([p[1] for p in points] or [0])-.3; bottom=max([p[1] for p in points] or [1])+.3
    result=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{lo} {top} {hi-lo} {bottom-top}" style="background:#122332;max-height:600px">',
        '<title>Original pose XZ projection</title>', '<metadata>'+escape(json.dumps(dict(player_id=player['player_id'],projection='X,-Z; source metres',view=asdict(view))))+'</metadata>']
    for a,b in SKELETON:
        if a in js and b in js:
            pa,pb=js[a]['xyz'],js[b]['xyz']
            result.append(f'<path d="M {pa[0]} {-pa[2]} L {pb[0]} {-pb[2]}" stroke="{anatomy_color(b)}" stroke-width=".015"/>')
    for name,j in js.items():
        color = quality_color(j,view.error_threshold_cm) if view.quality else anatomy_color(name)
        result.append(f'<circle cx="{j["xyz"][0]}" cy="{-j["xyz"][2]}" r=".018" fill="{color}"><title>{escape(name)}</title></circle>')
    return ''.join(result)+'</svg>'
