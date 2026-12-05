# Registro de deuda técnica

2026-11-29. Ambos elementos permanecen **ABIERTOS**; F2.1 no los resuelve.

| ID | Evidencia | Impacto | Tratamiento provisional | Criterio de resolución |
|---|---|---|---|---|
| TECH-001 | Dos ejecuciones largas del completo Body Pose terminaron sin traceback; el reintento desacoplado terminó en 580,310 s. Logs y recibos descritos en results-F1.4.md | No se conoce la causa de interrupción ni se garantiza recuperación del trabajo parcial de pose | Conservar logs y originales, reutilizar el ZIP verificado; no reprocesar pose en F2.1. Los índices XY se publican con manifiesto de finalización y se reconstruyen si quedan incompletos | Reproducción controlada de la interrupción, telemetría del proceso y causa identificada; prueba automatizada del tratamiento correspondiente |
| TECH-002 | Ejecución real validada en Windows/Python 3.14.3; lockfile portátil y pruebas desde otro cwd, sin CI remoto ejecutado | Linux/macOS, otras versiones Python y un clon limpio remoto aún no tienen evidencia de ejecución | Mantener rutas relativas, caché externa, dependencias bloqueadas y pruebas offline; no publicar ni afirmar validación multiplataforma realizada | Ejecutar matriz autorizada Windows/Linux/macOS y Python soportado desde clones limpios en CI remoto, con resultados reproducibles |

Los límites de reproducción, la política de caché y la semántica no certificada
de actividad de eventos se documentan en [Match Replay](match-replay.md) y
[results-F2.1.md](../results-F2.1.md). Son límites explícitos del incremento, no
resultados científicos ni defectos atribuidos al proveedor.
## F2.2 update — 2026-11-29

- **TECH-001 remains open.** The new portable builder completed the full local
  archive, and synthetic forced process termination/recovery passes. This improves
  recovery but does not identify the cause of the historical F1.4 interruptions.
- **TECH-002 remains open.** Windows and execution from another cwd are tested.
  Linux/macOS and a clean remote clone/CI matrix were not executed or published.
- **TECH-003 — open: rendering throughput.** Full-data browser observations were
  ~2.8 collective and ~3.2 individual DOM frame changes/s in short instrumented
  runs. Server counters were ~4.49 and ~3.52 updates/s. These are not 25 FPS or
  GPU-paint measurements. Consider a bounded client playback component only in
  an explicitly authorized future increment; keep measured counters and skipping
  visible meanwhile.
- **TECH-004 — open: interrupted build cleanup/resume.** Recovery restarts the
  source stream, and an abrupt process termination may leave an ignored derived
  `.part` file. The SQLite lock releases automatically. Future resumable blocks
  and orphan cleanup require source-safe design; originals are never cleanup
  targets. No complete uncompressed JSONL is retained.

## F3.1 update — 2026-11-30

TECH-001–004 remain open. F3.1 adds selected-interval geometry and does not optimize
F2 playback or change Pose build/recovery behavior. Original full archives are not
read. New shape results are bounded by the existing 6,001 XY-record limit and a
128 MiB JSON cap; large selections can still require substantial in-memory Python
objects before serialization. Long-interval streaming and cache lifecycle management
were not introduced. Measurements distinguish derivative-cold, disk and memory
reuse; operating-system filesystem cache state is uncontrolled. See results-F3.1.

## F3.2 update — 2026-11-30

TECH-001–004 remain open. New references/detection operate on bounded existing
Shape results; there is no change to Pose recovery, playback throughput or the
unexecuted remote/OS matrix. Actual Body Pose handoff was not exercised because
F3.2 prohibits reads; routing is available only for an already-open F2 explorer.

**TECH-005 — OPEN: derivative/session memory lifecycle.** The parameter matrix
creates distinct provenance-bound derivatives, and explicitly reviewed sets can
remain in session memory. A 128 MiB serialized-file check does not cap peak Python
memory, and there is no automatic external-cache eviction. Current treatment:
bounded episode selections, explicit loads/calculations, checksum/identity checks,
reported measured process peak and result sizes. Future resolution: measured
long-session workload, a user-defined storage/memory policy and safe derivative-only
eviction; never delete originals or historical reports as cleanup targets.
# F3.3 update — 2026-12-01

TECH-001–005 remain **OPEN**. Recovery introduces no eviction/deletion policy.
Serialized 128 MiB and 6,001-record limits do not cap Python process memory.
Parameter scenarios and earlier implementation iterations remain in the external
cache. The inventory distinguishes current compatible results from all retained
artifacts. No originals or historical derivatives were removed.

