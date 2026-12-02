"""Original labelled anatomical geometry, independent of Streamlit and IO."""
import math
from .pose_contracts import xyz
from .contextual_contracts import number
from .readiness_circular import direction, difference, summary

EPS = 1e-6


def subtract(a, b): return [x-y for x, y in zip(a, b)]
def midpoint(a, b): return [(x+y)/2 for x, y in zip(a, b)]
def length(v): return math.hypot(*v) if v is not None else None


def angle(a, b):
    if a is None or b is None or length(a) < EPS or length(b) < EPS: return None
    cosine = math.fsum((x/length(a))*(y/length(b)) for x, y in zip(a, b))
    return math.degrees(math.acos(max(-1.0, min(1.0, cosine))))


def anatomical(observation, config):
    raw = observation.get('joints'); raw = raw if isinstance(raw, dict) else {}
    joints = {name: xyz(item) for name, item in raw.items()}; metrics = {}; axes = {}; issues = []
    def add(name, value, required, unit, reason=None):
        available = [j for j in required if joints.get(j) is not None]
        finite = all(math.isfinite(v) for v in value) if isinstance(value, list) else value is not None and math.isfinite(value)
        metrics[name] = dict(value=value if finite else None, unit=unit, status='VALID' if finite else 'NOT_EVALUATED',
            required_joints=list(required), available_joints=available,
            p90_mae_cm={j: number(raw[j].get('p90_mae_cm')) if isinstance(raw.get(j), dict) else None for j in required if j in raw},
            error_status={j: 'valid' if isinstance(raw.get(j), dict) and (v := number(raw[j].get('p90_mae_cm'))) is not None and v >= 0 else 'missing_or_invalid' for j in required},
            reason=(reason or 'Missing, nonfinite or degenerate required geometry') if not finite else None)
        return value if finite else None
    for part, left, right in [('shoulder', 'lShoulder', 'rShoulder'), ('hip', 'lHip', 'rHip')]:
        required = [left, right]; a, b = joints.get(left), joints.get(right)
        vector = subtract(b, a) if a is not None and b is not None else None
        centre = midpoint(a, b) if vector is not None else None
        axes[part] = dict(vector=vector, centre=centre)
        width = length(vector[:2]) if vector is not None else None
        add(part+'_width_xy', width, required, 'm'); add(part+'_width_3d', length(vector), required, 'm')
        if width is not None and part == 'shoulder' and not .15 <= width <= .60:
            issues.append('Shoulder width outside provider illustrative 0.15–0.60 m scenario; not a universal anatomical criterion')
        heading = direction([-vector[1], vector[0]]) if vector is not None and width is not None and width >= EPS else None
        add(part+'_axis', heading % 180 if heading is not None else None, required, 'axial degrees', 'Missing/degenerate transverse projection')
        add(part+'_front', heading if config.front_convention == 'provider_estimate' else None, required, 'directional degrees', 'Axial-only policy or unavailable labelled transverse vector')
    required = ['lShoulder', 'rShoulder', 'lHip', 'rHip']
    s, h = (metrics[p+'_axis']['value'] for p in ('shoulder', 'hip'))
    combined = summary([s, h], axial=True)['mean'] if s is not None and h is not None else None
    add('torso_axis', combined, required, 'axial degrees', 'Both pair axes and nondegenerate doubled resultant required')
    sf, hf = (metrics[p+'_front']['value'] for p in ('shoulder', 'hip'))
    front_delta = difference(sf, hf); axial_delta = difference(s, h, True)
    front = summary([sf, hf])['mean'] if sf is not None and hf is not None and front_delta['absolute'] < 90 else None
    add('torso_front', front, required, 'directional degrees', 'Axial-only policy, missing pairs or conflicting labelled forward directions')
    add('shoulder_hip_difference', front_delta['signed'], required, 'signed directional degrees')
    add('shoulder_hip_axial_distance', axial_delta['absolute'], required, 'axial degrees')
    a, b = joints.get('neck'), joints.get('midHip')
    torso = subtract(a, b) if a is not None and b is not None else None
    axes['torso'] = dict(vector=torso, centre=b)
    add('torso_length', length(torso), ['neck', 'midHip'], 'm')
    add('torso_inclination', angle(torso, [0, 0, 1]), ['neck', 'midHip'], 'degrees', 'Missing/degenerate neck–midHip segment')
    centres = [axes[p]['centre'] for p in ('shoulder', 'hip')]
    axes['centre_torso'] = dict(vector=subtract(*centres) if all(c is not None for c in centres) else None, centre=centres[1])
    a, b = joints.get('lAnkle'), joints.get('rAnkle')
    ankle = subtract(a, b) if a is not None and b is not None else None
    add('ankle_separation_xy', length(ankle[:2]) if ankle else None, ['lAnkle', 'rAnkle'], 'm')
    add('ankle_separation_3d', length(ankle), ['lAnkle', 'rAnkle'], 'm')
    for side in ('l', 'r'):
        hip, knee, ankle = [joints.get(side+j) for j in ('Hip', 'Knee', 'Ankle')]
        femur = subtract(hip, knee) if hip is not None and knee is not None else None
        shin = subtract(ankle, knee) if ankle is not None and knee is not None else None
        theta = angle(femur, shin)
        add(side+'_knee_angle', theta, [side+j for j in ('Hip', 'Knee', 'Ankle')], 'degrees')
        add(side+'_knee_flexion', 180-theta if theta is not None else None, [side+j for j in ('Hip', 'Knee', 'Ankle')], 'degrees')
        add(side+'_thigh_length', length(femur), [side+'Hip', side+'Knee'], 'm')
        add(side+'_shin_length', length(shin), [side+'Knee', side+'Ankle'], 'm')
    for name in ('knee_flexion', 'thigh_length', 'shin_length'):
        a, b = metrics['l_'+name]['value'], metrics['r_'+name]['value']
        add('left_minus_right_'+name, a-b if a is not None and b is not None else None,
            [s+j for s in ('l', 'r') for j in ('Hip', 'Knee', 'Ankle')], metrics['l_'+name]['unit'])
    errors = [v for m in metrics.values() for v in m['p90_mae_cm'].values() if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)]
    if any(v > config.error_review_cm for v in errors): issues.append('Provider p90 exceeds selected review scenario; not ground-truth error')
    if raw and observation.get('is_detected') is not True: issues.append('Joints retained despite extrapolated/unknown detection flag')
    return dict(metrics=metrics, axes=axes, available_joints=[j for j, v in joints.items() if v is not None], issues=issues,
        front_convention=config.front_convention, interpretation='Source-label anatomical estimate; not gaze, perception or ground truth')
