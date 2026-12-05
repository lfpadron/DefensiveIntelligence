# F4.1 — Scientific Protocol & Hypotheses

Date: 2026-12-03. Status: **completed as a draft deliverable, pending protocol approval**.
No definitive freeze, new scientific evaluation or F4.2 execution. All real hypotheses
remain **NOT_EVALUATED**. Eligibility remains **Unverified**.

## Baseline consolidation

F3.6B was consolidated locally as
`c7ef12802b2589f537c96e8c15c586da5234c776`, parent
`c017220746712cfddf97462c2b82ef6ca681ed8b`. The commit contains 49 reviewed F3.6B
files (1615 insertions, 48 deletions), independently of the subsequent F4.1 changes.
Initial Regression ran once: **690 passed in 83.80 s** (wrapper wall 85.369 s), with
JUnit, selected test IDs and profile configuration retained externally.

Before consolidation: compileall, pip check, offline uv lock, diff checks, incremental
typing, source exclusion and 6/7/38 integrity checks passed. Full-src typing retained
166 inherited diagnostics. The six F3.6B browser-evidence files were reviewed: four
JPEG perspectives were visually inspected and two JSON browser checks had empty
logs. No credentials or private filesystem paths were observed; displayed football
data belonged to the authorized SkillCorner match. Hashes and review records are
retained. No new browser run or Streamlit restart was needed or performed in F4.1.

## Delivered scientific design

- [Scientific protocol](docs/scientific-protocol.md): explicit population, units,
  anchors, source semantics, inclusion/exclusion, uncertainty and permitted claims.
- [Statistical analysis plan](docs/statistical-analysis-plan.md): five distinct
  estimands/designs, simple descriptions first, dependence, selection, censoring,
  missingness, multiplicity, practical-criterion and cluster-adequacy gates.
- [Uncertainty framework](docs/scientific-uncertainty-framework.md): measurement,
  coverage, synchronization, sensitivity, sampling and generalization separated.
- [Evidence Passport](docs/scientific-evidence-passport.md) and
  [Data Gap Analysis](docs/data-gap-analysis-methodology.md): versioned contracts,
  pending/incomplete states, portable references, limitations and improvement proposals.
- [Evaluability and denominator plan](docs/research-evaluability.md): source/requirement
  matrix, match/episode/player-event flows, exclusive primary exclusion reasons,
  overlapping censoring and independently justified sample size.
- [Conclusion rules](docs/scientific-conclusion-rules.md): all seven requested summary
  states with separate feasibility/execution/conclusion axes. No p-value classifier,
  automatic equivalence or success label.
- [Future Inspector design](docs/scientific-evidence-inspector-design.md),
  [acquisition proposal](docs/f4.2-acquisition-plan.md),
  [incremental resource plan](docs/scientific-batch-plan.md) and
  [freeze/approval procedure](docs/protocol-freeze-and-amendments.md), without executors
  or new UI.

The [versioned bundle](research/0.1.0-draft/protocol.json) contains seven scientific
declarations plus a protected-engine hash manifest: five hypotheses, 20 variable
definitions, all 23 OPEN scientific issues, nine initial data gaps, local source
evidence and 83 declared product-level acquisition-plan rows. The latter are an
inventory for prioritization, not permission or a plan to download every file.

H1 is the sole primary candidate, initially exploratory/non-directional. H2–H4 are
secondary exploratory and H5 methodological. Historical match1925299 is explicitly
explored, not retrospectively preregistered. H3 proposes a common post-confirmation
landmark to avoid future-defined recovery groups. H4 forbids using later displacement
to resolve prior front direction and distinguishes body geometry from gaze/cognition.
H5 proposes hypothetical scenarios; none is executed and none estimates ground truth.

Current draft scientific identity:
`a938d726fc737c29afd4512ab466f1ff3e0258bd756e1f5fca840cd771f97dee`.
The proposal binds source revisions, protected engine hashes, registry, dictionary,
methodological documents, conclusion rules and proposed parameters/scenarios/seeds.
It has no approval record and is not frozen or publicly preregistered.

## Source findings and unresolved gates

Only existing local official documents, catalog/tree/manifest metadata and historical
verification evidence were inspected. No new internet/source verification is claimed.

| Item | Finding |
|---|---|
| Catalog | 20 discovered match records; not an eligible/evaluable population |
| Official cached README | Announces 10 XY matches and events for those 10; two Pose matches |
| Pinned file tree | Declares 20 metadata, 20 XY, 20 event and 20 phase paths; scope differs from the README announcement |
| Pose | Two declared matches; pinned HF revision, separate sample/full scope |
| Physical175 announcement | Not confirmed by the available local official documentation; CSV is player-season aggregate with >60 min performance selection |
| Locally verified historical foundation | Match1925299, six originals; no new multi-match verification or scientific N |
| Cup eligibility | Unverified; official confirmation required |
| EPV | Original possession/pass for/against/start/end/delta/total semantics kept separate; exact scale, calibration and as-of/team/time attribution still require confirmation |
| Tracking sizes | Tree entries are LFS pointers; pointer byte size is not payload size and Git blob SHA1 is not payload SHA256 |

