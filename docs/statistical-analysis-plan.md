# Statistical analysis plan — DI-F4 0.1.0-draft

Status: DRAFT_PENDING_APPROVAL. This document specifies proposed analyses; no new
effect, confidence interval, p-value, regression or multi-match result is computed.

## Common analysis rules

Keep match-specific and team-specific descriptions visible. Within-match contrasts
are the first level of analysis. Equal match weighting is the proposed pooled
target; event weighting would estimate a different quantity and needs an amendment.
Repeated teams across matches, players across episodes and overlapping windows
remain dependent. Match clusters alone may not capture repeated-team dependence.

Use native units and signed effects with transparent denominators. H1 is the only
primary candidate contrast; H2–H4 are secondary exploratory and H5 methodological.
Do not select directions, windows, populations, indicators or outcomes by observed
significance or magnitude. Report all prespecified feasible comparisons and reasons
for infeasible comparisons. Multiplicity includes metrics, windows, populations,
indicators and scenario grids, not just five question names.

No numerical practical-relevance margin or minimum independent-cluster count is
scientifically justified by the current one-match exploration. Both are approval
gates. Until justified, report descriptive effects and uncertainty limitations;
do not apply a numeric “adequate N” rule invented here. If future confirmatory
testing is authorized, nominate one endpoint/contrast and an error-control family
before results; the proposed familywise method is Holm for the explicitly enumerated
secondary tests, not silently applied to a selected subset. Exploratory displays
must not masquerade as confirmatory findings.

Resampling, if later justified, samples independent football clusters at the level
supported by the design, preserving nested rows and overlap components. Never
bootstrap frames or joints as independent observations. With few or nonexchangeable
matches, report case distributions and match-specific contrasts without claiming
population confidence intervals. Hierarchical models require enough clusters,
identifiable variance components and a separately reviewed specification; partial
pooling cannot create independent information.

No automatic deletion or imputation of missing observations. Show flow and reasons,
source/quality strata and observed covariate differences between included/excluded
units. Selection-sensitive conclusions are conditional. Censored times remain
interval/boundary information. No arbitrary replacement with horizon+1, infinity,
zero or a favorable endpoint.

## H1 Shape

Estimand: upper-minus-lower within-context hull-area quartile difference in mean
subsequent opponent possession EPV endpoint. Quartiles use all valid exposure
landmarks in that match/context before examining outcomes, including anchors whose
outcome later proves unavailable. Ties at cutpoints may prevent distinct groups;
report no contrast instead of splitting equal values by outcome or player identity.
Exclude middle quartiles from this contrast but retain them in the inclusion ledger
and descriptive curve. Keep group counts and missing endpoint counts separately.

Describe prior hull-area distribution, coverage, player composition and endpoint
availability; display native-unit EPV means/medians and raw per-match contrasts.
Potential nonlinearity is expected: secondary smooth/categorical descriptions
require sufficient data and a fixed specification, with no universal “compactness
is safer” direction. Other Shape descriptors remain secondary, not substitutes
chosen when hull results are unfavorable.

Context matching/stratification uses pre-anchor variables from the protocol. This
is an association under observed contextual comparability, not an intervention
effect. If contexts are sparse, report cells as unavailable; do not collapse them
after seeing EPV. Sensitivity: observed/extrapolated populations, fixed windows,
ball availability, composition changes and context definitions.

## H2 Breakdown

Estimand: paired candidate-minus-control difference in pre-to-post opponent EPV
change, per match and context. Describe original onset/confirmation/peak/end,
frozen/rolling reference, trigger set, threshold, persistence and quality first.
Candidate-negative is distinct from detector-unevaluable. Use confirmation as the
observable anchor; original onset uncertainty remains visible.

Controls are selected from a fixed 1 s grid using pre-anchor match, team, phase
class, verified ball zone and elapsed-time proximity. Proposed matching is 1:1
without replacement, deterministic nearest time (earlier timestamp then stable ID
break ties), with a 60 s maximum distance proposed for approval. No eligible match
means unmatched, not a widened outcome-guided search. Later candidate contamination
is reported, not used for retrospective removal.

