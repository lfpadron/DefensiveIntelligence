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
