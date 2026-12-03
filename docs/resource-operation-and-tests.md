# Proposed test and operation profiles — F3.6A

These are proposals, not new runtime defaults or reduced acceptance requirements.
The initial 634-test run is the sole full regression run in this increment.
`test-inventory.json` records all case durations, module totals and the 22 existing
`validate*.py` scripts. Durations are one sequential Windows observation, including
pytest setup/teardown, not stable cross-machine budgets. The full run's JUnit file
is the source of the inventory; no collection or repeated full suite was needed.

| Test profile | Work | Required use |
|---|---|---|
| Smoke | App startup, catalog metadata, source/no-network guards, EpisodeSelection domain/bounds, missingness and identity rejection; a few critical pure contracts | Environment changes and rapid feedback; never a substitute for regression |
| Development | Changed module tests plus producers/consumers, integration adapters and relevant app cases; diagnostics tests for this increment | Each implementation change; record the selected tests and why |
| Regression | All offline tests, compileall, dependencies/lock, scoped typing and separate inherited typing status | Milestones, merges and release candidates; 634 historical cases remain intact |
| Scientific Validation | Authorized local data, hashes before/after, independent mathematics, actual selected scenarios, exported evidence, real browser when presentation changes | Scientific/configuration/contract changes and scientific milestones, after explicit dataset authorization |

Source acquisition/eligibility, XY quality, contextual synchronization, Pose
quality, indexed replay, episodes, Shape, Breakdown, Recovery, Readiness and
integrated Workbench validation are distinct script families. Historical scripts
may permit broader work than this audit: their presence does not authorize a new
download, QC rerun, rebuild or multi-match analysis. Inventory is not an execution list.
Slow tests keep their requirements; run them sequentially with recorded timing.

## Proposed operating profiles

The measured machine has 16 logical processors and approximately 13.85 GiB RAM.
The audit's 1.5 GiB process stop condition is a measurement guard, not a validated
deployment budget. Values below are pilot ceilings requiring later acceptance.
Do not switch profiles automatically in this increment.

| Dimension | Eco proposal | Balanced proposal | Performance proposal |
|---|---|---|---|
| Analysis workers | 1 | 1 initially | Start 1; consider 2 only after memory/CPU pilot approval |
| Concurrency | Analysis or playback, sequential | One foreground activity; background work only after budget checks | Bounded queue, never all cores by default; no simultaneous full test suite |
| RAM | Explicit process/session budget based on measured workload plus reserve | Same enforcement, larger user-approved reserve if needed | Host-wide admission control before adding a worker; account for duplicated native and Python allocations |
| Preload | Current selected window only | Explicit next bounded window if affordable | Bounded prefetch only with identity and cancellation |
| Caches | Retain current evidence; explicit release | Reuse compatible references, proposed bounded ownership | Shared immutable evidence only after lifetime and isolation tests |
| Playback | Proposed 1–2 server updates/s | Existing measured cadence | Evaluate a higher cadence only with server and real-client measurements |
| Execution | Sequential | Sequential baseline | Parallel independent jobs only after scientific equivalence and resource acceptance |

No profile changes formulas, numeric precision, original observations, populations,
parameters, reference windows, evaluability, censoring or results. Skipping a
**display update** is separate from omitting an **analytical observation**; the
latter is prohibited as a performance shortcut.

For future equivalence acceptance: freeze source/implementation/configuration and
parent identities; run the same bounded fixtures and authorized real cases in each
profile; compare deterministic scientific payloads, nulls, denominators, intervals,
anchors, ordering and decisions exactly. Compare all provenance fields separately.
Timings and documented catalog receipts are not numeric tolerances. A parallel
reduction that changes numeric results requires scientific review, not a relaxed
tolerance hidden in the profile. Test cancellation, partial writes, restart,
deterministic export, cross-session isolation and corrupted/missing dependencies.

Rollback must restore the prior scheduler/cache presentation policy without
rewriting existing derivatives. No profile is implemented in F3.6A.
