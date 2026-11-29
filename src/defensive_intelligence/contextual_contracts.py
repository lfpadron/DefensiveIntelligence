"""Documented SkillCorner contextual contracts; no network, UI, or match constants."""
from __future__ import annotations
from dataclasses import dataclass, asdict
import csv
import math
import re

VERSION = '1.0.0'
EVENT_TYPES = {'off_ball_run': 1, 'passing_option': 7, 'player_possession': 8, 'on_ball_engagement': 9}
SUBTYPES = dict(zip(('behind','coming_short','cross_receiver','dropping_off','overlap','pulling_half_space',
                    'pulling_wide','run_ahead_of_the_ball','support','underlap','pressing','pressure',
                    'counter_press','recovery_press','other'), range(1,16)))
OFFENSIVE = dict(zip(('build_up','create','finish','quick_break','transition','chaotic','direct','set_play'),range(8)))
DEFENSIVE = {'chaotic':5,'low_block':8,'medium_block':9,'high_block':10,'defending_transition':11,
             'defending_quick_break':12,'defending_set_play':13,'defending_direct':15}
PHASE_PAIRS = dict(zip(OFFENSIVE, ('high_block','medium_block','low_block','defending_quick_break',
                                  'defending_transition','chaotic','defending_direct','defending_set_play')))
SIDES = {'left_to_right':1, 'right_to_left':2}
EPV_FIELDS = ('possession_epv_for_start','possession_epv_for_end','possession_epv_against_start',
              'possession_epv_against_end','possession_epv_delta_for','possession_epv_delta_against',
              'possession_epv_total','pass_reception_epv_for','pass_reception_epv_against',
              'pass_epv_delta_for','pass_epv_delta_against','pass_epv_total')
PRESSURE_FIELDS = ('overall_pressure_start','overall_pressure_end','reception_difficulty_start',
                   'space_constraint_start','time_to_impact_start','time_to_impact_end',
                   'passing_option_ease_start','passing_option_ease_end')
PRESSURE_LABELS = dict(zip(('no_pressure','low_pressure','medium_pressure','high_pressure','very_high_pressure'),range(1,6)))
DIFFICULTY_LABELS = dict(zip(('very_easy','easy','medium','hard','very_hard'),range(1,6)))
COMMON_FIELDS = ('match_id','period','frame_start','frame_end','time_start','time_end','duration',
                 'attacking_side','attacking_side_id','x_start','y_start','x_end','y_end')
EVENT_REQUIRED = ('event_id','match_id','event_type','period','player_id','team_id')
PHASE_REQUIRED = ('index','match_id','period','team_in_possession_id','team_in_possession_phase_type',
                  'team_out_of_possession_phase_type','frame_start','frame_end')


@dataclass(frozen=True)
class ContextConfig:
    bin_seconds: int = 5
    tolerance_seconds: float = 0.0
    event_anchor: str = 'start'
    nominal_fps: float = 10.0
    coverage_thresholds: tuple[float, ...] = (0.5,0.75,0.9,0.95,1.0)
    max_csv_rows: int = 100_000
    max_csv_columns: int = 1024
    max_csv_bytes: int = 20 * 1024 * 1024
    max_tracking_frames: int = 1_000_000
    max_line_bytes: int = 1024 * 1024
    max_bins: int = 30_000
    max_active_phases: int = 32
    max_examples: int = 5

    def __post_init__(self):
        if self.bin_seconds not in (1,5,10) or self.event_anchor not in ('start','end'):
            raise ValueError('Unsupported timeline bin or event anchor')
        if number(self.tolerance_seconds) is None or not 0 <= self.tolerance_seconds <= 5:
            raise ValueError('Explicit time tolerance must be between 0 and 5 seconds')
        if number(self.nominal_fps) is None or self.nominal_fps <= 0:
            raise ValueError('nominal_fps must be finite and positive')
        if not self.coverage_thresholds or any(number(x) is None or not 0 <= x <= 1 for x in self.coverage_thresholds):
            raise ValueError('Coverage scenarios must be fractions from 0 to 1')
        for key,value in asdict(self).items():
            if key.startswith('max_') and (type(value) is not int or value <= 0):
                raise ValueError(f'{key} must be a positive integer')


def number(value):
    if isinstance(value,bool) or value is None or value == '': return None
    try:
        value=float(value)
        return value if math.isfinite(value) else None
    except (ValueError, TypeError, OverflowError): return None


def integer(value):
    if isinstance(value,bool) or value is None: return None
    text=str(value).strip()
    return int(text) if len(text)<=24 and re.fullmatch(r'-?\d+',text) else None


def clock_seconds(value):
    """CSV MM:SS and tracking HH:MM:SS; match clock, never a standalone key."""
    if not isinstance(value,str) or len(value)>40: return None
    parts=value.split(':')
    try:
        if len(parts)==2:
            minute=int(parts[0]); sec=float(parts[1]); hour=0
        elif len(parts)==3:
            hour=int(parts[0]); minute=int(parts[1]); sec=float(parts[2])
            if not 0<=minute<60: return None
        else: return None
        return hour*3600+minute*60+sec if hour>=0 and minute>=0 and 0<=sec<60 and math.isfinite(sec) else None
    except (ValueError,OverflowError): return None


