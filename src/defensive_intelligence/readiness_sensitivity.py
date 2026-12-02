"""Reproducible hypothetical joint perturbations, never a calibrated error model."""
from copy import deepcopy
import hashlib
import math
import random
from .pose_contracts import xyz
from .readiness_geometry import anatomical
from .readiness_circular import difference


def sensitivity(observation, original, config, identity):
    output = []; raw = observation.get('joints')
    if not isinstance(raw, dict): return output
    seed = int(hashlib.sha256((str(config.perturbation_seed)+':'+identity).encode()).hexdigest()[:16], 16)
    for pattern in config.perturbation_patterns:
        modified = deepcopy(observation); generator = random.Random(seed)
        for name, joint in raw.items():
            point = xyz(joint)
            if point is None: continue
            if pattern == 'common_translation': vector = [1/math.sqrt(3)]*3
            elif pattern == 'opposed_sides': vector = [1 if name.startswith('l') else -1 if name.startswith('r') else 0, 0, 0]
            else:
                vector = [generator.gauss(0, 1) for _ in range(3)]; size = math.hypot(*vector)
                vector = [v/size for v in vector] if size else [0, 0, 0]
            modified['joints'][name]['xyz'] = [v+config.perturbation_m*d for v, d in zip(point, vector)]
        perturbed = anatomical(modified, config)
        for metric in ('torso_axis', 'torso_front', 'shoulder_axis', 'torso_inclination', 'l_knee_flexion', 'r_knee_flexion'):
            a, b = original['metrics'][metric]['value'], perturbed['metrics'][metric]['value']
            delta = difference(a, b, axial=metric.endswith('_axis'))['absolute'] if metric.endswith(('_axis', '_front')) else abs(b-a) if a is not None and b is not None else None
            output.append(dict(pattern=pattern, seed=config.perturbation_seed, observation_seed=seed, magnitude_m=config.perturbation_m,
                metric=metric, original=a, perturbed=b, absolute_change=delta, status=perturbed['metrics'][metric]['status'],
                interpretation='Hypothetical controlled geometry; not an error distribution or confidence interval'))
    return output
