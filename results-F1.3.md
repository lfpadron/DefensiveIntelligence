# F1.3 — resultados de Contextual Data Quality

Fecha: **2026-11-29**. Plataforma ejecutada: Windows, Python 3.14.3, Streamlit
1.67.0, pandas 2.3.3, pytest 9.2.0 y uv 0.11.15. Sin nuevas dependencias.

**F1.3 implementada y validada, con advertencias contextuales pendientes de
interpretación.** Datos exclusivamente SkillCorner Open Data. No se modificaron
originales ni elegibilidad, no se descargaron otros partidos o Body Pose completo,
no se modificaron remotos ni se publicó el repositorio. No se ejecutó
`subir_repo.bat`. No se inició F1.4.

## Baseline y estado del proyecto

Se leyeron AGENTS.md, CODEX_TASK.md, README, informes anteriores, documentación
técnica y código. F1.2 estaba aprobada por el usuario pero todavía sin commit
independiente. Tras comprobar sus 144 pruebas y controles, se consolidó en:

`b7db3d92826e69d4623450d444e8d1f7a4e71176`

Padre F1.1: `055528b3145725f6c94d623b7061b6e0188591de`; F0: `9a1eeac`.
Se conservaron la rama `master`, el remoto preexistente y el historial.
Los cambios F1.3 quedan **sin commit**, separados del baseline: seis módulos
contextuales, integración en app.py, dos archivos de pruebas, dos documentos
técnicos, este informe y actualizaciones de README/CODEX_TASK/decisiones.
Los motores F1.1/F1.2 y los archivos de dependencias permanecen sin cambios.

## Pruebas y comprobaciones ejecutadas

| Comprobación | Resultado observado |
|---|---|
| Baseline `pytest` antes de cambios | 144 passed, 7,90 s |
| Suite final offline `pytest -q -p no:cacheprovider` | **187 passed, 8,83 s**; 144 anteriores + 43 nuevas |
| `python -m compileall -q src app.py` | Sin errores |
| `python -m pip check` | `No broken requirements found.` |
| `uv lock --check --offline` | 41 paquetes, lock coherente |
| `git diff --check` | Sin errores de whitespace |
| AppTest sintético | Análisis, filtros sin rescaneo, cambio de configuración explícito, exportaciones, autorización de descarga, directorio de trabajo diferente |
| AppTest con datos reales | 0 excepciones, 0 errores; 1 análisis, cambio a periodo 2/2700–2760 s y bin de control 10 s sin repetirlo; resultado guardado conserva bin de 5 s |
| Catálogo local oficial | 20 partidos consultables; no se refrescó a otra revisión |
| Streamlit local | HTTP 200 en `/` y `/_stcore/health`, respuesta `ok`; puerto 8504 |
| Exportaciones | 13 archivos de resultados reabiertos; tamaños y SHA-256 coinciden con el manifiesto |
| Conservación | Cinco entradas con huella anterior = posterior; hash de la lectura XY también coincide |

Las pruebas offline bloquean las llamadas HTTP de la aplicación y usan fixtures
pequeños. Cubren campos condicionales, categorías/IDs, duplicados, referencias
ausentes, periodos y relojes solapados, exactitud/aproximación/empates, fases y
extremos, ausencias, detección/extrapolación, transformación espacial, metadatos
ausentes, revisiones incompatibles, límites, exportaciones y portabilidad.

La primera prueba real de UI detectó conversiones automáticas de Arrow al mezclar
periodos numéricos con `unassigned`. Se corrigió la presentación; la repetición
final registró **0 advertencias de serialización**. AppTest emite su aviso habitual
de `ScriptRunContext` fuera del servidor; no es un error de la aplicación.