Warm Recovery analysis still verifies and loads its originating F3.2/F3.1 chain;
this dominates the measured ~0.47–0.50 s warm access versus ~0.003 s detection.
Preparation/reference diagnostics and cursor/layer changes reuse stored values.
Incremental tail reuse is supported within a session; after restart, exact saved
tail identities are reusable, but subset discovery across different historical
extension identities is not implemented. This is an optimization limit, not
permission to read outside the authorized horizon.

Windows local execution and a different working directory were tested. A clean
Linux/macOS clone/CI deployment and actual Body Pose navigation remain untested.
No claim of real-time playback throughput is made. Prior issues remain unchanged.

## F3.4 update — 2026-12-01

TECH-001–005 remain **OPEN**. The real pending Breakdown/Recovery → Body Pose
handoffs were exercised in F3.4, but the separate interruption, throughput,
platform and memory issues are not closed. No automatic memory eviction, cache
deletion, original cleanup or full-match reprocessing was added.

The final full validation process peaked at 2,057,666,560 bytes (about 1.92 GiB);
the sample process at 1,073,733,632 bytes. The final source/reuse audit peaked at
651,923,456 bytes. These are process-lifetime working-set peaks, not isolated
per-function allocations. Retaining multiple scenario results and raw selected
observations is material. The 128 MiB serialized-result cap is not a RAM cap.

The final inventory retained 78 Readiness result folders, of which 39 matched
the final implementation at audit time. Readiness analyses occupied 710,199,793
bytes and exports 423,285,012 bytes, including earlier implementation iterations.
Existing Pose replay storage was 702,908,830 bytes and XY index storage 9,404,885
bytes. No originals or historical derivatives were removed. See the external
`readiness-validation/2026-12-01/final-audit.json` for the full inventory.

Warm in-memory analysis reused without original observation reads (~0.003 s);
the existing index query remains separate (~0.13 s for the selected full window).
Disk result loading (~0.35 s) parses a 26.2 MB derivative. Long-session resource
policy and FPS optimization remain future work. Linux/macOS clean-clone/remote
CI execution was not performed or implied by Windows validation.

## F3.5A update — 2026-12-01

TECH-001–005 remain **OPEN**. The integration inventories small manifests and
loads one chosen historical payload at a time, retaining compact projections.
The inherited 128 MiB serialized-payload bound is not a RAM budget. Normal view
and cursor changes reuse projections; explicit engine navigation may retain raw
engine models, indexed visual observations and additional references.

Separate process measurements and storage inventory are in results-F3.5A.md and
external intelligence-validation evidence. A lifetime process peak cannot be
attributed entirely to one engine. Manual reference release is implemented only
for the integrated card; other engines and Python's allocator may retain memory.
No automatic eviction, deletion, historical cleanup or playback optimization.
The future retention design is documented in tactical-workbench-state.md without
choosing an arbitrary memory budget. Linux/macOS and remote clean-clone CI remain
untested; direct Windows execution from another working directory was exercised.


## F3.5B update — 2026-12-02

TECH-001–005 remain **OPEN**. Workbench adds a 12-observation presentation cache
and one bounded-window Shape/Readiness map; existing XY/Pose caches and origin
models remain separate. Explicit release deletes no files. Multi-session retention
and lifetime peaks are measured, without claiming a leak or guessing a RAM budget.
See results-F3.5B.md for separate client/server measurements and storage inventory.

**TECH-006 — OPEN: inherited full-source typing diagnostics.** Baseline full-src
`ty` reports 168 diagnostics in 17 historical files, although F3.5A scoped checks
passed. New Workbench modules are checked separately. Fixing historical analytical
files would change source hashes and requires a separately authorized migration;
this increment preserves them. This issue is not a runtime test failure.

Native Plotly interaction and fragment playback require browser checks: API and
AppTest alone do not test frontend delta paths, client painting or mouse gestures.
Single-point box selection provides a verified path alongside the roster selector.
OS filesystem caches are uncontrolled. Linux/macOS and remote clean-clone CI remain
untested; no publication or new environment-specific source paths were introduced.

## F3.6A update — 2026-12-03

TECH-001–006 remain **OPEN**. See [memory/storage characterization](resource-memory-and-storage.md)
and [typing triage](resource-static-typing.md). Two sequential three-round sessions
and explicit expiry did not establish a leak; allocator versus live ownership is
not fully separated. Full-src typing is again 168 diagnostics in 17 files, with
all 634 baseline tests passing. No automatic eviction/deletion or mass typing fix.