SCI-001–023 remain OPEN. The issue map retains detected/extrapolated population
differences, OBE timing/spatial conflicts, SCI-008 sample phase mismatch, phase251
and Pose clock discontinuities, joint/angular uncertainty, uncertain candidate onset,
recovery censoring, eligibility and the selected Readiness cohort. Simultaneous
frame281 population-area differences are not interpreted as temporal recovery.
TECH-001–008 remain tracked, including TECH-005 automatic memory/eviction policy.

## Implementation and verification

New stdlib-only research validators implement canonical identities, version checks,
scientific states, absence of invented effects, denominator accounting, censoring,
typed uncertainty, incomplete passports, gap requirements, approval/amendment binding
and F3.6B portable references. The JSON Schema is explicitly structural; semantic
validation is required for cross-field invariants. Neither validates scientific truth,
human authorization or statistical adequacy. No dependency or protected engine changed.

| Check | Result |
|---|---|
| Initial Regression, once | 690 passed, 83.80 s pytest / 85.369 s wrapper |
| Development | 196 passed, 25.50 s pytest / 26.635 s wrapper |
| Closing Regression | **762 passed**, 71.85 s pytest / 73.237 s wrapper |
| Historical test preservation | All 690 initial test IDs retained; 72 new synthetic/offline contract cases |
| Post-LF portability Smoke | 104 passed; wrapper 1.458 s |
| Contract bundle CLI | Seven declarations, five hypotheses, 38 protected hashes; pending approval |
| Copy/clone portability | Passed from an independent directory with LF checkout simulation and nonexistent DATA root; no data root created |
| compileall / pip check / uv lock --check --offline / git diff --check | Passed |
| Incremental F4.1 and existing Workbench typing | Passed |
| Full-src typing | 166 inherited diagnostics remain; not a clean global typing result |
| Integrity before/after | **6 originals / 7 historical analyses / 38 protected files unchanged** |
| Source exclusion | Tracked and untracked non-ignored source/docs/JSON checked; no original/cache archive, personal-path or credential pattern found |

Test times describe separate test workloads, not an optimization benchmark. No
historical analyses were rerun for timing. Work was sequential, with no scientific
worker or batch execution. Existing 180 s / 1.5 GiB limits are diagnostic task
limits, not global application-memory guarantees.

A portability issue was found during review: Python-generated JSON initially used
Windows CRLF while Git requires LF. The new versioned JSON/schema/fixtures were
normalized to LF and draft file hashes refreshed before the final independent-copy
check and Smoke verification. Scientific JSON content and protected engine bytes
were unchanged. This is not a protocol freeze or a scientific amendment informed by
new results; no new real results exist.

## Evidence locations and reproducibility

All operational reports remain outside the repository under configured
`DATA/derived/protocol-validation/2026-12-03/`:

- `baseline-regression/`: initial JUnit, profile/selected IDs and test log.
- `baseline-audit/`: initial checks, source exclusion, integrity, typing and six-file
  browser review; `consolidation.json` records the independent F3.6B commit.
- `contract-smoke/`, `contract-development/`, `closing-regression/`,
  `portable-smoke/`: profile, JUnit and log for each authorized test stage.
- `closing-audit/`: final integrity/checks/typing, 690-test preservation, source
  exclusion, portable-copy verification, contract validation and Git review.

After cloning and installing the locked environment:

```bash
uv run python scripts/validate_research_protocol.py
uv run python -m pytest tests/test_research_contracts.py -q
uv run python -m pytest -q
```

The contract CLI and synthetic tests need repository files only, not local football
data. The historical hash-audit evidence needs the separately available authorized
cache; it is not fetched automatically. Direct GitHub execution remains portable.
Actual Linux/macOS CI, a fresh online GitHub clone and fresh official-source/Cup
verification were not performed. The portable-copy test used the existing Windows
Python environment, so it does not claim cross-platform CI coverage.

## Git and authorized scope

Branch: master. HEAD: F3.6B commit c7ef128. F4.1 source, tests, contracts and documentation
remain local and uncommitted for review. Existing modified files are CODEX_TASK,
README, roadmap, scientific/technical/decision/common-contract documentation and
test-profile membership. New files are the research validator/CLI/tests/fixtures,
versioned research/schema bundle, eleven methodological/design documents and this
report. The closing Git review records the concrete status and file list.

No original/historical edits, full tracking or Pose parsing, downloads, new EPV
associations, significance tests, perturbation runs, multi-match evaluation,
index reconstruction, cache deletion, engine/formula changes, full Inspector UI,
remote changes, publication or subir_repo.bat execution. The user's localhost:8501
server was left untouched. No F4.2–F4.4, F5 or F6 started.

## Approval and acceptance limits

The concrete [ten methodological decisions](docs/protocol-freeze-and-amendments.md)
cover primary status/estimand, H1 windows/population/context, H2 controls/overlap,
H3 landmark/censoring, H4 prior-only orientation, practical margins/coverage/cluster
adequacy, H5 scenarios, official source/EPV eligibility gates and separate acquisition
authorization. These need user review before F4.2. Numerical practical margins,
coverage thresholds and independent-cluster adequacy remain PENDING_JUSTIFICATION;
they are not silently filled from the historical results.

The requested draft/contract/testing deliverables are complete. Definitive freeze,
official eligibility/175 verification and scientific evaluation are intentionally
pending as required by the scope. The schema is not a general-purpose JSON Schema
validator, and the copy check is not a claim of executed cross-platform CI. No other
scientific acceptance claim is made. Stop at F4.1 and await protocol approval.
