# UX-003 — Browser automation and future video reference

This is a reference for the existing interface, not a new automation framework or
recording system. No dependencies, VHS scripts or competition video were added.
Source baseline `b360eb7`; Streamlit 1.67.0; inspected 2026-12-10.

The authoritative mapping is [JSON](ui-navigation-inventory.json) /
[CSV](ui-navigation-inventory.csv): navigation ID, parent, exact labels, full path,
control ID, raw options, default/range, key expression, display rule, prerequisites,
conditional/disabled rules, source and verification status. Use the
[manual scenarios](ui-manual-validation-reference.md) for the actual click sequence
and the already available match/catalog/result examples.

## Existing navigation model and identifiers

The application renders segmented controls as **radio groups**, not browser tabs.
Use the following group labels and actual existing keys. Prefixes are display only.

| Navigation / group label | Existing key expression | Stable raw values |
|---|---|---|
| Workspace | `main_view` | `Data Quality Inspector`; `Match Replay, Body Pose & Tactical Explorer`; `3 · Defensive Intelligence`; `Scientific Evaluation` |
| Quality view | `quality_view` | `Match Catalog`; `Data Explorer`; `Data Integrity`; `Tracking Quality`; `Contextual Quality`; `Body Pose Quality` |
| Explorer view | `explorer_view` | `Match Replay — F2.1`; `Body Pose Explorer — F2.2`; `Tactical Episode Explorer — F2.3` |
| Defensive view | `defensive_view` | Existing F3.1–F3.4, F3.5A and F3.5B strings, including the old trailing phase label |
| Pose view | `pose_view_{mid}` | `Individual 3D`; `Collective`; `Motion sequence` |
| Shape panel | `shape_panel_` + mid | Five original panel strings, in inventory order |
| Breakdown panel | `breakdown_panel_` + mid | Four original panel strings |
| Recovery panel | `recovery_panel_` + mid | Five original panel strings |
| Readiness view | `readiness_panel_` + mid | Six original panel strings; historical reuse route verified by FIX-001 |
| Episode intelligence view | `intelligence_view_` + mid | Six original view strings |
| Fingerprint view | `intelligence_fingerprint_` + mid | Four original view strings |
| Perspective | `wb_perspective_` + mid | `Tactical View`; `Orientation View`; `Regional Pose View`; `Individual Analysis` |
| Analytics view | `wb_analytics_kind_` + mid | `Contextual metric`; `Anatomy`; `Recovery Fingerprint`; `Readiness Matrix`; `Observation details` |

Main selection memory is `_nav_<group key>`. `_episode_selections[mid]` retains the
existing serialized shared contract, including explicit frame domain, original
period/phase/frames/timestamps and before/after margins. It is **not** a browser
selector or an API to mutate during visual validation.

`Select match` uses `selected_match_id`. `Resource profile` uses `_resource_profile`;
`Episode catalog pin` uses `_catalog_choice_<mid>`. The raw catalog pin is the full
catalog/content identity; the visible Catalog number is only its current list position.
The raw official episode is its existing catalog ID, not its visible phase label.

Controls imported through `ui_state.PersistentStreamlit` replace the original key
argument with `_view_<24 SHA256 characters>` from the existing tuple:
view scope, selected match, visible label, original key, options and keyword min/max.
The inventory records **both** the original key expression and this runtime rule.
Do not treat a declared key as the runtime key in those modules. Unkeyed download
buttons and lazy expanders can have Streamlit-generated IDs; never hardcode an
observed `$$ID-...` or `react-aria...` across sessions.

The new `C-...` identifiers belong only to the documentation. They are deterministic
fingerprints of the owning module/function/source location/call and label/key template; not DOM IDs,
not new widgets, and not promises across a future source-contract change. Navigation
IDs F*/SB*/SH* are independent of match, selected episode and conditional visibility.

## Browser selectors actually exercised

These exact semantic selectors were observed/exercised through the browser. They
are reference examples, not an instruction to install Playwright or a recording tool.

```javascript
getByRole('combobox', {name: 'Select match', exact: true})
getByRole('radio', {name: 'F1 · Data Quality Inspector', exact: true})
getByRole('radio', {name: 'F2 · Match Replay, Body Pose & Tactical Explorer', exact: true})
getByRole('radio', {name: 'F3 · Defensive Intelligence', exact: true})
getByRole('radio', {name: 'NAV.4 · Scientific Evaluation', exact: true})
getByRole('radio', {name: 'F2.2.1 · Player skeleton (3D)', exact: true})
getByRole('radio', {name: 'F3.5B.4 · Individual Analysis', exact: true})
getByRole('combobox', {name: 'Episode catalog pin', exact: true})
getByRole('combobox', {name: 'Select episode', exact: true})
getByRole('combobox', {name: 'Workbench player', exact: true})
getByRole('switch', {name: 'Show contextual analytics', exact: true})
getByRole('radio', {name: 'F3.5B.5.3 · Recovery Fingerprint', exact: true})
getByRole('button', {name: 'Go to selected key moment', exact: true})
getByRole('button', {name: 'Play', exact: true})
getByRole('button', {name: 'Pause', exact: true})
getByRole('button', {name: 'Back to Tactical Workbench', exact: true})
getByRole('button', {name: 'Expand sidebar', exact: true})
getByRole('button', {name: 'Collapse sidebar', exact: true})
getByText('SB.3 · Resource settings', {exact: true})
getByText('SB.4 · Sources and executed results', {exact: true})
getByText('F2.3.2.1 · Advanced filters (optional)', {exact: true})
```

