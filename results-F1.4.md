# F1.4 — Body Pose Quality: resultados de ejecución

Fecha: 2026-11-29. Plataforma ejecutada: Windows, Python 3.14.3,
Streamlit 1.67.0, pandas 2.3.3, pytest 9.2.0 y uv 0.11.15.
No se añadieron dependencias. Todos los paths de datos que aparecen a continuación
son relativos a la caché externa configurada mediante `DI_DATA_DIR` o su valor
portátil por defecto; no forman parte del repositorio.

## Baseline, alcance y trazabilidad

F1.3 fue revisada contra `b7db3d9` y sus 187 pruebas pasaron en 8,16 s,
junto con compileall, pip check, uv lock --check y git diff --check.
Se reutilizó el commit equivalente existente
`445b8c3613821046bd534848a70d2a922cbbad5d`, sin duplicarlo ni reescribir historia.
Los cambios F1.4 se entregan en el árbol de trabajo para revisión.

Único partido de datos reales: **1925299**, Brisbane Roar / Perth Glory,
2024-12-21. Se reutilizaron metadata, XY, eventos, fases y muestra.
La etapa A aprobó integridad y conteos antes de iniciar la descarga completa
expresamente autorizada. No se descargaron nuevos partidos XY ni el segundo
Body Pose. Elegibilidad sigue **Unverified**. No se ejecutó `subir_repo.bat`,
no se modificaron remotos y no se publicó el repositorio.

- GitHub: `4340d274572876239c154c90bc507a9b3250a656`.
- Hugging Face: `a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a`.
- Analizador Body Pose: `1.0.0`.
- Configuración real: bins de 5 s; escenarios de error 10, 20 y 40 cm;
  candidato de cambio de longitud de segmento superior a 0,2 m.
- Límite: 8 GiB descomprimidos, 4 MiB por línea y un millón de frames.

Se revisaron README, MANIFEST, `pose_loading.py` y el tutorial oficial antes
de implementar el motor. Las copias verificadas por Git blob y sus huellas están
en `documentation/F1.4/`. Los enlaces y las distinciones entre contrato,
observaciones y supuestos están en [el contrato](docs/body-pose-data-contracts.md).

## Etapa A: muestra oficial

Lectura completa de `sample_1925299_phase406.jsonl.gz`, con CRC e integridad
verificados. Estado **WARNING**, integridad/procesamiento aprobados.

| Medida observada | Resultado exacto |
|---|---:|
| Registros / frames válidos / frames únicos | 309 / 309 / 309 |
| Observaciones de articulaciones, definición oficial | 143637 |
| Articulaciones conocidas con XYZ válido | 143637 |
| Jugadores únicos / IDs desconocidos | 32 / 0 |
| Observaciones jugador-frame | 9888 |
| Detectadas / extrapoladas | 4973 / 4915 |
| Con joints / sin joints | 4953 / 4935 |
| Detectadas con joints / detectadas sin joints | 4953 / 20 |
| Extrapoladas sin joints | 4915 |
| Hombros, caderas y cabeza completos, cada grupo | 4953 |
| Frames nominales coincidentes con XY / reloj comprobado | 62 / 62 |
| Observaciones presentes en ambas fuentes / solo pose | 1364 / 620 |
| Flags comparables / discrepantes | 1364 / 0 |
| Cambios de segmento candidatos a revisión | 38 |

Cada articulación tiene 4973 oportunidades detectadas y 4953 XYZ válidos:
disponibilidad condicional **99,5978 %**. No hay frames vacíos ni frames sin joints.
Periodo 2, frames 124487–124795, relojes 4654,48–4666,80 s; duración 12,32 s
y frecuencia efectiva 25 Hz. Los otros 247 frames no están en la cuadrícula
exactamente compartida con XY; no son pérdidas de correspondencia.

