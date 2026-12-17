# Defensive Intelligence — SkillCorner Open Data Explorer

**Discover the game. Understand the evidence. Teach the game.**

Windows desktop users can double-click **Defensive Intelligence.exe**.
See [desktop setup and rebuilding](#windows-desktop) for details.

**One Data Foundation. One Analytical Engine.** Research Lab and Tactical Workbench
share data, contracts and scientific engines. See [project identity](docs/project-identity.md).

**Phase F4.1R:** protocol review and official source verification, with versioned research
declarations, offline validators and synthetic contract tests. The underlying product
retains portable SkillCorner inspection, indexed replay, tactical episodes, four
independent defensive engines, integrated evidence and the single-screen Tactical Workbench.
Official competition dataset scope is verified; per-match/revision eligibility
remains pending. Posture and movement do not establish gaze,
perception, cognitive readiness, reaction time or tactical success.

F3.6B and the original F4.1 draft are preserved. F4.1R adds methodological review only; all real
hypotheses remain **NOT_EVALUATED** and the protocol is **DRAFT_PENDING_APPROVAL**.
Start with the [revised protocol](docs/f4.1r/scientific-protocol.md),
[analysis plan](docs/f4.1r/statistical-analysis-plan.md),
[nine methodological approvals and pending D06](docs/f4.1r/methodological-decisions.md),
[official verification](docs/f4.1r/official-source-verification.md),
[versioned registry](research/0.2.0-draft/hypotheses.json) and [F4.1R report](results-F4.1R.md).
The [original F4.1 report](results-F4.1.md) and 0.1.0-draft remain immutable.
No F4.2 acquisition, multi-match evaluation, EPV association or Inspector UI is executed.
Validate the declarations offline after cloning with:

```bash
uv sync --locked
uv run python scripts/validate_research_protocol.py
uv run python scripts/validate_protocol_review.py
uv run python -m pytest tests/test_research_contracts.py tests/test_protocol_review.py -q
```

No local data cache is required for these declaration checks; they inspect repository
contracts and protected source hashes only. Full offline Regression remains
`uv run python -m pytest -q`. Keep test reports/caches outside the repository.

Prior diagnostic evidence:
[F3.6A results](results-F3.6A.md), [measurement protocol](docs/resource-characterization-methodology.md),
[memory/storage](docs/resource-memory-and-storage.md), [typing audit](docs/resource-static-typing.md),
[test/operation profiles](docs/resource-operation-and-tests.md),
[F3.6B proposal](docs/f3.6b-optimization-plan.md) and [F4 readiness/backlog](docs/f4-readiness-and-backlog.md).
See also [F3.6B results](results-F3.6B.md). No automatic eviction, new scientific
engine, F4.2–F4.4, F5 or F6 is implemented by F4.1.

## Tactical Workbench

Open **Tactical Episode Explorer → Open catalog for Defensive Shape**, select a
phase and margins, then **Open Tactical Workbench**. The same action is available
from Episode Intelligence, Breakdown, Recovery and Readiness. The main route is
**3 · Defensive Intelligence → Tactical Workbench — F3.5B**.

In **Sources and executed results**, explicitly open an existing Pose window if
needed, list saved results, select their identities and load the chosen evidence.
Tactical View works with XY alone. Missing metrics stay unavailable; use the
existing engine controls for an explicit bounded analysis. No new download or
scientific calculation runs when changing perspective.

Choose a **Key moment**, then switch between **Tactical View**, **Orientation
View**, **Regional Pose View** and **Individual Analysis**. One clock controls all
four. Box-select the pitch to define a region; click a marker or use **Workbench
player**. Numeric region controls, presets, zoom/pan, camera and motion sequence
are under **Player, region and visual layers**. A missing exact observation stays
empty. Use Next/Previous frame to step on the active source's original grid.

**Show contextual analytics** reveals one metric, Anatomy, Recovery Fingerprint
or Readiness Matrix at a time. Select a graph point to move the shared clock.
Observation quality remains accessible below the controller. **Return to origin**
keeps the originating configuration; **Back to Tactical Workbench** retains the
presentation state. Export snapshots and release presentation references through
the final expander. Release deletes no files and is not a process-memory policy.

See [Workbench guide](docs/tactical-workbench.md), [shared state](docs/tactical-workbench-state.md),
[time controller](docs/workbench-playback.md), [perspectives](docs/workbench-perspectives.md)
and [F3.5B validation](results-F3.5B.md).

## Defensive Episode Intelligence

Open **Tactical Episode Explorer → Open catalog for Defensive Shape**, select an
official phase and margins, then **Open Defensive Episode Intelligence**. It is
also under **3 · Defensive Intelligence → Defensive Episode Intelligence — F3.5A**.
Choose **Open existing episode evidence**, **List saved episode results**, explicit
executed identities for the available engines, and **Load selected episode results**.
No download, cache reconstruction or missing-engine calculation happens on entry.
Result choices display their executed configurations and rejection reasons.

Overview/Shape/Breakdown provide **Anatomy of a Defensive Breakdown**, an original
clock timeline with selectable layers. Key moments distinguish official phases,
derived candidates, original endpoints and uncertainty. Select a moment or chart
point and open its evidence. Recovery provides an independent-indicator
**Defensive Recovery Fingerprint**, with a separate candidate selector and four
views. Readiness provides a **Defensive Readiness Matrix**, retaining unavailable
and censored rows beside jointly evaluable points. Axial and directional angles
use separate scales; missing motion times are never zero. The quality panel keeps
integrity, observation quality, sensitivity and scientific validity distinct.

Ordinary navigation retains the loaded episode, margins, candidate, player,
original cursor and compatible result configurations. **Back to Defensive Episode
Intelligence** restores the prior selection. Readiness handoff initially shows the
verified executed result; editing its analysis controls is explicit. Different
intervals remain partial evidence and cannot silently replace a compatible result.
Existing direct engine views remain available for explicitly requested calculations.

Exports contain eight episode-scoped JSON/CSV files, a checksum manifest and three
static SVG representations in the external cache. **Release integrated session
references** releases only this card's references; it deletes no files and may
leave other engines' session data resident. TECH-005 remains open.

See [contract and compatibility](docs/defensive-episode-contract.md),
[visualization methodology](docs/defensive-episode-visualizations.md),
[F3.5A validation](results-F3.5A.md), [approved roadmap](docs/roadmap.md), and
[Tactical Workbench state](docs/tactical-workbench-state.md).
F4 and optional post-release F6 are not implemented.

## Defensive Readiness

Open **Defensive Readiness — F3.4** from Tactical Episode Explorer, Breakdown or
Recovery. Select an episode and its margins, then **Open existing local readiness
inputs**. This verifies the local sources and opens the existing segmented Body
Pose cache and XY index. It does not download data or reconstruct caches.

Choose an original anchor (official phase, Dynamic Event, explicit frame, or a
compatible historical Breakdown/Recovery state), a fixed team, players, pre/post
windows and descriptive parameters. Press **Analyze selected readiness window**.
Pre-event evidence is strictly prior; the analysis never extends the shared
selection automatically. XY and Pose frame identifiers remain separate, and
cross-product fallback requires verified original period and exact clock.

The six views provide an orientation map, the original individual 3D skeleton,
gap-preserving timelines, independent player comparisons, observation quality
and controlled sensitivity, and exports. Axial orientation and estimated front
remain distinct. Available joints, detection flags and provider error estimates
remain separate; a player without joints is explicitly unavailable. The roster
selector includes metadata team members, including players without observable
posture in the window; it does not infer an active lineup. No readiness score,
player ranking or universal performance threshold is produced.

Body Pose and Match Replay accept the shared interval, player and exact cursor
when available, with **Back to Defensive Readiness**. The existing real
Breakdown/Recovery → Body Pose handoffs were exercised in F3.4. Eight CSVs,
summary/configuration JSON, a checksum manifest and optional original-frame SVGs
are stored only in the external cache. Parameters and views reuse bounded loaded
observations; TECH-005 (memory/eviction policy) remains open.

See [methodology](docs/defensive-readiness-methodology.md),
[engine and quality](docs/defensive-readiness-engine.md),
[integration](docs/defensive-readiness-integration.md),
[validation](results-F3.4.md), and the approved
[original F3.5 design backlog](docs/f3.5-design-backlog.md). Its integrated-card
portion is now authorized as F3.5A; later interfaces remain deferred in the roadmap.

## Defensive Recovery

From an executed **Defensive Breakdown** candidate, choose **Open Defensive
Recovery**. Or open **3 · Defensive Intelligence → Defensive Recovery — F3.3**,
open local XY inputs, list compatible breakdown analyses and explicitly load one.
No breakdown or recovery analysis starts merely by opening the view. Select one
or more candidates, original triggering indicators (empty indicator selection)
or an explicit subset of the originating indicators, horizon, tolerance,
symmetric/upper band, ANY/ALL and persistence. Press **Analyze defensive recovery**.
The original team, population and onset-frozen reference remain fixed.

The summary separates first observed return, persistence confirmation, stability,
quality qualifications and censoring. Timeline points and real-frame anchor
buttons synchronize the spatial comparison. Per-indicator peaks, signed timing,
unclipped recovery proportions, common-player diagnostics and four-population
sensitivity remain available under **Metrics and quality**. Frozen reference and
original phase/event/EPV/pressure context have separate panels. Missing values
are unavailable, never zero; EPV and pressure do not define the criterion.

Search stays within the authorized shared interval. If a requested horizon
extends beyond it, the view shows the exact extra interval and **Confirm extended
shared selection**. Only after this explicit confirmation and another analysis
submission are missing XY metrics prepared. No such extension was performed in
the real F3.3 validation. Period/source limits and gaps remain censored.

Open Shape, Breakdown, Match Replay or the tactical catalog while retaining
compatible state. Replay/Shape show **Back to Defensive Recovery** for the shared
recovery interval. Pose routing requires an already-open explorer; its real
transfer was subsequently verified in F3.4. Recovery itself does not open Pose.

**Exports** produces six CSVs, summary/configuration JSON and a hash manifest in
the external cache. A selected-candidate export adds the common episode envelope
and real-frame SVGs. No new dependency or proprietary service is required.
See [methodology](docs/defensive-recovery-methodology.md),
[references, persistence and censoring](docs/defensive-recovery-engine.md),
[integration](docs/defensive-recovery-integration.md) and [validation](results-F3.3.md).

## Defensive Breakdown

Use **Tactical Episode Explorer → Open catalog for Defensive Shape** for the
existing XY-only session. Select a phase and its margins, then **Open Defensive
Breakdown**. The module also opens directly under **3 · Defensive Intelligence →
Defensive Breakdown — F3.2** with **Open local XY inputs** and a custom interval.
Choose the fixed analyzed team, population, temporal reference, indicators,
thresholds and persistence, then press **Detect breakdown candidates** explicitly.
All new controls are in English. No detection runs automatically over the match.

The initial population is all-valid outfield; unknown goalkeeper roles remain
unevaluated. References can be fixed before the episode, rolling retrospective,
or a selected preceding interval. They use only the selected padded observations;
increase the explicit episode margins if more reference context is required.
Window and threshold presets are exploratory, not scientifically validated.
An insufficient reference displays **NOT_EVALUATED**, distinct from no candidates.

The candidate catalog supports indicator/end filters and sorting. **Timeline and
space** shows original metrics, references, thresholds, candidate boundaries,
observation counts and composition changes. Click a chart point or select start,
confirmation, peak or evaluated end to move the spatial cursor. The reference
formation is an explicitly identified real frame, never an invented median shape.
**Evidence and quality** exposes common-player and separate-population temporal
comparisons. **Context** retains delivered EPV/pressure independently of detection.

**Open in Match Replay**, **Open Defensive Shape** and **Back to Tactical Episode
Explorer** preserve shared selection and catalog margins. Derived candidates have
their own identity and no official phase ID. Candidate navigation margins must
fit inside the analyzed parent interval. Body Pose routing is enabled only for an
already-open explorer; F3.2 does not read or prepare Pose. Previously executed
sets appear separately under **Derived Breakdown Candidates**. Across sessions,
use **Saved compatible breakdown analyses → List saved analyses → Load saved
analysis**; loading verifies derivatives and does not rerun detection.

**Exports** writes the seven requested CSV/JSON products plus manifest outside
the repository; a selected-candidate export adds its versioned navigation contract.
Changing thresholds reuses compatible F3.1 geometry; changing layers/cursor does
not calculate metrics or detect candidates. No new dependencies were added.

See [breakdown methodology](docs/defensive-breakdown-methodology.md),
[references and detectors](docs/defensive-breakdown-engine.md),
[common result contract](docs/defensive-intelligence-contract.md), and
[F3.2 validation](results-F3.2.md).

## Defensive Shape

In **Match Replay, Body Pose & Tactical Explorer → Tactical Episode Explorer — F2.3**,
choose **Open catalog for Defensive Shape** for an XY-only session. Select an
official episode, set margins (default 5 seconds before/after), then **Open Defensive
Shape**. This opens **3 · Defensive Intelligence → Defensive Shape — F3.1**.
Select **Phase defending team** or **User-selected team**, then explicitly press
**Calculate defensive shape**. The team stays fixed through the entire padded interval.

You can also open Defensive Shape directly with **Open local XY inputs** and publish
a **Custom XY interval (one period)** using original frame IDs and timestamps.
All four populations are calculated separately: full team, outfield, detected full
team and detected outfield. Goalkeeper exclusion uses explicit metadata roles;
unknown identities/roles never become inferred player positions or fixed 10/11-player
coverage denominators. Empty and unavailable metrics remain distinct from valid zero.

Use **Spatial and temporal**, **Summary**, **Observation sensitivity**, **Context and
quality**, or **Exports**. Spatial layers include the centroid, bounding rectangle,
convex hull, player links and ball. Select a temporal point or change **Frame position**
to move the spatial cursor. Visual aggregates retain original per-frame metrics and
break at gaps. Changing populations, layers, charts or frames reuses calculated results.
**Open selection in Match Replay** and **Return to episode catalog** preserve the
shared match/episode contract and catalog filters.

**Export selected defensive shape** writes interval CSVs, summary/configuration JSON,
selected-frame SVG and a checksum manifest to the external cache. No download,
Body Pose read, quality rerun or index rebuild is performed by F3.1. A compatible
historical catalog snapshot can show previous Pose context, explicitly unreverified
in this XY-only session. The ordinary F2.3 **Open local episode catalog** retains its
separate all-product verification behavior. F3.4 remains a future view.

See [methodology and formulas](docs/defensive-shape-methodology.md),
[populations and denominators](docs/defensive-shape-populations.md),
[engine, visualizations and exports](docs/defensive-shape-engine.md), and
[F3.1 validation](results-F3.1.md).

## Tactical Episode Explorer

Choose **Match Replay, Body Pose & Tactical Explorer → Tactical Episode Explorer — F2.3**,
then **Open local episode catalog**. Each row is one official phase, with original
period, frame identifiers, team roles and categories. The initial quick filter is
**Defensive transitions**; choose **Transitions & quick breaks**, **Defensive
blocks** or **All tactical phases** to broaden it. Counts precede advanced filters.
Optional quality filters are off initially; unknown values remain separate from zero.

Choose **Select episode**. The Episode Summary shows explicit coverage denominators
and an original-resolution timeline. Margins default to **5 seconds before and
after**, with 0/2/3/5/10/custom options. **Inspect indexed window** checks available
observations, period/source clipping and gaps without filling missing records.
**Open in Match Replay** and **Open in Body Pose Explorer** share this selection;
**Back to episode catalog** restores filters and margins. Previous/Next follows
the current filtered order. No index or pose cache is automatically built here.

Only metadata and phases are required to browse. Missing products, incompatible
reports and unavailable coverage remain explicit. Historical F1 reports are
reused without rerunning their analyses. **Prepare episode exports** produces
full/filtered CSV, selected summary, filter configuration, selection contract,
provenance and checksums in the external cache. Original tracking/joints are not
part of these catalogue exports.

See [catalogue and filters](docs/tactical-episodes.md),
[indicator definitions](docs/episode-indicators.md),
[explorer integration](docs/tactical-integration.md) and [F2.3 results](results-F2.3.md).

## Body Pose Explorer

**30 November 2026 UX correction:** the visible **Player skeleton (3D) / Full
pitch / Player motion** buttons are at the top, including before opening data.
The individual skeleton is the default. If the full source already exists it is
selected initially; this does not download or build anything automatically.

Choose **Match Replay, Body Pose & Tactical Explorer → Body Pose Explorer — F2.2**.
Select the local sample or full source, then **Prepare local pose cache** once.
Progress and safe cancellation are available while a portable background process
builds the external compressed cache. When complete, **Open prepared Body Pose**
verifies and reuses it. No source archive is extracted or downloaded.

Choose period and time/phase/frame interval, then **Collective**, **Individual 3D**
or **Motion sequence**. Filter teams/players, zoom the pitch, rotate the 3D camera,
review all 29 joints and provider error estimates, or play original observations.
Missing joints remain explicit; high errors do not remove them. Pose XY and XY
tracking are separate; the optional overlay requires exact verified 10/25 Hz
correspondence. Shared-time buttons preserve period/clock without copying frame IDs.

The source is nominally 25 Hz; the UI reports measured updates and skipped frames.
It does not promise 25 FPS. Export selected joints, bounded original sequences,
static SVG and provenance with **Prepare pose exports**. The 3D toolbar can save PNG.
Plotly is bundled locally; no CDN, proprietary service, video or GIF is required.
Sequences are limited to 1,501 records and 64 MiB per export. Recovery after a hard
interruption restarts traversal and never accepts an incomplete cache.

Both explorers can receive an external shared episode with explicit XY/pose frame
domain, period, phase, original boundaries and optional before/after seconds.
See the [selection contract](docs/episode-selection.md). F2.3 now publishes this
contract from the catalogue. The small **Key moments** picker described below
also remains available for official phases and dynamic events.

### Select an official moment in either explorer

After **Open local replay** or **Open prepared Body Pose**, use **Key moments**.
The default list contains official defensive transitions and defending quick
breaks, ordered by period and time. Other lists expose all official phases and
the four delivered event categories. Choose **Select moment**, leave **Seconds
before moment** and **Seconds after moment** at **5**, and click **Open selected
moment**. Switch explorers to inspect the same interval; each retains its own
frame grid. **Release shared episode** returns to independent interval controls.
See [the verified UX correction](results-F2.2-UX.md).

These lists do not rank tactical importance. Point events retain zero duration
and receive the exact requested temporal margins. Only available observations in
the same period are shown. The short sample may not contain the selected moment;
use the already-local full source for the rest of the match. The record limits
still apply and oversized intervals fail explicitly. When opening a new interval,
the 3D player selector chooses an available player if the previous player has no
joints at that frame; ordinary frame navigation preserves the chosen player.

See [cache format](docs/pose-replay-cache.md), [pose engine](docs/body-pose-replay.md),
[geometry](docs/body-pose-geometry.md) and [F2.2 results](results-F2.2.md).

## Match replay and navigation

Select a match once, then use the horizontal workspace navigation. **Data Quality
Inspector** contains Match Catalog, Data Explorer, Data Integrity, Tracking
Quality, Contextual Quality and Body Pose Quality. **Match Replay, Body Pose &
Tactical Explorer → Match Replay — F2.1** opens the replay. Body Pose and Tactical
Episode Explorer are available beside it. Defensive Intelligence and Scientific
Evaluation remain future views.
Only the active view executes. Compatible filters, prepared reports, selected
frame and visual settings survive tab changes within the session.

Press **Open local replay** after metadata, XY tracking, dynamic events and phases
are available locally with verified provenance. This verifies the four source
hashes and prepares or reuses a small external SQLite offset index. Select a
period and time window, phase or frame interval; use First/Last, ±1, configurable
steps, original-record navigation, original-frame jump or Play/Pause. Frames
are original observations, including empty frames. Show names/numbers, selection,
possession and optional trails; rotate only the view explicitly.

Tracking is nominally 10 Hz. The current UI schedules playback around 5 updates/s
and reports measured updates and skipped records. It does not interpolate or
promise 10 FPS. Export an SVG, frame CSV, selected sequence JSON and provenance
metadata with **Prepare replay exports**. All derived files remain external.
The default sequence limit is 6,001 records; narrow long intervals when requested.

See [index format](docs/replay-index.md), [replay engine](docs/match-replay.md),
[graphics](docs/replay-graphics.md), [F2.1 results](results-F2.1.md),
[scientific issues](docs/scientific-issues.md) and [technical debt](docs/technical-debt.md).
Existing sessions running an older source version may require a server restart
after updating code. No new dependency was introduced in F2.1.

## Windows desktop

Double-click `dist\Defensive Intelligence.exe` on Windows 11 x64 with
Microsoft Edge WebView2 Runtime installed. You can copy this one file to
another folder or PC. Python, Git and a separate browser window are unnecessary.
Allow a few seconds for temporary extraction before the startup screen appears.
Launching again brings back the existing window. Closing it shuts down its own
loopback server. An explicitly started Body Pose preparation can finish separately.

The application uses the same external SkillCorner cache as the source version
(`~/.cache/defensive-intelligence` or `DI_DATA_DIR`). The executable contains
no match archives, indexes or historical results. On a computer without the
cached catalog, the first catalog load needs an internet connection.
Tracking and full Body Pose downloads still require explicit action.
For startup errors check `%LOCALAPPDATA%\Defensive Intelligence\desktop.log`.

### Rebuild the executable

On Windows x64 with [uv](https://docs.astral.sh/uv/) installed, close any
running copy of this executable and run `build.bat` from the checkout.
The script creates a separate Python 3.14 environment under `build/desktop-env`,
syncs the locked application and desktop dependencies, and runs PyInstaller.
It checks the archive for runtime imports, assets and byte-for-byte copies of
the analytical modules used in evidence verification. The generated `build/` and `dist/`
directories stay out of Git. The binary is unsigned. Use a trusted local build.

## Run locally (Windows 11)

1. Install Python 3.12+ and Git (Git LFS optional if needed for tracking).
2. Extract or clone this repository to any folder.
3. Double-click `run.bat`, or in PowerShell run `./run.bat`.
4. Open the local Streamlit URL printed in the terminal (usually `http://localhost:8501`).

On Linux/macOS: `bash run.sh`.

Manual alternative (PowerShell, from the repository folder):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

On Linux/macOS, use `.venv/bin/python` for both commands after creating the environment with `python3 -m venv .venv`.

`run.bat` runs pip every launch (usually fast when packages are installed); requires network for initial installation. Subsequent exploration can use cached metadata and files offline.

## Publish from Windows

Double-click `subir_repo.bat` to open the upload menu when you intend to publish.
It uses the existing `origin`, or `DI_PUBLISH_REPO_URL` if explicitly configured,
and your existing Git identity/authentication. It publishes the current branch without force-pushing.
An extracted project is initialized on `main`; existing branches keep their names.

- `./subir_repo.bat check`: stage and inspect changes offline, without committing or pushing.
- `./subir_repo.bat push`: stage changes, ask for a commit message if needed, and push.
- `./subir_repo.bat diff`: also save the staged diff in the system temporary directory.
- `./subir_repo.bat diff-only`: stage changes and save that diff without network access or publication.

The script requires Git and Windows PowerShell. It excludes private files, data,
and caches, and checks pending history for blocked paths, private-key headers,
and files of 95 MiB or more. These checks do not detect every possible secret.
It stops if `origin` points elsewhere or the current remote branch needs integration.

CSV files are limited to fixtures directly under `tests/fixtures/` and documentation
directly under `docs/`. For a new documentation CSV, add its exact filename to
`docs/.gitignore` (for example, `!/review-notes.csv`) alongside the file. Use only
letters A–Z or a–z, digits, periods, underscores and hyphens, starting with a letter
or digit. The script also recognizes exact `!docs/filename.csv` entries in the root
`.gitignore`. It checks the staged rules and each pending commit's own rules.
Wildcards cannot authorize documentation CSVs. Keep match data and exports outside Git.

## Reproducible dependencies

`pyproject.toml` declares the runtime/dev dependencies; `uv.lock` fixes the cross-platform resolution and artifact hashes. `requirements.txt` and `requirements-dev.txt` are generated, pinned exports with hashes for the existing pip launchers. Do not edit those exports manually. No new runtime libraries were added for F1.1 or F1.2.

With [uv](https://docs.astral.sh/uv/concepts/projects/sync/):

```bash
uv sync --locked
uv run --locked python -m streamlit run app.py
uv run --locked python -m pytest -q -p no:cacheprovider
```

To update dependencies intentionally and regenerate both pip exports:

```bash
uv lock
uv export --locked --no-dev --no-emit-project --output-file requirements.txt
uv export --locked --no-emit-project --output-file requirements-dev.txt
uv lock --check
```

The launchers also restore pip with `ensurepip` when a uv-created environment lacks it. Run `uv sync --locked --inexact` to retain already-installed auxiliary tools such as pip. uv/pip caches stay outside the repository. A portable lockfile does not mean every platform has been executed: see [the execution report](results-F1.1.md).

## What it does

- Resolves a SkillCorner Git commit, reads `data/matches.json`, `MANIFEST.json` and the repository tree at that same revision, and stores one coherent metadata snapshot.
- Reads `data/bodypose/MANIFEST.json` to mark full Body Pose for the matches listed by SkillCorner; adds the sample file separately.
- Reads the recursive GitHub repository tree to mark available match metadata, tracking, dynamic events and phases-of-play files.
- Distinguishes **remote available**, **local downloaded** and **not checked** (offline without tree).
- Selects one match and one dataset; downloads **only after button click**.
- Shows first ten data records/frames, field lists, file size, and — when explicitly requested — exact streaming counts of rows/frames and basic player detection/pose counts.
- Exports the catalog and previews as CSV.
- Records small downloads and later inspections in external provenance event files. An old F0 file gets an observation with an unknown download date, never an invented receipt.
- Adds **Data Quality Inspector** for existence, LFS pointers, size/hash comparison, JSON/JSONL/CSV structure, ZIP/GZIP completeness, null/empty values and malformed records. Export the results as JSON or CSV.
- Audits inconsistent metadata without editing the original status or automatically excluding matches.

## Quality and eligibility

Select a match/dataset and press **Run quality inspection**. A **Complete quality scan** streams the local content and computes available integrity checks. Clearing it inspects only a preview for CSV/JSONL; it does not certify the unread tail or compressed checksum. Ordinary JSON is fully parsed only up to 16 MiB. A missing local asset is `NOT_EVALUATED`, not a corrupt file.

The five check states are `PASS`, `WARNING`, `FAIL`, `NOT_EVALUATED`, and `NOT_APPLICABLE`. Nulls/empty structures produce `WARNING` and may be legitimate. A format/integrity `PASS` does not establish tactical validity or competition eligibility. Inspect the per-check results, mode and `count_exact`, not only the summary.

Eligibility defaults to **Unverified**. Configure `config/eligibility.json`, or set `DI_ELIGIBILITY_FILE` to a JSON file (relative paths resolve from the project root). `Confirmed` and `Excluded` both require a nonempty `evidence` reference. This configuration is a human-reviewed assertion; the app does not independently verify its evidence. Example with a placeholder ID:

```json
{"schema_version": 1, "matches": {"MATCH_ID": {"status": "Confirmed", "evidence": "Official eligibility reference"}}}
```

The rule `not_started_with_data` flags any match marked `not_started` that has play data available. It never rewrites the status or eligibility. No specific match IDs are embedded in the rule.

**Record semantics:** CSV record = data row; JSON record = top-level item/key; JSONL record = time frame, **not** player or joint. The Body Pose profile additionally counts players with joints and joint observations. A fast 10-frame preview deliberately leaves `Records` uncounted.

## Storage and competition portability

- Source code, configuration and tests are portable. No absolute user paths are embedded.
- Data/cache default: `~/.cache/defensive-intelligence`, outside the repo. Set `DI_DATA_DIR` to an external path to override; a location inside the project is rejected.
- A new user can clone and run without preloading multi-GB assets. Initial catalog connection required; cached catalog works offline afterwards.
- Large files are never committed to the analysis repository; `.gitignore` protects them.
- The generic explorer keeps a 20 MiB small-asset ceiling and discovers the Body Pose sample from the manifest. Its full-file guards remain unchanged. Full XY and full Body Pose use their separate confirmed quality workflows below.
- ZIP/GZIP inspection is incremental and never extracts archives. Downloaded originals are never rewritten; failed transfers are rejected and recorded. Existing corrupt files remain available for review.
- Git Blob SHA-1, content SHA-256 and Git LFS OID SHA-256 are separate fields. Unknown expected values remain unverified. Later catalog refreshes do not change the reference in an existing download receipt.
- Cache subdirectories: `metadata/catalog.json` (snapshot), `data/` (original small assets), `provenance/` (event JSON), and optional external verification exports. F0 metadata remains readable with a warning that its source revision is unknown.
- **Availability ≠ local access ≠ eligibility.** SkillCorner's official competition statement describes 10 XY matches. The live repository may contain more entries; the explorer lists `matches.json` faithfully without assuming all entries are contest-eligible.
- Attribution: all upstream data belong to SkillCorner / its declared license and dataset terms. Check redistribution requirements before bundling a demonstration dataset.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src app.py
```

On Linux/macOS, replace `.\.venv\Scripts\python.exe` with `.venv/bin/python`.

Tests use tiny synthetic fixtures and block application network calls; no remote data or accounts required. AppTest needs OS-local sockets, even for offline tests. Execute outside a socket-blocking sandbox if required; do not skip the interface suite.

## Known limitations

- GitHub unauthenticated API calls may hit a rate limit; cached metadata remains available.
- Network downloading is synchronous. Do not interrupt a transfer; `.part` files signal incomplete attempts.
- Exact counts require a full parse. Structurally valid truncation cannot be proven without a trusted expected size/hash/count.
- The preview intentionally flattens frame-level descriptors instead of displaying giant nested per-player JSON blobs; richer per-player views belong in F1.
- Generic structural checks remain unchanged. Separate engines evaluate XY, context and descriptive pose quality. Tactical interpretation remains out of scope.

## Documentation

- [Provenance and quality semantics](docs/data-integrity.md)
- [Technical decisions and limits](docs/decisions.md)
- [F1.1 execution results and tested platforms](results-F1.1.md)

## F1.2 Tracking Quality

Use **Tracking Quality** to select a match and inspect its local availability. Full
analysis runs only after **Analyze complete XY tracking**; changing controls does
not rerun it. Choose 1, 5 or 10 second timeline bins and configurable apparent
movement review thresholds. Tables and charts retain their numerators and denominators.
The five downloads export the complete summary and player, period, timeline and issue tables.

Large downloads are disabled by default. For an explicitly authorized match, set
`DI_TRACKING_MATCH_IDS` to its ID (comma-separated IDs only if each is authorized)
before launching the app. In PowerShell, for example:

```powershell
$env:DI_TRACKING_MATCH_IDS = 'AUTHORIZED_MATCH_ID'
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Press **Prepare XY download**, review the pinned source, expected size and SHA-256,
check the explicit confirmation and press **Download confirmed XY**. The downloader
checks disk space and atomic no-replace publication support before transferring.
Originals are preserved on failure. A valid existing file is verified and reused.
This XY workflow cannot download Body Pose. The Git LFS executable is not required.

The metadata JSON must be local and match the tracking source revision. Download
that small file through the original explorer if needed. For local analysis via CLI:

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m defensive_intelligence.tracking_cli --match MATCH_ID --bin-seconds 5
```

On POSIX, use `PYTHONPATH=src .venv/bin/python -m defensive_intelligence.tracking_cli ...`.
The CLI only downloads when the operator explicitly supplies `--download-confirmed`;
that flag authorizes the single `--match` argument. Do not use it for other matches
without authorization. Normal analysis is offline and reads originals without changing them.

Results live under `<external cache>/derived/tracking-quality/<identity>/<run>/`.
Identity incorporates content/metadata hashes, source revision, analyzer version and
configuration. Each run retains five aggregate files, a completion manifest and an
execution-memory record; no second copy of original tracking is created.

`WARNING` is a review signal, not a finding of corruption. Missing possession player IDs
and out-of-pitch positions may be legitimate. Coverage uses metadata participation
intervals, not a fixed 22-player assumption. Eligibility remains a separate decision.

- [Schema, formulas, rule semantics and limits](docs/tracking-quality.md)
- [F1.2 execution results](results-F1.2.md)

## F1.3 Contextual Data Quality

The **Contextual Data Quality** section joins local metadata, Dynamic Events,
Phases of Play and XY tracking from one verified source revision. It runs only
after **Analyze contextual quality**. Period/window filters and configuration
changes do not rerun the analysis; press the button again to apply new settings.
The inspector exposes conditional field coverage, IDs/categories, phase intervals,
event associations, issues and an integrated timeline. EPV and pressure are read
from the delivered fields; no new model or tactical score is calculated.

Reuse existing metadata, phases and tracking. A missing input disables analysis.
The contextual download control only requests the small Dynamic Events CSV,
requires `DI_CONTEXT_MATCH_IDS` plus checkbox confirmation, and never downloads
tracking or Body Pose. Set that variable only for explicitly authorized matches.
The baseline execution authorized just match 1925299 at the revision recorded in
the results. Source expectations and all input hashes are checked before analysis
and originals are checked again afterwards, including an existing Body Pose sample
for preservation only. Eligibility remains **Unverified**.

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m defensive_intelligence.contextual_cli --match MATCH_ID --bin-seconds 5 --tolerance-seconds 0 --event-anchor start
```

On POSIX, use `PYTHONPATH=src .venv/bin/python -m defensive_intelligence.contextual_cli ...`.
The optional `--download-events-confirmed` flag authorizes only the Dynamic Events
CSV for the single `--match` argument. Normal analysis performs no downloads.
`--coverage-thresholds 0.5,0.75,0.9,0.95,1.0` sets descriptive transition scenarios.
All commands work from the cloned directory; the app and engines also have tests
for a different current working directory.

Results live under `<external cache>/derived/contextual-quality/<identity>/<run>/`:
three JSON summaries, ten CSV tables, a manifest with output hashes, and execution
metrics. Identity includes input hashes, revision, analyzer version and settings.
The same reports can be downloaded from Streamlit. No new dependency was added.

Exact event matching uses match + period + frame; temporal fallback remains within
the period, with explicit tolerance (zero by default). Phase intervals are
`[start,end)` and paired offensive/defensive roles do not duplicate observations.
Clock conflicts are reported, and excluded from spatial comparisons. Spatial
differences remain descriptive under the documented transform; engagement-event
orientation is unresolved. Conditional nulls and gaps between phases are not
automatically defects. Coverage thresholds do not establish scientific sufficiency.

- [Observed schemas and official contracts](docs/contextual-data-contracts.md)
- [Synchronization, denominators and performance limits](docs/contextual-synchronization.md)
- [F1.3 execution results and limitations](results-F1.3.md)

## F1.4 Body Pose Quality

Select **Body Pose Quality**, a match, and **sample** or **full**. Existing metadata,
XY, Dynamic Events and phases are required from one verified GitHub revision.
Press **Analyze Body Pose quality** to validate and stream the chosen file. The
sample must pass its manifest frame/joint counts before the full download is
enabled. A successful saved analysis can be reopened with **Load saved Body Pose
report**, without scanning originals again. The interface clearly identifies the
saved validation date; loading a report does not revalidate original files.

For an explicitly authorized match only, set `DI_POSE_MATCH_IDS` before starting
Streamlit. Analyze its sample successfully, prepare the full source, review size
and immutable Hub revision, confirm, then download. The transfer checks manifest
size/SHA-256, available space, expected ZIP member, decompression bounds and CRC.
It publishes atomically without replacing originals. No second match is downloaded
automatically. The contextual and generic explorers cannot trigger this transfer.

```powershell
$env:PYTHONPATH = 'src'
.\.venv\Scripts\python.exe -m defensive_intelligence.pose_cli --match MATCH_ID --scope sample
.\.venv\Scripts\python.exe -m defensive_intelligence.pose_cli --match MATCH_ID --scope full
```

For an authorized full download, add `--download-confirmed` to the second command.
That flag applies only to its single match and first reruns the sample gate.
On POSIX use `PYTHONPATH=src .venv/bin/python -m defensive_intelligence.pose_cli ...`.
The final F1.4 reference execution authorizes only match 1925299; other IDs require
separate authorization. Eligibility remains **Unverified**.

Options include `--bin-seconds 5`, `--error-thresholds-cm 10,20,40` and
`--segment-change-review-m 0.2`. Thresholds generate review scenarios, not validated
scientific cutoffs. Ctrl+C interrupts CLI work safely; Streamlit Stop is checked
at progress updates. Interrupted work does not certify a new complete report.

Body Pose is at 25 Hz, XY at 10 Hz. Exact grid matching uses `2P=5T`, then checks
period, timestamp and player identity. The app never invents interpolated positions.
It separates missing pose, missing joints, invalid coordinates and estimated error.
The 29-node skeleton is an **aggregate quality schematic**, not an actual pose.
Colors can show availability, approximate median/p90 error, or an exact threshold
proportion. Period/window and schematic filters do not rerun full analysis.

Results are stored under `<external cache>/derived/body-pose-quality/<identity>/<run>/`:
two summary JSONs, thirteen CSVs, a reloadable aggregate JSON snapshot, output hash
manifest and execution metrics. Original ZIPs remain compressed; no full JSON or
per-joint observation table is written. No new library is required. Quantiles use
bounded deterministic histograms, with method and bounds included in reports.

The initial official archive contains a small AppleDouble companion alongside the
expected JSONL; only that bounded companion is admitted and CRC-checked. The
sample's declared phase index also differs from the interval association in the
pinned phases CSV. Both findings are recorded without changing originals.

- [Body Pose contracts and official sources](docs/body-pose-data-contracts.md)
- [Quality, synchronization, denominators and resource limits](docs/body-pose-quality.md)
- [Open scientific issues](docs/scientific-issues.md)
- [F1.4 results, measured resources and limitations](results-F1.4.md)

The section above documents the accepted F1.4 workflow. Current authorization is
F2.2 using already-local data; no new downloads are part of this increment.

## Upstream sources

- https://github.com/SkillCorner/opendata
- https://github.com/SkillCorner/opendata/blob/master/data/matches.json
- https://github.com/SkillCorner/opendata/blob/master/data/bodypose/MANIFEST.json
- https://huggingface.co/datasets/SkillCorner/opendata-bodypose


### F3.6B — targeted resource controls

The sidebar Resource settings selects **Eco** (default), Balanced or Performance,
explicitly pins an episode catalog when several compatible catalogs exist, and
releases this session's loaded models. Profiles change retention and display cadence,
never scientific precision, populations or parameters. `DI_RESOURCE_PROFILE` sets
the initial profile. Reopen local evidence after an explicit release.

See [F3.6B operational contracts](docs/f3.6b-operational-contracts.md) for portable
artifact references, verified parent reuse, memory ownership, single-task checkpoints,
KEEP-only storage administration and the Smoke / Development / Regression / Scientific
Validation commands. New Readiness exports include a separately identified portable
representation. Historical raw derivatives retain their legacy format.

Discover the game. Understand the evidence. Teach the game.

F3.6B validation and limits: [results-F3.6B.md](results-F3.6B.md).

### UX-003 — navigation and validation references

Existing navigation now displays stable F*/SB* prefixes while retaining original
option values, widget keys and selection behavior. Begin with the
[manual validation reference](docs/ui-manual-validation-reference.md); the complete
[control inventory](docs/ui-navigation-inventory.md) also has
[JSON](docs/ui-navigation-inventory.json) and [CSV](docs/ui-navigation-inventory.csv)
exports. [Automation references](docs/ui-automation-reference.md) distinguish
verified selectors from proposals. [UX-003 results](results-UX-003.md) record tests,
screenshots, integrity boundaries and limitations. Explicit user visual acceptance
is pending; no scientific execution or protocol freeze is authorized by this change.

## FIX-001 — Historical Readiness handoff

Historical F3.5A results open Readiness through the canonical episode selection
and existing indexed observation window. Invalid or incompatible selections show
an explicit error without an automatic analytical rerun. The user-requested F3
labels omit redundant numeric decorations; selector values and ordering stay intact.
See [results-FIX-001.md](results-FIX-001.md) and the
[exact local validation route](docs/ui-manual-validation-reference.md#fix-001--exact-historical-readiness-route-2026-12-10).
