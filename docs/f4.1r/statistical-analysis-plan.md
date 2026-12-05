# Revised statistical analysis plan — 0.2.0-draft

Read with the revised protocol. This is design, not executed statistics. No real
effect, p-value, interval, perturbation or new sample size has been calculated.
The original SAP remains immutable. H1 is prioritized exploratory research; H2–H4
secondary exploratory; H5 methodological. D06 inferential gates remain pending.

## H1: target estimand, quantiles and selection

The primary quantity is a signed upper-minus-lower quartile contrast in mean original
opponent possession endpoint EPV among the complete technical follow-up/endpoint
cohort, conditional on verified context. The broader source population is all identified
defensive anchors; the contrast cannot automatically generalize to it. Native-unit
interpretation is blocked until pinned EPV scale/team/time meaning is adequate.

For each match/context, take all finite exposure-valid mean hull areas before looking
at future availability or EPV. Sort ascending x(1)…x(n). Define q25=x(ceil(.25n)) and
q75=x(ceil(.75n)), using one-based ranks (empirical inverse CDF, no interpolation).
Lower group: x≤q25; upper: x≥q75. If q25=q75, the contrast is unavailable; never split
identical values by outcomes, row order or arbitrary jitter. If q25<q75, all ties at
each boundary remain in that group, so group sizes need not equal n/4. Middle
observations remain in the denominator ledger. An empty source stratum, invalid
exposure or empty endpoint group gives no contrast, not zero. Two nonempty groups
may be mathematically computable yet scientifically inadequate; no universal N is
invented for that distinction.

Proposed context is original phase class × three equal longitudinal bands of the
verified metric pitch, with match and fixed defending team retained. Pitch bounds/
ball position must be valid. Do not call a band an attacking third without verified
direction. Record pre-anchor time, score when available, player composition and
detection/extrapolation support; unknown context is explicit. No post-anchor possession
or recovery is a matching confounder. Sparse strata are displayed as cases/unavailable;
do not merge them after inspecting EPV.

Display match/context contrasts first. If a descriptive across-match summary is later
appropriate within the same context, each eligible evaluable match contributes one
contrast with equal weight, regardless of its row count. Report contributing and
excluded matches and their event counts. Do not silently aggregate unlike contexts or
renormalize an unobserved context distribution. A single pooled cross-context
estimand would require a prospective weighting specification/amendment. Equal-match
descriptive summaries are not population inference.

Keep the eight follow-up flags from the protocol, their observed times when known,
and an exclusive earliest-exit ledger with ties explicitly co-occurring. Complete
follow-up is technical observability through five seconds; biological endings may
coexist. The primary exclusion reason partition and overlapping scientific reasons
serve different purposes. No possession loss → zero EPV rule. No “missing at random”
assumption for a turnover, whistle, phase transition or period end.

Complementary descriptions, prespecified regardless of association direction:
all-anchor flow; full/partial/no-follow-up counts by exposure/context; distributions
of possession loss, phase end, interruption and boundary times; pre-anchor quality/
composition/context distributions among retained/excluded anchors; and a separate
endpoint-available cohort with partial follow-up, using the same exposure cutpoints.
Do not pool that cohort into the primary contrast or prefer it because it looks better.
No imputation, inverse-probability model or causal correction is implemented.

All four original Shape populations receive separate descriptive/sensitivity labels.
A within-frame detected-only hull difference is a change in observed population, not
evidence of defensive recovery.

## H2: deterministic comparator protocol

Candidates are processed by match ID, period, confirmation timestamp, confirmation
XY frame, then original candidate ID. Build connected overlap components from
fixed [confirmation, confirmation+5 s] windows and retain the earliest confirmation
for the primary description; preserve other rows for secondary clustered reporting.

Create controls on the same period-local integer-second grid inside the selected
interval. Require valid original detector state/reference at the anchor and no
confirmed candidate then. Record distinct states: NO_CANDIDATE_DETECTED,
DETECTOR_NOT_EVALUABLE, CANDIDATE_OUTSIDE_SELECTED_INTERVAL and UNCERTAIN_ONSET.
The latter two are boundary/uncertainty flags, not mutually exclusive negative classes.
A future candidate or future recovery cannot decide comparator eligibility.

