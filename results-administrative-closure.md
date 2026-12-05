# F4.1R & UX-002 — Administrative closure

Date: 2026-12-05. Administrative consolidation only, completed under the explicit
user instruction. User observations: **None**. Stop and await further authorization.

## Decisions and protocol boundaries

| Decision | Recorded status |
|---|---|
| UX-002 visual acceptance | APPROVED |
| D06 practical relevance, coverage and inference | PENDING_JUSTIFICATION |
| D11 protocol 0.2.0-draft | PENDING_APPROVAL |
| D12 protocol freeze | NOT_AUTHORIZED |
| D13 dataset acquisition | NOT_AUTHORIZED |
| D14 scientific execution | NOT_AUTHORIZED |
| D15 provider questions | DRAFT_PREPARATION_AUTHORIZED |

The [administrative record](research/administrative/2026-12-05-closure.json) retains
the nine previously approved decisions D01–D05 and D07–D10 and their original
2026-12-04 provenance. It is outside the pinned scientific bundle.

- Original 0.1.0-draft: `a938d726fc737c29afd4512ab466f1ff3e0258bd756e1f5fca840cd771f97dee`.
- Revised 0.2.0-draft: `09f880f620eae4dc06f69f5e6049b008bea251f90284b0093266733e9f639de9`.
- Both identities and all pinned files are unchanged. Definitive approval remains
  `null` in the revised protocol and approval request; H1–H5 remain NOT_EVALUATED.

## Independent local consolidation

| Increment | Local commit | Files |
|---|---|---:|
| F4.1R | `a0f19bb5301464a612fb0c9ed8afc63e2ffb2b0b` | 41 |
| UX-002 | `e12fd6b91c068d62982888a4e54180728a462132` | 7 |

F4.1R follows the existing F4.1 commit `a6a646c`; UX-002 follows F4.1R. Their exact
file sets and parent links were verified. All 347 pre-consolidation worktree files
matched the closed UX snapshot. The sole shared file, `scripts/test_profile.py`,
was staged with verified pre-UX F4.1R bytes, then with the UX-only addition. Both
commits preserved working-copy bytes and existing LF normalization. The independent
UX patch remains in external evidence (SHA256
`e07b9406803d5f3152cae0526e725414616b832d088e2884a9ebe497f51fe35e`).

This report belongs to a third, documentation-only administrative commit. Its hash
and final clean Git status are recorded in external `release-review.json`, avoiding
a self-referential commit hash. No equivalent commits were duplicated, history was
not rewritten, and no push, remote modification or publication occurred.

## Correspondence and future responses

The [correspondence register](docs/f4.1r/provider-correspondence.md) contains the nine
authoritative questions with exact wording (line wrapping joined), stable Q01–Q09
identities, organization routing, priorities, hypotheses/issues, required evidence,
current verification status and possible protocol impacts. All nine are
DRAFT_NOT_SENT; response/source/date fields are `null`. No additional question,
provider contact or received response is claimed.

Its response procedure preserves original correspondence and checksums, records
source/date/question IDs, separates evidence from interpretation, identifies
affected requirements/protocol fields and remaining uncertainty, and evaluates
whether an amendment is needed. Future responses cannot automatically approve,
edit or freeze the protocol or authorize acquisition/execution.

## Validation and integrity

- Closing **Regression: 809 passed in 71.97 s** (profile wall time 73.325 s).
  The test inventory exactly matches the previous 809 tests; none were removed or
  added. This includes UX label, raw pin/order, selection and navigation checks.
- Compilation, dependency consistency, offline lock validation, scoped workbench
  typing and whitespace checks passed. Full-source typing retains **166 inherited
  diagnostics** (nonzero exit), documented debt rather than a new regression.
- Before/after hashes match for **6 originals, 7 historical analyses and 38 protected
  analytical files**. The **24 original F4.1 files**, revised pinned documents and
  original/revised scientific identities pass the existing offline review validator.
- Exact question copies, nine prior approvals, seven current decisions, null approval
  fields and separate commit boundaries pass the administrative checks. New content
  uses portable logical paths; no personal paths or credentials were introduced.
- Application and scientific code are byte-identical to the closed UX snapshot.
  The only five changes to pre-existing files are the handoff, roadmap, decision log
  and appended status updates in the two increment reports.

Local evidence: `DATA/derived/administrative-closure/2026-12-05/`, including Regression
JUnit/profile logs, check results, original/revised protocol verification, before/after
integrity receipts, test-inventory comparison and separate commit receipts. `DATA`
is the existing external cache root; no machine-specific path is versioned.

## Modified administrative files and limitations

Updated [handoff](CODEX_TASK.md), [roadmap](docs/roadmap.md),
[decisions](docs/decisions.md), [F4.1R status](results-F4.1R.md) and
[UX-002 status](results-UX-002.md); added this report, the administrative JSON record
and correspondence register. Historical report measurements remain intact.

User visual acceptance is recorded from this instruction; no repeat browser session
was necessary. Existing [UX before](docs/evidence/ux-002/before.jpg) and
[after](docs/evidence/ux-002/after.jpg) evidence remains unchanged. No scientific
experiments, deep profiling, sporting-data downloads, index rebuilds or new UI
functionality were performed. D06, EPV semantics, source/eligibility/synchronization
requirements and existing technical debt remain unresolved. No freeze or F4.2.
