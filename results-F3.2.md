# F3.2 — Defensive Breakdown Engine: resultados

Fecha: **2026-11-30**. Implementación y validación local en Windows, Python
3.14.3 y Streamlit 1.67.0. Elegibilidad **Unverified**. El resultado identifica
**Defensive Breakdown Candidates** geométricos; no errores tácticos confirmados.

## Baseline y alcance

Se revisaron los 26 archivos pendientes de F3.1 respecto a F2.3 `d90754a`.
Pasaron las **412 pruebas existentes en 37,67 s**, compileall, pip check, ty,
`uv lock --check --offline` y `git diff --check`. La auditoría de exclusión no
encontró datos, cachés, secretos, rutas personales ni archivos grandes pendientes.
Se consolidó F3.1 mediante el commit local independiente:

`86d7fbb1ca4397783db1186323fec40082d8211e`

F3.2 queda como cambios locales revisables sobre ese baseline. No se reescribió
historia, modificaron remotos, ejecutó subir_repo.bat ni publicó el repositorio.
No se añadieron dependencias; el lock conserva 43 paquetes. Los motores analíticos
F1/F2/F3.1 y sus resultados históricos permanecen sin cambios. En Shape se ajustó
únicamente el selector de equipo de la interfaz para recibir la navegación nueva.

La metodología se escribió antes del motor. Se implementaron tres referencias
retrospectivas, 16 indicadores reutilizados de F3.1, umbrales absolutos/relativos,
ANY/ALL, persistencia por reloj, segmentación sin cruzar huecos, diagnóstico con
jugadores comunes, contexto, contrato común versionado, exportaciones y UI inglesa.
La población inicial es outfield con todas las posiciones válidas, sin sustitución
automática por otra población cuando no sea evaluable.

## Pruebas automatizadas y entorno

| Comprobación | Resultado observado |
|---|---|
| Suite completa offline | **464 passed in 44.41s**; 412 heredadas y 52 nuevas |
| Regresión posterior a los últimos ajustes UI | **58 passed in 9.14s**: F3.2 y runtime/navegación Shape |
| Compilación src, app.py, scripts y tests | Aprobada |
| pip check | No broken requirements found |
| ty sobre todos los Python nuevos/modificados de F3.2 | All checks passed |
| uv lock --check --offline | 43 paquetes resueltos; lock compatible, sin cambios |
| git diff --check | Aprobado; avisos CRLF→LF informativos |
| Streamlit real por API HTTP local | **35 interacciones aprobadas**, en proceso limpio |
| Navegador real | Campo, referencias, candidatos y cursor sincronizado comprobados |

Los fixtures offline bloquean transferencias. Cubren geometría constante,
expansión progresiva/abrupta, X/Y, separación individual, balón ausente,
referencias insuficientes/cero, ausencia de información futura en los tres modos,
umbrales estrictos, ANY/ALL con desconocidos, persistencia por tiempo, truncamiento,
huecos, frames vacíos, relojes duplicados/solapados, cambios de periodo,
sustitución/salida, composición, jugadores comunes, flags, contexto ausente,
resultados vacíos/no evaluables, exportaciones, integridad y reutilización.
La cobertura de sustituciones/expulsiones hereda también las pruebas F3.1 de
participación/denominadores: no se infiere una expulsión desde un flag sin tiempo.

AppTest verifica selección compartida, catálogo → Breakdown → Replay → Shape →
regreso, exportación y parámetros. Las pruebas desde otro directorio de trabajo
comprueban rutas portables y caché externa. Se mantuvo la prueba de vistas futuras,
actualizando su expectativa para F3.2 ahora autorizado; Recovery/Readiness siguen
como placeholders. No se eliminaron pruebas heredadas.

## Validación real A–F

Solo se usó el partido **1925299**, Brisbane Roar vs. Perth Glory, 2024-12-21,
revisión SkillCorner `4340d274572876239c154c90bc507a9b3250a656`.
Todas las métricas de estos casos se recuperaron de derivados F3.1 compatibles:
**cero lecturas de registros XY y cero recálculos de geometría original** durante
la validación de candidatos. Las verificaciones de integridad sí leen las cuatro
fuentes para calcular sus hashes, como exige el anexo; no son un análisis histórico
ni un recorrido analítico de los registros completos.

