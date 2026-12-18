# RC-002 · Independent reproducibility validation

December 17, 2026 · Windows · Source `81f0d54e4fd6f278915d250e34efa6decf99b1c2`

**READY FOR SUBMISSION WITH DOCUMENTED LIMITATIONS**

The four video scenes were reproduced from six verified SkillCorner originals without using historical analyses, indexes or a saved episode catalog. One calculation per engine produced the same analytical values, four analysis IDs and two candidate IDs as the [RC-001 reference](results-RC-001.md#reference-configuration). This closes the independent calculation gap identified in RC-001. Acquisition from current remote services remains unverified.

[Exact procedure and comparison evidence](docs/reproducibility-verification.md) · [Readiness checklist](docs/submission-readiness-checklist.md) · [README](README.md)

## What was verified

| Question | Result | Evidence |
|---|---|---|
| Can a clean checkout run the app? | Verified on Windows in RC-001 | Clean Git export, Python 3.14.3, local package supply, 36 matching pins, working launcher and HTTP 200. RC-002 reused this environment. |
| Can the original inputs regenerate this episode? | Verified offline | New external data directory, fresh sample check, two new indexes, official phases and four fresh calculations. |
| Can Workbench load only the new results? | Verified | Streamlit 1.67.0, one isolated loopback session, 25 ready responses and four compatible evidence rows. |
| Can a new evaluator acquire the exact inputs today? | Unverified | Existing official input bytes and genuine provenance were checked locally. No calls to data services or live acquisition tests. |

### Isolation and source controls

The new `DI_DATA_DIR` began with zero entries. Before processing it contained 727,629,746 bytes in six originals, a coherent `metadata/catalog.json` snapshot and 234 existing provenance records. There were 241 files, no derived directory, no SQLite databases and no previous quality reports. All six SHA-256 values matched RC-001. Source commits were `4340d274572876239c154c90bc507a9b3250a656` for GitHub and `a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a` for the Hub. Original files and receipts were copied byte for byte. The app wrote its own new sample output only in the isolated tree.

Preparation and calculation ran with network connections disabled and an audit guard against the historical data tree. Separate processes handled baseline integrity and subsequent comparison. The Workbench used the new root, denied access to the historical tree and connected locally on port 8768. The user’s Streamlit instance was untouched. No datasets, temporary scripts, analysis files or caches were added to the repository.

The sample gate passed at 309 frames and 143,637 joint observations with the SCI-008 warning. XY indexed 61,301 records. Full Pose indexed 153,252 records and 44,680,735 joint entries. The default official-phase fallback produced a different catalog context from the historical pin. The selected episode was `1925299:p1:phase4:row5` for Brisbane Roar vs. Perth Glory on December 21, 2024, defending team 1802, outfield, full Pose. No other episode was analyzed.

### Pose cache incident

The first full Pose build stopped after 9.13 s with a JSON delimiter error at column 22,867. It published neither a manifest nor a usable database. The ZIP hash passed again. A read-only diagnostic parsed the first 14,000 records successfully. The failed log did not identify a record ordinal. Only the failed cache build was retried, using the same source, reader and settings. No records were skipped or edited. The completed stream passed CRC, size and record checks. Its decompressed SHA-256 matched the prior verified member. Both new database checksums passed. The operational failure’s cause remains unresolved. A repeat failure requires investigation before using a cache.

## Independent assessments

**A. Descriptive and numerical reproducibility passed.** Complete JSON comparison found 1,728,067 equal scalar pairs, including 380,026 floats and 114,315 nulls. The deterministic, same-platform comparison used zero tolerance, exact binary float values and preserved types and list order. The only differences were 229 operational measurements and seven provenance paths. These include the historical full Pose report reference, which is null here because the check required sample validation only. The historical quality summaries were not regenerated. The [field comparison](docs/reproducibility-verification.md#comparison-evidence) covers both candidates, all populations, missing values, warnings and censoring.

**B. Computational reproducibility passed.** Python function-entry monitoring counted one `analyze` call per engine. Each reported no reuse. Breakdown first calculated Shape, then used that bundle. Recovery verified the newly written parents and used both newly detected candidates in order. Readiness used the same selection and full Pose with an independent XY 281 anchor at 27.100 s. The resolver rechecked sources, dependencies, implementations, identity digests and file checksums. The official start had no exact Pose observation. No interpolation was applied.

**C. Digital identity reproducibility passed through the typed contracts.** The four IDs started with `2cb038be6be5`, `e98a877b01ae`, `f44726194d69` and `aaf8d81d94c1` in pipeline order. A was `dbc-4aa6770cf81071d0` and B was `dbc-a27234ef0646f746`. Both also matched the ID formula using the regenerated Breakdown key and detected boundaries. Integer episode margins, ordered thresholds, the exact 16 players and the floating-point Readiness settings were preserved. Catalog provenance and run timings changed whole-file hashes. The [identity and content checks](docs/reproducibility-verification.md#check-identities-and-content-independently) distinguish these from analysis IDs. UI-only recalculation still serializes margins differently.

## Video verification

| Scene | Automated observation using regenerated evidence |
|---|---|
| S01 · Foundation | Match 1925299, six local assets, pinned revision and Unverified eligibility. |
| S06 · Orientation | 204 XY and 510 Pose records in [25.100, 45.500) s. Candidate A’s representative peak at 28.600 s had exact XY 296 and Pose 740 associations. The orientation layer was present. |
| S07 · Pose | Central third applied. At Pose 740 Walid Shour (287934) had 29/29 joints and a 29-point 3D trace. M. Freke (50999) was extrapolated with 0/29 joints, an absence message and zero traces. |
| S08 · Closing | Tactical View retained the shared episode, candidate, clock, exact references and all four compatible results. |

A’s onset remained uncertain. Its combined return lasted 0.1 s against the required 0.5 s. B’s recovery window was censored at 45.5 s. Readiness contained 2,000 player observations across 125 frames, including 1,280 observations without joints. No numerical scene discrepancy occurred. Two presentation issues persisted. The context label reported no saved catalog, and the preliminary listing warned of a context change. The active phase and verified results remained correct.

## Resource use

Eco, one scientific worker, sequential stages and one numerical thread per library. Preflight showed approximately 2.44 GB available RAM and 20.15 GB free disk. The lowest available RAM sampled by the build guard was 2.17 GB. The guard checked for process peak above 1 GiB, available RAM below 512 MiB or disk below 1 GiB. No resource stop occurred.

| Measured stage | Wall seconds | Peak process working set |
|---|---:|---:|
| Copy and baseline integrity | 3.18 | 26.5 MiB |
| Sample and XY preparation | 14.74 | 182.8 MiB |
| Successful full Pose process | 209.34 | 38.2 MiB |
| Official catalog, four engines and resolver | 13.15 | 566.5 MiB |
| Full JSON comparison | 3.76 | 298.5 MiB |
| Workbench and local test client | 22.03 | 328.8 MiB |

The successful preparation and calculation stages including copying totaled about 240.4 s. The failed attempt and diagnostic added about 17.1 s of measured work. Elapsed time from sample start through final resolver checks was about 6 min 44 s including diagnosis and coordination. Peak values are process lifetime readings at the indicated checkpoints. The failed attempt ended before a separate final peak reading. The highest observed peak was 566.5 MiB. The data directory occupied 1,522,065,733 bytes, including 793,879,060 derived bytes. The XY and Pose databases accounted for 9,404,416 and 700,686,336 bytes respectively. The reused RC-001 environment is excluded.

## Release conditions and remaining limitations

**Mandatory for reproduction.** The [competition requirements](https://pysport.org/analytics-cup/editions/analytics-cup2) call for reproducible analysis with open software. The verified path starts with official originals, matching immutable references and legitimate receipts. It reconstructs the displayed findings using the existing Python contracts, without any previous analytical output. An evaluator can read the typed JSON and use the documented calls without manually selecting each parameter. No additional command is essential for this path.

**External access.** The clone excludes sporting data. The app can request fresh receipts through the acquisition workflow, but GitHub `master` and Hub `main` can move. A bare set of six files is insufficient. The interface lacks a historical revision override. If an evaluator cannot obtain matching revisions and provenance, that blocks reproduction. Stop on a mismatch. No claim is made that current services still supply this snapshot. Verifying live access would require separate authorization.

**Mandatory at submission.** The public release must contain the reviewed source, license, README, RC-001 configuration and linked RC-002 documentation while excluding sporting data. The entrant must meet the eligibility, authorship and video requirements. This local review verified the scenes through automation. Public visibility, entrant registration, narration, recording length and final video contents were outside the review. No remote release was made.

**Optional improvements.** A convenience command for the typed settings, a historical revision selector and clearer Workbench labels could reduce evaluator effort. No product changes were made. Linux and macOS execution remain unverified.

## Integrity and scientific boundaries

The before/after comparison matched hashes, sizes and modification times for 347 distinct files. These include the six originals, snapshot and receipts, seven historical analyses and their manifests, 38 protected source files and protocol materials. The 24 original F4.1 baseline hashes matched. Both [protocol validation](scripts/validate_research_protocol.py) and [review validation](scripts/validate_protocol_review.py) passed before and after. The five Python examples compiled. Input, configuration and result checks were exercised separately without another calculation. No core code changed and the full regression suite was skipped.

Seven targeted offline checks passed for execution counts and identities, exact comparison totals, integrity, document links, README limits, scope and UI evidence. The US English README has 964 whitespace-delimited words, one table and no figures. The working tree retains the prior RC-001 report. RC-002 changed only the README and checklist and added this report and the reproduction guide.

Eligibility remains **Unverified**. [SCI-008](docs/scientific-issues.md) remains open with declared phase 406 and observed phase 397. [Protocol 0.2.0-draft](research/0.2.0-draft/approval-request.json) remains unapproved and unfrozen. D06 and D11 remain pending. D12–D14 remain unauthorized. All five formal hypotheses remain `NOT_EVALUATED`. Reproduction establishes no tactical effectiveness. Orientation cannot establish gaze, attention, intent or decision quality. Missing joints cannot establish poor performance.

The work stopped at RC-002. No protocol amendments, further development, commits, pushes or publication occurred.
