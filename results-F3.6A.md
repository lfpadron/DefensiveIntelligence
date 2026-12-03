# F3.6A — Resource Characterization & Scientific Readiness Audit

2026-12-03 · America/Mexico_City · partido **1925299** · elegibilidad **Unverified**.

F3.6A concluye con scripts independientes de diagnóstico, mediciones externas y
propuestas documentadas. No se modificaron motores científicos ni la interfaz de
producción. No se implementaron optimizaciones, evicción, F3.6B, F4 ni F6.

## Consolidación y comprobaciones

Se reutilizó el commit existente **d16d2129d370659ad5d15f836d21475d1caa36e3**,
equivalente a la entrega F3.5B aprobada, sobre el baseline F3.5A
`5f6512000e0d422c338727eabbf1a10ac0ee63ae`. Su diferencia contiene 25 archivos,
1.779 inserciones y 62 eliminaciones. No se duplicó el commit ni se reescribió
historia. No se ejecutó `subir_repo.bat`, modificaron remotos o publicó contenido.

| Comprobación | Resultado |
|---|---|
| Suite inicial completa, ejecutada **una sola vez** | **634 passed, 80,00 s**; proceso envolvente 81,95 s |
| Inventario reutilizando JUnit | 634 casos / 33 módulos / 22 scripts históricos `validate*.py`; suma de tiempos por caso 74,745 s |
| Nuevas pruebas de diagnóstico, cierre | **19 passed, 0,46 s**; no se ejecutó una suite combinada de 653 |
| compileall | PASS; inicial y sobre los scripts añadidos |
| pip check / uv lock --check --offline | PASS / PASS; ninguna dependencia añadida |
| Tipado del incremento F3.5B | PASS, seis módulos Workbench |
| Tipado de los siete scripts nuevos | PASS, sin supresiones generales |
| Tipado completo de src | **168 diagnósticos en 17 archivos**, igual al número heredado; TECH-006 abierto |
| git diff --check | PASS; avisos informativos CRLF→LF, sin errores de espacios |
| Exclusión de datos/cachés/secretos/rutas personales | Auditoría inicial de 244 archivos versionados sin hallazgos; revisión final incluye archivos nuevos |
| Ejecución CLI desde otro directorio | PASS para la entrada de diagnóstico; instalación limpia Linux/macOS/CI remoto no probada |
| Originales / análisis históricos / código protegido | **6 / 7 / 38 hashes iguales antes y después** |

Se conservaron todos los tests existentes. Hubo ejecuciones específicas de los
nuevos tests mientras se añadían contratos; no se repitió la suite inicial completa.
El XML se conservó sin el nombre del equipo. Las rutas de informes se normalizan
a PROJECT/DATA/HOME. La comparación de producción `git diff HEAD -- src` está vacía.

## Protocolo, equipo y alcance

El [protocolo](docs/resource-characterization-methodology.md) se escribió antes de
las mediciones. AMD Ryzen 7 5700U, 8 núcleos físicos / 16 lógicos,
14.870.306.816 bytes de RAM (~13,85 GiB), Windows 11 Home Single Language
64 bits 10.0.26300. Python 3.14.3, Streamlit 1.67.0, Plotly 6.9.0,
pandas 2.3.3, pytest 9.2.0 y ty 0.0.114.

Inicialmente había dos procesos Python ajenos al diagnóstico y procesos Codex;
no había servidor Streamlit escuchando en 8501–8510. No se detuvieron procesos
del usuario. Se registraron PIDs iniciados/finalizados, sin comandos completos,
números de serie ni identificadores personales. Se cerraron los workers y las
dos instancias temporales propias —inspección y medición— y la pestaña de navegador.

Se usaron exclusivamente los originales locales de SkillCorner:

- GitHub: `4340d274572876239c154c90bc507a9b3250a656`.
- Hugging Face: `a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a`.
- Fase 4, periodo 1, XY `[281,435)`, reloj original 27,1–42,5 s,
  márgenes 2/3 s: selección autorizada **[25,1,45,5) s**, 204 registros XY y 510 Pose.
