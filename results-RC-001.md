# RC-001 · Competition submission readiness and reproducibility

December 17, 2026 · Windows · Reviewed code `81f0d54e4fd6f278915d250e34efa6decf99b1c2`

## Executive summary

**NOT READY FOR SUBMISSION.** A fresh Windows environment ran the app and the four requested scenes matched the historical evidence. An evaluator cloning the project receives neither the verified inputs nor the analyses. The documented interface produces different identity inputs for the same margins, and the end-to-end path from official sources to the demonstrated views has yet to be verified. A changed identifier alone says nothing about whether the observed values change.

The [Analytics Cup 2.0 requirements](https://pysport.org/analytics-cup/editions/analytics-cup2) call for reproducible work using open software and a public, openly licensed repository that excludes the data. This review treats independent reproduction of the displayed findings as essential. The exact IDs are project audit targets. The smallest remaining check is one authorized run for one match and one episode. See the [checklist](docs/submission-readiness-checklist.md).

| Scenario | Status | What the evidence supports |
|---|---|---|
| A · Clean installation | PASS | Windows, fresh virtual environment, local packages, launcher invoked from another directory, HTTP health and application navigation. Offline package preparation required one extra step. |
| B · Historical evidence | PASS | One Eco session with verified originals, prepared indexes, pinned catalog and four compatible results reproduced S01, S06, S07 and S08. |
| C · Clean data | NOT VERIFIED | Acquisition, index creation and the four calculations were reviewed only. The historical ID sequence cannot be followed literally from the current UI alone. |

## Repository and README

- The clean baseline contained 501 tracked files. A local `git archive HEAD` export included both launchers, `app.py`, the package under `src/`, `config/eligibility.json`, the dependency files and the documentation. The app resolves its source directory relative to its entry point. The optional Windows desktop build and development tools are outside the Streamlit launch path.
- Tracked paths, file sizes, text patterns and runtime URLs were checked. No live credentials, personal filesystem paths or required machine-specific services were found. A credential-shaped URL in `tests/test_protocol_review.py` is a rejection fixture. This was a targeted working-tree review, without a forensic history scan. The largest tracked file was the 2,106,775-byte navigation inventory. The four tracked CSVs are documentation. Screenshots and prior review evidence remain intact.
- `git check-ignore` confirmed 14 representative exclusions including data, archives, SQLite, .venv, secrets, build output and temporary files. Keep all results under an external `DI_DATA_DIR`. The application rejects an override inside the project. The only sporting sources in the checked path are SkillCorner Open Data on GitHub and its official Body Pose repository on Hugging Face. [MIT](LICENSE.md) covers original project software. Dependencies and data retain their own terms.
- `pyproject.toml` requires Python ≥3.12, Streamlit ≥1.50 and <2, pandas ≥2.2 and <3, and Plotly ≥6 and <7. The lock and runtime export pin 1.67.0, 2.3.3 and 6.9.0 respectively. With uv 0.11.15 and an isolated writable cache, `uv lock --offline --check` resolved 43 packages. The locked production export matched all requirement lines and hashes after excluding the generated header. All 36 runtime pins matched the fresh installation. `pip check` found no broken requirements.
- The final [README](README.md) uses US English and covers only the four supplied scene descriptions. **958 whitespace-delimited tokens** including Markdown syntax, code and URLs, or **901 tokens containing a word character**. One table, zero figures. All four relative link occurrences resolve, including two section anchors. Wording was reviewed and edited for this project. Independent authorship, the actual recording, narration, duration, registration and public repository visibility were outside the evidence provided.
- Corrections added the three download controls, session requirement, reference inputs, pinned route, missing-result path, return to Tactical View, and limits on interpretation. The original instruction to recover unspecified settings from external manifests was insufficient. The reference below supplies the missing values. Earlier [F3.2](results-F3.2.md), [F3.3](results-F3.3.md), [F3.4](results-F3.4.md) and [UAT-002](results-UAT-002.md) reports cover additional cases. Their other configurations are outside the demonstration.

## Clean environment verification

1. Exported only tracked content to an external temporary directory. The export had no virtual environment. From its parent, invoked `repo\run.bat` under `cmd.exe` with CPython 3.14.3, pip indexes disabled, a local wheel directory and an initially empty external `DI_DATA_DIR`. The development environment supplied no installed packages.
2. The first invocation created `.venv` and stopped after 11.47 seconds because the local pip cache lacked Plotly. The other 35 wheel files matched the locked SHA-256 values. Installed only Plotly 6.9.0 from the local uv cache with offline hash enforcement against its requirements entry (8.12 seconds to install). Reran the unchanged launcher from the same parent. It installed the remaining packages and returned HTTP 200 with `ok` at `/_stcore/health` on loopback port 8765 after 49.96 seconds. This verifies offline availability with preparation. A single online install and other Python versions were not tested.
3. Ran the same exported app with the new interpreter and the Streamlit agent API on separate loopback ports 8766 and 8767, sequentially. Each returned HTTP 200 and `ok`. The launcher health check and script execution were separate checks. No unhandled startup exception appeared. An empty cache triggers an automatic request for small catalog metadata. External app requests were blocked locally. The app showed a connection warning, the missing-catalog message and the refresh action. It withheld match navigation until metadata was available.
4. Copied only the existing official `metadata/catalog.json` into that temporary data root and opened a new session. F1 distinguished remote from local availability and withheld counts. F2.3 required local metadata and phases and disabled opening the catalog. F3 explained the missing shared episode. Separately, an empty inventory and no selection yielded `Missing result` for all four resolver calls, zero payload loads and no derived directory. [Evidence UI](src/defensive_intelligence/evidence_ui.py) provides an empty-list caption. The prepared-index/no-results case was checked at resolver and source level only. F3.2 can end after its form without explaining a missing result, as documented in UAT-002.
5. [run.sh](run.sh) changes to its own directory, creates the environment with `python3`, checks the version, bootstraps pip if necessary and runs the same entry point. Invoke with Bash because the Git mode is 100644. Linux and macOS execution remain unverified.

## Four-scene smoke test

The historical session used only UI controls through the running app. No session models or results were injected. The check covered the returned widget tree, tables and chart specifications. Browser painting and the final video file were not assessed.

| Scene | Status | Observed evidence |
|---|---|---|
| S01 · Foundation | PASS | F1 selected Brisbane Roar vs. Perth Glory, December 21, 2024, match 1925299. The catalog exposed the source revision, separate availability indicators and Unverified eligibility. Data Integrity showed all six assets locally and remotely. |
| S06 · Orientation | PASS | F2.3 opened the pinned catalog through **Open catalog for Defensive Shape**. The summary opened Workbench directly with P1, phase 4, 2/3 s, Brisbane Roar FC 1802 and outfield. SB.4 opened full Pose, listed results and verified all four full IDs. Candidate A, representative peak, paused at 28.600 s. XY 296 and Pose 740 each had a verified exact association and effective time 28.600 s. The orientation layer and explanatory legend were present. |
| S07 · Pose | PASS | Regional Pose View applied Central third, bounds −17.5 to 17.5 m in X and −34 to 34 m in Y. Individual Analysis showed Walid Shour (287934) detected, 29/29 joints and a 29-point 3D trace. M. Freke (50999) was extrapolated, 0/29, with an explicit absence message and zero plot traces. Both readings were at Pose 740. |
| S08 · Closing | PASS | Tactical View restored the XY perspective. Match, period, phase, margins, candidate A, peak, both exact frame references and all four load decisions stayed consistent. |

The indexed window records show **204 XY observations and 510 full Pose observations** for [25.100, 45.500) seconds in period 1. These are counts of original frame records within the padded interval. No preview or whole-match extrapolation was used.

**Observed warning.** After loading, SB.4 also displayed “Earlier listing shown. Context changed.” The [runtime](src/defensive_intelligence/workbench_runtime.py) adds parent keys to the request on load. The [sidebar](src/defensive_intelligence/workbench_ui.py) compares that request with the earlier listing. Check the active episode and **Load verification** together. All four loaded rows remained compatible through S08. The warning is a usability limitation.

## Reference configuration

This compact JSON record preserves the settings needed to compare the four historical manifests, including numeric types and indicator order. It contains identifiers, checksums and configuration only. It is documentation for the current controls and Python contracts. There is no automatic JSON importer. A separate configuration package would duplicate this information. A verified way to replay these exact typed settings is still needed for identity-level reproduction.

```json
{
  "code_commit": "81f0d54e4fd6f278915d250e34efa6decf99b1c2",
  "engine_version": "1.0.0",
  "github_revision": "4340d274572876239c154c90bc507a9b3250a656",
  "hub_revision": "a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a",
  "source_sha256": {
    "match": "f4345b32c0fdd7c9990df70050b3a74f57b1992cf762e20f2a4d309bd2fba7d2",
    "tracking": "48528be40ad82fa3e2b232e1af8d311705f7d6d119925ef199d2b59ea36fd3c9",
    "events": "2557acbdcba6547d764b9f7c277c3d7e81a4d58692d6c20c2bfa28625ae0cce3",
    "phases": "a1682a736a9cf1c311cb799f0a949f7e023dca4ebaa9dd294b138e8929271274",
    "pose": "0415665098d594fb5681815000f7a6312037788a3237910a9f41bb8de5c336a0",
    "pose_sample": "eb10f537c5c3b3c80018d5670f16cb788b14a3529d0be0b36a077bd1b41aeb4a"
  },
  "catalog_identity": "84b3ca20f03d1c2247512ad0d26c31e104a9a2699408bde245c184be3b13d2c0",
  "catalog_sha256": "b6f0bd038468a1716e52a641ff1d7cdd35c43be33e7fb883d044a456856a0f18",
  "profile": "Eco",
  "episode_id": "1925299:p1:phase4:row5",
  "episode_type": "defending_transition",
  "selection": {"match_id": "1925299", "period": 1, "phase_id": 4, "frame_domain": "xy",
    "start_frame": 281, "end_frame": 435, "start_timestamp": "00:27.1", "end_timestamp": "00:42.5",
    "seconds_before": 2, "seconds_after": 3},
  "team": 1802,
  "shape": {
    "configuration": {"team_mode": "Phase defending team", "team_id": null},
    "populations": ["full_team", "outfield", "detected_full_team", "detected_outfield"]
  },
  "breakdown": {
    "configuration": {
      "population": "outfield",
      "reference": {"mode": "fixed", "window_seconds": 1.0, "start_offset": -1.0,
        "end_offset": 0.0, "min_frames": 2, "min_coverage": 0.8},
      "thresholds": [
        {"indicator": "width", "absolute": null, "relative": 0.2},
        {"indicator": "depth", "absolute": null, "relative": 0.2},
        {"indicator": "hull_area", "absolute": null, "relative": 0.2},
        {"indicator": "rectangle_area", "absolute": null, "relative": 0.2},
        {"indicator": "dispersion_rms", "absolute": null, "relative": 0.2},
        {"indicator": "radius_mean", "absolute": null, "relative": 0.2},
        {"indicator": "radius_median", "absolute": null, "relative": 0.2},
        {"indicator": "radius_max", "absolute": null, "relative": 0.2},
        {"indicator": "pair_mean", "absolute": null, "relative": 0.2},
        {"indicator": "pair_median", "absolute": null, "relative": 0.2},
        {"indicator": "nearest_mean", "absolute": null, "relative": 0.2},
        {"indicator": "nearest_median", "absolute": null, "relative": 0.2},
        {"indicator": "nearest_max", "absolute": null, "relative": 0.2},
        {"indicator": "ball_centroid", "absolute": null, "relative": 0.2},
        {"indicator": "ball_nearest", "absolute": null, "relative": 0.2},
        {"indicator": "ball_second", "absolute": null, "relative": 0.2}
      ],
      "combination": "ANY", "persistence_seconds": 0.5, "separation_seconds": 0.0
    }
  },
  "recovery": {
    "candidates": ["dbc-4aa6770cf81071d0", "dbc-a27234ef0646f746"],
    "configuration": {"indicators": [], "horizon_seconds": 5.0, "tolerance": 0.1, "tolerance_mode": "relative",
      "band": "symmetric", "persistence_seconds": 0.5, "combination": "ALL", "anchor": "peak_index"}
  },
  "readiness": {
    "scope": "full", "team_id": 1802,
    "anchor": {"match_id": "1925299", "period": 1, "clock_us": 27100000, "frame": 281,
      "frame_domain": "xy", "kind": "official_phase_start", "label": "Official phase start",
      "origin_identity": null, "candidate_id": null, "uncertain": false, "censoring": []},
    "players": [50999, 51002, 51043, 51050, 51722, 69111, 287934, 333110,
      560882, 560983, 560986, 795537, 795541, 797298, 965697, 965698],
    "configuration": {
      "pre_seconds": 2.0,
      "post_seconds": 3.0,
      "angular_window": 0.5,
      "minimum_coverage": 0.8,
      "front_convention": "provider_estimate",
      "speed_change": 0.5,
      "direction_change": 30.0,
      "moving_speed": 0.5,
      "persistence_seconds": 0.2,
      "target": "ball",
      "target_player": null,
      "xy_fallback": false,
      "perturbation_m": 0.05,
      "perturbation_seed": 42,
      "perturbation_patterns": ["common_translation", "opposed_sides", "seeded_joint_directions"],
      "error_review_cm": 15.0
    }
  }
}
```

### Historical integrity

For each result, read `derived/defensive-<engine>/<ID>/manifest.json` and `analysis.json` under the external root. The ID is the SHA-256 of the sorted JSON identity under [episode_runtime.digest](src/defensive_intelligence/episode_runtime.py). The payload checksum covers the saved file bytes. Timing and catalog receipts can vary across runs. These file checksums apply to the historical copies.

| Engine | Full ID | Historical analysis SHA-256 |
|---|---|---|
| shape | `2cb038be6be552d3171ca03f8f35a19a4107c5e3b227e4ed30e0862d120dbf74` | `667307f602a9edf9a788b739f15f17bcd44423e5a354f3d2720318517759c6c8` |
| breakdown | `e98a877b01aecf4199ca197e7c8d94aa2e4ea88af0adf431d45b4ad2aca33a4f` | `0ae9171ec3b3789c08d04468cb4576e8bd2d5202cd6f5493f8bd14158e1a38db` |
| recovery | `f44726194d69de625490c020a1177dab6afa9a543c3925c7cb64edc67cf63097` | `783da7f69c26ed40754e488fff8f3acf75878db74e84b4f664d1186707f7f23b` |
| readiness | `aaf8d81d94c1ba7493d91be2edb018f03654a3357e723a9065dc55bfac36691b` | `34115612c268c93580afaafb5e9bcf3a159ac9ae6eefdc4e12195c2c2e0d4d9e` |

- Checked all six original SHA-256 values against the local UAT-001 integrity record and catalog identity. Confirmed all four completion flags, recomputed IDs, implementation hashes and payload checksums, and matched the catalog identity and content hash. The [UAT-002 reference](docs/uat-002-manual-validation-reference.md#claves) agrees with the loaded IDs. Shape feeds Breakdown, which feeds Recovery. Readiness uses its own official phase anchor. All 38 protected code hashes matched.
- A separate offline identity check reconstructed all four full IDs using the JSON above, file fingerprints, exported code and configuration classes. It used the recorded candidate IDs and read no saved analysis payloads. It verified the settings and serialization only. Candidate detection and numerical outputs were never recalculated.
- Match metadata and phases used pinned catalog validation references. Tracking, events, sample and full Pose had stored download receipts. Full Pose was 623,408,231 bytes. Its ZIP directory lists `1925299.jsonl` at 3,345,254,058 bytes. No full decompression was performed. The XY offset index and both prepared Pose databases matched their manifest checksums. Sizes and modification times of 27 selected files were unchanged across replay.
- The saved catalog also records tracking quality, contextual quality, sample and full Pose reports, and prepared XY and both Pose indexes. The tracking reference is explicitly legacy. The report hashes, availability flags and code enter the catalog identity. [Catalog selection](src/defensive_intelligence/catalog_selection.py) also checks the catalog file checksum. An independently built catalog may have different provenance even with identical input bytes. See [TECH-007](docs/technical-debt.md) and the [operational contracts](docs/f3.6b-operational-contracts.md).

## Regeneration procedure

**Status C · NOT VERIFIED.** These instructions describe the smallest descriptive workflow for an evaluator with authorization. RC-001 did not acquire data, build indexes, run quality pipelines or execute any analysis. The [README](README.md) covers installation and the UI steps for acquisition.

1. Use one new external data directory. Obtain the coherent official catalog and compare both commits above. [Catalog refresh](src/defensive_intelligence/catalog.py) resolves GitHub `master`. The historical manifest requests Hub `main`, which [Pose preparation](src/defensive_intelligence/pose_download.py) resolves to a commit and checks against the manifest and LFS metadata. There is no historical branch override in those UI controls. If the revisions differ, stop and obtain a verified pinned snapshot and matching provenance. Never substitute a new revision or manufacture receipts.
2. For authorized downloads, set `DI_TRACKING_MATCH_IDS`, `DI_CONTEXT_MATCH_IDS` and `DI_POSE_MATCH_IDS` to `1925299` before launch. Keep `metadata/catalog.json`, the four files under `data/matches/1925299/`, the sample under `data/bodypose/`, the ZIP under `bodypose/` and the corresponding `provenance/` events together. The Hub path is `raw/1925299.jsonl.zip`. A bare XY file lacks the required LFS integrity reference and full Pose requires an immutable Hub receipt. The sample gate needs the four local inputs and a successful **Analyze Body Pose quality** in this session. Use 5 s bins, 10/20/40 cm error scenarios and 0.2 m segment review. Check 309 frames and 143,637 joint observations against the sample declaration. Loading a saved report alone does not set the gate.
3. Prepare the [XY index](docs/replay-index.md) and [full Pose cache](docs/pose-replay-cache.md) using the unmodified defaults in F2.1 and F2.2. For the shortest route, use **Automatic** with no saved catalogs, then **Open catalog for Defensive Shape** in F2.3. This uses official phases without requiring full-match quality reports. If reproducing the exact historical catalog context, the saved catalog and its matching identity are separate material. Its original reports also used 5 s bins, contextual tolerance 0 s, start anchoring, coverage scenarios 0.5/0.75/0.9/0.95/1 and the Pose settings above. Do not assume rebuilding them yields the same pin.
4. Select the official episode and margins from the README. Use **Open Defensive Shape** from its summary to share the selection. Keep the original interval in F3 throughout. For [Shape](docs/defensive-shape-engine.md) use **Phase defending team** and **Calculate defensive shape**. The team resolves to 1802. All four populations are calculated. Use `outfield` for Breakdown and Workbench.
5. In [Breakdown](docs/defensive-breakdown-engine.md), retain **Phase defending team**. Clear the single default hull-area indicator and select all 16 in the JSON order. Use **Fixed before episode**, 1 s, offsets −1/0, minimum 2 frames and 0.8 coverage. Choose **Relative**, 20% (strictly greater), ANY, 0.5 s persistence and 0 s separation. Press **Detect breakdown candidates**. Indicator order matters for the representative peak.
6. In [Recovery](docs/defensive-recovery-engine.md), use **List compatible breakdown analyses** and **Load originating analysis** for the preceding parent. Select both candidates in chronological order. Leave indicators empty for the original triggers. Use `peak_index`, 5 s, symmetric relative tolerance 0.1, ALL and 0.5 s persistence. Choose **Analyze defensive recovery**. Retain the original authorization and the selection-limit censoring for B.
7. In [Readiness](docs/defensive-readiness-engine.md), choose `full` and **Open existing local readiness inputs**. Use **Official phase start** at XY 281 (27.100 s), team 1802 and the exact 16 IDs above. From the 18 metadata players remove 50950 and 560898. The [historical selection](scripts/validate_readiness_full.py) included defenders with delivered XY at the first authorized Pose observation. Keep the listed Readiness defaults, including 2.0/3.0 s, ball target, no XY fallback and seed 42. Choose **Analyze selected readiness window**. The displayed peak is a later viewing instant.
8. Return to F2.3 and open Workbench as in the README. Compare the newly generated parent chain and configuration before choosing the first candidate. Check the representative peak at XY 296, both associations and both players. Keep regenerated IDs separate from the table above.

### Why the historical IDs differ

The [F2.3 controls](src/defensive_intelligence/tactical_ui.py) emit floating-point margins. The live selection contained `2.0` and `3.0`. The four historical manifests used integers `2` and `3`, as in the [historical Shape validation](scripts/validate_shape.py). [EpisodeSelection](src/defensive_intelligence/episode_selection.py) accepts both and preserves their representation. The [resolver](src/defensive_intelligence/intelligence_resolver.py) checks equivalent bounds, allowing replay. The identity digest preserves the JSON spelling.

A serialization-only check substituted the observed selection into copies of the historical identities in memory. Shape changed from `2cb038be6be5` to `eddb282b8ebb`. Propagating the parent key gives Breakdown `fac4fc330f86`. Readiness gives `e1e2bf167814` with the same 16 players. [Candidate IDs](src/defensive_intelligence/breakdown_segments.py) also incorporate the Breakdown key. **Conditional on unchanged candidate bounds**, A would be `dbc-5c0d5c7a4616939b` and Recovery would start with `de58fc089d02`. These are diagnostic hashes only. No new results or candidate detections were produced.

### Smallest remaining verification

Obtain explicit approval for one sequential Eco regeneration, limited to match 1925299 and the original phase-4 window. Use an isolated copy of the six verified inputs, pinned metadata and provenance, with no derived files. Check sample processing, build only the XY and full Pose indexes, execute each of the four configurations once and compare the displayed observations above. Preserve the integer selection for an exact-ID check through the existing Python contracts. A UI-only attempt must record its own IDs and compare descriptive results independently. Neither route should use a prior analysis as input. No multi-match work, full Pose quality rerun or protocol change is necessary.

Budget approximately 3 GB free in the data location, one worker, 1 GiB of process memory and 5–10 minutes locally. These are planning estimates based on 727,629,746 source bytes, the [Pose builder](results-F2.2.md) and [historical timings](results-F3.6A.md). The Pose builder alone checks for 1,870,224,693 free bytes after download. Testing live acquisition as well requires separate authorization for the exact six files (about 728 MB plus catalog metadata and transfer overhead), suitable network access and matching revisions. Local source reuse cannot verify that remote step.

## Scientific and operational limits

The observations describe availability, orientation and geometry. They establish neither gaze, attention, intent, decision quality, player performance nor tactical error. An extrapolated position cannot supply evidence of detected joints. Exact timing at this peak gives no general synchronization guarantee. [SCI-008](docs/scientific-issues.md) remains open for sample phase 406 versus observed 397. The demo used full Pose. Match eligibility stays Unverified.

The [administrative record](research/administrative/2026-12-05-closure.json) and [approval request](research/0.2.0-draft/approval-request.json) remain unchanged. The 0.2.0 draft has no final approval. D06 awaits justification and D11 awaits approval. D12–D14 are unauthorized and D15 covers drafts only. All five real hypotheses remain NOT_EVALUATED. No UAT verdict, research definition or authorization changed.

## Resources and Git status

The timed review took about 18 minutes, starting at 12:56 local time. Eight temporary offline checks passed for documentation limits, links, checklist structure, catalog, exact manifest settings, independent ID reconstruction, launcher files and session logs. An initial byte comparison flagged line endings in the checkout and Git export. Comparing the text against HEAD after normalizing line endings resolved the difference. The exported batch file used CRLF and the shell script used LF. Hash comparisons for protected code and evidence used the original bytes. No core code changed. The project regression suite was skipped.

The review started with a clean `master` at the commit above. Only `README.md` changed and `results-RC-001.md` and `docs/submission-readiness-checklist.md` were added locally. No staging, commit, push, remote change or publication. Include both new documents with the README in any later authorized release.

| Sequential check | Wall time | Process CPU | Peak working set |
|---|---:|---:|---:|
| Empty and metadata-only app, 8 ready responses | 11.19 s | 5.97 s | 153.8 MiB |
| Historical app, 26 ready responses | 28.96 s | 26.33 s | 340.6 MiB |

The timings include the local test client in each app process. They exclude package installation and review time. Eco was active when selectable, with numerical library threads limited to one. The temporary export, environment, package copies and local checks occupy about 561 MB outside the repository. No sporting payload was downloaded. The user's service on port 8501 was untouched. The isolated launcher session ended and released its output handle after the Windows process-tree stop command returned an error. A separate process could not probe that isolated port. The two UI processes stopped normally. No comprehensive UAT, scientific experiment, F4.2, F5 or F6 was run.
