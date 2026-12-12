# UAT-001 — Referencia manual para preparar V03

Esta guía no modifica el libro V02 ni declara nuevas aceptaciones humanas. Base probada:
`bd7b06a797a78bf226c8c06553f781f107c51f6f`, match 1925299, Streamlit 1.67.0.
Conservar el orden V02: T01–T13, T21, T14–T20, restantes. Las restauraciones indicadas
son obligatorias cuando una prueba cambia el contexto; no deben darse por supuestas.

Cada pulsación que cambia de vista se evalúa **después de terminar el rerun**. Esperar
el encabezado/contexto nuevo antes de pulsar el siguiente control. Cambiar un selector
no equivale a pulsar el botón que publica/carga su elección. Los paneles del sidebar
pueden estar ocultos: usar Expand sidebar. En Workbench, Workspace y Defensive view
están en ese sidebar.

No pulsar Prepare local pose cache, Analyze, Calculate, Detect breakdown candidates,
Refresh online catalog, exportaciones ni confirmaciones de extensión. Esta revalidación
reutiliza exclusivamente entradas e índices existentes; si faltan, registrar el bloqueo.

## R0 — Restaurar y abrir el episodio histórico

1. En Select match elegir `2024-12-21 · Brisbane FC vs Perth Glory [1925299]`.
2. Abrir sidebar → **SB.3 · Resource settings**; elegir Resource profile = **Eco**.
3. Elegir Episode catalog pin = **Catalog 06 · Official phases · #84b3ca20f03d/b6f0bd038468**.
4. Elegir Workspace = **F2 · Match Replay, Body Pose & Tactical Explorer**.
5. Elegir Explorer view = **F2.3 · Tactical Episode Explorer — F2.3**.
6. Pulsar **Open catalog for Defensive Shape**. Si ya está abierto, conservarlo.
7. Si hay filtros previos, usar **Reset filters**. Elegir Quick filter = **Defensive transitions (2)**,
   Sort episodes = **Chronology**, Rows per page = **25**, Catalog page = **1**.
8. Elegir Select episode = **Phase 4 · P1 · 00:27.1 · defending_transition**.
9. En **F2.3.3 · Episode Summary**, elegir Seconds before = **2**, Seconds after = **3**.
10. Confirmar los límites originales XY `[281,435)`, reloj `00:27.1–00:42.5`, duración 15.4 s.
11. Para reproducir T09, pulsar **Open in Match Replay** y esperar el mensaje
    `Shared episode · period 1 · phase 4 · XY frames [281, 435) · 00:27.1–00:42.5 · before/after 2/3 s`.
12. Para entrar directamente en otra rama, usar su botón del resumen: **Open Defensive
    Episode Intelligence** (R1) o **Open Tactical Workbench** (R2). Esperar fase 4/2–3.

El paso8 por sí solo **no publica** la selección compartida. No sustituir el paso11/12
por navegación directa a F3.5A/F3.5B en una sesión nueva. Si ya existe un contexto viejo,
comparar encabezado, fase y márgenes antes de continuar. No usar Open selected moment
de F2.M como restauración equivalente: sus márgenes propios son5/5 por defecto.

Contrato de referencia: episodio `1925299:p1:phase4:row5`, periodo1, dominio `xy`,
start281/end435 exclusivo; start_timestamp `00:27.1`, end_timestamp `00:42.5`, before2/after3.
Ventana con márgenes `[25.1,45.5)` s. Pin completo:

`84b3ca20f03d1c2247512ad0d26c31e104a9a2699408bde245c184be3b13d2c0:b6f0bd038468a1716e52a641ff1d7cdd35c43be33e7fb883d044a456856a0f18`

## R1 — Cargar la familia histórica desde F3.5A

1. Desde R0, pulsar **Open Defensive Episode Intelligence**.
2. Comprobar Workspace **F3 · Defensive Intelligence**, Defensive view **F3.5A · Defensive Episode Intelligence**.
3. Pulsar **Open existing episode evidence**.
4. Elegir Episode analyzed team = **Brisbane Roar FC** y XY population context = **outfield**.
5. Pulsar **List saved episode results**.
6. Expandir **F3.5A.7 · Choose executed configurations**.
7. Seleccionar los cuatro prefijos de la tabla siguiente, uno en cada control. El prefijo
   de 12 caracteres identifica el rótulo; comprobar la identidad completa en el JSON/tabla.
8. Pulsar **Load selected episode results**.
9. Verificar las cuatro dimensiones como **Compatible result available**. Si alguna no
   coincide, registrar el motivo; no sustituir automáticamente por el primer resultado.

| Control F3.5A | Prefijo visible | Identidad completa |
|---|---|---|
| Shape executed result | `2cb038be6be5` | `2cb038be6be552d3171ca03f8f35a19a4107c5e3b227e4ed30e0862d120dbf74` |
| Breakdown executed result | `e98a877b01ae` | `e98a877b01aecf4199ca197e7c8d94aa2e4ea88af0adf431d45b4ad2aca33a4f` |
| Recovery executed result | `f44726194d69` | `f44726194d69de625490c020a1177dab6afa9a543c3925c7cb64edc67cf63097` |
| Readiness executed result | `aaf8d81d94c1` | `aaf8d81d94c1ba7493d91be2edb018f03654a3357e723a9065dc55bfac36691b` |

Shape se muestra como
`2cb038be6be5 · Compatible result available · {"team_mode":"Phase defending team","team_id":null}`.
Readiness: `aaf8d81d94c1 · Compatible result available · official_phase_start xy 281 · 2.0/3.0 s · full`.
Breakdown/Recovery añaden su configuración abreviada; la selección siempre se hace por
el prefijo de identidad correcto. El estado Compatible del listado es preliminar:
comprobar también el resultado de Load.

## R2 — Abrir Workbench con datos y resultados existentes

