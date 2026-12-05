# Evaluability, denominators and inclusion — 0.1.0-draft

The [source inventory](../research/0.1.0-draft/sources.json) records metadata-level
facts, not multi-match scientific results. Do not add unlike units or equate files
with eligible/evaluable matches.

## Hypothesis–source–requirement and evaluability matrix

| H | Required sources | Necessary gate | Present foundation / evaluation state |
|---|---|---|---|
| H1 | XY, metadata, phases, original Dynamic Events EPV | Population/composition, period/clock, EPV semantics/team/units, authorized horizon | One explored local match verified; EPV and eligibility checks pending; NOT_EVALUATED |
| H2 | H1 plus original Shape/Breakdown configuration and references | Reference coverage, detector evaluability, outcome-blind controls/overlap policy | Historical configurations exist; no new control matching or EPV association; NOT_EVALUATED |
| H3 | H2 plus frozen Recovery evidence | Common landmark, band/persistence provenance, independent censoring axes | Historical censoring known; no new risk sets or EPV association; NOT_EVALUATED |
| H4 | Pose, metadata, independent anchors; verified ball where required | Joint/angle/position support, period/clock, separate product flags, prior-only features | Two Pose matches declared, one local explored match; phase251/SCI008 remain restricted; NOT_EVALUATED |
| H5 | Applicable H1–H4 evidence, QC and scenario plan | Error model assumptions, frozen seeds, retained-unit accounting | Historical quality evidence only; no perturbation runs; NOT_EVALUATED |

No local completeness claim extends from file existence to every variable/window.
Missing data is not non-identifiability: the latter means even the available/proposed
variables do not identify the construct/estimand, for example gaze from body pose.

## Flow and reason ledger

Maintain separate flow records for each named population and unit:

1. Match flow: discovered → eligibility assessed → officially eligible → locally
   available with required products → scientifically evaluable.
2. Episode flow: outcome-blind identified anchors → inclusion assessed → included →
   required exposure available → required outcome available → jointly evaluable.
3. Player-event flow: expected eligible player-events → observed → required joints/
   angles/position/time support → jointly evaluable.
4. Dependence inventory: matches, distinct teams, players, episodes and connected
   overlap components. Independent units are null until a design-based justification
   is recorded; joint and frame counts are never independent N.

Within one flow, assessed = included + primary excluded, and jointly_evaluable ≤
included. Primary exclusion reasons form an exclusive partition in fixed precedence:
eligibility/source unavailable, invalid selection/period, unresolved synchronization,
incompatible population/reference, missing required exposure, missing required
outcome, insufficient horizon, other documented design exclusion. Secondary reason
flags can overlap and are reported separately, not summed as extra exclusions.
A primary reason must not hide the secondary scientific limitations.

Censored_count is a subset of included units and may overlap jointly evaluable
quantities (e.g. recovery observed but stability follow-up truncated). Never subtract
it twice. Each window/variable gets its own coverage numerator and requested-slot
denominator. Counts unknown before execution remain null, not zero. Multi-match
effective sample sizes have **not** been calculated in F4.1.

H1's quartile contrast additionally reports all exposure-valid landmarks, cutpoint
ties, middle-quartile exclusions, endpoint absence and resulting group counts.
H2 reports candidate-free versus detector-unevaluable controls, overlap components,
unmatched candidates and matched pairs before endpoint filtering. H3 reports the
common landmark risk set and each censoring cause. H4 shows all expected player-events
and joint/prior-angle/movement requirements (SCI-023), not only plotted matrix points.

Availability bias is a scientific limitation. Compare pre-anchor observable context
and source quality between included and excluded units; do not assume complete cases
are representative or MAR. New data can change availability but does not automatically
identify missing constructs. See the [synthetic flow fixture](../tests/fixtures/research/flow.json)
and contract validation tests; its numbers are invented solely to test accounting.
