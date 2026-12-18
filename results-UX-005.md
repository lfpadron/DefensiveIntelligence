# UX-005 · Self-service dataset acquisition

**Implemented locally and ready for user acceptance.** The final focused offline run passed 145 tests. Live acquisition has not been validated and still requires separate explicit authorization.

[Interactive procedure and safeguards](docs/data-integrity.md#interactive-downloads) · [Clean-install acceptance](docs/ux-005-manual-acceptance.md) · [README](README.md#prepare-missing-inputs-only)

## Behavior and compatibility

Previously the XY, contextual and full Pose views required environment lists and persistent checkboxes. Data Explorer could start small transfers immediately, including events through a separate route. All six match-level downloads now use a shared native Streamlit **Confirm download** dialog. The catalog refresh remains separate. The two large products retain their metadata preparation buttons.

A user can start from an empty cache with all three variables unset. If set, `DI_TRACKING_MATCH_IDS`, `DI_CONTEXT_MATCH_IDS` and `DI_POSE_MATCH_IDS` restrict XY, events and full Pose respectively. Comma-separated IDs are trimmed and matched exactly. An explicitly empty value blocks every match for that product. Events follow the same restriction in F1.E and F1.3. The sample retains its manifest-based availability. The code review covered all three former readers, their test references, the launch instructions, and the independent CLI paths. No environment setting is written. The CLI flags and service-level authorization contracts are unchanged.

Preparation uses catalog references, the LFS pointer or manifest and Hub metadata. The dialog identifies the match, teams, product, filename, size when known, official repository, immutable revision and external path. Only **Confirm** consumes the current review and calls the existing service. No affirmative permission is retained. The interface checks the current catalog and policy again, reserves the destination against competing interactive calls, checks space and passes only the chosen match to large-file services. They still re-resolve and compare the prepared source. Only the original services publish files and write provenance.

Full Pose requires all four match inputs, the official sample, successful sample analysis for this match in this session, and a verified source. The session check is tied to the catalog revision, sample declaration, paths, sizes, modification times and file identifiers. File metadata is a lightweight change detector. It does not replace the analytical integrity checks or the ZIP checksum and CRC verification.

## Acceptance evidence

All results below are from offline synthetic inputs, mocked HTTP or service calls, and a local browser session. A pass makes no claim about current remote services.

| ID | Result | Observed behavior |
|---|---|---|
| AC01 | PASS | With all three variables absent, all six products were acquired sequentially from a synthetic pinned catalog. |
| AC02 | PASS | Each Download opened the native dialog with the required copy, source details and two actions. The unknown-size case displayed “Download size unknown”. |
| AC03 | PASS | Payload counters remained unchanged through preparation, opening and reruns. No partial existed. A raw XY blob too large to be an LFS pointer was blocked before a request. |
| AC04 | PASS | Cancel retained the match, dataset and view. The cache still contained only catalog metadata. |
| AC05 | PASS | Esc, the X, an outside click and the local agent API dismissal all closed the review without a transfer. |
| AC06 | PASS | Each confirmation issued a single payload request. A multi-ID policy still passed a singleton match set to XY and full Pose. A competing destination lock prevented a second call. |
| AC07 | PASS | Match, dataset, view, Pose scope, catalog revision and checksum changes invalidated the review. A replaced snapshot from a second session was rejected. |
| AC08 | PASS | Repeated runs before and after confirmation did not create extra requests. |
| AC09 | PASS | Unavailable events and absent Pose inputs produced disabled controls with directions. |
| AC10 | PASS | A destination created during review remained intact. Existing-file reuse, corrupt-file preservation and publication races passed service tests. |
| AC11 | PASS | Wrong bytes produced an error and rejection record, with no success message, original or remaining partial. Interrupted transfers also passed service tests. |
| AC12 | PASS | Missing or changed inputs blocked full Pose. Loading a successful saved report in a new session did not approve the sample. |
| AC13 | PASS | After synthetic sample approval, full Pose still required preparation and a separate explicit Confirm. |
| AC14 | PASS | Insufficient space blocked review or invalidated an open review. XY and Pose service safeguards remained active. |
| AC15 | PASS | Excluded IDs, empty lists, whitespace-only lists and a changed restriction were honored, including the alternate events route. |
| AC16 | PASS | A repository-internal destination was rejected before catalog access. Temporary fixture inputs, locks, receipts and outputs stayed external. |
| AC17 | PASS | Real download code against synthetic responses verified Git blobs, XY LFS expectations, Hub commit and ZIP checks. One matching download receipt per file carried the measured SHA-256. |
| AC18 | PASS | A clean data directory and normal F1 navigation worked without editing settings or restarting the app. Dependency installation was outside this check. |

## Validation

Windows, Python 3.14.3, Streamlit 1.67.0, Eco, sequential tests with one numerical thread per library. **145 passed in 44.75 seconds**, including 21 new cases. This is the final selection alone. Earlier development runs are excluded.

```sh
python -m pytest -q -p no:cacheprovider --tb=short tests/test_acquisition.py tests/test_app.py tests/test_contextual_app.py tests/test_match_selection_app.py tests/test_pose_app.py tests/test_tracking_app.py tests/test_catalog.py tests/test_catalog_snapshot.py tests/test_provenance.py tests/test_tracking_download.py tests/test_pose_download.py tests/test_ui_inventory.py tests/test_navigation_labels.py tests/test_guided_ui.py::test_selector_options_keys_order_defaults_and_callbacks_against_pre_ux004_source
```

AppTest reruns the full script and cannot establish browser focus, layout or native dismissal. A separate headless Chrome check at 1366 × 768 used the existing app entry function, an external synthetic catalog and an in-memory mock for a nine-byte match file. Six agent API responses were ready. The screenshot showed all fields, a wrapped long destination and both buttons. Tab moved through Close, Cancel and Confirm. Shift+Tab went back to Cancel. Enter activated Cancel and later Confirm. Esc, X and an outside click were checked separately. Each dismissal left only metadata. The final confirmation produced one mock payload, one file, one receipt and a visible success message. The server log contained no application warning or traceback. The initial sandbox server was unreachable and closed. The isolated loopback retry on port 8795 succeeded and was closed. The user's Streamlit instance was untouched.

Compilation and scoped Git whitespace checks passed. The new acquisition modules and test module passed `ty`. Comparing the touched Python files with the original checkout showed 31 diagnostics before and 26 after, with no new diagnostics. Inherited issues remain in the older quality views, test helpers and inventory generator. The inventory regeneration and behavioral fingerprints passed. The README has 966 whitespace-delimited words, one table, zero figures and all four scenes S01, S06, S07 and S08.

## Integrity and boundaries

SHA-256, size and modification time agreed before and after for **327 files**. These comprised six originals, the saved catalog, 239 provenance events, seven historical analyses and their seven manifests, 38 protected source files, 24 research JSON files, four RC documents and CODEX_TASK.md. The 6/7/38 hashes also matched the UX-004 reference. Both protocol validators passed before and after. The working source tree scan found no new sporting files, partials, locks, databases or analytical payloads. No original, scientific definition, threshold, result identity or historical analysis changed.

Eligibility remains **Unverified**. [SCI-008](docs/scientific-issues.md) remains open with declared phase 406 and observed phase 397. Protocol 0.2.0-draft remains unapproved and unfrozen. No real analytical regeneration, index preparation, full regression, RC-002 rerun, F4.2, F5, F6, commit, push or publication occurred.

## Files and independent review

The separate `UX-005.patch` contains only the following 25 files. It targets source `81f0d54` with the **preexisting RC working-copy README** (Git blob prefix `5f691aa`). Use that README for the documentation hunk. Existing RC documents and the independent `run.bat` edit are excluded. The patch was checked and applied in an external baseline copy and the resulting files compared with the working changes using LF normalization.

- Under `src/defensive_intelligence/` the files are `acquisition.py`, `acquisition_ui.py`, `app_ui.py`, `catalog.py`, `quality_ui.py`, `tracking_ui.py`, `contextual_ui.py` and `pose_ui.py`.
- Under `tests/` the files are `conftest.py`, `test_acquisition.py`, `test_contextual_app.py`, `test_match_selection_app.py`, `test_pose_app.py`, `test_tracking_app.py`, `test_ui_inventory.py` and `fixtures/ux005-ui-delta.json`.
- Documentation and generation include `README.md`, `docs/data-integrity.md`, `docs/decisions.md`, `docs/ux-005-manual-acceptance.md`, `scripts/build_ui_inventory.py`, the three generated `docs/ui-navigation-inventory` exports (`.csv`, `.json`, `.md`) and this report. The generated exports account for most of the patch because control identifiers include source line numbers.

## Limitations

The tests used the installed environment. A fresh OS installation, macOS/Linux behavior, actual remote access, live transfer speed, multiple physical hosts, sudden process termination and unusual filesystems remain untested. A hard stop can leave a lock or partial requiring inspection. Existing locks and files are preserved. Current GitHub and Hub revisions may move. The app has no historical revision selector. **Live acquisition still requires separate authorization.** Work stops here pending explicit UX-005 acceptance.
