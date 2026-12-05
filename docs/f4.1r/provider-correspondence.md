# Provider correspondence register — administrative draft

Recorded 2026-12-05 under D15, **DRAFT_PREPARATION_AUTHORIZED**. Every entry is
**DRAFT_NOT_SENT**. No provider has been contacted and no response has been received.
Recipients below identify organizations only; no address, contact person or consent
to send is inferred. Response/source/date fields are deliberately empty (`null`).

The authoritative internal baseline is the nine numbered questions in
[provider-questions.md](provider-questions.md), mapped in order to Q01–Q09 in the
[source-verification record](../../research/0.2.0-draft/source-verification.json).
Question wording below is preserved, with line wrapping joined. No additional
questions are introduced. Priorities and routing are administrative proposals,
not scientific decisions or evidence that the questions have been answered.

The exact protocol remains **0.2.0-draft**,
`09f880f620eae4dc06f69f5e6049b008bea251f90284b0093266733e9f639de9`.
This register is outside its pinned scientific bundle and does not amend or approve it.
See the [administrative decision record](../../research/administrative/2026-12-05-closure.json).

Priority: **P0** = resolve before the dependent future acquisition/analysis decision;
**P1** = required for the relevant Pose/measurement interpretation;
**P2** = resolve before any future use of physical aggregates, which are currently deferred.
These priorities authorize neither sending nor execution. R01–R09 refer to the
[existing requirements matrix](../../research/0.2.0-draft/requirements-matrix.json);
SCI references retain their existing meanings and OPEN states.

## Q01 — Competition dataset eligibility and immutable scope

> Can PySport provide a definitive match/product whitelist and permitted immutable GitHub/HF revisions for Cup 2.0, including prior-Cup releases? Does the verified pinned20-match catalog satisfy that scope without a later revision?

| Field | Record |
|---|---|
| Intended recipient / priority | PySport competition organizers / P0 |
| Hypotheses / scientific issues | H1–H5 / SCI-006; R08 |
| Required evidence | Official edition-specific match/product whitelist and permitted GitHub/HF commit IDs, including any prior-edition exceptions |
| Current verification | Question PENDING_CONFIRMATION. Dataset scope is documented; per-match/revision certification remains pending |
| Correspondence status | DRAFT_NOT_SENT |
| Response | `null` |
| Response source / source date / received date | `null` / `null` / `null` |
| Potential protocol impact | Eligibility/source verification, source pins, acquisition plan and target-population restrictions; any changed pinned content requires amendment review |

## Q02 — Dynamic Events coverage and release compatibility

> Does the Cup 2.0 phrase referring to ten Dynamic Events matches mean only the ten additions, or all 20 catalog matches with event files? Which six were refreshed to v3 in the September8,2026 commit, and are comparisons across releases valid?

| Field | Record |
|---|---|
| Intended recipient / priority | SkillCorner for file/version mapping; PySport for competition announcement scope / P0 |
| Hypotheses / scientific issues | H1–H5, including H4 event anchors / SCI-006, SCI-007; R08, R09 |
| Required evidence | Official per-match event coverage/version table, six refreshed match IDs, applicable schema and documented compatibility/migration limits |
| Current verification | PENDING_CONFIRMATION. Twenty event paths and the refresh announcement are documented; ten-match wording and cross-release comparability remain unresolved |
| Correspondence status | DRAFT_NOT_SENT |
| Response | `null` |
| Response source / source date / received date | `null` / `null` / `null` |
| Potential protocol impact | Source inventory/eligibility, event availability, cohort/anchor rules and acquisition QC; no automatic pooling of releases |

## Q03 — Physical aggregate coverage discrepancy

> What explains175 announced physical matches versus176 on the first-edition submission portal? Which match IDs underlie the player-season aggregates and >60-minute performance filter? Is midfield-only coverage historical wording?

| Field | Record |
|---|---|
| Intended recipient / priority | SkillCorner for aggregate membership/filter; PySport for 175/176 announcements / P2 |
| Hypotheses / scientific issues | H5 information-tier/data-gap design; H1–H4 only if a later design proposes these aggregates / SCI-006; R03, R08 |
| Required evidence | Official underlying match list, aggregation grain, inclusion/filter definitions and explanation of the two public coverage counts |
| Current verification | PENDING_CONFIRMATION; underlying census has CONFLICTING_OFFICIAL_STATEMENTS (175/176). Player-season grain and the announcement are documented, not a verified payload census |
| Correspondence status | DRAFT_NOT_SENT |
| Response | `null` |
| Response source / source date / received date | `null` / `null` / `null` |
| Potential protocol impact | Source-count claims, data-gap/information-tier documentation and any future acquisition proposal; does not turn season aggregates into event outcomes |