1. Desde el resumen R0 pulsar **Open Tactical Workbench**; desde una ficha R1 también
   existe el botón **Open Tactical Workbench**. El origen del regreso será distinto.
2. Esperar **F3.5B · Tactical Workbench**, match 1925299, phase4, margins 2/3.
3. Expandir sidebar → **SB.4 · Sources and executed results**.
4. Elegir Workbench Body Pose source = **full** y pulsar **Open existing Pose window**.
5. Elegir Metric population = **outfield**; pulsar **List existing Workbench results**.
6. En **Shape Workbench result**, **Breakdown Workbench result**, **Recovery Workbench result**
   y **Readiness Workbench result** seleccionar los mismos cuatro prefijos de R1.
7. Pulsar **Load chosen Workbench evidence**.
8. En el cuerpo principal elegir Key moment = **[Derived] Representative peak · 28.6 s · xy 296**.
9. Pulsar **Go to selected key moment**. Confirmar Requested28.600 s, XY 296 y POSE740,
   ambas fuentes con **Verified exact association**.
10. Comprobar en SB.4 **Displayed candidate = dbc-4aa6770cf81071d0**. Las opciones
    disponibles son None, A y B; no confundir este control con el selector de fase.

En las perspectivas Tactical/Orientation el paso es XY (0.1 s); en Regional/Individual
el paso es Pose (0.04 s). Para comprobar Pose 741 a 28.640 s cambiar primero a Individual
Analysis. A28.700 s existe XY 297 y no Pose exacto: ambos casos son esperados.

## Inventario concreto de candidatos

| Control | Ubicación | Opciones verificadas en esta familia |
|---|---|---|
| Select breakdown candidate | F3.2, debajo del formulario, tras Candidate sort | A; B |
| Displayed recovery candidate | F3.3, después del formulario y antes de Recovery panel | A; B |
| Fingerprint candidate | F3.5A → Episode intelligence view = F3.5A.4 · Recovery | A; B |
| Displayed candidate | F3.5B → sidebar SB.4 · Sources and executed results | None; A; B |
| Episode candidate context | F3.5A.7 tras cargar Breakdown; contextual, no sustituye la huella | None; A; B |

A=`dbc-4aa6770cf81071d0`; B=`dbc-a27234ef0646f746`.
Orden observado A antes de B; las propuestas de etiquetas no deben cambiarlo.

| Candidato | Inicio XY/reloj | Confirmación | Pico representativo | Última observación verdadera | Primer final evaluado |
|---|---|---|---|---|---|
| A |281 /27.1 s|286 /27.6 s|296 /28.6 s|299 /28.9 s|300 /29.0 s|
| B |395 /38.5 s|400 /39.0 s|417 /40.7 s|420 /41.0 s|421 /41.1 s|

Las cuatro anclas con botones se ejercieron para ambos candidatos. Las últimas
observaciones verdaderas/duraciones soportadas1.8 s y 2.5 s proceden del análisis histórico,
no son una redefinición de sus límites. A conserva inicio incierto.

## Cobertura de la repetición actual

| Casos | Alcance realmente comprobado |
|---|---|
| T01–T05 | Selección, Eco, navegación de calidad y carga sample. Inspección API de controles/valores; no se repitió cada apertura visual de expander ni se ejecutaron análisis. |
| T06–T08 | Pin06, catálogo, fase 4 y 2/3 mediante controles normales. No inicialización oculta. |
| T09–T10 | +1/−1, Play/Pause, cuatro capas y restauración. Sin medición de FPS del navegador. |
| T11–T13 | Vistas colectiva/individual/motion, transporte y joints. Rotación/zoom real verificados en F2.2; no se preparó caché. |
| T21, T14–T20 | Carga de cuatro históricos, geometría/frame 281, candidatos/anclas, Recovery y Readiness FIX-001. |
| T22–T29 | Vistas y controles API; selección gráfica por recuadro en navegador. Véanse límites particulares T26/T27/T28. |
| T30 | All tactical phases, page6 con 50 filas: Phase251 · P1 · 50:22.9 · medium_block; avisos Incomplete XY phase coverage, Partial pose source coverage y Pose frames without joints. No se abrió Pose fuera del intervalo de referencia. Reset filters y fase 4 restaurados. |
| T31–T35 | Informe sample, incompatibilidad fase 50/restauración, regresos, perfiles y liberación/reapertura. |
| T36 | No se exportó: el caso era opcional y UAT-001 no requiere crear nuevas exportaciones analíticas. Se mantiene PASS humano. |
| T37 | NAV.4 muestra Future increment — not implemented in F3.4.; no se inicia F4.2. |

La evidencia API confirma controles y contenido renderizado; no equivale por sí sola
a comprobar pintura, gestos o apertura manual de expanders. Una acción propuesta para
V03 que no se ejerció se señala como pendiente. Las dos capturas de esqueleto y la de
región son observaciones reales, no ilustraciones generadas.

## Fichas individuales para V03

<!-- UAT-001 generated cases -->

### T12

**V02:** FAIL. **Comprobación actual:** Ausencia reproducida con joints nulos; esqueleto válido verificado visualmente.

**Navegación principal:** F2 · Match Replay, Body Pose & Tactical Explorer

**Secundaria:** F2.2 · Body Pose Explorer — F2.2

**Sección / sidebar:** F2.2.1 · Player skeleton (3D); F2.2.4 · Pose display and quality; Original pose frame, debajo del transporte.

**Prerrequisitos:** R0 completada con handoff; fuente full ya preparada. No pulsar Prepare local pose cache.