Configuración base: hull_area, outfield, incremento relativo >20%, persistencia
0,5 s, referencia mínima 2 frames y 80% de slots nominales. A utiliza referencia
fija de 1 s antes de la fase; B/C/D/E utilizan mediana móvil retrospectiva de 1 s.

| Caso | Fase / periodo | Registros seleccionados | Evaluables | Candidatos |
|---|---|---:|---:|---:|
| A, primera transición, −2/+3 s | 4 / 1 | **204** | 184 | 0 |
| B, segunda transición | 50 / 1 | 111 | 103 | 0 |
| C, quick break | 397 / 2 | 126 | 118 | 0 |
| D, high_block elegido dinámicamente | 10 / 1 | 121 | 113 | 0 |
| D, medium_block elegido dinámicamente | 0 / 1 | 18 | 10 | 0 |
| D, low_block elegido dinámicamente | 5 / 1 | 141 | 133 | 0 |
| E, cobertura incompleta | 251 / 1 | 2 | 0 | **NOT_EVALUATED** |

Los conteos son completos para estas selecciones, no previews ni conteos de todo
el partido. Los periodos de referencia iniciales cuentan entre los registros
seleccionados pero pueden no ser evaluables para detección; el denominador de
cobertura lo declara expresamente. B también se evaluó con ventana móvil de 3 s
y umbrales 10%/50%: 87/111 evaluables y cero candidatos en ambos escenarios.
Los bloques no se excluyen por categoría. El caso E conserva el frame sin jugadores
y no transforma ausencias en expansión. SCI-008 permanece como contexto histórico
del caso C, sin abrir Body Pose.

Caso F, frame XY 281: se conservaron exactamente las áreas F3.1 **1577,7134 m²**
(full team) y **362,7824 m²** (detected full team), dentro de 1e-8 m² de tolerancia.
La diferencia simultánea entre poblaciones no se utilizó como cambio temporal.
Se evaluaron las cuatro poblaciones contra sus propias referencias y se retuvieron
identidades, detección/extrapolación, composición y denominadores de intersección.

## Sensibilidad H y candidatos de revisión

Matriz predefinida sobre A: modos fijo/móvil × ventanas 1/3/5 s × incrementos
10/20/30/50% × persistencias 0,5/1/2 s = **72 configuraciones de hull_area**.

- **48 escenarios evaluables:** cero candidatos, duración soportada total cero.
- **24 escenarios NOT_EVALUATED:** referencias fijas de 3/5 s, con solo 2 s
  explícitamente seleccionados antes de la fase y cobertura mínima 80%.
- Cobertura por modo/ventana: fija 1 s, 184/204; móvil 1 s, 196/204; móvil 3 s,
  180/204; móvil 5 s, 164/204. No se buscaron datos fuera de la selección.

La referencia de intervalo seleccionado [−1,0) produjo el mismo resumen que la
fija de 1 s. No se eligió una configuración para maximizar candidatos ni por EPV.
Como escenario separado para ejercitar todos los detectores y la navegación se
usó **ANY de los 16 indicadores**, referencia fija 1 s, 20% y persistencia 0,5 s:

| Candidato | Inicio | Confirmación | Última observación verdadera | Primer final evaluado | Duración soportada |
|---|---|---|---|---|---:|
| dbc-4aa6770cf81071d0 | 00:00:27.100 / XY 281 | 27.600 / XY 286 | 28.900 / XY 299 | 29.000 / XY 300 | 1,8 s |
| dbc-a27234ef0646f746 | 00:00:38.500 / XY 395 | 39.000 / XY 400 | 41.000 / XY 420 | 41.100 / XY 421 | 2,5 s |

