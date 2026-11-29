# Codex handoff — Defensive Intelligence

## Current authorized scope

F1.1 is accepted and preserved in local commit `055528b` (parent F0 `9a1eeac`).
F1.2 authorizes incremental XY tracking quality, safe pinned-LFS downloads,
explicit Streamlit controls, offline tests and external aggregate exports.
Only match 1925299 (Brisbane Roar / Perth Glory, 2024-12-21) was authorized for a
full XY download in this execution. This ID is an execution parameter, never a
business-rule constant. Eligibility remains Unverified. Full Body Pose stays blocked.
Do not download another match, change original data, create/change remotes or publish.
No tactical metrics, EPV, smoothing, correction or external databases.
Stop after F1.2; F1.3 requires new authorization.

See `docs/tracking-quality.md`, `docs/decisions.md`, and `results-F1.2.md`.
Historical F1.1 generic inspection behavior remains unchanged.

## Historical F0 setup instructions

Set up and run this repository from its cloned or extracted project directory.

This repository is intended to be **portable to GitHub without code changes**. Do not hardcode an absolute path, local user name, private keys, or access tokens. Preserve separation of code and data cache.

## Tasks

1. If the target directory does not exist, create it; place the archive contents in that directory. If it already exists, inspect before changing anything and preserve user work.
2. Verify Python 3.12+ and Git; set up `.venv` and install `requirements-dev.txt`.
3. Run `python -m pytest -q` and `python -m compileall -q src app.py`.
4. Run `python -m streamlit run app.py`; confirm the application starts and the official catalog can be refreshed.
5. Inspect match 1925299; confirm metadata and Body Pose availability come from official `MANIFEST.json`, not inferred by fixed match IDs. Download only the *small* `match` JSON or phase CSV for a smoke test (do not download full tracking or full Body Pose unless explicitly authorized).
6. Verify first-10 preview, optional full row count, and CSV export.
7. Prepare `git init` if absent; do not commit cache/data. Do not create or push a remote repository without approval.
8. Report actual command output, dependency versions, any failures and exact file structure. Never claim an unexecuted test passed.

## Future roadmap (do not implement until F0 accepted)

F1: tracking QC (detected vs extrapolated, coverage across space/time); F2: defensive shape and breakdown metrics; F3: contextual EPV association; F4: exploratory Body Pose orientation; F5: competition reproducibility, lockfile and CI.