1. Abrir F2.2; elegir Body Pose source = full.
2. Pulsar Open prepared Body Pose y esperar Shared episode con fase 4 y márgenes 2/3.
3. En Pose view elegir F2.2.1 · Player skeleton (3D).
4. Dejar Pose teams y Pose players vacíos; en F2.2.4 mantener Joint markers y Skeleton segments activados, Centre 3D view activado y 3D camera = Oblique.
5. Escribir 740 en Original pose frame y pulsar Go to pose frame. Esperar Pose period 1 · frame 740 · 00:00:28.60.
6. Elegir Individual player = Walid Shour · #8 · 287934; esperar Player 287934 ... 29/29 available joints.
7. Arrastrar el gráfico para rotar y usar la rueda sobre él para ampliar.
8. Elegir M. Freke · #1 · 50999 en el mismo frame; comprobar 0/29 y el mensaje de ausencia, sin esqueleto inventado.

**Controles y opciones comprobados:** Pose view: F2.2.1 · Player skeleton (3D); Body Pose source: full; Individual player: Walid Shour · #8 · 287934 / M. Freke · #1 · 50999 / T. Mrčela · #29 · 560989; Original pose frame: 740; Go to pose frame; 3D camera: Oblique; Joint markers, Skeleton segments y Centre 3D view: True (estados observados).

**Resultado esperado:** Walid: esqueleto visible 29/29; Freke: extrapolated, 0/29, joints container null. XY 296 y Pose 740 son identificadores distintos.

**Resultado inesperado:** Gráfico vacío para Walid con 29/29, filtros vacíos y marcadores/segmentos activos; trasladar joints de otro frame.

**Restauración:** Volver a Walid, pausar y conservar fase 4, 2/3. R0 si desaparece el aviso Shared episode.

**Dependencias:** T08–T11; R0.

**Límite de lo verificado:** V02 no anotó frame ni filtros exactos y menciona Prepare local pose cache, acción excluida de esta investigación. No se atribuye su FAIL con certeza a Pose 666.

**Evidencia:** API 031–039; browser pose740-walid.jpg, pose740-rotated.jpg, pose740-freke-missing.jpg.


### T17

**V02:** FAIL. **Comprobación actual:** Control y anclas ejercidos para ambos candidatos.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.2 · Defensive Breakdown

**Sección / sidebar:** Select breakdown candidate, debajo de Candidate sort y antes de Breakdown panel; F3.2.1 · Timeline and space.

**Prerrequisitos:** R1 cargada con Breakdown e98a877b01ae…; no pulsar Detect breakdown candidates.

1. Desde F3.5A pulsar Open Defensive Breakdown.
2. Desplazarse por debajo del formulario de parámetros, sin enviarlo.
3. Dejar Candidate indicator filter = All, Candidate end filter = All y Candidate sort = Start time.
4. Elegir Select breakdown candidate = dbc-4aa6770cf81071d0.
5. Elegir Breakdown panel = F3.2.1 · Timeline and space.
6. Pulsar por separado Candidate start, Confirmation, Representative peak y Evaluated end; leer el XY del frame actual después de cada pulsación.
7. Repetir con dbc-a27234ef0646f746.

**Controles y opciones comprobados:** Select breakdown candidate: dbc-4aa6770cf81071d0, dbc-a27234ef0646f746; Candidate indicator filter=All; Candidate end filter=All; Candidate sort=Start time; Breakdown panel=F3.2.1 · Timeline and space; Candidate start / Confirmation / Representative peak / Evaluated end.

**Resultado esperado:** A: XY 281/286/296/300, 27.1/27.6/28.6/29.0 s; B: 395/400/417/421, 38.5/39.0/40.7/41.1 s. A conserva inicio incierto.

**Resultado inesperado:** Confundir un candidato con una fase oficial, o pulsar Detect para poder ver resultados ya guardados.

**Restauración:** Seleccionar A y pulsar Back to Defensive Episode Intelligence.

**Dependencias:** T21/R1; T16.

**Límite de lo verificado:** La dificultad humana es verificable como problema de localización; no hay un registro de sus clics para confirmar qué prerrequisito faltaba.

**Evidencia:** API 064–077; dos opciones exactas y ocho anclas.


### T18

**V02:** Bloqueada. **Comprobación actual:** Ejercido con candidato A, sin análisis nuevo.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.3 · Defensive Recovery

**Sección / sidebar:** Displayed recovery candidate, antes de Recovery panel; F3.3.1 · Timeline and space / F3.3.2 · Metrics and quality.

**Prerrequisitos:** R1 con Recovery f44726194d69… y su padre e98a877b01ae….

1. Desde F3.5A pulsar Open Defensive Recovery.
2. Elegir Displayed recovery candidate = dbc-4aa6770cf81071d0.
3. Elegir Recovery panel = F3.3.1 · Timeline and space.
4. Pulsar First return; leer XY 323 · 00:00:31.30.
5. Elegir F3.3.2 · Metrics and quality; revisar summary y window.

**Controles y opciones comprobados:** Displayed recovery candidate: dbc-4aa6770cf81071d0; Recovery panel: F3.3.1 · Timeline and space / F3.3.2 · Metrics and quality; First return.

**Resultado esperado:** RETURN_OBSERVED_NOT_CONFIRMED; primer retorno 31.3 s, 2.7 s después del pico, estabilidad 0.1 s, confirmation_us null.

**Resultado inesperado:** Tratar First return como confirmación conjunta o éxito táctico.

**Restauración:** Back to Defensive Episode Intelligence; no editar ni enviar Analyze defensive recovery.

**Dependencias:** T21/R1; T17 para identificar A.

**Límite de lo verificado:** No hay nota humana adicional en V02; no se puede adjudicar el motivo original más allá de la dependencia.

**Evidencia:** API 077–079; summary y tabla de estados conservados.


### T19

**V02:** Bloqueada. **Comprobación actual:** Censura reproducida con candidato B.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.3 · Defensive Recovery

**Sección / sidebar:** Displayed recovery candidate; F3.3.2 · Metrics and quality.

**Prerrequisitos:** R1; misma configuración histórica de T18.

1. Desde F3.5A abrir Defensive Recovery.
2. Elegir Displayed recovery candidate = dbc-a27234ef0646f746.
3. Elegir Recovery panel = F3.3.2 · Metrics and quality.
4. Leer CENSORED_BY_SELECTION_LIMIT y el aviso del intervalo 45.500–45.700 s.
5. Inspeccionar window: 4.8 s disponibles de 5 s; no confirmar extensión.

