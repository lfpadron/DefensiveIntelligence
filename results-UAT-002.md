# UAT-002 · Navegación y preparación del espacio de trabajo

**Resultado del diagnóstico** · Los paneles de Breakdown y Recovery aparecieron en la secuencia V03 con resultados históricos. En Shape, `Timeline metrics` respondió con la capa activa y se deshabilitó al dejarla sin opciones. No se confirmó un defecto funcional que explique los FAIL o el BLOCKED humanos. Sí se localizaron dificultades de navegación, un caso sin explicación de resultado ausente y dos mensajes que pueden parecer contradictorios en Workbench.

**Cambio prioritario para V04** · Situar [R2 inmediatamente antes de T23](docs/uat-002-manual-validation-reference.md#r2). Comprobar el pico de A a **28.600 s**, con XY 296 y Pose 740, en pausa y en vista táctica. Conservar los estados humanos hasta la revalidación.

[Guía de pasos y capturas](docs/uat-002-manual-validation-reference.md) · [Matriz de hallazgos para V04](docs/uat-002-findings.csv) · [Evidencia local](docs/evidence/uat-002/)

## Punto de partida y alcance

Leí en modo de solo lectura `Defensive_Intelligence_Guion_Validacion_V03_lfp.xlsx`. La hoja `Guion de pruebas` contiene 37 casos. Sus columnas O y P son la referencia de estado y observación.

| Estado humano | Total | Alcance |
| --- | ---: | --- |
| PASS | 22 | Se preservan, incluidos T12, T20, T21 y T31 (SCI-008). |
| FAIL | 7 | T16, T17, T18, T19, T32, T33 y T35. |
| BLOCKED | 1 | T22. |
| PENDING | 7 | T23–T29. Sin veredicto humano. |

En `Preparación R0-R2`, las filas 2–6 de R0 y 7–11 de R1 figuran como `Done`. Las cinco de R2 (12–16) figuran como `PENDING`, sin notas. Las referencias de identidad de R1 (17–20) tienen también `PENDING` en su propia columna. La aclaración de que no se entendió cuándo ejecutar R2 procede de la solicitud. No se agregó como observación del libro ni se usó para atribuir una causa a cada prueba pendiente.

El CSV contiene 23 recorridos, con su hoja y fila de origen. La guía y el CSV comparten la misma numeración de acciones y resultados dentro de cada recorrido. Las tres filas T32.x reproducen la misma observación de T32. Para contar pruebas se usa el ID original de `Guion de pruebas`, excluyendo preparaciones y sin duplicar T32. Los pasos de la guía son insumos para la siguiente validación, incluidos gestos humanos aún pendientes.

### Reproducción local

Base `9a794d455b6a7637da6357acf58718864bf32fa0`, árbol inicialmente limpio. Streamlit 1.67.0, Chrome 158.0.8127.109 con Playwright, servidor local aislado, sesión de navegador nueva y datos locales de SkillCorner Open Data. No se inyectaron modelos, selecciones ni resultados en la sesión. Conservé la misma sesión durante el recorrido principal.

1. Seleccioné el partido 1925299, perfil `Eco` y catálogo de fases oficiales `84b3ca20f03d/b6f0bd038468`. Pasé por F2.3, la entrada directa a F3 sin episodio compartido, la publicación a Match Replay, la discrepancia local 0/3 y la restauración 2/3. Probé transporte y capas de Replay y abrí Pose `full` ya preparado. Revisé el fotograma 740 con ambos jugadores y el avance en movimiento.
2. Desde el catálogo seguí **T21 → T14 → T15 → T16 → T17 → T18 → T19 → T20 → T22**. Entré a los motores con los botones de la ficha y volví con `Back to Defensive Episode Intelligence`. La selección de R1 fue `Episode candidate context` en `None`. Las pruebas negativas se distinguieron de la entrada inicial.
3. Volví al resumen de F2.3 para R2. Comprobé los controles de T23–T29 de forma acotada, las tres situaciones de T32, los dos orígenes y cuatro motores de T33, y la liberación, reapertura y nueva carga de T35. El cambio deliberado de modo en Breakdown se hizo después del recorrido de referencia.

Contexto verificado en [T21](docs/evidence/uat-002/t21.png) y [al volver de Shape](docs/evidence/uat-002/t15-back.png) · `1925299:p1:phase4:row5`, periodo 1, 00:27.1–00:42.5, XY `[281, 435)`, 2 s antes y 3 s después. Equipo `Brisbane Roar FC` (1802), población XY `outfield`, revisiones de tracking `4340d2745728` y Pose `a62e1ec1e3b8`. En la ventana de 25.100 a 45.500 s, [las mediciones de Workbench](docs/evidence/uat-002/t35-release.png) registraron **204 filas XY y 510 filas Pose**. Son conteos verificados de esa ventana indexada. No se extrapolan a todo el partido ni se deducen de previsualizaciones.

| Dimensión | Prefijo del selector | Full ID en Load verification |
| --- | --- | --- |
| Shape | `2cb038be6be5` | `2cb038be6be552d3171ca03f8f35a19a4107c5e3b227e4ed30e0862d120dbf74` |
| Breakdown | `e98a877b01ae` | `e98a877b01aecf4199ca197e7c8d94aa2e4ea88af0adf431d45b4ad2aca33a4f` |
| Recovery | `f44726194d69` | `f44726194d69de625490c020a1177dab6afa9a543c3925c7cb64edc67cf63097` |
| Readiness | `aaf8d81d94c1` | `aaf8d81d94c1ba7493d91be2edb018f03654a3357e723a9065dc55bfac36691b` |

Las cuatro filas indicaron `Compatible result available`. `Preliminary listing` muestra la evaluación preliminar de identidades. `Load verification` corresponde a las claves realmente cargadas y su contexto. En [la ficha](src/defensive_intelligence/intelligence_ui.py#L51-L143), el encabezado actual puede avanzar a otra fase y la tabla de carga conservar el contexto anterior.

## DIAG-005 · T16 y T17

**Dónde está** · En el contenido principal de F3.2, después del formulario que termina en `Detect breakdown candidates`, baja por `F3.2.7 · Executed analysis`, los filtros, la tabla, la selección de candidato, sus márgenes y los destinos. Justo después de `Back to Tactical Episode Explorer` aparece **`Breakdown panel`**. El primer segmento es `F3.2.1 · Timeline and space`. Ya estaba activo. Con una ventana de 1460 × 900 y la barra abierta, el rótulo se situó a unos 2856 px del inicio y la opción a 2888 px. Con la barra cerrada, el rótulo quedó a 2742 px. En ambos casos hubo que desplazarse. Las alturas dependen del diseño y del estado.

[Página completa de F3.2](docs/evidence/uat-002/t16-full.png) · [Resultado y filtros](docs/evidence/uat-002/t16-results.png) · [Selector A/B](docs/evidence/uat-002/t16-options.png) · [Recorte del panel](docs/evidence/uat-002/t16-panel.png) · [Guía T16](docs/uat-002-manual-validation-reference.md#t16)

**Efecto de T14 y T15** · La visita anterior a Shape sin selección compartida dejó `User-selected team`. Con el mismo club, la configuración difería y [se veía el aviso](docs/evidence/uat-002/t14-mode.png). Restablecer `Phase defending team` mostró `Shape panel` sin calcular. En [F3.1.3](docs/evidence/uat-002/t15.png), `Frame position` 20 correspondió a XY 281, pues la posición 0 era XY 261. Alterné las cuatro poblaciones y restauré `Full team`. Ninguna de estas acciones retiró la carga de F3.5A ni alteró el modo de F3.2. [Shape](src/defensive_intelligence/shape_ui.py#L87-L148) usa su propio modo, cursor y población de presentación. La comprobación al regresar conservó las cuatro claves, 2/3 y `outfield`.

**Transferencia** · [La navegación de F3.5A](src/defensive_intelligence/intelligence_navigation.py#L14-L85) vuelve a compartir la selección de la carga. `Open Defensive Breakdown` recupera el análisis compatible `e98a877b01ae` por su clave, o reutiliza el mismo resultado si ya estaba abierto. En F3.2 se observaron 2 candidatos y 184/204 registros evaluables, equipo 1802 y población de campo. Elegir la vista directamente mediante `Defensive view` omite esa transferencia. Para una dimensión ausente, sin evaluar o no aplicable, el botón puede abrir solo los controles. La transferencia de un resultado exige compatibilidad completa.

| Condición de [F3.2](src/defensive_intelligence/breakdown_ui.py#L136-L266) | Efecto visible |
| --- | --- |
| Fuente XY sin abrir, modificada o selección ausente | Se detiene antes de los resultados con indicación o error. Si un candidato derivado conserva el identificador de navegación y el análisis de origen, se usa el intervalo del padre. |
| Fuente y selección disponibles, pero sin resultado local | Después del formulario, `result is None` termina la vista **sin explicación adicional**. Se confirmó por lectura del código. Reabrir con éxito `Open local XY inputs` en F3.2 limpia el resultado y las referencias locales. Evitarlo en esta ruta. |
| Resultado presente, selección completa distinta o configuración de equipo distinta | Se oculta la sección y aparece `The selection or analyzed team differs from the saved result.` Se reprodujo al cambiar el modo y se recuperó al restaurarlo. [Aviso observado](docs/evidence/uat-002/t16-mismatch.png). |
| Coinciden la selección del resultado y la configuración guardada con el modo y el equipo actuales | Se dibuja el panel. Editar los parámetros sin enviar el formulario conserva la última ejecución. Los márgenes del candidato 0/0 son independientes de los 2/3 oficiales. |
| Sin candidatos o filtros que excluyen a todos | El panel permanece. Faltan el selector y los saltos de candidato. El estado de los segmentos persiste por partido. En [la vista temporal](src/defensive_intelligence/breakdown_ui.py#L290-L322), cada salto requiere candidato e índice disponible. |

[Los ocho saltos de T17](docs/uat-002-manual-validation-reference.md#t17) se comprobaron bajo `Selected original frame`, en la cancha derecha. La última observación verdadera se contrastó con el histórico. Es distinta del final evaluado.

| Candidato | Candidate start | Confirmation | Representative peak | Última verdadera | Evaluated end |
| --- | ---: | ---: | ---: | ---: | ---: |
| A · inicio incierto | 281 | 286 | 296 | 299 | 300 |
| B | 395 | 400 | 417 | 420 | [421](docs/evidence/uat-002/t17-b.png) |

**Dictamen** · Dificultad de localización comprobada. El estado exacto de la sesión humana sigue sin conocerse. Si falta `F3.2.7 · Executed analysis`, verificar primero T21 y el modo de equipo. Si aparece, continuar hacia abajo. Conviene explicar la ausencia de carga tras el formulario y señalar el acceso histórico. La evidencia no justifica cambiar la detección ni su compatibilidad.

## DIAG-006 · T18 y T19

[La misma transferencia](src/defensive_intelligence/intelligence_navigation.py#L63-L85) recuperó `f44726194d69` y su padre `e98a877b01ae`. Conservó selección autorizada, paquete de observaciones y candidatos ejecutados. Regresé a F3.5A desde A, abrí de nuevo Recovery, comprobé B y volví con A. La ficha mantuvo las cuatro decisiones. No se calculó Recovery ni se amplió la ventana.

| Control en el contenido principal | Condición y posición |
| --- | --- |
| `Displayed recovery candidate` | Requiere el entorno local de Recovery, un Breakdown de origen con candidatos y un resultado Recovery con candidatos ejecutados. Está tras `Analyze defensive recovery` y la tabla de estados, a unos 1543 px en la vista de A. El campo `Breakdown candidates` del formulario pertenece a una ejecución futura. |
| `Recovery panel` | Con un candidato visible de ese resultado, aparece después del estado, los cuatro indicadores, la advertencia, el JSON, el eventual aviso de ampliación y la fila terminada en `Back to Tactical Episode Explorer`. A unos 2060 px para A con la barra oculta. |
| `F3.3.1 · Timeline and space` | Primer segmento por defecto. Su contenido requiere una serie temporal del candidato. Cada botón de salto necesita su índice. `First return` de A mostró XY 323 a 31.30 s. |
| `F3.3.2 · Metrics and quality` | Segundo segmento. Al activarlo aparecen detalles por indicador, métricas, calidad, comparación de poblaciones y advertencias. La elección se conservó al volver. `summary` y `window` están en el JSON plegado **encima** de la navegación, independientemente del segmento. |

En [el código de Recovery](src/defensive_intelligence/recovery_ui.py#L65-L177), `Load originating analysis` carga el padre y retira el resultado Recovery local. Si existe padre con candidatos y falta el resultado, la aplicación informa `Recovery analysis not evaluated. Submit the explicit analysis action.` Para esta validación, recuperar la carga histórica desde T21. La [vista temporal y el aviso de extensión](src/defensive_intelligence/recovery_ui.py#L188-L226) tienen condiciones independientes.

- [A en la línea temporal](docs/evidence/uat-002/t18-timeline.png) y [A en las métricas](docs/evidence/uat-002/t18-metrics.png) · `RETURN_OBSERVED_NOT_CONFIRMED`, 2.70 s desde el pico, 0.10 s de estabilidad, confirmación `Unavailable`.
- [B y el aviso](docs/evidence/uat-002/t19.png) · `CENSORED_BY_SELECTION_LIMIT`. [La ventana](docs/evidence/uat-002/t19-window.png) cubrió 4.8 de 5 s. Los 0.200 s entre 45.500 y 45.700 quedaron fuera de la autorización. La censura limita lo observable.

**Dictamen** · La carga y el retorno funcionaron. El punto en que se detuvo la persona sigue incierto. [T18](docs/uat-002-manual-validation-reference.md#t18) y [T19](docs/uat-002-manual-validation-reference.md#t19) deben distinguir los dos selectores, el resumen superior y los segmentos inferiores.

## DIAG-007 · T22

**Ruta reproducida** · Al volver de [T20](docs/evidence/uat-002/t20.png) a la ficha con los cuatro resultados, en el contenido principal elegí `Episode intelligence view` → `F3.5A.1 · Overview` → `F3.5A.2 · Shape`. Esta última opción está dentro de la ficha, separada de `Open Defensive Shape`. Debajo aparecieron `Timeline layers`, `Timeline metrics` y el gráfico de puntos `Anatomy of a Defensive Breakdown`, también titulado así en Shape. Se mantuvieron fase 4, 2/3, equipo 1802, `outfield` y Shape `2cb038be6be5`.

| Estado observado | Control y gráfico | Evidencia |
| --- | --- | --- |
| Primera entrada con `Shape indicators` | Selector múltiple habilitado, seis etiquetas y puntos visibles. | [Contexto](docs/evidence/uat-002/t22-shape.png) · [Opciones](docs/evidence/uat-002/t22-options.png) |
| Prueba adicional con `hull_area` | Se añadió la serie en m² y se pudo retirar. | [Serie añadida](docs/evidence/uat-002/t22-added.png) |
| Se retiró deliberadamente la única capa | Sin opciones, el control mostró `No options to select`, atributo `disabled` presente y gráfico sin puntos. | [Estado inactivo](docs/evidence/uat-002/t22-empty.png) |
| Se repuso `Shape indicators` | Control habilitado, `Choose options` y selección vacía. En este estado se ven todas las series de la capa. Después se restituyeron las seis iniciales. | [Recuperación](docs/evidence/uat-002/t22-restored.png) |

[La proyección de Shape](src/defensive_intelligence/intelligence_projections.py#L120-L130) utiliza las métricas guardadas de la población solicitada dentro del intervalo. [La vista](src/defensive_intelligence/intelligence_ui.py#L175-L185) construye dos `st.multiselect` persistentes por partido y vista. Las opciones del segundo son los nombres distintos y ordenados de las filas de las capas activas. Si ninguna aporta filas, el conjunto de opciones queda vacío. Una capa seleccionada sin filas genera un aviso de observaciones compatibles ausentes. La aplicación no fuerza la desactivación de Shape. [El gráfico](src/defensive_intelligence/intelligence_graphics.py#L8-L26) interpreta una selección de métricas vacía como ausencia de filtro.

**23 nombres en esta carga** · Los seis iniciales fueron `ball_centroid`, `ball_nearest`, `ball_second`, `centroid_x`, `centroid_y` y `depth`. Los demás fueron `dispersion_rms`, `dispersion_x`, `dispersion_y`, `hull_area`, `hull_perimeter`, `nearest_max`, `nearest_mean`, `nearest_median`, `nearest_min`, `nearest_sd`, `pair_mean`, `pair_median`, `radius_max`, `radius_mean`, `radius_median`, `rectangle_area` y `width`. El recuento se contrastó con las métricas del histórico. La lista desplegada muestra solo una parte a la vez.

**Dictamen** · El BLOCKED humano se conserva. La prueba negativa reprodujo un control inactivo, pero se desconoce qué capas tenía activas la persona. No se reprodujo una desactivación indebida con métricas disponibles. V03 exige recorrer seis vistas y las cuatro vistas de `Fingerprint view` para A y B. Se recorrieron todas. **Editar métricas es opcional**. Si vuelve a ocurrir con una carga válida, conservar una captura de la carga, las capas, el selector y el gráfico ya estabilizados. Solo si se confirma esa discrepancia tendría sentido revisar la selección persistida frente a las opciones vigentes. [Recorrido T22 y recuperación](docs/uat-002-manual-validation-reference.md#t22).

## R2 y Workbench

[El procedimiento autónomo R2](docs/uat-002-manual-validation-reference.md#r2) va inmediatamente antes de T23. En F2.3, `Select episode`, `Seconds before` y `Seconds after` editan el contexto local. `Open Tactical Workbench` en el resumen lo comparte y registra el origen. `Open selected Workbench episode` en la barra de Workbench abre la selección compartida. El texto de fase bajo el título es de solo lectura.

El aviso `Prepared Body Pose source unavailable` en el [catálogo abierto solo con XY](src/defensive_intelligence/tactical_ui.py#L314-L340) describe las fuentes abiertas en esa vista. En esta sesión fue posible abrir la ventana `full` existente desde [SB.4](docs/evidence/uat-002/r2-sources.png). Tras [listar](docs/evidence/uat-002/r2-list.png) y cargar, [las cuatro decisiones ampliadas](docs/evidence/uat-002/r2-load.png) correspondieron a R1. En el [pico de A](docs/evidence/uat-002/r2-go.png) aparecieron las dos asociaciones exactas. El reloj inicial de 25.100 s puede carecer de Pose exacta aunque la ventana esté abierta.

| Caso | Comprobación y resultado | Evidencia |
| --- | --- | --- |
| T23–T24 | Vista táctica en el pico, cambio a orientación y controles de las capas `shoulder`, `hip`, `axis` y `front`. | [Táctica](docs/evidence/uat-002/r2-clock.png) · [Orientación](docs/evidence/uat-002/t24.png) |
| T25 | En una pasada aparecieron valores numéricos en cero. Tras aplicar expresamente `Central third`, la región activa se mantuvo en (−17.5, −34.0, 17.5, 34.0) m después de `Reset zoom`. Queda pendiente la persistencia de los campos editables. | [Límites](docs/evidence/uat-002/t25-bounds.png) · [Región activa](docs/evidence/uat-002/t25-region.png) |
| T26–T27 | Se comprobó el jugador y se eligieron los dos modos de selección. El arrastre 3D y los recuadros sobre la cancha quedan para validación humana. | [Walid](docs/evidence/uat-002/t26.png) · [Selección](docs/evidence/uat-002/t27.png) |
| T28 | Desde el pico, un paso individual dio Pose 741 a 28.640 s. Un paso táctico dio XY 297 a 28.700 s. La primera lectura táctica aún mostraba el instante previo. Se confirmó el valor actualizado al repetir. La otra fuente quedó sin observación exacta en cada avance. | [Paso individual](docs/evidence/uat-002/t28.png) · [Paso táctico](docs/evidence/uat-002/t28-xy.png) |
| T29 | En Pose 740, Freke tenía 0/29 articulaciones y Walid 29/29. También se vio el contraste en la visita previa a F2.2. El aviso global de calidad puede seguir presente con el jugador completo. | [Freke](docs/evidence/uat-002/t29.png) · [Walid](docs/evidence/uat-002/t26.png) |

### T32, T33 y T35

| Recorrido | Qué distingue el guion V04 | Comprobación local |
| --- | --- | --- |
| [T32.1](docs/uat-002-manual-validation-reference.md#t32-1) | En F2.3 mantener fase 4. Solo `Seconds before` cambia a 0. Compartir hacia la ficha y listar. | [Diferencia local](docs/evidence/uat-002/t32-local.png) y [listado 0/3](docs/evidence/uat-002/t32-partial.png). Shape `2cb038be6be5` elegible con `Partially compatible result` y `Different interval`. Sin cargar. |
| [T32.2](docs/uat-002-manual-validation-reference.md#t32-2) | Restaurar 2/3. En `Select episode`, con `Defensive transitions (2)`, está `Phase 50 · P1 · 09:02.8 · defending_transition`. La clave se busca en F3.5A. | [Selector de fase](docs/evidence/uat-002/t32-choice.png) y [rechazos](docs/evidence/uat-002/t32-phase50.png). La misma clave queda fuera del selector. `Incompatible result`, `No authorized temporal intersection` y `Official episode identity differs`. Sin cargar. |
| [T32.3](docs/uat-002-manual-validation-reference.md#t32-3) | Volver a fase 4, 2/3. Compartir, listar, volver a elegir las cuatro claves y cargar. | [Nueva verificación compatible](docs/evidence/uat-002/t32-restore.png). El resultado de la última carga podía seguir visible mientras se probaban los listados anteriores. |
| [T33](docs/uat-002-manual-validation-reference.md#t33) | Bajo `F3.5B · Tactical Workbench` se lee `period 1 · phase 4 · margins 2/3s`. `Return to origin` está en la barra, fuera de SB.4. En el destino, `Back to Tactical Workbench` está arriba en el contenido principal. | [Encabezado y retorno](docs/evidence/uat-002/t33-return.png) · [Origen F2.3](docs/evidence/uat-002/t33-origin.png) · [Origen F3.5A](docs/evidence/uat-002/t33-intel.png) · [Vuelta](docs/evidence/uat-002/t33-intel-back.png). Se conservaron A, Walid, vista individual y pico al volver, también tras visitar por separado los controles de los cuatro motores. |
| [T35](docs/uat-002-manual-validation-reference.md#t35) | Al final de la zona principal, bajo `Show contextual analytics`, abrir `Workbench exports and measurements`. El botón es `Release Workbench references`. El prefijo F3.5B.8 no aparece en ese desplegable. | [Botón](docs/evidence/uat-002/t35-release.png) · [Tras liberar](docs/evidence/uat-002/t35-after.png) · [Tras reabrir](docs/evidence/uat-002/t35-reopen.png) · [Nueva carga](docs/evidence/uat-002/t35-load.png) · [Restauración](docs/evidence/uat-002/t35-restored.png). |

**Entrada nueva frente a regreso** · [Abrir desde F3.5A](src/defensive_intelligence/workbench_navigation.py#L10-L88) puede sustituir candidato y jugador por los de la ficha, incluso vacíos. En la prueba del segundo origen se restablecieron A, el pico y Walid antes del retorno. Los selectores particulares de cada motor pueden conservar su propio estado. El contraste de T33 se hace al recuperar Workbench.

**Ambigüedad comprobada en SB.4** · Al llegar desde F3.5A coexistieron [`Compatibility not evaluated or unknown`](docs/evidence/uat-002/t33-both.png) y [cuatro resultados compatibles](docs/evidence/uat-002/t33-full.png). [La barra](src/defensive_intelligence/workbench_ui.py#L41-L92) pasa a `show_context` la existencia de un listado del modelo local. [La tabla](src/defensive_intelligence/evidence_ui.py#L29-L80) refleja la evidencia ya cargada en el entorno de ejecución. Listar en Workbench resolvió la ambigüedad. Se recomienda precisar «Sin listado local en Workbench» cuando proceda. Es una observación adicional de presentación y no se atribuye al usuario.

**Liberación** · [El botón](src/defensive_intelligence/workbench_ui.py#L245-L267) pausa la reproducción y [libera referencias](src/defensive_intelligence/workbench_runtime.py#L172-L174) de presentación, evidencia, serie, momentos y resolutor. Conserva la selección compartida y las ventanas de fuentes. Pueden seguir visibles el texto del candidato y un listado previo aunque desaparezcan `Displayed candidate` y `Load verification`. Al reabrir desde la barra se observaron `candidate None`, 25.100 s y ausencia de listado. Fue necesario listar de nuevo antes de cargar. Los archivos originales, índices e históricos permanecieron intactos.

## Propuesta · Workspace Readiness Indicator

**Solo presentación, pendiente de autorización.** Mostrar un resumen plegable junto al encabezado del espacio activo, identificado por partido y vista. Cada fila indicaría el estado observado, su contexto y la acción existente para completarlo. Mostrar texto además del color. Las filas son independientes. Por ejemplo, tras el traspaso de F3.5A puede haber cuatro resultados verificados sin listado local en Workbench.

| Requisito | Estado existente que se puede mostrar | Acción existente si falta y ubicación |
| --- | --- | --- |
| Partido seleccionado | Partido actual `mid` y resumen de `SB.2`. | `Select match` en la parte superior principal. En Workbench está en la barra lateral. |
| Episodio local seleccionado | En `_tactical[mid]`, episodio seleccionado que resuelve a una fila seleccionable del catálogo actual y márgenes locales. Si la fila no está disponible, indicar que hay que revisarla. | Principal, F2.3. Si falta el catálogo, `Open catalog for Defensive Shape`. En `F2.3.2 · Official SkillCorner Phases`, `Select episode`. En el resumen, `Seconds before` y `Seconds after`. |
| Episodio compartido disponible | `_episode_selections[mid]` y lectura existente de la selección. Distinguir ausencia y selección ilegible. | Principal, resumen F2.3.3. Elegir el destino requerido mediante `Open in Match Replay`, `Open Defensive Episode Intelligence` u `Open Tactical Workbench`. |
| Coincidencia local y compartida | Reutilizar `sharing_note` y la comparación existente del episodio completo, incluidos los márgenes. Si falta un lado, indicar «Sin comparar». | Principal, F2.3.3. Corregir los márgenes o la fase local si procede. Para aplicar los valores visibles, usar el botón de apertura del destino en ese resumen. |
| XY abierto | Estado de la fuente verificada del catálogo o la ficha activa. En Workbench, ventana `xy` y error de lectura ya registrados. Distinguir fuente abierta y ausencia de observación en el instante. | Principal, F2.3, `Open catalog for Defensive Shape`. En F3.5A sin fuentes abiertas, `Open existing episode evidence`. En F3.5B con selección compartida y sin modelo, `Open selected Workbench episode` en la barra. |
| Body Pose abierto | Fuente y alcance reales de la vista. En Workbench, `runtime.pose`, ventana `pose` y errores. Una revisión de archivo o un valor elegido en el selector por sí solos no acreditan apertura. En una ruta solo XY puede indicarse «No requerido». | Barra lateral de F3.5B, `SB.4 · Sources and executed results`. Elegir `full` en `Workbench Body Pose source`. Pulsar `Open existing Pose window` solo para una fuente ya preparada. |
| Históricos listados | Inventario e incidencias de la vista. Mostrar «Sin listar», «Listado vacío», «Listado anterior» o la evaluación preliminar disponible. Reutilizar `listed_context` donde existe y los avisos que produce la vista. | Principal de F3.5A, `List saved episode results`. En la barra de F3.5B, SB.4, `List existing Workbench results`. |
| Históricos cargados y validados | Última solicitud y evidencia efectivas de la vista, claves completas y decisiones de `Load verification`. Identificar una carga anterior si el contexto difiere. Distinguir sin carga, parcial, incompatible, no evaluado, no aplicable y compatible por dimensión. | Principal de F3.5A, `F3.5A.7 · Choose executed configurations`, elegir las cuatro identidades de R1 y pulsar `Load selected episode results`. En SB.4 de Workbench, elegir las cuatro de R2 y pulsar `Load chosen Workbench evidence`. Para una clave rechazada, revisar el motivo y restaurar el contexto de [T32.3](docs/uat-002-manual-validation-reference.md#t32-3). |

La propuesta lee [navegación](src/defensive_intelligence/app_ui.py#L47-L145), [selección local](src/defensive_intelligence/tactical_ui.py#L240-L337), [estado compartido](src/defensive_intelligence/guided_ui.py#L59-L72), [fuentes abiertas](src/defensive_intelligence/workbench_runtime.py#L36-L63) y las decisiones ya presentadas en la ficha y Workbench. No iniciaría búsquedas, lecturas, cargas, cálculos ni nuevas comparaciones de compatibilidad. Si el contexto de una decisión no se puede determinar, mostrar «Sin verificar». Tras liberar, consultar la evidencia efectiva aunque el encabezado conserve identificadores.

El indicador mostraría **preparación operativa para el recorrido actual**. No certifica validez científica, calidad de observación, elegibilidad, causalidad o éxito táctico. R2 requiere además revisar candidato, instante, asociaciones originales y perspectiva. Estos criterios pertenecen al guion de validación.

## Verificación y límites

| Comprobación | Resultado |
| --- | --- |
| Libro V03 | SHA-256 antes y después `90b920a6b07bb65011293a6a7909720f9551ec9e03a52fe6178b12f6ea3e0452`. Se mantuvieron todas las celdas de origen. |
| Originales e históricos | Coincidieron antes y después los SHA-256 de 6 fuentes y de 7 archivos históricos `analysis.json`. Se verificó por separado el puntero del informe de muestra `metadata/pose-reports/1925299-sample.json`. |
| Archivos protegidos | Coincidieron las 38 huellas de código protegido y las 45 entradas de archivos de la [referencia UX-004](docs/evidence/ux-004/integrity.json). Se contrastaron además los 24 archivos de `research/` antes y después. Los conjuntos pueden solaparse. |
| Caché externa | Sin diferencias de rutas, tamaños ni marcas de modificación en 5138 archivos. Esta comparación de metadatos es adicional a las huellas anteriores y no constituye un hash completo de la caché. |
| Protocolo científico | Sigue en `DRAFT_PENDING_APPROVAL`, identidad `09f880f620eae4dc06f69f5e6049b008bea251f90284b0093266733e9f639de9`. |
| Entregables | Documentación, CSV, 52 capturas y una excepción específica en `docs/.gitignore` para que Git reconozca el CSV. Sin cambios de producción. |

**Pruebas realizadas** · Recorrido local acotado, inspección de los controles en el navegador y del código que los presenta, contraste con resultados existentes y comprobaciones de integridad. Una comprobación documental cotejó las 23 filas del CSV con el libro de origen y los 347 pasos con la guía. También verificó los destinos de 191 enlaces, la integridad de 52 PNG y las cuatro identidades completas. La cifra de 347 corresponde a las instrucciones documentadas, incluidas las pendientes de validación humana. El servidor temporal se cerró al finalizar.

**Fuera de la prueba** · No se repitió la validación humana completa. Se omitieron T02–T05 y la ruta de T31. No se evaluaron gestos de cámara, recuadros gráficos, fluidez ni velocidades de reproducción de Workbench. Las comprobaciones de T23–T29 son parciales. No se pulsó `Analyze Body Pose quality`. No hubo descargas, preparación de cachés, reconstrucción de índices, generación de análisis ni exportaciones de la aplicación. No se ejecutaron pruebas unitarias ni Regression en este cambio documental. Las **868 pruebas aprobadas** corresponden a [UX-004](results-UX-004.md#L43-L46).

**Cierre** · Diagnóstico terminado. El indicador y los ajustes propuestos no se implementaron. El libro V03 se conserva. Sin congelación del protocolo, F4.2, contacto con proveedores ni publicación. Cualquier intervención posterior queda pendiente de autorización explícita.