The expander is exposed as generic text in the DOM snapshot and as an expandable
button in the accessibility tree. Use whichever verified interface the chosen
browser supports. `getByRole('tab', ...)` would be wrong for this implementation.
`Pose view` preserves raw `Individual 3D` although the visible option says
`F2.2.1 · Player skeleton (3D)`. Python AppTest selects raw values; browser locators
select visible labels. Streamlit's local Agent API also reports formatted strings
for options; its response is not a screenshot.

Searchable dropdown sequence: locate by exact label, fill a value known from the
current options, inspect the actual option names, click the unique matching option,
then verify the displayed selection after rendering. Do not click a guessed list
position. A list item can be temporarily closed by a rerun: inspect, then reopen.
Avoid generic `Open`, `Previous episode`, or `Open Defensive Breakdown` selectors
when multiple sections expose that text; scope to the known parent section/region.

### Proposed selectors, not browser-verified

The remaining exact-label locators can be derived from the inventory, but are
**proposals until exercised**. Dynamic labels require a value already observed in
the current UI. CSS classes derived from widget keys, framework test IDs, generated
element IDs and SVG/canvas coordinates were not verified as stable contracts.
Do not claim a source widget key is a browser DOM ID. No test-ID attributes were added.
No cursor or region is selected by guessed coordinates in UX-003.

Existing automated tests use `streamlit.testing.v1.AppTest` and actual keys, e.g.
`at.segmented_control(key='main_view').set_value(raw_value).run()` and
`at.selectbox(key='selected_match_id')`. `test_navigation_labels.py` verifies a live
formatting change plus away/back navigation without resetting shared episode/pin.
`test_ui_inventory.py` preserves the accepted behavioral AST and checks all source
control calls against the exports. Neither test implies browser painting was verified.

## Conditional sections and readiness

| Location | Prerequisite / visibility | Observable ready state |
|---|---|---|
| Secondary navigation | Chosen Workspace | One applicable Quality/Explorer/Defensive group, selected raw destination intact |
| SB.3 | Match selected | Resource profile and catalog pin appear only after expanding the section |
| SB.4 | Open Workbench episode | Pose source and explicit historical result loaders; no automatic computation |
| F1 quality result sections | A session report, or explicit saved-report loader for Pose | Result counters/sections, explicit saved timestamp and source scope; no spinner |
| F2.3 Episode Summary | Selected catalog row | Original XY bounds plus independent before/after selectors |
| Advanced filter bounds | Corresponding Filter checkbox enabled | Minimum/maximum and Include unknown controls; disabling hides only those controls |
| F2.2 modes | Prepared Pose source and compatible selection | Checked Pose view, original Pose clock/frame, real geometry or explicit missing-data message |
| F3 result panels | Loaded compatible existing result | Executed configuration and panel; absence of evidence is explicit |
| F3.4 historical handoff | Compatible Readiness disk result selected | FIX-001: canonical selection reconstruction; six panels and return verified. Reject malformed/incompatible selections with an explicit UI error; never recalculate automatically |
| F3.5A Fingerprint | Recovery view and loaded compatible recovery evidence | Candidate selector, four numbered fingerprint options, independent indicator values |
| F3.5B contextual analytics | Show contextual analytics enabled | Five numbered options; hidden toggle state does not renumber any view |
| Exports | Explicit existing Prepare action and successful receipt | File-specific download buttons; not exercised here |

Reruns are asynchronous. Wait for the running/Stop indicator to disappear and the
target controls to be present; additionally inspect a screenshot when graph/heading
painting matters. An early DOM snapshot sometimes retained the previous heading
while the subsequent screenshot showed the correct one. Do not take a premature
snapshot as proof of the final view. An enabled button alone is not proof of loading.
Do not solve readiness with arbitrary long sleeps or repeated clicks.

The Workbench starts with a single common clock. At 28.600 seconds the verified
example has XY 296 / Pose 740. One Pose step yields 28.640 / Pose 741 and no exact
XY observation. Those states must remain distinct. Playback `Playing` plus changing
original clock verifies server progress; `Paused` and an unchanged clock verify stop.
Server cadence and skipped nominal slots are not browser FPS or interpolated data.