**Controles y opciones comprobados:** Displayed recovery candidate: dbc-a27234ef0646f746; Recovery panel: F3.3.2 · Metrics and quality.

**Resultado esperado:** Censurado por límite de selección, sin ausencia definitiva de recuperación.

**Resultado inesperado:** Buscar datos fuera de la selección o clasificar la censura como fracaso defensivo.

**Restauración:** Volver a A o Back to Defensive Episode Intelligence; conservar 2/3.

**Dependencias:** T21/R1; T18.

**Límite de lo verificado:** V02 no contiene una nota propia para T19.

**Evidencia:** API 080; mensaje exacto y window histórico.


### T20

**V02:** Bloqueada. **Comprobación actual:** FIX-001 confirmado vigente; handoff ejercido sin AttributeError.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.4 · Defensive Readiness

**Sección / sidebar:** Resultado histórico transferido; Readiness player; F3.4.2 · Individual Body Pose.

**Prerrequisitos:** R1 con Readiness aaf8d81d94c1…; fuente full existente.

1. Desde F3.5A, tras Load selected episode results, pulsar Open Defensive Readiness.
2. Comprobar Showing the verified executed result selected in Defensive Episode Intelligence.
3. Elegir Readiness player = Walid Shour · 287934.
4. Elegir Readiness view = F3.4.2 · Individual Body Pose.
5. Regresar con Back to Defensive Episode Intelligence.

**Controles y opciones comprobados:** Open Defensive Readiness; Readiness player: Walid Shour · 287934; Readiness view: F3.4.1 · Orientation map / F3.4.2 · Individual Body Pose; Back to Defensive Episode Intelligence.

**Resultado esperado:** Sin error dict/period; mantiene fase 4 y 2/3. Ancla Official phase start con NO_EXACT_POSE_OBSERVATION no es un fallo de handoff.

**Resultado inesperado:** AttributeError o inicio de un nuevo análisis.

**Restauración:** Back to Defensive Episode Intelligence; no Edit readiness analysis controls ni ejecutar análisis.

**Dependencias:** T21/R1; FIX-001.

**Límite de lo verificado:** Verificación actual no altera el BLOCKED humano anterior. Los seis paneles tienen evidencia previa FIX-001; aquí se ejercieron orientación e individual.

**Evidencia:** API 082–085, 221–222; results-FIX-001.md; Regression FIX-001 853 PASS.


### T21

**V02:** FAIL. **Comprobación actual:** Ausencia no reproducida con configuración prescrita; resultado listado y cargado.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.5A · Defensive Episode Intelligence

**Sección / sidebar:** F3.5A.7 · Choose executed configurations; Shape executed result.

**Prerrequisitos:** R0 con handoff explícito, pin completo #84b3ca20f03d/b6f0bd038468, fase 4 P1 XY [281,435), 2/3.

1. Completar R0 y usar Open Defensive Episode Intelligence desde el resumen de fase 4.
2. Pulsar Open existing episode evidence.
3. Elegir Episode analyzed team = Brisbane Roar FC y XY population context = outfield antes de listar resultados.
4. Pulsar List saved episode results.
5. Expandir F3.5A.7 · Choose executed configurations.
6. Elegir Shape executed result = 2cb038be6be5 · Compatible result available · {"team_mode":"Phase defending team","team_id":null}.
7. Seleccionar las otras tres identidades de R1 y pulsar Load selected episode results.
8. Comprobar tabla de dimensiones: identidad completa y Compatible result available.

**Controles y opciones comprobados:** Open existing episode evidence; Episode analyzed team: Brisbane Roar FC / Perth Glory Football Club; XY population context: outfield / full_team / detected_outfield / detected_full_team; List saved episode results; Shape executed result: 2cb038be6be5 · Compatible result available · {"team_mode":"Phase defending team","team_id":null}; Load selected episode results.

**Resultado esperado:** Shape existe y aparece con prefijo 2cb038be6be5; selección original y fuentes verificadas; carga para equipo 1802.

**Resultado inesperado:** Buscar la cadena completa como si toda ella fuera visible en el rótulo; usar fase 50 o una revisión distinta y esperar compatibilidad.

**Restauración:** Si no aparece, registrar el contexto y tabla de rechazados; aplicar R0 y volver a listar. No regenerar.

**Dependencias:** T06–T09/R0.

**Límite de lo verificado:** No existe snapshot de la sesión humana. La comprobación de equipo en listing es preliminar: el modo Phase defending team no lleva team_id en configuración; la carga valida analyzed_team=1802.

**Evidencia:** API 040–054, 044–049 (equipo/población), 172 (rechazo fase 50), 176 (restauración); shape-identity.json.


### T22

**V02:** Bloqueada. **Comprobación actual:** Seis vistas y cuatro modos Fingerprint ejercidos para ambos candidatos.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.5A · Defensive Episode Intelligence

**Sección / sidebar:** Episode intelligence view; F3.5A.4 · Recovery; Fingerprint candidate y Fingerprint view.

**Prerrequisitos:** R1 completa.

1. Elegir sucesivamente Episode intelligence view = F3.5A.1 · Overview, F3.5A.2 · Shape y F3.5A.3 · Breakdown.
2. Elegir F3.5A.4 · Recovery.
3. Elegir Fingerprint candidate = dbc-4aa6770cf81071d0.
4. Elegir cada opción de Fingerprint view: F3.5A.4.1 · Recovery Magnitude, F3.5A.4.2 · Recovery Timing, F3.5A.4.3 · Stability y F3.5A.4.4 · Observation Quality.
5. Repetir los cuatro modos con dbc-a27234ef0646f746.
6. Elegir F3.5A.5 · Readiness y F3.5A.6 · Observation Quality & Provenance.

