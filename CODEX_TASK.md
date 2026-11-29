# Codex handoff — Defensive Intelligence

## Current authorized scope

F0 was accepted on Windows. F1.1 consolidates the baseline, reproducible dependencies,
external provenance, structural/integrity inspection, and configurable catalog eligibility.
The official small Body Pose sample declared in MANIFEST.json is authorized. Full tracking
and full Body Pose downloads remain disabled. No tactical metrics, external databases,
credentials, remotes, or publication. Stop after F1.1 and await authorization for F1.2.

See `docs/data-integrity.md`, `docs/decisions.md`, and `results-F1.1.md` for this phase.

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