def ticks(value): return round(value*1_000_000)
def fraction(n,d): return n/d if d else None
def xy(obj):
    if not isinstance(obj,dict): return None
    x,y=number(obj.get('x')),number(obj.get('y'))
    return (x,y) if x is not None and y is not None else None


class Issues:
    def __init__(self, limit=5): self.rows={}; self.limit=limit
    def add(self,rule,*,status='WARNING',impact='ANALYTICAL',example=None,count=1):
        row=self.rows.setdefault(rule,dict(rule=rule,status=status,impact=impact,count=0,examples=[]))
        row['count']+=count
        if example is not None and len(row['examples'])<self.limit: row['examples'].append(example)
    def result(self): return list(self.rows.values())
    def status(self):
        values={x['status'] for x in self.rows.values()}
        return 'FAIL' if 'FAIL' in values else 'WARNING' if 'WARNING' in values else 'NOT_EVALUATED' if 'NOT_EVALUATED' in values else 'PASS'


def csv_rows(path, config, issues, stats):
    """Bounded incremental CSV reader. Stops rather than certifying a limited prefix."""
    stats.update(total_records=0,valid_records=0,malformed_records=0,complete=False,columns=[])
    if path.stat().st_size>config.max_csv_bytes:
        issues.add('csv_resource_limit',status='NOT_EVALUATED',impact='CRITICAL'); return
    prior=csv.field_size_limit(); csv.field_size_limit(config.max_line_bytes)
    try:
        with path.open(encoding='utf-8-sig',newline='') as stream:
            reader=csv.reader(stream,strict=True)
            header=next(reader,[]); stats['columns']=header
            if not header or len(header)>config.max_csv_columns or len(set(header))!=len(header) or any(not x for x in header):
                issues.add('invalid_csv_header',status='FAIL',impact='INTEGRITY'); return
            for values in reader:
                if not values: continue
                if stats['total_records']>=config.max_csv_rows:
                    issues.add('csv_resource_limit',status='NOT_EVALUATED',impact='CRITICAL'); return
                stats['total_records']+=1
                if len(values)!=len(header):
                    stats['malformed_records']+=1
                    issues.add('malformed_csv_record',status='FAIL',impact='INTEGRITY',example=stats['total_records']); continue
                stats['valid_records']+=1
                yield stats['total_records'],dict(zip(header,values))
            stats['complete']=True
    except (csv.Error,UnicodeError) as exc:
        stats['malformed_records']+=1
        issues.add('malformed_csv_record',status='FAIL',impact='INTEGRITY',example=str(exc)[:150])
    finally: csv.field_size_limit(prior)


def event_absolute_xy(event, endpoint, metadata):
    """PDF p.11: possession-team orientation, NOT necessarily actor-team orientation."""
    if event.get('event_type') not in EVENT_TYPES:
        return None,'NOT_EVALUATED: undocumented event type'
    x,y=number(event.get('x_'+endpoint)),number(event.get('y_'+endpoint))
    length,width=number(metadata.get('pitch_length')),number(metadata.get('pitch_width'))
    if x is None or y is None or not length or not width or length<=0 or width<=0:
        return None,'NOT_EVALUATED: coordinates/dimensions unavailable'
    direction=event.get('attacking_side')
    if direction not in SIDES: return None,'NOT_EVALUATED: unknown attacking direction'
    period=event.get('period'); sides=metadata.get('home_team_side') or []
    home=integer((metadata.get('home_team') or {}).get('id'))
    away=integer((metadata.get('away_team') or {}).get('id'))
    team=event.get('team_id')
    if period is None or period<1 or period>len(sides) or home is None or away is None or team not in (home,away):
        return None,'NOT_EVALUATED: metadata direction/team unavailable'
    home_direction=sides[period-1]
    if home_direction not in SIDES: return None,'NOT_EVALUATED: metadata direction unknown'
    opposite=lambda d:'right_to_left' if d=='left_to_right' else 'left_to_right'
    expected=home_direction if team==home else opposite(home_direction)
    if direction!=expected: return None,'NOT_EVALUATED: conflicting direction references'
    possession_team=away if team==home else home
    if event.get('event_type')!='on_ball_engagement': possession_team=team
    pp=event.get('player_in_possession_id')
    pp_team=next((integer(p.get('team_id')) for p in metadata.get('players',[]) if integer(p.get('id'))==pp),None) if pp is not None else None
    if pp_team is not None and pp_team!=possession_team:
        return None,'NOT_EVALUATED: conflicting possession player team'
    possession_direction=home_direction if possession_team==home else opposite(home_direction)
    sign=-1 if possession_direction=='right_to_left' else 1
    if not all(math.isfinite(v) for v in (x/length,y/width)):
        return None,'NOT_EVALUATED: coordinate fraction overflow'
    return {'x':sign*x,'y':sign*y,'x_pitch_fraction':sign*x/length+.5,
            'y_pitch_fraction':sign*y/width+.5,'units':'m','method':'possession_direction_rotation_180'},'EVALUATED'
