# F3.1 — Defensive Shape Engine: resultados

Fecha de trabajo: **2026-11-30**, America/Mexico_City. Elegibilidad: **Unverified**.
Alcance: geometría XY descriptiva, poblaciones explícitas, calidad de observación,
análisis acotado por episodio, visualización y exportación. F3.2/F4 no iniciadas.

## Baseline y consolidación

F2.3 se revisó frente a F2.2 `bc868d687bd73aa5db29ef33c1abaddfa9835cf4` y se consolidó
en un commit local independiente:

`d90754a76f57db264a342061e0c55a823e802a5d`

Mensaje: `Complete F2.3 tactical episode catalog and indexed explorer integration`.
Antes del commit: **377 pruebas offline aprobadas en 32,91 s**, compileall, pip check,
uv lock --check, ty y git diff --check aprobados. Se revisaron los 21 archivos de
texto pendientes, las exclusiones y la ausencia de datos/cachés/secretos nuevos.
No se reescribió historia, modificaron remotos, ejecutó subir_repo.bat ni publicó.

Los cambios F3.1 permanecen en el working tree para revisión; no se creó un commit
adicional ni se modificaron informes históricos F1/F2.

Estado Git al cierre: rama `master`, **8 archivos versionados modificados y 18
archivos nuevos** (26 en total), exclusivamente código, pruebas y documentación.
Los nuevos módulos `shape_*`, dos scripts de validación, dos archivos de pruebas,
tres documentos y este informe acompañan los cambios de navegación y README.
Dependencias, lockfile y exclusiones no cambian en F3.1. No hay originales, cachés,
exportaciones, capturas, temporales ni secretos entre los archivos pendientes.

## Implementación

La [metodología](docs/defensive-shape-methodology.md) se escribió antes de las métricas.
El motor independiente de Streamlit calcula 23 indicadores por frame/población,
distancias de pares únicos y datos por jugador. Se separan contratos, poblaciones,
calidad, geometría, tiempo, resúmenes, acceso/caché, gráficos, exportaciones y UI.
No se añadieron dependencias ni se alteraron los motores F1/F2.

- Equipo fijo por fase oficial o elección explícita. Las fuentes de posesión
  permanecen separadas, también en los márgenes.
- Full team, outfield, detected full team y detected outfield independientes.
  Portero identificado por metadatos explícitos, sin inferencia espacial.
- Expected coverage usa ventanas de participación interpretables; no constantes
  de 10/11 jugadores. Ausencias, identidad desconocida y ceros válidos se distinguen.
- Hull monotone-chain; área degenerada cero, perímetro de polígono no aplicable
  para puntos/segmentos. Pesos uniformes y coordenadas originales en metros.
- Resúmenes por intervalo y población con denominadores, SD poblacional y
  percentiles lineales. La sensibilidad detected-only no es error contra ground truth.
- Índice XY existente; ningún builder ni recorrido completo para analizar episodios.
  Caché externa ligada a hashes/configuración/versión e implementación; reutilización
  al cambiar capas, indicadores o cursor.

La tercera vista es **3 · Defensive Intelligence → Defensive Shape — F3.1**.
El catálogo ofrece **Open catalog for Defensive Shape** para abrir únicamente XY
y contexto local, y **Open Defensive Shape** para compartir episodio/márgenes.
El cálculo requiere **Calculate defensive shape**. También admite intervalos XY
personalizados de un periodo. Las otras tres vistas defensivas siguen como futuras.

Documentación adicional: [poblaciones y denominadores](docs/defensive-shape-populations.md),
[arquitectura/UI/exportaciones](docs/defensive-shape-engine.md),
[decisiones](docs/decisions.md), [cuestiones científicas](docs/scientific-issues.md).

## Pruebas automatizadas y entorno

**412 pruebas offline aprobadas en 34,28 s**: las 377 anteriores y 35 nuevas. La prueba anterior
de vistas futuras conserva su propósito en F3.2/F3.3/F3.4; F3.1 ahora exige apertura
explícita. Nuevos fixtures cubren geometrías conocidas, degeneración, coordenadas
negativas, traslación/rotación, centroides/RMS, pares y empates, balón ausente,
porteros, sustituciones/expulsiones, flags, identidades ambiguas, denominadores
desconocidos/cero, huecos, periodos con relojes solapados, selección/márgenes,
exports/checksums, caché, otro cwd, AppTest y ausencia de builders/lecturas Pose.

Entorno existente: Python 3.14.3, Streamlit 1.67.0, pandas 2.3.3, Plotly 6.9.0,
pytest 9.2.0, ty 0.0.114, uv 0.11.15. Sin nuevas instalaciones.

