# F2.2 — Body Pose Explorer y adenda de selección de episodios

Validación local: 29–30 de noviembre de 2026, Windows, Python 3.14.3.
F2.2 implementado y validado con la muestra y el completo **ya existentes** de
SkillCorner. No hubo descargas nuevas, modificaciones de originales, análisis
tácticos, publicación ni implementación del catálogo/filtros F2.3. Elegibilidad:
**Unverified**. Los motores e informes analíticos F1 permanecen intactos.

## Baseline, entorno y estado Git

- F2.1 se consolidó en el commit local independiente
  `f611f5cc2ae4b9023e0c0eb65c5d4a7869f0008e`, sobre `6605e82`.
  Antes del commit: **285 pruebas aprobadas en 21,06 s**, compileall,
  pip check, uv lock --check y git diff --check satisfactorios.
- Los cambios F2.2 y la adenda quedan en el árbol de trabajo, **sin commit**.
  No se modificaron remotos, no hubo push y no se ejecutó `subir_repo.bat`.
  Estado final: 14 archivos modificados y 21 nuevos, todos de código, pruebas,
  dependencias o documentación; sin originales ni cachés en el árbol de cambios.
- Entorno: Streamlit 1.67.0, pandas 2.3.3, pytest 9.2.0, uv 0.11.15.
  Plotly 6.9.0 es la nueva dependencia de ejecución para 3D local; ty 0.0.114
  es de desarrollo. pyproject.toml, uv.lock y ambos requirements con hashes
  están actualizados; el lock resuelve 43 paquetes.
- Rutas calculadas desde el proyecto o caché configurable mediante DI_DATA_DIR;
  sin rutas personales, IDs del partido de referencia ni secretos en lógica de
  negocio. Los datos, derivados, evidencias y exportaciones están fuera del repo.
  Los IDs de casos reales pertenecen exclusivamente a documentación/validación.

## Cambios entregados

1. Caché comprimida sin pérdida en SQLite, identidad por origen/revisión/configuración,
   construcción incremental, progreso, cancelación, límites, publicación atómica
   y detección de caché incompleta, obsoleta o dañada. Proceso de preparación
   portátil y bloqueo liberado por el sistema al morir el proceso.
2. Motor Body Pose independiente de Streamlit: acceso acotado por periodo, frame,
   tiempo y jugador; 29 articulaciones, coordenadas originales, ausencias/nulos,
   errores estimados y contexto. Referencias F1 compatibles reutilizadas.
3. Vistas colectiva, individual 3D interactiva y secuencias de posturas; selección,
   cámara/zoom, reproducción, pausa, pasos y capas visuales. Solo ejecuta la vista
   activa y mantiene estado por partido/fuente.
4. Sincronización exacta 10/25 Hz con periodo, frame y reloj; separación entre
   coincidencia nominal, verificada, pose exclusiva, conflicto y no disponible.
   XY de Body Pose y XY Tracking permanecen independientes, sin interpolación.
5. Exportaciones explícitas acotadas: SVG, articulaciones CSV/JSON con precisión
   original, JSONL de frames seleccionados y metadatos de procedencia/configuración.
   JSONL contiene todos los jugadores de esos frames, indicado en la interfaz.
6. Contrato común de episodio externo para ambos exploradores, con dominio de
   frame obligatorio, periodo/fase, límites originales y márgenes temporales.
   No incluye un selector ni catálogo de episodios.

Documentación: [caché](docs/pose-replay-cache.md), [motor y vistas](docs/body-pose-replay.md),
[geometría](docs/body-pose-geometry.md), [selección externa](docs/episode-selection.md),
[decisiones](docs/decisions.md), [cuestiones científicas](docs/scientific-issues.md)
y [deuda técnica](docs/technical-debt.md).

## Pruebas y comprobación de la aplicación

| Comprobación | Resultado |
|---|---|
| Suite offline completa | **338 passed in 29.94s**; incluye las 285 pruebas baseline |
| Repetición de pruebas afectadas tras ajustes finales de tipado | **50 passed in 5.58s** |
| ty, todos los Python modificados/nuevos, incluidos scripts y tests | All checks passed |
| compileall src, app.py, scripts y tests | Sin errores |
| pip check | No broken requirements found |
| uv lock --check | 43 paquetes, correcto |
| git diff --check | Sin errores de whitespace |
| Streamlit real en servidor separado, localhost:8507 | Arranque y health correctos |
| API real Streamlit | 21 interacciones muestra, 24 completo, 24 revisión y 24 tras adenda; todas ready, sin errores/excepciones |
| AppTest real con selección externa | Ambos dominios, márgenes, cambios de vista, liberación y cero rescaneos |
| Navegador | Colectiva, individual 3D, movimiento y casos A–J inspeccionados visualmente |
| Catálogo y archivo pequeño | Catálogo local consultable: 20 partidos, 2 con Body Pose; vista de datos reales del metadata de 28.396 bytes |

