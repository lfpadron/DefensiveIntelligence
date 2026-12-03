# Shared Workbench State — 1.0.0

`workbench_state.WorkbenchState` is independent of Streamlit, Plotly and scientific
engines. `plain()` is JSON-safe. Construction validates interval, period,
perspective and finite positive-area region. Restoring a serialized state pauses
playback and resolves source references anew.

| Fields | Meaning |
|---|---|
| schema_version | Presentation contract, 1.0.0 |
| selection | Match, period, official phase, original domain/frame/time bounds, margins |
| candidate, key_moment | Explicit candidate and moment with uncertainty/censoring/provenance |
| requested_us | Integer requested clock microseconds in the authorized interval |
| source_references | Separate XY/Pose period, frame, ordinal, effective clock, status/reason |
| playing, speed | Shared controller; 0.25/0.5/1/2/4 times source time |
| perspective, player_id, region | Active view, original player, inclusive original XY rectangle |
| zoom_region, camera, camera_revision | Viewport and reset choices |
| interaction | Explicit Select region / Select player gesture mode |
| layers, metric | Visual overlays and existing contextual metric |
| result_identities, quality_references | Explicit historical identities and compatibility evidence |
| origin | Originating view and original episode/margins |

The interval derives from selection, not an independent competing clock. Source
references come from existing indexed descriptors. No universal frame, nearest
substitution or cross-period join exists. Source-exclusive/conflicting observations
remain explicit. Session ownership is `_workbenches[match_id]`; common
`_episode_selections` remains the shared episode contract. Originating engine
models keep their parameters. Presentation choices never enter scientific hashes.

F6 can consume serialized state later; synchronization and stories are not implemented.
Future retention policy must distinguish originals, historical analyses, disposable
presentation references and user-valued exports, with explicit deployment budgets,
pins, dependency reachability and audit. TECH-005 remains open; no automatic deletion.