| Comprobación | Resultado |
|---|---|
| pytest offline completo | 412 aprobadas; se conserva la prohibición de red de los fixtures |
| AppTest de runtime aislado | 6 aprobadas tras corregir aislamiento de mocks entre módulos |
| ty sobre código nuevo/modificado y scripts/tests nuevos | Aprobado |
| compileall src, app.py, scripts, tests | Aprobado |
| pip check | No broken requirements found |
| uv lock --check --offline | 43 paquetes; aprobado, sin cambiar lockfile |
| git diff --check | Aprobado; avisos informativos de normalización CRLF/LF |
| Streamlit real en localhost, instancia de prueba separada | Arranque y 35 interacciones HTTP aprobadas |
| Navegador real | Cancha, contornos/flags, hull, series, cambio de población y cursor comprobados |

## Casos reales

Solo SkillCorner Open Data local, partido **1925299**, Brisbane Roar–Perth Glory,
2024-12-21, revisión `4340d274572876239c154c90bc507a9b3250a656`.

| Caso | Selección | Registros XY | Resultado |
|---|---|---:|---|
| A | Fase 4, P1, [281,435) | 154 | Cuatro poblaciones; métricas, resúmenes y exports |
| B | Fase 50, P1, [5438,5549) | 111 | Cálculos y denominadores consistentes |
| C | Fase 397, P2, [49793,49919) | 126 | Quick break; SCI-008 conservado como contexto histórico |
| D high block | Fase 10, P1, [1224,1345) | 121 | Selección dinámica por categoría y duración acotada |
| D medium block | Fase 0, P1, [39,57) | 18 | Selección dinámica; sin inferencia de superioridad |
| D low block | Fase 5, P1, [435,576) | 141 | Selección dinámica; sin comparación estadística |
| E | Fase 251, P1, [30239,30326) | 2 de 87 slots | Un registro vacío; geometría detected-only no evaluable |
| F | Fase 4, −2/+3 segundos | **204** | 154 oficiales + 20 anteriores + 30 posteriores; equipo fijo |
| G | P1, [30240,30241), 00:50:23.00–00:50:23.100 | 1 | Sin jugadores/ball: métricas null, geometrías vacías |
| H | Frame 281, P1 | 1 inspeccionado | Full 11=6 detectados+5 extrapolados; outfield 10=6+4; detectados 6 |
| I | Catálogo → Shape → Match Replay → catálogo | 204 en selección | Match, fase 4, filtros y márgenes 2/3 conservados |
| J | 3 frames de A/B/C y cada bloque × 4 poblaciones | 72 verificaciones | Recalculado mediante método independiente |

En E, un frame conserva posiciones extrapoladas y geometría all-valid; el otro
está vacío. No se confunde cobertura limitada con área cero. Las variantes sin
observaciones detectadas permanecen no evaluables. No se fabrican frames faltantes.

Medias descriptivas de área hull (m²), sin márgenes, sobre los respectivos frames
evaluables; los episodios tienen duraciones y poblaciones diferentes:

| Episodio | Full team | Outfield | Detected full | Detected outfield |
|---|---:|---:|---:|---:|
| Fase 4 | 919,9384 | 680,4368 | 281,4831 | 220,5433 |
| Fase 50 | 1129,1042 | 893,2690 | 295,1052 | 260,1641 |
| Fase 397 | 895,0720 | 714,1605 | 519,5000 | 483,9076 |
| High block seleccionado | 1001,0752 | 585,6497 | 240,3991 | 240,3991 |
| Medium block seleccionado | 969,0892 | 687,6251 | 615,8168 | 615,8168 |
| Low block seleccionado | 403,9435 | 330,9515 | 219,5130 | 155,9969 |

Estas diferencias no establecen compactación deseable ni efectividad. En H, el
hull full team pasa de 1577,7134 m² (11 jugadores) a 362,7824 m² (6 detectados),
diferencia absoluta 1214,9310 m² y relativa 0,7700581. Es sensibilidad a la selección
de observaciones; no error medido ni estimación equivalente de la estructura completa.

La verificación independiente enumera aristas de soporte, usa shoelace sin el
desplazamiento del motor, momentos directos y distancias por sumas de cuadrados.
Compara los 23 indicadores aplicables con tolerancia absoluta **1e-8 m/m²** y relativa
**1e-10**. Diferencia máxima observada: **2,2737367544323206e-13**. Esto valida el
cálculo numérico, no exactitud física de los datos ni suficiencia científica.

## Rendimiento medido

Una ejecución real local; caché de derivados fría, caché del sistema operativo
no controlada. Son tiempos observados, no garantías ni objetivos de FPS.