Las pruebas nuevas cubren integridad/CRC, publicación y reutilización, límites de
tamaño/memoria, cancelación, disco insuficiente simulado, bloqueo de escritor,
interrupción forzada de un proceso sintético y reconstrucción, bytes/precisión,
29 joints/segmentos, nulos, geometría, sincronización, clocks solapados, flags,
ausencia de XY, estado compartido, exportaciones y ausencia de rescaneos.
La ejecución offline usa fixtures; no realiza transferencias de datos reales.

La comprobación de ausencia de rescaneos instrumentó seis entradas de hashing,
streaming, construcción y análisis F1.4 durante cambios de frame, jugador, cámara,
capas, vista y retorno a XY. **Cero llamadas**. La apertura explícita sí verifica
hashes de originales e índice; se diferencia de navegación ordinaria.

Incidencias de validación resueltas: un estado compartido sobrescribía la referencia
del otro producto; ahora se conserva por producto. El salto a frame retenía una
entrada de la muestra al abrir el completo; su identidad ahora incluye fuente e
intervalo. Se corrigieron anotaciones/narrowing detectados por ty. Un intento de
uv dentro del sandbox falló al escribir su caché de intérprete; la repetición con
acceso autorizado a esa caché pasó, sin cambiar dependencias.

El log del servidor registró una notificación de depuración de fragmento ya
desregistrado durante navegación rápida con reproducción/reruns; no produjo
traceback ni fallo de interacción. Las 24 interacciones finales no añadieron
errores. AppTest fuera del servidor emite el aviso esperado de ScriptRunContext
en modo bare; no es un error de la aplicación.

Al cerrar se detuvieron exclusivamente los servidores temporales de validación
8507/8508 y sus pestañas. Se conservaron las instancias previas, incluida la del
proyecto en 8506; tras actualizar código una sesión antigua puede necesitar rerun
o reinicio, como indica el README.

## Etapa A — muestra, antes de construir el completo

Partido 1925299, Brisbane Roar / Perth Glory, 21-12-2024. GitHub fijado en
`4340d274572876239c154c90bc507a9b3250a656`; completo de Hugging Face en
`a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a`.

- **309 frames y 143.637 observaciones articulares**, conteos completos verificados.
- Documentación oficial almacenada y helper de carga confirman joints en XY
  absoluto del campo. Antes de dibujarlos se comprobó toda la muestra: distancia
  centroide articular–XY Body Pose mediana 0,00006897 m, máxima 0,00021809 m.
  No se añadió XY del jugador a las articulaciones. Z no se interpreta como
  altura sobre el césped. Esto no certifica exactitud anatómica.
- Comparación acotada: bloques de un frame, 2.543.616 bytes / mediana 0,654 ms;
  bloques de 25, 2.076.672 bytes / 2,872 ms. Ambos sin pérdida. La opción de 25
  reduce 18,4% el tamaño del prototipo. SQLite reutiliza biblioteca estándar.
  Conversión columnar evaluada conceptualmente, no medida: necesitaría conservar
  además la representación original heterogénea y su precisión. No se afirma
  superioridad de rendimiento frente a formatos columnares.
- Construcción de producción: **0,439 s**, **2.220.032 bytes**; apertura 0,988 s.
  La comparación inicial (~3,65 s) incluía tracemalloc y comprobaciones geométricas;
  no se confunde con esta construcción de producción.
- Recuperación/cancelación, integridad y las tres vistas pasaron antes de Etapa B.
- Se conserva **SCI-008**: nombre/manifiesto fase 406, correspondencia temporal
  observada fase 397. No se corrigió ni renombró el original.

## Etapa B — completo local

**153.252 frames y 44.680.735 observaciones articulares**, coincidentes con F1.4.
CRC y completitud verificados. Se recorrió el ZIP para el derivado autorizado;
no se repitió el análisis completo de calidad. Hay referencias compatibles a
informes F1.2, F1.3 y F1.4.