El primero se activa por nearest_median, ball_centroid y ball_second; el segundo
por ball_centroid y ball_nearest. Los picos representativos corresponden a
nearest_median y ball_centroid, respectivamente; cada indicador conserva además
su propio máximo. El primer inicio es **incierto**, porque coincide con el primer
instante evaluable tras la referencia. Ambos conservan advertencias y contexto
de fases/eventos/EPV/presión; esos valores no entran en la definición geométrica.
Estos finales de umbral **no acreditan recuperación defensiva**.

Identidad del escenario numérico de 16 indicadores:
`e98a877b01aecf4199ca197e7c8d94aa2e4ea88af0adf431d45b4ad2aca33a4f`.
El orden explícito de indicadores forma parte de la identidad y determina el
pico representativo; una selección UI con otro orden conserva identidad distinta.

## Verificación independiente I y reutilización J

Una implementación separada filtra directamente por relojes, ordena valores para
obtener medianas, recalcula cambios/umbrales y reconstruye runs y confirmaciones.
Comprobó **3.349 comparaciones numéricas**, incluyendo 2.944 del escenario de 16
indicadores, con tolerancia absoluta **1e-9** y relativa **1e-10**. Diferencia máxima
observada: **0**. Reprodujo las dos tuplas de índices originales
`(20,25,38,39)` y `(134,139,159,160)` para inicio/confirmación/último/final.
Esto verifica la implementación numérica; no la exactitud física ni validez táctica.

Guardas explícitas impidieron transferencias, apertura de Pose/ZIP/GZ, builders e
invocaciones de análisis históricos. Durante los cambios de umbral/persistencia,
se bloquearon lecturas raw XY y la función de cálculo F3.1: no se invocaron.
Los resultados de disco y memoria, gráficos y tres cambios espaciales también
reutilizaron métricas. La intersección diagnóstica puede calcular nueva geometría
sobre coordenadas ya almacenadas cuando cambia la población/referencia; eso se
contabiliza aparte y no modifica las métricas F3.1.

## Interfaz y navegación G

Se verificaron 35 interacciones HTTP con Streamlit real: selección única de partido,
fase 4 con márgenes 2/3, resultado sin candidatos, ANY de 16 indicadores con dos
candidatos, filtros, orden, cursor, capas, contexto, calidad, exportación de 8/9
archivos, Replay, Shape, retorno a Breakdown/catálogo, carga listada y reset.
La configuración ejecutada, selección y márgenes se conservaron. El catálogo
oficial no se modificó; los conjuntos derivados aparecen en una sección separada.

En el navegador se cargó el derivado final de disco, se comprobaron ambos campos
con jugadores/hull/centroides y la referencia real XY 271 frente a XY 281. Un clic
en la serie movió el cursor **20 → 140**, mostrando **XY 401**. Seleccionar el segundo
candidato movió el cursor a **134 / XY 395**. La estrella temporal corresponde al
indicador mostrado; el pico representativo del candidato se etiqueta por separado.

Se corrigieron durante el desarrollo: colisión de campos de estado en CSV,
persistencia de parámetros al regresar de otra vista, etiquetas opacas de análisis
guardados, selección automática del cursor al cambiar candidato, identificación
del indicador del pico y una advertencia de doble valor inicial en el selector de
equipo Shape. ty detectó el caso opcional del selector; se añadió el estado vacío
explícito. Reabrir las fuentes verificadas limpia los resultados de la sesión
anterior para impedir mostrar evidencia incompatible. El log del proceso final solo contiene el arranque, sin warnings ni
tracebacks. Se detuvo únicamente la instancia de prueba; la instancia del usuario
en 8501 quedó intacta.

## Rendimiento observado

Una ejecución local por escenario. Caché F3.2 fría donde se indica; F3.1 compatible
reutilizado. La caché del sistema operativo no se controló. Tiempos Python y HTTP
no equivalen a pintura GPU ni garantizan FPS.

