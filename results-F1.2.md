# Defensive Intelligence — resultados F1.2

Fecha de ejecución: **2026-11-28**, America/Mexico_City. Los recibos y resultados
conservan timestamps UTC, que pueden corresponder al día siguiente.

## Resultado

F1.2 implementada y verificada en Windows: descarga XY mediante LFS fijado a commit,
publicación atómica sin reemplazo, análisis incremental independiente de Streamlit,
interfaz con confirmación y ejecución explícita, exportaciones y documentación.
**144 pruebas offline aprobadas**, incluidas las 90 originales. No se incorporaron
dependencias nuevas ni se modificó el inspector genérico histórico.

Se descargó **únicamente** el tracking XY completo autorizado del partido **1925299**,
Brisbane Roar / Perth Glory, 2024-12-21. Resultado real: **WARNING** con integridad
PASS, archivo original intacto y elegibilidad **Unverified**. No se descargó Body
Pose completo ni otro partido completo. No se publicaron cambios ni se modificaron
remotos. F1.3 no se inició.

## Consolidación de F1.1 y entorno

Al comenzar, el árbol estaba limpio y F1.1 ya estaba guardada en el commit local:

`055528b3145725f6c94d623b7061b6e0188591de` — `Actualiza Defensive Intelligence`

Su padre es F0 `9a1eeac`. Se revisaron los cambios entre ambos: 27 archivos, incluyendo
el auxiliar de publicación añadido previamente por el usuario. **Se reutiliza ese
commit independiente**; no se creó un duplicado ni se reescribió historia. Esta es
la adaptación respecto a la instrucción de crear el commit F1.1: ya existía al entrar.

Se conservaron `.venv`, Python **3.14.3**, Streamlit **1.67.0**, pandas **2.3.3**,
pytest **9.2.0**, uv **0.11.15** y las dependencias bloqueadas de F1.1. El entorno
existente estaba preparado; F1.2 usa solamente la biblioteca estándar para su motor.

Antes de modificar código:

| Comprobación | Resultado |
|---|---|
| Suite original | **90 passed in 3.38s** |
| `python -m compileall -q src app.py` | Exit 0 |
| `python -m pip check` | No broken requirements found |
| `uv lock --check --offline` | Resolución válida, 41 paquetes |

El `origin` y la rama `master` ya existían; no se crearon, cambiaron ni consultaron
remotamente. El auxiliar `subir_repo.bat` conservó su flujo, pero ahora toma el
destino de `origin` o de `DI_PUBLISH_REPO_URL`, sin identidad personal incrustada.
Se validó su sintaxis PowerShell sin ejecutarlo.

## Descarga real e integridad

