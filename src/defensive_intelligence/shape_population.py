"""Metadata-based identity, roles and participation; no spatial role inference."""
from collections import Counter
from .contextual_contracts import integer, xy
from .shape_contracts import POPULATIONS
from .shape_geometry import geometry
from .shape_quality import observation_quality

OUTFIELD_GROUPS = frozenset(('Center Forward', 'Central Defender', 'Full Back', 'Midfield', 'Wide Attacker'))


def role(player):
    value = player.get('player_role')
    if not isinstance(value, dict): return 'unknown'
    name, code = value.get('name'), value.get('acronym')
    if name == 'Goalkeeper' and code == 'GK': return 'goalkeeper'
    if name == 'Goalkeeper' or code == 'GK': return 'unknown'
    return 'outfield' if value.get('position_group') in OUTFIELD_GROUPS and name and code and code != 'SUB' else 'unknown'


class PopulationSelector:
    def __init__(self, metadata, team):
        self.team = team
        rows = metadata.get('players') or []
        counts = Counter(integer(p.get('id')) for p in rows if isinstance(p, dict))
        self.players = {integer(p.get('id')): p for p in rows if isinstance(p, dict)
                        and integer(p.get('id')) is not None and counts[integer(p.get('id'))] == 1}
        self.duplicates = {pid for pid, count in counts.items() if count > 1}
        self.roster = {pid: p for pid, p in self.players.items() if integer(p.get('team_id')) == team}
        self.metadata_complete = bool(self.roster) and all(isinstance(p, dict) and integer(p.get('id')) is not None
            and integer(p.get('team_id')) is not None and counts[integer(p.get('id'))] == 1 for p in rows)
        period_rows = metadata.get('match_periods') or []
        names = Counter(p.get('name') for p in period_rows if isinstance(p, dict))
        self.periods = {p['name']: integer(p.get('period')) for p in period_rows if isinstance(p, dict)
                        and p.get('name') is not None and names[p['name']] == 1}
        self.goalkeepers = sorted(pid for pid, p in self.roster.items() if role(p) == 'goalkeeper')

    def expected(self, period, frame, outfield):
        if not self.metadata_complete or frame is None: return None
        expected = []
        for pid, p in self.roster.items():
            playing = p.get('playing_time')
            windows = playing.get('by_period') if isinstance(playing, dict) else None
            if not isinstance(windows, list): return None
            for window in windows:
                if not isinstance(window, dict): return None
                start, end = integer(window.get('start_frame')), integer(window.get('end_frame'))
                per = self.periods.get(window.get('name'))
                if per is None or start is None or end is None or start < 0 or end < start: return None
                if per == int(period) and start <= frame <= end:
                    if outfield and role(p) == 'unknown': return None
                    if not outfield or role(p) != 'goalkeeper': expected.append(pid)
        return sorted(set(expected))

    def select(self, state, population):
        if population not in POPULATIONS: raise ValueError('Unknown shape population')
        outfield = 'outfield' in population; detected = population.startswith('detected_')
        observations = state['players']; counts = Counter(p['player_id'] for p in observations)
        unknown = []; duplicates = []; eligible = []; other_team = 0
        for p in observations:
            pid = p['player_id']; meta = self.players.get(pid)
            if pid in self.duplicates or counts[pid] > 1:
                duplicates.append(pid); continue
            if meta is None or integer(meta.get('team_id')) is None:
                unknown.append(pid); continue
            if integer(meta.get('team_id')) != self.team:
                other_team += 1; continue
            eligible.append(p)
        unresolved = [p['player_id'] for p in eligible if role(self.players[p['player_id']]) == 'unknown']
        unavailable = 'NOT_EVALUATED' if outfield and (not self.goalkeepers or unresolved) else None
        candidates = [p for p in eligible if not outfield or role(self.players[p['player_id']]) != 'goalkeeper']
        finite = [p for p in candidates if xy(p['original']) is not None]
        chosen = [p for p in finite if not detected or p['detection'] == 'detected'] if not unavailable else []
        players = [{k: p[k] for k in ('player_id', 'team_id', 'name', 'number', 'xy', 'detection')} for p in chosen]
        expected = None if unavailable else self.expected(state['period'], state['frame'], outfield)
        quality = observation_quality(state, chosen=chosen, candidates=candidates, finite=finite, expected=expected,
            unknown=unknown, duplicates=duplicates, other_team=other_team, goalkeepers=self.goalkeepers,
            unresolved=unresolved, excluded_goalkeepers=sum(p['player_id'] in self.goalkeepers for p in eligible) if outfield else 0,
            outfield=outfield, unavailable=unavailable)
        if not chosen and not unavailable:
            unavailable = ('INSUFFICIENT_POPULATION' if detected and finite else 'IDENTITY_UNKNOWN' if unknown or duplicates
                           else 'MISSING_DATA' if not finite else 'INSUFFICIENT_POPULATION')
        result = geometry(players, state['ball'], unavailable=unavailable)
        result['quality'] = quality
        return result
