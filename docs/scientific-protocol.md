# Scientific protocol — DI-F4, 0.1.0-draft

Status: **DRAFT_PENDING_APPROVAL**, 2026-12-03. Schema 1.0.0. This is a prospective
proposal for separately authorized F4 work, not a public preregistration or a frozen
protocol. No new real-data analysis, EPV association or significance test is performed
in F4.1. Every real hypothesis is **NOT_EVALUATED**.

## Evidence boundary and target population

F1–F3 explored match 1925299, phase 4, candidate/parameter alternatives and observation
quality. Those observations remain historical exploratory evidence. In particular,
ANY over 16 indicators followed exploration of hull-area configurations; the observed
candidate count cannot justify a confirmatory configuration. No retrospective
preregistration, outcome-blind holdout or independent replication is claimed for this
match. New eligible, previously unexamined matches would be a different population.

Use SkillCorner Open Data exclusively. The locally pinned GitHub revision is
4340d274572876239c154c90bc507a9b3250a656 and the resolved Body Pose HF revision is
a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a. The historical catalog has 20 match records.
The local official README describes 10 XY matches and Dynamic Events for the same
10, plus two Body Pose matches. It describes player-season physical aggregates,
filtered to performances longer than 60 minutes. It does not establish the reported
175 physical-match count or Cup eligibility. Discovered, announced, declared,
locally verified, jointly evaluable and officially eligible are separate concepts.
All eligibility remains **Unverified**. No automatic intersection of these sets is
assumed. See [source evidence and acquisition plan](f4.2-acquisition-plan.md).

The intended population is eligible, source-verified defensive episodes and, for H4,
player-events with appropriate Pose support. The estimands below are conditional on
observability unless a separately approved missingness/design strategy changes them.
Neither one explored match nor two announced Pose matches supports generalization to
professional football.

## Questions, constructs and operationalizations

The authoritative machine-readable [registry](../research/0.1.0-draft/hypotheses.json)
contains RQ1–RQ5/H1–H5, priority, role, target population, sources, units, variables,
estimands, comparison, inclusion/exclusion, analysis plan, uncertainty, sensitivity,
conclusion rules and limitations. The version is carried by its enclosing declaration.
The [variable dictionary](../research/0.1.0-draft/variables.json) defines units, missing
rules, time rules and construct limits. Operational definitions reuse the original
engines; F4.1 does not modify them.

| Question | Football rationale and construct | Proposed primary operational contrast | Unit / source |
|---|---|---|---|
| H1 | Defensive spread can accompany different available space and threat; smaller spread need not be safer | Mean prior hull area, upper versus lower within-context quartile; subsequent opponent possession EPV endpoint | Phase landmark; XY, phases, events, metadata |
| H2 | Sustained geometric excursions may accompany threat evolution | Confirmed original candidate versus outcome-blind matched at-risk control; pre/post EPV change | Candidate/control pair; Shape and Breakdown evidence |
| H3 | Return to geometric reference may accompany later threat evolution | Recovery confirmed by a common landmark versus observed not confirmed, then later EPV change | Candidate landmark; frozen Recovery evidence |
| H4 | Observable prior posture/orientation may relate to later movement | Prior circular/axial features versus subsequent displacement/change, stratified by existing motion | Player-event; Pose, anchors, verified ball/sync |
| H5 | Coverage, measurement and methodological assumptions may alter what can be concluded | Paired hypothetical scenarios versus existing observations, with evaluability and conclusion admissibility | Scenario/episode/player-event; QC and H1–H4 evidence |

H1 is the **single primary candidate question**, initially exploratory and
non-directional. H2–H4 are secondary exploratory; H5 is methodological. No question
is confirmatory merely because it is listed here. A future confirmatory designation
requires an approved amendment, justified practical effect criterion, eligible new
data and an analysis plan fixed before those outcomes are inspected.

Secondary H1 variables include width, depth, rectangle/hull area, RMS dispersion,
pair spacing and ball distances. They remain separate quantities; there is no
composite compactness/success score and no automatic best-metric selection.

## Timing and information availability

All seconds are period-local source time, not a merged match clock. XY frames
(10 Hz) and Pose frames (25 Hz) remain separate identifiers. Exact rational matches
satisfy 2 × Pose frame = 5 × XY frame only with compatible period and verified clock;
nearest display alignment is not exact scientific synchronization. Do not fit an
offset or transform to improve an outcome association.

Proposed windows, awaiting approval:

| H | Anchor | Exposure / status evidence | Outcome |
|---|---|---|---|
| H1 | Phase start + 1 s, selected without outcomes | [anchor−1 s, anchor); phase must still exist at anchor | First opponent player_possession starting at/after anchor and ending within anchor+5 s |
| H2 | Original candidate confirmation; fixed 1 s grid for controls | Detector uses original past reference; pre EPV endpoint ends in [anchor−1 s, anchor] | Comparable opponent event wholly within [anchor, anchor+5 s] |
| H3 | Original confirmation + 2 s, common landmark | Recovery confirmed using evidence at/before landmark; source must reach landmark | Pre endpoint available by landmark, post endpoint within next 5 s |
| H4 | Independently selected official phase/event anchor | Pose [anchor−2 s, anchor), with prior movement baseline | Pose [anchor, anchor+3 s], original movement-change confirmation |
| H5 | Same anchor as the source hypothesis | Frozen scenario applied to a copy only | Same scientific quantities and observability checks |