Los 309 frames corresponden por intervalo a la fase **397**, quick_break /
defending_quick_break. El manifiesto declara 406. El intervalo completo de la
fase 397 admite 315 posiciones de pose; la extensión del archivo admite 309.
Se conservan ambas referencias y se abre SCI-008, sin renombrar ni corregir
originales. Esta discrepancia contextual no es una discrepancia de conteos.

Carpeta canónica de la muestra:
`derived/body-pose-quality/60a85742d88b0f003da3d9aed0f6392c83b045244857651ce406db27af1774ac/1ac15ce33abf405bb27e17ec56de316e/`.
Recibo resumido: `verification/F1.4/sample-run.json`.

## Descarga e integridad del ZIP

Archivo descubierto por manifiesto: `raw/1925299.jsonl.zip`.
Tamaño **623408231 bytes**. SHA-256:
`0415665098d594fb5681815000f7a6312037788a3237910a9f41bb8de5c336a0`.
Ambos valores concuerdan entre el manifiesto GitHub y metadatos LFS de HF.
`main` se resolvió al commit indicado arriba antes de construir la URL de descarga.

La primera transferencia pasó tamaño/hash, pero el validador inicial exigía un
único miembro y rechazó la publicación: el ZIP oficial contiene también
`__MACOSX/._1925299.jsonl`, metadato AppleDouble de 2315 bytes. Se inspeccionó el
directorio mediante un rango HTTP de 64 KiB y se documentó la excepción precisa:
solo el acompañante correspondiente al nombre esperado, hasta 64 KiB y con CRC
válido. Otros miembros, duplicados o directorios excesivos siguen rechazados.
El temporal rechazado se eliminó; la segunda transferencia validó y publicó
atómicamente sin reemplazo. No se guardaron dos copias del original.

Miembro de datos: `1925299.jsonl`, **3345254058 bytes** descomprimidos,
CRC-32 `d59465a0`. El compañero tiene CRC-32 `f273a860`.
Ambos se validaron completos, sin extraerlos al disco.
Recibo: `verification/F1.4/download-1925299.json`.
Transferencia exitosa: **12,921 s**; validación: **8,122 s**.
Estos tiempos no incluyen la transferencia inicial rechazada ni la consulta documental.

## Etapa B: partido completo

Lectura completa, CRC PASS, conteos exactos del archivo y originales sin cambios.
Estado **WARNING**, sin fallo de integridad. No se trata de una vista previa.

| Medida observada | Resultado |
|---|---:|
| Registros / frames válidos / únicos | 153252 / 153252 / 153252 |
| Frames malformados, duplicados o desordenados | 0 |
| Jugadores únicos / desconocidos / IDs duplicados en frame | 32 / 0 / 0 |
| Observaciones jugador-frame | 4902560 |
| Detectadas / extrapoladas | 1552050 / 3350510 |
| Con joints / sin joints | 1540715 / 3361845 |
| Detectadas con joints / sin joints | 1540713 / 11337 |
| Extrapoladas con joints | 2 |
| Entradas de articulaciones conocidas y con XYZ válido | 44680735 |
| Frames sin periodo, sin timestamp y sin jugadores | 47 |
| Frames sin joints | 46495 |
| Frames con fase única / sin fase asociada | 89108 / 64144 |
| Candidatos de cambio de segmento > 0,2 m | 23018 |

En las 29 articulaciones hay 1540715 observaciones válidas por articulación,
incluidas dos con flag extrapolado. La disponibilidad condicional detectada es
1540713 / 1552050 = **99,2695 %**. No se encontraron claves de articulaciones
ausentes dentro de contenedores detectados presentes, ni XYZ o estimaciones
de error ausentes/inválidas dentro de las articulaciones presentes. Esto no
elimina las 11337 observaciones detectadas sin contenedor joints.
Hombros, caderas y cabeza están completos en las 1540715 observaciones con pose.

| Periodo | Frames | Primer–último frame | Relojes (s) | Duración (s) | Hz efectiva |
|---|---:|---|---|---:|---:|
| 1 | 75578 | 25–75602 | 0–3023 | 3023 | 25,000662 |
| 2 | 77627 | 75625–153251 | 2700–5805 | 3105 | 25,000322 |
| No asignado | 47 | 0–75624 | ausentes | no evaluada | no evaluada |