- Shape: configuración histórica de equipo defensor de la fase, cuatro poblaciones.
- Breakdown: ANY, 16 indicadores, referencia fija de 1 s, incremento relativo >20%, persistencia 0,5 s.
- Recovery: dos candidatos históricos, indicadores disparadores originales,
  horizonte 5 s desde pico, banda simétrica ±10%, ALL y persistencia 0,5 s.
- Readiness: configuración histórica, 16 identidades de equipo, ancla XY 281,
  ventana 2 s previa / 3 s posterior; 125 frames activos, 2.000 filas jugador-frame.

Las identidades se reciben desde el manifiesto de validación, no se convierten
en reglas científicas. No se extendió el horizonte, analizaron otros partidos,
descargaron datos, reconstruyeron índices o repitieron pipelines completos de QC.
Se leyeron ventanas indexadas; la verificación de integridad de los runtimes sí
relee bytes originales para hashing. Hashing no es un reprocesamiento del tracking
o del archivo Body Pose completo. Los outputs nuevos permanecen fuera del repositorio.

## CPU, memoria e instrumentación

Las cargas fueron secuenciales. Un worker científico por vez, límite 180 s y
1,5 GiB de working set; ningún límite se excedió. Muestreo externo cada 250 ms,
perf_counter/process_time, Windows GetProcessTimes/GetProcessIoCounters/PSAPI,
cProfile y tracemalloc. Ninguna herramienta de monitorización se instaló.

| Ejecución | Wall del supervisor | CPU muestreada | Pico working set de vida del proceso | Máximo muestreado | Hilos máx. |
|---|---:|---:|---:|---:|---:|
| Normal completa | 27,014 s | 26,156 s | 640.499.712 B / 610,83 MiB | 612.872.192 B | 4 |
| cProfile + tracemalloc | 135,011 s | 133,313 s | 1.288.290.304 B / 1.228,61 MiB | 1.280.200.704 B | 4 |

CPU normal ~98,69% de **un** procesador lógico, ~6,17% normalizado entre los 16;
no demuestra saturación del equipo. Los contadores normales registraron
2.654.749.984 B de lecturas y 107.003.584 B de escrituras **lógicas del proceso**,
incluidos integridad, resultados, exportaciones y diagnóstico; no son tráfico
físico de disco ni tamaño de observaciones analizadas.

El pico trazado Python fue **572.979.831 B**. No equivale a RSS ni incluye todas
las asignaciones nativas. Los tiempos interiores de workload fueron 26,541 y
134,485 s (~5,07×), observación descriptiva que incluye comparación/exportación
y bucles de presentación limitados por tiempo, no un benchmark con idéntico número
de dibujos. Los cuatro payloads científicos sí fueron exactamente equivalentes
en ambos modos. El pequeño control de muestreo dio ratios 0,997–1,155; mide inicio
y un tick en tareas ~0,2 s, con ruido, no un límite del overhead sostenido.

**Temperatura, ventiladores, potencia y throttling: no evaluados.** El ruido del
ventilador no establece sobrecalentamiento, saturación ni fuga. Tampoco se midieron
GPU FPS, I/O físico, CPU exclusiva del navegador o caché fría del sistema operativo.

## Motores e integración

Tiempos normales, segundos. Los snapshots de proceso añaden overhead a etapas
cortas; no interpretar ~10 ms como latencia pura. Costes inclusivos no se suman.

