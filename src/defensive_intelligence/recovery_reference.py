"""Freeze the actual onset reference; future observations never repair it."""
from copy import deepcopy
from .breakdown_contracts import ReferenceConfig
from .shape_contracts import POPULATIONS
from .temporal_reference import build_references


def freeze(result, bundle, candidate, metrics):
    configured = {t['indicator'] for t in result['configuration']['thresholds']}
    if not set(metrics) <= configured: raise ValueError('Recovery indicators must belong to the originating analysis')
    onset = candidate['start_index']; population = result['configuration']['population']
    reference = deepcopy(result['references'][onset])
    reference['metrics'] = {m: reference['metrics'][m] for m in metrics}
    reference.update(frozen_at_index=onset, frozen_at_frame=bundle['frames'][onset]['frame'],
        frozen_at_us=bundle['frames'][onset]['clock_us'], originating_analysis=result['cache_key'],
        configuration=result['configuration']['reference'], provenance=result['identity'])
    alternatives = {}
    for pop in POPULATIONS:
        alternatives[pop] = reference if pop == population else build_references(
            bundle, pop, metrics, ReferenceConfig(**result['configuration']['reference']))[onset]
    return reference, alternatives