| Operación | Tiempo |
|---|---:|
| Verificación inicial de cuatro fuentes/contexto/índice | 0,7535 s |
| A: preparación de métricas desde derivado F3.1 | 0,1557 s |
| A: referencias / detección / contexto | 0,00636 / 0,00194 / 0,00284 s |
| A: análisis completo y escritura del derivado | 0,3291 s |
| B: cambio solo de umbral, referencias reutilizadas | 0,03278 s total; detección 0,000913 s |
| Reutilización A en memoria / disco | 0,00395 / 0,04334 s |
| Generación Plotly / tres cambios SVG | 0,1493 / 0,0004445 s |
| Exportación A / escenario 16 indicadores | 0,1355 / 0,4037 s |
| HTTP: abrir Replay / Shape / volver a Breakdown | 1,2226 / 0,5816 / 0,3219 s |
| HTTP: volver al catálogo / revisar derivado | 0,2878 / 0,2811 s |

Pico del proceso: **246.689.792 bytes (~235,26 MiB)**, Windows
GetProcessMemoryInfo.PeakWorkingSetSize, máximo de vida del proceso. No es memoria
incremental aislada. Derivado A: **2.840.515 bytes**. Inventario compatible con el
código final: **87 conjuntos**, 245.367.837 bytes, y **12 carpetas de exportación**,
39.714.366 bytes. Los derivados de iteraciones anteriores permanecen externos;
no se borraron originales ni históricos para liberar espacio. TECH-005 documenta
la ausencia de política automática de memoria/evicción.

## Evidencia, integridad y límites

Evidencia externa, relativa a `DI_DATA_DIR`:

- `derived/breakdown-validation/2026-11-30/validation.json`: casos, matriz completa,
  parámetros, identidades, hashes, verificación independiente y tiempos.
- `agent/agent-results.json`, `agent/openapi.json` y `agent/last-snapshot.json` dentro
  de esa carpeta: protocolo e interacciones reales.
- `breakdown-browser-checks.json`, `breakdown-spatial.jpg`, `breakdown-timeline.jpg`
  y `phase4-selected-frame.svg`: evidencia visual.
- `artifact-inventory.json`: carpetas, tamaños, tiempos de exportación y navegación.
- `final-preservation.json`: hashes idénticos tras UI/exportaciones y auditoría de
  los 29 archivos pendientes, sin hallazgos de datos/rutas personales/secretos.
- `derived/defensive-breakdown-exports/<identity>/`: exportaciones con manifest y
  checksums. La carpeta `305853d702395fd156494e9348e15e16c9175d5450fffd216ddd66abef69b07c`
  contiene el escenario numérico de 16 indicadores.

Hashes de fuentes antes/después, idénticos:

| Fuente | SHA-256 |
|---|---|
| Metadata | f4345b32c0fdd7c9990df70050b3a74f57b1992cf762e20f2a4d309bd2fba7d2 |
| XY | 48528be40ad82fa3e2b232e1af8d311705f7d6d119925ef199d2b59ea36fd3c9 |
| Events | 2557acbdcba6547d764b9f7c277c3d7e81a4d58692d6c20c2bfa28625ae0cce3 |
| Phases | a1682a736a9cf1c311cb799f0a949f7e023dca4ebaa9dd294b138e8929271274 |

No se descargaron datos, leyeron/reprocesaron archivos Body Pose, reconstruyeron
índices válidos ni repitieron análisis históricos. Los hashes de Pose tampoco se
recalcularon, pues requeriría leerlos. No se ejecutó la transferencia real a Body
Pose; el botón está habilitado solo para un explorador ya abierto. Esta limitación
de validación respeta la prohibición de lecturas y queda explícita.

No se ejecutaron Linux/macOS, clon remoto limpio ni CI remoto. La portabilidad se
conserva mediante rutas relativas, caché externa, lock y pruebas desde otro cwd;
TECH-002 sigue abierto. No se certifican exactitud física, umbrales universales,
calidad táctica, ground truth, presión, recuperación ni inferencia causal.
SCI-001–014 y TECH-001–004 permanecen abiertos; se añaden SCI-015/016 y TECH-005.

Estado Git final: **29 archivos de código/documentación/pruebas locales**
pendientes de F3.2 (9 modificados y 20 nuevos), sin datos, cachés ni exportaciones
en el repositorio. F3.3, Readiness, F3.5 y F4 no se implementaron. El trabajo se
detiene al cerrar F3.2, a la espera de nueva autorización.
