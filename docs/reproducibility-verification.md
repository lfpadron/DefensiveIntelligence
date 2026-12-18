# Reproducing the four video scenes

RC-002 · December 17, 2026 · [Validation report](../results-RC-002.md) · [Submission checklist](submission-readiness-checklist.md)

This procedure reproduced S01, S06, S07 and S08 from a clean data directory on Windows with Python 3.14.3. It requires the six official originals and their verifiable source history. The repository contains neither the data nor precomputed results. The [RC-001 reference JSON](../results-RC-001.md#reference-configuration) is the complete typed configuration for this procedure. Its historical catalog and candidate IDs serve only as comparison values.

## Prepare an isolated workspace

1. Use the project source corresponding to `81f0d54e4fd6f278915d250e34efa6decf99b1c2` with the RC documents beside the README. Work from the repository root. Create a clean virtual environment as in the [README](../README.md#run-in-a-clean-environment) and install `requirements.txt`. RC-001 verified a clean Windows export with local packages. RC-002 reused that environment. The following blocks document calls to existing Python contracts. Run them in order in the same Python session with assertions enabled.
2. Set `DI_DATA_DIR` to a new, empty absolute directory outside the checkout and `DI_RESOURCE_PROFILE` to `Eco` **before** starting Python or Streamlit. Set `OPENBLAS_NUM_THREADS`, `MKL_NUM_THREADS`, `OMP_NUM_THREADS`, `OMP_THREAD_LIMIT`, `BLIS_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS`, `NUMEXPR_NUM_THREADS` and `ARROW_NUM_THREADS` to `1`. Use one worker and sequential operations. Budget about 3 GB free before copying. The full Pose builder checks for 1,870,224,693 free bytes after input preparation.
3. Copy only the six files below, `metadata/catalog.json` and their matching `provenance/<key>/*.json` records. Each key is the SHA-256 of the UTF-8 relative file path with forward slashes. Preserve original bytes and relative paths. Exclude any `derived/` tree, SQLite files, report pointers and other metadata. RC-002 recorded zero entries before copying and 241 files afterward, including 234 existing provenance events. A new acquisition may have a different event count. Match metadata and phases used catalog references. Tracking, events, sample and full Pose had stored download receipts. XY needs its LFS reference and full Pose needs its immutable Hub receipt. Never create substitutes.
4. Check the [GitHub snapshot](https://github.com/SkillCorner/opendata/tree/4340d274572876239c154c90bc507a9b3250a656) at `4340d274572876239c154c90bc507a9b3250a656` and [Hub snapshot](https://huggingface.co/datasets/SkillCorner/opendata-bodypose/tree/a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a) at `a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a`. The ZIP comes from `raw/1925299.jsonl.zip`. The following paths are relative to `DI_DATA_DIR`.

```text
data/matches/1925299/1925299_match.json
data/matches/1925299/1925299_phases_of_play.csv
data/matches/1925299/1925299_dynamic_events.csv
data/matches/1925299/1925299_tracking_extrapolated.jsonl
data/bodypose/sample_1925299_phase406.jsonl.gz
bodypose/1925299.jsonl.zip
```

**Acquisition boundary.** A fresh clone alone lacks these inputs. The [acquisition controls](../README.md#prepare-missing-inputs-only) follow GitHub `master` and resolve Hub `main` from the manifest. They have no historical revision selector. Current availability, permissions and live downloads were outside both checks. If a revision, receipt or hash is missing or differs, stop and obtain a matching verified snapshot through an authorized source. Do not refresh a prepared snapshot. [Catalog loading](../src/defensive_intelligence/catalog.py) can try the network if local metadata is missing or invalid. Run offline for this check.

## Verify the originals and build both indexes

Read the single JSON block in RC-001 without converting numbers or sorting lists. Its six `source_sha256` values are mandatory. The copies totaled 727,629,746 bytes.

```python
import json, os, sys
from dataclasses import asdict
from pathlib import Path

sys.path.insert(0, str(Path("src").resolve()))
from defensive_intelligence.catalog import cache_root, load_catalog
from defensive_intelligence.episode_runtime import digest
from defensive_intelligence.operational_profiles import profile
from defensive_intelligence.pose_replay_engine import verified_source, prepare_pose_cache

doc = Path("results-RC-001.md").read_text(encoding="utf-8")
fence = chr(96) * 3
cfg = json.loads(doc.split(fence + "json", 1)[1].split(fence, 1)[0])
mid = cfg["selection"]["match_id"]
root = cache_root()
assert root == Path(os.environ["DI_DATA_DIR"]).resolve()
assert profile().name == "Eco" and profile().scientific_workers == 1
assert (root / "metadata/catalog.json").is_file()
assert not (root / "derived").exists() and not list(root.rglob("*.sqlite"))
matches, mf, tree, issues = load_catalog(root, refresh=False)
assert not issues and tree["_source"]["revision"] == cfg["github_revision"]
for kind, expected in cfg["source_sha256"].items():
    path, source, _ = verified_source(mid, kind, mf, tree, root)
    revision = cfg["hub_revision" if kind == "pose" else "github_revision"]
    assert source["revision_type"] == "commit" and source["revision"] == revision
    assert source["sha256"] == expected
```

Run only the sample quality assessment. Require the sample gate, exact counts and unchanged originals before continuing. The warning about phase 406 versus 397 is [SCI-008](scientific-issues.md). Preserve it. Use default index configurations and keep the ZIP compressed.

```python
from defensive_intelligence.pose_contracts import PoseConfig
from defensive_intelligence.pose_pipeline import run_pose, save_pose
from defensive_intelligence.replay_index import ensure_index

sample = run_pose(mid, mf, tree, root, scope="sample", config=PoseConfig(
    bin_seconds=5, error_thresholds_cm=(10.0, 20.0, 40.0), segment_change_review_m=0.2))
gate = sample["stage_a"]
assert gate["approved"] and sample["count_exact"] and sample["original_unchanged"]
assert (gate["observed_frames"], gate["observed_joint_observations"]) == (309, 143637)
save_pose(sample, root)
del sample
path, source, _ = verified_source(mid, "tracking", mf, tree, root)
xy, xi = ensure_index(path, mid, source, root)
assert not xi["reused"]
pose, pi = prepare_pose_cache(mid, "full", mf, tree, root)
assert not pi["reused"] and pose.meta["complete"] and pose.meta["crc_status"] == "PASS"
```

Check `manifest.json` under `derived/replay-index/<key>` and `derived/pose-replay/<key>`. The complete builds counted 61,301 XY and 153,252 Pose records, with 44,680,735 Pose joint entries. The member had 3,345,254,058 decompressed bytes and SHA-256 `c4e797a4816020cbdeee507a06ac3697fab99cc35be304719d6e2cc1754360cc`. This matched the historical member digest. Both database checksums passed against their own manifests. Reject partial caches. See the [build incident](../results-RC-002.md#pose-cache-incident) before retrying a failed build.

## Select the official episode and run the four engines

Use Brisbane Roar vs. Perth Glory, December 21, 2024, P1, `1925299:p1:phase4:row5`, `defending_transition`. The official clock spans [27.100, 42.500) s and the original XY interval is [281, 435). The integer margins `2` and `3` yield [25.100, 45.500) s. The defending team is 1802. Automatic selection without a saved catalog builds the official rows in memory. It does not import the historical reports.

```python
from defensive_intelligence.episode_catalog import selection_for_episode
from defensive_intelligence.managed_runtime import (
    ManagedShapeRuntime, VerifiedBreakdownRuntime, ManagedReadinessRuntime)
from defensive_intelligence.shape_contracts import ShapeConfig, POPULATIONS
from defensive_intelligence import breakdown_contracts, recovery_contracts
from defensive_intelligence.recovery_runtime import RecoveryRuntime
from defensive_intelligence.readiness_anchors import observed_anchor
from defensive_intelligence.readiness_contracts import ReadinessConfig

assert not list(root.rglob("analysis.json"))
assert not (root / "derived/episode-catalog").exists()
shape = ManagedShapeRuntime(mid, mf, tree, root, catalog_pin=None)
assert shape.catalog_provenance["mode"] == "official-phase-fallback"
row, = [r for r in shape.data["episodes"] if r["episode_id"] == cfg["episode_id"]]
assert row["defensive_phase"] == cfg["episode_type"] and row["defending_team"] == 1802
s = cfg["selection"]
sel = selection_for_episode(row, s["seconds_before"], s["seconds_after"])
assert digest(asdict(sel)) == digest(s)
sc = ShapeConfig(**cfg["shape"]["configuration"])
assert list(POPULATIONS) == cfg["shape"]["populations"]
bc = breakdown_contracts.from_plain(cfg["breakdown"]["configuration"])
rc = recovery_contracts.from_plain(cfg["recovery"]["configuration"])
rd = cfg["readiness"]
settings = rd["configuration"].copy()
settings["perturbation_patterns"] = tuple(settings["perturbation_patterns"])
wc = ReadinessConfig(**settings)
for name, obj in zip(("shape", "breakdown", "recovery", "readiness"), (sc, bc, rc, wc)):
    assert digest(obj.plain()) == digest(cfg[name]["configuration"])
anchor = observed_anchor(shape.xy, "xy", sel.start_frame, sel.period,
                         "official_phase_start", "Official phase start")
assert digest(anchor.plain()) == digest(rd["anchor"])
```

The [Breakdown runtime](../src/defensive_intelligence/breakdown_runtime.py) calls Shape first. Invoke it once and use its `bundle`. Preserve the JSON order of all 16 thresholds. Use outfield, the fixed [−1, 0) s reference, two frames minimum, 0.8 coverage, ANY, a strict relative increase above 20%, 0.5 s persistence and zero separation. Pass the **new** candidates in output order to Recovery. Empty `indicators` uses each candidate’s original triggers. Recovery starts at each representative peak and requires ALL within a symmetric 10% band for 0.5 s over a 5.0 s horizon, bounded by the selection.

Readiness uses the official XY start independently of those candidates. Keep `full`, the exact 16 IDs in `rd["players"]`, its floating-point 2.0/3.0 s windows, ball target, disabled XY fallback, seed 42 and all other JSON settings. The 18-player metadata roster would add 50950 and 560898.

```python
bd = VerifiedBreakdownRuntime(shape)
b = bd.analyze(sel, sc, bc)
ids = [c["candidate_id"] for c in b["candidates"]]
assert len(ids) == 2 and b["identity"]["shape_identity"] == bd.bundle["cache_key"]
assert not shape.last_access["reused"] and not bd.last_access["reused"]
rr = RecoveryRuntime(bd)
recovery = rr.analyze(b["cache_key"], ids, rc, sel)
assert recovery["identity"]["parent_analysis"] == b["cache_key"]
assert recovery["identity"]["parent_identity"] == b["identity"]
rrd = ManagedReadinessRuntime(shape, mf, tree, scope=rd["scope"])
readiness = rrd.analyze(sel, anchor, rd["team_id"], rd["players"], wc)
assert not rr.last_access["reused"] and not rrd.last_access["reused"]
results = dict(shape=bd.bundle, breakdown=b, recovery=recovery, readiness=readiness)
```

## Check identities and content independently

Run the checks below on the new outputs. The [resolver](../src/defensive_intelligence/intelligence_resolver.py) verifies manifest completeness, implementation, source identities, payload SHA-256 and dependencies. The separate content digest below is a comparison aid. It uses [the project digest](../src/defensive_intelligence/episode_runtime.py) on the saved JSON without three top-level fields. RC-002 compared those fields in full as well. The next section accounts for all their differences. This check leaves the files and product identities intact.

```python
from defensive_intelligence.intelligence_resolver import EvidenceResolver

resolver = EvidenceResolver(root, rrd.pose.sources)
for engine, result in results.items():
    key = result["cache_key"]
    receipt = resolver.verify(engine, key)
    folder = resolver.folder(engine, key)
    saved = json.loads((folder / "analysis.json").read_text(encoding="utf-8"))
    assert key == saved["cache_key"] == digest(saved["identity"])
    for field in ("performance", "catalog_context", "quality_reference"):
        saved.pop(field, None)
    print(engine, key, receipt["sha256"], digest(saved))
    del saved
print(ids)
```

Each regenerated analysis ID equals its historical ID. The content digest matched on both sides. Whole-file hashes identify this particular run and vary with timings and context. Historical file hashes are in [RC-001](../results-RC-001.md#reference-configuration). An evaluator can check the content column without the historical files.

| Engine | Regenerated ID | Regenerated file SHA-256 | Matching content digest |
|---|---|---|---|
| shape | `2cb038be6be552d3171ca03f8f35a19a4107c5e3b227e4ed30e0862d120dbf74` | `99dea6e60e01ad619731d19abd05f6b07284b3656c6b9631bfc84e53a92e5224` | `8f881798a1a273643d85a2db28c4a456467dc4ec1072c275e00a486076d5d4f3` |
| breakdown | `e98a877b01aecf4199ca197e7c8d94aa2e4ea88af0adf431d45b4ad2aca33a4f` | `9891c0d5cf5741e98c79ce96f5b6ff328ae71a031883488dc2cf22c0760d4710` | `a3759d5bd7bb7d2a4c168482d0e543d253542c8d9162ee606bfbe2ce2dac981f` |
| recovery | `f44726194d69de625490c020a1177dab6afa9a543c3925c7cb64edc67cf63097` | `c5bc0de7da01ec7b2befac5fd6a7d8621c449842c0bded9c6988eca395b3ea5f` | `7500de8a7bbb979d0e52799342b401171848f155073226eddcbd57038eabb02a` |
| readiness | `aaf8d81d94c1ba7493d91be2edb018f03654a3357e723a9065dc55bfac36691b` | `03d261b1257a03805b090145010cbc0be5b415f331505d6263886f59eb2a7ff8` | `a87ffba2ba31175f733a9dd646c0e49ba29beb76d5e82ac82a89f214577621df` |

- All four `1.0.0` manifests matched their typed configurations and implementation hash maps. Breakdown bound the new Shape ID. Recovery bound the new Breakdown ID, embedded parent identity, both candidate IDs and the same authorization. Readiness bound the verified sources, scope, roster and original anchor with no candidate parent.
- The independently generated official-phase identity was `d8c35ed5f841d6ac8efb6431c221daa14bc1fe11fa0bd09df725c29c1b23c3db`. Its `2.0.0` fallback receipt has an empty issues list. The historical catalog used `84b3ca20f03d1c2247512ad0d26c31e104a9a2699408bde245c184be3b13d2c0` with file SHA-256 `b6f0bd038468a1716e52a641ff1d7cdd35c43be33e7fb883d044a456856a0f18`. The catalog receipt is outside Shape’s analysis identity.
- The Workbench accepts equivalent numeric bounds. Calculating via F2.3 supplies `2.0` and `3.0` for the episode margins and changes the serialized identity. This propagates through parent and candidate keys. See the [RC-001 serialization check](../results-RC-001.md#why-the-historical-ids-differ). RC-002 ran only the integer-margin calculation. Its IDs are appropriate for that route.

## Comparison evidence

Only after regeneration did a separate process read historical payloads. It verified each file against its manifest and the historical integrity record. It traversed both JSON trees by key and list position, checking missing fields, lengths, types and values. It compared finite floats by `float.hex()`, including the sign of zero. Absolute and relative tolerances were zero because this was a deterministic replay on the same platform with identical input bytes, code, ordering and seed. Display rounding below was applied after comparison. This does not establish bitwise portability across platforms.

| Engine | Equal scalar pairs | Equal null pairs included | Equal float pairs included | Other differences |
|---|---:|---:|---:|---|
| Shape | 307,697 | 248 | 107,363 | 209 operational, 6 catalog fields |
| Breakdown | 390,226 | 9,554 | 109,428 | 5 timings |
| Recovery | 68,443 | 201 | 17,181 | 5 timings |
| Readiness | 961,701 | 104,312 | 146,054 | 10 operational, 1 quality reference |
| Total | 1,728,067 | 114,315 | 380,026 | 229 operational, 7 provenance paths |

**Operational differences.** Shape had 204 per-frame timings and four retrieval, calculation, summary and total timings that changed. Indexed reads went from 174 to 204. Breakdown and Recovery each changed five stage or total durations. Readiness changed nine timings and indexed Pose state reads went from 0 to 510. Read counters measure cache activity. Both sides retained the same observations.

**Provenance differences.** Shape’s historical `catalog_context` had `identity`, `sha256` and `scope`. The new one has `version`, `mode` and `issues`. Readiness `quality_reference` changed from an object with a report folder, identity and two historical summaries to a single null. That old subtree had 3,337 scalars, including 80 nulls. A sample-only check supplies no full-match Pose quality or XY synchronization report. Those historical summaries remain unreproduced. The analytical windows, quality flags and uncertainty indicators agreed independently. No other field differed.

### Shape and Breakdown

Shape matched all 204 records, including 20 before the phase, 154 within it and 30 afterward. All 18,768 metric statuses were `VALID` across 23 metrics and four populations. Full team had 11 players per frame (2,244 player records), outfield 10 (2,040), detected full team 4–10 (1,517) and detected outfield 4–9 (1,393). At XY 296 outfield width was 43.14 m, depth 35.99 m and hull area 966.11255 m². Detection flags, denominators, geometry, missing context and all summary values matched.

Breakdown evaluated 184/204 records (90.20%). The 20 earlier records stayed in the denominator as unevaluated context. Supported exceedance totaled 4.3 s. Boundaries below are in seconds with the corresponding XY frame. End is the first evaluated end.

| Candidate | Start | Confirmation | Representative peak | Last true | End |
|---|---|---|---|---|---|
| A · `dbc-4aa6770cf81071d0` | 27.1 / 281 | 27.6 / 286 | 28.6 / 296 · `nearest_median` | 28.9 / 299 | 29.0 / 300 |
| B · `dbc-a27234ef0646f746` | 38.5 / 395 | 39.0 / 400 | 40.7 / 417 · `ball_centroid` | 41.0 / 420 | 41.1 / 421 |

A’s first observed exceedance has uncertain onset. Its representative value was 11.732168 m against 8.685991 m. B’s was 22.279225 m against 16.233252 m. Both retained warnings for extrapolated positions and event endpoint clock conflicts. A also retained disagreement between tracking group and phase possession. These flags limit interpretation even at a verified XY/Pose association.

### Recovery and Readiness

- **A** had 50/50 evaluable records in [28.6, 33.6) s and no censoring. The combined return at 31.3 s lasted 0.1 s, below 0.5 s, with one subsequent excursion. `nearest_median` and `ball_centroid` met their individual criteria. `ball_second` and the combined result were `RETURN_OBSERVED_NOT_CONFIRMED`. Confirmation stayed null.
- **B** had 48/48 evaluable records in [40.7, 45.5) s. The requested endpoint was 45.7 s. `ball_centroid` returned without confirmation. `ball_nearest` and the combined criterion were `CENSORED_BY_SELECTION_LIMIT`. Joint return, confirmation and stability stayed null.
- **Readiness** had no exact Pose observation at the 27.100 s XY anchor. There was no interpolation or window censoring. The [25.1, 30.1) s window covered 125 of 510 padded Pose records. Its 2,000 player records included 400 verified XY associations and 1,600 Pose-only observations. Of 731 detected records, 720 had all 29 joints and 11 had none. All 1,269 extrapolated records had none. Torso axis was evaluable 720 times. The 522 sensitivity rows, missing indicators and movement states (11 observed changes, 5 without observed change in the window) matched. Sensitivity scenarios are hypothetical.

## Replay in Tactical Workbench

Close the calculation session. Keep the same external root and launch Streamlit as described in the [README](../README.md#open-the-reference-episode). The automated check used one isolated session, 25 ready responses and the **regenerated** IDs.

1. **S01 · Foundation.** Select match 1925299 in Data Quality Inspector. Verify the revision and Unverified eligibility in Match Catalog. Data Integrity should show all six assets available locally and officially. Select Eco and Automatic in SB.3.
2. **S06 · Orientation.** In F2.3 use **Open catalog for Defensive Shape**, filter **Defensive transitions**, choose phase 4 in P1 at 00:27.1, set margins 2 and 3, then **Open Tactical Workbench**. In SB.4 choose full, outfield and team 1802. Open the existing Pose window and list results. Select the four new IDs and load the evidence. Confirm all four compatible rows under **Load verification**. Choose the first new candidate, **Representative peak** and **Go to selected key moment**. Pause at 28.600 s. Tactical View has 204 padded XY records. Orientation View has 510 padded Pose records and an orientation layer. Requested and effective clocks match for XY 296 and Pose 740.
3. **S07 · Pose.** In Regional Pose View apply **Central third**. Verify x from −17.5 to 17.5 m and y from −34 to 34 m. In Individual Analysis at Pose 740, Walid Shour (287934) was detected with 29/29 original joints and a 29-point 3D trace. M. Freke (50999) was extrapolated with 0/29. The plot explicitly reported absent joints and had zero traces.
4. **S08 · Closing.** Return to Tactical View. The episode, candidate A, paused clock, exact references and all four loaded IDs persisted.

Two presentation details matter. The [context label](../src/defensive_intelligence/evidence_ui.py) says “catalog unavailable” when there is no saved pin. The official row remains active. The [earlier-listing warning](../src/defensive_intelligence/workbench_ui.py) concerns preliminary inventory after context changes. Check the verified loaded rows and refresh the listing if needed.

These are descriptive observations. Timing at one instant cannot establish general synchronization. Orientation cannot establish gaze, attention, intent or decision quality. Missing joints cannot establish poor performance. No tactical effectiveness or formal hypothesis was evaluated.