| Operación | Tiempo |
|---|---:|
| Preparación inicial de cuatro fuentes + índice/contexto | 0,5859 s |
| A: recuperar secuencia / calcular frames / resumir | 0,0364 / 0,3432 / 0,0771 s |
| A: cálculo y publicación del derivado / exportación | 0,5511 / 0,7621 s |
| F: recuperar / calcular frames / resumir | 0,0499 / 0,6097 / 0,1394 s |
| F: cálculo y publicación / exportación | 0,9260 / 1,4182 s |
| Cálculo medio por frame A / F | 2,23 / 2,99 ms |
| Reutilización F en memoria / disco | 2,20 / 112,54 ms |
| Tres cambios de capas SVG | 0,531 ms total |
| Veinte navegaciones/renderizados SVG | 2,339 ms total |

Los dos últimos tiempos miden generación SVG en Python, no pintura del navegador,
latencia UI ni reproducción. No causaron lecturas XY ni recálculo geométrico.
El pico de proceso observado fue **173.514.752 bytes (~165,48 MiB)** mediante
Windows GetProcessMemoryInfo.PeakWorkingSetSize (máximo de vida del proceso,
incluye todos los casos retenidos por el script). No es memoria incremental aislada.

Derivado compacto A: 4.322.537 bytes; F: 5.702.292 bytes. Los nueve conjuntos
exportados suman **54.923.599 bytes**. Se conservan límites operativos de 6.001
registros y 128 MiB JSON; no son umbrales científicos. No se optimizó F2 playback.

## Evidencia y exportaciones

Todo está fuera del repositorio, relativo a la raíz de caché (`DI_DATA_DIR`):

- `derived/shape-validation/2026-11-30/validation.json`: casos, métricas, tiempos,
  hashes, verificaciones independientes y mapa de carpetas de exportación.
- `derived/shape-validation/2026-11-30/agent/agent-results.json`: 35 interacciones
  HTTP reales aprobadas, con snapshots y protocolo de la instancia de prueba.
- `derived/shape-validation/2026-11-30/shape-browser-checks.json`: comprobación
  de cursor gráfico (posición 20 → 81, XY 342) y navegación con selección conservada.
- `shape-spatial-temporal.jpg`, `shape-sensitivity.jpg`, `shape-observation-coverage.jpg` y tres SVG de referencia
  en esa carpeta: evidencia visual de datos reales y del frame vacío.
- `derived/defensive-shape-exports/<identity>/`: los siete archivos solicitados
  y `defensive-shape-selected-frame.svg`. El mapa exacto por caso está en validation.json.

Cada manifest verifica tamaños/SHA-256 de sus salidas. Las exportaciones contienen
solo el intervalo seleccionado, con unidades, denominadores, estados, configuración,
versión, hashes de fuentes y código. Los CSV de pares no duplican pares simétricos.

## Preservación, problemas corregidos y límites

Hashes SHA-256 antes/después, **idénticos**:

| Fuente | SHA-256 |
|---|---|
| Metadata | f4345b32c0fdd7c9990df70050b3a74f57b1992cf762e20f2a4d309bd2fba7d2 |
| XY | 48528be40ad82fa3e2b232e1af8d311705f7d6d119925ef199d2b59ea36fd3c9 |
| Events | 2557acbdcba6547d764b9f7c277c3d7e81a4d58692d6c20c2bfa28625ae0cce3 |
| Phases | a1682a736a9cf1c311cb799f0a949f7e023dca4ebaa9dd294b138e8929271274 |

El script bloquea descargas, builders, analizadores históricos y aperturas de
archivos Pose/ZIP/GZ. Los hashes de Body Pose **no se recalcularon**, pues eso
implicaría leerlos. El snapshot histórico compatible conserva SCI-008; no implica
revalidación actual de Pose. No se accedió a nuevos datos.

Se corrigieron durante la implementación: SVG omitido por la ruta HTML (reemplazada
por st.image y prueba de presencia); etiqueta de equipo que podía conservar el
valor del selector manual en modo fase; título temporal demasiado largo en viewport
estrecho y leyenda superpuesta (ahora encima del gráfico); reutilización de un mock importado entre AppTests aislados. La instancia
de prueba se reinició para comprobar los módulos finales en un proceso nuevo.

`uv lock --check` encontró un error de escritura de caché dentro del sandbox;
la comprobación offline con acceso a la caché local autorizada pasó. No fue un
problema del lockfile ni requirió cambiar dependencias. Las advertencias CRLF/LF
de Git son informativas. El log final del servidor no contiene tracebacks.

No se ejecutaron Linux/macOS, un clon limpio remoto ni CI remoto: TECH-002 sigue
abierto. Tampoco se certifica reproducción a 25 FPS, suficiencia científica,
corrección de roles temporales ni exactitud del tracking. SCI-001–012 y TECH-003/004
permanecen abiertos; se añaden SCI-013 (roles estáticos/GK) y SCI-014 (sesgo de
selección de observaciones). No se implementaron orientación, presión modelada,
ruptura, recuperación, readiness, mirada, pitch control ni inferencia causal.

F3.1 queda disponible localmente, con documentación y evidencia para revisión.
No se publicó el repositorio ni se inició F3.2.
