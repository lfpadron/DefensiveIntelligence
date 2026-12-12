# UX-004 — Manual validation reference

Updated 2026-12-11 from application baseline `bd7b06a`. UX-004 builds on UX-003 and FIX-001.
Earlier coverage statements below describe their original checks. For the current scope see
[UX-004 results](../results-UX-004.md), the [V03 test delta](ux-004-validation-delta.csv),
[browser observations](evidence/ux-004/ui-observations.json) [server route](evidence/ux-004/api-route.json) and [direct Workbench route](evidence/ux-004/api-workbench-direct.json).
Use the existing local match **1925299**. No sporting downloads, index preparation,
new analytical runs or scientific experiments are part of these instructions.
The [inventory](ui-navigation-inventory.md) gives every control's ID, exact source,
range, default, conditional visibility, existing key and verification status.
The [automation reference](ui-automation-reference.md) explains readiness and selectors.

## V03 preparation and restoration

Wait for each rerun and check the new heading or notice before continuing.
Use `Expand sidebar` when needed. In Workbench, the match and navigation controls
move to the sidebar. Record an unavailable prerequisite and stop the affected case
if the saved source or result is missing. Keep all human V02 verdicts separate.
Run T21 before T14–T20. Use R0 again after changing episode or margins.

### R0 — Choose and share the reference episode

1. Choose `Select match` → `2024-12-21 · Brisbane FC vs Perth Glory [1925299]`.
   In `SB.3 · Resource settings` set `Resource profile` → `Eco`, then
   `Episode catalog pin` → `Catalog 06 · Official phases · #84b3ca20f03d/b6f0bd038468`.
   Check the identity suffix. An intentional pin change can release session references.
2. Choose `Workspace` → `F2 · Match Replay, Body Pose & Tactical Explorer` →
   `Explorer view` → `F2.3 · Tactical Episode Explorer — F2.3`.
   Click `Open catalog for Defensive Shape` if the catalog is closed.
   Use `Reset filters` inside `F2.3.2.1 · Advanced filters (optional)` only if needed.
3. Under `F2.3.2 · Official SkillCorner Phases` set `Quick filter` → `Defensive transitions (2)`,
   `Sort episodes` → `Chronology`, `Descending order` off, `Rows per page` → `25`,
   `Catalog page` → `1`. Set `Select episode` → `Phase 4 · P1 · 00:27.1 · defending_transition`.
4. In `F2.3.3 · Episode Summary`, set `Seconds before` → `2` and `Seconds after` → `3`.
   Check `Selected locally`, episode `1925299:p1:phase4:row5`, XY [281, 435),
   00:27.1–00:42.5. The padded interval is [25.1, 45.5) seconds.
   A fresh session shows `No shared episode available`. Direct F3 navigation explains
   how to return. Editing these selectors alone leaves any shared interval intact.
5. Click `Open in Match Replay`. Verify `Shared episode`, phase 4, margins 2/3s
   and 204 original XY observations. Click `Back to episode catalog` and verify
   `Published to shared analytical context`. Setting only `Seconds before` to `0`
   now shows `Shared context differs` with the previous 2/3s. Restore `2`.
   For direct R1 or R2 entry the corresponding Open button below also publishes the selection.
   The existing previous/next buttons share their own choices. The F2.M picker opens
   another interval with its own margins.

### R1 — Inspect and load existing episode results

1. In R0 click `Open Defensive Episode Intelligence`. Verify `F3 · Defensive Intelligence` →
   `F3.5A · Defensive Episode Intelligence`. Click `Open existing episode evidence`.
2. Choose `Episode analyzed team` → `Brisbane Roar FC` and `XY population context` →
   `outfield`. Verify team 1802, the R0 catalog and episode, original bounds and margins.
   Source revision prefixes are `4340d2745728` for XY, match, events, phases and sample
   and `a62e1ec1e3b8` for full Pose when present.
3. Click `List saved episode results`. Expand `F3.5A.7 · Choose executed configurations`.
   This is a preliminary listing. In `Shape executed result`, `Breakdown executed result`,
   `Recovery executed result` and `Readiness executed result`, respectively, select
   `2cb038be6be5`, `e98a877b01ae`, `f44726194d69` and `aaf8d81d94c1`.
   Compare the full keys with the table below. Leave `Episode candidate context` at `None`.