**Controles y opciones comprobados:** Episode intelligence view: F3.5A.1 · Overview / F3.5A.2 · Shape / F3.5A.3 · Breakdown / F3.5A.4 · Recovery / F3.5A.5 · Readiness / F3.5A.6 · Observation Quality & Provenance; Fingerprint candidate: A y B; Fingerprint view: F3.5A.4.1 · Recovery Magnitude / F3.5A.4.2 · Recovery Timing / F3.5A.4.3 · Stability / F3.5A.4.4 · Observation Quality.

**Resultado esperado:** Vistas del mismo conjunto ejecutado; censura/ausencias explícitas y sin cálculo automático.

**Resultado inesperado:** Una cifra global de eficacia o reconstrucción de observaciones ausentes.

**Restauración:** Overview o Recovery; conservar los cuatro resultados y la selección.

**Dependencias:** T21/R1; T18–T19 para interpretar la huella.

**Límite de lo verificado:** La rotación/selección de todos los gráficos de estas vistas no fue parte de esta prueba de modos.

**Evidencia:** API 086–102.


### T23

**V02:** Bloqueada. **Comprobación actual:** Apertura y carga ejercidas; bloqueo inicial no reproducido en ruta completa.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.5B · Tactical Workbench

**Sección / sidebar:** F2.3.3 · Episode Summary → Open Tactical Workbench; sidebar SB.4 · Sources and executed results; F3.5B.1 · Tactical View.

**Prerrequisitos:** R2 completa: fase 4 P1, márgenes 2/3, Pose full existente y cuatro resultados históricos compatibles.

1. Completar R0; pulsar Open Tactical Workbench desde el resumen del episodio y esperar fase 4, márgenes 2/3.
2. Expandir el sidebar si está oculto.
3. Expandir SB.4 · Sources and executed results.
4. Elegir Workbench Body Pose source = full y pulsar Open existing Pose window.
5. Elegir Metric population = outfield y pulsar List existing Workbench results.
6. Elegir Shape Workbench result 2cb038be6be5…, Breakdown e98a877b01ae…, Recovery f44726194d69… y Readiness aaf8d81d94c1….
7. Pulsar Load chosen Workbench evidence.
8. Elegir Key moment = [Derived] Representative peak · 28.6 s · xy 296 y pulsar Go to selected key moment.
9. Elegir Perspective = F3.5B.1 · Tactical View.

**Controles y opciones comprobados:** Open Tactical Workbench; Workbench Body Pose source=full; Open existing Pose window; Metric population=outfield; List existing Workbench results; cuatro selectores Workbench result con prefijos R1; Load chosen Workbench evidence; Key moment=[Derived] Representative peak · 28.6 s · xy 296; Go to selected key moment; Perspective=F3.5B.1 · Tactical View.

**Resultado esperado:** Fase 4, 2/3; Requested 28.600 s; XY 296 y Pose 740, Verified exact association. Candidate A.

**Resultado inesperado:** Select an episode… después de un handoff completado; iniciar cálculos para disponer de datos históricos.

**Restauración:** Pausar, restaurar Key moment = [Derived] Representative peak · 28.6 s · xy 296 y pulsar Go to selected key moment. R0/R2 si falta contexto.

**Dependencias:** T08–T09, T21/R1 y T23/R2.

**Límite de lo verificado:** La ruta original completa conservó la selección. V02 no registra la transición humana que habría producido la ausencia; no se atribuye a una pérdida automática.

**Evidencia:** API 103–114 y 184; fresh local-selection-probe 001–013; ruta principal 001–103.


### T24

**V02:** Bloqueada. **Comprobación actual:** Orientation View ejercida a 28.600 s.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.5B · Tactical Workbench

**Sección / sidebar:** F3.5B.2 · Orientation View; F3.5B.6 · Player, region and visual layers.

**Prerrequisitos:** R2 completa: fase 4 P1, márgenes 2/3, Pose full existente y cuatro resultados históricos compatibles.

1. Aplicar T23 hasta 28.600 s.
2. Elegir Perspective = F3.5B.2 · Orientation View.
3. Comprobar el reloj compartido y las capas shoulder, hip, axis y front en F3.5B.6.

**Controles y opciones comprobados:** Perspective=F3.5B.2 · Orientation View; shoulder, hip, axis, front en Visual layers (estados observados).

**Resultado esperado:** Mismo momento y límites; orientación observacional conservando disponibilidad de Readiness.

**Resultado inesperado:** Interpretar orientación como mirada real, scanning o éxito defensivo.

**Restauración:** Pausar, restaurar Key moment = [Derived] Representative peak · 28.6 s · xy 296 y pulsar Go to selected key moment. R0/R2 si falta contexto.

**Dependencias:** T08–T09, T21/R1 y T23/R2.

**Límite de lo verificado:** La ruta original completa conservó la selección. V02 no registra la transición humana que habría producido la ausencia; no se atribuye a una pérdida automática.

**Evidencia:** API 114–115.


### T25

**V02:** Bloqueada. **Comprobación actual:** Regional Pose View, preset y reset ejercidos.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.5B · Tactical Workbench

**Sección / sidebar:** F3.5B.3 · Regional Pose View; F3.5B.6 · Player, region and visual layers.

**Prerrequisitos:** R2 completa: fase 4 P1, márgenes 2/3, Pose full existente y cuatro resultados históricos compatibles.

1. Aplicar R2 y el momento 28.600 s.
2. Elegir Perspective = F3.5B.3 · Regional Pose View.
3. Expandir F3.5B.6 · Player, region and visual layers.
4. Elegir Region preset = Central third.
5. Pulsar Apply region preset.
6. Activar Zoom to selected region; es una casilla.
7. Pulsar Reset zoom; observar la región conservada y el cambio de encuadre.

**Controles y opciones comprobados:** Perspective=F3.5B.3 · Regional Pose View; Region preset=Central third; Apply region preset; Zoom to selected region=True; Reset zoom.

