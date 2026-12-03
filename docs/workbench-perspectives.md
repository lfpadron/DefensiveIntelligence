# Perspectives and contextual metrics

Only the active perspective renders. Positions/joints are original observations;
geometry/posture metrics are explicitly loaded compatible results. No scientific
algorithm is duplicated or recalculated for presentation.

| Perspective | Action and context |
|---|---|
| Tactical | Full pitch, detection-specific markers, ball/IDs, contiguous one-second XY trails; cached centroid/hull/bounds; existing width/depth/area/dispersion/spacing/ball distances and coverage |
| Orientation | Shoulder/hip axes, bidirectional dashed axial line, estimated-front endpoint; pink player-displacement arrow, mint ball-target line, optional white ball-displacement arrow; existing angles, rates and quality |
| Regional Pose | Available skeletons and missing-joint markers inside region, ball/joint-quality layers; regional joint/error/detection counts, synchronization and warnings |
| Individual | Original 3D skeleton, anatomical axes, camera/zoom, up to five original poses over the previous authorized second; stance/orientation/reorientation/displacement/speed, movement-change summaries, error and continuity |

Ball displacement uses two adjacent original Pose ball positions 0.04 s apart.
Direction arrows have fixed display length, not velocity magnitude. Missing
Readiness is explicit with engine controls. Axial orientation is never a frontal
arrow. No gaze, visual field, perception, intention or cognitive readiness inferred.

## Selection

Plotly box selection defines an original-metre rectangle. Numeric controls and
full/central/left/right presets are accessible alternatives. Membership is the
original product XY anchor within inclusive bounds. Missing XY excludes a player;
joints never substitute a fabricated anchor. Region changes only visibility, not
team geometry/population. Joint-bearing players have small picking markers;
players without joints retain markers. Native zoom/pan, reset and full-pitch
return preserve source coordinates. Click a marker or use the metadata roster.
Time/player/region survive view changes. Missing joints never produce a skeleton.
Sequences preserve gaps and stay within the authorized window.

## Evidence and quality

One optional chart at a time: existing contextual metric, Anatomy, Fingerprint or
Matrix; observation details remain available. Full executed anatomical fields,
relative angles, speed and orientation rates are selected projections. Rates keep
F3.4 noise/validity limitations. Nulls do not become zero.

Observation quality distinguishes source/revision/integrity, per-source availability,
detection/joints/provider error, sensitivity, continuity, evaluability and censoring.
SCI-008 and phase-251 conflicts remain visible; SCI-023 matrix cohort limits still
apply. No Confidence Score, composite, ranking or tactical-success classification.


Pitch selection mode separates region boxes (preserve the selected player) from
player picking. In Select player, a small box around one marker is supported;
multiple selected markers are rejected. The contextual graphs also accept a small
box around one original point. Browser validation exercised these gestures; plain
single-click behaviour may differ by browser/Plotly interaction mode. The roster
and numeric alternatives remain available.