4. Click `Load selected episode results`. Read `Load verification` and check all four
   `Compatible result available` rows. A missing choice leaves compatibility unknown.
   `Result not found in listed local manifests for this match` applies only to a completed,
   empty engine listing without discovery issues. Rejected identities show reasons.
   Verify the load context again after editing controls. Prior evidence keeps its original context.
5. For T32, use `Open Tactical Episode Explorer`, set 0/3, open the same F3.5A view,
   list again and choose the same Shape prefix. Expect `Partially compatible result`
   and `Different interval`. Return to F2.3, set 2/3, select
   `Phase 50 · P1 · 09:02.8 · defending_transition`, reopen F3.5A and list again.
   Find the earlier ID in the rejection table. Expect `No authorized temporal intersection`
   and `Official episode identity differs`. Leave that listing unloaded. Repeat R0 and R1
   with phase 4 and 2/3. Reselect the four IDs explicitly if the controls were cleared.

### R2 — Enter Workbench with the same evidence

1. Click `Open Tactical Workbench` in the R0 summary or the R1 card. Confirm
   `F3.5B · Tactical Workbench`, phase 4 and margins 2/3s. Remember the entry view.
2. Expand sidebar → `SB.4 · Sources and executed results`. Select
   `Workbench Body Pose source` → `full`. Click `Open existing Pose window`.
   Choose `Metric population` → `outfield` and click `List existing Workbench results`.
   Repeat the listing when scope, population or parent identities change.
3. Use `Shape Workbench result`, `Breakdown Workbench result`, `Recovery Workbench result`
   and `Readiness Workbench result` with the same four R1 prefixes in that order.
   Click `Load chosen Workbench evidence`. Check the four load decisions and IDs.
   Choose A under `Displayed candidate`. Its complete label appears below.
4. Set `Key moment` → `[Derived] Representative peak · 28.6s · xy 296`.
   Click `Go to selected key moment`. Check `Requested 28.600s` and
   `Verified exact association` for XY 296 and Pose 740. Switch `Perspective` →
   `F3.5B.4 · Individual Analysis`, open `F3.5B.6 · Player, region and visual layers`,
   then choose `Workbench player` → `Walid Shour · 287934` or `M. Freke · 50999`.
   Test `Next frame` here for Pose 741 at 28.640s. Restore the key moment and Walid.
5. Use `Return to origin` to reach the actual entry view. `Back to Tactical Workbench`
   should retain the compatible episode, candidate, perspective, player and time.
   After an explicit release, use `Open selected Workbench episode` and repeat steps 2–4.

If `Open Defensive Shape` after a Workbench return shows a configuration change,
check `Analyzed team mode`. The historical Shape identity uses `Phase defending team`.
Restoring that mode recovered `Shape panel` without clicking `Calculate defensive shape`.
A previously retained `User-selected team` can name the same club while using a different configuration.

### Visible checks for P1, P2 and P5

| Candidate | Exact visible option | XY start / last true / first evaluated end |
|---|---|---|
| A | `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0` | 281 / 299 / 300, onset uncertain |
| B | `1H · 00:38.5–00:41.1 · dbc-a27234ef0646f746` | 395 / 420 / 421 |

From R1, `Open Defensive Breakdown` → `Select breakdown candidate` or
`Open Defensive Recovery` → `Displayed recovery candidate`. The `Breakdown candidates`
multiselect belongs to the unsubmitted form. Return via `Back to Defensive Episode Intelligence`.
Choose `Episode intelligence view` → `F3.5A.4 · Recovery` → `Fingerprint candidate`.
`Episode candidate context` in F3.5A.7 and `Displayed candidate` in SB.4 also offer `None`.
Only records already loaded into the current context can supply names and bounds.

