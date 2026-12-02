# Defensive Readiness — operational methodology (F3.4)

Version 1.0.0, established 2026-12-01 before metric implementation. Eligibility
is **Unverified**. Readiness here names a descriptive collection of observable
posture, estimated anatomical orientation and subsequent observed movement.
It does not establish tactical/cognitive preparation, perception, gaze, attention,
intent, decision, success or cognitive reaction time. No composite score, ranking,
causal model, significance test or independent-frame assumption is introduced.

## Primary contract and conventions

Review the pinned SkillCorner [Body Pose README](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/data/bodypose/README.md),
[tutorial](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/notebooks/tutorials/05_Body_Pose/Part1_Getting_Started_with_Body_Pose.ipynb)
and [orientation example](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/src/features/pose_orientation.py).
The example's Git blob is `22d07b8a1db592927de2e6b8daa3390d90b49ad0`.
Cached README/tutorial/loading helper are verified against their existing F1.4
hash receipt. No notebook is executed and no new match data is downloaded.

Joints are original pitch XY metres and centroid-relative Z. Never add player XY
to joint coordinates or interpret Z as grass height. No left/right correction,
joint imputation, ground contact, biomechanical centre of mass, force, balance,
fatigue or injury inference. The visual pitch uses graphical -Y only; calculations
use the original right-handed XY convention, 0 degrees along +X, positive CCW.

The official shoulder example defines forward as left-to-right shoulder vector
rotated +90 degrees: for d=(dx,dy), f=(-dy,dx). We preserve that **estimated
anatomical convention**, not independently verified front/gaze. We do not adopt
the example's rounded 10 Hz frame association or automatic reliability label.
The provider's width/error scenarios are diagnostics, not universal scientific
thresholds. No future movement/ball/opponent chooses the forward sign.

## Anatomical geometry and orientation

For shoulders S and hips H: transverse vectors are right minus left, centres are
the arithmetic midpoint of the corresponding pair; lengths are Euclidean 3D and
projected XY metres. The longitudinal torso vector is neck-minus-midHip, reported
separately from shoulder-centre-minus-hip-centre. Torso inclination is
acos(vz/||v||) in degrees relative to +Z, not absolute elevation. Zero/nonfinite
segments are unevaluable. Numeric degeneracy epsilon is operational, not anatomy.

Shoulder/hip forward axes are perpendicular to their projected transverse axes.
Axial angles are modulo 180 degrees. The torso axis is their doubled-angle
circular mean. A zero doubled resultant is undefined. Estimated torso front uses
the ordinary circular mean of the two source-labelled forward directions only
when they agree within a geometric acute half-plane (<90 degrees) and the mean
is nondegenerate. Otherwise retain axial evidence and mark front unevaluable.
An explicit axial-only configuration suppresses all directional claims. Missing
one pair prevents combined torso orientation, but independent pair metrics remain.
Shoulder/hip angular difference is recorded in both directional and axial domains.

Stance: shoulder/hip widths; ankle XY and XYZ separation; each knee's included
angle acos(dot(hip-knee,ankle-knee)/(length products)); flexion=180-included angle.
Left-minus-right flexion and segment-length differences retain sign. Required
joint lists and actual available joints accompany each metric. Neither symmetry
nor large/small angles imply a good or bad posture.

## Circular and relative quantities

Directional difference wrap(b-a) lies in [-180,180); an exactly opposite pair
has magnitude 180 but no unique turn sign. Axial distance uses modulo 180 and
lies in [0,90]; a 90-degree axial turn has ambiguous sign. Circular mean uses
atan2(mean sin(kθ),mean cos(kθ))/k with k=1 directional or k=2 axial; resultant
length R is descriptive coherence, not confidence. R near numerical zero gives
no mean; circular SD is sqrt(-2 log R)/k, in degrees where evaluable.

Targets use the selected same-product Body Pose player/ball XY first. Target
direction is atan2(targetY-playerY,targetX-playerX), unavailable at coincident
positions. Directional relative angle keeps sign/absolute magnitude and cosine
alignment. Axial relative distance and absolute cosine alignment are separately
labelled; neither is compared as if it were a directional angle. Cross-product
XY fallback is permitted only with verified match, period, integer-grid, clock
and player identity. Neighbour frames are not simultaneous and no interpolation
is performed. Observed displacement directions remain a separate time interval,
never used to resolve earlier front orientation.

## Observation, uncertainty and sensitivity

