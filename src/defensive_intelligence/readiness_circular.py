"""Directional and axial statistics; no arithmetic averaging of angles."""
import math

EPS = 1e-12


def difference(a, b, axial=False):
    """Signed change a→b; opposite/orthogonal ties have no unique turn sign."""
    if a is None or b is None: return dict(signed=None, absolute=None, status='NOT_EVALUATED')
    period = 180 if axial else 360
    delta = (b-a+period/2) % period-period/2
    tie = math.isclose(abs(delta), period/2, abs_tol=1e-9)
    return dict(signed=None if tie else delta, absolute=abs(delta), status='AMBIGUOUS_SIGN' if tie else 'VALID')


def summary(values, axial=False):
    angles = [x for x in values if x is not None and math.isfinite(x)]; k = 2 if axial else 1
    if not angles: return dict(mean=None, resultant=None, sd=None, count=0, status='NOT_EVALUATED')
    c = math.fsum(math.cos(math.radians(k*a)) for a in angles)/len(angles)
    s = math.fsum(math.sin(math.radians(k*a)) for a in angles)/len(angles)
    r = min(1.0, math.hypot(c, s)); valid = r > EPS
    return dict(mean=(math.degrees(math.atan2(s, c))/k) % (180 if axial else 360) if valid else None,
        resultant=r, sd=math.degrees(math.sqrt(-2*math.log(r)))/k if valid else None,
        count=len(angles), status='VALID' if valid else 'DEGENERATE_RESULTANT')


def direction(vector):
    return math.degrees(math.atan2(vector[1], vector[0])) % 360 if vector is not None and math.hypot(*vector[:2]) > 1e-9 else None


def relative(body, target, axial=False):
    d = difference(body, target, axial)
    return dict(**d, alignment=(abs(math.cos(math.radians(d['absolute']))) if axial else math.cos(math.radians(d['absolute'])))
        if d['absolute'] is not None else None, domain='axial' if axial else 'directional')
