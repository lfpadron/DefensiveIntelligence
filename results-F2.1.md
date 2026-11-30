# F2.1 — Match Replay Engine y navegación modular

Fecha local: **2026-11-29**, America/Mexico_City. F2.1 implementado y verificado
en Windows. F2.2 no iniciado. Elegibilidad **Unverified**. Sin descargas nuevas,
sin reprocesar Body Pose, sin modificar originales y sin publicación.

## Baseline y entorno

Se reutilizó `6605e8214f76280cb86726085b9fc7f36e7cdd91`, commit existente
«selector único de partido», descendiente de `445b8c3`. Ya contiene F1.4 y UX-001;
no se duplicó ni se reescribió historia. El árbol estaba limpio al comenzar.
Las **257 pruebas iniciales** pasaron en 22,63 s: 242 de F1.4 y 15 casos UX-001.

Se reutilizó el entorno `.venv`: Python 3.14.3, Streamlit 1.67.0, pandas 2.3.3,
pytest 9.2.0 y uv 0.11.15. No se añadieron dependencias. Se mantienen requisitos,
lockfile, `run.bat` y `run.sh`. Los motores analíticos F1 no se reescribieron.

## Implementación

- Índice SQLite persistente de offsets binarios y hashes por línea, externo al
  repositorio, con identidad por fuente/versión/configuración, publicación
  atómica y reconstrucción de índices incompletos. Original siempre read-only.
- Recuperación por partido/periodo/frame, intervalos y fases; orden original,
  periodos no asignados, frames vacíos y duplicados explícitos. Consultas acotadas
  a 6.001 registros y LRU de 512 payloads; sin cargar todo el partido.
- Motor independiente de Streamlit, contexto F1.3 y reutilización de informes
  F1.2/F1.3 por hashes/revisión. Posesiones separadas, conflictos visibles,
  coordenadas OBE excluidas y valores EPV/presión sin recalcular.
- Campo SVG de 105 × 68 m con marcas reglamentarias, formas para detección,
  equipos, balón, etiquetas, selección, posesión, capas y trayectorias continuas.
  Rotación explícita exclusivamente visual; puntos fuera del campo visibles.
- Reproducción no bloqueante, periodo/fase/intervalo/frame/registro, ±1, pasos,
  inicio/fin, velocidad, pausa y contador de registros omitidos.
- SVG, CSV del frame, JSON de secuencia, metadatos y manifiesto exportables fuera
  del repositorio. No video/GIF.
- Navegación principal y secundaria solicitada mediante controles segmentados
  y ejecución condicional exclusiva. Informes, filtros y replay compatibles se
  conservan al cambiar de vista; estado dependiente del partido separado.

Documentación: [índice](docs/replay-index.md), [motor y estado](docs/match-replay.md),
[gráficos](docs/replay-graphics.md), [decisiones](docs/decisions.md).
SCI-001..008 conservadas; SCI-009..012 y TECH-001..002 registradas como abiertas.

## Validación real A–F

Partido **1925299**, Brisbane Roar FC–Perth Glory, 2024-12-21. Revisión
SkillCorner `4340d274572876239c154c90bc507a9b3250a656`. Catálogo local consultable:
20 partidos y dos con Body Pose. El explorador mostró los datos reales del
metadata JSON pequeño (28.396 bytes, 23 claves, primera vista de diez entradas).

Índice completo: **61.301 registros**; periodo 1: 30.231; periodo 2: 31.051;
no asignados: 19. Estos conteos proceden del índice completo, no de un preview.

| Caso | Periodo y referencia | Registros | Resultado |
|---|---|---:|---|
| A | P1, fase 4, [281,435) | 154 | Frame de evidencia 358; 22 jugadores; transición oficial |
| B | P1, fase 50, [5438,5549) | 111 | Frame 5493; 22 jugadores; segunda transición oficial |
| C | P2, fase 397, [49793,49919) | 126 | Frame 49856; defending_quick_break; no confusión con 406 |
| D | P1, fase 3, [173,281) | 108 | Selección dinámica medium_block; frame 227; 22 jugadores |
| E | P1, [785,795) | 10 | Cero jugadores y balón; sin arrastre de posiciones ni trayectorias |
| F | Reloj 00:45:00.00 en ambos periodos | 10 por periodo consultado | P1 frame 27010/fase 225; P2 frame 30250/sin fase; ninguna asociación cruzada |