## Q04 — EPV encoding, units, algebra and signs

> For each of the twelve EPV fields at the pinned revision, what are the numeric encoding/units, range where applicable, exact delta/total equations and sign conventions? Are endpoint values fractions, percentages or another scale?

| Field | Record |
|---|---|
| Intended recipient / priority | SkillCorner EPV/data documentation team / P0 |
| Hypotheses / scientific issues | H1–H3; H5 EPV sensitivity interpretation / SCI-005 as related attribution risk; D06 and R04/R07 are the explicit EPV/relevance gates |
| Required evidence | Version-specific twelve-field data dictionary with units, applicable ranges, equations, signs and explicit pinned-CSV applicability |
| Current verification | PENDING_CONFIRMATION; pinned CSV encoding/algebra remains unresolved despite documented field names and conceptual meanings |
| Correspondence status | DRAFT_NOT_SENT |
| Response | `null` |
| Response source / source date / received date | `null` / `null` / `null` |
| Potential protocol impact | EPV semantics/variable dictionary, H1–H3 endpoint/contrast interpretation and D06 relevance justification; no automatic numeric conversion or margin |

## Q05 — EPV model version, horizon and calibration

> Which EPV model/version produced the pinned CSVs? Does the public30-second/ interruption definition apply exactly? What calibration/error information exists?

| Field | Record |
|---|---|
| Intended recipient / priority | SkillCorner EPV/model documentation team / P0 |
| Hypotheses / scientific issues | H1–H3 and H5 / SCI-006 for source-version applicability; D06, R04, R06, R07 |
| Required evidence | Model identifier and release-to-CSV mapping; target/horizon definition; validation/calibration population, methods and reported limitations |
| Current verification | PENDING_CONFIRMATION. Current public model horizon is documented; pinned-CSV equivalence, version and calibration are not established |
| Correspondence status | DRAFT_NOT_SENT |
| Response | `null` |
| Response source / source date / received date | `null` / `null` / `null` |
| Potential protocol impact | EPV model provenance, measurement uncertainty and permissible endpoint interpretation; 30-second model horizon remains distinct from the 5-second research selection window |

## Q06 — Team perspective and temporal/as-of attribution

> Are start/end/reception values computed using only information available at their timestamp? How are endpoint frames, pass reception, turnovers and team perspective assigned, and are any retrospective smoothing or labeling inputs used?

| Field | Record |
|---|---|
| Intended recipient / priority | SkillCorner EPV and Dynamic Events documentation team / P0 |
| Hypotheses / scientific issues | H1–H3 and H5; H4 if event-time support is affected / SCI-002, SCI-005, SCI-022; R07, R09 |
| Required evidence | Version-specific team/frame/time attribution rules, boundary conventions, reception/turnover examples and explicit statement of input availability or retrospective processing |
| Current verification | PENDING_CONFIRMATION. Documented start/end/reception labels do not resolve exact as-of availability or fixed-team attribution |
| Correspondence status | DRAFT_NOT_SENT |
| Response | `null` |
| Response source / source date / received date | `null` / `null` / `null` |
| Potential protocol impact | Fixed-team EPV mapping, endpoint selection, prior-only comparators and landmark information boundaries; no change to historical anchors without versioned review |

## Q07 — XY, Pose, events and phase synchronization

> What synchronization/coordinate guarantees apply between events, phases, XY and Pose? How should observed OBE clock/coordinate conflicts, phase251 inconsistencies, period-local repeated clocks and Pose frame75601/75602 regression be handled?

