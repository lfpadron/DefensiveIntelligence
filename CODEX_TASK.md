# Codex handoff — Defensive Intelligence

## Current authorized scope

F1.1 is preserved in `055528b` (parent F0 `9a1eeac`). F1.2 was accepted by the user
after Windows manual review and consolidated independently as local commit
`b7db3d92826e69d4623450d444e8d1f7a4e71176` after all 144 baseline tests passed.

The user's F1.3 attachment authorizes contextual data quality and synchronization
for match 1925299 (Brisbane Roar / Perth Glory, 2024-12-21), source revision
`4340d274572876239c154c90bc507a9b3250a656`. Only its Dynamic Events CSV and necessary
official documentation may be downloaded in F1.3. Reuse metadata, phases and full
XY already authorized in F1.2. Inspect the existing Body Pose sample for preservation
only. IDs are execution parameters, never business-rule constants. Eligibility stays
Unverified. Full Body Pose and other match downloads remain unauthorized.

F1.3 adds independent engines, explicit UI analysis, conditional field quality,
period-safe joins, spatial differences under documented conventions, timeline,
offline tests and external reports. Read existing EPV/pressure fields only; no
recalculation, tactical metrics, pressure models, smoothing, correction, animation,
external databases or predictive models. Do not modify originals or remotes,
execute `subir_repo.bat`, or publish. Stop after F1.3; await F1.4 authorization.

See `docs/contextual-data-contracts.md`, `docs/contextual-synchronization.md`,
`docs/decisions.md`, and `results-F1.3.md`. F1.1/F1.2 engines remain unchanged.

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
