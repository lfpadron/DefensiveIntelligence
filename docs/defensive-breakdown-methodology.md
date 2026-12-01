# Defensive Breakdown — operational methodology (F3.2)

Version 1.0.0, established 2026-11-30 **before implementation**. Eligibility is
Unverified. A **Defensive Breakdown Candidate** is a sustained, configurable
increase in observed geometry relative to an explicitly recorded temporal
reference. Expansion is not a confirmed tactical breakdown, an individual error,
pressure, threat, controlled space or defensive effectiveness. No universal
organization threshold, composite score, hypothesis test or causal claim is used.

## Observations and scope

Reuse unmodified F3.1 metrics and four populations. The exploratory initial
population is all-valid outfield, with no silent fallback if roles are unknown.
The analyzed team remains fixed. XY frame IDs, original record ordinal, period
and clock remain separate from Pose IDs. All operations use the explicitly
selected padded interval only. Missing F3.1 metrics may be prepared for that
interval through its existing index. No implicit lookback outside this selection,
whole-match detection, interpolation, archive reading or index rebuild occurs.

Contiguity requires consecutive original ordinal and XY frame ID, the same period
and an exact 100,000 microsecond clock step (accepted XY contract). Missing,
duplicate, overlapping or reversed clocks and frame identities are not elapsed
time evidence. Reference and candidate segments never bridge these boundaries.

## Temporal references

Three modes use half-open original-clock intervals, within the current continuous
segment and selected period:

* Fixed pre-episode: [official/custom start − window, official/custom start).
  Evaluation starts at the official/custom start; padded preceding records are
  reference context, not candidates in this mode.
* Rolling retrospective median: [t − window, t), strictly excluding the current
  observation and any future observation.
* Selected interval: user-specified offsets from the official/custom start.
  Evaluation is allowed only at or after its exclusive end. This conservative
  retrospective contract also prevents lookahead in selected-interval mode.

Windows of 1, 3 and 5 s are exploratory scenarios, not validated parameters.
Reference requirements are configurable: minimum evaluable frames (initially 2)
and minimum nominal clock-slot coverage (initially 0.8). Nominal slots are
ceil(window duration / 0.1 s); they are a denominator, never fabricated rows.
Coverage is unique evaluable original observations / nominal slots. Available
and metric-evaluable counts are separate. Partial selection/segment coverage,
composition sets and metric-specific exclusions are reported. Insufficiency
produces NOT_EVALUATED. No reference spans discontinuities to improve coverage.

For each indicator, r(t)=median of eligible preceding values. Report population
SD and median absolute deviation MAD=median(|v−median(v)|), units, actual first/
last observed times, requested interval, original indices, included-ID sets,
evaluable/available counts, denominators, coverage, issues and status. A visual
reference uses the **real** evaluable record nearest the median of the displayed
indicator (ties: earliest record). An aggregate does not imply a synthetic formation.

## Indicators and changes

F3.1 definitions, units and minimum populations remain authoritative. Structural
expansion: width (Y), depth (X), hull/rectangle area (m²), RMS dispersion and mean
centroid distance (m). Collective separation: pair mean/median and nearest-
teammate mean/median/max (m). Centroid-distance mean/median/max and the original
per-player distances describe the distribution; nearest and centroid changes
retain IDs and per-player reference counts. Ball-relative separation uses ball–
centroid, nearest and second-nearest defender distances (m), identities/ties and
detection flags. Missing ball coordinates mean no ball-relative value. No OBE
coordinate interpretation, attacking direction or pressure inference is made.

For current value v and evaluable reference r:

* Absolute change Δ=v−r, in the metric's original unit (signed increase).
* Relative change δ=(v−r)/|r|, dimensionless. r=0 makes δ NOT_APPLICABLE;
  Δ is retained, including zero. Percent is 100δ.
* Temporal rate q=(v(t)−v(t−0.1))/0.1, unit/s, only for consecutive evaluable
  original records. It is a backward difference of original values, not a
  derivative of a changing reference. Missing previous values yield null.

