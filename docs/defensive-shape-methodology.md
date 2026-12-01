# Defensive Shape — methodology established before implementation (F3.1)

Version 1.0.0, 2026-11-30. This contract defines **descriptive geometry of observed
players**, not defensive effectiveness, controlled space, pressure or scientific
sufficiency. No quality threshold, weighting, significance test or tactical
performance index is introduced. Eligibility remains Unverified.

## Common input and population contract

Let the selected population contain n distinct, identifiable players with finite
original XY positions p_i=(x_i,y_i). Coordinates are metres about pitch centre;
X is longitudinal and Y transverse, as documented by the accepted F1.2 contract.
No attacking-direction transform, axis inversion, clamping, interpolation or
imputation enters any metric. Display alone uses the existing SVG y=-y convention.
Points outside the pitch are retained and flagged. All players have equal weight.

Every metric requires match/period/frame identity and a fixed analyzed team.
**Phase defending team** uses the other metadata team from the uniquely identified
selected official phase. **User-selected team** makes no claim that this team is
defending. The chosen team stays fixed through the entire interval and margins;
tracking possession never changes it. Tracking group/player possession, phase
possession and conflicts are recorded independently at each frame.

Four variants are calculated independently: full team, outfield, detected full
team and detected outfield. The detected variants require literal `is_detected=true`;
false means extrapolated and all other flags are unknown. They are diagnostic
subsets, not estimates of the missing full structure. Missing/duplicate player
IDs, duplicate metadata IDs and unassignable teams are excluded with explicit
counts. Invalid/missing XY is excluded. Coincident coordinates of distinct players
are retained; only hull vertex construction deduplicates coordinates.

Goalkeeper identity uses explicit metadata `player_role.name=Goalkeeper` and
`acronym=GK`, not position, jersey number or the broad `position_group` (the real
data puts goalkeepers in **Other**). Recognized outfield groups have explicit
non-goalkeeper roles. A Substitute/unknown/conflicting role is not proof of an
outfield role. If a team has no identifiable goalkeeper, or a present eligible
player has an unresolved role, the outfield variant is NOT_EVALUATED. Full-team
variants remain available. These are static match roles, not a reconstruction of
temporary in-match goalkeeper changes.

## Metrics, formulas, minima and degeneracy

The table inherits the common XY/population/absence contract above. n is the
included player count, not the expected team size. Let c=(mean(x),mean(y)),
r_i=||p_i-c|| and d_ij=||p_i-p_j||. Distances are Euclidean in the XY plane.

| Metric | Definition / formula | Unit | Mathematical minimum and degeneracy |
|---|---|---|---|
| Defensive width | max(y)-min(y) | m | n≥1; one point or constant Y gives a valid zero |
| Defensive depth | max(x)-min(x) | m | n≥1; one point or constant X gives a valid zero |
| Bounding rectangle area | width × depth | m² | n≥1; zero is valid for a degenerate rectangle |
| Convex hull area | 2D Lebesgue area of conv({p_i}); absolute shoelace sum /2 on hull vertices | m² | n≥1; points/segments/collinear hulls have mathematically valid area zero |
| Convex hull perimeter | sum of cyclic polygon edge lengths | m | At least 3 noncollinear unique points; degenerate hull perimeter is NOT_APPLICABLE, not an invented doubled segment |
| Geometric centroid X/Y | c_x=Σx_i/n, c_y=Σy_i/n | m | n≥1; duplicate coordinates count once per distinct player, no arbitrary weighting |
| Mean/median/max centroid distance | mean(r), median(r), max(r) | m | n≥1; n=1 gives zero |
| RMS dispersion | sqrt(Σr_i²/n) | m | n≥1; population RMS, not sample standard error |
| Longitudinal/transverse dispersion | sqrt(Σ(x_i-c_x)²/n), sqrt(Σ(y_i-c_y)²/n) | m | n≥1; zero is valid |
| Unordered pair distances | d_ij for i<j | m | n≥2; n(n-1)/2 unique pairs, no symmetric duplication |
| Mean/median pair distance | mean/median of the unordered pair list | m | n≥2; coincidence gives valid zero distances |
| Nearest teammate per player | min_{j≠i} d_ij | m | n≥2; ties retained, never self-distance |
| Nearest-teammate distribution | mean, median, min, max and population SD across the n nearest distances | m | n≥2; per-player denominator n, not number of pairs |
| Ball–centroid distance | ||b-c|| | m | n≥1 and finite ball XY |
| Nearest/second-nearest defender to ball | first/second order statistic of ||b-p_i|| | m | n≥1/n≥2 plus finite ball XY; players distinct, ties explicit |