Retain first confirmation in each connected overlapping 5 s outcome-window component
for the primary descriptive contrast. Additional candidates are a clustered
secondary analysis. Report matched, unmatched, detector-unevaluable and endpoint-
missing denominators. Differences in baseline EPV and context are described, never
“balanced” through outcome-dependent exclusions. No causal detector-performance
claim; no detector thresholds tuned on EPV. Original ANY-16 scenario is an explored
configuration, not a validated scientific definition of defensive failure.

## H3 Recovery

Estimand: post-landmark EPV change contrast between recovery confirmed by a common
confirmation+2 s landmark and not confirmed by that landmark among observed members
of the same risk set. Recovery ascertainment uses only information at/before the
landmark. Analyze indicator-specific states and original combined rule separately.
Magnitude/proportion, first return, confirmation, persistence, residual and later
excursions are descriptive quantities with their information-availability labels.

This landmark proposal avoids an “ever recovered” exposure requiring survival into
the future. It changes the population to candidates observable at the landmark;
show exclusions and do not generalize back to all candidates. Covariates must precede
the exposure/landmark as appropriate; later possession is not automatically a
confounder. No recovered/not-recovered success labels.

Time-to-recovery methods are only a future option if start anchors, at-risk entry,
event definition and censoring assumptions are justified. Selection/gap/source
censoring may be informative; Kaplan–Meier or Cox methods are not automatic solutions.
Limited horizons produce “not observed within available follow-up”, not definitive
absence. A first recovery may be observed while stability follow-up is censored.
Sensitivity includes 5/10/20% relative bands, 0.3/0.5/1.0 s persistence, upper/symmetric
bands and 1/2/3 s landmarks; these are proposals, not a selected optimum. Zero
reference and denominator cases remain unevaluable under original engine rules.

## H4 Body orientation

Describe prior axial orientation using doubled-angle circular summaries, directional
estimates using ordinary circular summaries, and concentration/undefined resultants
explicitly. Never average 179° and 1° arithmetically as an axial 90°. Analyze stance,
ball-relative angle and reorientation separately from future displacement and
observed movement-change timing.

Proposed effects are circular-linear descriptive patterns, conditional distributions
of future bearing/speed change, and per-player/event native-unit comparisons.
Stratify pre-existing movement; do not call observed confirmation latency a reaction
time. If circular association or regression is later proposed, specify axis versus
direction, null model, clustering and concentration assumptions first.

With only two declared Pose matches and potentially selective coverage, population
inference is not supported merely by many frames/joints. Case-level illustrations
and empirical distributions are the fallback. No front sign or feature selection
using future movement. Jointly evaluable cohorts require explicit denominators and
overlapping reasons (SCI-023). Temporal/spatial product conflicts and sample phase
mismatch cannot be solved by model fitting to desired outcomes.

## H5 Quality

Paired estimands are scenario-minus-reference metric changes, candidate overlap/
identity changes, per-indicator/combined recovery state transitions, retained
evaluable units, independent-cluster availability and changes in admissible
conclusion state. The existing observations are a reproducibility reference, not
ground truth; scenario error relative to that reference is not measurement accuracy.

Future scenarios distinguish independent random dropout from contiguous bursts,
player-correlated and team-correlated dropout; independent joint perturbations
from body-correlated translations/rotations; and constant offsets from time-varying
clock/gap failures. Proposed design factors: dropout 0/5/10/20%, bursts 0.1/0.5/1 s,
time offsets ±0.04/±0.1/±0.2 s, spatial scales 0/0.05/0.1/0.2 m and angular offsets
0/5/10/20°. These are hypothetical engineering stress levels pending calibration,
not estimates of actual error or universal acceptance limits. Provider p90 alone
does not identify a Gaussian SD, covariance or coverage interval.

Proposed seeds 4101, 4102, 4103 identify repeatable hypothetical random scenarios;
their small count is not a Monte Carlo precision claim. Use a staged one-factor
design first, then scientifically motivated interactions approved before execution.
No exhaustive favorable-result search. A future Data Quality Sensitivity Map should
show variables, scenario assumptions, effect changes, evaluability loss and remaining
limits. A Data Quality Requirements table should express minimum source/sync/support
requirements per hypothesis without a global confidence or readiness score.
