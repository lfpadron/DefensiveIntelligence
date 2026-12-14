# UAT-002 · Guía de validación manual para V04

Partido **1925299** de SkillCorner Open Data. Sigue las filas en orden dentro de cada caso. Los estados son los del libro V03 y se conservan aunque la reproducción técnica haya funcionado.

> **R2 es obligatorio inmediatamente antes de T23.** Al terminar T22, ve a [R2](#r2). Sigue sus pasos aunque ya hayas cargado los cuatro resultados en F3.5A. Entra en T23 solo si Workbench muestra al candidato A en pausa a **28.600 s**, con **XY 296**, **Pose 740** y **Tactical View**.

| Si buscas… | Ve a… |
| --- | --- |
| Fase, márgenes y carga histórica | [R0](#r0) → [R1 mediante T21](#t21) → [T14](#t14) → [T15](#t15) |
| `F3.2.1 · Timeline and space` | [T16](#t16) y [T17](#t17) · Debajo de `Back to Tactical Episode Explorer` |
| `F3.3.2 · Metrics and quality` | [T18](#t18) y [T19](#t19) · Segundo segmento de `Recovery panel` |
| `Timeline metrics` | [T20](#t20) → [T22](#t22) · Basta observar el gráfico de Shape |
| Preparación de Workbench y pruebas pendientes | [R2](#r2) → [T23](#t23) · [T24](#t24) · [T25](#t25) · [T26](#t26) · [T27](#t27) · [T28](#t28) · [T29](#t29) |
| Cambio de fase o de intervalo | [T32.1](#t32-1) → [T32.2](#t32-2) → [T32.3](#t32-3) |
| Fase actual, regreso y liberación | [T33](#t33) · [T35](#t35) |

Esta guía cubre los casos afectados y sus dependencias. Para el resto conserva el guion V03. El [informe](../results-UAT-002.md) distingue lo observado de lo pendiente. El [CSV](uat-002-findings.csv) conserva los textos originales de las observaciones y las recomendaciones para V04. T32.1, T32.2 y T32.3 corresponden a un único FAIL de T32.

## Antes de empezar

Usa una sesión local con las fuentes, índices y análisis ya existentes. Espera a que termine cada actualización. Si el control ya muestra el valor correcto, consérvalo. Pulsar un segmento resaltado puede deseleccionarlo. Si una lista es larga, busca el prefijo de 12 caracteres. Ante dos coincidencias, compara la identidad completa antes de continuar.

- **Principal** indica la zona central. **Barra lateral** indica la columna izquierda, con desplazamiento propio. `Expand sidebar` está arriba a la izquierda. En Workbench, `Select match`, `Workspace` y `Defensive view` pasan a la barra lateral. Una etiqueta truncada se puede leer ensanchando la barra.
- **Seleccionar** en F2.3 con `Select episode`, `Seconds before` y `Seconds after` cambia el episodio local. **Compartir** con `Open in Match Replay`, `Open Defensive Episode Intelligence` u `Open Tactical Workbench` desde el resumen publica esa selección dentro de la sesión. `Previous episode` y `Next episode` también comparten su selección.
- **Leer** la línea bajo `F3.5B · Tactical Workbench` permite confirmar fase y periodo. Ahí no hay un selector de fase. `Displayed candidate` y `Key moment` actúan dentro del episodio.
- **Listar** muestra decisiones preliminares. **Cargar** produce `Load verification`. Compara el encabezado de esa tabla con el contexto actual, sobre todo en T32. **Liberar** con `Release Workbench references` retira referencias en memoria. Evita `Clear episode selection` y `Release session memory`.
- Si falta un requisito, registra el ID, el paso, el mensaje y una captura con el contexto. Detente antes de descargar, preparar cachés, reconstruir índices, calcular, ampliar una selección o exportar. No pulses `Analyze Body Pose quality`.

<a id="claves"></a>

## Claves para R1 y R2

Usa el catálogo terminado en `84b3ca20f03d/b6f0bd038468`. El número de catálogo depende de su posición en la lista. En esta sesión fue `Catalog 06`. El contexto base es `1925299:p1:phase4:row5`, periodo 1, XY `[281, 435)`, 2 s antes y 3 s después, `Brisbane Roar FC` (1802), `outfield`. El selector del partido abrevia el club a `Brisbane FC`.

| Dimensión | Prefijo del selector | Full ID en Load verification |
| --- | --- | --- |
| Shape | `2cb038be6be5` | `2cb038be6be552d3171ca03f8f35a19a4107c5e3b227e4ed30e0862d120dbf74` |
| Breakdown | `e98a877b01ae` | `e98a877b01aecf4199ca197e7c8d94aa2e4ea88af0adf431d45b4ad2aca33a4f` |
| Recovery | `f44726194d69` | `f44726194d69de625490c020a1177dab6afa9a543c3925c7cb64edc67cf63097` |
| Readiness | `aaf8d81d94c1` | `aaf8d81d94c1ba7493d91be2edb018f03654a3357e723a9065dc55bfac36691b` |

| Candidato | Texto exacto en el selector |
| --- | --- |
| A | `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0` |
| B | `1H · 00:38.5–00:41.1 · dbc-a27234ef0646f746` |

En R1 y R2 espera cuatro decisiones `Compatible result available`. Las observaciones se expresan en sus relojes originales. La coincidencia en el pico no garantiza que el siguiente fotograma de una fuente tenga una observación exacta de la otra.

<a id="r0"></a>

## R0 · Seleccionar y compartir la fase

**V03 · R0 · Done** · Sin observación escrita.

**Punto de partida** · Sesión local con catálogo, fuentes e índices existentes. Si estás en Workbench, Workspace y Select match se encuentran en la barra lateral.

**Ruta** · Select match → SB.3 · Resource settings → Workspace → F2 → Explorer view → F2.3 → F2.3.2 → F2.3.3

### Partido y catálogo

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | En `Select match` elige `2024-12-21 · Brisbane FC vs Perth Glory [1925299]`. | Se lee el partido elegido. En la barra, `SB.2 · Selected match:` indica `Match ID: 1925299`. |
| 2 | Barra lateral | Usa `Expand sidebar` si está oculta. | Se ve la barra izquierda con sus secciones. |
| 3 | Barra lateral | Despliega `SB.3 · Resource settings`. | Aparece `Resource profile`. |
| 4 | Barra lateral | En `Resource profile` elige `Eco`. | Se lee `Eco`. |
| 5 | Barra lateral | En `Episode catalog pin` elige `Catalog 06 · Official phases · #84b3ca20f03d/b6f0bd038468`. | Coinciden ambos sufijos. Un cambio de pin puede soltar referencias. |
| 6 | Principal | En `Workspace` elige `F2 · Match Replay, Body Pose & Tactical Explorer`. | Se ve `Explorer view`. |
| 7 | Principal | En `Explorer view` elige `F2.3 · Tactical Episode Explorer — F2.3`. | Se ve la entrada al catálogo. |
| 8 | Principal | Si el catálogo está cerrado, pulsa `Open catalog for Defensive Shape`. | Queda disponible `F2.3.2 · Official SkillCorner Phases`. |
| 9 | Principal | Si hay filtros residuales, abre `F2.3.2.1 · Advanced filters (optional)`. | Se ve `Reset filters`. |
| 10 | Principal | Solo si hay filtros residuales, pulsa `Reset filters`. | Vuelven los filtros iniciales. |

### Selección local

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 11 | Principal | En `Quick filter` elige `Defensive transitions (2)`. | Con los demás filtros limpios aparecen 2 de 483 fases. |
| 12 | Principal | En `Sort episodes` elige `Chronology`. | Se lee `Chronology`. |
| 13 | Principal | Desmarca `Descending order` si está activo. | La casilla queda vacía. |
| 14 | Principal | En `Rows per page` elige `25`. | Se ve `25`. |
| 15 | Principal | En `Catalog page` elige `1`. | La página muestra las dos transiciones. |
| 16 | Principal | En `Select episode` elige `Phase 4 · P1 · 00:27.1 · defending_transition`. | `F2.3.3 · Episode Summary` muestra fase 4, periodo 1 y XY [281, 435). |
| 17 | Principal | En `Seconds before` elige `2`. | El margen local anterior pasa a 2 s. |
| 18 | Principal | En `Seconds after` elige `3`. | `Selected locally` muestra `1925299:p1:phase4:row5` y `before/after 2/3s`. |

### Publicación en la sesión

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 19 | Principal | Pulsa `Open in Match Replay`. | Aparece `Shared episode` con fase 4, 2/3s y 204 observaciones XY. |
| 20 | Principal | Pulsa `Back to episode catalog`. | Se ve `Published to shared analytical context. Episode and margins match.` |

**Resultado inesperado** · El resumen o los márgenes no coinciden, o falta la fuente. Detenerse sin preparar datos.

**Restauración** · Fase 4 y 2/3. Volver a publicar hacia el destino correcto.

**Reproducción local** · Se observaron los estados sin publicar, compartido y distinto. Match Replay mostró 204 observaciones XY. Los campos locales se publican mediante el botón de apertura del destino.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, diferenciar selección y publicación.

**Capturas** · [Fase y selección local](evidence/uat-002/r0.png) · [Botones del resumen](evidence/uat-002/r2-entry.png)

<a id="t21"></a>

## T21 · R1. Cargar la evidencia histórica

**V03 · T21 · PASS** · Sin observación escrita.

**Punto de partida** · R0 en F2.3. Ejecutar R1 mediante T21 antes de T14. Las filas 7–11 de preparación figuran como Done. Las referencias 17–20 conservan PENDING.

**Ruta** · F2.3 → Open Defensive Episode Intelligence → F3.5A.7 → Load verification

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Pulsa `Open Defensive Episode Intelligence` en el resumen de F2.3. | Se abre `F3.5A · Defensive Episode Intelligence` con fase 4, P1 y 2/3s. |
| 2 | Principal | Si faltan los controles de equipo, pulsa `Open existing episode evidence`. | Aparecen los selectores de equipo y población. Reabrir las fuentes vacía la carga integrada anterior. |
| 3 | Principal | En `Episode analyzed team` elige `Brisbane Roar FC`. | El contexto indica `1802`. |
| 4 | Principal | En `XY population context` elige `outfield`. | El contexto indica `XY population outfield`. |
| 5 | Principal | Comprueba el contexto de fuentes. | Se ven `84b3ca20f03d/b6f0bd038468`, `1925299:p1:phase4:row5`, XY [281, 435), 2/3s, revisión de tracking `4340d2745728` y Pose `a62e1ec1e3b8`. |
| 6 | Principal | Pulsa `List saved episode results`. | Se ve `Preliminary listing`. |
| 7 | Principal | Despliega `F3.5A.7 · Choose executed configurations` si está cerrado. | Hay cuatro selectores de resultados. |
| 8 | Principal | En `Shape executed result` elige el prefijo `2cb038be6be5`. | El valor comienza por `2cb038be6be5` y corresponde a `Compatible result available`. |
| 9 | Principal | En `Breakdown executed result` elige el prefijo `e98a877b01ae`. | El valor comienza por `e98a877b01ae` y corresponde a `Compatible result available`. |
| 10 | Principal | En `Recovery executed result` elige el prefijo `f44726194d69`. | El valor comienza por `f44726194d69` y corresponde a `Compatible result available`. |
| 11 | Principal | En `Readiness executed result` elige el prefijo `aaf8d81d94c1`. | `aaf8d81d94c1` con `Compatible result available`, ancla `official_phase_start xy 281`, 2.0/3.0s y `full`. |
| 12 | Principal | En `Episode candidate context` deja `None`. | La carga no se limita a un candidato. |
| 13 | Principal | Pulsa `Load selected episode results`. | `Load verification` indica fase 4, P1, 2/3s, 1802 y outfield. |
| 14 | Principal | Compara las cuatro filas con las claves de referencia. | Cada `Full ID` coincide y cada decisión dice `Compatible result available`. |

**Resultado inesperado** · Falta una fila compatible, la clave difiere o la comprobación pertenece a otra fase.

**Restauración** · Dejar los cuatro resultados cargados y el contexto en None.

**Reproducción local** · Cuatro claves compatibles. Al volver de T16 se verificaron las opciones None, A y B en la ficha. La validación ocurre al cargar. Listar solo inspecciona identidades.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, situar la comprobación de las opciones de candidato al volver a la ficha tras T16.

**Capturas** · [Carga de R1](evidence/uat-002/t21.png)

<a id="t14"></a>

## T14 · Recuperar la vista histórica de Shape

**V03 · T14 · PASS** · Sin observación escrita.

**Punto de partida** · T21 completado en F3.5A, fase 4 P1, 2/3s, cuatro cargas compatibles, equipo 1802, outfield y candidato None.

**Ruta** · F3.5A → Open Defensive Shape → Analyzed team mode → Shape panel

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Pulsa `Open Defensive Shape` desde la ficha. | Aparece `F3.1 · Defensive Shape` con `Shared selection` de la fase 4. |
| 2 | Principal | En `Analyzed team mode` elige `Phase defending team` si está en otro modo. | Aparecen `Geometry population` y `Shape panel` debajo de `Calculate defensive shape` sin pulsar ese botón. |

**Resultado inesperado** · Falta Shape panel con selección y modo correctos. No calcular.

**Restauración** · Mantener Phase defending team para T15.

**Reproducción local** · La sesión conservó User-selected team. Al restablecer el modo histórico apareció Shape panel. El mismo club con un modo distinto no coincide con la configuración guardada.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, mostrar cómo se recupera el panel. Se conserva el PASS.

**Capturas** · [Modo de equipo anterior](evidence/uat-002/t14-mode.png) · [Población y fotograma](evidence/uat-002/t15.png)

<a id="t15"></a>

## T15 · Comparar en el mismo fotograma

**V03 · T15 · PASS** · Sin observación escrita.

**Punto de partida** · T14 con el modo histórico y los márgenes 2/3.

**Ruta** · F3.1 → Shape panel → F3.1.3 · Observation sensitivity → Back to Defensive Episode Intelligence

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Anota `Geometry population`. | El valor inicial observado fue `Full team`. |
| 2 | Principal | En `Shape panel` selecciona `F3.1.3 · Observation sensitivity`. | Se muestra la tabla con `all_valid` y `detected_only`. |
| 3 | Principal | Escribe 20 en `Frame position`. | El campo muestra 20. |
| 4 | Principal | Confirma con Enter. | El rótulo indica `XY frame 281`. La posición 0 era XY 261. |
| 5 | Principal | En `Geometry population` elige `Full team`. | La fila `hull_area` muestra 1577.7134 y 362.7824 m². |
| 6 | Principal | Elige `Outfield`. | XY 281 con 10 jugadores incluidos. |
| 7 | Principal | Elige `Detected full team`. | XY 281 con 6 jugadores incluidos. |
| 8 | Principal | Elige `Detected outfield`. | XY 281 con 6 jugadores incluidos. |
| 9 | Principal | Restablece la población anotada. | Se mantiene XY 281. |
| 10 | Principal | Pulsa `Back to Defensive Episode Intelligence` en la parte superior. | Regresa la ficha con `Load verification` de la fase 4, P1 y 2/3s. |
| 11 | Principal | Verifica la fila Breakdown en `Load verification`. | `e98a877b01ae` sigue compatible. |

**Resultado inesperado** · Cambio de episodio, de equipo o de la carga integrada.

**Restauración** · Dejar Full team si era la población inicial. Regresar por el botón de la ficha.

**Reproducción local** · Se recuperó la ficha con los cuatro resultados compatibles y XY population context en outfield. Geometry population y el cursor solo cambian la vista de Shape.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, especificar la posición relativa para XY 281 y el regreso.

**Capturas** · [Población y fotograma](evidence/uat-002/t15.png) · [Carga conservada al volver](evidence/uat-002/t15-back.png)

<a id="t16"></a>

## T16 · Localizar los dos candidatos

**V03 · T16 · FAIL**

Observación humana — «¿Dónde está  F3.2.1 · Timeline and space? »

**Punto de partida** · T21 completado en F3.5A, fase 4 P1, 2/3s, cuatro cargas compatibles, equipo 1802, outfield y candidato None. Tras T15, comprobar la fila e98a877b01ae.

**Ruta** · F3.5A → Open Defensive Breakdown → F3.2.7 · Executed analysis → Select breakdown candidate → Breakdown panel

Los campos `Candidate seconds before` y `Candidate seconds after` se refieren al candidato. Pueden mostrar 0/0 aunque el episodio tenga los márgenes correctos de 2/3. Si solo aparece el formulario, regresa a [T21](#t21) para comprobar la carga. Evita `Open local XY inputs` en F3.2 durante este recorrido.

### Resultado histórico y candidatos

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Pulsa `Open Defensive Breakdown` debajo de `F3.5A.8 · Key moments and original observations`. | Aparece `F3.2 · Defensive Breakdown` con fase 4, P1, XY [281, 435) y márgenes −2 / +3 s. |
| 2 | Principal | En `Analyzed team mode` selecciona `Phase defending team` si difiere. | Se lee `Phase defending team` y el equipo es 1802. |
| 3 | Principal | Baja más allá de `Detect breakdown candidates` sin pulsarlo. | Se ve `F3.2.7 · Executed analysis`, 2 candidatos y 184/204 registros evaluables. |
| 4 | Principal | En `Candidate indicator filter` deja `All`. | No se restringe el indicador. |
| 5 | Principal | En `Candidate end filter` deja `All`. | Se admiten ambos candidatos. |
| 6 | Principal | En `Candidate sort` elige `Start time`. | La tabla muestra primero A y luego B. |
| 7 | Principal | En `Select breakdown candidate` elige `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`. | Aparece `Onset uncertain for this candidate.` |
| 8 | Principal | Elige `1H · 00:38.5–00:41.1 · dbc-a27234ef0646f746` en ese mismo selector. | El segundo rótulo termina en 00:41.1. El final evaluado puede ser posterior a la última observación verdadera. |
| 9 | Principal | Vuelve a seleccionar `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`. | El rótulo termina en 00:29.0 antes del ID. |

### Ubicación del panel

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 10 | Principal | Baja hasta la fila inmediatamente posterior a `Back to Tactical Episode Explorer`. | Se ve `Breakdown panel` con cuatro segmentos. |
| 11 | Principal | Activa `F3.2.1 · Timeline and space` solo si no está resaltado. | Se ven `Timeline indicator` y los botones de salto. |
| 12 | Principal | Pulsa `Back to Defensive Episode Intelligence` en la parte superior. | Regresa la ficha con `Load verification` de la fase 4, P1 y 2/3s. |

### Completar la comprobación de T21 al volver

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 13 | Principal | Abre `F3.5A.7 · Choose executed configurations` si está cerrado. | Aparece `Episode candidate context`. |
| 14 | Principal | Despliega `Episode candidate context`. | Como comprobación final de T21 se ven `None`, A y B con los rótulos completos. |
| 15 | Principal | Pulsa Esc. | Se conserva `None`. |
| 16 | Principal | Cierra `F3.5A.7 · Choose executed configurations`. | Vuelven a quedar a la vista la verificación y los botones de navegación. |

**Resultado inesperado** · No hay sección ejecutada, se ve un aviso de configuración o faltan candidatos con ambos filtros en All.

**Restauración** · Dejar A en Breakdown y None en la ficha para T17.

**Reproducción local** · A y B visibles. La primera opción de Breakdown panel ya estaba activa. El selector está debajo de la tabla y la navegación. Con otro modo de equipo aparece un aviso y se oculta el resultado. Se desconoce el estado de la sesión humana.

**Código** · Sin fallo funcional confirmado. Conviene explicar la ausencia de resultado tras el formulario y enlazar la carga histórica.

**Ajuste del guion** · Sí, separar la identificación de candidatos de los saltos.

**Capturas** · [Página completa de F3.2](evidence/uat-002/t16-full.png) · [Análisis ejecutado](evidence/uat-002/t16-results.png) · [Opciones A y B](evidence/uat-002/t16-options.png) · [Ubicación de F3.2.1](evidence/uat-002/t16-panel.png) · [Aviso al cambiar el modo](evidence/uat-002/t16-mismatch.png)

![Ubicación de F3.2.1](evidence/uat-002/t16-panel.png)

<a id="t17"></a>

## T17 · Comprobar los ocho saltos

**V03 · T17 · FAIL**

Observación humana — «¿Dónde está  F3.2.1 · Timeline and space? »

**Punto de partida** · T21 completado en F3.5A, fase 4 P1, 2/3s, cuatro cargas compatibles, equipo 1802, outfield y candidato None. Tras T16, volver a abrir desde la ficha.

**Ruta** · F3.5A → Open Defensive Breakdown → F3.2.7 → Breakdown panel → F3.2.1 · Timeline and space → Selected original frame

### Volver a la vista temporal

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Pulsa `Open Defensive Breakdown` debajo de `F3.5A.8 · Key moments and original observations`. | Aparece `F3.2 · Defensive Breakdown` con fase 4, P1, XY [281, 435) y márgenes −2 / +3 s. |
| 2 | Principal | En `Analyzed team mode` selecciona `Phase defending team` si difiere. | Se lee `Phase defending team` y el equipo es 1802. |
| 3 | Principal | Baja más allá de `Detect breakdown candidates` sin pulsarlo. | Se ve `F3.2.7 · Executed analysis`, 2 candidatos y 184/204 registros evaluables. |
| 4 | Principal | En `Candidate indicator filter` deja `All`. | No se restringe el indicador. |
| 5 | Principal | En `Candidate end filter` deja `All`. | Se admiten ambos candidatos. |
| 6 | Principal | En `Candidate sort` elige `Start time`. | La tabla muestra primero A y luego B. |
| 7 | Principal | En `Select breakdown candidate` elige `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`. | Aparece `Onset uncertain for this candidate.` |
| 8 | Principal | Baja hasta la fila inmediatamente posterior a `Back to Tactical Episode Explorer`. | Se ve `Breakdown panel` con cuatro segmentos. |
| 9 | Principal | Activa `F3.2.1 · Timeline and space` solo si no está resaltado. | Se ven `Timeline indicator` y los botones de salto. |

### Saltos de A

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 10 | Principal | Pulsa `Candidate start`. | Bajo la cancha derecha, `Selected original frame` indica XY 281 · 00:00:27.10. |
| 11 | Principal | Pulsa `Confirmation`. | Bajo la cancha derecha, `Selected original frame` indica XY 286 · 00:00:27.60. |
| 12 | Principal | Pulsa `Representative peak`. | Bajo la cancha derecha, `Selected original frame` indica XY 296 · 00:00:28.60. |
| 13 | Principal | Pulsa `Evaluated end`. | Bajo la cancha derecha, `Selected original frame` indica XY 300 · 00:00:29.00. |

### Saltos de B y restauración

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 14 | Principal | En `Select breakdown candidate` elige `1H · 00:38.5–00:41.1 · dbc-a27234ef0646f746`. | B queda visible arriba de los botones de navegación. |
| 15 | Principal | Pulsa `Candidate start`. | Bajo la cancha derecha, `Selected original frame` indica XY 395 · 00:00:38.50. |
| 16 | Principal | Pulsa `Confirmation`. | Bajo la cancha derecha, `Selected original frame` indica XY 400 · 00:00:39.00. |
| 17 | Principal | Pulsa `Representative peak`. | Bajo la cancha derecha, `Selected original frame` indica XY 417 · 00:00:40.70. |
| 18 | Principal | Pulsa `Evaluated end`. | Bajo la cancha derecha, `Selected original frame` indica XY 421 · 00:00:41.10. |
| 19 | Principal | En `Select breakdown candidate` elige `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`. | Vuelve el aviso de inicio incierto. |
| 20 | Principal | Pulsa `Back to Defensive Episode Intelligence` en la parte superior. | Regresa la ficha con `Load verification` de la fase 4, P1 y 2/3s. |

**Resultado inesperado** · F3.2.1 activo sin botones con A o B seleccionado, o un XY distinto una vez estabilizada la vista.

**Restauración** · Dejar A y volver a F3.5A.

**Reproducción local** · Los ocho saltos coincidieron. Últimas verdaderas A/B en XY 299/420, finales evaluados en 300/421. La posición del cursor es un índice relativo. La lectura de XY está bajo la cancha derecha. Si el filtro excluye a todos los candidatos pueden faltar los saltos.

**Código** · Sin fallo funcional confirmado. Conviene explicar la ausencia de resultado tras el formulario y enlazar la carga histórica.

**Ajuste del guion** · Sí, indicar la fila y una pulsación por salto.

**Capturas** · [Ubicación de F3.2.1](evidence/uat-002/t16-panel.png) · [Saltos de B](evidence/uat-002/t17-b.png)

<a id="t18"></a>

## T18 · Primer retorno de A

**V03 · T18 · FAIL**

Observación humana — «¿Dónde está F3.3.2 · Metrics and quality?»

**Punto de partida** · T21 completado en F3.5A, fase 4 P1, 2/3s, cuatro cargas compatibles, equipo 1802, outfield y candidato None. Recovery f44726194d69 y padre e98a877b01ae.

**Ruta** · F3.5A → Open Defensive Recovery → Displayed recovery candidate → Recovery panel → F3.3.1 → F3.3.2

Usa `Displayed recovery candidate` debajo de la tabla. El campo `Breakdown candidates` del formulario configura otra ejecución. Evita `Load originating analysis`, que retira de esta vista el resultado Recovery.

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Pulsa `Open Defensive Recovery` en la ficha F3.5A. | `F3.3 · Defensive Recovery` identifica la fase 4 y el padre F3.2 e98a877b01ae. |
| 2 | Principal | Baja más allá de `Analyze defensive recovery` sin pulsarlo. | Tras la tabla de estados aparece `Displayed recovery candidate`. |
| 3 | Principal | En `Displayed recovery candidate` elige `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`. | Se lee `RETURN_OBSERVED_NOT_CONFIRMED`. Primer retorno 31.30 s, 2.70 s desde el pico, estabilidad 0.10 s y confirmación `Unavailable`. |
| 4 | Principal | Baja un poco más allá de `Back to Tactical Episode Explorer`. | Aparece `Recovery panel` con cinco segmentos. |
| 5 | Principal | Activa `F3.3.1 · Timeline and space` solo si está inactivo. | Se ve `Recovery timeline indicator`. |
| 6 | Principal | Pulsa `First return`. | Bajo `Selected original frame` se lee XY 323 · 00:00:31.30. |
| 7 | Principal | En `Recovery panel` activa `F3.3.2 · Metrics and quality` si no está seleccionado. | Aparecen los detalles por indicador y las tablas de métricas y poblaciones. |
| 8 | Principal | Expande el primer `{...}` bajo la advertencia de interpretación, arriba de los botones de navegación. | Se ven `summary` y `window`. |
| 9 | Principal | Despliega `summary`. | `confirmation_us` es null. |
| 10 | Principal | Despliega `window`. | El horizonte de A es de 5 s desde el pico. |
| 11 | Principal | Pulsa `Back to Defensive Episode Intelligence` en la parte superior. | Regresa la ficha con `Load verification` de la fase 4, P1 y 2/3s. |

**Resultado inesperado** · Solo se alcanza el formulario, falta el resultado o se interpreta el primer retorno como confirmación.

**Restauración** · Regresar con el episodio original sin modificar el formulario.

**Reproducción local** · El retorno de A lleva a XY 323. Funciona el cambio a Metrics and quality y el regreso. El candidato visible se elige después del formulario. El resumen JSON precede al panel. El punto en que se detuvo el usuario es incierto.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, identificar ambos selectores y el JSON.

**Capturas** · [F3.3.1 y primer retorno](evidence/uat-002/t18-timeline.png) · [Candidato A y F3.3.2](evidence/uat-002/t18-metrics.png)

![Candidato A y F3.3.2](evidence/uat-002/t18-metrics.png)

<a id="t19"></a>

## T19 · Censura de B

**V03 · T19 · FAIL**

Observación humana — «¿Dónde está F3.3.2 · Metrics and quality?»

**Punto de partida** · T21 completado en F3.5A, fase 4 P1, 2/3s, cuatro cargas compatibles, equipo 1802, outfield y candidato None. Volver desde T18 sin extender la selección.

**Ruta** · F3.5A → Open Defensive Recovery → Displayed recovery candidate → Recovery panel → F3.3.2

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Pulsa `Open Defensive Recovery` en la ficha F3.5A. | `F3.3 · Defensive Recovery` identifica la fase 4 y el padre F3.2 e98a877b01ae. |
| 2 | Principal | Baja más allá de `Analyze defensive recovery` sin pulsarlo. | Tras la tabla de estados aparece `Displayed recovery candidate`. |
| 3 | Principal | En `Displayed recovery candidate` elige `1H · 00:38.5–00:41.1 · dbc-a27234ef0646f746`. | Aparece `CENSORED_BY_SELECTION_LIMIT`. |
| 4 | Principal | Baja un poco más allá de `Back to Tactical Episode Explorer`. | Aparece `Recovery panel` con cinco segmentos debajo del aviso de extensión y de la fila de navegación. |
| 5 | Principal | En `Recovery panel` activa `F3.3.2 · Metrics and quality` si no está seleccionado. | Aparecen los detalles por indicador y las tablas de métricas y poblaciones. |
| 6 | Principal | Lee el aviso sobre `Confirm extended shared selection` sin pulsar el botón. | El intervalo adicional es 45.500–45.700 s, sin lecturas adicionales. |
| 7 | Principal | Expande el primer `{...}` bajo la advertencia de interpretación, arriba de los botones de navegación. | Se ven `summary` y `window`. |
| 8 | Principal | Despliega `window`. | `effective_seconds` vale 4.8 y `requested_seconds` vale 5. |
| 9 | Principal | En `Displayed recovery candidate` vuelve a `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`. | Se recupera el estado de A. |
| 10 | Principal | Pulsa `Back to Defensive Episode Intelligence` en la parte superior. | Regresa la ficha con `Load verification` de la fase 4, P1 y 2/3s. |

**Resultado inesperado** · Se interpreta la censura como fracaso o se amplía la autorización.

**Restauración** · Seleccionar A y volver a la ficha con márgenes 2/3.

**Reproducción local** · B muestra 4.8 s de 5 s y el aviso de 0.200 s adicionales. F3.3.2 seguía seleccionado. El estado y la ventana están encima del selector. El botón de extensión desplaza el panel hacia abajo.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, separar el aviso y la inspección de window.

**Capturas** · [Candidato B y censura](evidence/uat-002/t19.png) · [Ventana de B](evidence/uat-002/t19-window.png)

<a id="t20"></a>

## T20 · Volver desde Readiness

**V03 · T20 · PASS** · Sin observación escrita.

**Punto de partida** · T21 completado en F3.5A, fase 4 P1, 2/3s, cuatro cargas compatibles, equipo 1802, outfield y candidato None.

**Ruta** · F3.5A → Open Defensive Readiness → Readiness view → Back to Defensive Episode Intelligence

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Pulsa `Open Defensive Readiness`. | Se lee `Showing the verified executed result selected in Defensive Episode Intelligence.` |
| 2 | Principal | En `Readiness player` elige `Walid Shour · 287934`. | El selector muestra el jugador. |
| 3 | Principal | En `Readiness view` elige `F3.4.2 · Individual Body Pose`. | Aparece la vista individual. El ancla `Official phase start` puede indicar `NO_EXACT_POSE_OBSERVATION`. |
| 4 | Principal | Pulsa `Back to Defensive Episode Intelligence` en la parte superior. | Regresa la ficha con `Load verification` de la fase 4, P1 y 2/3s. |

**Resultado inesperado** · Excepción al abrir o desaparición de la carga al volver.

**Restauración** · Conservar R1.

**Reproducción local** · Se mostró el aviso de resultado verificado. Se abrió la vista individual y se recuperó la ficha. Retorno comprobado como antecedente de T22. Se mantiene el PASS.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · No requiere corrección de fondo.

**Capturas** · [Carga de R1](evidence/uat-002/t21.png) · [Readiness histórico](evidence/uat-002/t20.png)

<a id="t22"></a>

## T22 · Leer la línea temporal y recorrer la ficha

**V03 · T22 · BLOCKED**

Observación humana — «No entendí. Llegué a F3.5A.Shape, pero timeline metrics está inactivo.»

**Punto de partida** · T21 completado en F3.5A, fase 4 P1, 2/3s, cuatro cargas compatibles, equipo 1802, outfield y candidato None. Volver desde T20.

**Ruta** · F3.5A → Episode intelligence view → F3.5A.1 · Overview → F3.5A.2 · Shape → Timeline layers → Timeline metrics

El título `Anatomy of a Defensive Breakdown` también aparece en Shape. Si la capa está activa y aparece `Shape indicators: no compatible observations loaded.`, revisa la fila Shape de [T21](#t21) antes de seguir. Cambiar las métricas es opcional.

### Shape y filtros

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | En `Episode intelligence view` activa `F3.5A.1 · Overview` si hace falta. | Se muestra la línea temporal general. |
| 2 | Principal | Elige `F3.5A.2 · Shape` en la misma fila. | La vista de la ficha cambia a Shape. El gráfico conserva el título `Anatomy of a Defensive Breakdown`. |
| 3 | Principal | Comprueba `Timeline layers`. | Se espera `Shape indicators`. Si ya está, omite el paso 4. |
| 4 | Principal | Solo si falta, selecciona `Shape indicators` en `Timeline layers`. | `No options to select` desaparece. Si ves `Choose options`, el selector está disponible aunque la selección esté vacía. |
| 5 | Principal | Observa `Timeline metrics` sin editarlo. | En el primer acceso hay seis etiquetas y un gráfico de puntos. Tras recuperar la capa pueden verse todas las series sin etiquetas seleccionadas. |

### Breakdown y huellas de recuperación

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 6 | Principal | Elige `F3.5A.3 · Breakdown`. | Se muestra la cronología de candidatos. |
| 7 | Principal | Elige `F3.5A.4 · Recovery`. | Aparece `Fingerprint candidate`. |
| 8 | Principal | En `Fingerprint candidate` elige `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`. | El rótulo indica el primer candidato. |
| 9 | Principal | En `Fingerprint view` activa `F3.5A.4.1 · Recovery Magnitude` si no está activo. | Aparece `Magnitude measure`. |
| 10 | Principal | En `Fingerprint view` activa `F3.5A.4.2 · Recovery Timing` si no está activo. | Se ven los tiempos del indicador. |
| 11 | Principal | En `Fingerprint view` activa `F3.5A.4.3 · Stability` si no está activo. | Se ven los intervalos de estabilidad disponibles. |
| 12 | Principal | En `Fingerprint view` activa `F3.5A.4.4 · Observation Quality` si no está activo. | Aparece la calidad de observación del candidato. |
| 13 | Principal | En `Fingerprint candidate` elige `1H · 00:38.5–00:41.1 · dbc-a27234ef0646f746`. | El rótulo indica el segundo candidato. |
| 14 | Principal | En `Fingerprint view` activa `F3.5A.4.1 · Recovery Magnitude` si no está activo. | Aparece `Magnitude measure`. |
| 15 | Principal | En `Fingerprint view` activa `F3.5A.4.2 · Recovery Timing` si no está activo. | Se ven los tiempos del indicador. |
| 16 | Principal | En `Fingerprint view` activa `F3.5A.4.3 · Stability` si no está activo. | Se ven los intervalos de estabilidad disponibles. |
| 17 | Principal | En `Fingerprint view` activa `F3.5A.4.4 · Observation Quality` si no está activo. | Aparece la calidad de observación del candidato. |

### Readiness y procedencia

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 18 | Principal | Elige `F3.5A.5 · Readiness`. | Se ve `Prior orientation domain`. |
| 19 | Principal | Elige `F3.5A.6 · Observation Quality & Provenance`. | Se muestra la procedencia de las dimensiones. |
| 20 | Principal | Vuelve a `F3.5A.1 · Overview`. | Se conserva `Load verification` con cuatro resultados. |

**Resultado inesperado** · Control deshabilitado con Shape compatible, capa correcta, métricas disponibles y página estable. Registrar captura de carga y filtros.

**Restauración** · Volver a Overview con los cuatro resultados. Continuar con R2.

**Reproducción local** · Con Shape indicators, 23 métricas disponibles y seis seleccionadas. Se añadió y retiró hull_area. Sin capas apareció No options to select. Se reprodujo la inactividad al vaciar las capas. No se conoce la selección humana. V03 enumera vistas y no exige editar métricas.

**Código** · No para el caso observado. Si queda inactivo con opciones válidas tras la actualización, revisar la vinculación de las opciones con la selección persistida.

**Ajuste del guion** · Sí, explicitar que el gráfico se observa y cómo reactivar el control.

**Capturas** · [Shape activo](evidence/uat-002/t22-shape.png) · [Lista de métricas](evidence/uat-002/t22-options.png) · [Prueba con hull_area](evidence/uat-002/t22-added.png) · [Control inactivo sin capas](evidence/uat-002/t22-empty.png) · [Capa recuperada](evidence/uat-002/t22-restored.png)

> **Siguiente paso obligatorio** · Completa [R2](#r2) antes de iniciar T23.

<a id="r2"></a>

## R2 · Punto de control obligatorio inmediatamente antes de T23

**V03 · R2 · PENDING** · Sin observación escrita.

**Punto de partida** · Obligatorio entre T22 y T23. En una sesión nueva, empieza en el paso 2. Se necesitan el catálogo, XY, Pose full y los cuatro resultados locales existentes.

**Ruta** · F2.3 → F2.3.3 · Episode Summary → Open Tactical Workbench → SB.4 · Sources and executed results → Displayed candidate → Key moment → Perspective

Los pasos 2–19 reconstruyen la selección local. El paso 21 la comparte. En la barra, compara las cuatro filas con las [claves completas](#claves). Si el catálogo XY avisa que Pose no está disponible, verifica la fuente de Workbench en el paso 26.

### Restaurar R0 en el catálogo

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Solo si vienes de T22, pulsa `Open Tactical Episode Explorer` en la ficha. | Se abre F2.3. En una sesión nueva o desde el catálogo, empieza en el paso 2. |
| 2 | Principal | En `Select match` elige `2024-12-21 · Brisbane FC vs Perth Glory [1925299]`. | Se lee el partido elegido. En la barra, `SB.2 · Selected match:` indica `Match ID: 1925299`. |
| 3 | Barra lateral | Usa `Expand sidebar` si está oculta. | Se ve la barra izquierda con sus secciones. |
| 4 | Barra lateral | Despliega `SB.3 · Resource settings`. | Aparece `Resource profile`. |
| 5 | Barra lateral | En `Resource profile` elige `Eco`. | Se lee `Eco`. |
| 6 | Barra lateral | En `Episode catalog pin` elige `Catalog 06 · Official phases · #84b3ca20f03d/b6f0bd038468`. | Coinciden ambos sufijos. Un cambio de pin puede soltar referencias. |
| 7 | Principal | En `Workspace` elige `F2 · Match Replay, Body Pose & Tactical Explorer`. | Se ve `Explorer view`. |
| 8 | Principal | En `Explorer view` elige `F2.3 · Tactical Episode Explorer — F2.3`. | Se ve la entrada al catálogo. |
| 9 | Principal | Si el catálogo está cerrado, pulsa `Open catalog for Defensive Shape`. | Queda disponible `F2.3.2 · Official SkillCorner Phases`. |
| 10 | Principal | Si hay filtros residuales, abre `F2.3.2.1 · Advanced filters (optional)`. | Se ve `Reset filters`. |
| 11 | Principal | Solo si hay filtros residuales, pulsa `Reset filters`. | Vuelven los filtros iniciales. |

### Seleccionar fase 4 y márgenes 2/3

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 12 | Principal | En `Quick filter` elige `Defensive transitions (2)`. | Con los demás filtros limpios aparecen 2 de 483 fases. |
| 13 | Principal | En `Sort episodes` elige `Chronology`. | Se lee `Chronology`. |
| 14 | Principal | Desmarca `Descending order` si está activo. | La casilla queda vacía. |
| 15 | Principal | En `Rows per page` elige `25`. | Se ve `25`. |
| 16 | Principal | En `Catalog page` elige `1`. | La página muestra las dos transiciones. |
| 17 | Principal | En `Select episode` elige `Phase 4 · P1 · 00:27.1 · defending_transition`. | `F2.3.3 · Episode Summary` muestra fase 4, periodo 1 y XY [281, 435). |
| 18 | Principal | En `Seconds before` elige `2`. | El margen local anterior pasa a 2 s. |
| 19 | Principal | En `Seconds after` elige `3`. | `Selected locally` muestra `1925299:p1:phase4:row5` y `before/after 2/3s`. |

### Compartir desde el resumen de F2.3

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 20 | Principal | Baja hasta la fila bajo `Episode pose source`. | Se ven los botones para publicar. El aviso de Pose del catálogo XY solo describe esa vista. |
| 21 | Principal | Pulsa `Open Tactical Workbench` en ese resumen. | Aparece `F3.5B · Tactical Workbench`. Se publica la fase 4 y queda registrado F2.3 como origen. |
| 22 | Principal | Lee la línea inmediatamente debajo del título. | `Match 1925299 · period 1 · phase 4 · margins 2/3s`. Si ya aparece, no vuelvas a abrir el episodio. |

### Abrir la fuente Pose en la barra lateral

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 23 | Barra lateral | Si la barra está oculta, pulsa `Expand sidebar` (doble flecha superior izquierda). | Se ve `Open selected Workbench episode`. La rueda sobre esta barra desplaza sus propios controles. |
| 24 | Barra lateral | Despliega `SB.4 · Sources and executed results` debajo de `Open Readiness controls`. | Aparece `Workbench Body Pose source`. |
| 25 | Barra lateral | En `Workbench Body Pose source` elige `full`. | El selector indica `full`. La selección por sí sola no abre la fuente. |
| 26 | Barra lateral | Pulsa `Open existing Pose window`. | Tras la actualización, `Source revisions` incluye `pose a62e1ec1e3b8`. En 25.100s puede faltar una observación Pose exacta. |
| 27 | Barra lateral | En `Metric population` elige `outfield`. | Se ve `Team Brisbane Roar FC (1802) · XY population outfield`. |

### Listar y elegir las cuatro identidades

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 28 | Barra lateral | Pulsa `List existing Workbench results`. | Aparece `Preliminary listing`. Los cuatro selectores están repartidos entre las tablas de rechazos. |
| 29 | Barra lateral | En `Shape Workbench result` elige el prefijo `2cb038be6be5`. | El valor comienza por `2cb038be6be5` y corresponde a `Compatible result available`. |
| 30 | Barra lateral | En `Breakdown Workbench result` elige el prefijo `e98a877b01ae`. | El valor comienza por `e98a877b01ae` y corresponde a `Compatible result available`. |
| 31 | Barra lateral | En `Recovery Workbench result` elige el prefijo `f44726194d69`. | El valor comienza por `f44726194d69` y corresponde a `Compatible result available`. |
| 32 | Barra lateral | En `Readiness Workbench result` elige el prefijo `aaf8d81d94c1`. | El valor comienza por `aaf8d81d94c1` y corresponde a `Compatible result available`. |

### Comprobar la carga y elegir A

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 33 | Barra lateral | Pulsa `Load chosen Workbench evidence` después de Readiness. | Aparece `Load verification` con fase 4, P1, 2/3s, equipo 1802 y outfield. |
| 34 | Barra lateral | Pasa el puntero sobre la tabla de `Load verification`. | Se muestran los iconos de la tabla. |
| 35 | Barra lateral | Pulsa el icono `Fullscreen` de esa tabla. | Se pueden leer `Dimension`, `ID`, `Decision and reasons` y `Full ID`. |
| 36 | Barra lateral | Comprueba las cuatro filas frente a las claves de referencia. | Los cuatro prefijos y las claves completas coinciden. Todas indican `Compatible result available`. |
| 37 | Barra lateral | Pulsa Esc. | Vuelve la barra con `Displayed candidate` debajo de la tabla. |
| 38 | Barra lateral | En `Displayed candidate` elige `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`. | La línea bajo el título principal termina en `candidate dbc-4aa6770cf81071d0`. |

### Abrir el pico y dejar la perspectiva táctica

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 39 | Principal | En `Key moment` elige `[Derived] Representative peak · 28.6s · xy 296`. | El campo muestra el pico. La selección ya puede mover el reloj. |
| 40 | Principal | Baja hasta debajo de `Shared timeline (seconds)`. | Se ve `Go to selected key moment` en la fila de botones. |
| 41 | Principal | Pulsa `Go to selected key moment`. | Bajo la cancha se lee `Requested 28.600s`. El transporte indica `Paused`. |
| 42 | Principal | Lee el valor XY en la línea `Requested`. | Aparece `Verified exact association / frame 296`. |
| 43 | Principal | Lee el valor POSE en la misma línea. | Aparece `Verified exact association / frame 740`. |
| 44 | Principal | En `Perspective` deja seleccionado `F3.5B.1 · Tactical View`. | La cancha 2D aparece con el mismo reloj y el candidato A. |

**Resultado inesperado** · Si falta una fuente o una clave, si el contexto cambió o si falta una asociación exacta en el pico, detener T23–T29 y documentar el primer paso bloqueado.

**Restauración** · Dejar la reproducción pausada en Tactical View, fase 4, 2/3, candidato A, XY 296 y Pose 740.

**Reproducción local** · Se reprodujo la entrada desde F2.3 sin cargar evidencia de antemano en Workbench. Se validaron las cuatro claves y la asociación exacta. Las cinco filas de preparación seguían pendientes. El usuario no sabía cuándo ejecutarlas. La carga de F3.5A y la de Workbench tienen controles propios.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, insertar este punto entre T22 y T23. Separar jugador, transporte, retornos y liberación.

**Capturas** · [Botones del resumen](evidence/uat-002/r2-entry.png) · [Fuente antes de abrir](evidence/uat-002/r2-sources.png) · [Fuente abierta y listado](evidence/uat-002/r2-list.png) · [Identidades en la barra](evidence/uat-002/r2-ids.png) · [Verificación ampliada](evidence/uat-002/r2-load.png) · [Contexto y vista táctica](evidence/uat-002/r2-clock.png) · [Reloj y botón de salto](evidence/uat-002/r2-go.png)

![Reloj y botón de salto](evidence/uat-002/r2-go.png)

> **Salida de R2** · Confirma cuatro claves compatibles en la carga actual, A, `Requested 28.600s`, XY 296 y Pose 740 con `Verified exact association`, `Paused` y `F3.5B.1 · Tactical View`. Si falta alguno, registra el bloqueo en R2.

<a id="t23"></a>

## T23 · Comprobar la entrada en Tactical View

**V03 · T23 · PENDING** · Sin observación escrita.

**Punto de partida** · R2 completo. Workbench en pausa, fase 4 P1, 2/3s, A, 28.600 s, XY 296 y Pose 740.

**Ruta** · R2 → F3.5B · Tactical Workbench → Perspective → F3.5B.1 · Tactical View

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Comprueba el encabezado de `F3.5B · Tactical Workbench`. | Aparecen fase 4, periodo 1, 2/3s y dbc-4aa6770cf81071d0. |
| 2 | Principal | Comprueba `Perspective`. | Está seleccionado `F3.5B.1 · Tactical View`. |
| 3 | Principal | Lee `Requested` bajo la cancha. | 28.600s con las dos asociaciones exactas, XY 296 y Pose 740. |
| 4 | Principal | Lee la línea bajo los botones de momentos. | Indica `Paused`. |

**Resultado inesperado** · Faltan datos de carga, figura otro instante o se solicita elegir un episodio.

**Restauración** · En pausa, conservar el pico de 28.600 s. Si se movió el reloj, usar Go to selected key moment. Si falta evidencia, repetir R2.

**Reproducción local** · El recorrido técnico llegó a A y al par exacto 296/740. El paso previo R2 no estaba marcado en V03. No consta intento humano.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, usar T23 como comprobación de salida de R2.

**Capturas** · [Contexto y vista táctica](evidence/uat-002/r2-clock.png) · [Reloj y botón de salto](evidence/uat-002/r2-go.png)

<a id="t24"></a>

## T24 · Localizar las capas de orientación

**V03 · T24 · PENDING** · Sin observación escrita.

**Punto de partida** · R2 completo. Workbench en pausa, fase 4 P1, 2/3s, A, 28.600 s, XY 296 y Pose 740.

**Ruta** · Perspective → F3.5B.2 · Orientation View → F3.5B.6 → Visual layers

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | En `Perspective` elige `F3.5B.2 · Orientation View`. | Se conserva el instante de 28.600 s. |
| 2 | Principal | Abre `F3.5B.6 · Player, region and visual layers` si está cerrado. | Se ve `Visual layers`. |
| 3 | Principal | Lee las etiquetas de `Visual layers`. | Se observan `shoulder`, `hip`, `axis` y `front`. |

**Resultado inesperado** · Cambia el reloj o se informa de orientación no disponible. Registrar el mensaje sin calcular. La orientación observada no permite inferir mirada, exploración visual ni éxito defensivo.

**Restauración** · En pausa, conservar el pico de 28.600 s. Si se movió el reloj, usar Go to selected key moment. Si falta evidencia, repetir R2.

**Reproducción local** · Se abrieron la perspectiva y las cuatro capas indicadas. Requiere Pose y evidencia compatible en ese instante. No consta prueba humana.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, enlazar R2 y distinguir capas de evidencia.

**Capturas** · [Capas de orientación](evidence/uat-002/t24.png)

<a id="t25"></a>

## T25 · Delimitar el tercio central

**V03 · T25 · PENDING** · Sin observación escrita.

**Punto de partida** · R2 completo. Workbench en pausa, fase 4 P1, 2/3s, A, 28.600 s, XY 296 y Pose 740.

**Ruta** · Perspective → F3.5B.3 · Regional Pose View → F3.5B.6 → Region preset

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Elige `F3.5B.3 · Regional Pose View` en `Perspective`. | Se muestra la perspectiva regional. |
| 2 | Principal | Abre `F3.5B.6 · Player, region and visual layers` si está cerrado. | Aparece `Region preset`. |
| 3 | Principal | En `Region preset` elige `Central third`. | Se lee el valor elegido. |
| 4 | Principal | Pulsa `Apply region preset`. | `Active region (source metres): (-17.5, -34.0, 17.5, 34.0)`. |
| 5 | Principal | Marca `Zoom to selected region` si está vacío. | La casilla queda marcada. |
| 6 | Principal | Pulsa `Reset zoom`. | Se conserva la región activa. Comprueba visualmente el cambio de encuadre. |
| 7 | Barra lateral | Si la barra está oculta, pulsa `Expand sidebar`. | Se ve la barra izquierda. |
| 8 | Barra lateral | Abre `SB.4 · Sources and executed results` si está cerrado. | Se ve `Metric population`. |
| 9 | Barra lateral | Comprueba `Metric population` en `SB.4 · Sources and executed results`. | Sigue en `outfield`. |
| 10 | Principal | Pulsa `Return to full pitch`. | Se quita la región. |

**Resultado inesperado** · Falta la región activa o se alteran el instante o la población.

**Restauración** · Usar Return to full pitch para retirar la región. En pausa, conservar el pico de 28.600 s. Si se movió el reloj, usar Go to selected key moment. Si falta evidencia, repetir R2.

**Reproducción local** · Después de Reset zoom se conservó Active region. En una pasada se vieron campos numéricos en cero. Al volver a aplicar Central third se verificaron los límites correctos. R2 pendiente en V03. La selección de región y la cámara son controles distintos.

**Código** · No se confirmó un fallo funcional. Queda por verificar la persistencia de los campos numéricos.

**Ajuste del guion** · Sí, separar selección, aplicación y zoom.

**Capturas** · [Límites del tercio central](evidence/uat-002/t25-bounds.png) · [Región activa](evidence/uat-002/t25-region.png)

<a id="t26"></a>

## T26 · Ver el jugador en 3D

**V03 · T26 · PENDING** · Sin observación escrita.

**Punto de partida** · R2 completo. Workbench en pausa, fase 4 P1, 2/3s, A, 28.600 s, XY 296 y Pose 740.

**Ruta** · Perspective → F3.5B.4 · Individual Analysis → F3.5B.6 → Workbench player

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | En `Perspective` elige `F3.5B.4 · Individual Analysis`. | Aparece la vista individual. |
| 2 | Principal | Abre `F3.5B.6 · Player, region and visual layers` si está cerrado. | Se ve `Workbench player`. |
| 3 | Principal | En `Workbench player` elige `Walid Shour · 287934`. | El selector indica Walid Shour. |
| 4 | Principal | En `Individual camera` elige `Oblique`. | Queda seleccionada la cámara oblicua. |
| 5 | Principal | Cierra `F3.5B.6 · Player, region and visual layers`. | `Selected player` indica Walid, Pose 740, 29/29 y `detected`. |
| 6 | Principal | En la prueba humana, arrastra la vista 3D. | El ángulo cambia y se mantienen jugador e instante. |

**Resultado inesperado** · Cambia el jugador o el reloj al rotar.

**Restauración** · En pausa, conservar el pico de 28.600 s. Si se movió el reloj, usar Go to selected key moment. Si falta evidencia, repetir R2.

**Reproducción local** · Se comprobó Walid en Pose 740. No se probó el arrastre. La respuesta de la cámara queda para validación humana.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, separar la cámara del punto R2.

**Capturas** · [Jugador individual](evidence/uat-002/t26.png) · [Fase, jugador y retorno](evidence/uat-002/t33-return.png)

<a id="t27"></a>

## T27 · Preparar la selección gráfica

**V03 · T27 · PENDING** · Sin observación escrita.

**Punto de partida** · R2 completo. Workbench en pausa, fase 4 P1, 2/3s, A, 28.600 s, XY 296 y Pose 740.

**Ruta** · F3.5B.1 · Tactical View → F3.5B.6 → Pitch selection mode

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | En `Perspective` elige `F3.5B.1 · Tactical View`. | Aparece la cancha 2D. |
| 2 | Principal | Abre `F3.5B.6 · Player, region and visual layers` si está cerrado. | Se ve `Pitch selection mode`. |
| 3 | Principal | En `Pitch selection mode` elige `Select player`. | El selector muestra el modo de jugador. |
| 4 | Principal | Cierra `F3.5B.6 · Player, region and visual layers`. | Queda visible la cancha. |
| 5 | Principal | En la prueba humana, dibuja un rectángulo pequeño alrededor de un solo marcador. | Tras la actualización se resalta el jugador seleccionado. |
| 6 | Principal | Vuelve a abrir `F3.5B.6 · Player, region and visual layers`. | `Workbench player` identifica el marcador seleccionado. |
| 7 | Principal | En `Workbench player` elige `Walid Shour · 287934`. | El selector confirma el jugador. |
| 8 | Principal | En `Pitch selection mode` elige `Select region`. | Se ve el modo de región. |
| 9 | Principal | Cierra `F3.5B.6 · Player, region and visual layers`. | La cancha queda accesible. |
| 10 | Principal | En la prueba humana, arrastra un rectángulo en la cancha. | Aparecen el contorno y `Active region (source metres)`. |
| 11 | Principal | Abre `F3.5B.6 · Player, region and visual layers` si está cerrado. | Aparece el botón de restauración. |
| 12 | Principal | Pulsa `Return to full pitch`. | Se quita la región. |

**Resultado inesperado** · Se elige un jugador arbitrario entre varios o cambia la población al delimitar la región.

**Restauración** · Return to full pitch y Walid Shour. En pausa, conservar el pico de 28.600 s. Si se movió el reloj, usar Go to selected key moment. Si falta evidencia, repetir R2.

**Reproducción local** · Se comprobaron ambos modos del selector. Los gestos se dejan para la prueba humana. Sin evidencia humana de un fallo gráfico. Un recuadro con varios puntos es ambiguo.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, separar cada gesto de la lectura posterior.

**Capturas** · [Modos de selección](evidence/uat-002/t27.png) · [Contexto y vista táctica](evidence/uat-002/r2-clock.png)

<a id="t28"></a>

## T28 · Avanzar un fotograma por perspectiva

**V03 · T28 · PENDING** · Sin observación escrita.

**Punto de partida** · R2 completo. Workbench en pausa, fase 4 P1, 2/3s, A, 28.600 s, XY 296 y Pose 740.

**Ruta** · Key moment → Perspective → Next frame → Requested

### Paso individual

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | En `Key moment` elige `[Derived] Representative peak · 28.6s · xy 296`. | El selector muestra el pico de A. |
| 2 | Principal | Pulsa `Go to selected key moment`. | `Requested 28.600s`. |
| 3 | Principal | En `Perspective` elige `F3.5B.4 · Individual Analysis`. | Aparece la vista individual. |
| 4 | Principal | Pulsa `Next frame` una vez. | `Requested 28.640s`, Pose 741 y XY `Unavailable observation`. |
| 5 | Principal | Pulsa `Go to selected key moment`. | Se restaura 28.600s. |

### Reproducción para la validación humana

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 6 | Principal | Para la prueba humana, elige `1.0` en `Playback speed`. | El selector marca 1.0. |
| 7 | Principal | Pulsa `Play`. | Se ve `Playing` y avanza el reloj. |
| 8 | Principal | Pulsa `Pause`. | Se ve `Paused`. |
| 9 | Principal | Pulsa `Go to selected key moment`. | Se recupera 28.600s. |
| 10 | Principal | Para la prueba humana, elige `4.0` en `Playback speed`. | El selector marca 4.0. |
| 11 | Principal | Pulsa `Play`. | Se ve `Playing` y avanza el reloj. |
| 12 | Principal | Pulsa `Pause`. | Se ve `Paused`. |
| 13 | Principal | Pulsa `Go to selected key moment`. | Se recupera 28.600s. |
| 14 | Principal | Devuelve `Playback speed` a `1.0`. | Se ve 1.0. |

### Paso táctico

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 15 | Principal | En `Perspective` elige `F3.5B.1 · Tactical View`. | El paso es 0.1 s. |
| 16 | Principal | Pulsa `Next frame` una vez. | `Requested 28.700s`, XY 297 y POSE `Unavailable observation`. |
| 17 | Principal | Pulsa `Go to selected key moment`. | Vuelven XY 296 y Pose 740. |

**Resultado inesperado** · Se rellena la fuente sin correspondencia o se usa el paso de la otra perspectiva.

**Restauración** · Pausa, velocidad 1.0 y pico original antes de T29.

**Reproducción local** · Se verificaron Pose 741 a 28.640s y XY 297 a 28.700s una vez actualizada cada perspectiva. Se dejan la velocidad y la fluidez para la prueba humana. La perspectiva activa determina el paso original. El otro producto puede carecer de observación exacta.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, reiniciar el pico antes de cada contraste.

**Capturas** · [Paso en Pose](evidence/uat-002/t28.png) · [Paso en XY](evidence/uat-002/t28-xy.png) · [Reloj y botón de salto](evidence/uat-002/r2-go.png)

<a id="t29"></a>

## T29 · Contrastar la ausencia de articulaciones

**V03 · T29 · PENDING** · Sin observación escrita.

**Punto de partida** · R2 completo. Workbench en pausa, fase 4 P1, 2/3s, A, 28.600 s, XY 296 y Pose 740.

**Ruta** · F3.5B.4 · Individual Analysis → F3.5B.6 → Workbench player → F3.5B.7 · Observation quality → Workspace → F2 → Explorer view → F2.2 → Back to Tactical Workbench

### Observación en Workbench

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | En `Perspective` elige `F3.5B.4 · Individual Analysis`. | Aparece la vista individual. |
| 2 | Principal | Abre `F3.5B.6 · Player, region and visual layers` si está cerrado. | Se ve `Workbench player`. |
| 3 | Principal | Elige `M. Freke · 50999` en `Workbench player`. | `Selected player` indica Pose 740, 0/29 y `extrapolated`. |
| 4 | Principal | Expande `F3.5B.7 · Observation quality`. | Se ofrece el detalle de calidad de la observación. |
| 5 | Principal | Elige `Walid Shour · 287934` en `Workbench player`. | Mismo fotograma, 29/29 y `detected`. El aviso global puede persistir. |

### Contraste con el explorador de Pose

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 6 | Barra lateral | Si está oculta, pulsa `Expand sidebar`. | Aparece `Workspace` en la barra. |
| 7 | Barra lateral | En `Workspace` elige `F2 · Match Replay, Body Pose & Tactical Explorer`. | Se abre F2. Al salir de la vista compacta, la navegación vuelve al contenido principal. |
| 8 | Principal | En `Explorer view` elige `F2.2 · Body Pose Explorer — F2.2`. | Se ve `Body Pose source`. |
| 9 | Principal | Elige `full` en `Body Pose source`. | La fuente seleccionada es full. |
| 10 | Principal | Si falta la vista y la fuente ya está preparada, pulsa `Open prepared Body Pose`. | Se muestra `Pose view`. Si la fuente no está preparada, detén el contraste. |
| 11 | Principal | En `Pose view` elige `F2.2.1 · Player skeleton (3D)`. | Aparece `Individual player`. |
| 12 | Principal | En `Individual player` elige `M. Freke · #1 · 50999`. | El selector muestra a Freke. |
| 13 | Principal | Escribe 740 en `Original pose frame`. | El campo indica 740. |
| 14 | Principal | Pulsa `Go to pose frame`. | En Pose 740, Freke tiene 0/29 articulaciones. |
| 15 | Principal | En `Individual player` elige `Walid Shour · #8 · 287934`. | Se ven 29/29 en el mismo fotograma. |
| 16 | Principal | Pulsa `Back to Tactical Workbench`. | Se recupera la vista de Workbench con Walid en 28.600 s. |

**Resultado inesperado** · Se inventa un esqueleto o se confunde el aviso global con la ausencia individual.

**Restauración** · Dejar seleccionado a Walid en ambas vistas. Volver con Back to Tactical Workbench.

**Reproducción local** · Se observó Freke con 0/29 y Walid con 29/29 en Workbench y en la pasada previa de F2.2. El aviso global no determina la observación del jugador individual.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, separar el contraste en F2.2 de la preparación R2.

**Capturas** · [Freke en Pose 740](evidence/uat-002/t29.png) · [Jugador individual](evidence/uat-002/t26.png)

<a id="t32-1"></a>

## T32.1 · Fase 4 con 0/3. Compatibilidad parcial

**V03 · T32 · FAIL**

Observación humana — «¿Dónde se encuentra Phase 50 · P1 · 09:02.8 · defending_transition | 0 | 2 | 3 | 2cb038be6be5?»

**Punto de partida** · T21 completado en F3.5A, fase 4 P1, 2/3s, cuatro cargas compatibles, equipo 1802, outfield y candidato None. Si vienes de Workbench, usa Back to Defensive Episode Intelligence. Si se perdió la carga, restaura T21 primero.

**Ruta** · F3.5A → Open Tactical Episode Explorer → F2.3 → Seconds before → Open Defensive Episode Intelligence → List saved episode results → F3.5A.7

Mantén separadas la selección actual, la decisión del listado y la última carga válida. Si falta el botón de regreso a la ficha, restablece [R0](#r0) y [R1](#t21).

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Pulsa `Open Tactical Episode Explorer` en la fila de destinos de F3.5A. | Aparece `F2.3 · Tactical Episode Explorer — F2.3`. La ficha publica la selección de la última carga verificada. |
| 2 | Principal | Comprueba `Select episode` bajo la tabla de `F2.3.2 · Official SkillCorner Phases`. | Figura `Phase 4 · P1 · 00:27.1 · defending_transition`. |
| 3 | Principal | En `F2.3.3 · Episode Summary` cambia solo `Seconds before` a `0`. | `Selected locally` indica 0/3s y `Shared context differs` conserva la fase 4 con 2/3s. |
| 4 | Principal | Pulsa `Open Defensive Episode Intelligence` debajo del gráfico del episodio. | El encabezado actual de F3.5A indica fase 4 y 0/3s. La verificación anterior puede seguir en 2/3s. |
| 5 | Principal | Pulsa `List saved episode results`. | Se muestra `Preliminary listing` para el contexto actual. |
| 6 | Principal | Despliega `F3.5A.7 · Choose executed configurations` si está cerrado. | Se ve `Shape executed result`. |
| 7 | Principal | En `Shape executed result` elige `2cb038be6be5`. | Se lee `Partially compatible result` y debajo `Different interval`. Deja este listado sin cargar. |

**Resultado inesperado** · La ficha sigue indicando 2/3 en el encabezado actual, o se carga una variante parcial.

**Restauración** · No cargar. Pasar a T32.2 o restaurar en T32.3.

**Reproducción local** · Shape 2cb038be6be5 seguía elegible con Partially compatible result y Different interval. Se acorta el inicio de la ventana, pero se conserva la intersección temporal.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, distinguir cada margen y separar el listado de la carga.

**Capturas** · [Cambio local a 0/3](evidence/uat-002/t32-local.png) · [Compatibilidad parcial](evidence/uat-002/t32-partial.png)

<a id="t32-2"></a>

## T32.2 · Fase 50 con 2/3. Resultado incompatible

**V03 · T32 · FAIL**

Observación humana — «¿Dónde se encuentra Phase 50 · P1 · 09:02.8 · defending_transition | 0 | 2 | 3 | 2cb038be6be5?»

**Punto de partida** · T32.1 sin cargar. La evidencia validada sigue siendo la fase 4 con 2/3.

**Ruta** · F3.5A → Open Tactical Episode Explorer → F2.3 → Seconds before → Seconds after → Select episode → Open Defensive Episode Intelligence → List saved episode results → F3.5A.7

La fase 50 está en el mismo selector que la fase 4. Los márgenes y el ID de Shape son campos independientes. La tabla de rechazos está en la ficha F3.5A.

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Pulsa `Open Tactical Episode Explorer` en la fila de destinos de F3.5A. | Aparece `F2.3 · Tactical Episode Explorer — F2.3`. La ficha publica la selección de la última carga verificada. |
| 2 | Principal | En `Quick filter` deja `Defensive transitions (2)`. | Las fases 4 y 50 aparecen en la tabla. Si faltan, revisa los filtros de R0. |
| 3 | Principal | En `Seconds before` elige `2`. | El margen anterior es 2 s. |
| 4 | Principal | En `Seconds after` deja `3`. | El margen posterior es 3 s. |
| 5 | Principal | En `Select episode` elige `Phase 50 · P1 · 09:02.8 · defending_transition`. | Se ve `1925299:p1:phase50:row51` en el resumen local. |
| 6 | Principal | Pulsa `Open Defensive Episode Intelligence`. | El encabezado indica fase 50, P1, XY [5438, 5549) y márgenes 2/3s. |
| 7 | Principal | Pulsa `List saved episode results`. | Se muestra `Preliminary listing` para el contexto actual. |
| 8 | Principal | Despliega `F3.5A.7 · Choose executed configurations` si está cerrado. | Se ve `Shape executed result`. |
| 9 | Principal | Abre `Shape executed result`. | El prefijo `2cb038be6be5` queda fuera de las opciones. |
| 10 | Principal | Pulsa Esc. | Se cierra la lista sin cambiar la selección. |
| 11 | Principal | Busca `2cb038be6be5` en la tabla debajo del selector de Shape. | La fila de rechazo indica `Incompatible result`. Para esta carga previa aparece también `Previously loaded ID`. |
| 12 | Principal | Lee `Decision and reasons` en esa fila. | Aparecen `No authorized temporal intersection` y `Official episode identity differs`. No cargues resultados. |

**Resultado inesperado** · La clave anterior es elegible en fase 50 o se toma otra clave como si fuera el mismo análisis.

**Restauración** · Dejar los rechazos sin cargar y seguir con T32.3.

**Reproducción local** · Se localizó la fase 50 y se comprobó que la clave de la fase 4 está rechazada y excluida del selector. V03 juntaba fase, márgenes y clave. Son campos separados y la clave rechazada está en una tabla de otra vista.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, buscar la fase en F2.3 y el motivo en F3.5A.

**Capturas** · [Fase 50 en el catálogo](evidence/uat-002/t32-choice.png) · [Rechazo y motivos](evidence/uat-002/t32-phase50.png)

![Fase 50 en el catálogo](evidence/uat-002/t32-choice.png)

<a id="t32-3"></a>

## T32.3 · Restaurar fase 4 con 2/3 y validar la carga

**V03 · T32 · FAIL**

Observación humana — «¿Dónde se encuentra Phase 50 · P1 · 09:02.8 · defending_transition | 0 | 2 | 3 | 2cb038be6be5?»

**Punto de partida** · F3.5A después de T32.2, sin aplicar otra carga.

**Ruta** · F3.5A → Open Tactical Episode Explorer → F2.3 → Select episode → Open Defensive Episode Intelligence → List saved episode results → F3.5A.7 → Load selected episode results

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Pulsa `Open Tactical Episode Explorer` en la fila de destinos de F3.5A. | Aparece `F2.3 · Tactical Episode Explorer — F2.3`. La ficha publica la selección de la última carga verificada. |
| 2 | Principal | En `Select episode` elige `Phase 4 · P1 · 00:27.1 · defending_transition`. | Vuelve `1925299:p1:phase4:row5`. |
| 3 | Principal | En `Seconds before` elige `2`. | El margen anterior es 2 s. |
| 4 | Principal | En `Seconds after` deja `3`. | El margen posterior es 3 s. |
| 5 | Principal | Pulsa `Open Defensive Episode Intelligence` en el resumen de F2.3. | Se abre `F3.5A · Defensive Episode Intelligence` con fase 4, P1 y 2/3s. |
| 6 | Principal | En `Episode analyzed team` elige `Brisbane Roar FC`. | El contexto indica `1802`. |
| 7 | Principal | En `XY population context` elige `outfield`. | El contexto indica `XY population outfield`. |
| 8 | Principal | Comprueba el contexto de fuentes. | Se ven `84b3ca20f03d/b6f0bd038468`, `1925299:p1:phase4:row5`, XY [281, 435), 2/3s, revisión de tracking `4340d2745728` y Pose `a62e1ec1e3b8`. |
| 9 | Principal | Pulsa `List saved episode results`. | Se ve `Preliminary listing`. |
| 10 | Principal | Despliega `F3.5A.7 · Choose executed configurations` si está cerrado. | Hay cuatro selectores de resultados. |
| 11 | Principal | En `Shape executed result` elige el prefijo `2cb038be6be5`. | El valor comienza por `2cb038be6be5` y corresponde a `Compatible result available`. |
| 12 | Principal | En `Breakdown executed result` elige el prefijo `e98a877b01ae`. | El valor comienza por `e98a877b01ae` y corresponde a `Compatible result available`. |
| 13 | Principal | En `Recovery executed result` elige el prefijo `f44726194d69`. | El valor comienza por `f44726194d69` y corresponde a `Compatible result available`. |
| 14 | Principal | En `Readiness executed result` elige el prefijo `aaf8d81d94c1`. | `aaf8d81d94c1` con `Compatible result available`, ancla `official_phase_start xy 281`, 2.0/3.0s y `full`. |
| 15 | Principal | Deja `Episode candidate context` sin candidato (`None`). | La carga no se limita a un candidato. |
| 16 | Principal | Pulsa `Load selected episode results`. | `Load verification` indica fase 4, P1, 2/3s, 1802 y outfield. |
| 17 | Principal | Compara las cuatro filas con las claves de referencia. | Cada `Full ID` coincide y cada decisión dice `Compatible result available`. |

**Resultado inesperado** · Falta alguna de las cuatro filas o permanece un aviso de controles distintos de la carga.

**Restauración** · Dejar R1 en fase 4 con 2/3 y Eco.

**Reproducción local** · Cuatro decisiones compatibles tras elegir de nuevo las identidades y cargar. Volver a un intervalo no garantiza que los selectores conserven la elección.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, exigir una verificación nueva al restaurar.

**Capturas** · [Restauración de R1](evidence/uat-002/t32-restore.png)

<a id="t33"></a>

## T33 · Leer la fase activa y volver al origen

**V03 · T33 · FAIL**

Observación humana — «¿Dónde encuentr phase 4 P1,?»

**Punto de partida** · T32.3 completado. Para la ruta principal se necesita el Workbench de R2 abierto desde F2.3. Si se perdió, repetir R2. Los pasos finales describen la segunda entrada desde F3.5A.

**Ruta** · F3.5B → Return to origin → F2.3 → Back to Tactical Workbench → Open Shape controls / Open Breakdown controls / Open Recovery controls / Open Readiness controls → Back to Tactical Workbench tras cada visita → Back to Defensive Episode Intelligence → Open Tactical Workbench → Return to origin → F3.5A → Back to Tactical Workbench

`Back to Tactical Workbench` recupera el modelo anterior. `Open Tactical Workbench` registra una entrada nueva. Para revisar la segunda ruta hace falta una ficha F3.5A con la carga de T21. Si solo se ejecutó R2, termina en el paso 24.

### Registrar el contexto de Workbench

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Desde T32.3 pulsa `Back to Tactical Workbench` para recuperar la sesión de R2. | Vuelve la sesión de R2. Si ya la restableciste desde el catálogo, empieza en el paso 2. |
| 2 | Principal | Verifica el reloj bajo la cancha. | `Requested 28.600s` y asociaciones exactas con XY 296 y Pose 740. |
| 3 | Principal | En `Perspective` elige `F3.5B.4 · Individual Analysis`. | Aparece la vista individual. |
| 4 | Principal | Abre `F3.5B.6 · Player, region and visual layers` si está cerrado. | Se ve `Workbench player`. |
| 5 | Principal | En `Workbench player` elige `Walid Shour · 287934`. | El selector indica Walid Shour. |
| 6 | Principal | Cierra `F3.5B.6 · Player, region and visual layers`. | `Selected player` identifica a Walid en Pose 740 y 28.600s. |
| 7 | Principal | Anota la línea bajo `F3.5B · Tactical Workbench`, encima de `Key moment`. | `Match 1925299 · period 1 · phase 4 · margins 2/3s · candidate dbc-4aa6770cf81071d0`. P1 equivale a `period 1`. |
| 8 | Barra lateral | Si la barra está oculta, pulsa `Expand sidebar`. | La barra queda visible a la izquierda. |
| 9 | Barra lateral | Despliega `SB.4 · Sources and executed results` si está cerrado. | Se ven los controles de fuentes. |
| 10 | Barra lateral | Verifica `Displayed candidate` al final de SB.4. | Figura `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`. |

### Volver al catálogo y regresar

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 11 | Barra lateral | Localiza `Return to origin`. | Está debajo de `Open selected Workbench episode`, fuera de SB.4. |
| 12 | Barra lateral | Pulsa `Return to origin`. | Aparece F2.3 porque la entrada de R2 fue desde el resumen. |
| 13 | Principal | Pulsa `Back to Tactical Workbench` en la parte superior. | Vuelven la fase 4, 2/3, A, Walid, `F3.5B.4 · Individual Analysis` y 28.600s. |

### Visitar los cuatro motores

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 14 | Barra lateral | Expande `SB.4 · Sources and executed results` si está cerrado. | Se ven `Open Shape controls`, `Open Breakdown controls` y `Open Recovery controls` al final del bloque. |
| 15 | Barra lateral | Pulsa `Open Shape controls`. | Se abre `F3.1 · Defensive Shape`. El motor puede conservar sus propios selectores. |
| 16 | Principal | Pulsa `Back to Tactical Workbench` en la parte superior. | Vuelven la fase 4, 2/3, A, Walid, `F3.5B.4 · Individual Analysis` y 28.600s. |
| 17 | Barra lateral | Expande `SB.4 · Sources and executed results` si está cerrado. | Se ven `Open Shape controls`, `Open Breakdown controls` y `Open Recovery controls` al final del bloque. |
| 18 | Barra lateral | Pulsa `Open Breakdown controls`. | Se abre `F3.2 · Defensive Breakdown`. El motor puede conservar sus propios selectores. |
| 19 | Principal | Pulsa `Back to Tactical Workbench` en la parte superior. | Vuelven la fase 4, 2/3, A, Walid, `F3.5B.4 · Individual Analysis` y 28.600s. |
| 20 | Barra lateral | Expande `SB.4 · Sources and executed results` si está cerrado. | Se ven `Open Shape controls`, `Open Breakdown controls` y `Open Recovery controls` al final del bloque. |
| 21 | Barra lateral | Pulsa `Open Recovery controls`. | Se abre `F3.3 · Defensive Recovery`. El motor puede conservar sus propios selectores. |
| 22 | Principal | Pulsa `Back to Tactical Workbench` en la parte superior. | Vuelven la fase 4, 2/3, A, Walid, `F3.5B.4 · Individual Analysis` y 28.600s. |
| 23 | Barra lateral | Pulsa `Open Readiness controls` encima de SB.4. | Se abre `F3.4 · Defensive Readiness`. El motor puede conservar sus propios selectores. |
| 24 | Principal | Pulsa `Back to Tactical Workbench` en la parte superior. | Vuelven la fase 4, 2/3, A, Walid, `F3.5B.4 · Individual Analysis` y 28.600s. |

### Repetir con la ficha como origen

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 25 | Principal | Para la segunda ruta, pulsa `Back to Defensive Episode Intelligence`. | Vuelve F3.5A con su carga histórica. |
| 26 | Principal | Pulsa `Open Tactical Workbench` en F3.5A. | Se registra F3.5A como origen. Pueden cambiar el candidato y el jugador al entrar de nuevo. |
| 27 | Barra lateral | Despliega `SB.4 · Sources and executed results` si está cerrado. | La carga transferida aparece en `Load verification`. Puede faltar el listado local. Si falta la carga, detén esta ruta. |
| 28 | Barra lateral | En `Displayed candidate` elige `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`. | La línea bajo el título principal termina en `candidate dbc-4aa6770cf81071d0`. |
| 29 | Principal | En `Key moment` elige `[Derived] Representative peak · 28.6s · xy 296`. | El campo muestra el pico. La selección ya puede mover el reloj. |
| 30 | Principal | Pulsa `Go to selected key moment`. | Bajo la cancha se lee `Requested 28.600s`. El transporte indica `Paused`. |
| 31 | Principal | En `Perspective` elige `F3.5B.4 · Individual Analysis`. | Aparece la vista individual. |
| 32 | Principal | Abre `F3.5B.6 · Player, region and visual layers` si está cerrado. | Se ve `Workbench player`. |
| 33 | Principal | En `Workbench player` elige `Walid Shour · 287934`. | El selector indica Walid Shour. |
| 34 | Principal | Cierra `F3.5B.6 · Player, region and visual layers`. | `Selected player` identifica a Walid en Pose 740 y 28.600s. |
| 35 | Principal | Anota la línea bajo `F3.5B · Tactical Workbench`, encima de `Key moment`. | `Match 1925299 · period 1 · phase 4 · margins 2/3s · candidate dbc-4aa6770cf81071d0`. P1 equivale a `period 1`. |
| 36 | Barra lateral | Pulsa `Return to origin`. | Aparece F3.5A porque la segunda entrada fue desde la ficha. |
| 37 | Principal | Pulsa `Back to Tactical Workbench` en la parte superior. | Vuelven la fase 4, 2/3, A, Walid, `F3.5B.4 · Individual Analysis` y 28.600s. |

**Resultado inesperado** · El retorno al origen equivocado o la pérdida de candidato, jugador, perspectiva o tiempo en el Workbench recuperado.

**Restauración** · Workbench en pausa, A, Walid, Individual Analysis y 28.600s. Conservar R2 para T35.

**Reproducción local** · Con entrada desde F2.3 se volvió al catálogo. Con entrada desde F3.5A se volvió a la ficha. Se verificaron también los cuatro retornos de motor. El periodo y la fase se muestran como texto de solo lectura. Una nueva apertura puede restablecer selecciones distintas de las guardadas en Workbench.

**Código** · No para la navegación. Conviene distinguir el listado local de la carga transferida en SB.4.

**Ajuste del guion** · Sí, identificar el origen y separar el indicador de los botones.

**Capturas** · [Fase, jugador y retorno](evidence/uat-002/t33-return.png) · [Regreso al catálogo](evidence/uat-002/t33-origin.png) · [Regreso a la ficha](evidence/uat-002/t33-intel.png) · [Workbench recuperado](evidence/uat-002/t33-intel-back.png) · [Aviso y carga simultáneos](evidence/uat-002/t33-both.png) · [Cuatro decisiones ampliadas](evidence/uat-002/t33-full.png) · [Contexto y vista táctica](evidence/uat-002/r2-clock.png)

<a id="t35"></a>

## T35 · Liberar referencias y reabrir

**V03 · T35 · FAIL**

Observación humana — «¿Dónde está release workbench episode?»

**Punto de partida** · T33 restaurado, fase 4 P1, 2/3s, candidato A, Walid y 28.600s. Esperar el fin de la actualización.

**Ruta** · F3.5B → Show contextual analytics → Workbench exports and measurements → Release Workbench references → Open selected Workbench episode → SB.4

El título visible es `Workbench exports and measurements`, sin prefijo numérico. Para volver a cargar, usa las [claves completas](#claves).

### Liberar y comprobar el efecto

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 1 | Principal | Si ves `Playing`, pulsa `Pause`. | Se lee `Paused`. |
| 2 | Principal | Desplázate hasta el final del contenido principal, debajo de `Show contextual analytics`. | Se ve `Workbench exports and measurements` sin prefijo numérico. El interruptor puede quedar apagado. |
| 3 | Principal | Expande `Workbench exports and measurements`. | Se ven `Export Workbench snapshot`, una tabla de mediciones y, al final, `Release Workbench references`. |
| 4 | Principal | Pulsa una sola vez `Release Workbench references`. | La fase y los márgenes siguen visibles. El pico deja de estar disponible en `Key moment`. El candidato puede seguir escrito en el encabezado. |
| 5 | Barra lateral | Si está oculta, pulsa `Expand sidebar`. | La barra izquierda queda visible. |
| 6 | Barra lateral | Despliega `SB.4 · Sources and executed results` si está cerrado. | Se ven los controles de fuentes. |
| 7 | Barra lateral | Revisa la parte inferior de `SB.4 · Sources and executed results`. | Desaparecen `Load verification` y `Displayed candidate`. Un listado previo puede seguir visible. |

### Reabrir el episodio y las fuentes

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 8 | Barra lateral | Pulsa `Open selected Workbench episode` fuera de SB.4. | Reaparece la fase 4 con 2/3s. Se observó `candidate None`, `Requested 25.100s` y la ausencia de selectores de resultados hasta listar. |
| 9 | Barra lateral | Si la barra está oculta, pulsa `Expand sidebar` (doble flecha superior izquierda). | Se ve `Open selected Workbench episode`. La rueda sobre esta barra desplaza sus propios controles. |
| 10 | Barra lateral | Despliega `SB.4 · Sources and executed results` si está cerrado. | Aparece `Workbench Body Pose source`. |
| 11 | Barra lateral | En `Workbench Body Pose source` elige `full`. | El selector indica `full`. La selección por sí sola no abre la fuente. |
| 12 | Barra lateral | Pulsa `Open existing Pose window`. | `Source revisions` incluye `pose a62e1ec1e3b8`. La fuente puede estar abierta desde antes de liberar. |
| 13 | Barra lateral | En `Metric population` elige `outfield`. | Se ve `Team Brisbane Roar FC (1802) · XY population outfield`. |

### Volver a listar y cargar

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 14 | Barra lateral | Pulsa `List existing Workbench results`. | Aparece `Preliminary listing`. Los cuatro selectores están repartidos entre las tablas de rechazos. |
| 15 | Barra lateral | En `Shape Workbench result` elige el prefijo `2cb038be6be5`. | El valor comienza por `2cb038be6be5` y corresponde a `Compatible result available`. |
| 16 | Barra lateral | En `Breakdown Workbench result` elige el prefijo `e98a877b01ae`. | El valor comienza por `e98a877b01ae` y corresponde a `Compatible result available`. |
| 17 | Barra lateral | En `Recovery Workbench result` elige el prefijo `f44726194d69`. | El valor comienza por `f44726194d69` y corresponde a `Compatible result available`. |
| 18 | Barra lateral | En `Readiness Workbench result` elige el prefijo `aaf8d81d94c1`. | El valor comienza por `aaf8d81d94c1` y corresponde a `Compatible result available`. |
| 19 | Barra lateral | Pulsa `Load chosen Workbench evidence` después de Readiness. | Aparece `Load verification` con fase 4, P1, 2/3s, equipo 1802 y outfield. |
| 20 | Barra lateral | Pasa el puntero sobre la tabla de `Load verification`. | Se muestran los iconos de la tabla. |
| 21 | Barra lateral | Pulsa el icono `Fullscreen` de esa tabla. | Se pueden leer `Dimension`, `ID`, `Decision and reasons` y `Full ID`. |
| 22 | Barra lateral | Comprueba las cuatro filas frente a las claves de referencia. | Los cuatro prefijos y las claves completas coinciden. Todas indican `Compatible result available`. |
| 23 | Barra lateral | Pulsa Esc. | Vuelve la barra con `Displayed candidate` debajo de la tabla. |

### Restaurar candidato, instante y jugador

| Paso | Ubicación | Acción | Resultado observable |
| ---: | --- | --- | --- |
| 24 | Barra lateral | En `Displayed candidate` elige `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`. | La línea bajo el título principal termina en `candidate dbc-4aa6770cf81071d0`. |
| 25 | Principal | En `Key moment` elige `[Derived] Representative peak · 28.6s · xy 296`. | El campo muestra el pico. La selección ya puede mover el reloj. |
| 26 | Principal | Baja hasta debajo de `Shared timeline (seconds)`. | Se ve `Go to selected key moment` en la fila de botones. |
| 27 | Principal | Pulsa `Go to selected key moment`. | Bajo la cancha se lee `Requested 28.600s`. El transporte indica `Paused`. |
| 28 | Principal | Lee el valor XY en la línea `Requested`. | Aparece `Verified exact association / frame 296`. |
| 29 | Principal | Lee el valor POSE en la misma línea. | Aparece `Verified exact association / frame 740`. |
| 30 | Principal | En `Perspective` deja seleccionado `F3.5B.1 · Tactical View`. | La cancha 2D aparece con el mismo reloj y el candidato A. |
| 31 | Principal | En `Perspective` elige `F3.5B.4 · Individual Analysis`. | Aparece la vista individual. |
| 32 | Principal | Abre `F3.5B.6 · Player, region and visual layers` si está cerrado. | Se ve `Workbench player`. |
| 33 | Principal | En `Workbench player` elige `Walid Shour · 287934`. | El selector indica Walid Shour. |
| 34 | Principal | Cierra `F3.5B.6 · Player, region and visual layers`. | `Selected player` identifica a Walid en Pose 740 y 28.600s. |

**Resultado inesperado** · Pérdida de la fase, evidencia aún validada después de liberar o imposibilidad de recargar tras listar.

**Restauración** · A, 28.600s, Walid e Individual Analysis. No ejecutar exportaciones.

**Reproducción local** · Se liberó la evidencia. La fase siguió disponible. Tras reabrir, listar y volver a cargar se verificaron las cuatro claves y se restauró Walid. El botón está en el contenido principal. El listado puede seguir inmediatamente después de liberar. Desapareció al reabrir el modelo.

**Código** · No se confirmó necesidad de corregir código.

**Ajuste del guion** · Sí, corregir nombre y ubicación. Separar el estado tras liberar del estado tras reabrir.

**Capturas** · [Ubicación del botón de liberación](evidence/uat-002/t35-release.png) · [Tras liberar](evidence/uat-002/t35-after.png) · [Tras reabrir](evidence/uat-002/t35-reopen.png) · [Nueva carga](evidence/uat-002/t35-load.png) · [Jugador y reloj restaurados](evidence/uat-002/t35-restored.png)

![Ubicación del botón de liberación](evidence/uat-002/t35-release.png)