**Resultado esperado:** Región (-17.5,-34.0,17.5,34.0) en metros originales; Metric population sigue outfield.

**Resultado inesperado:** Cambiar métricas colectivas al hacer zoom o confundir Reset zoom con borrar la región.

**Restauración:** Pausar, restaurar Key moment = [Derived] Representative peak · 28.6 s · xy 296 y pulsar Go to selected key moment. R0/R2 si falta contexto.

**Dependencias:** T08–T09, T21/R1 y T23/R2.

**Límite de lo verificado:** La ruta original completa conservó la selección. V02 no registra la transición humana que habría producido la ausencia; no se atribuye a una pérdida automática.

**Evidencia:** API 116–120.


### T26

**V02:** Bloqueada. **Comprobación actual:** Vista Individual Analysis, jugador y cámara ejercidos vía API.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.5B · Tactical Workbench

**Sección / sidebar:** F3.5B.4 · Individual Analysis; F3.5B.6 · Player, region and visual layers.

**Prerrequisitos:** R2 completa: fase 4 P1, márgenes 2/3, Pose full existente y cuatro resultados históricos compatibles.

1. Aplicar R2 en 28.600 s.
2. Elegir Perspective = F3.5B.4 · Individual Analysis.
3. Expandir F3.5B.6 y elegir Workbench player = Walid Shour · 287934.
4. Elegir Individual camera = Oblique.
5. En la revalidación humana, arrastrar la vista 3D para rotar; registrar la respuesta de cámara.

**Controles y opciones comprobados:** Perspective=F3.5B.4 · Individual Analysis; Workbench player=Walid Shour · 287934; Individual camera=Oblique. Arrastre de cámara Workbench no ejercido.

**Resultado esperado:** Pose 740 y observaciones reales de Walid; jugador y reloj permanecen seleccionados.

**Resultado inesperado:** Inventar joints o usar un jugador ausente como prueba de que el motor no renderiza.

**Restauración:** Pausar, restaurar Key moment = [Derived] Representative peak · 28.6 s · xy 296 y pulsar Go to selected key moment. R0/R2 si falta contexto.

**Dependencias:** T08–T09, T21/R1 y T23/R2.

**Límite de lo verificado:** La ruta original completa conservó la selección. V02 no registra la transición humana que habría producido la ausencia; no se atribuye a una pérdida automática. El arrastre de cámara se verificó en F2.2, no en esta vista Workbench; el paso final sigue pendiente de comprobación visual aquí.

**Evidencia:** API 121–123; referencia visual del mismo jugador/frame en pose740-walid.jpg.


### T27

**V02:** Bloqueada. **Comprobación actual:** Recuadro de jugador y región verificados en navegador; selector explícito también.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.5B · Tactical Workbench

**Sección / sidebar:** F3.5B.1 · Tactical View; F3.5B.6 · Player, region and visual layers; gráfico de cancha.

**Prerrequisitos:** R2 completa: fase 4 P1, márgenes 2/3, Pose full existente y cuatro resultados históricos compatibles.

1. Pausar y elegir Perspective = F3.5B.1 · Tactical View.
2. En F3.5B.6 elegir Pitch selection mode = Select player.
3. Cerrar F3.5B.6 y dibujar un recuadro pequeño alrededor de un solo marcador; esperar el rerun.
4. Reabrir F3.5B.6 y comprobar Workbench player; no evaluar antes de que termine el rerun.
5. Elegir explícitamente Workbench player = Walid Shour · 287934 como contraste.
6. Elegir Pitch selection mode = Select region; cerrar el panel y arrastrar un rectángulo en la cancha.
7. Esperar Active region (source metres) y comprobar el contorno.

**Controles y opciones comprobados:** Perspective=F3.5B.1 · Tactical View; Pitch selection mode=Select player / Select region; Workbench player=T. Ostler · 560987 (recuadro gráfico a 25.100 s), Walid Shour · 287934 (selector). Recuadro de región y Active region observados.

**Resultado esperado:** El recuadro selecciona un jugador y el selector lo refleja; la región conserva coordenadas originales.

**Resultado inesperado:** Atribuir una selección ambigua de varios puntos a un jugador arbitrario.

**Restauración:** Pausar, restaurar Key moment = [Derived] Representative peak · 28.6 s · xy 296 y pulsar Go to selected key moment. R0/R2 si falta contexto.

**Dependencias:** T08–T09, T21/R1 y T23/R2.

**Límite de lo verificado:** La ruta original completa conservó la selección. V02 no registra la transición humana que habría producido la ausencia; no se atribuye a una pérdida automática. La prueba gráfica se hizo a 25.100 s/XY 261 (sin Pose exacto), seleccionó T. Ostler · 560987. Repetir en 28.600 s es un paso V03, no una comprobación visual ya realizada.

**Evidencia:** Browser workbench-region.jpg y browser-final-dom.txt; recuadro T.Ostler observado; API 124–125.


### T28

**V02:** Bloqueada. **Comprobación actual:** Diferencia reproducida y ruta corregida verificada.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.5B · Tactical Workbench

**Sección / sidebar:** Perspective; Key moment; transporte Next frame / Play / Pause / Playback speed.

**Prerrequisitos:** R2 completa: fase 4 P1, márgenes 2/3, Pose full existente y cuatro resultados históricos compatibles.

1. Elegir Key moment = [Derived] Representative peak · 28.6 s · xy 296 y pulsar Go to selected key moment.
2. Elegir Perspective = F3.5B.4 · Individual Analysis antes de avanzar.
3. Pulsar Next frame una vez.
4. Comprobar Requested 28.640 s, Pose 741 y XY Unavailable observation.
5. Restaurar el momento 28.600 s.
6. Elegir Playback speed = 1.0, pulsar Play y después Pause; repetir con 4.0 y devolver 1.0.
7. Como contraste, en Tactical View, restaurar 28.600 s y pulsar Next frame: debe resultar 28.700 s / XY 297 / Pose no disponible.