| Componente | Preparación / acceso | Cálculo nuevo + derivado | Deserialización histórica | Reutilización en memoria, 3 llamadas | Exportación |
|---|---:|---:|---:|---:|---:|
| Shape | 0,514 inicialización; 0,171 verificación de cuatro fuentes dentro de ella | 0,749; cálculo envuelto 0,622 | 0,104 | 0,010–0,010 | 0,984, incluye figura |
| Breakdown | Padres Shape ya preparados | 0,334; analyze_prepared 0,194 | 0,147 | 0,012–0,013 | 0,406, incluye figura |
| Recovery | Validación/carga de padres incluida | 0,731 | 0,027 | **0,508–0,515**, vuelve a cargar padres | 0,077, incluye figura |
| Readiness | Pose existente 3,054; preparación indexada 2,135 dentro del cálculo | **3,605** | 0,320 | 0,011–0,012 | **2,073** |
| Episode Intelligence | Resolver, deserialización y proyección **1,011** | No motor científico adicional | Shape/Breakdown/Recovery/Readiness separados en resolver | **0,559–0,564** al pedir carga de la familia; reconstruye momentos/timeline | Export integrado de Workbench 0,038 |

Readiness separó consulta indexada 0,130 s, 510 estados originales con asociación
XY exacta 2,005 s, anatomía 0,267 s, temporal circular 0,031 s, movimiento 0,015 s
y sensibilidad histórica 0,036 s. Ensamblado incluye anatomía; no sumar ambos.
Recovery midió congelación de referencias 0,0063 s, calidad 0,1926 s y detección
0,0033 s; no preparó extensión fuera de la selección.

cProfile identificó serialización JSON (26,94 s inclusivos), CSV de exportaciones
(24,63 s), reconstrucción de timeline (18,88 s), estados Pose (15,23 s), cargas de
padres (6,42 s) y fingerprints (2,10 s). Incluyen instrumentación y múltiples
llamadas; JSON incluye comparaciones del propio diagnóstico. Escrituras Path
registraron 0,133 s (`write_bytes`) y 0,022 s (`write_text`) bajo profiler; no
atribuir el resto a disco. El coste normal de escribir/serializar derivados se
incluye en la etapa correspondiente; no hay una separación normal perfecta de
todas sus subetapas. Se conserva el perfil completo para investigar sin reruns.

## Tactical Workbench y navegador

Workbench reutilizó las fuentes abiertas del worker; los tiempos de apertura
0,028 s XY / 0,013 s Pose son **fuente caliente**, no arranque frío. La primera
carga de cada sesión real de Streamlit promedió 6,949 s HTTP; incluye preparación,
render inicial y transporte local. No hubo cálculo científico en interacciones.

| Vista | Resolver tiempo + observación | Construir Plotly | Serializar Plotly | Construir SVG | Payload Plotly / SVG |
|---|---:|---:|---:|---:|---:|
| Tactical | 0,009 s | 0,190 s, primer uso | 0,014 s | 0,009 s | 18.314 / 6.987 B |
| Orientation | 0,015 s | 0,016 s | 0,010 s | 0,010 s | 30.679 / 15.852 B |
| Regional Pose | 0,021 s | 0,015 s | 0,010 s | 0,010 s | 58.471 / 37.623 B |
| Individual | 0,013 s | 0,036 s | 0,010 s | 0,009 s | 16.920 / 5.444 B |

La preparación geométrica está incluida en constructores; el resolver de frames
tiene contador propio. Primer uso de Plotly y consultas calientes no son repeticiones
equivalentes. Cambios de vista/cursor/gráfica reutilizaron evidencias: **0 cargas
completas adicionales, 0 consultas de ventana adicionales**, caché de presentación ≤12.

Dos sesiones API secuenciales, tres rondas cada una, **166 interacciones** sin
errores: cambio de perspectiva medio 0,838 s, jugador 0,454 s, zoom 0,440 s,
gráfica 0,462 s, regreso al catálogo 0,367 s y regreso a Workbench 0,499 s.
HTTP incluye servidor, serialización de protocolo, transporte y decodificación;
no es una medida aislada del navegador. Se registraron 130 ejecuciones completas
del script entre API y navegador; los reruns exclusivos de fragmento no pasan
todos por el finalizador diagnóstico. No se resta su media de latencias no emparejadas.

En el navegador real se observaron ocho reproducciones breves desde 28,6 s,
esperando confirmación visual de Play y Pause. No hubo errores ni avisos de consola.