For the F2.2 counterpart to R2, after R0 use `Explorer view` →
`F2.2 · Body Pose Explorer — F2.2`, `Body Pose source` → `full` →
`Open prepared Body Pose`. Verify 510 observations. Select `F2.2.1 · Player skeleton (3D)`,
set `Original pose frame` to `740` and click `Go to pose frame`.
Under `Individual player`, compare `Walid Shour · #8 · 287934` (29/29, detected)
and `M. Freke · #1 · 50999` (0/29, extrapolated). Both views should report 28.600s.
`Frame-wide quality` applies to the entire frame. The selected player remains selected
while stepping within this interval. Opening a new interval can initialize its own player.

For T05/T31, choose `Workspace` → `F1 · Data Quality Inspector` → `Quality view` →
`F1.4 · Body Pose Quality` → `Body Pose source` → `sample` → `Load saved Body Pose report`.
Wait for the page to settle and verify the saved report timestamp. Avoid `Analyze Body Pose quality`.
See the [report incident](../results-UX-004.md) for the additional sample run and restoration.
Open `F1.4.3 · Body Pose phase and event coverage`. The existing sample issue shows
declared phase_index 406 and observed 397. Verify `stage_a` in
`F1.4.1 · Body Pose provenance and validation` and `sample_phase_reference_difference`
in `F1.4.4 · Anatomical consistency and issues`. Use the index column, independently of phase_key.

## How to find a control

1. Select the existing `Select match` option
   `2024-12-21 · Brisbane FC vs Perth Glory [1925299]`.
2. In `Workspace`, choose the exact main label in the scenario below. In
   `Quality view`, `Explorer view` or `Defensive view`, choose its secondary label.
3. Expand the named functional section, or select the named third-level panel.
   Controls below the first viewport require scrolling. In Workbench, match and
   main/secondary navigation are in the sidebar; use `Expand sidebar` first.
4. Wait until the page is no longer running and the expected section is rendered.
   An immediate snapshot can still contain the previous heading during a rerun.
   Verify the checked option and the rendered section together. Do not click twice
   on an already selected segmented option: Streamlit can temporarily deselect it.

Only one match selector and one applicable secondary navigation group should exist
after rendering settles. Duplication during a transition is not a second persistent
selector. An exception, a persistent duplicate, an unsolicited analysis/download,
or an unrequested change of match/pin/episode is unexpected.

## Shared sidebar and historical preparation

`SB.1 · Data settings` displays the external data directory and
`Refresh online catalog`. Refresh is **NOT_VERIFIED** in UX-003: online access is
unnecessary. `SB.2 · Selected match:` shows teams, date and match ID. Neither
section is a new selector.

Expand `SB.3 · Resource settings`. Change `Resource profile` in this order:
`Balanced`, `Performance`, `Eco`. The selected value should change while scientific
parameters, existing result identities and selected episode remain unchanged.
All three options were observed and exercised. Leave `Eco` selected.

For the historical route choose `Episode catalog pin` →
`Catalog 06 · Official phases · #84b3ca20f03d/b6f0bd038468`.
This exact option existed locally during validation. The position `06` is not a
permanent identity: confirm the suffix if local catalogs change. Its full raw pin is:

```text
84b3ca20f03d1c2247512ad0d26c31e104a9a2699408bde245c184be3b13d2c0:b6f0bd038468a1716e52a641ff1d7cdd35c43be33e7fb883d044a456856a0f18
```

Changing a pin intentionally releases incompatible session references; do it before
opening the historical views. Prefix formatting itself must not cause that release.
`Release session memory` is an existing explicit release action, **not exercised**
in this validation. It does not delete original or historical files.

### Historical identities used as validation parameters

These are examples checked against actual local selector options, not application constants.

| Engine | Existing result identity | Local compatibility |
|---|---|---|
| Shape | `2cb038be6be552d3171ca03f8f35a19a4107c5e3b227e4ed30e0862d120dbf74` | Compatible result available |
| Breakdown | `e98a877b01aecf4199ca197e7c8d94aa2e4ea88af0adf431d45b4ad2aca33a4f` | Compatible result available |
| Recovery | `f44726194d69de625490c020a1177dab6afa9a543c3925c7cb64edc67cf63097` | Compatible result available |
| Readiness | `aaf8d81d94c1ba7493d91be2edb018f03654a3357e723a9065dc55bfac36691b` | Compatible result available |

