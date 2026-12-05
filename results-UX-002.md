# UX-002 — Human-readable Episode Catalogue Pin

Completed locally on 2026-12-05; **awaiting user acceptance**.

## Clarified scope

Inspection found that **Episode catalog pin** selects saved catalog versions, each
containing hundreds of episodes, rather than individual episodes. The user explicitly
chose: “Mantener como objetivo «Episode catalog pin»; definir etiquetas de catálogo,
no de episodio.” This clarification replaces the original episode-label format.
The separate **Select episode** control is unchanged.

## Presentation change

The existing `format_func` now displays a list position, the catalog's documented
type, and the same abbreviated identity/content references. Full original pins remain
the option values, in their original order, with the existing widget key and persistence.
`Official phases` comes only from the already-loaded manifest's
`configuration.unit = official phase source row`; missing/unrecognized metadata displays
`Unknown catalog type`. No extra file reads, downloads, indexing or scientific
calculations are introduced by formatting.

Actual examples from local match **1925299**, with eleven saved catalogs:

| Before | After |
|---|---|
| `07e615d750f9 · e7dd6fdf682f` | `Catalog 01 · Official phases · #07e615d750f9/e7dd6fdf682f` |
| `0fc1b011ae7d · ac48dc283729` | `Catalog 02 · Official phases · #0fc1b011ae7d/ac48dc283729` |
| `Unique compatible catalog or official phases` | `Automatic · unique catalog or official phases` |

A native help tooltip explains catalog numbers and automatic selection. There are
no new selectors, resource settings or scientific controls. Catalog numbers are list
positions, not episode IDs, timestamps, chronology or provenance identities.

## Modified files and independent review

- `src/defensive_intelligence/app_ui.py`: label lookup and native tooltip only;
  option values, ordering, keys, release behavior and navigation are unchanged.
- `src/defensive_intelligence/catalog_labels.py`: new pure presentation helper.
- `tests/test_catalog_labels.py`: 13 new offline cases, including real app-shell AppTest.
- `scripts/test_profile.py`: add the new test module to Development only, relative
  to the completed F4.1R working tree.
- `docs/evidence/ux-002/before.jpg`, `after.jpg`: cropped browser evidence.
- `results-UX-002.md`: this report.

The pre-UX working-tree baseline was captured separately from Git HEAD. An isolated
`ux-002-only.patch` and baseline hashes are stored in
`DATA/derived/ux-002-validation/2026-12-05/`. The patch includes the two modified
Python files and the new helper/tests; screenshots and this report are listed separately.
It excludes all preceding F4.1R changes. Git remains at
`a6a646ccaac5cb33fce65ae6740fcccf57e6767f`; no commit, push or remote change was made.

## Validation

| Check | Result |
|---|---|
| Focused UX-002 tests | **13 passed**, 2.44 s |
| Development | **243 passed**, pytest 23.61 s; profile wall 24.668 s |
| Closing Regression | **809 passed**, pytest 71.97 s; profile wall 73.303 s |
| Existing test inventory | All **796 original test IDs retained**; 13 added; none removed |
| Scoped typing, compilation, whitespace | Passed |
| Live visual check | Eleven saved catalog options on local match 1925299; selection and navigation away/back verified |
| Streamlit agent API | Temporary loopback instance: ready, correct options and selected catalog, no exceptions/new console warnings; stopped afterward |
| Scientific integrity | Six originals, seven historical analyses and 38 protected analytical files unchanged before/after |
| Working-tree preservation | Of 342 pre-UX files, only `app_ui.py` and `test_profile.py` changed; the other 340 are byte-identical |
| Protocol validator | Passed; original/revised protocol bundles and versioned documents preserved |

The tests cover readable labels, unknown/missing catalog metadata, display ordering,
full pin preservation, distinct content hashes, no formatting I/O, migration from old
labels without releasing session resources, intentional pin changes retaining their
existing behavior, shared selection/margins, and navigation. First/second-half fixtures
use overlapping clocks and retain their original episode IDs, anchors and margins.

Two initial sandboxed AppTest attempts stalled while Python created its local asyncio
socket pair, before the app executed. They were interrupted. A diagnostic stack isolated
that environment restriction; the unchanged tests passed outside the sandbox, with the
repository's offline network guards active. No application workaround was introduced.

Scientific protocol identity remains:

`09f880f620eae4dc06f69f5e6049b008bea251f90284b0093266733e9f639de9`

External test logs, JUnit files, API check, baseline/after integrity, test preservation,
protocol validation and independent patch are in the DATA directory above. Existing
localhost:8501 was not restarted. Its pin was restored to automatic after the visual
check; match 1925299 remains selected for inspection.

## Visual evidence and limitations

| Before | After |
|---|---|
| ![Original catalog pin labels](docs/evidence/ux-002/before.jpg) | ![Human-readable catalog pin labels](docs/evidence/ux-002/after.jpg) |

- Catalog-level options have no single episode period, start time or tactical category.
  Those fields and `MM:SS.s` formatting are deliberately not applied after the user's
  clarification; no first episode is chosen to represent a whole catalog.
- The narrow existing sidebar can truncate the hash suffix. The catalog number and
  type remain visible; the full original pin remains internal. No layout/CSS change
  was added. Positions can shift if the discovered catalog inventory later changes;
  the actual pins remain the stable identifiers.
- Matching catalog type does not establish equivalent content, newer data, scientific
  quality or eligibility. No automatic preferred catalog is introduced.
- No scientific analysis, playback benchmark, new payload QC or dependency installation
  was performed. No data was downloaded, originals/history rewritten, protocol frozen,
  F4.2 started or repository published.

UX-002 stops here for user acceptance.

## Administrative status update — 2026-12-05

The user has now explicitly **APPROVED visual acceptance of UX-002**. The preceding
report records the implementation-time state; its tests, evidence and limitations
are unchanged. UX-002 was independently consolidated in local commit
`e12fd6b91c068d62982888a4e54180728a462132`, after F4.1R commit
`a0f19bb5301464a612fb0c9ed8afc63e2ffb2b0b`. No scientific protocol approval or freeze
follows from UX acceptance. See the [administrative closure](results-administrative-closure.md).