Hay dos pasos de reloj no crecientes en periodo 1 y uno en periodo 2; también
discrepan del paso nominal de 0,04 s. No hay huecos de IDs dentro de cada periodo.
Los rangos de reloj se solapan entre periodos: las comparaciones mantienen
el periodo y nunca unen por reloj solamente. Descansos, frames sin pose y huecos
de fases no se interpretan automáticamente como pérdida de datos.

Ejemplos de distribución del error estimado entregado, en cm; mediana y p90
son aproximados. Denominador por fila: 1540715 estimaciones válidas.

| Articulación | Media | Mediana aprox. | p90 aprox. | Máximo | Proporción <= 20 cm |
|---|---:|---:|---:|---:|---:|
| nose | 8,1283 | 7,4055 | 12,1257 | 25,73 | 99,0256 % |
| lShoulder | 6,5068 | 5,7808 | 8,1749 | 24,46 | 99,1806 % |
| rShoulder | 6,5484 | 5,7808 | 8,1749 | 24,17 | 99,1538 % |
| lWrist | 15,1778 | 13,3789 | 22,9535 | 34,38 | 84,5910 % |
| lHip | 8,7223 | 7,4055 | 11,5436 | 42,00 | 98,5452 % |
| lBigToe | 17,5755 | 15,5035 | 25,3164 | 33,94 | 80,2309 % |

### Sincronización comprobada

30651 frames están en la cuadrícula nominal compartida; nueve carecen de periodo.
Los otros **30642** tienen clave XY y reloj exactamente coincidente. Los 122601
restantes no pertenecen a esa cuadrícula. Diferencia absoluta de reloj en los
30642 pares: media, mínimo y máximo **0 s**. El histograma aproxima incluso un
valor constante por el punto medio de su primer bin (0,000025 s); esa resolución
no es una discrepancia observada del reloj.

527318 observaciones jugador-frame están en ambas fuentes y permiten comparar
flags; **9890** difieren. Hay **453226** observaciones solo en pose y ninguna
solo en XY en estos frames comprobados. Los denominadores incluyen presencias
realmente observadas; no se supone que las poblaciones de ambos productos coincidan.

| Periodo / detección en ambos productos | Pares XY | Media diferencia (m) | p90 aprox. (m) | Máximo (m) |
|---|---:|---:|---:|---:|
| 1 / detectados | 143712 | 0,2876 | 0,3933 | 31,5407 |
| 1 / extrapolados | 114481 | 0,8412 | 1,4010 | 54,4172 |
| 1 / flags distintos | 4839 | 6,5186 | 16,0760 | 55,7184 |
| 2 / detectados | 158356 | 0,3280 | 0,6107 | 21,5104 |
| 2 / extrapolados | 100879 | 1,2275 | 2,6426 | 26,9096 |
| 2 / flags distintos | 5051 | 4,7043 | 12,5958 | 26,1053 |

Estas diferencias entre productos no son error de pose contra ground truth.
No se corrigieron posiciones, flags ni articulaciones.

### Contexto y denominadores

La tabla siguiente usa frames de cada fase una sola vez y, para detección/pose,
**solo el equipo fuera de posesión** según el CSV. Las tablas exportadas conservan
también ambos equipos y los dos roles de cada fase, sin duplicar su población.

| Fase defensiva | Episodios | Frames pose / esperados dentro del archivo | Detectadas con pose / detectadas, equipo defensor |
|---|---:|---:|---:|
| defending_transition | 2 | 663 / 663 | 4628 / 4657 (99,3773 %) |
| defending_quick_break | 9 | 2430 / 2430 | 20279 / 20336 (99,7197 %) |
| high_block | 66 | 14127 / 14127 | 63168 / 63490 (99,4928 %) |
| medium_block | 160 | 33381 / 33381 | 215244 / 216791 (99,2864 %) |
| low_block | 95 | 24877 / 24877 | 232581 / 233683 (99,5284 %) |