**Controles y opciones comprobados:** Perspective=F3.5B.4 · Individual Analysis / F3.5B.1 · Tactical View; Key moment=[Derived] Representative peak · 28.6 s · xy 296; Go to selected key moment; Next frame; Playback speed=1.0 / 4.0; Play / Pause (ejercidos en Tactical View).

**Resultado esperado:** Individual: Pose 741 a 28.64; Tactical: XY 297 a 28.7. Ninguno se rellena por interpolación.

**Resultado inesperado:** Exigir Pose 741 tras avanzar en Tactical View, o sincronizar por igualdad de IDs.

**Restauración:** Pausar, restaurar Key moment = [Derived] Representative peak · 28.6 s · xy 296 y pulsar Go to selected key moment. R0/R2 si falta contexto.

**Dependencias:** T08–T09, T21/R1 y T23/R2.

**Límite de lo verificado:** Play/Pause 1.0 y 4.0 se ejercieron en Tactical View por API. No se midió FPS del navegador; no se certifica fluidez a partir del tiempo de respuesta del servidor.

**Evidencia:** API 126–134 y 150–154.


### T29

**V02:** Bloqueada. **Comprobación actual:** Ejemplo existente sin joints localizado; vista/diagnóstico ejercidos.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.5B · Tactical Workbench

**Sección / sidebar:** F3.5B.4 · Individual Analysis; F3.5B.6 · Player, region and visual layers; F3.5B.7 · Observation quality.

**Prerrequisitos:** R2 completa: fase 4 P1, márgenes 2/3, Pose full existente y cuatro resultados históricos compatibles.

1. Aplicar R2 y restaurar 28.600 s.
2. Elegir F3.5B.4 · Individual Analysis.
3. En F3.5B.6 elegir Workbench player = M. Freke · 50999.
4. Revisar F3.5B.7 · Observation quality y la ausencia de joints del jugador.
5. Contrastar en F2.2 con M. Freke · #1 · 50999, Original pose frame = 740 y Go to pose frame.
6. Volver a Walid Shour para el resto del guion.

**Controles y opciones comprobados:** Perspective=F3.5B.4 · Individual Analysis; Workbench player=M. Freke · 50999; F2.2 Individual player=M. Freke · #1 · 50999, Original pose frame=740; Go to pose frame. Observation quality observado en el árbol API.

**Resultado esperado:** Pose 740 existente, jugador extrapolado sin joints; no N/A porque hay un ejemplo concreto disponible.

**Resultado inesperado:** Interpretar joints ausentes como orientación cero o como recuperación geométrica.

**Restauración:** Pausar, restaurar Key moment = [Derived] Representative peak · 28.6 s · xy 296 y pulsar Go to selected key moment. R0/R2 si falta contexto.

**Dependencias:** T08–T09, T21/R1 y T23/R2.

**Límite de lo verificado:** La ruta original completa conservó la selección. V02 no registra la transición humana que habría producido la ausencia; no se atribuye a una pérdida automática.

**Evidencia:** API 135–137; browser pose740-freke-missing.jpg.


### T31

**V02:** FAIL. **Comprobación actual:** Hallazgo localizado en informe histórico y actual; exposición UI comprobada vía API.

**Navegación principal:** F1 · Data Quality Inspector

**Secundaria:** F1.4 · Body Pose Quality

**Sección / sidebar:** F1.4.1 · Body Pose provenance and validation → stage_a; F1.4.4 · Anatomical consistency and issues → tabla issues.

**Prerrequisitos:** Match 1925299; informe sample guardado. No Analyze Body Pose quality.

1. Elegir Workspace = F1 · Data Quality Inspector y Quality view = F1.4 · Body Pose Quality.
2. Elegir Body Pose source = sample.
3. Pulsar Load saved Body Pose report y comprobar Saved sample analysis, 309 frames y 143637 joint observations.
4. Expandir F1.4.1 · Body Pose provenance and validation; expandir el JSON y stage_a.
5. Leer declared_phase_index: 406 y observed_phase_indices: [397].
6. Expandir F1.4.4 · Anatomical consistency and issues; localizar sample_phase_reference_difference, WARNING, CONTEXTUAL, count 1, examples [{"declared":406,"observed":[397]}].
7. Usar F1.4.3 sólo como contraste de cobertura: index 397 tiene309 frames; index 406, cero slots dentro de la extensión.

**Controles y opciones comprobados:** Quality view=F1.4 · Body Pose Quality; Body Pose source=sample; Load saved Body Pose report. Contenido API de F1.4.1 y F1.4.4; apertura manual de expanders no ejercida.

**Resultado esperado:** SCI-008 conservado; no confundir index 397 con phase_key 398 ni index 406 con phase_key 407.

**Resultado inesperado:** Esperar que F1.4.3 contenga una lista dedicada de discrepancias; modificar nombre/intervalos originales para hacerlos coincidir.

**Restauración:** Regresar a R0/R2 si se continúa Workbench; seleccionar full en el explorador cuando corresponda.

**Dependencias:** T05.

**Límite de lo verificado:** La API incluye el contenido de expanders estáticos. Se ejerció cargar el informe; la apertura visual de esos expanders no se filmó/capturó en este incremento.

**Evidencia:** API 007 y 192; sci008-reports.json; results-F1.4.md y docs/scientific-issues.md. Informe actual 4b12a861… y original1ac15ce3….


### T32

**V02:** Bloqueada. **Comprobación actual:** Ejemplo incompatible ejercido; nota humana no corresponde a la finalidad de T32.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.5A · Defensive Episode Intelligence

**Sección / sidebar:** F2.3.3 · Episode Summary; F3.5A.7 · Choose executed configurations y tabla Incompatible historical results.

**Prerrequisitos:** R1 ya abierta; catálogo pin06. No cargar/regenerar resultados nuevos.