Every per-player/frame metric retains player ID, original Pose frame/ordinal,
period/clock, joint requirements/availability, original detection flag, relevant
p90_mae_cm fields and segment lengths, diagnostic issues, synchronization and
source identities. Missing observations remain missing; extrapolated observations
with joints are explicit retained exceptions (SCI-011). High provider errors and
short/nonplausible projected widths qualify interpretation without a confidence
score. Provider error is neither standard deviation nor measured ground truth.

Controlled perturbations are hypothetical geometry, never sampled calibrated
error distributions. Configurable magnitudes in metres use reproducible seed and
patterns: common translation (fully correlated), opposing left/right XY shifts,
and fixed-norm seeded per-joint directions. Independent perturbation directions
are a scenario construction only, not an assumption of independent real errors.
Record magnitude, seed, pattern, evaluability and angular/stance deviations; do
not replace the original metric. Provider p90, perturbation sensitivity,
cross-product position differences and unknown real error remain distinct.

## Time, anchors and movement

Only bounded selected windows from existing indexed caches are authorized.
Pose contiguity requires consecutive frame and ordinal, same period and exactly
40,000 microseconds. Duplicate/overlapping clocks or frames invalidate affected
observations. Never differentiate across gaps, unavailable values or period
changes. Keep original per-frame metrics and raw angular changes, explicitly
noise-sensitive. Retrospective windows (examples 0.2/0.5/1 s) provide separate
circular summaries and endpoint changes; they do not smooth or alter originals.
The requested retrospective span is quantized down to complete 40 ms intervals:
0.2/0.5/1.0 s use effective endpoint spans 0.2/0.48/1.0 s. Both requested and
effective spans are exported. A window rate requires that entire effective span
with uninterrupted evaluable angles. Shorter windows remain explicitly partial.

Anchors distinguish official phase starts, Dynamic Event endpoints, explicit
original frames, and already executed compatible Breakdown/Recovery states.
Preserve originating candidate, uncertainty and censoring. XY odd frames can
bound a rationally converted Pose interval but are not exact Pose matches.
Exact association requires 2*pose_frame=5*xy_frame plus period and clock equality.
Analytical peaks are not necessarily perceived stimuli. OBE coordinates are unused.

Pre-window is [anchor-pre, anchor), post-window [anchor, anchor+post), both
intersected with the shared authorized selection and source/period limits. No
automatic extension. Pre-orientation/stance/baseline speed use strictly prior
observations. A frame exactly at the anchor is post-event. Report requested vs
effective windows, available/evaluable counts and nominal 25 Hz slot coverage.

Movement uses original delivered Pose XY and labels provider interpolation.
Net displacement is the endpoint vector; cumulative path sums only supported
continuous edges, with gaps and supported duration explicit. Speed is edge
distance/elapsed time. Direction is unavailable for zero displacement. Compare
post speed/direction with prior median speed and circular direction, never with
future baselines. Configurable exploratory speed-increase, direction-change,
minimum-moving-speed and elapsed persistence define **observed movement change**.
Persist through continuous evaluable post observations only. A pre-existing moving
baseline is flagged separately and mere continuation does not become a response.

States distinguish MOVEMENT_ALREADY_STARTED, MOVEMENT_CHANGE_OBSERVED,
CHANGE_NOT_OBSERVED_WITHIN_WINDOW, CENSORED and NOT_EVALUATED. Positive observations
retain independent censoring reasons. Missing baseline/coverage is unevaluable;
selection/source/period/gaps can censor follow-up. Delay from the anchor is an
operational observed-motion delay, not a cognitive reaction time. No movement
does not prove poor preparation. Prior orientation versus post displacement is
descriptive association only. Context retains original phase/tracking possession,
events and delivered EPV/pressure; none defines direction or motion thresholds.
`first_change` is the first threshold crossing, including a transient crossing.
`confirmed_change_start` is the beginning of the first run which actually
satisfies elapsed persistence; `confirmation` is its confirming observation.
These three clocks are exported separately. No terminal sample duration is added.

## Scope and progressive validation

First verify the existing official sample: 309 frames and 143,637 original joint
dictionary entries, anatomy/integrity, then bounded full-match episodes. Preserve
SCI-008 (declared phase 406, observed temporal phase 397). No whole-match F1.4,
archive traversal for ordinary analysis, cache reconstruction or source mutation.
Integrity hashes may read compressed original bytes under explicit authorization.
Exports contain only selected players/intervals plus necessary provenance; no
default all-match joint dump. Historical engines/contracts remain unchanged.
F3.5 capabilities are recorded in backlog only; F4 remains out of scope.