For each retained candidate in the above order, take an unused control from the same
match, defending team, period, original phase class and verified longitudinal band.
Only pre-anchor values enter this comparison. Require absolute time distance ≤60 s;
choose smallest distance, then earlier timestamp, then original XY frame/stable
control identifier. This deterministic greedy proposal is not a globally optimal
matching claim. Missing required context/unevaluable detector excludes that control
with a reason. Unmatched candidates and unused controls stay in the flow. Do not
expand the search by outcomes or read outside the selected window.

Describe pre-anchor context/EPV where usable, matching distances and unmatched units.
Endpoint availability is assessed after comparator assignment and must not rematch
pairs. Later control candidate exposure is labelled contamination, not removed using
hindsight. Compare candidate-minus-control pre/post EPV changes only where the two
endpoints have compatible fixed-opponent semantics. No post-recovery matching.

The 30/60/120 s calipers are sensitivity alternatives defined in advance, not experiments
run here. Detector/reference/ANY-16 choices remain historical explorations and cannot
be optimized against EPV. Paired and per-match descriptions precede inference.

## H3: landmark population and timing

Common landmark = original confirmation +2 s. Before assignment, verify the original
reference, search anchor and all classification inputs were available by this time.
Use the original frozen references; each indicator and the original combined ANY/ALL
rule is reported separately. “Confirmed by landmark” is distinct from currently
inside band and from stable throughout later follow-up.

Retain pre-landmark candidate ends separately from pre-landmark censoring. An ended
candidate with continuous support remains observable; it is not automatically excluded
or declared recovered. Censoring before landmark prevents classification in that common
risk set. Report all excluded candidates and original onset uncertainty. EPV outcomes
start after the common landmark, not at each group's different recovery time.

Recovery Fingerprint may expose original prefix rows/states and provenance. Full-window
representative/indicator peaks and final stability summaries are retrospective unless
known by the landmark. No future peak can create a prospective recovery exposure.
Magnitude uses the indicator's own peak; proportion is a percentage, not a unit ratio.
No new metric calculation occurs in this review.

Retain band grid 5/10/20%, persistence .3/.5/1 s, upper/symmetric bands and 1/2/3 s
landmark sensitivities. No choice is selected for a favorable recovery count or EPV
association. Limited follow-up is not definitive non-recovery. Survival/time-to-event
methods would require defensible entry, event and censoring assumptions; informative
selection/gaps prevent automatic Kaplan–Meier/Cox inference.

## H4: circular and observational design

Use strictly prior 2 s information and subsequent 3 s observation, with pre-existing
motion strata. Axial means use doubled angles; estimated fronts use directional
methods. Undefined/degenerate resultants remain missing. Later displacement cannot
choose prior front sign, anchor, player selection or feature definition.

Describe per-player/event distributions, future displacement, observed speed/turn/
persistence and support. Do not turn confirmation latency into cognitive reaction
time. Two declared Pose matches imply a very limited match population regardless of
millions of joint rows. Repeated players, episodes, teams and overlapping windows
remain dependent. No frame/joint bootstrap and no automatic hierarchical rescue.

## H5 and descriptive/inferential routes

Use the [quality and information plan](quality-and-information-plan.md), with paired
scenario-versus-existing-reference descriptors, state changes and evaluability loss.
A sensitivity range is not a confidence interval. No external validated-reference
comparison is currently executable or authorized.

Descriptive authorization could cover bounded geometry, original candidate/recovery
evidence, prior Pose features and observation/missingness inventories once the dependent
source and protocol gates are met. Numerical EPV comparisons additionally require
pinned field semantics/encoding/team/time confirmation. Descriptive does not mean
permission to bypass those requirements.

No practical margin, universal coverage threshold or minimum-match count is invented.
Inference remains blocked wherever its assumptions, representative sampling, independent
cluster adequacy, coverage or required practical margin lack justification. If an
exploratory variability pilot is proposed later, fix its descriptive goals and separate
its data from future confirmatory evidence; log all learned design choices as post-pilot.
No pilot runs in F4.1R. Multiplicity across metrics/windows/populations/contexts remains
disclosed; no favorable subset becomes the prespecified family.