| Vista | Velocidad | Reloj final | Actualizaciones efectivas | Slots omitidos | Actualizaciones servidor/s |
|---|---:|---:|---:|---:|---:|
| Tactical | 1× | 30,300 | 3 | 14 | 1,72 |
| Tactical | 4× | 36,000 | 3 | 71 | 1,60 |
| Orientation | 1× | 30,600 | 4 | 46 | 1,99 |
| Orientation | 4× | 36,440 | 4 | 192 | 2,03 |
| Regional Pose | 1× | 30,600 | 4 | 46 | 1,98 |
| Regional Pose | 4× | 36,600 | 4 | 196 | 2,00 |
| Individual | 1× | 30,400 | 3 | 42 | 1,63 |
| Individual | 4× | 34,920 | 3 | 155 | 1,90 |

Actualizaciones derivadas del desplazamiento de slots y contador de omisiones;
IDs XY y Pose siguieron separados. En 36,440/34,920 s había Pose sin XY exacto,
explicitado como no disponible. El humanito individual se observó en 3D.
Los tiempos de automatización 2,934–3,992 s incluyen control/DOM; no son tiempos
puros de reproducción o pintado. No son FPS de GPU. La cadencia mínima existente
de 0,5 s y costes de UI/serialización explican parte de la frecuencia; no hay
evidencia para atribuirla al cálculo científico ni para exigir un frontend nuevo.

## TECH-005, almacenamiento y TECH-006

El [inventario de propietarios y liberación](docs/resource-memory-and-storage.md)
distingue estados XY/Pose, resultados, proyecciones, figuras, session_state y
referencias compartidas. El servidor medido llegó a **365,9 MiB** muestreados y
30 hilos; menor que el escenario F3.5B que abría más modelos, no una mejora implementada.
Tras liberación, RSS quedó entre 285,4 y 298,3 MiB. Las proyecciones/mapas se vaciaron;
se repobló el frame actual y sobrevivieron cachés de fuentes. Dos sesiones caducaron
con `unknown_session`; RSS ~296,2 / 298,3 MiB no cayó inmediatamente. No se demostró
una fuga ni estabilidad de duración indefinida. TECH-005 permanece abierto.

Inventario final: **3.658 archivos, 5.978.273.205 B / 5,568 GiB**, previo a escribir
el propio inventario y pequeños registros de cierre posteriores. Cada archivo
tiene ruta relativa, categoría, bytes y metadatos/dependencias disponibles.

| Categoría | Archivos | Bytes |
|---|---:|---:|
| Seis originales verificados | 6 | 727.629.746 |
| Índices | 3 | 14.024.704 |
| Cachés de acceso indexado | 52 | 705.756.783 |
| Resultados con manifiesto compatible actual | 376 | 783.670.542 |
| Implementaciones anteriores/desconocidas | 534 | 987.042.063 |
| Exportaciones | 1.270 | 900.426.854 |
| Evidencia de calidad | 670 | 1.509.651.808 |
| Evidencia de validación y diagnóstico | 468 | 317.956.049 |
| Metadatos/no clasificados, preservar | 279 | 32.114.656 |

No se hallaron archivos con sufijo temporal/incompleto en ese corte. No equivale
a certificar que todo artefacto desconocido esté completo. Compatibilidad de
manifiesto no reemplaza verificar cada payload ni la elegibilidad científica.
El diagnóstico ocupa aproximadamente 239 MB en ese punto; incluye nuevas copias
acotadas, exportaciones, perfiles, intentos y metadatos. Retención propuesta **dry-run:
KEEP para todos los archivos**. Antigüedad sola no autoriza eliminación.

[TECH-006](docs/resource-static-typing.md) clasifica los 168 diagnósticos por
ubicación/código, causas probables y riesgos. La triage no prueba bugs ni falsos
positivos. Tres diagnósticos afectan un archivo protegido (`replay_engine.py`);
otros pueden afectar identidades de QC anteriores. Los grupos de corrección
propuestos requieren revisión de hashes, contratos y pruebas, sin supresiones.

