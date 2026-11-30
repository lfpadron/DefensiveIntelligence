# UX-001 — Global Match Selection

Implemented on 2026-11-29 as an independent usability change. Development phase
numbering, scope and acceptance criteria remain unchanged; in-progress F1.4 work
is preserved.

## Behavior

- The original `Select match` dropdown is the only match selector and starts empty.
  `st.session_state["selected_match_id"]` owns the selection across rerenders.
- Inspection, Data Quality, Tracking Quality, Contextual Data Quality and Body Pose
  Quality share that ID. No match-dependent controls run without a selection;
  the UI displays `Please select a match.`
- A divider and `Selected match:` indicator appear below the existing sidebar
  content. Names, date and ID come from catalog metadata and an already-cached
  small match JSON with a matching ID. Scores use `home_team_score` and
  `away_team_score`, including zero; an incomplete score displays `vs.`.
  Missing dates display `Date unavailable`. Dates use English month names.
  No selection displays `No match selected`.
- Selection changes immediately update all sections. Existing result identity
  checks hide reports belonging to another match without clearing stored results
  or external caches. Returning to that match displays its retained session
  results without reprocessing. Existing result storage and export formats remain
  unchanged.
- Dynamic Events confirmation is keyed by match ID; Body Pose confirmation is
  keyed by match ID, prepared source revision and hash. XY retains its existing
  match/hash confirmation key. Preparation, downloads, analysis and loading saved
  reports still require their explicit buttons.
- Catalog refresh preserves a selection while its ID remains available; removal
  of the selected ID returns the UI to the empty state.

For subsequent UI modules, read `selected_match_id()` from
`defensive_intelligence.match_ui`, handle `None` before match-dependent work,
and retain match identity checks around saved results. Do not add another selector
or a separate selected-match state key.

## Files changed for UX-001

| File | Change |
| --- | --- |
| `app.py` | Integrate the global selector, sidebar indicator and empty-selection guard; pass shared context to UI modules. |
| `src/defensive_intelligence/match_ui.py` | New shared selection accessor, selector and metadata-only sidebar rendering. |
| `src/defensive_intelligence/tracking_ui.py` | Replace the redundant match selector with the shared session ID. |
| `src/defensive_intelligence/contextual_ui.py` | Use the shared ID and scope download confirmation to that match. |
| `src/defensive_intelligence/pose_ui.py` | Use the shared ID and scope download confirmation to the prepared match/source. |
| `tests/test_app.py` | Explicitly select a match in existing inspection tests. |
| `tests/test_tracking_app.py` | Adapt existing tests to global selection. |
| `tests/test_contextual_app.py` | Adapt existing tests to global selection. |
| `tests/test_pose_app.py` | Adapt existing F1.4 tests to global selection. |
| `tests/test_match_selection_app.py` | Add 14 offline AppTest cases for UX-001. |
| `results-UX-001.md` | Record this change independently of development phases. |

Other pre-existing working-tree changes are not part of UX-001. No analytical
engine, algorithm, metric, formula, quality criterion, original dataset,
dependency, export format or roadmap was modified for this request. No repository
publication was performed.

## Validation

Environment: Python 3.14.3, Streamlit 1.67.0, pytest 9.2.0.

- Full existing and new offline suite: `python -m pytest -q` — **256 passed in
  19.45 seconds**, including all 14 new UX-001 cases.
- Compilation: `python -m compileall -q src app.py` — passed.
- Whitespace validation: `git diff --check` — passed.

AppTest covers empty startup and clearing selection, exactly one match selector,
shared IDs in every module, persistence across control changes and rerenders,
sidebar names/score/date/ID, missing/partial scores, zero scores, corrupt or
mismatched local metadata, missing dates, empty catalog and catalog refresh.
It also runs the existing analytical engines on synthetic local fixtures, switches
to another match and back, and checks that prior reports/exports are hidden,
stored results and original/cache files are retained, and no work reruns.
Separate spies verify that available local inputs do not trigger automatic
analysis and that confirmations do not transfer between two authorized matches.

Initial sandboxed AppTest attempts were interrupted after diagnosing a block in
Python's Windows asyncio local socket setup, before the application ran. The full
successful suite ran outside that socket restriction, retaining the suite's
network-blocking fixtures and external temporary caches. No test-only workaround
or dependency change was added to the application.

Not tested: manual browser interaction and live network downloads. No real XY or
Body Pose archive was downloaded or reprocessed for UX-001.

Scope deviations: none. The test execution environment adjustment above was
necessary for Streamlit AppTest's local event loop.