| Caso | Periodo / frame Body Pose | Resultado |
|---|---|---|
| A: primera transición, fase 4 | 1 / 895 | 32 jugadores, 348 joints, XY verificado |
| B: segunda transición, fase 50 | 1 / 13734 | 32 / 348, pose exclusiva |
| C: defending quick break, fase 397 | 2 / 124640 | 32 / 493, XY verificado |
| D: bloque medio seleccionado desde fases | 1 / 568, fase 3 | 32 / 290, pose exclusiva |
| E: jugadores sin joints | 1 / 25 | 32 jugadores, 0 joints; marcadores explícitos |
| F: frame vacío | sin asignar / 0 | 0 jugadores, 0 joints; asociación no disponible |
| G: coincidencia exacta | 1 / 40 | 551 joints, XY verificado |
| H: frame exclusivo pose | 1 / 36 | 551 joints; no se muestra XY vecino como simultáneo |
| I: discrepancia de flags | 1 / 35 | 32 jugadores sin joints, una discrepancia de detección |
| J: reloj 00:45:00.00 solapado | 1 / 67525 y 2 / 75625 | Identidades separadas; 522 / 0 joints; sin unir periodos |

Los 11 estados de esta tabla tienen evidencia SVG y revisión visual. No son
reglas de negocio ni una selección táctica automática implementada en la app.

## Rendimiento medido

| Medida | Resultado local |
|---|---|
| Construcción completa de extremo a extremo | **184,894 s** |
| SQLite final | **700.686.336 bytes**, 6.131 bloques |
| Pico del proceso constructor | **38.887.424 bytes** |
| Apertura explícita completa | **5,272 s**; AppTest 5,242 s |
| Estado de un frame, todos los casos | 1,27–8,20 ms con LRU inicialmente vacía; 0,11–4,18 ms repetido |
| Jugador 11897 en frame 895, incluyendo recuperación del estado | **7,045 ms** LRU vacía / **5,279 ms** repetido |
| Generación SVG colectiva | 0,09–4,51 ms; frames poblados aproximadamente 2,17–4,50 ms |
| Construcción figura 3D | Primera 178,918 ms; posteriores aproximadamente 7,98–8,43 ms |
| Construcción figura de movimiento | 25,003 ms |
| Rerun AppTest: frame / jugador / cámara / capa | 349 / 221 / 239 / 254 ms |
| Cambio AppTest a individual / movimiento | 229 / 298 ms |
| Cambio a XY / regreso a pose | 22 / 264 ms |
| Pico proceso validación de motor / proceso AppTest | 116.105.216 / 190.922.752 bytes |

Recuperación de secuencias reales de un jugador, descomprimiendo y leyendo payloads:

| Segundos | Frames | Joints del jugador | LRU vacía (ms) | Repetición con LRU acotada (ms) |
|---|---:|---:|---:|---:|
| 5 | 125 | 3.625 | 139,510 | 125,488 |
| 15 | 375 | 10.875 | 393,572 | 400,413 |
| 30 | 750 | 20.213 | 694,536 | 698,944 |
| 60 | 1.500 | 23.200 | 1.031,954 | 1.219,171 |

La consulta solo de descriptores tarda 1,84 / 2,85 / 5,07 / 9,49 ms para esos
intervalos; no se presenta como lectura de todas sus articulaciones. La LRU tiene
8 bloques y 32 estados: una secuencia larga expulsa entradas, de modo que su
repetición no es completamente caliente. No se vació la caché de disco del SO.
Memoria: PeakWorkingSetSize de la vida del proceso Windows; el constructor no
incluye el proceso servidor. Las cifras no son garantías para otros equipos.

En navegador, la vista colectiva mostró 14 cambios de frame en 5,027 s
(**2,785/s**); individual, 16 en 5,077 s (**3,152/s**). Son cambios observables del
DOM, no medición de pintura GPU. Los contadores del servidor indicaron 4,49 y
3,52 actualizaciones/s, con 114 y 128 registros omitidos durante las respectivas
ventanas/acumulados de reproducción. La interfaz muestra omisiones y frecuencia
efectiva. **No se afirma reproducción a 25 FPS**.

## Adenda — selección externa real

Se publicó en el estado común una selección XY de fase 4, periodo 1:
frames **[281, 435)**, clocks **00:00:27.10–00:00:42.50**, con 2 segundos antes
y 3 después. Match Replay recibió **154 frames base / 204 con márgenes**;
Body Pose, **385 / 510**, límites base propios **[703, 1088)**. Ambos conservaron
la misma selección y token, sin confundir los IDs ni inventar coincidencias.

