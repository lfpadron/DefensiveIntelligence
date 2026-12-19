# RC-003 · Evaluator walkthrough verification

December 18, 2026 (local) · Windows · Reviewed checkout `41b5f97e0ce0bb3cced0886ad5ab581beeddfeab`

**READY FOR SUBMISSION WITH DOCUMENTED LIMITATIONS**

The [English evaluator guide](docs/evaluator/Defensive_Intelligence_Reproduction_Guide_V02_EN.xlsx) retains both worksheets and all 33 original step IDs in order. V02 corrects navigation, preparation, verification and session assumptions. The audit found **15 PASS and 18 CORRECTED**, with no confirmed functional discrepancy or unresolved instruction. The evaluator starts with 33 Pending entries and blank Notes. The [README](README.md) keeps the video sequence S01, S06, S07 and S08. Only the evaluator walkthrough uses S02 to share the episode before S06 and S07.

## Evidence and scope

- **Current UI** refers to the [UX-005 navigation inventory](docs/ui-navigation-inventory.json), the [manual R0 and R2 reference](docs/ui-manual-validation-reference.md), [automation reference](docs/ui-automation-reference.md) and [implementation](src/defensive_intelligence). Module names in the matrix refer to files in that source directory. Existing documentation was checked against the code and actual widget labels.
- **Local** means a separate, offline Streamlit AppTest session on the current checkout using Eco and the existing external cache. No preselected episode or stored session state was injected. Only the match and visible widgets were operated. External connections and cache file writes were guarded. One pass checked replay and Workbench, another checked preparation controls, and a third checked exact CSV counts, playback, traces and return. AppTest can verify server state and Plotly specifications. Browser rendering speed, camera gestures and a human viewing experience remain outside this test.
- **UX** refers to [UX-005 acceptance evidence](results-UX-005.md), [interactive download rules](docs/data-integrity.md#interactive-downloads) and [acquisition tests](tests/test_acquisition.py). The owner confirmed a clean installation and interactive acquisition on a separate Windows machine. UX-005 used synthetic responses and a browser dismissal test. RC-003 ran 15 focused offline tests. **NOT VERIFIED in RC-003** are current provider availability, fresh live transfers, the exact revisions obtained on the owner's machine and a new installation on any OS.
- **Historical** refers to the [RC-001 configuration](results-RC-001.md#reference-configuration), verified original files, saved sample report, three existing index databases, pinned catalog and four analysis manifests and payloads. **Independent** refers to [RC-002](results-RC-002.md) and its [exact procedure](docs/reproducibility-verification.md). Existing evidence establishes the reference computations. Fresh index builds, quality analysis and analytical execution were excluded in RC-003. No current end-to-end manual recalculation is claimed.

## Verification matrix

Verdicts assess each V01 instruction against the available evidence. PASS allows editorial clarification. CORRECTED identifies a substantive guide change included in V02. FAIL denotes a confirmed functional discrepancy, BLOCKED a missing prerequisite and NOT VERIFIED insufficient evidence. Mandatory rows are checkpoints even when their underlying artifacts already exist. Conditional rows may be marked N/A only under the stated conditions. A missing prerequisite still blocks dependent steps.

| Step ID | Status | Required | Source or evidence | Finding or V02 correction | Limit or skip condition |
|---|---|---|---|---|---|
| S01.1 | CORRECTED | Mandatory | Local, app_ui.py, match_ui.py, run.bat | Check SB.1 first. Recover an absent catalog before Select match. The label uses Brisbane FC. SB.2 summarizes selection and SB.3 appears after it. | No catalog prevents selection. Owner confirmed Windows separately. |
| S01.2 | CORRECTED | Mandatory | Local, quality_ui.py, catalog.py | Refresh belongs in SB.1. F1.C.1 shows GitHub metadata. Check the separate Hub revision at Pose preparation. | Never refresh a verified snapshot. Stop on mismatch. Unverified is expected. |
| S01.3 | PASS | Conditional | UX AC01–08 and AC17, local selector, acquisition_ui.py | Download Match metadata, Cancel, reopen and Confirm. Cancellation retains the choice and each confirmation covers one file. | Skip verified metadata. Native dismissal evidence is from UX. |
| S01.4 | CORRECTED | Conditional | Local full CSV count, catalog.py, quality_ui.py | Select Phases of play and Download Phases of play. Only a complete count or the full catalog establishes 483. | Skip verified phases. A preview cannot establish the count. |
| S01.5 | CORRECTED | Conditional | Local selector, UX AC01 and AC17, catalog.py | The exact option and download suffix are Body Pose (sample). Keep the phase 406 filename. | Skip the verified sample download. Its existence does not approve full Pose. |
| S01.6 | PASS | Conditional | UX AC03, AC06 and AC17, tracking_ui.py, historical LFS source | Prepare XY download resolves metadata. Check 97,091,519 bytes and SHA-256 before Download XY and Confirm. | Skip verified XY. A pointer alone is insufficient. |
| S01.7 | PASS | Conditional | Local full CSV count, UX AC09 and AC15, contextual_ui.py | Download contextual events CSV is correct. A complete read confirmed 5,222 Dynamic events. | Skip verified events. Counting is optional and distinct from acquisition. |
| S01.8 | CORRECTED | Conditional | Local settings, pose_ui.py, acquisition.py, saved stage A, UX AC12–13 | Require the four match inputs plus sample. In this session run the sample with 5 s, 10/20/40 cm and 0.2 m. Check approval in F1.4.1. | Only before a new full transfer. A saved report or changed inputs confer no approval. SCI-008 stays open. |
| S01.9 | PASS | Conditional | UX AC12–14 and AC17, acquisition_ui.py, pose_download.py, historical ZIP | Prepare Body Pose download, verify both revisions and ZIP hash, Download Body Pose, then Confirm. Keep the archive compressed. | Skip a verified ZIP. No live transfer in RC-003. |
| S01.10 | CORRECTED | Mandatory | Local six-row table, quality_ui.py, provenance.py, verified_source | F1.1 is a separate Quality view. Inspect File provenance per input and compare hashes beyond the availability marks. | Legacy metadata and phases can use genuine catalog references. Missing immutable evidence blocks the reference run. |
| S02.1 | CORRECTED | Mandatory | replay_ui.py, historical index manifests, independent procedure | Choose reuse, interactive preparation or independent regeneration before a build. Open local replay only for needed interactive XY preparation. | Failed independent checks must stop. Manual replay cannot certify that run. |
| S02.2 | CORRECTED | Mandatory | Local, catalog_labels.py, app_ui.py, tactical_ui.py | Set Episode catalog pin before opening the catalog. Pin changes can release references. Use the historical pair or Automatic with no saved catalog. | Reopen after a change. An ordinal cannot identify the catalog. |
| S02.3 | PASS | Mandatory | Local, episode_filters.py, tactical_ui.py | Defensive transitions (2), Chronology, descending off, 25 rows and page 1 returned phases 4 and 50 out of 483. | Reset advanced filters only if needed. |
| S02.4 | CORRECTED | Mandatory | Local, tactical_ui.py, guided_ui.py | Select episode belongs to F2.3.2. The F2.3.3 margin controls initially show 5/5. Set 2/3 and verify the local phase 4 ID. | Edits alone do not publish the episode. |
| S02.5 | CORRECTED | Mandatory | Local playback, replay_ui.py, episode_ui.py | Open in Match Replay publishes the selection. F2.1 uses a single Play / Pause toggle. Confirmed 204 original XY observations. | Preserve missing ball observations. No browser frame rate verified. |
| S02.6 | PASS | Mandatory | Local, tactical_ui.py, guided_ui.py | Back to episode catalog retained phase 4 and 2/3. Check the shared-context message. | Reestablish R0 if the selections differ. |
| S06.P1 | CORRECTED | Conditional | Local controls, pose_explorer_ui.py, historical cache, independent build | Select full and wait for cache completion before Open prepared Body Pose. Apply the skip rule to individual components and parameter rows. | Skip a complete compatible cache. Reject partial builds. RC-002 recorded an initial parse failure and a successful unchanged retry. |
| S06.P2 | CORRECTED | Conditional | Local controls, shape_ui.py, breakdown_runtime.py, independent Shape | Use Phase defending team. P3 obtains Shape through its runtime. Separate calculation is only for a missing Shape result when P3 will not run. | Skip an existing compatible result or preparation already covered by P3. Recheck parent identity. |
| S06.P3a | CORRECTED | Conditional | Local 16 displayed options, breakdown_ui.py, breakdown_contracts.py, RC-001 | Detection indicators displays human-readable labels. Clear Convex hull area and select all 16 in menu order, beginning with Defensive width. | Only with P3. The single default would change the analysis. |
| S06.P3 | CORRECTED | Conditional | Local form, analytical manifest, breakdown_ui.py, defensive_contracts.py | Use Outfield and Fixed before episode. Check the 1 s reference, −1/0 offsets, minimum 2, coverage 0.8, Relative 20%, ANY, 0.5 s and zero separation. Locate the parent ID via F3.2.4. | Skip compatible Breakdown. A has uncertain onset. Two candidates do not establish errors. |
| S06.P4 | CORRECTED | Conditional | Local parent load, recovery_ui.py, recovery_runtime.py, independent Recovery | Added conditional XY opening and Originating F3.2 analysis. The default selects only the first candidate. Add the second, leave indicators empty and preserve peak_index, 5 s, relative 0.1, symmetric, ALL and 0.5 s. | Skip compatible Recovery. A returned for 0.1 s at 31.3 s without confirmation. B was censored at 45.5 s. |
| S06.P5a | CORRECTED | Conditional | Local form, readiness_ui.py, independent configuration | Open full inputs before settings. Use Temporal anchor = Official phase start, Fixed analyzed team = Brisbane Roar FC, and exclude 50950 and 560898 from 18. | Only with P5. No exact Pose observation at the XY start. |
| S06.P5 | CORRECTED | Conditional | Local defaults, readiness_contracts.py, readiness_ui.py, historical and independent Readiness | Use 16 players and the 2.0/3.0 s anchor window. The perturbation patterns and 15 cm review are contract defaults. The result covers 125 frames and 2,000 player records. | Skip compatible Readiness. Preserve the official anchor and missing observations. |
| S06.1 | PASS | Mandatory | Local, tactical_ui.py, workbench_navigation.py | Open Tactical Workbench directly from the official summary with phase 4 and 2/3 s. R2 needs no intermediate view. | The XY catalog alone cannot certify Pose availability. |
| S06.2 | PASS | Mandatory | Local SB.4 and indexed rows, workbench_ui.py, evidence_ui.py | Open existing Pose window with full, verify team 1802 and outfield, then List existing Workbench results. Verified 510 Pose rows. | The list is preliminary. The count comes from indexed records. |
| S06.3 | PASS | Mandatory | Local load, intelligence_resolver.py, four manifests | Load chosen Workbench evidence returned four Compatible result available decisions. Compare full IDs and dependencies. | Refresh a stale inventory. Stop if any verified result fails. |
| S06.4 | CORRECTED | Mandatory | Local options, guided_ui.py, workbench_ui.py | A is shorthand. Select the 1H interval 00:27.1–00:29.0 and its actual ID. Choose Representative peak among three entries at 28.6 s, then Go to selected key moment. | The two Indicator peak entries are distinct. Block comparison without both exact associations. |
| S06.5 | PASS | Mandatory | Local playback, workbench_ui.py | At 1.0 speed Play advanced the clock, Pause held it and Go to selected key moment restored 28.600 s. | No claim about browser cadence or subsequent exact associations. |
| S06.6 | PASS | Mandatory | Local orientation legend and layers, workbench_ui.py, RC-002 | Orientation View retained the peak and shoulder, hip, axis and front in Visual layers. | Orientation cannot establish gaze, attention or intent. |
| S07.1 | PASS | Mandatory | Local region state, workbench_ui.py, RC-002 | Apply region preset with Central third and enable Zoom to selected region. Verified the source bounds without moving the clock. | Zoom changes display only. |
| S07.2 | PASS | Mandatory | Local player message and Plotly traces, workbench_ui.py | Return to full pitch, Individual Analysis, Walid Shour · 287934, Oblique. Verified detected 29/29 and 3D traces. | Use the single-frame view. Gesture behavior was outside AppTest. |
| S07.3 | PASS | Mandatory | Local player message and zero traces, F3.5B.7, RC-002 | M. Freke · 50999 was extrapolated with 0/29 joints and no skeleton traces at the same instant. | Missing joints carry no performance inference. |
| S07.4 | PASS | Mandatory | Local return, workbench_ui.py, RC-002 closing | Reselecting Shour restored 29/29. Tactical View retained the shared episode, candidate and exact peak. | Keep R2 active. The video closing is S08. |

## Reference checks and independent reproduction

**Local observation.** The selector displayed `2024-12-21 · Brisbane FC vs Perth Glory [1925299]` for Brisbane Roar vs. Perth Glory on December 21, 2024. The official catalog contained 483 phases. The two defensive transitions were phases 4 and 50. The selected row was `1925299:p1:phase4:row5`, P1, `defending_transition`, [27.100, 42.500) s, XY [281, 435). Margins of 2 and 3 s yielded [25.100, 45.500) s and exactly 204 XY and 510 full Pose records. The team was Brisbane Roar FC (1802), population `outfield`. These counts came from complete CSV reads and indexed episode windows.

The first candidate's representative peak was 28.600 s. XY 296 and Pose 740 were both exact at that instant. The Regional Pose View preset Central third gave X [−17.5, 17.5] m and Y [−34, 34] m. With motion sequence off, frame 740 showed Walid Shour (287934) detected with 29/29 joints and M. Freke (50999) extrapolated with 0/29. The missing skeleton remained absent. Switching back retained the peak.

**Clean start.** UX-005 supersedes the older acquisition-list instructions in RC-001. No acquisition variables are required. Configured lists still apply, including empty lists. The four local match files plus the official sample must precede this session's sample approval for a new full transfer. The existing checksum-verified sample report showed WARNING, approval, 309 exact frames and 143,637 joint observations. Opening the report cannot authorize a transfer. Confirm each file separately and keep all genuine references outside the checkout. Current provider branches can move. There is no historical revision selector.

**Independent route.** The last three rows of General instructions point to the [isolated workspace and five Python blocks](docs/reproducibility-verification.md#prepare-an-isolated-workspace). Use UX-005 for acquisition, then the documented `81f0d54` source and RC documents for the independent check. Only acquisition, catalog and related UI source files changed between that revision and the reviewed checkout under `src/`. The Windows launcher also changed. RC-003 checked the block order, imports and configuration references and compiled the five blocks without executing their builds or calculations.

Set the documented external root, Eco and eight single-thread limits before starting the isolated session. Copy only the six verified inputs, matching catalog metadata and genuine provenance, with no derived tree, SQLite databases or historical outputs. In one offline Python session with assertions enabled, verify inputs, validate the sample and prepare fresh indexes, construct the official selection and typed settings, run the four engines through the documented dependencies, then verify identities and content. Use the same prepared root for the app. Skip P1–P5 when complete. Interactive preparation of missing evidence is a separate route. A failed assertion blocks independent verification.

**Identity and provenance.** The historical pin ends in `84b3ca20f03d/b6f0bd038468`. Automatic with no saved catalog uses official phases in memory. It can show “catalog unavailable” for the saved reference. A changed listing warning concerns preliminary choices. The active context and Load verification remain decisive. The following prefixes matched the local manifest identities, payload SHA-256 checks and [RC-002 content digest comparison](docs/reproducibility-verification.md#check-identities-and-content-independently).

| Engine | Analysis ID prefix | Content digest prefix | Dependency checked |
|---|---|---|---|
| Shape | `2cb038be6be5` | `8f881798a1a2` | Official selection, team mode and four populations |
| Breakdown | `e98a877b01ae` | `a3759d5bd7bb` | Shape ID and 16 ordered indicators |
| Recovery | `f44726194d69` | `7500de8a7bbb` | Breakdown ID, embedded identity, both candidates and authorization |
| Readiness | `aaf8d81d94c1` | `a87ffba2ba31` | Full Pose, XY 281 at 27.100 s, team 1802 and exact 16-player cohort |

RC-002 independently obtained those four IDs and `dbc-4aa6770cf81071d0` and `dbc-a27234ef0646f746`. Its episode margins were integers 2 and 3. Readiness used floats 2.0 and 3.0. The UI converts episode margins to floats, which can change the digest. Evaluate new IDs against their own parents, configuration, provenance, observations and missingness. An identifier difference alone cannot establish numerical inconsistency. The content digest excludes performance, catalog context and quality reference. RC-002 separately accounted for those differences, including absent historical quality summaries. No identity logic changed.

## Release files and integrity

| File | Change |
|---|---|
| [Defensive_Intelligence_Reproduction_Guide_V02_EN.xlsx](docs/evaluator/Defensive_Intelligence_Reproduction_Guide_V02_EN.xlsx) | New English workbook, 18,780 bytes. Two sheets, 33 steps, 19 mandatory checkpoints and 14 conditional steps. |
| [README.md](README.md) | Added the relative guide link at the start of Data and reproducibility and distinguished S02 from the video. US English, 941 whitespace-delimited words including markup, one table, zero figures, six relative links. |
| [docs/submission-readiness-checklist.md](docs/submission-readiness-checklist.md) | Updated release evidence, limitations and owner checks while retaining historical results. |
| [results-RC-003.md](results-RC-003.md) | New verification matrix, evidence, measurements and recommendation. |

**Final workbook SHA-256** `62127882e6ac25631c1e3de8491a37308ca4e7a7e501c5a51142f64f21fdbe3f`

**Original V01 SHA-256** `108be3484784a9de5334feb306f95fb67f20ad9d888ca146dfddcdf8b7dd93b7` (unchanged, outside the repository).

- Reopened V02 and compared all authored cells and original step IDs. The ZIP passed CRC, all nine parts parsed and worksheet elements were ordered. There were no formula errors, external relationships, embedded datasets, analytical payloads, credentials or private paths. The sheet names are General instructions and Preparation and results. Five header rows remain frozen on the latter.
- Reviewed rendered worksheet sections. Excel 16.0 opened the repository copy read-only without repair. All 33 lists and 132 conditional rules were present with the original labels, colors and references. All Notes cells accepted temporary text. A representative list accepted all five choices with five distinct displayed fills and rejected an invalid value in the validation check. AutoFit found no data or header row requiring extra height. The test closed without saving. All final statuses remain Pending.
- Git reported the workbook as untracked and eligible for inclusion. `git check-ignore` returned 1 for that path. The source and protocol files remained outside the change set. No data, cache, generated analysis or scratch script was added to the project.
- SHA-256, size and modification time agreed before and after for **363 files** (1,536,443,194 bytes). These included six originals, the source snapshot, 239 provenance records, seven historical analyses and seven manifests, 38 protected implementation files, 24 research JSON files, 40 files across episode catalogs and replay indexes, and the original workbook. Original, result and protected-code digests also matched the [UX-004 integrity reference](docs/evidence/ux-004/integrity.json).
- All six existing inputs passed the read-only source verifier at GitHub `4340d274572876239c154c90bc507a9b3250a656` or Hub `a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a`. Together they total 727,629,746 bytes. The 623,408,231-byte ZIP matched `0415665098d594fb5681815000f7a6312037788a3237910a9f41bb8de5c336a0`. Database hashes matched complete manifests for XY (61,301), sample Pose (309) and full Pose (153,252). Both Pose manifests recorded successful CRC checks.

## Execution and resource use

Windows, Python 3.14.3, Streamlit 1.67.0. The local review took approximately 20 minutes including inspection, editing and verification. Operations ran sequentially under Eco with one scientific worker and single-thread numerical limits. The table reports individual successful passes. Wall and CPU seconds are measured within the process. Peaks are process lifetime working sets in MiB, including the runtime. They are neither additive nor a whole-machine profile.

| Measured pass | Wall seconds | CPU seconds | Peak MiB |
|---|---:|---:|---:|
| Initial integrity snapshot | 2.59 | 1.70 | 25.7 |
| Local catalog, replay and Workbench | 13.13 | 12.45 | 362.3 |
| Conditional preparation forms and saved parent | 10.52 | 10.59 | 259.9 |
| 15 focused acquisition tests | 10.48 | 10.05 | 186.1 |
| CSV counts, playback and player traces | 14.02 | 13.70 | 362.9 |
| Four manifest and content checks | 2.22 | 2.25 | 208.6 |
| Six verified sources, index references and saved sample | 1.63 | 1.63 | 55.3 |
| Final workbook build, reopen and renders | 2.97 | 5.59 | 415.3 |
| Excel validation of repository copy | 4.31 | Unmeasured | Unmeasured |
| Post-walkthrough integrity comparison | 2.63 | 1.77 | 26.1 |

The focused run of `tests/test_acquisition.py` passed 15 tests with six deselected in 9.41 seconds of pytest time. It covered invalidated reviews, explicit lists, unavailable events, missing Pose prerequisites, insufficient space, changed snapshots, tracking metadata safeguards and repository destination rejection. The [protocol validator](scripts/validate_research_protocol.py) and [review validator](scripts/validate_protocol_review.py) passed. All 24 imported names in the five procedure blocks resolved and the four typed configuration objects matched RC-001. No full regression, sporting download, new index, regeneration, external publication or interaction with the user's running Streamlit instance occurred.

## Boundaries and release actions

**Mandatory checks.** No confirmed walkthrough defect blocks this documentation release. A missing or mismatched revision, original, required receipt, parent, compatible result or exact peak association blocks the affected reproduction. Before actual submission the owner still needs to confirm the final recording, narration, duration, authorship, participant eligibility and public repository contents. Neither the recording nor remote publication was reviewed here.

**Scientific limits.** Match eligibility remains Unverified. SCI-008 stays open (sample phase declared 406, observed 397). Protocol 0.2.0-draft is unapproved and unfrozen. D06 and D11 remain pending, D12–D14 remain unauthorized and H1–H5 remain NOT_EVALUATED. Missing observations remain missing. Body orientation cannot establish gaze, attention or intent. Structural change candidates cannot establish tactical errors.

**Optional improvements.** Additional OS and browser checks, clarification of the saved-catalog and preliminary-listing messages, and further investigation of the RC-002 cache incident may improve future releases. They are outside RC-003. No production changes, later development phases, commits, pushes, publication or competition submission were performed.
