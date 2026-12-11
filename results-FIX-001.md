# FIX-001 — Historical Readiness Handoff

2026-12-10. Implemented and validated locally; awaiting explicit user acceptance.
Includes the user's two additional F3 display-cleanup instructions. No scientific
protocol freeze, F4.2, publication or new real-data analysis.

## Result and confirmed cause

F3.5A → **Open Defensive Readiness** now opens the existing historical result,
all six Readiness panels, and the return route without the `dict/period` exception.
`ManagedReadinessRuntime.prepare` already called `parse_selection`, but passed the
original serialized dictionary to `window_details` and parent preparation. The
indexed window subsequently accessed `selection.period` as an attribute.

The unprotected adapter now passes the canonical `EpisodeSelection` to both
existing preparation calls. It validates the indexed descriptors and existing
5000-observation limit before replacing the prior window cache. No alternate
selection schema or protected analytical implementation was introduced.

The UI rejects malformed or incompatible integrated selections explicitly and
displays indexed-preparation errors. It does not repair original anchors, rewrite
the historical result, or run Readiness automatically to bypass an error.

## Requested label cleanup

| Before | After |
|---|---|
| F3 · 3 · Defensive Intelligence | F3 · Defensive Intelligence |
| F3.1 · Defensive Shape — F3.1 | F3.1 · Defensive Shape |
| F3.2 · Defensive Breakdown — F3.2 | F3.2 · Defensive Breakdown |
| F3.3 · Defensive Recovery — F3.3 | F3.3 · Defensive Recovery |
| F3.4 · Defensive Readiness — F3.4 | F3.4 · Defensive Readiness |
| F3.5A · Defensive Episode Intelligence — F3.5A | F3.5A · Defensive Episode Intelligence |
| F3.5B · Tactical Workbench — F3.5B | F3.5B · Tactical Workbench |

Only the display map changes. Raw options, ordering, widget keys, selected values,
callbacks and the seven identity-sensitive documentation-only labels are preserved.
Other navigation families retain their existing labels.

![Corrected F3 navigation](docs/evidence/fix-001/f3-navigation.jpg)

## Real local validation

Match **1925299**, catalog pin `84b3ca20f03d…:b6f0bd038468…`, phase 4, period 1,
original XY `[281,435)`, original clocks `00:27.1–00:42.5`, margins **2/3 seconds**.
Readiness identity:

`aaf8d81d94c1ba7493d91be2edb018f03654a3357e723a9065dc55bfac36691b`

Loaded the compatible Shape `2cb038be6be5…`, Breakdown `e98a877b01ae…`, Recovery
`f44726194d69…` and Readiness family through the actual F3.5A controls. The local
agent API and an independent browser session both passed the historical handoff,
Orientation map, Individual Body Pose, Timeline, Player comparison, Quality and
sensitivity, Exports, and **Back to Defensive Episode Intelligence**.

The returned selectors preserve all four identities, match and catalog pin. The
rendered Readiness envelope was compared with the existing historical file:
selection, configuration, provenance, result identity, XY anchor domain and
separate Pose domain match exactly. No export preparation or analysis was submitted.
The authorized indexed selection contains 510 original Pose observations; the
historical analytical window remains 125 frames / 2000 player observations.

Representative skeleton: **Walid Shour, 287934**, original Pose **653**, **00:25.12**,
29/29 joints, within the authorized before margin. No transfer to Body Pose Explorer.

![Existing individual posture](docs/evidence/fix-001/readiness-individual.jpg)

The first API handoff took **8.501 s**; subsequent panel requests took
**0.705–1.435 s**, and return **0.845 s**. These are local observations, not a
performance guarantee or a new scientific benchmark.

Evidence and exact steps:

- [Manual route](docs/ui-manual-validation-reference.md#fix-001--exact-historical-readiness-route-2026-12-10)
- [Browser observations](docs/evidence/fix-001/ui-observations.json)
- [Functional identity checks](docs/evidence/fix-001/functional-validation.json)
- [Return selection](docs/evidence/fix-001/return-selection.txt)
- [Orientation](docs/evidence/fix-001/readiness-orientation.jpg), [timeline](docs/evidence/fix-001/readiness-timeline.jpg), [comparison](docs/evidence/fix-001/readiness-comparison.jpg), [quality](docs/evidence/fix-001/readiness-quality.jpg), [export controls](docs/evidence/fix-001/readiness-exports.jpg)

## Tests and checks

| Check | Result |
|---|---|
| Focused handoff, labels and Pose UI | 41 passed, 10.61 s |
| Development profile, affected components | 346 passed, 49.51 s pytest / 50.94 s runner |
| Inventory after browser evidence | 6 passed, 6.60 s |
| **One complete closing Regression** | **853 passed**, 77.71 s pytest / 79.04 s runner |
| Existing test identities | All **833** retained; **20** added |
| Compile, dependency check, offline lock check, diff whitespace, Workbench typing | Passed |
| Full-source typing | Same **166 inherited diagnostics**, matched by file/code/message; unresolved |

Counts overlap; they are not combined to claim Regression success. The single
complete Regression is green. [Test identity receipt](docs/evidence/fix-001/test-resolution.json).

Thirteen new handoff cases cover serialized/canonical selection, invalid and
incompatible rejection, cache preservation after rejection, original anchors and
margins, six panels, return, controlled UI errors and no automatic analysis/full
scan. Seven cases cover exact F3 labels and preserved raw options.

The two-record Pose test could naturally finish its 40 ms sequence before its
`playing` assertion. It now holds only `pose_explorer_ui`'s clock steady during
play/navigation. Original assertions remain; no sleeps or production playback
changes. Two initial sandbox attempts were stopped after diagnosing a blocked
Windows asyncio local socket; successful AppTest runs used the approved local
execution context. No application workaround was introduced for that environment.

The original UX-003 behavioral fingerprint fixture is unchanged. A separate
FIX-001 fixture records the exact authorized `readiness_ui` before/after digest;
the existing test continues checking every other UI behavioral node unchanged.

## Integrity and independent review

Before/after SHA-256 checks passed for **6 originals, 7 historical analyses and
38 protected analytical files**. The **24 original F4.1 files** and original/revised
protocol bundles remain unchanged. Scientific identity remains:

`09f880f620eae4dc06f69f5e6049b008bea251f90284b0093266733e9f639de9`

No dependency change, new data, valid-index rebuild, scientific rerun, original
modification, protocol approval/freeze, provider contact or publication occurred.
Validation caches and detailed logs remain external under
`DATA/derived/fix-001-validation/2026-12-10/`. Application paths remain portable.
The owned server on 8507 and its temporary browser tab were closed; the user's
server on 8501 was not stopped.

The user-staged UX-003 index and HEAD `b360eb7` are preserved. FIX-001 consists of
the unstaged diff plus the new files below; no commit or staging was performed.
The external `final-audit.json` records changed-file hashes and index preservation;
`fix-001-review.zip` contains the tracked patch and new files for separate review.

Modified source and validation files:

- `src/defensive_intelligence/{managed_runtime,readiness_ui,navigation_labels}.py`
- `tests/test_navigation_labels.py`, `tests/test_pose_explorer_app.py`, `tests/test_ui_inventory.py`
- New `tests/test_readiness_handoff.py`, `tests/fixtures/fix001-ui-delta.json`
- `scripts/test_profile.py`, `scripts/build_ui_inventory.py`
- `docs/ui-navigation-inventory.{md,json,csv}`, `docs/ui-manual-validation-reference.md`, `docs/ui-automation-reference.md`
- `README.md`, `CODEX_TASK.md`, `docs/decisions.md`, this report and `docs/evidence/fix-001/`

The inventory retains **115 navigation references / 683 controls**. New UI status
claims are restricted to actually observed controls. Historical UX-003 evidence
and its earlier failed Regression remain intact.

## Limitations and acceptance

The historical anchor still reports `NO_EXACT_POSE_OBSERVATION`; original frame
grids are not interpolated. M. Freke's initial observation has no original joints
and correctly shows an unavailable notice. Historical quality warnings and all
scientific/eligibility questions remain open. Tall plots and wide tables require
scrolling in the existing narrow viewport. Export generation and new analytical
controls were not exercised on real data. The inherited 166 typing diagnostics
remain outside scope. Technical validation is complete; explicit user acceptance
is pending.