The historical Breakdown uses ANY, 16 indicators, fixed 1-second reference,
relative increase 20%, persistence 0.5 seconds. Reuse the saved identity; do not
submit those parameters as a new analysis. Candidacy is descriptive geometry,
not confirmation of a tactical error.

## F1 — Quality and data discovery

Main label for all scenarios: `F1 · Data Quality Inspector`.

| Scenario / exact secondary label | Ordered actions and examples | Expected result / limitations |
|---|---|---|
| `F1.C · Match Catalog` | Read the table; expand `F1.C.1 · Catalog audit and eligibility`. `Export catalog to CSV` and `Export catalog audit (CSV)` are existing local export controls. | Source availability and local presence stay separate; eligibility stays Unverified. Main catalog observed in browser; export download not exercised. Catalog membership does not establish competition eligibility. |
| `F1.E · Data Explorer` | Set `Dataset to inspect` → `Phases of play`. Leave `Full scan: exact record count and quality metrics` unchecked. Click `Inspect selected file`. Expand `F1.E.1 · Available fields`. | Real preview: first 10 rows, 44 preview columns, 0.13 MB displayed. Records must say `Not counted (preview)`, not an invented full count. `Export preview (CSV)` saves only preview rows; download not exercised. |
| `F1.1 · Data Integrity` | Select the same `Dataset to inspect`; inspect existing local/provenance information and `F1.1.1 · File provenance`. | Server route exercised; no new quality inspection or full-file scan. `Run quality inspection` and acquisition controls are NOT_VERIFIED under UX-003. Missing source/provenance is a valid explicit state. |
| `F1.2 · Tracking Quality` | Inspect `Tracking timeline interval (seconds)` (1/5/10, initial 5). Expand `F1.2.1 · Apparent movement review thresholds`; inspect speed/acceleration thresholds. | Base controls observed. `Analyze complete XY tracking` is NOT_VERIFIED. Results, timeline and `F1.2.2 · Timeline numerators and denominators` require a session analysis and were not rerun. Existing missing-download-authorization notice does not prohibit reading local files. |
| `F1.3 · Contextual Quality` | Inspect `Contextual bin size (seconds)`, `Contextual matching tolerance (seconds)` (0.00 observed), `Event endpoint for cohort percentages` (start observed), `Transition coverage scenarios`. | Base controls observed. `Analyze contextual quality` is NOT_VERIFIED. F1.3.1 provenance, F1.3.2 Dynamic Events Inspector, F1.3.3 Phases of Play Inspector, F1.3.4 issues/performance require a session report. Do not create one for UX-003. |
| `F1.4 · Body Pose Quality` | `Body Pose source` → `sample`; click `Load saved Body Pose report`. Inspect `Skeleton quality metric`, `Skeleton error scenario (cm)`, `Body Pose period` and the match-clock window. | Existing report loaded: 309 frame records, 143637 joint observations, period 2; WARNING is an existing quality status. The schematic is an aggregate drawing, not a real player's posture. No analysis or preparation. |

In F1.4 expand `F1.4.1 · Body Pose provenance and validation`,
`F1.4.2 · Body Pose / XY synchronization`, `F1.4.3 · Body Pose phase and event coverage`,
and `F1.4.4 · Anatomical consistency and issues` to inspect saved evidence.
Their detailed widget inventory specifies dynamic filters and export templates.
The saved report's settings apply to that historical result; editing current
controls does not retroactively change it. Analysis/download buttons remain
NOT_VERIFIED. No quality metric or missing conditional field implies defensive success.

## F2.3 — Prepare and navigate an official episode

Main: `F2 · Match Replay, Body Pose & Tactical Explorer`.
Secondary: `F2.3 · Tactical Episode Explorer — F2.3`.

1. Complete shared historical preparation above. Click `Open catalog for Defensive Shape`.
   This uses the existing XY catalog/index. `Open local episode catalog` is the
   alternative existing route; do not rebuild a valid index.
2. Under `F2.3.2 · Official SkillCorner Phases`, retain `Quick filter` →
   `Defensive transitions (2)`, `Sort episodes` → `Chronology`, `Rows per page` → `25`.
   Two of 483 phases were displayed locally; counts are data-dependent, not promises
   for another catalog. `Catalog page` was `1`.
