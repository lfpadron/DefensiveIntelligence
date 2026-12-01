# Shared external episode selection — F2.2 preparation

This receiving contract is shared by Match Replay and Body Pose Explorer.
The 30 November 2026 follow-up explicitly authorizes a visible **Key moments**
picker over delivered official phases/events with default margins of 5 seconds.
It uses this contract; it does not infer importance, discover tactical episodes,
or change analytical calculations. F2.3 now uses this unchanged contract from the
[official phase catalogue](tactical-episodes.md), with explicit indexed handoffs.

`episode_selection.EpisodeSelection` accepts a JSON-compatible dictionary with:

| Field | Contract |
|---|---|
| `match_id` | Decimal identifier string; must match the opened engine |
| `period` | Assigned original period, integer 1–5 |
| `phase_id` | Original phase `index`, integer or null when unavailable |
| `frame_domain` | Required `xy` (10 Hz) or `pose` (25 Hz) |
| `start_frame`, `end_frame` | Nonnegative original identifiers; half-open `[start, end)`, or equal for a point event with padding |
| `start_timestamp`, `end_timestamp` | Original match clocks, MM:SS or HH:MM:SS, ordered within the period; equal only for a padded point event |
| `seconds_before`, `seconds_after` | Optional nonnegative finite seconds, default zero |

Publish using `publish_episode(st.session_state, selection)` **before rendering
widgets or inside a callback**. It selects the match and stores the payload in
`_episode_selections[match_id]`. Both explorers consume it when explicitly opened.
The same-match picker may publish during rendering because it does not change
the already-rendered match widget. Point events retain their original equal
boundaries and select only the padded temporal window; no artificial duration
is added. No data or engine is downloaded or opened implicitly. `clear_episode(state,
match_id)` and the visible **Release shared episode** button remove the shared
constraint; independent explorer controls then return.

Selections are validated and tokened. Changing the selection pauses playback,
updates the bounded indexed rows and invalidates prepared exports. Each explorer
retains its own frame identifiers. Exports include the original selection,
resolved target domain, interval bounds, verification status and warnings.
Existing per-product exact-time handoff remains available outside an episode.

## Indexed resolution and integrity

Intervals use the existing frame/time indexes. For conversion, a boundary is
`ceil(frame * target_rate / source_rate)`. This selects original observations
inside a rational interval; it does **not** make the first XY/pose frames
simultaneous. Exact observation synchronization still requires `2P = 5T`, equal
period and clock, and unique identities, using the existing replay mechanism.

When the source index is available, original endpoint frames must be unique and
their clocks must match the supplied timestamps. Missing endpoints/clocks are
explicitly unverified. A prepared pose index can verify a pose-domain selection
received by XY; an unavailable index is not built automatically. If one becomes
available later, its reference triggers resolution again. Changed source files
invalidate the reference. Source-domain verification and target-domain selection
are recorded separately.

Known target clocks must lie inside the original interval. A known phase must
overlap the episode within the same period; ambiguous or invalid phase identity
fails. An unavailable phase is reported, never invented. Padding queries original
clocks within the same period, with the lower clock clipped at zero, and checks
that no base observations are lost. Missing base clocks prevent padding. Missing
observations are not filled, and an empty interval remains empty.

Both source and converted bounds must fit the integer index representation.
Existing query/export bounds apply: pose 1,501 records, XY 6,001 records. Oversized
selections fail explicitly rather than silently returning a preview. There is no
archive rescan or F1 quality recomputation during resolution or view changes.

The offline tests cover both frame domains, rational boundaries, overlap between
period clocks, padding, inconsistent inputs, unavailable references, capacity
limits, common state, release and exported metadata. Real phase-4 validation and
its provenance are recorded in `results-F2.2.md` and external JSON evidence.