En A–D, el 100 % de los frames tiene al menos 20 observaciones de jugador y XY de
balón. Es **cobertura disponible**, no precisión certificada. D se seleccionó
por etiqueta medium_block/low_block, al menos 50 frames y cobertura ≥95 %, sin
codificar ese índice en el motor. El solapamiento de relojes real es 2700–3023 s.
Las seis comprobaciones automáticas pasaron y sus SVG se revisaron en navegador.

Los cuatro originales utilizados conservaron exactamente estos hashes después
de la validación. Body Pose completo/muestra no se abrieron ni se reanalizaron.

| Original | Bytes | SHA-256 |
|---|---:|---|
| Match Metadata | 28396 | f4345b32c0fdd7c9990df70050b3a74f57b1992cf762e20f2a4d309bd2fba7d2 |
| XY Tracking | 97091519 | 48528be40ad82fa3e2b232e1af8d311705f7d6d119925ef199d2b59ea36fd3c9 |
| Dynamic Events | 5043601 | 2557acbdcba6547d764b9f7c277c3d7e81a4d58692d6c20c2bfa28625ae0cce3 |
| Phases of Play | 131104 | a1682a736a9cf1c311cb799f0a949f7e023dca4ebaa9dd294b138e8929271274 |

## Rendimiento medido

Máquina en uso normal, sin aislamiento de otras aplicaciones. Tiempos de pared
con `perf_counter`; memoria = máximo de vida del proceso Windows, no incremento
exclusivo del motor. «Frío» significa índice inexistente o LRU vacía, según fila;
**no se purgó la caché de disco del sistema operativo**.

| Operación | Resultado |
|---|---:|
| Construcción de índice nuevo, misma configuración final | 2,741 s |
| Tamaño SQLite | 9.404.416 bytes (8,969 MiB) |
| Reutilización y verificación de índice | 0,201 s |
| Carga inicial completa con índice existente | 0,654 s |
| Recuperar estado de frame, LRU vacía | 0,978 ms |
| Recuperar estado de frame caliente, mediana de 100 | 0,155 ms |
| Generar SVG/estado caliente, mediana de 100 | 0,299 ms |
| Pico proceso de validación del motor | 50.470.912 bytes (48,13 MiB) |
| Preparar y renderizar UI real en AppTest | 0,802 s |
| Cambiar filtro visual en AppTest | 65,4 ms |
| Cambios de vistas preparadas en AppTest | 51,4–83,1 ms |
| Render submission con trayectorias, AppTest | 8,83 ms |
| Pico proceso AppTest real | 150.499.328 bytes (143,53 MiB) |

| Secuencia | Frames | Consulta índice fría / repetida (ms) | Construcción de estados fría / repetida (ms) |
|---|---:|---:|---:|
| 5 s | 50 | 1,51 / 1,21 | 22,37 / 8,80 |
| 15 s | 150 | 1,97 / 1,41 | 54,16 / 25,01 |
| 30 s | 300 | 2,72 / 2,11 | 100,29 / 43,67 |
| 60 s | 600 | 3,56 / 3,16 | 171,24 / 240,01 |

La repetición de 600 frames supera la LRU de 512 y vuelve a leer payloads; no
constituye una secuencia completamente caliente ni garantiza menor latencia.
Cambiar capas y volver a vistas produjo **cero hashes completos y cero
reconstrucciones** en la comprobación instrumentada. Activar trayectorias hizo
lecturas acotadas: 23 registros acumulados en ese caso, no un rescaneo completo.

En navegador, la medición final observó **25 cambios de frame en 5,145 s**,
aproximadamente **4,86 actualizaciones visibles/s**. El servidor informó 5,05/s
y 28 registros omitidos durante esa reproducción; render submission 2,2 ms.
La medición anterior fue 4,55 visibles/s y 4,91/s de servidor. Son observaciones
de actualizaciones del DOM, **no una medición del compositor gráfico/pixel paint**.
No se afirma reproducción a 10 FPS: 10 Hz corresponde a la fuente.

Cambios de pestaña medidos mediante controles del navegador: 328 ms al catálogo,
454 ms al replay preparado y 342 ms al preview guardado. Se mantuvieron partido,
fase y frame; los tiempos incluyen la interacción del controlador de navegador.
Play/Pause y navegación respondieron sin bucles bloqueantes.

## Pruebas, problemas corregidos y límites