3. `Select episode` → `Phase 4 · P1 · 00:27.1 · defending_transition`.
   The raw episode is `1925299:p1:phase4:row5`.
4. Under `F2.3.3 · Episode Summary`, verify original XY `[281,435)`,
   `00:27.1–00:42.5`, duration 15.4 s. Set `Seconds before` → `2`,
   `Seconds after` → `3` for historical compatibility. Defaults are 5/5;
   original episode anchors must not become padded anchors.
5. Inspect `F2.3.3.1 · Indicators, denominators and timeline details` and
   `F2.3.4 · Catalog provenance and performance` for source bounds and historical reports.
6. Open `F2.3.2.1 · Advanced filters (optional)`. Enable `Filter Duration (seconds)`:
   `Minimum Duration (seconds)` 0.00, `Maximum Duration (seconds)` 86400.00,
   `Include unknown Duration (seconds)` checked were observed. Disable the filter again.
   A rerun can collapse an expander; reopen it rather than assuming the controls disappeared.
7. `Open Tactical Workbench` transfers this one shared selection. Other existing
   handoffs include Shape, Breakdown, Readiness, Episode Intelligence and Match Replay.

`Previous episode`, `Next episode`, `Clear episode selection`, `Reset filters`,
pagination and sorting retain their original actions. Previous is correctly disabled
on the first filtered episode. Do not use Clear/Reset while testing preservation.
`F2.3.1 · Derived Breakdown Candidates` is a separate existing-results list:
an empty session shows no candidates, not a whole-match detection. A disabled
`Open in Body Pose Explorer` before a compatible Pose runtime is opened is an
explicit availability state, not a reason to prepare or download data.

## F2.1 — Match Replay and shared moments

Main F2; secondary `F2.1 · Match Replay — F2.1`. Prerequisite: local XY, metadata,
events and phases plus the existing valid index. Click `Open local replay` if needed.
An integrated `Open Match Replay` handoff can reuse a prepared model directly.

1. Confirm the shared episode notice still has phase 4 and 2/3 margins.
2. Under `F2.M · Key moments`, inspect `Moment list` →
   `Defensive transitions & quick breaks`, `Select moment` →
   `P1 · 00:27.1–00:42.5 · Phase 4 · defending transition`.
   `Seconds before moment` / `Seconds after moment` are independently defaulted to 5.0.
   `Open selected moment` intentionally republishes those values; do not press it
   when testing preservation of historical 2/3 margins. No importance score is inferred.
3. `F2.1.1 · Visual layers and players` contains player selection, names/identifiers,
   extrapolated players, trails, ball/context/QC layers and visual rotation.
4. Exercise `+1`, `−1`, then `Play / Pause` twice; cursor moves on original records,
   playback stops at the bounded interval. These actions passed via the server API.
5. `F2.1.2 · Jump to original frame` → `Original frame number` → `Go to frame`
   uses XY IDs. `Sequence record (original order, zero based)` → `Go to record`
   is an ordinal, not a frame ID. These forms were inventoried, not submitted here.
6. Inspect `F2.1.3 · Replay provenance and performance`; `Prepare replay exports`
   is an explicit existing action, not performed by navigation formatting.

Missing frames, extrapolation and possession disagreement remain explicit. No
interpolated observation may be invented. Use the available return buttons to
return to the origin; selection and compatible settings should persist.

## F2.2 — Body Pose Explorer

Main F2; secondary `F2.2 · Body Pose Explorer — F2.2`.
Keep the shared phase 4 selection; `Body Pose source` → `full`, then
`Open prepared Body Pose`. This opens the already prepared bounded cache.
**Do not click `Prepare local pose cache`.**

The three exact `Pose view` options were exercised in the browser and server API:

| Navigation | Action | Expected observation |
|---|---|---|
| `F2.2.1 · Player skeleton (3D)` | Choose `Individual player` with joint data; drag/zoom the plot if desired. | One real skeleton, original joints only. Initial available player here: `T. Mrčela · #29 · 560989`. |
| `F2.2.2 · Full pitch` | Select the view. Use `Pose teams` / `Pose players` and display options when needed. | Collective pitch representation; source frame IDs remain Pose IDs. |
| `F2.2.3 · Player motion` | Select the view and inspect the existing bounded sequence settings. | Original postures at their original times, no filled missing joints. |

