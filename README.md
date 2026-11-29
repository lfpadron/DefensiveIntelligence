# Defensive Intelligence — SkillCorner Open Data Explorer

**Phase F1.1 / v0.2:** explore the official SkillCorner Open Data catalog, record provenance, and inspect file integrity and structure. Full tracking and Body Pose downloads are disabled. There are no tactical metrics or competition eligibility assumptions.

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

Double-click `subir_repo.bat` to open the upload menu. It targets
`https://github.com/lfpadron/DefensiveIntelligence.git`, uses your existing Git
identity/authentication, and publishes the current branch without force-pushing.
An extracted project is initialized on `main`; existing branches keep their names.

- `./subir_repo.bat check`: stage and inspect changes offline, without committing or pushing.
- `./subir_repo.bat push`: stage changes, ask for a commit message if needed, and push.
- `./subir_repo.bat diff`: also save the staged diff in the system temporary directory.
- `./subir_repo.bat diff-only`: stage changes and save that diff without network access or publication.

The script requires Git and Windows PowerShell. It excludes private files, data,
and caches, and checks pending history for blocked paths, private-key headers,
and files of 95 MiB or more. These checks do not detect every possible secret.
It stops if `origin` points elsewhere or the current remote branch needs integration.

## Reproducible dependencies

`pyproject.toml` declares the runtime/dev dependencies; `uv.lock` fixes the cross-platform resolution and artifact hashes. `requirements.txt` and `requirements-dev.txt` are generated, pinned exports with hashes for the existing pip launchers. Do not edit those exports manually. No new runtime libraries were added for F1.1.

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
- F1.1 blocks full tracking/Body Pose downloads in both the UI and downloader. Only small assets are allowed, with a 20 MiB transfer ceiling. The Body Pose sample is discovered from the manifest.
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
- Structural checks do not validate the full domain schema, timing continuity, pose anatomy or tracking quality. These require a later authorized phase.

## Documentation

- [Provenance and quality semantics](docs/data-integrity.md)
- [Technical decisions and limits](docs/decisions.md)
- [F1.1 execution results and tested platforms](results-F1.1.md)

F1.1 is the current scope. F1.2 requires new authorization.

## Upstream sources

- https://github.com/SkillCorner/opendata
- https://github.com/SkillCorner/opendata/blob/master/data/matches.json
- https://github.com/SkillCorner/opendata/blob/master/data/bodypose/MANIFEST.json
- https://huggingface.co/datasets/SkillCorner/opendata-bodypose
