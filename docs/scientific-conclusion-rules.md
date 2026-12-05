# Scientific conclusion rules — 0.1.0-draft

Use three axes: data feasibility, execution and scientific conclusion. A summary
state is derived consistently from them; censoring is separate and can coexist
with an observed effect. F4.1 real registry entries are NOT_ASSESSED /
NOT_EVALUATED / NOT_EVALUATED. A planned analysis is not evidence.

| Summary state | Required interpretation |
|---|---|
| SUPPORTED | Completed, identifiable evaluation compatible with the prespecified hypothesis, practically relevant under an approved criterion, with uncertainty, assumptions, multiplicity and limitations assessed |
| CONTRADICTED | Completed, adequately informative evaluation inconsistent with the prespecified hypothesis under approved criteria; not merely a large p-value |
| INCONCLUSIVE | Evaluation completed but evidence does not distinguish the alternatives sufficiently, including uncertainty or conflicting sensitivity |
| INSUFFICIENT_DATA | Required construct may be measurable but independent/evaluable information is inadequate for the intended conclusion |
| REQUIRED_DATA_MISSING | A required source/variable/window is absent; no effect is fabricated |
| NOT_IDENTIFIABLE | Construct or estimand cannot be identified under the available variables/design, even if many rows exist |
| NOT_EVALUATED | No completed scientific evaluation; pending or failed execution does not create a conclusion |

Feasibility values: NOT_ASSESSED, FEASIBLE, LIMITED and the three data-limitation
states above. Execution: NOT_EVALUATED, PLANNED, RUNNING, COMPLETE, FAILED,
CANCELLED. Scientific conclusion: SUPPORTED, CONTRADICTED, INCONCLUSIVE or
NOT_EVALUATED. If feasibility blocks evaluation, retain NOT_EVALUATED on the
conclusion axis and the specific reason in the summary. An interrupted/cancelled
execution never becomes “no association”.

Support/contradiction requires traceable effects/results plus a basis documenting
effect interpretation, practical criterion, uncertainty assessment, assumption
review, multiplicity review and limitations. The validator checks completeness and
consistency, not whether the science is correct. No code classifies a hypothesis
from a p-value or optimizes parameters to obtain a state.

Practical relevance thresholds are **PENDING_JUSTIFICATION** for all H1–H4 estimands.
No equivalence/non-inferiority claim is allowed without a prior justified margin,
adequate design and appropriately informative uncertainty assessment. A statistically
non-significant result is not evidence of equivalence or contradiction. A small
p-value is insufficient for practical or causal support.

Censoring reasons include selection end, source end, period end and discontinuity;
left-onset uncertainty is another field. “No observed recovery before the selection
ended” cannot be exported as “recovery absent”. Geometry returning to a band is not
defensive success, and an EPV association is not a causal coaching recommendation.
