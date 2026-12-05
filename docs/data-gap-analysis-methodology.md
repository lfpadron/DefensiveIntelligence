# Data Gap Analysis — methodology and contract 1.0.0

A gap is tied to a research question, required variable and estimand. It describes
why an inference is limited and what evidence could help; it does not promise a
causal conclusion or authorize acquisition. The versioned
[initial gap matrix](../research/0.1.0-draft/data-gaps.json) derives from SCI-001–023.
All are proposals and all issues remain OPEN.

Each gap requires gap_id, research_question_id, hypotheses, required_variable,
available_proxy, missing_data, coverage_limits, measurement_limits,
synchronization_limits, design_limits, additional_evidence, acquisition_proposal,
expected_benefit, residual_limits and category. Null proxy means no defensible proxy;
never silently substitute a different construct. The common declaration also pins
schema/protocol version, scientific identity and synthetic marker.

| Category | Appropriate action proposal | What it cannot guarantee |
|---|---|---|
| existing_data | Verify existing source semantics, inspect authorized bounded evidence, reconcile metadata | Cannot infer unknown truth or correct unresolved timing by favorable fit |
| more_observations | Acquire separately authorized independent representative matches/player-events | More dependent frames may not improve effective N or transportability |
| better_precision | Obtain independent calibration, synchronized timestamps, error covariance or improved measurement | Provider p90 alone cannot justify a CI or distribution |
| new_variables | Obtain a directly relevant variable when a proxy does not identify the construct | Body pose cannot become gaze/attention by relabeling |
| different_design | Plan external validation, representative sampling or a suitable causal/experimental design | More of the existing observational data cannot remove structural non-identifiability |

Assess expected benefit qualitatively against the actual estimand: source coverage,
identifiability, reduced synchronization ambiguity, independent-unit support or better
calibration. Keep residual limitations even after the proposed acquisition. Distinguish
a data gap from an implementation bug, a scientific open issue and resource debt.

Prioritize semantics/eligibility and synchronization before expensive archives.
Use outcome-blind expected information benefit and resource cost; never prioritize
matches likely to produce favorable hypotheses. A future inspector should expose
required and available variables, blocked conclusions, proposals and remaining
limits, with no automatic “confidence improvement” percentage.

The contract validates required fields/categories/residual limits and identity.
It cannot decide scientific identifiability or verify that an acquisition will help;
those decisions require documented methodological review and future authorization.