`F2.2.4 · Pose display and quality` contains markers, segments, verified XY overlay,
ball, visual centering/rotation, provider error coloring, labels, camera and zoom.
`Pose first`, `Pose − step`, `Pose −1`, `Pose play / pause`, `Pose +1`,
`Pose + step`, `Pose last` operate on the original bounded Pose sequence.
`Original pose frame` / `Go to pose frame` uses Pose IDs, never XY IDs.
`F2.2.5 · Pose provenance and performance` and
`F2.2.6 · Per-player availability and product differences` disclose availability.
Missing player joints are an expected state. The shared F2.M moment picker is the
same authoritative component as Replay, not a new independent episode selector.

## F3 — Historical analytical views

Main label: `F3 · Defensive Intelligence`. FIX-001 removes the redundant numeric decoration and trailing F3 subview IDs at the user’s request; internal option values are preserved. No engine is executed in these scenarios.

### F3.5A — Obtain compatible results before entering engine panels

Secondary `F3.5A · Defensive Episode Intelligence`.
Publish phase 4 from R0 using `Open Defensive Episode Intelligence`. Click
`Open existing episode evidence`. Choose `Brisbane Roar FC` and `outfield` before `List saved episode results`.
Expand `F3.5A.7 · Choose executed configurations`. Select the four exact identities
above in `Shape executed result`, `Breakdown executed result`, `Recovery executed result`,
`Readiness executed result`; search by the 12-character prefix and confirm
`Compatible result available`. Click `Load selected episode results`.

Verify all four load decisions in the requested context before continuing.
The following table describes the `Episode intelligence view` routes.

| Exact third-level option | Existing controls / expected result |
|---|---|
| `F3.5A.1 · Overview` | Episode anatomy, selected original observations, independent dimensions. |
| `F3.5A.2 · Shape` | Existing shape evidence on the anatomy timeline; no recalculation. |
| `F3.5A.3 · Breakdown` | Existing candidates and their original anchors; no tactical-success inference. |
| `F3.5A.4 · Recovery` | `Fingerprint candidate`, then `Fingerprint view`: `F3.5A.4.1 · Recovery Magnitude`, `.2 · Recovery Timing`, `.3 · Stability`, `.4 · Observation Quality`. `Magnitude measure` appears only for Magnitude. |
| `F3.5A.5 · Readiness` | Existing player-by-observation matrix with explicit availability. |
| `F3.5A.6 · Observation Quality & Provenance` | Existing `Shape evidence`, `Breakdown evidence`, `Recovery evidence`, `Readiness evidence` lazy expanders; labels intentionally unchanged to preserve identity. |

All six panels and four fingerprint options passed via server API. Their visual
contents are not all claimed browser-verified. Browser verification covered entry
and reuse controls; Workbench screenshots cover corresponding integrated visuals.
`F3.5A.8 · Key moments and original observations` filters listed moments and selects
original clocks. `Integrated exports and session measurements` is documentation ID
F3.5A.9; export/release actions were not executed. Use the individual `Open ...`
buttons to enter a historical engine view, then `Back to Defensive Episode Intelligence`.

### F3.1, F3.2, F3.3 and F3.4 panel routes

