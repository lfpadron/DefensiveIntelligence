# UX-003 — Hierarchical Navigation & UI Control Inventory

Date: **2026-12-10**. Baseline **b360eb7ec316f11b7cd9cc0ad6ae9eab51c78dba**.
Status: **implemented locally; explicit user visual acceptance pending**.
No scientific approval, protocol freeze, F4.2, sporting download or publication.

## Delivered change

The existing navigation now has stable F*/SB* references. Thirteen segmented
navigation groups use display formatting; raw values, keys, callbacks, defaults,
order, conditional visibility, shared selection and playback logic are unchanged.
Existing functional headings and ordinary expanders receive prefixes. No selector,
container, analytical operation or data read was added to label formatting.

The actual interface uses segmented controls (browser radio groups), not native
tabs. Workbench retains its existing compact layout with global navigation in the
sidebar. F1.C/F1.E locate catalog/explorer under the actual F1 hierarchy; NAV.4
identifies the existing Scientific Evaluation placeholder without claiming F4 work.

| Before | After |
|---|---|
| Data Quality Inspector | F1 · Data Quality Inspector |
| Match Replay, Body Pose & Tactical Explorer | F2 · Match Replay, Body Pose & Tactical Explorer |
| 3 · Defensive Intelligence | F3 · 3 · Defensive Intelligence |
| Body Pose Explorer — F2.2 | F2.2 · Body Pose Explorer — F2.2 |
| Player skeleton (3D) | F2.2.1 · Player skeleton (3D) |
| Defensive Episode Intelligence — F3.5A | F3.5A · Defensive Episode Intelligence — F3.5A |
| Individual Analysis | F3.5B.4 · Individual Analysis |
| Recovery Fingerprint (Workbench analytics) | F3.5B.5.3 · Recovery Fingerprint |
| Resource settings | SB.3 · Resource settings |

All original English labels and old numeric decorations are preserved. The
redundant `3 ·` and trailing phase names are intentional under the prefix-only rule.

## Inventory and instructions

- [Complete inventory and before/after hierarchy](docs/ui-navigation-inventory.md),
  [JSON](docs/ui-navigation-inventory.json), [CSV](docs/ui-navigation-inventory.csv).
- [Manual validation reference](docs/ui-manual-validation-reference.md): exact
  paths, labels, ordered actions, checked local examples, expected/unexpected
  states and limitations for every implemented functional section.
- [Automation reference](docs/ui-automation-reference.md): existing keys/raw
  identities, browser roles, verified versus proposed selectors, conditional
  visibility and observable readiness. No new dependency, VHS or video system.
- [Pre-change source navigation snapshot](docs/evidence/ux-003/before-navigation.json),
  [browser observations](docs/evidence/ux-003/ui-observations.json),
  [functional route record](docs/evidence/ux-003/functional-validation.json).

The UTF-8 inventory contains **115 navigation references** and **683 application
widget/component records**. Static loops are expanded; dynamic options retain
their source expression and selection/display rules. Shared controls occur once
with applicable full paths. Native table/chart/tree actions belong to their owning
component record and are described separately in the automation reference.

| Verification | Controls/components | Navigation references |
|---|---:|---:|
| SOURCE_VERIFIED | 430 | 44 |
| SOURCE_AND_UI_VERIFIED | 172 | 59 |
| NOT_VERIFIED | 81 | 12 |
| UI_VERIFIED only | 0 | 0 |

Browser evidence observed 178 control records, including six blocked actions;
23 distinct control records have an explicit browser exercise recorded. Changing
several options of one selector still counts as one control. Server API interactions
are separate evidence and are not counted as visual verification. A blocked button
can be visible while its action remains NOT_VERIFIED.

## Functional and visual verification

Only existing local match **1925299** was used. The checked historical route used
catalog suffix `84b3ca20f03d/b6f0bd038468`, phase 4, P1, original XY `[281,435)`,
00:27.1–00:42.5, and margins 2/3 seconds. Exact result identities are documented
in the manual reference, not coded into application rules.

**105 successful local server interactions** covered quality entry points, real
phase preview, saved sample report, resource profiles, catalog pin, episode and
conditional filters; the four Workbench perspectives and five analytical panels;
all six integrated evidence views and four fingerprint modes; Shape, Breakdown
and Recovery result panels; Replay/Pose navigation, playback, return routes and
the Scientific Evaluation placeholder. One additional Readiness handoff failed
as described below. No scientific calculation was used to bypass that failure.

Browser checks separately verified main/secondary navigation, Pose's three modes,
the four Workbench perspectives, shared match/episode/pin, the historical candidate,
conditional filters/analytics, profile selection and away/back state preservation.
At 28.600 s the existing key moment had exact XY 296 / Pose 740 correspondence;
the next Pose observation was 28.640 / Pose 741 with XY unavailable at that exact
instant. These distinct frame domains and explicit missing observations were retained.
Playback advanced and paused; returning to the catalog and back retained Individual
Analysis, selected player, candidate, margins and the paused 34.560-s cursor.