**TECH-007 — OPEN: catalog-context receipt can vary under the same Shape scientific
identity.** Fresh bounded recomputation chose a newer compatible F2.3 catalog by
mtime (`shape_runtime.catalog_snapshot`). Historical receipt identity
`84b3ca20f03d1c2247512ad0d26c31e104a9a2699408bde245c184be3b13d2c0`
became `a0d3c470c7f6dae1b9466526e73090c6f689fcf55495ff57193c31f2561a06a3`.
All scientific values, source/implementation identities and parameters matched
exactly after separating that receipt and top-level timings. Risk: contextual
provenance is not byte-stable on fresh recomputation even when scientific identity
is stable. Proposed resolution: explicit catalog-context identity/pinning contract
and versioned migration; never silently rewrite historical receipts or exclude
scientific fields from comparisons. No fix is made in F3.6A.

**TECH-008 — OPEN: machine-local folder in Readiness quality provenance.** The
historical `quality_reference.folder` contains an absolute local cache path. It
is not a scientific variable, but raw derivative copies are not ready for sharing
or relocation without a documented provenance representation. No historical
artifact or engine is changed. The two newly computed diagnostic copies redact
that field to DATA/HOME only after exact comparison, update their own checksums,
and set `complete=false, diagnostic_only=true` so analytical loaders reject them.
The privacy audit found no remaining personal path in the new evidence tree.
Future resolution requires portable quality-reference identifiers and explicit
version/compatibility treatment, never silent rewriting of historical results.

## F3.6B update — 2026-12-03

TECH-001–008 remain tracked; SCI-001–023 are unchanged. TECH-003 remains open:
server-rendered playback is not a 10/25 FPS frontend implementation. Eco uses a
conservative one-second minimum refresh, with measured-render backpressure.

TECH-005: session-owned bounded caches, one Readiness observation window, match
cleanup and explicit all-model release now mitigate retention. Global byte-aware
admission, allocator attribution and an automatic persistent-cache lifecycle remain
unimplemented. No historical or temporary file is deleted. Do not treat RSS retained
after release as either proof of a leak or proof that live objects remain.

TECH-006: two nullable UI-boundary findings corrected, 166 original findings remain.
The 38 protected modules remain byte-identical; no suppression or numerical cast.
See [typing decisions](f3.6b-typing-decisions.md).

TECH-007: deterministic explicit-pin resolution is implemented in production
preparation adapters and tested against ambiguity, order/mtime, missing/mismatched
identity and checksum. Legacy protected ShapeRuntime retains its historical loader
for historical compatibility; direct callers must opt into ManagedShapeRuntime.
The current receipt and historical result receipt remain distinct. Retain this
issue as a legacy-API boundary, not as an unresolved selection in the new UI path.

TECH-008: new portable artifacts/Readiness exports have separate v2 identities and
DATA-relative references, checked under two roots. Historical raw derivatives and
protected engine serialization remain legacy; do not share raw copies as portable
exports. No auto-migration or historical checksum rewrite is performed.

## F4.1 update — 2026-12-03

TECH-001–008 remain tracked. TECH-005 remains OPEN: no automatic global memory
admission/eviction or persistent-cache deletion policy is introduced. F4.1 adds only
stdlib research declaration validators and synthetic tests; no dependencies,
statistical executor, downloader, UI, protected-engine fix or historical migration.
The 166 inherited source typing diagnostics remain a separate technical backlog.

The published JSON Schema is explicitly structural. Cross-field scientific state,
count, censoring, identity, reference and approval consistency require the semantic
validator. Neither can certify scientific truth, actual human approval, adequacy of
independent clusters or official Cup eligibility. Future contract evolution must
retain immutable prior versions and separate operational from scientific identity.

## F4.1R update — 2026-12-05

TECH-001–008 remain tracked, including TECH-005 automatic memory/eviction and the
166 inherited typing diagnostics. No unrelated fix, dependency, cache deletion,
index reconstruction, scientific worker, deep profiling or UI is introduced.
Review contracts are additive and preserve schema1.0.0 and its tests. A source
verification record certifies documentary provenance only, not scientific truth,
human approval of a newly generated identity, payload completeness or statistical
adequacy. PySport's saved raw HTML is an application shell; its substantive rules
were verified through the rendered official page, with that archival limitation
explicitly recorded. Public-source changes require a future documentary amendment.