Hull construction uses Andrew's monotone-chain algorithm: lexicographically sort
unique points and remove non-left turns from the lower/upper chains. No scientific
tolerance is applied to coordinates. Exact floating-point orientation identifies
degenerate cases; numerical precision remains finite. Area is evaluated relative
to a hull vertex to reduce translation cancellation. Tests use known geometry and
independent real-frame supporting-edge/pairwise calculations, with explicit
absolute/relative numerical tolerances (1e-8 m or m² and 1e-10 relative).

Ball distances also retain ball and associated player detection states and IDs.
Distance ties use deterministic ID order only for the first/second positions;
all tied IDs are exported. None of these distances is a pressure estimate.

## Availability, statuses and denominators

Each metric has a value, unit, status and denominator. Status distinguishes VALID,
VALID_ZERO, INSUFFICIENT_POPULATION, MISSING_DATA, IDENTITY_UNKNOWN,
NOT_APPLICABLE and NOT_EVALUATED. Null is never coerced to zero. No observed
players/usable coordinates means unavailable geometry. A detected-only subset with
no selected observations remains insufficient, even if a full-team variant exists.

Quality accompanies each population: included/excluded/unknown observations,
detected/extrapolated/unknown flags, detected fraction, finite-XY availability,
expected and matched player counts, missing/unexpected IDs, role evidence, ball
state, source issues and provenance. Coordinate availability uses the explicitly
eligible observed player objects; detection fraction uses included players.

Expected population is evaluable only when metadata membership, roles (for
outfield) and all relevant `playing_time.by_period` windows are interpretable.
Reuse F1.2's **inclusive start/end assumption**, with period names mapped through
`match_periods`. Empty windows mean no declared participation. Substitutions and
expulsion endpoints follow these windows; card flags alone do not invent an exit
time. Coverage is |included IDs ∩ expected IDs| / |expected IDs|. Zero expected
players gives NOT_APPLICABLE coverage; incomplete windows give NOT_EVALUATED.
Unexpected observed IDs remain measured and reported separately, so coverage is
not inflated. No fixed 10/11-player denominator is used.

For each base population, sensitivity compares detected-only D with all-valid A:
signed difference D-A, absolute difference |D-A| and relative difference
|D-A|/|A|, only where both metrics are evaluable. Relative difference is
NOT_APPLICABLE when A=0, including 0/0. These are **sensitivity to observation
selection**, not error against ground truth; a smaller subset hull is not evidence
of better compactness or effectiveness.

## Time, summaries and visual aggregation

Use original indexed frames in one period only. Retain empty records and original
timestamps. Relative time is original clock minus the official episode start
(or custom interval start). Missing frame IDs, clock discontinuities, duplicates,
out-of-order records and invalid metrics break plotted lines; no fabricated frame
or metric fills a gap. Temporal aggregates for display are computed within each
contiguous valid segment, never across a gap, and leave the original frame metrics
unchanged. Their denominator is actual evaluable observations, not nominal slots.

Summaries are separated by population, metric and before/official/after interval.
Report evaluable and non-evaluable frames, mean, median, min/max, population SD,
and p10/p25/p50/p75/p90 using linear quantiles: sorted values v, h=(N-1)q,
interpolate v_floor(h) and v_ceil(h). This is a descriptive interpolation of
order statistics, never temporal interpolation. Per-metric coverage divides
evaluable frames by selected original records. Frame-ID/period coverage and
expected player coverage are separate. Consecutive frames are correlated; no
independent-observation assumption, significance test or causal inference follows.

Permitted interpretation: observed longitudinal/transverse extent, centroid,
dispersion and spacing of an explicitly labelled population at documented times.
Unsupported interpretations include tactical lines, marking assignments, controlled
space, true pressure, reaction/recovery time, effectiveness, intention, scanning,
gaze and readiness. SCI-001..012 remain open; Body Pose is not read by F3.1.
