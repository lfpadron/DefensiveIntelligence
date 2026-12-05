# Future incremental execution and resource plan — 0.1.0-draft

Design only: no executor, scheduler, new estimator or multi-match run is implemented.
Reuse F3.6B TaskIdentity and Checkpoint when separately authorized. A task identity
must include match_id, episode/period/selection, hypothesis_id, scientific configuration,
source revisions/checksums, implementation hashes, protocol scientific ID/version,
registry version and analysis-plan version. Add these under scientific_configuration
and implementation of the existing identity; do not alter its historical definition.
Operational profile, elapsed time and worker budget remain outside scientific identity.

Proposed sequential boundaries: verify metadata/eligibility → verify required local
sources → reuse compatible indices → derive bounded existing-engine evidence →
evaluate one approved hypothesis/scenario → write effects/flow/passport references →
verify and commit checkpoint. Each boundary is atomic; only verified complete steps
are reusable. Cancellation stops before the next boundary and records completed
references. Resume validates identities and artifact hashes; changed protocol,
source, configuration or implementation invalidates reuse. A failed step records
the error and leaves prior completed evidence intact, never a zero effect.

Default Eco, one worker, sequential match/episode/scenario work. Existing diagnostic
stop limits are 180 s and 1.5 GiB per diagnostic worker, not app-global guarantees.
Check memory/headroom and expected source/derived size before authorization. Do not
delete originals, historical derivatives or caches. TECH-005 automatic memory/eviction
policy remains open; existing bounded lifecycle support is not a global solution.

## Scenario-based estimates, not benchmarks

No historical analyses are rerun to estimate F4 cost. Reuse F3.6A/F3.6B measured
bounded workloads as context only; whole-match or multi-match cost is unknown.
Track cold preparation, warm verified reuse, reference construction, hypothesis
evaluation, scenario evaluation, export, checkpoint verification, peak worker RSS
and derivative bytes separately.

| Planning scenario | Proposed scheduling envelope | Unknowns / stop behavior |
|---|---|---|
| Metadata and contract validation | Small files, sequential; no tracking/Pose parse | Declared sizes may be LFS pointer sizes; do not project archive cost from them |
| One authorized bounded XY episode | One existing engine task followed by one approved hypothesis task | Abort at diagnostic limits; cache/source shape may change cost |
| One authorized bounded Pose episode | Independent budget and source verification after XY feasibility | 25 Hz, joints and decompression differ; XY timing is not a Pose estimate |
| Additional eligible match | Admit only after metadata/quality review and storage estimate | No linear multiplication of one episode/match timings; reuse and coverage vary |
| Sensitivity batch | Stage one-factor scenarios first, one worker, checkpoint per scenario | Cartesian interactions can grow sharply; approve expanded scenario set separately |

A scheduling cap such as “one 180 s diagnostic worker” is not a predicted runtime.
Do not claim warm reuse means no verification I/O; bounded hashes/metadata reads are
expected. Future evidence manifests record requested vs completed tasks, cancellation,
errors, actual resources and result references, with no invented multi-match N.