**285 pruebas offline aprobadas en 18,58 s**: se conservan las 257 anteriores y
se añaden 28 casos F2.1. Las pruebas antiguas de pantalla simultánea visitan ahora
las vistas correspondientes, conservando sus comprobaciones de cálculos,
descargas autorizadas, exportaciones y selección común. No se eliminaron casos.

Se verificaron índices/reuso/daño/cancelación/límites, offsets binarios Unicode y
CRLF, cambios de hash incluso con igual tamaño, duplicados, periodos/solapamientos,
vacíos, ausencias, detección, geometría, selección, rotación, trayectorias,
contexto, exportaciones, navegación exclusiva, persistencia, botones y ausencia
de rescaneos. Fixtures sintéticos con red bloqueada; validación real separada.

`compileall`, `pip check` y `uv lock --check` aprobaron; lockfile: 41 paquetes.
`git diff --check` sin errores; Git informa únicamente normalización LF/CRLF
según la configuración existente. AppTest real: cero excepciones y errores;
solo el aviso normal de ScriptRunContext del hilo de pruebas. HTTP `/` y
`/_stcore/health`: **200**, servidor local en puerto 8506. Se revisaron ambas
pestañas funcionales y el campo, incluyendo posiciones fuera de banda.

Problemas encontrados y corregidos:

1. Windows rechazaba `fsync` con un descriptor read-only del temporal SQLite;
   se abrió ese derivado temporal como `r+b`. Los originales siguen read-only.
2. El SVG insertado mediante `st.html` no aparecía en el navegador inspeccionado;
   se utilizó el elemento nativo `st.image` y se comprobó visualmente.
3. El caso vacío dejaba tramos históricos visibles si las trayectorias estaban
   activadas. Ahora solo aparece el tramo continuo de una entidad disponible en
   el frame actual; E tiene campo completamente vacío. Se añadió regresión.
4. Se corrigieron el sentido de los arcos de penalti y el aviso de valores por
   defecto duplicados al restaurar widgets. Controles compactados tras revisión.

Limitaciones explícitas: no se certifica actividad inclusiva de eventos entre
extremos; se muestran candidatos interiores etiquetados. El informe legado
F1.2 carece de checksum histórico de salida y se identifica como tal. Los
saltos de fuente no se interpolan; reproducción por orden de registros, no
reconstrucción continua del reloj. El estado de navegación vive en la sesión;
reiniciar servidor/recargar navegador requiere preparar nuevamente el replay.
No se ejecutaron Linux/macOS, otras versiones Python, clon remoto limpio ni CI
remoto (TECH-002). No se reprodujeron las interrupciones históricas de pose
(TECH-001). Las cuestiones científicas permanecen abiertas.

## Evidencias, reproducción y estado Git

Evidencia definitiva, relativa a `DI_DATA_DIR` o al cache root predeterminado:

`derived/replay-validation/2026-11-30T044907396785Z/`

El nombre usa UTC; corresponde a la noche local del 29 de noviembre. Contiene
`results.json`, `real-ui-results.json`, `pytest-final.txt`, `http-startup.json`,
las métricas/capturas `di-f21-*`, siete SVG A–F y `evidence.html`. Las exportaciones
completas de cada caso están referenciadas en `results.json` bajo
`derived/replay-exports/`; el índice vive bajo `derived/replay-index/`. El índice
frío medido se conserva en `cold-index-check/` dentro de la evidencia.

Reproducir con datos ya locales, sin descargas:

```text
python scripts/validate_replay.py --match 1925299 --phase-a 4 --phase-b 50 --phase-c 397
python scripts/validate_replay_ui.py --match 1925299 --phase 4 --output derived/replay-validation/ui-check.json
python -m pytest -q
python -m streamlit run app.py
```

Los IDs anteriores son parámetros de validación, no constantes de negocio.
Código nuevo sin rutas personales, identidad del usuario ni hashes de referencia
codificados. No se incorporan datos reales, índices, cachés, temporales o secretos
al control de versiones. `.gitignore` añade protección para SQLite.

Rama local `master`; HEAD sigue en `6605e82`. Cambios F2.1 quedan en el árbol de
trabajo para revisión: módulos replay/navegación/estado, vistas extraídas, pruebas,
dos scripts de validación y documentación. No hay nuevo commit F2.1, cambios de
remotos, ejecución de `subir_repo.bat` ni publicación. El servidor temporal de
la galería se cerró; Streamlit 8506 queda disponible para revisión local.

F2.1 se detiene aquí. F2.2, F2.3, F3 y F4 permanecen sin implementar.
