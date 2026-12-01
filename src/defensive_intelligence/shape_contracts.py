"""F3.1 scientific contracts; no UI, source IO, model or tactical inference."""
from dataclasses import asdict, dataclass
from .contextual_contracts import integer

VERSION = '1.0.0'
POPULATIONS = ('full_team', 'outfield', 'detected_full_team', 'detected_outfield')
VALID = frozenset(('VALID', 'VALID_ZERO'))
METRICS = (
    'width', 'depth', 'rectangle_area', 'hull_area', 'hull_perimeter',
    'centroid_x', 'centroid_y', 'radius_mean', 'radius_median', 'radius_max',
    'dispersion_rms', 'dispersion_x', 'dispersion_y', 'pair_mean', 'pair_median',
    'nearest_mean', 'nearest_median', 'nearest_min', 'nearest_max', 'nearest_sd',
    'ball_centroid', 'ball_nearest', 'ball_second')
UNITS = {m: 'm²' if m.endswith('area') else 'm' for m in METRICS}
TEAM_MODES = ('Phase defending team', 'User-selected team')


@dataclass(frozen=True)
class ShapeConfig:
    team_mode: str = TEAM_MODES[0]
    team_id: int | None = None

    def __post_init__(self):
        if self.team_mode not in TEAM_MODES:
            raise ValueError('Explicit analyzed-team mode required')
        if self.team_mode == TEAM_MODES[1] and integer(self.team_id) is None:
            raise ValueError('User-selected team ID required')

    def plain(self):
        return asdict(self)


def analyzed_team(metadata, phases, selection, config):
    teams = [integer(metadata.get(k, {}).get('id')) for k in ('home_team', 'away_team')]
    if None in teams or len(set(teams)) != 2:
        raise ValueError('Two distinct metadata teams required')
    if config.team_mode == TEAM_MODES[1]:
        if config.team_id not in teams:
            raise ValueError('Selected team absent from match metadata')
        return config.team_id
    matches = [p for p in phases if p['period'] == selection.period and p['index'] == selection.phase_id]
    if len(matches) != 1 or not matches[0]['interval_valid']:
        raise ValueError('Unique valid official phase required for Phase defending team')
    possessing = matches[0]['team_in_possession_id']
    if possessing not in teams:
        raise ValueError('Phase possession identity unknown; choose a team explicitly')
    return next(t for t in teams if t != possessing)
