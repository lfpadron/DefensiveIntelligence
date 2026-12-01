"""Frozen-reference observation diagnostics; never alter the candidate population."""
from .breakdown_quality import DiagnosticGeometry, observation_rows, population_comparison
from .breakdown_context import frame_context


def prepare(bundle, reference, alternatives, population):
    diagnostic = DiagnosticGeometry(bundle)
    quality = observation_rows(bundle, [reference]*len(bundle['frames']), population, diagnostic)
    comparisons = population_comparison(bundle, {p: [r]*len(bundle['frames']) for p, r in alternatives.items()})
    contexts = [frame_context(f) for f in bundle['frames']]
    previous = None
    for row in contexts:
        current = (row.get('tracking_possession'), row.get('phase_possession'), row.get('phases'))
        row['context_changed'] = previous is not None and current != previous
        previous = current
    return dict(quality=quality, populations=comparisons, contexts=contexts,
        diagnostic_geometry_calculations=diagnostic.calculations)
