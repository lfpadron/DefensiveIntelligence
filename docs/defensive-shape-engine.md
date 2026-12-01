# F3.1 engine, interface and reproducibility

## Module boundaries

| Module | Responsibility |
|---|---|
| shape_contracts | Version, units, population names, explicit fixed-team configuration |
| shape_population | Metadata identity, roles, participation and finite-point selection |
| shape_quality | Observation counts, coverage and explicit missing denominators |
| shape_geometry | Equal-weight point geometry; standard-library monotone-chain hull |
| shape_temporal | Bounded original-record analysis, interval zones and continuity |
| shape_summaries | Descriptive statistics/linear percentiles and selection sensitivity |
| shape_runtime | Four-source verification, existing index, historical snapshot, external derivatives |
| shape_graphics | Existing pitch SVG conventions and temporal Plotly display only |
| shape_exports | Selected-interval CSV/JSON/SVG and checksum manifest |
| shape_ui | Native English Streamlit controls and explicit Calculate action |

The calculation modules do not import Streamlit. Existing F1/F2 analytical engines
are unchanged. The runtime imports the existing provenance helper and shared
episode resolver; importing Pose-related code does not open Pose data. Runtime IO
is confined to metadata, XY, events, phases and compatible existing derivatives.

## Access and caching

Preparation verifies SHA-256/Git-blob expectations and immutable revisions for
the four existing inputs. It opens the completed XY index directly with
`TrackingAccess`, validating identity, checksum and SQLite integrity. No builder
fallback exists: a missing/invalid index requires preparation through the existing
F2 workflow. Initial source fingerprinting is separate from episode calculation.

The shared `EpisodeSelection` retains explicit XY/pose frame domains, original
period, half-open frames, original timestamps and before/after seconds. F3.1
requires XY-domain selections; it never silently reinterprets a Pose frame ID.
The same existing resolver checks anchors, phase identity, clock/frame agreement,
source extent and padded bounds. No nearest-time association or interpolation is
introduced. Original record ordinal distinguishes repeated identifiers.

Only the selected bounded sequence is read using offsets (at most 6,001 original
XY records). Raw replay caching remains bounded at 512 records. Results retain
all four populations and per-player/pair data. Derived JSON has a 128 MiB operational
limit; an oversized selection raises an explicit error and is not published as a
complete result. This limit is not a scientific sufficiency criterion. Memory use
for long intervals is not a streaming guarantee; select shorter intervals if needed.

External directories, relative to `DI_DATA_DIR` or the normal user cache:

- `derived/defensive-shape/<identity>/analysis.json` and `manifest.json`.
- `derived/defensive-shape-exports/<export-identity>/` for explicit exports.
- `derived/shape-validation/<run>/` for reproducible reference validation evidence.

Identity includes all four source hashes/revisions, match/period/selection/margins,
analyzed-team mode and chosen ID, the four populations, engine version, and hashes
of implementation/shared-contract modules. Disk reuse verifies a completion receipt
and output checksum. Source stamps are checked before use. In-memory reuse and
visual controls do not reread XY payloads or rerun geometry. Changed visual options
never affect analytical identity; a different population view uses its separately
computed result. Changed scientific selection/configuration hides stale results
until Calculate is pressed. Export identity also records selected frame/population/layers.

The historical F2.3 catalog snapshot is checksum verified and matched against the
four current XY/context source hashes/revisions. Its Pose information is historical,
not reverified by F3.1; SCI-008 remains explicit. Without a compatible snapshot,
official phases/events are still available but historical coverage is unknown.
Existing F1.2/F1.3 summaries are reused without rerunning analyses. An XY-only catalog
session leaves Pose handoff disabled; the ordinary F2.3 opening retains its original
explicit all-product verification and is outside F3.1's no-Pose workflow.

## Display and navigation

The third main view is `3 · Defensive Intelligence`. Only the active secondary view
executes; Breakdown/Recovery/Readiness are future placeholders. There is one match
selector. Catalog `Open Defensive Shape` shares episode/margins; back navigation
preserves filters. Direct custom intervals must provide original XY frames and
timestamps in one period. No episode-wide batch calculation starts automatically.

Spatial SVG reuses the Match Replay pitch and y=-y display convention. Metrics
always use unchanged original metre coordinates. Detected circles, extrapolated
dashed squares and unknown diamonds remain distinct. Layers never fabricate absent
geometry; a degenerate hull has valid area zero but no polygon perimeter. SVG is
displayed with native `st.image`, matching replay, and exported unchanged.

Only the selected temporal family renders. Frame/ordinal discontinuity, clocks
other than consecutive 0.1-second observations, missing times and unavailable
metrics break lines. Visual bins of 0.5/1/2/5/10 seconds average actual observations
within each contiguous valid segment and retain the original calculation. Selecting
an aggregate uses its first original frame; hover shows count and frame range.
Native Plotly point selection updates the shared spatial/temporal frame cursor.
The amber cursor and official start/end markers remain separate. No playback FPS
claim is made; F2.1/F2.2 throughput is unchanged.

Context shows official phase candidates, original event intervals/endpoint warnings,
delivered finite EPV/pressure availability and independent possession sources.
An event interior is a candidate, not certified activity. Signals are never filled
across time, OBE coordinates are not used and no geometry–EPV model is fitted.

## Export schema

`defensive-shape-by-frame.csv` has one row per original record/population and 23
metrics with status and denominator columns. `defensive-shape-by-player.csv` uses
`record_type=player` for radial/nearest/ball values and `unordered_pair` for unique
pair distances. IDs preserve all distance ties. Empty populations create no player
or pair records; their frame and quality records remain present.

`defensive-shape-observation-quality.csv` carries all counts/flags/denominators;
`defensive-shape-sensitivity.csv` carries all-valid/detected values and signed,
absolute and relative differences. `defensive-shape-summary.json` contains descriptive
statistics for all/before/official/after. `defensive-shape-configuration.json` binds
units, provenance, selection, semantics and implementation hashes. `manifest.json`
hashes every output; `defensive-shape-selected-frame.svg` is the chosen static view.
No original source is an export destination. CSV blanks mean unavailable, never zero.

## Validation commands

Run offline tests with `python -m pytest -q`; the fixture suite blocks network access.
`python scripts/validate_shape.py <match_id> <external-output-directory>` performs
the authorized reference cases and independent supporting-edge mathematics. Its
explicit reference phase IDs are validation parameters, not application constants.
It blocks downloads, index builders, historical analyzers and Pose/archive reads.

Start a separate localhost Streamlit instance with `--server.enableAgentApi=true`
for `python scripts/validate_shape_agent.py <url> <match_id> <external-output-directory>`.
The flag is not part of production configuration. Review server logs and perform
browser rendering/point-selection checks as well. Unit/AppTest success alone does
not establish that a browser rendered an SVG or processed a chart click.