Each indicator has an optional nonnegative absolute and/or relative threshold.
At least one must be enabled. If both are enabled, **both** must be strictly
exceeded; no division by zero or fallback from unavailable relative evidence.
Effective plotted value threshold is r+max(absolute threshold, |r|×relative
threshold) for enabled/evaluable criteria. Relative-only zero-reference checks
are NOT_EVALUATED, not a false/zero response. ANY and ALL across indicators use
three-valued logic: ANY true if any true, false only if all false; ALL false if
any false, true only if all true; otherwise unknown. Partial evidence remains
visible, without an arbitrary confidence score.

## Candidate intervals and persistence

A run starts at the first true evaluated clock. Confirmation is the first true
observation with **elapsed clock time** from start at least the configured
persistence (initially 0.5 s). This is conservative: a single record supports
zero elapsed duration, even with a nominal 10 Hz source. No unobserved terminal
0.1 s is counted toward persistence. Finite strict-threshold runs shorter than
the requirement remain visible in the timeline but do not become candidates.

End is the first subsequent false evaluated clock, exclusive. If missing or
unevaluable observations, a discontinuity, or the selection boundary terminate
a run, its end is unknown; report last supported clock separately and mark
right truncation where appropriate. A run beginning at the first evaluable
selection clock has left-boundary uncertainty. Unknown end never means recovery.
For navigation only, the half-open interval includes the last observed true frame
using its original XY frame+1 and clock+0.1; this nominal endpoint is explicitly
separate from proven elapsed duration and tactical end.

Minimum separation (initially 0 s) groups confirmed runs separated by a shorter
**fully evaluable, continuous false interval**; never across unknown/gaps/periods.
Store constituent runs, their separate confirmations, gap duration, supported
exceedance duration and full span. Grouping does not turn the false gap into
continuous threshold persistence. Peaks are per indicator with original frame,
value and Δ/δ; there is no cross-unit weighted peak. The first selected triggering
indicator provides a labelled representative peak cursor; it does not rank
effectiveness. Timeline stars use the displayed indicator's own peak change.

## Observation-aware diagnostics

Retain every candidate with quality warnings. Record included IDs/count,
detected/extrapolated/unknown flags, expected coverage and missing IDs (only
where metadata supports a denominator), ball availability/detection, current vs
reference composition and context discrepancies. Composition changes do not
silently suppress candidates, but prevent attributing a change solely to motion.

For each current observation/reference, the common-player diagnostic intersects
current IDs with IDs present in **every applicable metric-evaluable reference
frame**. Recalculate geometry only on these existing stored XY coordinates for
that fixed intersection. Report common IDs, n, pair denominator n(n−1)/2,
reference count and metric statuses. No missing player is imputed. Empty or
mathematically insufficient intersections stay unevaluated. A small intersection
is not the original team's structure. Per-player comparisons use the same ID
over evaluable reference records, report its own denominator and retain neighbors;
they do not identify tactical responsibility or marking assignments.

Each of the four populations is compared **temporally against its own reference**.
Cross-population deltas are labelled observation sensitivity, never temporal
motion, equivalent full-team estimates or measured ground-truth errors. In
particular the known frame-281 hull difference is not a temporal breakdown.

## Context and allowed interpretation

Associate original official phases, tracking/phase possession, compatible events
and delivered EPV/pressure fields. Preserve missingness and conflicts; do not
interpolate, recalculate, or use EPV to define candidates. Phase/event intervals
are context metadata, not authorization to export observations outside selection.
Derived candidate IDs never masquerade as official phase IDs. Navigation uses the
existing XY EpisodeSelection with phase_id=None plus a versioned provenance
sidecar retaining parent official episode, fixed team and detector configuration.

Candidate counts and boundaries are sensitive to window, thresholds, persistence,
observation availability and composition. Scenarios 10/20/30/50% and 0.5/1/2 s
are exploration only. The end of a geometric exceedance is not confirmed recovery;
Recovery, Readiness and F3.5 remain out of scope. SCI-001–014 remain open.
