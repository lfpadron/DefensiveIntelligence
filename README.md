# Defensive Intelligence

**Luis Fernando Padrón | PySport Analytics Cup — Defensive Positioning**

*Discover the game. Understand the evidence. Teach the game.*

## Purpose

How can tracking and body pose data help us understand defense without overstating what was observed?

Defensive Intelligence is a local Python/Streamlit research and coaching prototype that connects collective defensive organization with individual body orientation, posture, and movement. It uses SkillCorner Open Data exclusively. Analysts can inspect a selected defensive episode, switch perspectives on a shared timeline, and assess the quality and provenance of the supporting observations.

The same analytical foundation supports scientific inquiry and coaching discussions. A missing observation is not a player error, and an extrapolated position is not a detected joint.

## Video demonstration

The three-minute video covers four scenes:

- **Foundation:** match catalog, data availability, and observation quality.
- **Orientation:** tactical replay and body orientation within a selected defensive transition.
- **Pose:** regional inspection and individual 3D skeletons, contrasting available and missing joints.
- **Closing:** a shared evidence base for scientists, coaches, and eventually players.

## Data and reproducibility

The demonstration uses Brisbane Roar vs. Perth Glory, December 21, 2024, match **1925299**, first-half official phase **4** (defending transition), with two seconds before and three seconds after the phase.

Original sources:

- [SkillCorner Open Data](https://github.com/SkillCorner/opendata/tree/4340d274572876239c154c90bc507a9b3250a656): match metadata, extrapolated XY tracking, dynamic events, official phases, and pose sample.
- [SkillCorner Body Pose](https://huggingface.co/datasets/SkillCorner/opendata-bodypose/tree/a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a): `raw/1925299.jsonl.zip` (623,408,231 bytes; approximately 3.35 GB uncompressed).

Body Pose archive SHA-256: `0415665098d594fb5681815000f7a6312037788a3237910a9f41bb8de5c336a0`.

Verify these source revisions before comparing results. Store sporting data and derived files outside the repository; the default cache is `~/.cache/defensive-intelligence`, configurable through `DI_DATA_DIR`.

## Run in a clean environment

Download or clone the submission repository and open its root directory. Install Python 3.12 or later with `venv` and `pip` (or `ensurepip`). Internet access is needed for initial package installation and any necessary data acquisition. The launchers create an isolated environment and install dependencies from `requirements.txt` (including Streamlit 1.67.0, pandas 2.3.3, and Plotly 6.9.0).

Windows (PowerShell):

```powershell
.\run.bat
```

macOS/Linux (Bash):

```bash
bash run.sh
```

Open the URL printed by the launcher, normally `http://localhost:8501`. Windows was verified during development; the macOS/Linux launchers are intended support, not independently validated here.

### Prepare the reference data if the cache is empty

Select match 1925299 in **F1 · Data Quality Inspector**. Refresh the catalog if necessary, verifying its revision. In **F1.E · Data Explorer**, obtain match metadata, phases, and the official pose sample. Use the dedicated acquisition workflows:

- **F1.2 · Tracking Quality:** Prepare XY download → Download confirmed XY.
- **F1.3 · Contextual Quality:** Download contextual events CSV.
- **F1.4 · Body Pose Quality:** inspect and validate the sample, then use Prepare Body Pose download → Download confirmed Body Pose after the required confirmations.

In **F2.1 · Match Replay**, open local replay. In **F2.2 · Body Pose Explorer**, select `full`, use Prepare local pose cache if needed, then Open prepared Body Pose. Allow time and disk space for indexing. Do not rebuild valid indexes or alter source files. If acquisition is blocked or revisions differ, stop rather than silently substituting data.

### Reproduce the episode and supporting evidence

1. Set the resource profile to Eco. In **F2.3 · Tactical Episode Explorer**, open the local catalog, filter Defensive transitions (2), select Phase 4, P1, 00:27.1, and set Seconds before/after to 2/3. Open in Match Replay to share the selection. The historical catalog pin ends in `84b3ca20f03d/b6f0bd038468`.
2. Open Defensive Episode Intelligence, choose Brisbane Roar FC (1802), population `outfield`, and list saved episode results. The four reference result prefixes are listed below. Existing results must be compatible with the current selection, not merely present in the cache.
3. If regenerating rather than reusing the historical results, execute the individual engines explicitly. Use Phase defending team for Shape; for Breakdown use all 16 indicators, ANY, a fixed one-second pre-phase reference, relative increase >20%, 0.5-second persistence, at least two reference frames and 80% nominal coverage. For Recovery use both candidates, original triggering indicators, symmetric ±10% relative band, ALL, 0.5-second persistence and five seconds from each peak. Readiness uses full Body Pose, official phase start (XY 281), and a 2/3-second window. Preserve all remaining configuration values from the saved analysis manifests; the reference configurations and compatibility checks are documented in [F3.2](results-F3.2.md), [F3.3](results-F3.3.md), [F3.4](results-F3.4.md), and [UAT-002](docs/uat-002-manual-validation-reference.md).
4. From the episode summary, Open Tactical Workbench. In SB.4, select full Body Pose, Open existing Pose window, population outfield, and List existing Workbench results. Select the four compatible results and Load chosen Workbench evidence. Select candidate `dbc-4aa6770cf81071d0` and Representative peak (28.6s), then Go to selected key moment.

| Reference check | Expected |
|---|---|
| Historical Shape / Breakdown | `2cb038be6be5` / `e98a877b01ae` |
| Historical Recovery / Readiness | `f44726194d69` / `aaf8d81d94c1` |
| Padded episode | 204 XY / 510 Pose observations |
| Peak | 28.600 s; XY 296; Pose 740, exact associations |
| Individual Analysis | Walid Shour: 29/29 detected joints; M. Freke: 0/29, extrapolated status |

Switch Perspective from Tactical View to Orientation View, Regional Pose View (apply Central third), then Individual Analysis. Choose each player at the same instant.

## Interpretation and limitations

The demonstrated joint contrast shows observation availability, not player ability. Orientation is not gaze or intent. Exact temporal correspondence at one instant does not establish correspondence at every frame. SCI-008 documents a sample phase-reference discrepancy. Match eligibility remains unverified; formal research hypotheses have not been tested.

The demonstrated route was validated with prepared local evidence. Exact cold-cache regeneration of every historical result has not yet been independently verified; the saved analysis manifests are necessary for identity-level reproduction. See [UAT-002](results-UAT-002.md) for the observed checks and remaining limitations.

## License

Project code: [MIT](LICENSE.md). SkillCorner data and third-party components retain their respective terms.