En medium_block, el denominador de **fases completas** es 33593 posiciones,
212 más que la porción dentro de la extensión del archivo. No se oculta esa
diferencia llamando 100 % a la cobertura de todo el intervalo oficial.
Las dos transiciones son los índices 4 y 50, periodo 1, equipo defensor 1802:
385/385 y 278/278 frames. Considerando ambos equipos, la pose detectada cubre
4868/4895 y 3498/3521 observaciones, respectivamente.
La disponibilidad de hombros/caderas/cabeza coincide con pose en estas fases;
medium_block incluye además una observación defensora con joints y flag extrapolado.

Medias de `p90_mae_cm` de todas las articulaciones de **ambos equipos** por
categoría: transition 13,2302 cm (242614 observaciones), quick_break 12,8880
(996730), high_block 12,4177 (4308385), medium_block 12,4738 (12496796),
low_block 12,9176 (11488843). Cada fase conserva su distribución en la exportación;
estas diferencias descriptivas no acreditan efectos de la fase sobre la precisión.

Eventos: 5222 de la fuente, 10444 extremos. Hay 5345 extremos fuera de la
cuadrícula exacta de pose, 4926 con reloj comprobado y 173 con conflicto de reloj.
Los 173 son extremos iniciales en la cuadrícula compartida; no sustituyen ni
contradicen los 332 conflictos OBE del análisis histórico con su propio denominador.

| Cohorte | Eventos aplicables | Inicio: pose + XY simultáneos | Fin: pose + XY simultáneos |
|---|---:|---:|---:|
| Todos | 5222 | 2019 (38,6633 %) | 2197 (42,0720 %) |
| EPV disponible | 1045 | 493 (47,1770 %) | 496 (47,4641 %) |
| Presión disponible | 945 | 456 (48,2540 %) | 457 (48,3598 %) |
| EPV y presión disponibles | 944 | 456 (48,3051 %) | 457 (48,4110 %) |

Son disponibilidades en extremos de evento, manteniendo el denominador total
aplicable y las restricciones de cuadrícula/reloj/actor. No son una tasa de pose
perdida ni una afirmación de cobertura continua durante el evento.

### Rendimiento y recuperación

| Medida | Muestra | Partido completo |
|---|---:|---:|
| Validación inicial (s) | 7,373 | 7,931 |
| Índice XY (s) | 1,469 | 1,421 |
| Procesamiento de pose (s) | 1,754 | 568,560 |
| Total del pipeline, con validaciones (s) | 10,770 | 579,022 |
| Exportación (s) | 0,794 | 1,129 |
| Pico del proceso tras análisis (bytes) | 94920704 | 137408512 |
| Pico tras exportar (bytes) | 191082496 | 218992640 |
| Bytes de 16 productos derivados | 41957712 | 58334488 |

El completo utilizó aproximadamente **131,04 MiB** de pico tras analizar y
**208,85 MiB** tras exportar; los derivados ocupan **55,63 MiB**, excluyendo sus
pequeños manifiestos/métricas. Medición de pared con `perf_counter` y pico de vida
del proceso Windows, no memoria incremental exclusivamente del motor ni medida
de toda la máquina. La máquina ejecutaba otras aplicaciones; no es un benchmark
aislado. Los CSV repiten procedencia por fila, aumentando el tamaño de exportación.

Hubo dos intentos largos interrumpidos sin traceback ni resultado final: uno
en el ejecutor interactivo y otro iniciado como proceso hijo. No se determinó
la causa. Ningún prefijo fue certificado. El intento final, en un proceso oculto
independiente del ejecutor, reutilizó el ZIP verificado y terminó con salida 0
en 580,310 s incluyendo arranque/exportación. Los logs y `full-detached.exit.json`
se conservan externamente. El lanzador de diagnóstico Windows no es una dependencia
del código portable ni modifica los comandos CLI habituales.

