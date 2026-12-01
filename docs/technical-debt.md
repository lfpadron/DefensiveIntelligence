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
