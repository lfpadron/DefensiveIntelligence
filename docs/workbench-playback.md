# Shared playback and source resolution

Requested time is integer microseconds plus period. Indexed descriptors supply
original source clocks and separate frame IDs. Exactly one record at that clock
is available; duplicates/conflicting intervals are rejected. Cross-product exact
association additionally requires `5 * xy_frame == 2 * pose_frame`. Equal clocks
with incompatible frame IDs are Temporal conflict. Own-source observations remain
labelled separately. No nearest neighbours, interpolation or cross-period join.

Next/Previous advances one nominal source slot: Tactical XY 0.1 s; other views
Pose 0.04 s, aligned to the first existing source clock in the authorized window.
From off-grid time it uses the strictly following/preceding slot. Gaps remain
empty. Start/End select the first/final authorized slot. Switching perspective
keeps requested time, player and region and pauses.

Play uses a monotonic wall-clock anchor and selected speed, floors elapsed time to
the active grid, skips late slots and stops at the exclusive end. A Streamlit
fragment uses a measured cadence: max(0.5 s, twice the previous panel render
duration), fixed when playback starts. The initial 0.1 s request rate overloaded
client delta updates in browser checks. This does not promise 10/25 displayed FPS.
The UI reports effective server clock updates/second and skipped nominal slots.
Browser painting is separate; no unmeasured client FPS is asserted.

The paused slider requests time on a 0.02 s grid; exact source availability is separate.
During playback a disabled live slider follows the controller. Pause before seeking.
Delayed events from the former paused slider cannot overwrite an active clock.
Playback, moment, perspective and graph actions run before rendering the panel;
a stable fragment/container and message placeholders prevent partial delta trees.
Moments and graph points can carry any original microsecond clock. Graph custom
data preserve period/domain/frame/player/result identity. Out-of-window and
cross-period selections are rejected. Anatomy point selection moves the action;
playback moves its cursor. Matrix opens the real player/anchor in Individual.
Fingerprint selects original metric anchors, never inventing individual timing
from a combined result. Go to selected key moment returns to the retained bookmark.