For H1, long possessions not fully contained in the window are not silently clipped:
the endpoint is unavailable under this estimand. No event or missing EPV is not zero
threat. Overlapping H1 windows remain dependent and are grouped by connected overlap
components for reporting. H2/H3 use the first confirmation per connected overlap
component for the primary descriptive comparison; all candidates form an explicitly
clustered secondary description. Player-events sharing a football event remain one
event cluster, regardless of the number of players or joints.

H2 controls have no confirmed candidate **at the anchor**. Do not remove a control
because it later develops a candidate: that uses future information. Report later
candidate exposure and consider it only in an approved time-varying sensitivity
analysis. Do not choose controls by EPV, future duration or complete future outcomes.

H3 uses a common risk set to avoid comparing “ever recovered” with “never recovered”
from onset. Censored-before-landmark candidates are outside that risk set, with a
reason retained. Peak magnitude/proportion can be descriptive retrospective quantities;
a peak found using later evidence cannot define a prior exposure. Per-indicator and
combined ANY/ALL recovery are separate. A positive recovery observation may coexist
with truncated later follow-up.

H4 uses only prior joints/ball/motion for prior descriptors. Do not resolve front
direction using future displacement or select whichever front yields alignment.
Axial orientation modulo 180°, estimated directional front modulo 360°, ball-relative
orientation, stance, reorientation, pre-existing motion and future movement are distinct.
Alignment with future movement is explicitly retrospective. None measures gaze,
scanning, attention, intention, perception, cognitive reaction time or awareness.

## EPV interpretation gate

The cached official README defines 12 EPV fields on player_possession rows, with
structural absence on other event types. Possession for/against start/end, possession
delta/total, pass-reception and pass delta/total are different variables.
For H1, the proposed endpoint is original possession_epv_for_end for the verified
opponent of the fixed defending team. Validate event team, phase and match metadata;
“for” is not automatically the defending team's perspective.

Before execution, verify exact scale, calibration, temporal attribution, as-of
availability, team perspective and missingness against official documentation.
The local description does not establish all of these. Do not assume every delta
or total is a probability in [0,1]. Retain negative values where semantically valid.
No EPV interpolation, null-to-zero conversion, hindsight-based event selection or
use of EPV to detect Breakdown/Recovery is allowed.

## Populations, confounding and missingness

Primary geometry proposal uses the original full-team provider population, retaining
detected/extrapolated flags and expected/observed player composition. Outfield and
detected-only versions are sensitivity populations, never interchangeable estimates
of the same complete team. Coverage thresholds and lineup/substitution requirements
must be approved before execution; they remain pending, not optimized on results.

Pre-anchor phase class, verified ball zone, team, match, elapsed time, score when
available, prior possession and player composition are candidate context variables.
Do not condition a primary association on later possession or another potential
mediator. Proposed context cells use phase class and three longitudinal pitch bands
based on verified metric pitch coordinates; interpretation as attacking thirds
requires verified direction. Sparse cells are reported unavailable rather than
merged after inspecting outcomes. Score availability may limit comparability.

The inclusion flow retains all outcome-blind anchors first, then required-variable
and joint evaluability counts. Structural EPV absence, missing source, uncertain
clock, invalid geometry, unavailable reference, insufficient follow-up and unknown
eligibility are different reasons. Report observed characteristics of included and
excluded units without outcome-guided selection. Complete cases alone identify a
conditional observed-case description; missing-at-random is not assumed. No automated
imputation or inverse-probability model is introduced.

## Analysis, uncertainty and conclusions

The [statistical plan](statistical-analysis-plan.md) proposes descriptive, paired
and stratified summaries before complex models. Match/team/player/episode dependence
and overlapping windows preclude independent-frame inference. Few matches trigger
descriptive case reporting, not an automatic hierarchical or bootstrap remedy.

Measurement error, observation coverage, synchronization ambiguity, methodological
sensitivity, sampling uncertainty and generalization limits remain distinct; see
[uncertainty framework](scientific-uncertainty-framework.md). Sensitivity grids are
not searches for stronger EPV associations. There is no global confidence score.

Use the [conclusion rules](scientific-conclusion-rules.md). Practical relevance
margins and adequate-cluster criteria are pending scientific justification. Neither
a small p-value alone nor a non-significant result establishes support/contradiction.
Unknowns and non-identifiability are legitimate results. No success/failure classifier,
prediction model, pressure/pitch-control model or alternative reorganization construct
is introduced.

## Traceability and approval

Each declaration has a scientific identity over its versioned scientific content,
separate from runtime profile, worker count and run identifier. Original engine
hashes, source revisions and declared file checksums are pinned in the proposal.
Use the [Evidence Passport](scientific-evidence-passport.md), [inclusion plan](research-evaluability.md),
[issue map](../research/0.1.0-draft/scientific-issues.json), [gap method](data-gap-analysis-methodology.md)
and [batch plan](scientific-batch-plan.md). All SCI-001–023 remain OPEN.

The concrete [approval decisions](protocol-freeze-and-amendments.md) must be resolved
before F4.2. Approval of a protocol is separate from authorization to acquire data
or execute the next phase. F4.1 stops with this draft.