The real phases preview displayed 10 rows / 44 preview columns and `Not counted
(preview)`. Loading the existing sample Pose quality report showed 309 frames /
143637 joint observations. Neither action downloaded data or reran quality analysis.

Representative inspected evidence:

| Evidence | What it establishes |
|---|---|
| [Before](docs/evidence/ux-003/before-quality.jpg) / [after F1](docs/evidence/ux-003/after-quality.jpg) | Main/secondary numbering, original labels retained |
| [Defensive navigation](docs/evidence/ux-003/after-defensive-navigation.jpg) | F3.1–F3.4, F3.5A/B and shared interval section |
| [Pose modes](docs/evidence/ux-003/pose-navigation.jpg) | F2.2.1/2/3, source and shared Key moments section |
| [Tactical](docs/evidence/ux-003/workbench-tactical.jpg) | Existing pitch, geometry, candidate and numbered perspectives |
| [Orientation](docs/evidence/ux-003/workbench-orientation.jpg) | Existing orientation layers at the same original clock |
| [Regional Pose](docs/evidence/ux-003/workbench-regional.jpg) | Existing collective pose perspective |
| [Individual](docs/evidence/ux-003/workbench-individual.jpg) | Real 3D skeleton and unchanged original observation |
| [Conditional analytics](docs/evidence/ux-003/workbench-analytics.jpg) | F3.5B.5.1–5 and existing Recovery Fingerprint |
| [Sidebar resources](docs/evidence/ux-003/sidebar-resources.jpg) / [navigation](docs/evidence/ux-003/sidebar-navigation.jpg) | SB.2/3/4, shared controls and narrow-sidebar limits |

![Numbered Workbench perspectives and original individual skeleton](docs/evidence/ux-003/workbench-individual.jpg)

No persistent duplicated selector was found. At the observed 702 × 893 viewport,
main labels wrap without losing their function with the sidebar collapsed.
The narrow sidebar ellipsizes some long F2/F3.5A labels and catalog values; full
accessible names/options remain available. No viewport override or layout redesign
was applied. Asynchronous browser snapshots sometimes retained the prior heading
briefly; inspected screenshots/post-render state were used for visual conclusions.

## Tests — exact results, including failed attempts

All **809 baseline test identities are retained**, plus **24 focused tests**.
No test was removed, skipped or behaviorally weakened. Four exact visible-label
expectations were updated in two existing test files; the playback assertion was
left unchanged. A normalized AST fingerprint verifies every other behavioral node
in the 16 modified UI modules against the accepted baseline. New tests also cover
ID uniqueness/parents/A-B suffixes, stable conditional prefixes, raw options/order,
no formatting I/O, shared pin/episode and navigation state, inventory reproducibility,
UTF-8 CSV/JSON equivalence and every interactive source call.

| Run | Result | Pytest time / profile wall |
|---|---|---|
| Development 1 | 264 passed | 25.50 / 26.629 s |
| Development 2, isolated environment | Interrupted after stalled progress; no completion claimed | Not a successful test run |
| Development 3 | 267 passed, 3 new inventory-test failures | 45.60 / 47.745 s |
| Development 4 | 270 passed | 48.09 s; full receipt external |
| Development final inventory | 270 passed | 53.92 / 56.284 s |
| **Complete Regression, executed once** | **828 passed, 5 failed** | **112.88 / 115.135 s** |
| **Development after label corrections** | **288 passed**, including all five failed cases | **59.47 / 61.639 s** |

Inventory failures caught tuple/list serialization, a wrongly merged identical
JSON component call and an incorrect test assumption that the existing scientific
`Prior orientation domain` segmented selector was navigation. Those were corrected
in the inventory/test code without changing the application or scientific selector.

Four Regression failures were stale expected labels (sidebar heading, two quality
heading scenarios, Pose option labels). The fifth was the existing two-record
Pose playback timing test: its 40-ms interval had already ended after approximately
45 ms before the `playing` assertion. It passed unchanged in the subsequent
affected-component Development run. This remains a timing-sensitive fixture;
no playback logic or behavioral assertion was altered to make it pass.

The [test resolution receipt](docs/evidence/ux-003/test-resolution.json) verifies
that all five failures were covered and passed subsequently, and that the combined
evidence covers **833 distinct passing cases**. **There is no claim of a green
single full Regression run.** The full profile was not repeated, honoring the
once-only instruction; the final Development run is not relabeled as Regression.

Compilation, `pip check`, offline lock validation, `git diff --check`, scoped
Workbench typing and new navigation-module typing passed. Full-source typing
retains **166 inherited diagnostics** with nonzero exit; none were removed or
silenced. No deep profiling or repeated scientific validation was performed.

## Integrity and scientific boundaries

