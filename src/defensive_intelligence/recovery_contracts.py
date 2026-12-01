"""F3.3 immutable configuration; historical defensive envelopes remain compatible."""
from dataclasses import asdict, dataclass
import math
from .breakdown_contracts import INDICATORS

VERSION = '1.0.0'
ANCHORS = ('peak_index', 'start_index', 'confirmation_index', 'end_index')


@dataclass(frozen=True)
class RecoveryConfig:
    indicators: tuple[str, ...] = ()  # Empty means original triggering indicators.
    horizon_seconds: float = 5.0
    tolerance: float = .1
    tolerance_mode: str = 'relative'
    band: str = 'symmetric'
    persistence_seconds: float = .5
    combination: str = 'ALL'
    anchor: str = 'peak_index'

    def __post_init__(self):
        if any(m not in INDICATORS for m in self.indicators) or len(set(self.indicators)) != len(self.indicators):
            raise ValueError('Unknown or repeated recovery indicators')
        if not all(math.isfinite(v) for v in (self.horizon_seconds, self.tolerance, self.persistence_seconds)):
            raise ValueError('Recovery parameters must be finite')
        if not 0 < self.horizon_seconds <= 600 or self.tolerance < 0 or not 0 <= self.persistence_seconds <= 600:
            raise ValueError('Invalid bounded recovery parameters')
        if self.tolerance_mode not in ('relative', 'absolute') or self.band not in ('symmetric', 'upper'):
            raise ValueError('Unknown recovery band')
        if self.combination not in ('ANY', 'ALL') or self.anchor not in ANCHORS:
            raise ValueError('Unknown recovery rule or anchor')

    def plain(self):
        return asdict(self) | {'indicators': list(self.indicators)}


def workflow_status(result):
    if result is None: return 'Breakdown analysis not evaluated'
    if result['summary']['status'] == 'NOT_EVALUATED': return 'Breakdown analysis not evaluated'
    return 'Compatible candidates available' if result['candidates'] else 'No breakdown candidates'


def from_plain(value):
    return RecoveryConfig(**(value | {'indicators': tuple(value.get('indicators', ())) }))