### Exportaciones y auditoría de originales

Carpeta canónica completa:
`derived/body-pose-quality/30c9f52ecb335a984816e07d6d92b1e8b5c8ba3a4b81dd27b4aa47083513c9ad/57e9aed6748049bea12b379c59eeaf66/`.
Punteros para recarga: `metadata/pose-reports/1925299-sample.json` y
`metadata/pose-reports/1925299-full.json`.

Se reabrieron y verificaron tamaño/SHA-256 de **16 productos por alcance**:
dos resúmenes JSON, trece CSV y el snapshot agregado JSON. Se comprobaron los
conteos de filas CSV contra los agregados. Cada conjunto incluye además
`manifest.json` y `execution-metrics.json`.

| CSV del completo | Filas |
|---|---:|
| body-pose-quality-by-joint.csv | 29 |
| body-pose-quality-joint-coverage.csv | 1885 |
| body-pose-quality-by-player.csv | 64 |
| body-pose-quality-by-period.csv | 3 |
| body-pose-quality-by-phase.csv | 483 |
| body-pose-quality-by-team-phase.csv | 966 |
| body-pose-quality-timeline.csv | 1227 |
| body-pose-anatomical-consistency.csv | 594 |
| body-pose-xy-sync-by-period.csv | 3 |
| body-pose-xy-sync-by-player.csv | 64 |
| body-pose-contextual-coverage.csv | 8 |
| body-pose-event-associations.csv | 10444 |
| body-pose-quality-issues.csv | 2 |

Los resúmenes se llaman `body-pose-quality-summary.json` y
`body-pose-xy-sync-summary.json`. Contienen configuración, revisiones, unidades,
denominadores y hashes; los CSV conservan esos metadatos por fila. El snapshot
`body-pose-analysis.json` contiene agregados, no millones de joints individuales.

| Original | Bytes | SHA-256 antes = después = auditoría final |
|---|---:|---|
| Match metadata | 28396 | f4345b32c0fdd7c9990df70050b3a74f57b1992cf762e20f2a4d309bd2fba7d2 |
| XY tracking | 97091519 | 48528be40ad82fa3e2b232e1af8d311705f7d6d119925ef199d2b59ea36fd3c9 |
| Dynamic Events | 5043601 | 2557acbdcba6547d764b9f7c277c3d7e81a4d58692d6c20c2bfa28625ae0cce3 |
| Phases of Play | 131104 | a1682a736a9cf1c311cb799f0a949f7e023dca4ebaa9dd294b138e8929271274 |
| Body Pose sample | 1926895 | eb10f537c5c3b3c80018d5670f16cb788b14a3529d0be0b36a077bd1b41aeb4a |
| Body Pose full | 623408231 | 0415665098d594fb5681815000f7a6312037788a3237910a9f41bb8de5c336a0 |

La auditoría externa `verification/F1.4/final-data-audit.json` acredita estos
resultados, catálogo de 20 partidos, un único ZIP en `bodypose/` y cero temporales
`.part` de pose. Una ruta de inventario incorrecta en el script auxiliar se corrigió
antes del PASS final; los hashes y contenidos no cambiaron. No se extrajo el JSON.

## Pruebas, interfaz y portabilidad

Las 187 pruebas previas se conservan. Las 55 nuevas cubren descarga/confirmación,
manifiesto y revisión inmutable, tamaño/hash/CRC, transferencia interrumpida,
miembros ZIP, límites, cancelación, frames/periodos, ausencia de joints y claves,
coordenadas y errores inválidos, denominadores, anatomía, cuadrícula 10/25 Hz,
conflictos de reloj, fases/eventos, exportación, portabilidad, AppTest y filtros
sin rescaneo. Las pruebas offline bloquean los puntos de acceso de red.

