# TECH-005 — memory and storage characterization

F3.6A, 2026-12-03. TECH-005 remains **OPEN**. No eviction, cache deletion or
memory policy is implemented. Measurements and the scope of inference are in
[results-F3.6A](../results-F3.6A.md).

## Ownership and release

| Object | Owner / sharing | Existing bound | Lifecycle / release |
|---|---|---|---|
| XY raw observations | `ReplayEngine.cache`; shared by references to that engine inside one session | 512 observations | LRU replacement; Workbench release does not clear this cache |
| Pose raw observations | `PoseEngine.cache`; may share XY engine | 32 observations | LRU replacement; not the segmented disk cache |
| XY index / Pose segments | External DATA, source/config identity | Disk availability and builder constraints, no total retention ceiling | Reopened with existing identity checks; no audit rebuild or deletion |
| Shape result | `ShapeRuntime.last_result` plus UI bundle references | Last runtime result; serialized result cap 128 MiB | Replacement drops only this reference; other session models can still retain it |
| Breakdown | Runtime bundle/result/prepared references and diagnostic geometry | Selected interval; no overall RAM ceiling | Origin models can retain prepared geometry after leaving a view |
| Recovery | Runtime `prepared`, `results`, `extensions` | Per-result serialized bound; no total dictionary eviction | Lifetime of owning runtime and borrowed parents |
| Readiness | Runtime `states`, `geometry`, `results` | Bounded requested interval/result; dictionaries can accumulate selections/configurations | No automatic eviction; 128 MiB serialized bound is not RAM bound |
| Integrated projections | `EvidenceResolver.projections`, one entry per engine | Four engine slots; variable bytes | `release()` clears projections; verification stamps/timings can remain |
| Workbench observations | `WorkbenchRuntime.states` | 12 transformed observations | LRU replacement; explicit release clears, then next render repopulates current frame |
| Workbench visual maps | Shape population rows and Readiness rows, bounded to selected clock window | Interval bound, not a byte budget | Explicit release clears maps, evidence, moments and timeline |
| Window descriptors | Workbench `rows`, `windows`, source runtimes | One authorized XY/Pose window per runtime | Survive explicit Workbench release; keep indexed access possible |
| Figures and transport payloads | Local renderer variables, Streamlit elements/media and frontend | One active action view and optional contextual graph; payload size varies | Rerender replaces application elements; allocator/server/browser lifetimes differ |
| Session state | `_workbenches`, `_shapes`, `_breakdowns`, `_recoveries`, `_readiness`, `_intelligence`, navigation and widget keys | Match-scoped references; no global byte admission policy | Explicit release handles selected references; session closure removes session ownership |
| Shared references | Navigation borrows same Shape/Pose objects within session | Identity/window compatibility checks | Dropping one owner does not prove no other owner remains |
| Across sessions | Python imports, allocator, Streamlit services/media/cache infrastructure | Framework lifetime; no application `st.cache_resource`/`cache_data` engine singleton found | No massive concurrency test; do not attribute all process RSS to one session |

The diagnostic seeded one historical Workbench, not every analytical control's
raw model. This explains why its server peak is lower than the previous broader
F3.5B navigation run. It cannot rule out retention when all engines are opened.

Two sequential agent sessions performed three rounds each. Loaded/after-release
RSS (MiB): session 1 **291.7/285.4, 303.2/292.1, 303.3/296.2**; session 2
**316.2/291.2, 304.9/294.6, 304.7/298.3**. Explicit release removed all four
evidence projections and visual maps; the current rendered state repopulated one
presentation entry. Source caches and two window queries remained. Reopening
chosen evidence deliberately reloaded it; cursor/perspective changes did not.

Both agent sessions expired after the diagnostic-only 10-second idle TTL; a later
request returned `unknown_session`. RSS immediately after expiration remained
approximately **296.2 / 298.3 MiB**. Session closure is confirmed; this does not
prove memory was returned to the OS. Small post-release rises and allocator/native
retention cannot establish a leak. Loaded memory stabilized by rounds 2–3; no
six-round expansion per session or mass concurrency was justified.

One later browser session exercised eight short playback samples sequentially.
Its last retained counts were 12 presentation states, 14 XY raw records, 21 Pose
raw records, 4 projections, 204 Shape rows and 2,000 Readiness player rows. Server
sampling peaked at **365.9 MiB** across the two API sessions and later browser,
with at most 30 threads. Native/service threads do not mean 30 scientific workers.
The server and its launcher were terminated after the tab closed.

## Storage inventory and retention proposal — DRY RUN

`resource_audit.py inventory` uses relative DATA paths, file sizes and small
manifests. It records identity, implementation/version, source provenance, completion
and parent/anchor dependencies. `current_compatible_manifest` means metadata is
compatible with the verified reference source family, **not** that every payload
was rehashed or scientifically validated. Older/unknown metadata is preserved.
The six originals and seven selected historical analyses have separate exact hashes.

| Class | Proposed future treatment, requiring approval | This audit |
|---|---|---|
| Originals | Never automatic eviction | KEEP |
| Scientific evidence, published/pinned results and exports | Preserve with manifest and full dependency closure | KEEP |
| Current compatible scientific results | Preserve active references; future explicit user pins and reachability | KEEP |
| Prior implementations | Retain reproducibility; review migration/compatibility before any disposal | KEEP |
| Indexes and segmented access caches | Potentially regenerable only from available verified originals and recorded config; costly regeneration is explicit | KEEP |
| Quality and validation evidence | Preserve historical decisions, failures and negative results | KEEP |
| Presentation projections/figures | Future in-memory bounded eviction may be safe after ownership tests; user-valued exports are separate | KEEP |
| Incomplete/temporary or unclassified files | Verify no live owner, resume dependency, audit/publication reference or sole evidence before even proposing deletion | KEEP |

Age is insufficient. A future dry-run deletion plan must list candidate bytes,
owners, identity/dependency reachability, pin/publication status, verified rebuild
recipe, cost and reversal strategy. Unknowns default to preserve. No cleanup
command or deletion policy is included in this increment. The initial and final
inventories include all prior validation iterations, including the failed diagnostic
comparison; no earlier evidence is removed.