Fuente exclusiva: [SkillCorner Open Data, revisión fijada](https://github.com/SkillCorner/opendata/tree/4340d274572876239c154c90bc507a9b3250a656).
El catálogo consultado contiene **20 partidos**; la interfaz y los archivos locales
usan esa misma revisión. La autorización se pasó como parámetro de ejecución, no
como constante en el código del motor.

| Evidencia | Valor |
|---|---|
| Commit de origen | `4340d274572876239c154c90bc507a9b3250a656` |
| Git blob SHA-1 del puntero | `524413c8696e438255c33e46e50149ba5b6bf2c2` |
| Tamaño del puntero | 133 bytes |
| Tamaño esperado y descargado | **97.091.519 bytes** |
| OID LFS / SHA-256 esperado y observado | `48528be40ad82fa3e2b232e1af8d311705f7d6d119925ef199d2b59ea36fd3c9` |
| Git blob SHA-1 del contenido, distinto del puntero | `6889be6095e51fc9f8754dee3d567d362a15dd7e` |
| Espacio libre antes de transferir | 41.829.675.008 bytes |
| Reserva adicional | 16.777.216 bytes |
| Transferencia, hashing en streaming y flush/fsync | **2,191 s** |
| Relectura y validación del temporal | **0,175 s** |
| Publicación probada | `windows_rename_no_replace` |
| Hash después del análisis completo | Coincide; `original_unchanged=true` |

Se probó en el directorio de destino la promoción y la negativa a reemplazar un
archivo existente antes de transferir. El temporal estuvo en el mismo directorio;
la publicación solo ocurrió después de verificar tamaño y SHA-256. El recibo
externo registra expectativa, observación, fuente, tiempo y método.

La descarga real se ejecutó con la autorización explícita del anexo mediante la
API de descarga, con confirmación verdadera y conjunto permitido de un solo ID.
El flujo gráfico de preparación/tamaño/checkbox/botón se verificó con AppTest y
datos sintéticos, sin provocar una segunda descarga real desde la UI.

También se verificaron los originales pequeños de F1.1, sin modificaciones:

| Archivo | Bytes | SHA-256 conservado |
|---|---:|---|
| Match JSON | 28.396 | `f4345b32c0fdd7c9990df70050b3a74f57b1992cf762e20f2a4d309bd2fba7d2` |
| Phases CSV | 131.104 | `a1682a736a9cf1c311cb799f0a949f7e023dca4ebaa9dd294b138e8929271274` |
| Body Pose sample GZIP | 1.926.895 | `eb10f537c5c3b3c80018d5670f16cb788b14a3529d0be0b36a077bd1b41aeb4a` |

El inventario externo contiene un solo `*_tracking_extrapolated.jsonl`, el autorizado,
y ningún archivo ZIP de Body Pose completo.

## Mediciones del tracking real

| Medición verificada | Resultado |
|---|---:|
| Frames totales / estructuralmente válidos | **61.301 / 61.301** |
| Malformados / duplicados / pares desordenados | **0 / 0 / 0** |
| Discontinuidades de IDs dentro de periodos observados | **0** |
| Frames sin periodo asignado | **19** |
| Jugadores únicos observados / desconocidos | **32 / 0** |
| Jugadores en metadatos | 36, incluidos cuatro sin participación declarada |
| Observaciones jugador-frame | **1.054.724** |
| Detectadas | **610.457 / 1.054.724 = 57,8784 %** |
| Extrapoladas | **444.267 / 1.054.724 = 42,1216 %** |
| Flags de jugador ausentes / inválidos | 0 / 0 |
| Coordenadas XY de jugador válidas | 1.054.724 / 1.054.724 |
| Frames con objeto ball_data | 61.301 / 61.301 |
| Balón con XY válidas / ausentes | **47.942 / 13.359** |
| Balón detectado / extrapolado / flag ausente | 38.618 / 9.324 / 13.359 |
| Posesión sin group | **25.712 / 61.301** |
| Posesión sin player_id | **49.198 / 61.301** |
| Posesiones jugador-equipo comparables | 12.103 |
| Incoherencias jugador-equipo / IDs de posesión desconocidos | 0 / 0 |

`ball_data` presente no significa coordenadas disponibles. La ausencia de un jugador
en posesión es informativa; no se clasificó como error confirmado. Los 19 frames
sin periodo son contextuales y no se consideraron registros malformados.

| Periodo | Frames | Inicio / fin del reloj (s) | Duración observada (s) | Frecuencia efectiva | Huecos inferidos |
|---|---:|---|---:|---:|---:|
| 1 | 30.231 | 0 / 3023 | 3023 | 10 Hz | 0 |
| 2 | 31.051 | 2700 / 5805 | 3105 | 10 Hz | 0 |
| Sin asignar | 19 | No evaluable | No evaluable | No evaluable | No evaluable |

Los huecos son una **inferencia sobre la cuadrícula dentro de cada rango observado**,
no una certificación de que no falte contenido fuera de esos rangos. No se unió el
descanso ni el solapamiento de relojes por descuento del primer tiempo.

La distribución real contiene 47.942 frames con 22 IDs y 13.359 con cero IDs.
Ese 22 es un **resultado observado**, no una regla del analizador. Los frames vacíos
persisten como registros; no se borran ni se convierten automáticamente en pérdida
de datos. Ambos equipos tienen cobertura de intervalos del **79,1009 %** en periodo
1 y **77,3881 %** en periodo 2. Los denominadores por equipo son 332.541 y 341.550
slots jugador-frame, respectivamente; numeradores 263.043 y 264.319.

Dimensiones reales: **105 × 68 m**. Fuera de límites: **6.187 observaciones de
jugador** y **5.732 del balón**. Son avisos CONTEXTUAL, no correcciones ni errores
confirmados. No hubo XY no finitas o de tipo inválido en los datos reales.

Con los umbrales documentados se detectaron **12 candidatos de velocidad** (uno de
jugador detectado, diez de balón detectado y uno mixto de balón) y **417 de
aceleración** (224 de jugador, 193 de balón). Son candidatos ANALYTICAL a revisión.
No se aplicó suavizado. Se conservaron clases detectada, extrapolada y mixta;
20.444 transiciones de clase de velocidad de jugador y 844 de balón no se usaron
para aceleración entre clases diferentes. No hubo puentes entre periodos o huecos.

## Rendimiento y aplicación

Medición final en proceso CLI nuevo, bin de 5 s, analizador `1.0.0`:

| Etapa | Medición |
|---|---:|
| Análisis incremental | **29,758 s** |
| Relectura final del original | **0,196 s** |
| Pico del proceso muestreado antes del análisis | 27.746.304 bytes |
| Pico del proceso muestreado después del análisis | **43.327.488 bytes** |
| Pico del proceso muestreado después de exportar | **66.363.392 bytes** |

Método: Windows `GetProcessMemoryInfo.PeakWorkingSetSize`, máximo histórico del
proceso en el instante indicado. No es RAM exclusivamente atribuible a Python ni
una resta entre etapas. Las ejecuciones anteriores variaron aproximadamente entre
25 y 30 s; no se fijó ni se afirma un objetivo de rendimiento.

Streamlit inició en **http://127.0.0.1:8503**; `/_stcore/health` respondió `ok`.
AppTest con datos reales:

- Catálogo y selector utilizables.
- Preview del Body Pose **sample pequeño**: diez registros, `count_exact=false`.
- Análisis XY iniciado con el botón: 61.301 frames, WARNING, hash intacto.
- **11 dataframes**, tablas/gráficas y exportaciones construidas; **0 excepciones,
  0 errores** de la aplicación.
- Medición de esa ejecución UI: 24,678 s de análisis; 149.757.952 bytes de pico del
  proceso muestreado al terminar el análisis, incluidos imports/acciones previas.

AppTest verifica ejecución y elementos de Streamlit; no sustituye una revisión
visual en un navegador ni mide el pico posterior a toda la interacción gráfica.
No se efectuó una revisión de píxeles en navegador. Los tests sintéticos comprueban
que cambios de controles/rerenders no reanalizan automáticamente el archivo.

## Pruebas y límites de validación

Resultado de cierre: **144 passed in 6.67s**. Se mantuvieron las 90 pruebas
originales y se añadieron 54 de descarga, análisis, metadatos, exportación y UI.
La suite bloquea llamadas HTTP de la aplicación; todas sus entradas son sintéticas.

Casos comprobados: punteros LFS y Git blob; transferencia corta, excesiva, hash
incorrecto y Content-Length incoherente; interrupción después de escribir bytes;
error de conexión; insuficiencia de espacio; falta de autorización; publicación
no disponible; destino existente y carrera de publicación; duplicados/desorden/
huecos/periodos; sustitución/expulsión/banca; IDs desconocidos/repetidos; flags
nulos/incorrectos; coordenadas ausentes/no finitas; velocidad/aceleración y clases;
balón/posesión; límites de recursos; original cambiado durante lectura; revisión
de metadatos incompatible; desbordamiento numérico; CSV/JSON; directorios con
espacios y otro directorio de trabajo; confirmación y persistencia de UI.

Otros controles finales: compileall exit 0, pip check sin incompatibilidades,
`uv lock --check --offline` válido (41 paquetes, 51 ms), `git diff --check` sin
errores y parser PowerShell del auxiliar sin errores. Un intento restringido de
uv no pudo escribir metadatos temporales en su caché; la comprobación se repitió
con permisos locales adecuados y terminó correctamente. No fue un fallo del lockfile.

No ejecutado: Linux/macOS, publicación POSIX en disco real, otras versiones de
Python, CI remota, transferencias reales fallidas/asesinato de proceso/corte de
energía, discos de red/exóticos, otros partidos completos o Body Pose completo.
Los fallos de transferencia/publicación se probaron con fixtures. Los intervalos
de metadatos usan extremos inclusivos como supuesto explícito; no se certificó
su exactitud independiente. La elegibilidad continúa Unverified.

## Entregables externos y estado Git

Directorio canónico de esta ejecución, relativo a la caché externa:

`derived/tracking-quality/aa096e4357ee033bfb70f8f59b49ead40a62e5d418ca8b7e2d5845c4ba4cb870/9f3a60dc83484f239d4aa4307ae2bd88/`

| Archivo | Contenido |
|---|---|
| `tracking-quality-summary.json` | Resumen, procedencia, hashes, configuración, unidades, denominadores y tablas |
| `tracking-quality-by-player.csv` | 108 filas jugador/periodo, incluidos jugadores sin exposición |
| `tracking-quality-by-period.csv` | 3 filas, incluido periodo no asignado |
| `tracking-quality-timeline.csv` | 3.681 filas de bins por equipo/periodo |
| `tracking-quality-issues.csv` | 30 reglas/comprobaciones, estados e impactos separados |
| `manifest.json` | Marcador de conjunto completo e identidad analítica |
| `execution-metrics.json` | Memoria del proceso después de exportar |

Índice y evidencias: `verification/F1.2/final-run.json`, `download.json` y
`real-apptest.json`. Hubo ejecuciones de desarrollo anteriores, conservadas en sus
directorios externos; el directorio indicado arriba identifica el cierre. Ningún
archivo original se duplicó en otro formato derivado.

F1.2 queda **sin commit**, disponible para revisión local sobre F1.1:

- Modificados: `CODEX_TASK.md`, `README.md`, `app.py`, `docs/decisions.md`,
  `subir_repo.bat`, `tests/conftest.py`.
- Nuevos: `docs/tracking-quality.md`, este informe, seis módulos `tracking_*`
  (download, quality, inputs, exports, CLI, UI), cuatro archivos de pruebas.
- Sin cambios: inspector genérico, profiler, downloader pequeño, catálogo,
  configuración de elegibilidad, dependencias y lockfile.

La revisión del inventario candidato no encontró datos, cachés, temporales,
rutas absolutas personales ni patrones de credenciales en los archivos del proyecto.
Es una comprobación de patrones e inventario, no una auditoría exhaustiva de secretos.
Datos, recibos e informes derivados permanecen fuera del repositorio. No se ejecutó
el auxiliar de publicación, no se hizo push y no se cambió `origin`.

F1.2 termina aquí. Se requiere autorización nueva para F1.3.
