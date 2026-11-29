# Defensive Intelligence — SkillCorner Open Data Explorer

**Phase F0 / v0.1:** inspect the *official SkillCorner Open Data catalog* and basic file statistics without automatically downloading large datasets. This is a foundation for defensive shape and Body Pose research, **not yet the research implementation**.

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

## What it does

- Reads `data/matches.json` and builds the match list (date, home/away, match ID).
- Reads `data/bodypose/MANIFEST.json` to mark full Body Pose for the matches listed by SkillCorner; adds the sample file separately.
- Reads the recursive GitHub repository tree to mark available match metadata, tracking, dynamic events and phases-of-play files.
- Distinguishes **remote available**, **local downloaded** and **not checked** (offline without tree).
- Selects one match and one dataset; downloads **only after button click**.
- Shows first ten data records/frames, field lists, file size, and — when explicitly requested — exact streaming counts of rows/frames and basic player detection/pose counts.
- Exports the catalog and previews as CSV.

**Record semantics:** CSV record = data row; JSON record = top-level item/key; JSONL record = time frame, **not** player or joint. The Body Pose profile additionally counts players with joints and joint observations. A fast 10-frame preview deliberately leaves `Records` uncounted.

## Storage and competition portability

- Source code, configuration and tests are portable. No absolute user paths are embedded.
- Data/cache default: `~/.cache/defensive-intelligence`, outside the repo. Set `DI_DATA_DIR` to override.
- A new user can clone and run without preloading multi-GB assets. Initial catalog connection required; cached catalog works offline afterwards.
- Large files are never committed to the analysis repository; `.gitignore` protects them.
- Body Pose full archives are ~623/644 MB compressed (about 3.3 GB **per match after expansion**). Explorer streams them **directly from ZIP**; avoids extraction.
- Git LFS tracking may be large. Downloader requests GitHub's media URL, refuses pointer-only downloads. If that endpoint fails or throttles, retrieve the real object with Git LFS and place it in the cache relative path shown in the UI.
- Full Body Pose archives use manifest size and SHA-256 verification. Note: changing upstream manifest changes expected values. For final competition reproducibility, pin SkillCorner revision and dependencies with an exact lockfile.
- **Availability ≠ local access ≠ eligibility.** SkillCorner's official competition statement describes 10 XY matches. The live repository may contain more entries; the explorer lists `matches.json` faithfully without assuming all entries are contest-eligible.
- Attribution: all upstream data belong to SkillCorner / its declared license and dataset terms. Check redistribution requirements before bundling a demonstration dataset.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m compileall -q src app.py
```

On Linux/macOS, replace `.\.venv\Scripts\python.exe` with `.venv/bin/python`.

Tests use tiny synthetic fixtures; no remote data or accounts required.

## Known limitations

- GitHub unauthenticated API calls may hit a rate limit; cached metadata remains available.
- Network downloading is synchronous; do not close the browser/tab mid-download, especially for large ZIP archives.
- Exact count requires a **full scan**; full scans of Body Pose can be slow (sequential and memory-bounded).
- The preview intentionally flattens frame-level descriptors instead of displaying giant nested per-player JSON blobs; richer per-player views belong in F1.
- The current catalog is **not** a tracking quality study: field coverage and source confidence will be implemented in a later increment.

## Upstream sources

- https://github.com/SkillCorner/opendata
- https://github.com/SkillCorner/opendata/blob/master/data/matches.json
- https://github.com/SkillCorner/opendata/blob/master/data/bodypose/MANIFEST.json
- https://huggingface.co/datasets/SkillCorner/opendata-bodypose
