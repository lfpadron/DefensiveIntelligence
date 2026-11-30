# Match replay engine and application state

`open_replay` verifies local match/XY/events/phases against provenance at one
source revision, then prepares indexed access. No download function is called.
`ReplayEngine.state` supplies original identity, clock, XY and detection flags,
metadata labels/teams, ball, separate tracking/phase possession, contextual
associations, quality warnings and source hashes. A 512-record LRU bounds decoded
tracking payloads; selected-sequence descriptors have a 6,001-record limit.
The complete match is never loaded into memory for playback.

Small CSVs are parsed once using the bounded F1.3 CSV contract. Half-open phase
joins reuse `PhaseIndex`. Event interval lookup uses sorted starts and prefix
maximum ends, scoped to period. Exact start/end associations retain clock
conflicts. Interior observations are labelled **interior candidates**: the F1.3
contract does not certify inclusive active-state semantics for all event types.
Unknown/ambiguous phase associations remain visible. OBE coordinates are not
copied into replay context or drawn; supplied EPV/pressure fields retain their
values and are never interpolated or recomputed.

Tracking's delivered possession object remains intact. The metadata team of a
possessing player is explicitly identified as inferred. The phase possession
team is separate, including disagreement. A missing player or ball is not carried
forward. Quality counts refer to this frame, before visual filtering. Compatible
F1.2/F1.3 reports are reused by input hashes, not recomputed. F1.3 report checksums
are checked against its completed manifest. Legacy F1.2 has no historical output
checksum: the current report hash is recorded with that limitation.

Trails use only existing consecutive observations in a 0.1–10 s window. Adjacent
source ordinals, adjacent byte ranges, frame difference one, same period and a
clock increment of 80–120 ms are all required. A missing entity, duplicate player
ID, missing/invalid XY, empty frame, gap, backward clock or blank line breaks a
segment. Only the latest continuous trail ending at a currently available entity
is shown; a currently missing entity has no residual trail. The tolerance only decides whether to connect two observations; it
does not correct timestamps. Detected, extrapolated, mixed and unknown segments
have different line styles. Turning extrapolations off hides corresponding
players and trail segments but does not redefine team completeness.

`Playback` uses elapsed monotonic time to select an existing sequence position
at nominal 10 records/s times user speed. It skips display records when rendering
lags; never creates coordinates. Original gaps appear as clock/frame jumps.
This is record-based playback, not a continuous reconstructed match clock.
Streamlit fragments request updates every 0.2 s while playing. Pause, seeking,
sequence changes, tab changes and match changes stop playback without blocking
loops. Data rate, measured server-update rate, visible-browser observations and
SVG generation cost are different measurements; see the execution report.

The thin `app.py` calls `app_ui`; `quality_ui` contains extracted F0/F1.1 views,
and existing F1 UI renderers are reused. `st.segmented_control` plus conditional
dispatch executes one view. `st.tabs` normally executes all bodies; that is
unsuitable for heavy reports. `st.navigation` is suitable for pages but adds a
different routing model to this existing single shared-selector app. No navigation
library was introduced. See official [segmented controls](https://docs.streamlit.io/develop/api-reference/widgets/st.segmented_control)
and [fragments](https://docs.streamlit.io/develop/api-reference/execution-flow/st.fragment).

`ui_state` keeps widget values outside widget lifecycle, scoped by view, match,
explicit key, options and range. The dataset selector is shared between Explorer
and Integrity. Results are remembered by match. Replay models retain engine,
frame, sequence signature, configuration and exports. Changing a sequence resets
its cursor; returning to the unchanged view restores it. Navigation is session
state, not persistence across browser reloads/server restarts. No disk source is
changed by switching a tab; changing input stamps invalidates a prepared replay.

Exports go to `derived/replay-exports/<UUID>/`: frame SVG, CSV of original player
and ball values, bounded original sequence JSON, metadata and a manifest written
last. A missing ball gets an explicit unavailable CSV row. Metadata includes
match/period/frames/timestamps, units, coordinate convention, sources/hashes,
visual options, report references and Unverified eligibility. A failed export
has no completion manifest. SVG rotation/filtering never changes CSV/JSON values.
No video/GIF, Body Pose replay or tactical metrics are included.