Resultado final del motor y esquema: **242 pruebas aprobadas en 11,77 s**,
sin advertencias de pytest. `compileall`, `pip check`, `uv lock --check`
(41 paquetes) y `git diff --check`: todos con salida 0.
Comprobaciones automáticas: `verification/F1.4/automated-checks.json` y logs
individuales. Los checks de ejecución real se conservan separados de las pruebas
sintéticas. La aplicación responde HTTP **200** tanto en `/` como en
`/_stcore/health`, puerto local 8505. Registro: `http-startup.json`.

La muestra real se abrió en el navegador y mostró sus conteos, tablas, serie
temporal y esquema de 29 nodos. AppTest comprobó las cuatro métricas del esquema,
escenario de 20 cm, periodo 2, ventana temporal, cambio de bin y exportaciones,
con **cero rescaneos, cero excepciones y cero errores de UI**. Los 15 botones de
exportación Body Pose están disponibles; hay 17 botones de descarga en toda la app.
La escala de proporciones del esquema queda fijada en [0,1].

El completo también pasó la misma prueba de UI real en 4,504 s, con los conteos
153252 / 44680735 y cero rescaneos, excepciones o errores. En el navegador se
confirmaron esos conteos y el esquema coloreado por p90 estimado. Recibos:
`sample-real-apptest.json` y `full-real-apptest.json` bajo `verification/F1.4/`.
AppTest emitió únicamente el aviso habitual de ejecución sin ScriptRunContext
en el hilo principal; el registro del servidor no muestra errores de la app.

No hay paths personales, IDs del partido de referencia ni hashes esperados
codificados en los motores nuevos. El match ID y los permisos de descarga son
parámetros de ejecución. Datos, cachés, documentación descargada, logs y reportes
están fuera del repositorio. Las pruebas ejecutan la aplicación y el pipeline
también desde otro directorio de trabajo. Se conservan `run.bat`, `run.sh` y el
lockfile. No se afirma ejecución real en Linux/macOS, otra versión Python o un
clon limpio remoto; son verificaciones pendientes, no pruebas realizadas aquí.

## Estado Git y entregables

Baseline HEAD: `445b8c3`. Cambios F1.4 sin commit: nueve módulos `pose_*.py`,
tres archivos de pruebas, tres documentos técnicos/científicos y este informe;
actualizaciones de README, CODEX_TASK, decisiones, integración en `app.py`,
bloqueo de red de pruebas y una aclaración textual en la sección Tracking Quality.
Los motores históricos, informes F1.1/F1.2/F1.3, elegibilidad y dependencias
permanecen sin cambios. Los archivos nuevos son código, pruebas y documentación;
no se incorporan datos, secretos, cachés ni logs. No se realiza publicación.

## Interpretación y límites

Los conteos completos y los umbrales usan todas las observaciones válidas.
Mediana, p90 y p95 son **aproximaciones** por histograma logarítmico acotado,
con límites de bin exportados; las medias usan aritmética float. El método,
denominadores y límites están en [calidad y sincronización](docs/body-pose-quality.md).
`p90_mae_cm` es una estimación entregada por el proveedor, no error medido contra
ground truth; su p90 agregado es un segundo nivel estadístico.

Los 0,2 m y los escenarios 10/20/40 cm no son umbrales científicos validados.
Los candidatos anatómicos no son articulaciones inválidas. No se valida la
semántica izquierda/derecha sin referencia independiente. Z no establece altura
sobre el terreno. Las presencias/flags/posiciones de dos productos pueden diferir.
Las asociaciones con eventos describen extremos concretos, no todo su intervalo.

SCI-001 a SCI-007 siguen abiertas y SCI-008 registra la discrepancia de la muestra:
[registro científico](docs/scientific-issues.md). Se mantienen las dos transiciones
defensivas oficiales separadas de quick_break y bloques. No se usan coordenadas
OBE, ni se recalcula EPV/presión. No se estima orientación táctica, scanning,
mirada, percepción, intención, causalidad ni suficiencia científica.
F1.4 se cierra sin iniciar F2; F2 requiere nueva autorización.