| Secondary / prerequisite | Exact panel options, in original order | Validation and expected outcome |
|---|---|---|
| `F3.1 · Defensive Shape`; from loaded F3.5A choose `Open Defensive Shape` | `F3.1.1 · Spatial and temporal`; `F3.1.2 · Summary`; `F3.1.3 · Observation sensitivity`; `F3.1.4 · Context and quality`; `F3.1.5 · Exports` | All server routes passed; browser base controls observed. Change displayed population, cursor, metric/layers only when needed. Exports are explicit. F3.1.6 contains provenance/performance. Do not click `Calculate defensive shape`. |
| `F3.2 · Defensive Breakdown`; `Open Defensive Breakdown` from F3.5A | `F3.2.1 · Timeline and space`; `F3.2.2 · Evidence and quality`; `F3.2.3 · Context`; `F3.2.4 · Exports` | All server routes passed, preserved original candidates. F3.2.5 lists saved analyses; F3.2.6 contains absolute thresholds; F3.2.7 is executed analysis; F3.2.8 provenance. Editing the form is not a new executed result. Do not submit `Detect breakdown candidates`. |
| `F3.3 · Defensive Recovery`; `Open Defensive Recovery` from F3.5A | `F3.3.1 · Timeline and space`; `F3.3.2 · Metrics and quality`; `F3.3.3 · Frozen reference`; `F3.3.4 · Context`; `F3.3.5 · Exports` | All server routes passed; F3.3.6 provenance. Recovery states/censoring stay historical. Do not submit new recovery, sensitivity or extended-window preparation. |
| `F3.4 · Defensive Readiness`; `Open Defensive Readiness` from F3.5A | `F3.4.1 · Orientation map`; `F3.4.2 · Individual Body Pose`; `F3.4.3 · Timeline`; `F3.4.4 · Player comparison`; `F3.4.5 · Quality and sensitivity`; `F3.4.6 · Exports` | FIX-001: all six historical-result panels and return passed in the agent API and browser. Individual Body Pose rendered Walid Shour at original Pose 653, 00:25.12, 29/29 available joints. Export controls inspected only; no new analysis or export submitted. See results-FIX-001.md. |

The F3.4 original-anchor section is `F3.4.7 · Explicit original frame anchor`;
joint inspection inside Individual Body Pose is F3.4.2.1 and was opened in FIX-001.
The original-anchor editing form remains source-verified only: historical reuse
does not enter or submit new analytical controls.

`SH.XY · Custom XY interval (one period)` is shared by Shape and Breakdown.
Its existing form contains `Custom period`, `Start XY frame`,
`End XY frame (exclusive)`, `Start timestamp`, `End timestamp (exclusive)`,
`Custom seconds before`, `Custom seconds after`, `Use custom interval`.
For an authorized future UI-only selection, phase-4 equivalents are P1, 281, 435,
00:00:27.1, 00:00:42.5, 2, 3. This form was inventoried, not submitted in UX-003;
the verified route uses the original catalog row. It must reject contradictory
frame/clock mappings instead of repairing them silently.

## F3.5B — Tactical Workbench, four perspectives and shared clock

From F2.3's selected episode click `Open Tactical Workbench`. Main/secondary
navigation moves to the sidebar; main heading is
`F3.5B · Tactical Workbench`. Verify match 1925299, P1, phase 4, margins 2/3.

1. Expand sidebar → `SB.4 · Sources and executed results`.
   `Workbench Body Pose source` → `full`; `Open existing Pose window`.
2. Retain `Metric population` → `outfield`; click `List existing Workbench results`.
   Select the four saved identities above in `Shape Workbench result`,
   `Breakdown Workbench result`, `Recovery Workbench result`, `Readiness Workbench result`.
   Click `Load chosen Workbench evidence`. No missing-result calculation is automatic.
3. Collapse sidebar. `Key moment` → `[Derived] Representative peak · 28.6s · xy 296`;
   click `Go to selected key moment`. Check `Displayed candidate` → `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`.
   Expected exact association: XY 296 / Pose 740 / 28.6 seconds.
4. In `Perspective`, visit all four options in order:
   `F3.5B.1 · Tactical View`, `F3.5B.2 · Orientation View`,
   `F3.5B.3 · Regional Pose View`, `F3.5B.4 · Individual Analysis`.
   Only the active perspective renders. All four have inspected screenshots.
5. Expand `F3.5B.6 · Player, region and visual layers`. Set `Workbench player` →
   `Walid Shour · 287934`; retain camera `Oblique`. Collapse the section.
   Individual Analysis shows a real skeleton, original observations and anatomical axes.
   Regional Pose can use the existing pitch region/player selection and bounding inputs;
   no additional selector was introduced. The exact options/ranges are in the inventory.
6. Click `Next frame`: in a Pose perspective the observed clock moves to 28.640,
   Pose 741; XY is unavailable at that exact instant. This is correct, not data loss.
