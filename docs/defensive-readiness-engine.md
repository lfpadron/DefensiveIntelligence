# Defensive Readiness — F3.4 engine, quality and censoring

This engine describes observable source geometry. Its eligibility is Unverified.
Read the [methodology](defensive-readiness-methodology.md) for anatomical sign
conventions and interpretation boundaries. No new dependency is introduced.

## Components and identities

| Module | Responsibility |
|---|---|
| readiness_contracts | Validated finite parameters and original-domain EventAnchor |
| readiness_geometry | Original labeled joints, transverse/longitudinal axes, centers, stance |
| readiness_circular | Directional/axial differences, means, resultants and dispersion |
| readiness_context | Same-product targets, explicitly exact XY fallback and delivered context |
| readiness_temporal | Duplicate checks, contiguous 40 ms observations and retrospective windows |
| readiness_movement | Continuous edges, prior baseline, operational change and censored follow-up |
| readiness_anchors | Original-clock verification and compatible historical result adapters |
| readiness_sensitivity | Seeded, explicitly hypothetical perturbation scenarios |
| readiness_runtime | Existing indexes, reusable observations/anatomy and external derivatives |
| readiness_graphics / exports / navigation / ui | Presentation, bounded tables, common state and forms |

The analysis identity contains engine version, implementation hashes, original
source hashes and revisions, match, scope, original episode selection, anchor,
fixed team, selected player IDs and every configuration parameter. Disk reuse
requires a completed checksum manifest and exact identity; source file stamps
are checked during reuse. The original compressed Pose source is hashed at
explicit opening, not decompressed or rescanned for ordinary analysis.

The existing source scope has a maximum of 1,501 Pose records per selected
interval. Readiness limits pre/post requests to 30 s each, retains the external
128 MiB serialized-result bound, and never silently truncates a preview. These
are operational bounds, not scientific sufficiency thresholds or a memory cap.
The authorized padded episode is prepared once. Metrics use only its intersection
with the anchor's pre/post window. Parameter changes reuse these original states;
front/error-review changes receive separate geometry identities. Camera, layers,
cursor and secondary views do not run an analyzer or rebuild an index.

## Observation quality

Every player/frame record carries its original frame domain, period, clock,
player/team ID, original detection flag, position, synchronization state and
source identity. Every anatomical metric lists required/available joints,
provider p90 in centimetres, provider-error validity, units, evaluability and a
reason when unavailable. Finite segment lengths are exposed for inspection.
Missing, nonfinite or degenerate geometry is null; missing is never zero.

The shoulder-width 0.15–0.60 m and p90 review scenarios are illustrative checks
from the official tutorial, not validated anatomical acceptance limits. Neither
automatically removes observations. Extrapolated observations with original
joints remain measurable and explicitly flagged. Historical compatible F1.4
summaries are reused without a new F1.4 run. Original p90 is not a standard
deviation, calibrated probability, independent error or confidence interval.

Metadata team membership is fixed, but is not proof that a roster player is on
the pitch or observable. Coverage/counts remain per player. F3.4 does not infer
lineup, role changes or participation from spatial positions. A roster player's
constant delivered XY and absent joints cannot establish poor preparation.

Sensitivity samples up to five evenly spaced original observations per selected
player. It records magnitude, seed, observation seed and three patterns: common
translation, opposite side displacements, and seeded fixed-norm joint directions.
No result replaces the original geometry or estimates its true error. Per-joint
random directions describe a scenario, not independence of actual joint errors.

## Anchors, persistence and censoring

Original anchor frame/period/clock must be unique and agree with the relevant
index. A rational XY→Pose boundary is not an interpolated posture. Exact Pose
association and unavailable exact Pose anchors are exported distinctly. Phase
membership uses rational original frame intervals; Dynamic Event starts require
agreement with their delivered clock. Delivered context retains clock warnings.
Historical geometric peaks and returns are not perceived stimuli.

Pre-window [anchor-pre, anchor) and post-window [anchor, anchor+post) are clipped
to the shared authorization. Prior coverage uses the requested nominal 25 Hz
slot count, so a clipped prior interval cannot masquerade as a complete baseline.
The baseline needs at least two supported edges as well as configured coverage.
Movement edges require period, ordinal, frame and 40 ms clock continuity, valid
positions and temporal uniqueness. No derivative crosses a gap.

| State | Meaning |
|---|---|
| NOT_EVALUATED | Insufficient prior evidence or no supported post movement edge |
| MOVEMENT_CHANGE_OBSERVED | Exploratory speed/direction criterion persisted continuously |
| MOVEMENT_ALREADY_STARTED | Baseline already moving; no new confirmed change in available window |
| CHANGE_NOT_OBSERVED_WITHIN_WINDOW | No confirmed change under this bounded criterion |
| CENSORED | No confirmed change, with selection/source end or data gaps limiting follow-up |

Positive evidence also retains independent censoring reasons. None of these
states is cognitive reaction, defensive success or a universal football category.
Net displacement spans observed endpoints; path length sums supported continuous
edges only. Both expose observations and supported duration. Unconfirmed first
crossing, onset of the confirmed run and confirming observation remain separate.

At the real P1 boundary, Pose frames 75601/75602 have regressed clocks. The strict
existing episode mapper rejects the incompatible whole phase-251 transfer.
Validation retained that rejection and selected a preceding consistent original
Pose interval, with explicit censoring. Unassigned empty frames cannot acquire an
invented period or valid temporal anchor. No original timestamp was corrected.

## Export contract

Eight files are named `defensive-readiness-{by-frame,by-player,orientation,stance,
movement,sensitivity,observation-quality,context}.csv`. Nested evidence is JSON
inside CSV cells; missing values are not numeric zero. Summary/configuration JSON
and manifest preserve parameters, clocks, frame domains, units, denominators,
source hashes, versions, anchor origin, uncertainty, censoring and selected IDs.
Optional `orientation-map.svg` and `individual-pose.svg` depict only selected
original observations. The common envelope can be inspected separately. There
is no full-match joint export or automatic cache cleanup.