La prueba inversa publicó frames pose **[703, 1088)**, clocks
**00:00:27.12–00:00:42.52**. XY recibió **[282, 436)**, 154 observaciones, con
anclas pose verificadas en el índice ya abierto. Son límites racionales de
intervalo, no frames simultáneos por proximidad. Se verificaron cambio de vista,
avance, liberación del episodio y ausencia de rescaneos. Los 22 casos offline de
la adenda también cubren entradas inconsistentes, sobrelímites, periodos solapados
y metadatos exportados. No se añadió catálogo ni filtros F2.3.

## Integridad y evidencias externas

SHA-256 antes/después, iguales en Etapas A/B y nuevamente tras la adenda:

| Original | Bytes | SHA-256 |
|---|---:|---|
| Metadata | 28.396 | `f4345b32c0fdd7c9990df70050b3a74f57b1992cf762e20f2a4d309bd2fba7d2` |
| XY | 97.091.519 | `48528be40ad82fa3e2b232e1af8d311705f7d6d119925ef199d2b59ea36fd3c9` |
| Events | 5.043.601 | `2557acbdcba6547d764b9f7c277c3d7e81a4d58692d6c20c2bfa28625ae0cce3` |
| Phases | 131.104 | `a1682a736a9cf1c311cb799f0a949f7e023dca4ebaa9dd294b138e8929271274` |
| Pose sample | 1.926.895 | `eb10f537c5c3b3c80018d5670f16cb788b14a3529d0be0b36a077bd1b41aeb4a` |
| Pose full | 623.408.231 | `0415665098d594fb5681815000f7a6312037788a3237910a9f41bb8de5c336a0` |

Bajo `<external cache>/derived/pose-replay-validation/`:

- `20261130T052855531262Z/`: Etapa A, results.json, geometría, recuperación,
  capturas muestra, figuras y API sample/full.
- `20261130T053954914648Z/`: Etapa B, results.json, SVG A–J, HTML individual y
  movimiento con Plotly incluido, `di-f22-cases.jpg`, capturas colectiva/3D,
  `performance-ui.json`, `sequence-payload-performance.json`, mediciones DOM,
  `episode-selection.json`, `agent-final/` y `agent-after-addendum/`.
- El recibo del constructor está en
  `derived/pose-replay-jobs/efad4ce7c7c74be6bbf476a4db2dd00c/status.json`.

Scripts reproducibles incluidos en `scripts/`: benchmark_pose_cache.py,
validate_pose_replay.py, validate_pose_performance.py, validate_pose_agent.py y
validate_episode_selection.py. Aceptan IDs/rutas como parámetros y operan sobre
fuentes ya locales. El script de validación completa exige evidencia previa de
muestra aprobada; no descarga datos ni reejecuta F1.4.

## Limitaciones y no probado

- Windows es la plataforma ejecutada. Portabilidad de rutas, lanzadores y lockfile
  preservada; no se ejecutaron Linux/macOS, todas las versiones Python soportadas,
  clon limpio remoto ni CI. TECH-002 continúa abierto.
- El catálogo se consultó desde su copia local fijada; no se actualizó por red
  durante F2.2. La instalación inicial requiere paquetes disponibles, pero la
  exploración con cachés preparadas no requiere CDN ni servicios externos.
- No se midió FPS de pintura GPU ni se garantiza 25 FPS. TECH-003 registra el
  rendimiento observado. No se validaron todos los frames visualmente: sí el
  conteo completo y los casos A–J, más geometría de toda la muestra.
- Se probó muerte forzada del constructor con fixture sintético; no se mató
  deliberadamente la construcción real completa ni se agotó el disco físico.
  La recuperación recomienza el flujo, no reanuda offsets ZIP, y puede quedar
  un `.part` derivado huérfano ignorado. TECH-004 permanece abierto.
- Los límites de selección/exportación son explícitos. La muestra puede no
  contener un episodio externo; eso produce selección vacía o anclas no
  disponibles, nunca descarga ni datos inventados.
- No se corrigieron SCI-001..012. La nueva prueba de recuperación no identifica
  la causa histórica de interrupciones F1.4 (TECH-001). Sin certificación científica
  adicional, orientación, scanning, mirada, métricas tácticas, video ni GIF.

Se detiene el trabajo en F2.2 más su adenda. F2.3 requiere nueva autorización.
