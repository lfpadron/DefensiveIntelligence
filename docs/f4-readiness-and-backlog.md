# F4 readiness and scientific backlog — proposal only

F3.6B update: single-task identities, verified checkpoints, cancellation/resume,
resource profiles and KEEP-only inventory now provide bounded operational building
blocks. They do not authorize a batch or validate scientific hypotheses. The
scientific protocol, aggregation, dependence model and eligibility decisions below
remain future work. No additional uncertainty/degradation experiment was executed.

F3.6A does not authorize F4, additional matches or new downloads. The reference
match remains **Unverified**. One bounded phase and one laptop cannot establish
whole-match throughput, multi-match RAM demand or generalizability. No linear
projection from 204 XY / 510 Pose records is used as a capacity commitment.

## Batch readiness assessment

| Requirement | Existing basis | Gap before authorized batch processing |
|---|---|---|
| Incremental execution | Bounded indexed windows and result identities | Explicit job manifest and per-stage completion graph; avoid whole-match defaults |
| Checkpoints | Completed derivative manifests and atomic publication | Durable job-level checkpoints, partial evidence states, validated dependency closure |
| Cancellation | Some builders accept cancellation; diagnostic supervisor owns children | Cooperative stage cancellation for scientific workers; no corrupted final result |
| Resume | Compatible stored analyses can be reused | Verify hashes/config/version/parents before resuming; distinguish failed, cancelled and missing |
| Identity | Sources, engine code, parameters, population and selection recorded | Batch protocol/version, environment and aggregate inclusion identities |
| Budget | Serialized derivative limits, small replay caches | RAM/CPU/I/O admission control; disk reserve, queue limits and deadline reporting |
| Failures | Explicit per-engine missing/incompatible statuses | Persistent failure ledger with retry policy; a failed match must not erase others |
| Isolation | Match/period/source keys | Process/session lifecycle and cross-match contamination tests |
| Aggregation | Per-analysis exports | Protocol-defined units, denominators, missingness and censored outcomes; no averaging of incomparable populations |

Use an explicitly authorized small pilot before selecting concurrency. Future
projections must state episode length, source density, players, windows, retained
results, serialization, session count and OS-cache assumptions, with uncertainty
and worst observed cases. Reuse and fresh computation must be reported separately.

## F4.1 — Scientific Protocol & Hypotheses

Pre-register hypotheses, variables, populations, unit of analysis, inclusion and
exclusion criteria, denominators, windows, evaluability and censoring. Separate
geometric expansion/return, estimated posture and observed movement from tactical
error, preparedness, gaze and success. Record negative/control scenarios and
missing data treatment before observing associations. Preserve SCI-001–023.

## F4.2 — Multi-match Evaluation

Evaluate pertinent SkillCorner Open Data matches only after separate source
authorization and eligibility checks. Record match/product revisions and coverage;
keep findings stratified where data products or populations differ. Do not infer
eligibility or multi-match robustness from this match's technical reproducibility.

## F4.3 — Uncertainty & Robustness Evaluation

Propose controlled degradation of **copies** of existing observations as a
reference, never ground truth. Vary player coverage, detected/extrapolated
membership, XY precision, joint availability, correlated joint perturbations,
angular sensitivity, temporal windows, product timing offsets, missingness and
analytical parameters. Preserve untouched references and deterministic seeds.
No such new experiment is run in F3.6A; reexecuting the historical Readiness
configuration retains only its already authorized sensitivity calculation.

Distinguish numerical tolerance, mathematical sensitivity, measurement uncertainty,
sampling variability and scientific validity. Sensitivity ranges are not statistical
confidence intervals. Frames and joints are correlated; do not treat them as
independent samples. Candidate selection, player composition, observed-pose cohorts,
shared matches and repeated episodes require protocol-level dependence handling.

**Data Quality Requirements**: specify which observations, temporal associations,
units, denominators and validity conditions each intended inference requires.
**Data Quality Sensitivity Map**: a future map linking controlled data limitations
to evaluability and result changes, with missing/censored outcomes visible. Neither
concept is a new score, universal quality threshold or implemented product.

## F4.4 — Scientific Findings & Evidence

Report positive and negative findings, protocol deviations, reproducibility,
limitations and bounds of generalization. Separate observed associations from
causal explanations. Preserve exact inclusion sets and unavailable outcomes.
Record plausible improvements to source coverage, timestamps, joint estimates and
provider documentation as evidence-backed requests, not automatic source repairs.

Approval of F3.6B optimization would not authorize these experiments or downloads.

## Scientific Evidence Inspector — future F4.3/F4.4

Each finding should expose the research question, hypothesis, protocol and version,
source identities/revisions, effective sample and population, executed configuration,
result, justified statistical uncertainty, sensitivity, effective coverage,
synchronization limits, methodological limits, reproducibility and improvement
opportunities. Evidence and Workbench links must return to the exact supporting
episode, population, frame domain and analysis identity. F4.1 must define dependence,
denominators, inclusion/exclusion and decision rules before evidence is summarized.

Proposed states: SUPPORTED, CONTRADICTED, INCONCLUSIVE, INSUFFICIENT_DATA,
REQUIRED_DATA_MISSING, NOT_IDENTIFIABLE and NOT_EVALUATED. These are not determined
by a single quality threshold or a global confidence score. Lack of favorable
evidence is not automatically contradictory evidence. Sensitivity is not a
confidence interval. Findings must retain positive, negative and inconclusive
evidence and distinguish sampling uncertainty from limitations of measurement.

**“No determination can be made from the available evidence.”** is a scientifically
valuable outcome, with its reason and required evidence visible rather than hidden.

## Data Gap Analysis — future F4.3/F4.4

For an unresolved question record missing variables, effective-coverage gaps,
measurement and synchronization limits, design/identifiability constraints,
desired information or experiment, expected benefit and remaining limitations.
More data does not by itself establish validity; a proposed improvement is not a
proven causal explanation. Link each gap to the evidence it restricts and to a
concrete future protocol or provider request, never an automatic repair of originals.

F4.2 must assess positive and negative examples, effective coverage, within-match
and between-episode dependence and generalization before pooling. F4.4 maintains a
discovery catalog with favorable, contrary, inconclusive and unanswerable findings,
limitations, data-improvement proposals and exact Workbench traceability. Neither
the Inspector nor Gap Analysis is implemented or empirically evaluated in F3.6B.
