"""Dependency-free SVG in canonical metres. Original coordinates never change."""
from dataclasses import dataclass, asdict
from html import escape
import json


@dataclass(frozen=True)
class ViewConfig:
    identifiers: bool = False
    names: bool = False
    numbers: bool = True
    extrapolated: bool = True
    player_trails: bool = False
    ball_trail: bool = False
    selection: bool = True
    possession: bool = True
    phase: bool = True
    events: bool = True
    quality: bool = True
    rotate: bool = False
    selected: tuple = ()
    trail_seconds: float = 2.0


def screen_xy(point, rotate=False):
    x,y = point
    return (-x,y) if rotate else (x,-y)


def render_svg(state, config=None, trails=()):
    config = config or ViewConfig()
    length, width = state['pitch']['length_m'],state['pitch']['width_m']
    half, side = length/2,width/2
    team_ids = [t.get('id') for t in state['teams']]
    def color(team):
        return '#ffac51' if team_ids and team==team_ids[0] else '#68caff' if len(team_ids)>1 and team==team_ids[1] else '#e4c7ff'
    players = [p for p in state['players'] if p['xy'] is not None and (config.extrapolated or p['detection']!='extrapolated')]
    trails = [t for t in trails if (config.ball_trail if t['entity']=='ball' else config.player_trails)
              and (config.extrapolated or t['detection'] not in ('extrapolated','mixed'))]
    points = [screen_xy(p['xy'],config.rotate) for p in players]
    if state['ball']['xy']: points.append(screen_xy(state['ball']['xy'],config.rotate))
    points += [screen_xy(t[k],config.rotate) for t in trails for k in ('start','end')]
    left = min([-half-5]+[p[0]-4 for p in points]); right = max([half+5]+[p[0]+4 for p in points])
    top = min([-side-6]+[p[1]-4 for p in points]); bottom = max([side+6]+[p[1]+4 for p in points])
    items = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{left} {top} {right-left} {bottom-top}" role="img" aria-label="Match replay pitch" style="width:100%;max-height:620px;background:#102d25;border-radius:8px">',
             '<title>'+escape(f"Match {state['match_id']} · period {state['period']} · frame {state['frame']} · {state['timestamp']}")+'</title>',
             '<metadata>'+escape(json.dumps(dict(coordinates='Original metres, pitch centre; graphical y=-y; optional visual 180 degree rotation',view=asdict(config))))+'</metadata>',
             '<g fill="none" stroke="#d8eee3" stroke-width="0.18">',
             f'<rect x="{-half}" y="{-side}" width="{length}" height="{width}"/>',
             f'<path d="M 0 {-side} V {side}"/><circle r="9.15"/>']
    for sign in (-1,1):
        goal_x = -half if sign<0 else half-16.5
        items.append(f'<rect x="{goal_x}" y="-20.16" width="16.5" height="40.32"/>')
        items.append(f'<rect x="{-half if sign<0 else half-5.5}" y="-9.16" width="5.5" height="18.32"/>')
        items.append(f'<rect x="{-half-2 if sign<0 else half}" y="-3.66" width="2" height="7.32"/>')
        penalty = sign*(half-11)
        items.append(f'<circle cx="{penalty}" cy="0" r="0.25" fill="#d8eee3"/>')
        # Only the arc outside the penalty area is drawn.
        arc_x = sign*(half-16.5); arc_y = (9.15**2-5.5**2)**0.5
        items.append(f'<path d="M {arc_x} {-arc_y} A 9.15 9.15 0 0 {1 if sign<0 else 0} {arc_x} {arc_y}"/>')
    items += ['<circle r="0.25" fill="#d8eee3"/></g>']
    for t in trails:
        a,b = screen_xy(t['start'],config.rotate),screen_xy(t['end'],config.rotate)
        dash = {'detected':'','extrapolated':'1.2 .9','mixed':'.3 .8','unknown':'.2 1'}[t['detection']]
        items.append(f'<path d="M {a[0]} {a[1]} L {b[0]} {b[1]}" fill="none" stroke="{"#ffffff" if t["entity"]=="ball" else color(t["team_id"])}" stroke-width=".35" stroke-dasharray="{dash}" opacity=".7"/>')
    for p in players:
        x,y = screen_xy(p['xy'],config.rotate); c = color(p['team_id']); pid = p['player_id']
        title = escape(f"{p['name']} · #{p['number']} · ID {pid} · {p['detection']} · XY {p['xy']}")
        items.append(f'<g transform="translate({x} {y})"><title>{title}</title>')
        if config.selection and pid in config.selected:
            items.append('<circle r="1.6" fill="none" stroke="#fef08a" stroke-width=".4"/>')
        possession = state['tracking_possession']
        if config.possession and isinstance(possession,dict) and possession.get('player_id')==pid:
            items.append('<circle r="2.1" fill="none" stroke="white" stroke-width=".22" stroke-dasharray=".5 .4"/>')
        if p['detection']=='detected':
            items.append(f'<circle r=".85" fill="{c}" stroke="#071b15" stroke-width=".22"/>')
        elif p['detection']=='extrapolated':
            items.append(f'<rect x="-.85" y="-.85" width="1.7" height="1.7" fill="#102d25" stroke="{c}" stroke-width=".3" stroke-dasharray=".4 .2"/>')
        else:
            items.append(f'<path d="M 0 -1.1 L 1.1 0 L 0 1.1 L -1.1 0 Z" fill="#102d25" stroke="{c}" stroke-width=".3"/>')
        labels = []
        if config.numbers and p['number'] is not None: labels.append('#'+str(p['number']))
        if config.names and p['name']: labels.append(p['name'])
        if config.identifiers: labels.append(str(pid))
        if labels: items.append('<text x="1.3" y="-.9" fill="white" font-size="1.65" font-family="sans-serif">'+escape(' · '.join(labels))+'</text>')
        items.append('</g>')
    if state['ball']['xy'] is not None:
        x,y = screen_xy(state['ball']['xy'],config.rotate)
        status=state['ball']['detection']
        items.append(f'<g transform="translate({x} {y})"><title>Ball: {status}</title>')
        if status=='detected': items.append('<circle r=".6" fill="white" stroke="black" stroke-width=".25"/>')
        elif status=='extrapolated': items.append('<rect x="-.6" y="-.6" width="1.2" height="1.2" fill="white" stroke="black" stroke-width=".2" stroke-dasharray=".3 .15"/>')
        else: items.append('<path d="M 0 -.8 L .8 0 L 0 .8 L -.8 0 Z" fill="white" stroke="black" stroke-width=".2"/>')
        items.append('</g>')
    items.append('</svg>')
    return ''.join(items)