## Native component controls

The authoritative CSV has one row per application component call. Its native
toolbar/tree subcontrols are conditional parts of that row, not independent
application selectors. This avoids duplicating every table action in the shared
control inventory or inventing a fixed number of JSON tree nodes.

| Component | Observed native names | Selection / readiness rule |
|---|---|---|
| Streamlit dataframe | `Show/hide columns`, `Download as CSV`, `Search`, `Fullscreen`; labeled tables append `: <alt text>` | Scope to the table's observed alt/accessibility name. Cell values and row count are data-dependent. These native exports were observed, not downloaded. |
| 2D Plotly | `Download plot as a PNG`, `Zoom`, `Pan`, `Box Select`, `Zoom in`, `Zoom out`, `Autoscale`, `Reset axes`, `Fullscreen` | Only controls actually rendered for that plot are available. Box selection on Workbench changes region/player through existing callbacks. No box selection was exercised here. |
| 3D Plotly | `Zoom`, `Pan`, `Orbital rotation`, `Turntable rotation`, `Reset camera to default`, `Reset camera to last save`, PNG and Fullscreen | Camera controls change presentation only; never infer new measurements from camera orientation. |
| Vega/Altair | `Show data`, `Download as PNG`, `Copy Vega-Lite spec`, `Fullscreen` | Observed in the saved Pose quality report. No graphic export performed. |
| JSON/image components | Data-dependent tree expansion, image rendering/fullscreen where provided | Source-inventoried; exact native controls were not exercised for every component. Do not invent a universal JSON-field selector. |

## Evidence and future recording boundaries

`docs/evidence/ux-003/ui-observations.json` records browser-observed labels and the
smaller set actually exercised. Inspected screenshots show the main/secondary
hierarchy, Pose modes, four Workbench perspectives, conditional analytics and sidebar.
The external validation directory holds server API snapshots/progress, test reports,
integrity checks and logs. API evidence is functional, not visual evidence.

The default browser viewport during after-images was 702 × 893; no viewport override
or CSS/layout modification was applied. The narrow sidebar ellipsizes long labels,
including the F2 workspace and catalog pin. Collapse it to inspect main content;
open dropdowns for full option names. Future video planning should deliberately
choose and validate its recording viewport; that system is not implemented here.

Do not reveal personal cache paths in a recording. The saved sidebar crops/viewports
were scrolled below the existing data-directory display; no image was retouched.
Keep unavailable-data messages, exploratory thresholds, original source domains,
historical compatibility and scientific limitations visible in any future demonstration.
New analysis, sporting downloads, valid-index reconstruction, protocol freeze and
F4.2 remain outside this increment. User visual acceptance is still pending.

## FIX-001 — Exact historical Readiness route (2026-12-10)

1. Select match `1925299`; keep Resource profile `Eco`. In sidebar Resource settings, choose `Catalog 06 · Official phases · #84b3ca20f03d/b6f0bd038468`.
2. Workspace → `F2 · Match Replay, Body Pose & Tactical Explorer` → `F2.3 · Tactical Episode Explorer — F2.3`. Click `Open catalog for Defensive Shape` to reuse the pinned prepared catalogue.
3. `Select episode` → `Phase 4 · P1 · 00:27.1 · defending_transition`; `Seconds before` = 2, `Seconds after` = 3. Original XY interval stays `[281,435)`, original clocks `00:27.1–00:42.5`.
4. Click `Open Defensive Episode Intelligence`, `Open existing episode evidence`, then `List saved episode results`. Expand `F3.5A.7 · Choose executed configurations`.
5. Choose compatible Shape `2cb038be6be5…`, Breakdown `e98a877b01ae…`, Recovery `f44726194d69…`, Readiness `aaf8d81d94c1…`; keep Brisbane Roar FC and outfield. Click `Load selected episode results`.
6. Click `Open Defensive Readiness`. Verify all six Readiness view options in their existing order. For the individual skeleton select `Walid Shour · 287934`; original observation 0 is Pose 653 at `00:25.12`, within the authorized before margin. The default M. Freke observation has no original joints; the explicit unavailable notice is expected.
7. Inspect Exports without clicking `Prepare readiness exports`. Use `Back to Defensive Episode Intelligence`; confirm the same four result identities, pin, original interval and 2/3-second margins. No real transfer to Body Pose Explorer is required.

Evidence: [FIX-001 report](../results-FIX-001.md), [browser observations](evidence/fix-001/ui-observations.json), [return selection](evidence/fix-001/return-selection.txt). The seven identity-sensitive documentation-only labels remain unchanged. The visible F3 cleanup does not change the raw selector strings listed in the automation contract.
