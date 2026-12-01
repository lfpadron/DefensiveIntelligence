"""Validated exploratory configuration; no Streamlit or source IO."""
from dataclasses import asdict, dataclass
import math
from .shape_contracts import POPULATIONS, UNITS

VERSION = '1.0.0'
REFERENCE_MODES = ('fixed', 'rolling', 'selected')
INDICATORS = {
    'width': 'Defensive width', 'depth': 'Defensive depth', 'hull_area': 'Convex hull area',
    'rectangle_area': 'Bounding rectangle area', 'dispersion_rms': 'RMS dispersion',
    'radius_mean': 'Mean distance to centroid', 'radius_median': 'Median distance to centroid',
    'radius_max': 'Maximum distance to centroid', 'pair_mean': 'Mean pair distance',
    'pair_median': 'Median pair distance', 'nearest_mean': 'Mean nearest-teammate distance',
    'nearest_median': 'Median nearest-teammate distance', 'nearest_max': 'Maximum nearest-teammate distance',
    'ball_centroid': 'Ball–centroid distance', 'ball_nearest': 'Ball–nearest defender distance',
    'ball_second': 'Ball–second defender distance'}


def finite(value, name, minimum=0):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value < minimum:
        raise ValueError(f'{name} must be finite and at least {minimum}')


@dataclass(frozen=True)
class ReferenceConfig:
    mode: str = 'fixed'
    window_seconds: float = 1.0
    start_offset: float = -1.0
    end_offset: float = 0.0
    min_frames: int = 2
    min_coverage: float = .8

    def __post_init__(self):
        if self.mode not in REFERENCE_MODES: raise ValueError('Unknown temporal reference mode')
        finite(self.window_seconds, 'Reference window', 0.000001)
        finite(self.start_offset, 'Reference start offset', -1e9)
        finite(self.end_offset, 'Reference end offset', -1e9)
        if self.start_offset >= self.end_offset: raise ValueError('Reference end must follow start')
        if type(self.min_frames) is not int or self.min_frames < 1: raise ValueError('Positive integer minimum reference frames required')
        finite(self.min_coverage, 'Reference coverage')
        if self.min_coverage > 1: raise ValueError('Reference coverage must be at most 1')


@dataclass(frozen=True)
class Threshold:
    indicator: str
    absolute: float | None = None
    relative: float | None = .2

    def __post_init__(self):
        if self.indicator not in INDICATORS: raise ValueError('Unknown geometric indicator')
        if self.absolute is None and self.relative is None: raise ValueError('Enable at least one threshold per indicator')
        if self.absolute is not None: finite(self.absolute, 'Absolute threshold')
        if self.relative is not None: finite(self.relative, 'Relative threshold')


@dataclass(frozen=True)
class BreakdownConfig:
    population: str = 'outfield'
    reference: ReferenceConfig = ReferenceConfig()
    thresholds: tuple[Threshold, ...] = (Threshold('hull_area'),)
    combination: str = 'ANY'
    persistence_seconds: float = .5
    separation_seconds: float = 0.0

    def __post_init__(self):
        if self.population not in POPULATIONS: raise ValueError('Unknown player population')
        if self.combination not in ('ANY', 'ALL'): raise ValueError('Use explicit ANY or ALL')
        if not self.thresholds or len({t.indicator for t in self.thresholds}) != len(self.thresholds):
            raise ValueError('Select distinct indicators')
        finite(self.persistence_seconds, 'Persistence')
        finite(self.separation_seconds, 'Minimum separation')

    def plain(self):
        # JSON-compatible identity: tuple/list differences must not defeat disk reuse.
        value = asdict(self); value['thresholds'] = list(value['thresholds']); return value


def from_plain(value):
    return BreakdownConfig(population=value['population'], reference=ReferenceConfig(**value['reference']),
        thresholds=tuple(Threshold(**t) for t in value['thresholds']), combination=value['combination'],
        persistence_seconds=value['persistence_seconds'], separation_seconds=value['separation_seconds'])


def units():
    return {m: dict(value=UNITS[m], absolute_change=UNITS[m], relative_change='fraction', rate=UNITS[m]+'/s') for m in INDICATORS}
