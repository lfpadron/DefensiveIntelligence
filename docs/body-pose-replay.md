# Body Pose replay engine and views

F2.2 uses local SkillCorner metadata and Body Pose sample/full. Local XY, phases,
events and compatible F1.2–F1.4 reports provide context. Missing XY does not disable
independent pose. No download or quality reanalysis occurs when opening or using
the explorer. Source revisions and integrity must be verified on explicit open.
Historical report summaries are reused only with compatible hashes/revisions and
their recorded checksums. A missing compatible report remains visibly unavailable.

The independent `PoseEngine` returns original frame, period, clock, player ID,
metadata team, **Body Pose XY**, detection flag, all 29 named joints and provider
error estimates. Unknown joint keys remain in structured records. Missing container,
null container, missing key, invalid XYZ and missing/invalid error are separate.
Geometry requires finite XYZ but a high error estimate never removes a joint.
Raw frame bytes remain available in the persistent cache.

## Synchronization

The only nominal shared grid is `2 * pose_frame == 5 * tracking_frame`, every
200 ms. Verification also requires the same match, assigned period, unique frame
identity and exactly equal original microsecond clocks. Per-player comparison
requires a unique matching player identity. Duplicate identities and clock
conflicts are explicit; missing clocks cannot establish simultaneous observations.

Statuses are `pose_only`, `nominal_unverified`, `verified`, `conflict` and
`unavailable`. There is no nearest-frame match or interpolation. Independently
generated positions and flags remain separate even when time is verified. The
overlay uses yellow crosses and only verified per-player references. The ball in
pose views is labelled **Body Pose**. Pose XY is never replaced by XY tracking.

Phase membership uses the rational half-open comparison
`5 * phase_start <= 2 * pose_frame < 5 * phase_end`, within the same period.
Original 10 Hz phase boundaries are labelled as such and never used as 25 Hz IDs.
The filename's phase label is not used as a join key. SCI-008 remains open.

## Navigation and playback

One global match selector and conditional secondary views remain. Only the active
view renders. Prepared engines, filters, selected frame and display settings remain
in session state per match/source. Leaving a replay pauses it. Each product keeps
its last period/time/phase reference. **Use shared XY time / Body Pose time** maps
only a unique exact period/clock; an unavailable mapping is reported and independent
selection remains possible. Frame IDs are never copied between products.

Both explorers also consume a match-scoped external episode through common app
state, retaining their own grids and explicit margins. See the receiving
[contract and indexed resolution](episode-selection.md). No episode catalogue or
tactical filters are included.

The pose explorer has Collective, Individual 3D and Motion sequence views. Choose
period and a time, phase or frame interval; controls include first/last, ±1,
configurable steps, frame jump, play/pause and speed. Playback is a nonblocking
fragment, nominal source 25 Hz with measured server updates and skipped records.
It selects original observations and does not promise 25 rendered FPS. Gaps remain
in original timestamps. Motion overlays sample an explicitly selected interval,
show each selected clock and use increasing opacity. Postures are never joined
across time, including missing joints or absent players.

Team/player filters, labels, pitch zoom, explicit 180° view rotation, joints,
segments, ball, verified XY reference and error colours are optional. Error
thresholds are visual review scenarios. No tactical metric, automatic joint
deletion, body orientation, gaze or smoothing is implemented.

## Exports

Explicit preparation exports collective SVG, individual XZ SVG when one player
is selected, selected-frame joint CSV/JSON, selected sequence JSONL and provenance
metadata/manifest. Plotly's browser toolbar can save a static 3D PNG. No Kaleido,
external rendering service, video or GIF is required. Joint numeric exports use
Decimal serialization to retain source precision; JSONL uses original complete
frame bytes (a final newline may be appended). Sequence exports contain **all
players in each explicitly selected frame**, as labelled before export. Joint
exports follow current filters. Maximum 1,501 records and 64 MiB raw selected data.

All files are external. Metadata includes match/player/period/frame/time, units,
provider estimates, hashes/revisions, view configuration, visual transforms and
Unverified eligibility. Source coordinate values are never transformed in tables
or structured exports. Prepared downloads are snapshots, not live changing files.