Before/after SHA-256 verification matches for **6 originals, 7 historical analyses,
38 protected analytical files**, and all **24 original F4.1 files**. The existing
review validator verifies both protocol bundles and their links. A separate
before/after check also preserved all 35 tracked files in the two research draft
directories and F4.1R review documentation.

- Original protocol: `a938d726fc737c29afd4512ab466f1ff3e0258bd756e1f5fca840cd771f97dee`.
- Revised protocol: **`09f880f620eae4dc06f69f5e6049b008bea251f90284b0093266733e9f639de9`**.
- Revised version remains **0.2.0-draft**, not frozen or definitively approved.
- D06 remains PENDING_JUSTIFICATION; D11 PENDING_APPROVAL; D12/D13/D14
  NOT_AUTHORIZED; D15 draft preparation only. All real H1–H5 remain NOT_EVALUATED.

No original, historical result, analytical engine, scientific formula, protocol
document, resource profile, index or cache policy was changed. Valid local indexes
and prepared bounded windows were reused; no rebuild/preparation button was invoked.
No provider contact, sporting payload download, publication or F4.2 occurred.
Formatting is pure in-memory lookup; the app never reads inventory exports.

The owned validation server on 8507 was stopped (launcher 2852 / child 29512,
verified against its command line). The user's 8501 server was not stopped and its
health endpoint returned 200 afterward. The browser was left in the paused Workbench.

## Limitations, deviations and acceptance criteria

1. **Inherited Readiness handoff defect:** loading the historical Readiness result
   from Episode Intelligence reaches `readiness_ui.render_result`, which passes a
   serialized selection dictionary to `ManagedReadinessRuntime.prepare`;
   `episode_runtime.window_details` then accesses `selection.period` and raises
   `AttributeError`. These behavioral statements match the baseline and protected
   runtime hashes. Readiness result panels are NOT_VERIFIED for this route. A
   separate authorized functional fix is needed; new analysis was not used as a workaround.
2. **Seven section labels deliberately remain unprefixed in the UI:** F3.5A.9,
   F3.5A.6.1–4, F3.5B.5 and F3.5B.8. They are a toggle or rerun-aware implicit-ID
   expanders whose label participates in identity. Their stable inventory references
   are documentation-only. This is the explicit exception to complete visible
   section numbering required to preserve the existing widget-identity constraint.
3. **Narrow sidebar:** long labels can be ellipsized as before; the prefixes and
   accessible names help identification but do not remove that layout limitation.
4. **Not all controls were executed or visually inspected.** New-analysis,
   acquisition, reconstruction and blocked result routes remain NOT_VERIFIED.
   Export/download actions and some source-verified settings were inventoried
   without being exercised. No successful visual coverage is inferred from code/API.
5. **Regression limitation:** the one complete run was not green. All five failures
   passed in the final Development run after exact label updates; the short playback
   fixture remains timing-sensitive. The receipts preserve the original failures.
6. The generated inventory documents widgets/components, including dynamic
   templates, not a fixed count of framework-owned toolbar buttons or JSON nodes.
   Full verification of every dynamic rendering instance would require broader work.

## Files, Git and independent review

Application edits: `navigation_labels.py` plus label-only changes in `app_ui.py`,
`match_ui.py`, `quality_ui.py`, `tracking_ui.py`, `contextual_ui.py`, `pose_ui.py`,
`moment_picker.py`, `replay_ui.py`, `pose_explorer_ui.py`, `tactical_ui.py`,
`shape_ui.py`, `breakdown_ui.py`, `recovery_ui.py`, `readiness_ui.py`,
`intelligence_ui.py`, `workbench_ui.py` under `src/defensive_intelligence/`.

Validation: `scripts/build_ui_inventory.py`, `scripts/validate_navigation_agent.py`,
Development profile additions in `scripts/test_profile.py`, new
`tests/test_navigation_labels.py`, `tests/test_ui_inventory.py`, baseline fingerprint
fixture, and exact label expectation updates in `test_match_selection_app.py` /
`test_pose_explorer_app.py`. Documentation: the five inventory/reference exports,
this report, evidence, README, handoff and appended UX-only decisions.
`.gitignore` admits only the requested inventory CSV as an additional exception.

The working tree contains only this UX-003 increment against b360eb7 on `master`;
changes are local, unstaged and uncommitted for independent review. F4.1R, UX-002
and administrative commits/history remain intact. No remote was modified.

External evidence lives at `DATA/derived/ux-003-validation/2026-12-10/`:
before/after hashes, server snapshots/logs, each test attempt, protocol/check receipts,
test resolution, final Git status and a standalone binary-capable `UX-003.patch`
including new files. `DATA` is the existing external cache root. The final audit
records the patch checksum without introducing a self-referential repository hash.

**Stop here and await explicit user visual acceptance.** No further phase or
Readiness functional repair is initiated by this report.
