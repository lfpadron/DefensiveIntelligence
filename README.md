# Defensive Intelligence

**Luis Fernando Padrón | PySport Analytics Cup — Defensive Positioning**

*Discover the game. Understand the evidence. Teach the game.*

## Purpose

How can tracking and body pose data help us understand defense without overstating what was observed?

Defensive Intelligence is a local Python/Streamlit prototype for research and coaching. It connects collective defensive organization with individual orientation, posture, and movement using only SkillCorner Open Data. Analysts can switch perspectives on a shared timeline and check the quality and provenance of the observations.

## Video demonstration

The three-minute video follows one transition. **Foundation (S01)** checks available observations. **Orientation (S06)** shows body orientation at a candidate peak. **Pose (S07)** compares two players at that instant. **Closing (S08)** returns to the tactical view.

## Data and reproducibility

Follow the [Evaluator Reproduction Guide](docs/evaluator/Defensive_Intelligence_Reproduction_Guide_V02_EN.xlsx) to check the observations. The guide adds **S02** to share the episode before S06 and S07. S02 is outside the video.

Use Brisbane Roar vs. Perth Glory, December 21, 2024, match **1925299**, period **1**, official phase **4** (`defending_transition`), with two seconds before and three seconds after.

- [SkillCorner Open Data](https://github.com/SkillCorner/opendata/tree/4340d274572876239c154c90bc507a9b3250a656) supplies match metadata, extrapolated XY tracking, dynamic events, official phases, and the pose sample.
- [SkillCorner Body Pose](https://huggingface.co/datasets/SkillCorner/opendata-bodypose/tree/a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a) supplies `raw/1925299.jsonl.zip` (623,408,231 bytes, approximately 3.35 GB uncompressed).

The archive’s SHA-256 is `0415665098d594fb5681815000f7a6312037788a3237910a9f41bb8de5c336a0`.

Data, indexes and analyses stay outside the repository in `~/.cache/defensive-intelligence`. To change locations, set `DI_DATA_DIR` before launch. See the [reference configuration and checksums](results-RC-001.md#reference-configuration).

## Run in a clean environment

Open the repository root. Install Python 3.12+ with `venv` and `pip` or `ensurepip`. Check `py -3 --version` on Windows or `python3 --version` on macOS/Linux. Both launchers create `.venv` and install `requirements.txt`, including Streamlit 1.67.0, pandas 2.3.3 and Plotly 6.9.0. Packages, catalog metadata and downloads typically require internet access.

Run `.\run.bat` in Windows PowerShell or `bash run.sh` on macOS/Linux. Open the printed URL, usually `http://localhost:8501`. The owner confirmed clean installation and acquisition on a separate Windows computer. Bash received code review only.

### Check the sources (S01)

An empty cache triggers a catalog request. If offline, reconnect and choose **Refresh online catalog**. In **F1 · Data Quality Inspector**, select 1925299. Check **Match Catalog → Catalog audit and eligibility** and **Data Integrity**. Select **Eco** in **SB.3 · Resource settings**. Refresh follows GitHub `master`. Pose preparation resolves the manifest’s Hub reference. Compare both commits with the links above. Stop on any mismatch.

### Prepare missing inputs only

No environment variables are required. [Configured restrictions](docs/data-integrity.md#interactive-downloads) still apply. For each file, select **Download** and review the match, file, size, source revision, and external destination in **Confirm download**. **Confirm** starts that transfer only. **Cancel** or closing the dialog leaves the file untouched.

1. In **F1.E · Data Explorer**, use **Dataset to inspect** to download match metadata, phases, and the official pose sample separately.
2. In **F1.2 · Tracking Quality**, choose **Prepare XY download**, check the checksum and revision, then **Download XY**. In **F1.3 · Contextual Quality**, select **Download contextual events CSV**.
3. With all five inputs local, open **F1.4 · Body Pose Quality**. Select `sample` and **Analyze Body Pose quality**. After approval in this session, choose **Prepare Body Pose download**, check the revision and hash, then **Download Body Pose**. Keep the originals and provenance receipts.
4. For independent regeneration, follow the [offline procedure](docs/reproducibility-verification.md) before building indexes. For interactive replay, use **F2.1 · Match Replay** → **Open local replay** and **F2.2 · Body Pose Explorer** → `full` → **Prepare local pose cache** if missing → **Open prepared Body Pose**. Allow at least 1.9 GB free after downloading.

### Open the reference episode

1. In SB.3, set **Episode catalog pin** to the entry ending in `84b3ca20f03d/b6f0bd038468` for historical replay. With no saved catalog, use **Automatic**. In **F2.3 · Tactical Episode Explorer**, choose **Open catalog for Defensive Shape**, filter **Defensive transitions**, select **Phase 4 · P1 · 00:27.1**, and set **Seconds before** to 2 and **Seconds after** to 3.
2. With matching provenance and integer episode margins, the offline procedure reproduced four analysis IDs and both candidates. Floating-point margins can change IDs. Compare configurations and observations. Use the guide for missing results.
3. In the episode summary choose **Open Tactical Workbench**. In **SB.4**, choose `full` → **Open existing Pose window**. Check Brisbane Roar FC (1802) and `outfield`. Choose **List existing Workbench results**, select your four compatible results, then **Load chosen Workbench evidence**. Check all four rows in **Load verification**.
4. Choose the first interval, 00:27.1–00:29.0 (reference `dbc-4aa6770cf81071d0`), **Representative peak** at 28.6 s, then **Go to selected key moment**. Stay paused.

| Reference check | Expected |
|---|---|
| Shape / Breakdown | `2cb038be6be5` / `e98a877b01ae` |
| Recovery / Readiness | `f44726194d69` / `aaf8d81d94c1` |
| Padded episode | 204 XY / 510 Pose observations |
| Peak | 28.600 s, XY 296 and Pose 740, both exact |
| Individual Analysis | Walid Shour 29/29 detected joints, M. Freke 0/29 and extrapolated |

Switch **Perspective** to **Orientation View** (S06), then **Regional Pose View** (S07). In **F3.5B.6**, select **Central third** → **Apply region preset**. Switch to **Individual Analysis** and choose each **Workbench player**. Return to **Tactical View** (S08) and check the same candidate and clock.

## Interpretation and limitations

The joint contrast describes observation availability. An extrapolated position does not establish joint detection. Missing observations cannot establish poor performance. Orientation cannot establish gaze, attention, intention, or decision quality. Structural changes alone cannot establish tactical errors. Exact timing applies only where verified. [SCI-008](docs/scientific-issues.md) remains open (sample phase declared 406, observed 397). Match eligibility is unverified. Historical compatibility provides no scientific validation. The protocol remains a draft and formal hypotheses remain untested.

## License

The [MIT license](LICENSE.md) covers the original project software. SkillCorner data and third-party components retain their respective terms.