El servidor de revisión queda en [http://127.0.0.1:8504](http://127.0.0.1:8504).
La validación de interfaz fue automatizada; no se atribuye una revisión manual
F1.3 al usuario. No se ejecutaron Linux/macOS, otras versiones de Python ni CI remoto.

## Fuentes e integridad

Partido **1925299**, Brisbane Roar vs. Perth Glory, 2024-12-21. Revisión única:
`4340d274572876239c154c90bc507a9b3250a656`. Solo Dynamic Events fue una descarga
nueva de datos en F1.3 (5.043.601 bytes); también se consultó documentación oficial.

| Entrada | Bytes | SHA-256 antes y después |
|---|---:|---|
| Match Metadata | 28.396 | `f4345b32c0fdd7c9990df70050b3a74f57b1992cf762e20f2a4d309bd2fba7d2` |
| XY tracking existente | 97.091.519 | `48528be40ad82fa3e2b232e1af8d311705f7d6d119925ef199d2b59ea36fd3c9` |
| Dynamic Events | 5.043.601 | `2557acbdcba6547d764b9f7c277c3d7e81a4d58692d6c20c2bfa28625ae0cce3` |
| Phases of Play existente | 131.104 | `a1682a736a9cf1c311cb799f0a949f7e023dca4ebaa9dd294b138e8929271274` |
| Body Pose sample, solo conservación | 1.926.895 | `eb10f537c5c3b3c80018d5670f16cb788b14a3529d0be0b36a077bd1b41aeb4a` |

Eventos, tracking y sample tienen recibo de descarga. Metadata y fases antiguas
usan una referencia de validación del catálogo, sin inventar fechas históricas.
Git blob del nuevo CSV: `09f226d38a3d9955d38ec32529a24c30c7958d22`.
La huella SHA-256 de contenido, Git blob SHA-1 y LFS OID se mantienen diferenciados.
Todos los originales y derivados permanecen fuera del repositorio.

Se revisaron los PDF oficiales (eventos: 89 páginas; fases: 8), tablas renderizadas,
README y tutoriales fijados de asociación de eventos y de tracking por fase.
Los notebooks no se ejecutaron. Esquemas, fuentes, hashes documentales y diferencias
están en [contratos](docs/contextual-data-contracts.md); los PDF externos son
mutables y no se presentan como parte del commit de datos.

## Calidad de eventos y fases

Eventos: **5.222 filas, 322 columnas**, lectura completa, 0 malformadas,
0 identificadores requeridos ausentes y 0 event_id duplicados dentro del partido.
No se observaron IDs de actor/equipo desconocidos ni intervalos invertidos.
Los 5.222 tienen referencias de inicio y fin; XY del evento disponibles en
5.222 inicios y 5.220 finales.

| Tipo | Eventos |
|---|---:|
| player_possession | 1.054 |
| passing_option | 2.734 |
| off_ball_run | 498 |
| on_ball_engagement | 936 |

Hay 2.627 eventos en periodo 1 y 2.595 en periodo 2. Distribuciones por subtipo,
equipo y jugador y 1.288 filas de cobertura por campo/tipo están exportadas.
EPV/presión se evalúan exclusivamente en PP. La ausencia fuera de PP es estructural;
los nulos dentro de PP no se convierten automáticamente en defectos. Semánticas
no documentadas de las demás columnas quedan NOT_EVALUATED.

Fases: **483 filas, 44 columnas**, 252 en periodo 1 y 231 en periodo 2;
0 malformadas, 0 intervalos inválidos y 0 superposiciones observadas.
Las ocho parejas ofensiva/defensiva son compatibles con el contrato. Recuento:
create 160, chaotic 96, finish 95, build_up 66, direct 42, set_play 13,
quick_break 9 y transition 2. Estado del motor de fases: PASS.

Hay 48 eventos con `disruption` en ambas etiquetas de fase: son **48 eventos,
no 96**. El significado de interrupción está documentado, pero el ID 14 no está
en la tabla normativa revisada; validación del código NOT_EVALUATED. No se alteró
la etiqueta ni se creó una fase ficticia.

## Investigación explícita de los ocho hallazgos

1. **Igualdad de ausencias:** sobre 61.301 frames únicos, los 13.359 sin objetos
   jugador y los 13.359 sin XY del balón son exactamente el mismo conjunto.
   Intersección 13.359; diferencias simétricas 0. Es igualdad observada, no causalidad.
2. **Vacíos respecto a fases:** 639 pertenecen a una fase única y 12.720 no tienen
   fase. Estos últimos incluyen 19 frames sin periodo. Globalmente, 35.642 frames
   tienen fase única, 25.659 ninguna y 0 asociación ambigua. Periodo 1: 18.056 con
   fase / 12.175 sin fase; periodo 2: 17.586 / 13.465. Los huecos no prueban pérdida.
3. **Detección/extrapolación por fase:** tabla siguiente, observaciones de ambos
   equipos; el CSV por fase también separa los equipos y roles. No se duplica una
   observación por las dos perspectivas de la misma fase.
4. **EPV con tracking utilizable:** 1.041 / 1.045 = **99,6172 %**.
5. **Presión con tracking utilizable:** 945 / 945 = **100 %**.
6. **EPV o presión con fase inequívoca:** 1.043 / 1.046 = **99,7132 %**.
   De ellos, 1.039 cumplen simultáneamente tracking utilizable y fase única.
7. **Transiciones defensivas oficiales:** **2** fases `defending_transition`,
   sin sumar las 9 `defending_quick_break`.
8. **Escenarios para futura investigación:** ambas tienen cobertura operativa
   del 100 %; pasan 2/2 para umbrales 50 %, 75 %, 90 %, 95 % y 100 %. Distribución
   [1, 1], mínimo/mediana/máximo 1. Esto **no declara suficiencia científica**.

| Fase defensiva emparejada | Frames | Frames vacíos | Observaciones detectadas | Extrapoladas |
|---|---:|---:|---:|---:|
| medium_block | 13.351 | 225 | 171.708 | 117.064 |
| defending_direct | 1.360 | 38 | 18.442 | 10.642 |
| chaotic | 3.290 | 51 | 47.605 | 23.653 |
| defending_transition | 265 | 0 | 3.363 | 2.467 |
| low_block | 9.951 | 0 | 157.821 | 61.101 |
| defending_set_play | 802 | 154 | 10.163 | 4.093 |
| high_block | 5.651 | 171 | 59.308 | 61.252 |
| defending_quick_break | 972 | 0 | 13.777 | 7.607 |

Las dos transiciones son del periodo 1, con Brisbane Roar como equipo defensor
(inferido como el otro equipo de metadatos). Índices originales 4 y 50:

| Índice | Intervalo de frames [inicio,fin) | Duración | Frames utilizables / esperados | Detección / observaciones, ambos equipos |
|---|---|---:|---:|---:|
| 4 | [281,435) | 15,4 s | 154 / 154 | 1.957 / 3.388 = 57,76 % |
| 50 | [5438,5549) | 11,1 s | 111 / 111 | 1.406 / 2.442 = 57,58 % |

Cada frame de estas dos fases tiene 22 observaciones; esa cifra es un resultado
del archivo, no un supuesto universal del motor. La extrapolación sigue siendo
aproximadamente 42 % de sus observaciones. Disponibilidad no demuestra precisión.

Definiciones: EPV = algún campo finito de los 12; presión = pareja etiqueta/ID
válida de overall_pressure_start/end. Tracking utilizable = actor XY + balón XY
en un único frame asociado al **inicio** del evento; no cobertura de todo su
intervalo. Tolerancia 0 s, bins 5 s y frecuencia nominal 10 Hz. Los denominadores,
supuestos y límites se conservan en todos los formatos de exportación.

## Sincronización y problemas abiertos

Los 5.222 eventos tienen coincidencia exacta por identidad de frame inicial,
sin aproximaciones ni ambigüedades. 5.217 tienen actor/ball XY utilizables;
5.210 tienen fase única y 12 carecen de fase en ese punto. Las asociaciones de
ambos extremos se conservan en 10.444 filas; nunca se cruza entre periodos.

**332 inicios on_ball_engagement tienen reloj distinto al del frame indicado**:
delta entre 0 y 4 s, media global de los 5.222 inicios 0,08213 s y mediana 0.
Todos los finales tienen delta 0. La identidad por frame se conserva, se añade
WARNING y esos 332 puntos iniciales se excluyen del cálculo de distancia espacial.
No se sustituyen silenciosamente por `frame_physical_start`.

Comparaciones espaciales admitidas, bajo la transformación documentada:

| Extremo / detección | Comparaciones | Mediana | Máximo |
|---|---:|---:|---:|
| Inicio / detectado | 4.112 | 0,2198 m | 111,8519 m |
| Inicio / extrapolado | 773 | 0,4860 m | 107,8946 m |
| Fin / detectado | 4.586 | 0,2377 m | 120,4077 m |
| Fin / extrapolado | 634 | 0,4676 m | 114,4558 m |

Los valores grandes se concentran en engagements bajo la regla literal de
orientación del equipo en posesión. **La interpretación OBE no queda resuelta**;
los registros llevan `UNRESOLVED_OBE_INTERPRETATION`. Estas cifras no son errores
de tracking validados ni justifican invertir ejes para mejorar el ajuste. Hay
desglose adicional por tipo y detección en el JSON. Se conservan coordenadas
originales; no se corrigen datos ni se compara espacialmente el CSV de fases.

La posesión de tracking y la de la fase difieren en 5.080 / 34.272 frames con
ambas referencias comparables. Se informa como discrepancia observada entre
productos, sin equiparar sus definiciones ni corregirlas. En la primera transición
son 50 / 154 frames; en la segunda, 0 / 111.

Estado agregado **WARNING**: integridad y conteos completos, con discrepancias
temporales y semánticas no evaluadas. No es un certificado de validez táctica o
elegibilidad. `config/eligibility.json` continúa con `matches: {}`: **Unverified**.

## Exportaciones y rendimiento

Última ejecución revisada, respecto a `<cache>/derived/contextual-quality/`:

`582577db82e3fd742cb64bc46b1e54c43eaca9cb9f0e7ed404f2c290faa57c6a/0c80b2abe87f4fecac895e2ed8f4712d/`

| Archivo | Filas de datos / contenido |
|---|---:|
| dynamic-events-quality-summary.json | Resumen, distribuciones, esquema y cobertura |
| dynamic-events-by-type.csv | 4 |
| dynamic-events-field-coverage.csv | 1.288 |
| phases-quality-summary.json | Resumen y cobertura de los 44 campos |
| phases-quality-by-type.csv | 16: ocho categorías por rol |
| contextual-sync-summary.json | Resumen, cohortes, diferencias y escenarios |
| contextual-sync-by-period.csv | 3 |
| contextual-sync-by-team-period.csv | 6 |
| contextual-sync-by-phase.csv | 483 |
| contextual-sync-issues.csv | 3 reglas agregadas |
| contextual-timeline.csv | 1.227 bins |
| contextual-event-associations.csv | 10.444 extremos |
| contextual-transition-scenarios.csv | 5 |

Se incluyen además `manifest.json` y `execution-metrics.json`. Los 13 resultados
tienen hashes verificados. Tamaño conjunto: **40.475.663 bytes (38,60 MiB)**,
sin incluir los dos archivos auxiliares. Repetir metadatos de procedencia y
unidades en cada fila CSV aumenta este tamaño a cambio de portabilidad de tablas.

Medición final dentro de AppTest: **18,83 s** de procesamiento, **1,12 s** de
exportación, **27,11 s** para toda la comprobación con filtros. Pico de proceso
al terminar procesamiento: 220.246.016 bytes (**210,04 MiB**); tras exportación:
343.003.136 bytes (**327,11 MiB**). Son máximos de vida del proceso Windows e
incluyen Streamlit; no son memoria incremental atribuible solo al analizador.
El tracking se leyó incrementalmente, sin cargar sus 61.301 frames completos
en memoria. No hubo producto cartesiano ni copia del original XY.

## Límites y cierre

Los motores y la interfaz cubren el alcance F1.3, con estas limitaciones explícitas:
orientación OBE pendiente de aclaración, discrepancias frame/reloj sin corrección,
validación normativa incompleta de `disruption` y semántica no asumida para campos
no documentados. No se demuestra cobertura durante todo un evento, exactitud de
coordenadas, causa de los vacíos ni un umbral de suficiencia científica.

El arranque, catálogo, datos reales y filtros se comprobaron; la renderización
visual manual F1.3 no se afirma. Se conserva la portabilidad del código y el lock
universal, con evidencia de ejecución limitada a Windows. Datos/cachés/temporales,
secretos y rutas personales quedan fuera de los archivos de aplicación y del diff.

No se implementaron métricas tácticas, EPV nuevo, modelos de presión o predicción,
suavizado, correcciones, animación ni F1.4. Se detiene el trabajo al concluir F1.3.
