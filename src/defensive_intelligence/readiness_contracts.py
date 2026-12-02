"""Explicit bounded descriptive posture configuration and anchor contracts."""
from dataclasses import asdict, dataclass
import math

VERSION = '1.0.0'
PATTERNS = ('common_translation', 'opposed_sides', 'seeded_joint_directions')


@dataclass(frozen=True)
class ReadinessConfig:
    pre_seconds: float = 2.0
    post_seconds: float = 3.0
    angular_window: float = .5
    minimum_coverage: float = .8
    front_convention: str = 'provider_estimate'
    speed_change: float = .5
    direction_change: float = 30.0
    moving_speed: float = .5
    persistence_seconds: float = .2
    target: str = 'ball'
    target_player: int | None = None
    xy_fallback: bool = False
    perturbation_m: float = .05
    perturbation_seed: int = 42
    perturbation_patterns: tuple[str, ...] = PATTERNS
    error_review_cm: float = 15.0

    def __post_init__(self):
        floats = (self.pre_seconds, self.post_seconds, self.angular_window, self.minimum_coverage, self.speed_change,
            self.direction_change, self.moving_speed, self.persistence_seconds, self.perturbation_m, self.error_review_cm)
        if not all(math.isfinite(v) and v >= 0 for v in floats): raise ValueError('Readiness parameters must be finite and nonnegative')
        if not (0 < self.pre_seconds <= 30 and 0 < self.post_seconds <= 30 and .04 <= self.angular_window <= 10):
            raise ValueError('Windows exceed bounded operational limits')
        if self.minimum_coverage > 1 or self.direction_change > 180 or self.persistence_seconds > 30 or self.perturbation_m > 1:
            raise ValueError('Invalid descriptive parameter range')
        if self.front_convention not in ('provider_estimate', 'axial_only'): raise ValueError('Unknown front convention')
        if self.target not in ('ball', 'opponent', 'teammate', 'movement', 'none'): raise ValueError('Unknown target')
        if not set(self.perturbation_patterns) <= set(PATTERNS): raise ValueError('Unknown sensitivity pattern')
        if not isinstance(self.perturbation_seed, int): raise ValueError('Integer perturbation seed required')

    def plain(self): return asdict(self) | dict(perturbation_patterns=list(self.perturbation_patterns))


@dataclass(frozen=True)
class EventAnchor:
    match_id: str
    period: int
    clock_us: int
    frame: int
    frame_domain: str
    kind: str
    label: str
    origin_identity: str | None = None
    candidate_id: str | None = None
    uncertain: bool = False
    censoring: tuple[str, ...] = ()

    def __post_init__(self):
        if self.frame_domain not in ('xy', 'pose') or not isinstance(self.clock_us, int) or self.clock_us < 0:
            raise ValueError('Explicit original clock and frame domain required')
        if not isinstance(self.frame, int) or self.frame < 0 or self.period not in range(1, 6): raise ValueError('Invalid anchor identity')

    def plain(self): return asdict(self) | dict(censoring=list(self.censoring))