7. Enable `Show contextual analytics` (documentation reference F3.5B.5).
   `Analytics view` contains `.5.1 · Contextual metric`, `.5.2 · Anatomy`,
   `.5.3 · Recovery Fingerprint`, `.5.4 · Readiness Matrix`, `.5.5 · Observation details`,
   each prefixed `F3.5B`. All five server routes passed; browser capture covers
   Recovery Fingerprint. Disable the toggle again. IDs must not renumber.
8. Click `Play`; verify the original-source cursor advances, then `Pause`.
   Do not interpret server update rate as browser FPS. The final browser cursor was
   34.560, Pose 889, paused; XY unavailable there is expected.
9. Sidebar → `Return to origin`. Verify the entry view retains phase 4 and 2/3 margins.
   Click `Back to Tactical Workbench`. Verify candidate, player, Individual Analysis,
   clock and paused state remain compatible. This browser round trip passed.

`Start`, `End`, previous/next frame, playback speed, shared timeline, previous/next
key moment, bookmark, selected moment and observation quality are existing controls.
`F3.5B.7 · Observation quality` discloses the exact source scope, revisions and gaps.
`Workbench exports and measurements` is F3.5B.8 (documentation-only prefix).
Export generation/download and memory-release actions were inventoried but not exercised.

## NAV.4 — Existing placeholder and acceptance

Choose `NAV.4 · Scientific Evaluation`. Expected text:
`Future increment — not implemented in F3.4.` There must be no scientific-run controls.
Return to F2/F3 and verify the selected match/pin/episode persist. This route passed.

At the observed 702-pixel browser width, main navigation and perspective labels
wrap and remain identifiable with the sidebar collapsed. The narrow sidebar
ellipsizes long workspace and catalog values; open the selector to inspect full
options. No layout redesign is part of UX-003. The DOM exposes full names even
when the screen ellipsizes them. This limitation is documented, not a claim of
full-label readability in the narrow sidebar.

Acceptance remains **pending explicit user visual review**. FIX-001 repairs the Readiness handoff;
analysis/download/export execution remains outside this validation. Unavailable
observations, historical quality warnings, censoring and missing compatible results
must remain explicit; they are not automatically defects or scientific failures.

## FIX-001 — Exact historical Readiness route (2026-12-10)

1. Select match `1925299`; keep Resource profile `Eco`. In sidebar Resource settings, choose `Catalog 06 · Official phases · #84b3ca20f03d/b6f0bd038468`.
2. Workspace → `F2 · Match Replay, Body Pose & Tactical Explorer` → `F2.3 · Tactical Episode Explorer — F2.3`. Click `Open catalog for Defensive Shape` to reuse the pinned prepared catalogue.
3. `Select episode` → `Phase 4 · P1 · 00:27.1 · defending_transition`; `Seconds before` = 2, `Seconds after` = 3. Original XY interval stays `[281,435)`, original clocks `00:27.1–00:42.5`.
4. Click `Open Defensive Episode Intelligence`, `Open existing episode evidence`, then `List saved episode results`. Expand `F3.5A.7 · Choose executed configurations`.
5. Choose compatible Shape `2cb038be6be5…`, Breakdown `e98a877b01ae…`, Recovery `f44726194d69…`, Readiness `aaf8d81d94c1…`; keep Brisbane Roar FC and outfield. Click `Load selected episode results`.
6. Click `Open Defensive Readiness`. Verify all six Readiness view options in their existing order. For the individual skeleton select `Walid Shour · 287934`; original observation 0 is Pose 653 at `00:25.12`, within the authorized before margin. The default M. Freke observation has no original joints; the explicit unavailable notice is expected.
7. Inspect Exports without clicking `Prepare readiness exports`. Use `Back to Defensive Episode Intelligence`; confirm the same four result identities, pin, original interval and 2/3-second margins. No real transfer to Body Pose Explorer is required.

Evidence: [FIX-001 report](../results-FIX-001.md), [browser observations](evidence/fix-001/ui-observations.json), [return selection](evidence/fix-001/return-selection.txt). The seven identity-sensitive documentation-only labels remain unchanged. The visible F3 cleanup does not change the raw selector strings listed in the automation contract.
