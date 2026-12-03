# TECH-006 — measured static typing audit

`ty 0.0.114`, installed Python 3.14.3 and locked dependencies; `ty check src
--output-format concise` returned **168 diagnostics in 17 files**, equal to the
reported F3.5B count. This is an observed count, not an assumed baseline. The six
F3.5B Workbench modules passed their separate scoped check. No engine, suppression,
dependency, exclusion or blanket `Any` was changed to make these findings disappear.

| Diagnostic | Count |
|---|---:|
| not-subscriptable | 53 |
| invalid-argument-type | 42 |
| missing-union-attribute | 36 |
| unsupported-operator | 18 |
| missing-attribute | 8 |
| no-matching-overload | 5 |
| not-iterable | 3 |
| invalid-explicit-return | 2 |
| invalid-assignment | 1 |

| Module | Count |
|---|---:|
| contextual_sync | 87 |
| contextual_quality | 12 |
| contextual_ui | 10 |
| tracking_download | 10 |
| tracking_quality | 9 |
| pose_download | 8 |
| tracking_inputs | 6 |
| pose_quality | 4 |
| pose_ui | 4 |
| tracking_ui | 4 |
| contextual_pipeline | 3 |
| pose_sync | 3 |
| replay_engine | 3 |
| quality | 2 |
| match_ui | 1 |
| pose_pipeline | 1 |
| quality_ui | 1 |

External `typing.json` retains every original file/line/column/code/message and
a triage record: probable cause, runtime/contract/missing/numeric risks, dependency
compatibility, possible false positive, historical source-hash impact and priority.
The classification is conservative message-based triage, **not 168 independently
proved functional bugs or confirmed false positives**. Source inspection checked
representative sites in contextual synchronization, source resolution/download,
pipeline inputs and replay; the complete regression suite passed. Neither fact
proves every malformed-input path is safe.

`contextual_sync` mixes nullable values, dictionaries and tuples with inferred
container types. Existing guards sometimes narrow values at runtime beyond what
the inferred dictionary type expresses. Conversely, optional `local_path` return
values used as Paths and nullable coordinates passed into arithmetic merit
functional boundary review. Do not blindly cast all warnings away or substitute
zeros for missing values. Numeric risk means a review priority, not evidence of
changed historical numeric results.

## Independent future correction groups

1. **P1 nullable boundaries:** validate and narrow source paths, identifiers,
   timestamps, coordinates and finite numeric values before use; add malformed-
   input/absence cases at producer-consumer boundaries. Preserve missingness and
   error semantics. Separate functional changes from annotation-only changes.
2. **P1/P2 contextual structures:** explicit typed records for phase/event indexes,
   queries and heterogeneous summaries. Avoid inferred broad unions while keeping
   the same sorting, half-open joins, periods and denominator logic. Verify all
   existing contextual tests and independent synchronization checks.
3. **P2 dependency adapters:** inspect actual pandas/Plotly/Streamlit signatures
   and stubs; pin a reproducible check environment. A dependency false positive
   requires a minimal reproducer, not a blanket ignore.
4. **P2 UI/serialization boundaries:** typed projections and optional result
   states; test rendering of missing/incompatible evidence and export contracts.

Three current diagnostics affect `replay_engine.py` lines 97 (two) and 141, a
protected implementation-hashed file. Even annotation edits there change historical
hash compatibility. Other modules may belong to earlier quality identities: the
38-file protected set is not an exhaustive promise that other source edits have no
provenance effect. Any future group must inventory its actual hash dependencies,
version/migrate deliberately, preserve old artifacts, and retain exact scientific
equivalence evidence. TECH-006 remains OPEN; no mass correction in F3.6A.