## Hallazgos, ajustes y límites

- **TECH-007 nuevo, abierto:** la recomputación Shape eligió un catálogo compatible
  más reciente por mtime. Cambió solamente el recibo `catalog_context`, además de
  timings. El intento inicial se detuvo y conservó; luego se compararon exactamente
  todos los campos científicos, identidades, fuentes y parámetros. Ambas procedencias
  permanecen registradas. Ningún resultado histórico se reescribió.
- El inventario final encontró un formato histórico con ancla textual; se corrigió
  únicamente el diagnóstico para conservar identidades/anclas opacas o nulas.
  Tres fixtures adicionales cubren el caso. No se migraron manifiestos históricos.
- **TECH-008 nuevo, abierto:** `quality_reference.folder` de Readiness hereda una
  ruta local. Después de comparar exactamente los resultados, se normalizó ese
  campo solamente en las dos copias diagnósticas nuevas, conservando checksums
  previos y marcándolas `complete=false, diagnostic_only=true`: no son entradas
  reutilizables del caché analítico. Ningún original o resultado histórico cambió.
  La revisión de privacidad final no encontró rutas personales en las evidencias nuevas.
- El servidor API carece de cierre explícito: se usó TTL=10 s únicamente por CLI
  de diagnóstico y se comprobó su expiración antes de la siguiente sesión. La
  configuración de producción permanece intacta.
- La prueba visual excedió el objetivo nominal de dos segundos wall por muestra
  debido a acknowledgements/DOM; registra su duración real y no amplía la selección.
  Se excluyó una lectura preliminar sin confirmación de Pause y se reabrió un
  menú que había quedado obsoleto. Los ocho registros finales están asentados.
- No hay mediciones térmicas, de disco físico, pintado/GPU, aislamiento de CPU del
  cliente, concurrencia masiva, todos los controles de motores abiertos, otras
  plataformas o procesamiento multi-match. No se generaliza linealmente rendimiento
  ni validez científica. Esas mediciones no se presentan como criterios cumplidos.

## Entregables y cierre

- Siete scripts: `resource_probe`, `resource_audit`, `resource_workload`,
  `characterize_resources`, `resource_server`, `resource_streamlit`, `resource_agent`.
- 19 tests nuevos de contratos, límites, no-red/build/scan, equivalencia,
  metadatos históricos, privacidad, muestreo y cierre de hijo propio.
- Protocolo, memoria/almacenamiento, triage de tipado,
  [perfiles de tests y operación](docs/resource-operation-and-tests.md),
  [preparación y backlog F4](docs/f4-readiness-and-backlog.md),
  [matriz priorizada F3.6B](docs/f3.6b-optimization-plan.md), roadmap y decisiones.
- Lema oficial y narrativas en README e [identidad](docs/project-identity.md).
  Coaching Stories permanece como post-it OPTIONAL de F6.
- Evidencias en `DATA/derived/resource-characterization/2026-12-03/`:
  baseline/JUnit, checks, inventario de tests, typing.json, integridad antes/después,
  `normal` (intento conservado), `normal-2`, `profiled`, perfiles/asignaciones,
  exportaciones nuevas, cuatro SVG, muestreo y overhead, dos logs de servidores,
  resultados API, observaciones del navegador e inventarios antes/finales.

El contenido científico de los cuatro motores coincide exactamente con sus
referencias en normal y profiled, excluyendo únicamente timings superiores y el
recibo contextual documentado; esa comparación precede a la normalización de la
ruta local en las dos copias diagnósticas de Readiness. La integración reutiliza
la misma base de datos, contratos y motores. SCI-001–023 y TECH-001–006 siguen
abiertos; se añaden TECH-007 y TECH-008.

Estado Git al cierre: rama `master`, HEAD `d16d212`, cambios F3.6A locales para
revisión; sin cambios en `src`, dependencias ni tests anteriores. No se creó un
commit F3.6A ni se publicó el repositorio. La implementación se detiene aquí y
requiere autorización posterior para F3.6B/F4/F6.