| Field | Record |
|---|---|
| Intended recipient / priority | SkillCorner tracking, Dynamic Events and Body Pose documentation teams / P0 |
| Hypotheses / scientific issues | H1–H5 / SCI-002, SCI-003, SCI-009, SCI-022; R01, R09 |
| Required evidence | Revision-specific coordinate/clock/frame/period contracts and official clarification of the named historical discrepancies, with applicability and residual limits |
| Current verification | PENDING_CONFIRMATION. General 10/25 Hz and separate-pipeline documentation exists; observed local conflicts remain unresolved |
| Correspondence status | DRAFT_NOT_SENT |
| Response | `null` |
| Response source / source date / received date | `null` / `null` / `null` |
| Potential protocol impact | Synchronization requirements, evaluability/censoring and cross-product interpretation; no automatic repair, offset fitting or historical rewrite |

## Q08 — Sample phase and product-specific detection flags

> Can the sample named phase406 versus observed pinned phase397 discrepancy be clarified without changing historical evidence? How should different XY/Pose detection flags and extrapolated records carrying joints be interpreted?

| Field | Record |
|---|---|
| Intended recipient / priority | SkillCorner Body Pose/tracking documentation teams / P1 |
| Hypotheses / scientific issues | H4–H5 / SCI-008, SCI-010, SCI-011; R01, R02, R09 |
| Required evidence | Official sample identity mapping, product-specific detection/extrapolation/joint-availability definitions and revision applicability |
| Current verification | PENDING_CONFIRMATION. Historical discrepancy and flag differences remain explicit; source presence does not establish joint validity |
| Correspondence status | DRAFT_NOT_SENT |
| Response | `null` |
| Response source / source date / received date | `null` / `null` / `null` |
| Potential protocol impact | Sample identity documentation, source-quality interpretation and H4/H5 support/cohort rules; original records and frame-domain distinction remain preserved |

## Q09 — Joint error interpretation and calibration

> What validation/calibration and temporal/body covariance underlie p90_mae_cm? Is it an observation-specific bound/estimate with empirically verified coverage for this product/population, and what angular-error claims are justified?

| Field | Record |
|---|---|
| Intended recipient / priority | SkillCorner Body Pose measurement/validation documentation team / P1 |
| Hypotheses / scientific issues | H4–H5 / SCI-012, SCI-019, SCI-020, SCI-023; D06, R02–R06 |
| Required evidence | Definition and calibration/validation methods for p90_mae_cm, reference observations/population, empirical coverage, dependence/covariance evidence and justified angular-error interpretation |
| Current verification | PENDING_CONFIRMATION. No calibrated distribution, covariance or angular interval follows from the available p90 field alone |
| Correspondence status | DRAFT_NOT_SENT |
| Response | `null` |
| Response source / source date / received date | `null` / `null` / `null` |
| Potential protocol impact | Measurement uncertainty, H4 support/interpretation and H5 perturbation assumptions; no invented Gaussian error, coverage threshold or confidence score |

## Future response handling — design only

1. Preserve the original message/document and attachments in the external evidence
   store, with an immutable checksum and access appropriate to its contents. Do not
   put private correspondence, personal addresses or credentials in the repository.
2. Record source/author organization, source date, received date, question IDs and
   evidence of sending separately. An unlinked reply or a new public document does
   not prove these drafts were sent. Sending status changes only with user-provided
   evidence; D15 itself never authorizes contact.
3. Extract precise confirmed statements with their product/revision/population scope.
   Separate direct provider assertions, independently checked facts and our interpretation.
   Record unanswered subquestions, contradictions and any authenticity/applicability limits.
4. Map the evidence to hypotheses, SCI issues, R requirements and exact protocol
   fields/files. Keep the old evidence and restrictions visible; do not silently
   close an issue or declare the whole dataset scientifically adequate.
5. Decide explicitly whether an amendment is necessary. A change to a scientific
   field, source pin or pinned document requires a new version and parent-linked
   scientific identity for review. A receipt that changes no scientific content
   can remain an administrative evidence entry. Document the rationale either way.
6. Present the impact and remaining uncertainty to the user. Do not automatically
   edit/approve/freeze the protocol, resolve D06, authorize acquisition/execution or
   publish the correspondence. D11–D14 remain separate decisions.

For each future response use: response ID; linked question IDs; original evidence
reference/hash; source and dates; sending evidence (if any); confirmed facts;
interpretation; affected hypotheses/issues/requirements; exact affected protocol
paths; remaining uncertainty; amendment needed (`yes`/`no`/`pending`) with rationale;
and user disposition. No response record or scientific amendment is created now.