1. Desde F3.5A pulsar Open Tactical Episode Explorer.
2. Mantener Quick filter = Defensive transitions (2).
3. Elegir Select episode = Phase 50 · P1 · 09:02.8 · defending_transition; mantener 2/3.
4. Pulsar Open Defensive Episode Intelligence y List saved episode results.
5. En F3.5A.7 comprobar que2cb038be6be5… no es una opción de Shape executed result.
6. En tabla de rechazados buscar el ID completo y leer No authorized temporal intersection y Official episode identity differs.
7. No pulsar Load para sustituir la evidencia histórica mostrada.
8. Volver al catálogo; elegir Phase4, verificar2/3, Open Defensive Episode Intelligence y List saved episode results.

**Controles y opciones comprobados:** Select episode=Phase 50 · P1 · 09:02.8 · defending_transition / Phase 4 · P1 · 00:27.1 · defending_transition; Open Defensive Episode Intelligence; List saved episode results; Seconds before=0 / 10 / 2; Seconds after=3.

**Resultado esperado:** Fase50: Incompatible result; al restaurar fase 4 el prefijo vuelve a Compatible result available.

**Resultado inesperado:** Forzar carga del rechazado o interpretar Partially compatible como fallo cuando las ventanas aún se intersectan.

**Restauración:** Paso8 obligatorio; volver a elegir los cuatro IDs y cargarlos mediante R1 si se necesitan para próximos casos.

**Dependencias:** T21/R1; R0.

**Límite de lo verificado:** No se corrige ni reinterpreta la nota original de T32; posible copia de T31 no demostrada.

**Evidencia:** API158–176; rechazo exacto en snapshot172; restauración176.


### T33

**V02:** Pendiente. **Comprobación actual:** Retorno al origen y viajes a los cuatro motores ejercidos.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.5B · Tactical Workbench

**Sección / sidebar:** Sidebar Return to origin / Open Shape controls / Open Breakdown controls / Open Recovery controls / Open Readiness controls; Back to Tactical Workbench en vista destino.

**Prerrequisitos:** R2; pausar, candidatoA, Walid Shour, perspectiva Individual Analysis, instante28.600.

1. Registrar Match 1925299, phase4 P1, márgenes 2/3, Displayed candidate=A, Workbench player=Walid Shour · 287934 y F3.5B.4 · Individual Analysis.
2. En sidebar pulsar Return to origin.
3. Confirmar el origen real: F3.5A si se entró desde la ficha, F2.3 si se entró desde catálogo.
4. Pulsar Back to Tactical Workbench y contrastar los valores registrados.
5. Desde sidebar pulsar Open Shape controls; volver mediante Back to Tactical Workbench.
6. Repetir por separado con Open Breakdown controls, Open Recovery controls y Open Readiness controls; volver después de cada uno.
7. Mantener la reproducción pausada.

**Controles y opciones comprobados:** Return to origin; Back to Tactical Workbench; Open Shape controls / Open Breakdown controls / Open Recovery controls / Open Readiness controls; Perspective=F3.5B.4 · Individual Analysis; Workbench player=Walid Shour · 287934; Displayed candidate=dbc-4aa6770cf81071d0.

**Resultado esperado:** Workbench conserva jugador, candidato, perspectiva y límites compatibles. Los controles de candidato del motor pueden conservar su propia selección previa; comparar el contexto de Workbench al regresar.

**Resultado inesperado:** Exigir siempre regreso a catálogo cuando el origen era F3.5A; interpretar la selección previa del selector independiente Recovery como pérdida del candidato Workbench.

**Restauración:** Back to Tactical Workbench; R2 sólo si se liberaron referencias explícitamente.

**Dependencias:** T23–T29/R2; FIX-001 para Readiness.

**Límite de lo verificado:** Se comprobó el contexto mostrado, sin inspección intrusiva del estado privado del servidor; no todos los cursores internos independientes se igualan por contrato.

**Evidencia:** API139–140,155 y 205–222; A/Walid/Individual conservados tras cada motor.


### T35

**V02:** Pendiente. **Comprobación actual:** Liberación y reapertura explícitas ejercidas.

**Navegación principal:** F3 · Defensive Intelligence

**Secundaria:** F3.5B · Tactical Workbench

**Sección / sidebar:** Workbench exports and measurements (sin prefijo); botón Release Workbench references. Reapertura en sidebar.

**Prerrequisitos:** R2 cargada; prueba opcional al final porque libera referencias de trabajo.

1. Pausar la reproducción.
2. Abrir el expander Workbench exports and measurements, debajo de Show contextual analytics.
3. Pulsar Release Workbench references.
4. En sidebar pulsar Open selected Workbench episode.
5. En SB.4 elegir full y pulsar Open existing Pose window.
6. Pulsar List existing Workbench results: es necesario de nuevo.
7. Elegir los cuatro IDs de R2 y pulsar Load chosen Workbench evidence.
8. Elegir el momento28.600 y Go to selected key moment; seleccionar nuevamente jugador/perspectiva si cambian al reabrir.

**Controles y opciones comprobados:** Workbench exports and measurements=True; Release Workbench references; Open selected Workbench episode; Open existing Pose window; List existing Workbench results; cuatro selectores Workbench result; Load chosen Workbench evidence.

**Resultado esperado:** Se liberan referencias en memoria; selección sigue disponible para reabrir. Ningún archivo original, índice o análisis histórico se elimina.

**Resultado inesperado:** Confundir este botón con Clear episode selection o exigir que Load chosen Workbench evidence exista antes de volver a listar.

**Restauración:** Pasos4–8 obligatorios para continuar. No preparar caché ni análisis.

**Dependencias:** T23/R2; ejecutar después de T33.

**Límite de lo verificado:** La liberación no es una promesa de RSS inmediata ni una política automática de evicción; TECH-005 se conserva.

**Evidencia:** API138,141–154; metadatos de 3504 archivos sin cambios.

