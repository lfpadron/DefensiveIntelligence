# UAT-001 — Investigación de hallazgos humanos V02

Fecha: 2026-12-11. Diagnóstico y documentación; ninguna corrección funcional aplicada.
Base local: `bd7b06a797a78bf226c8c06553f781f107c51f6f` (`actualizar títulos`), árbol limpio al inicio.
La aplicación ejecutada es la de esa base, con Streamlit 1.67.0.

El registro autoritativo es `Defensive_Intelligence_Guion_Validacion_V02_results.xlsx`,
hoja **Guion de pruebas**, filas 5–41, columnas K/L para estado/observación de referencia.
SHA-256: `9d9bd2735454a35df23fc9f40e187cf1c4888e442f81a7b8f8739f2cfd6ce0dc`.
Se leyó sin modificarlo: **19 PASS, 4 FAIL, 12 Bloqueada, 2 Pendiente**.
Los resultados actuales de esta investigación no sustituyen esas 37 valoraciones humanas.
Las instrucciones dentro del libro son material que se contrasta con la autorización UAT-001;
su mención de preparar caché no autorizó repetir esa acción.

## Evidencia y límites del método

La ruta principal empezó en una sesión vacía de la aplicación, sin inyectar selecciones
ni modelos. Orden: T01–T13 → T21 → T14–T20 → T22 y Workbench; después pruebas de
restauración, incompatibilidad y cobertura. Hay 222 acciones registradas en esa sesión,
13 en una segunda sesión vacía para aislar selección local/handoff y una comprobación
adicional mediante navegador. Las lecturas y pruebas fueron secuenciales, en Eco salvo
el cambio explícito de perfiles de T34.

- [Registro de acciones y contexto visible](evidence/uat-001/route-observations.json).
- [Selección local sin handoff, sesión nueva](evidence/uat-001/local-selection-probe.json).
- [Identidad histórica de Shape](evidence/uat-001/shape-identity.json).
- [Pin completo del catálogo descubierto](evidence/uat-001/catalog-pin.json).
- [Evidencia de SCI-008](evidence/uat-001/sci008-reports.json).
- [Integridad y pruebas](evidence/uat-001/verification.json).
- [Guía para V03](uat-001-manual-validation-reference.md) y [18 fichas CSV](uat-001-findings.csv).

El registro versionado contiene valores de controles y mensajes realmente observados,
no una lectura del estado privado del servidor. No se infiere una selección compartida
a partir de la mera fila resaltada. Las instantáneas completas, recibos, logs y extracción
del libro quedan en `DATA/derived/uat-001-validation/2026-12-11/`, donde `DATA` es el
directorio externo configurado por la aplicación (`DI_DATA_DIR` o su valor predeterminado).
La tabla API incompleta se trata como vista previa, no como inventario íntegro.

## DIAG-001 — Shape histórico

El resultado `2cb038be6be552d3171ca03f8f35a19a4107c5e3b227e4ed30e0862d120dbf74`
existe, con SHA-256 del análisis
`667307f602a9edf9a788b739f15f17bcd44423e5a354f3d2720318517759c6c8`, idéntico al manifiesto.
La implementación histórica coincide. Match, tracking, eventos y fases mantienen revisión
`4340d274572876239c154c90bc507a9b3250a656`; sus cuatro hashes y tamaños están en la evidencia.

Con match 1925299, pin
`84b3ca20f03d1c2247512ad0d26c31e104a9a2699408bde245c184be3b13d2c0:b6f0bd038468a1716e52a641ff1d7cdd35c43be33e7fb883d044a456856a0f18`,
episodio `1925299:p1:phase4:row5`, P1, XY `[281,435)`, reloj `00:27.1–00:42.5`
y márgenes 2/3, aparece y carga como **Compatible result available**.
Su rótulo visible empieza por **2cb038be6be5**; el desplegable abrevia la identidad a 12 caracteres.
El intervalo con márgenes es `[25.1,45.5)` segundos:204 registros XY y 510 Pose cuando
se abre explícitamente la fuente Pose preparada.

Cambiar entre ambos equipos o las cuatro poblaciones no ocultó ese Shape en el listado.
El resultado contiene cuatro poblaciones; el equipo real del payload es1802 (Brisbane).
La configuración `Phase defending team` deja `team_id:null` en el manifiesto, por lo
que la comprobación del equipo en el listado es preliminar; `resolve` verifica el
equipo real al cargar. Esta segunda validación se constató en código, no mediante una
carga deliberadamente incompatible para Perth.

No se pudo reproducir la ausencia humana con la configuración prescrita. Sí se demostró
una exclusión al cambiar a fase 50: **No authorized temporal intersection** y
**Official episode identity differs**. Cambiar sólo los márgenes de fase 4 a 0/3 o10/3
mantiene intersección y produce **Partially compatible result**, no exclusión.
Restaurar fase 4 y 2/3 devuelve la compatibilidad plena. No se regeneró ningún resultado.

## DIAG-002 — Selección compartida

En la ruta principal no apareció una primera transición involuntaria que borrara la
selección. La primera publicación comprobada es el paso015, **Open in Match Replay**;
el contexto fase 4/2–3 se conserva por Replay, Pose, F3.5A, los motores y Workbench.
La primera eliminación deliberada posterior es el paso178, **Clear episode selection**.

La segunda sesión explica un prerrequisito omitido o poco visible: elegir **Select episode**
y sus márgenes sólo cambia el estado local del catálogo. Navegar inmediatamente por
Workspace/Defensive view hasta F3.5B muestra **Select an episode in Tactical Episode
Explorer, then open Workbench.** Volver al resumen y pulsar **Open Tactical Workbench**
publica el episodio y abre la vista. Es un caso reproducido; no prueba que haya sido
la causa de la sesión humana, que también marcó T09 PASS.

El código distingue `choose` de `publish_episode` (`tactical_ui.py` y
`episode_selection.py`). **Clear episode selection** y **Release shared episode**
eliminan explícitamente la selección compartida; **Release Workbench references**
libera referencias del runtime. `release_session`, usado al cambiar el pin, conserva
la selección pero descarta modelos: puede exigir reapertura. Estas últimas diferencias
se verificaron por lectura de código; no se pulsó Release shared episode ni se cambió
el pin después de cargar resultados en la ruta principal.

En navegador se observó además que una navegación rápida antes de completar el handoff
puede dejar la nueva vista sin el contexto esperado. Al esperar el mensaje Shared episode
tras Open in Match Replay, el traspaso sí quedó confirmado. Se documenta como observación
de la automatización y recomendación de espera, no como causa probada del incidente humano.
Después de una liberación explícita, un Workbench ya abierto puede seguir mostrando su
contexto propio; por eso la comprobación negativa se repitió en una sesión nueva.

## DIAG-003 — Esqueleto

T. Mrčela, la opción propuesta por V02, tiene joints en Pose 653/25.12 s. Tras reproducir
T11 y avanzar, la sesión quedó en Pose 666/25.64 s: extrapolated, joints=null,0/29.
Volver a la vista individual reproduce una ausencia legítima. El frame alcanzado por
Play depende del tiempo; no se prescribe volver a 666 mediante una duración de playback.

En Pose 740/28.60 s se verificó visualmente **Walid Shour · #8 · 287934**,29/29 joints,
con rotación y zoom. **M. Freke · #1 · 50999** en el mismo frame tiene0/29, extrapolated,
y muestra el mensaje de ausencia sin esqueleto. El aviso **Some players have no available
joints** es global y puede coexistir con 29/29 del jugador seleccionado. Se mantienen
coordenadas originales, Z relativa al centroide y distinción XY 296/Pose 740.

![Walid Shour, Pose 740,29 articulaciones](evidence/uat-001/pose740-walid.jpg)

![M. Freke, Pose 740, ausencia de articulaciones](evidence/uat-001/pose740-freke-missing.jpg)

## DIAG-004 — SCI-008

El informe F1.4 original es
`derived/body-pose-quality/60a85742d88b0f003da3d9aed0f6392c83b045244857651ce406db27af1774ac/1ac15ce33abf405bb27e17ec56de316e/body-pose-analysis.json`
(2026-11-29T19:14:44.120090Z). El puntero local actual abre el informe
`4b12a861bcfe44b5b2cd36d90a025f1d` del mismo directorio padre, fechado
2026-12-11T19:02:00.877216Z, ya existente al iniciar esta investigación.
Ambos contienen `declared_phase_index:406`, `observed_phase_indices:[397]` y el issue
`sample_phase_reference_difference`, WARNING/CONTEXTUAL, count 1.

La UI expone esos datos en **F1.4.1 · Body Pose provenance and validation → stage_a**
y **F1.4.4 · Anatomical consistency and issues**. V02 los busca en F1.4.3, que contiene
cobertura por fase/evento. No falta el hallazgo; la ubicación indicada es incorrecta.
El nombre `phase_key` está desplazado respecto a `index`:397 corresponde a phase_key 398.
No se alteró el original, el informe ni el hallazgo científico.

## Propuestas para autorización posterior

| Propuesta | Cambio acotado propuesto, todavía no implementado |
|---|---|
| P1 | Etiquetas de candidatos mediante format_func, sin cambiar IDs ni orden: `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0` y `1H · 00:38.5–00:41.1 · dbc-a27234ef0646f746`. Aclarar que el final es el primer final evaluado, no la última observación verdadera. Aplicable a Select breakdown candidate, Displayed recovery candidate, Fingerprint candidate y Displayed candidate. |
| P2 | Distinguir el aviso global de joints ausentes del estado del jugador/frame actual. No cambiar jugador silenciosamente ni interpolar. |
| P3 | Facilitar identificación del resultado y su motivo de rechazo mediante metadatos ya cargados. No relajar compatibilidad ni regenerar. |
| P4 | Explicar selección local frente a episodio abierto y el paso de handoff, usando controles existentes. No duplicar selectores ni alterar el contrato compartido en este incremento. |
| P5 | Referenciar SCI-008 desde la sección de cobertura hacia stage_a/issues existentes, sin cambiar el hallazgo. |

No se confirma un nuevo defecto de motor científico. Se confirma una instrucción
incorrecta en T28, otra ubicación incorrecta en T31 y la obsolescencia de T20 respecto
a FIX-001. Las causas humanas no demostrables permanecen abiertas.

## Fichas de los 18 casos no PASS

Los pasos individuales, opciones exactas, expectativas y restauración están en la
[referencia manual](uat-001-manual-validation-reference.md); el CSV reúne todos los campos.

<!-- UAT-001 generated cases -->

### T12 — V02: FAIL

Observación humana ('Guion de pruebas'!K16:L16):

> Clic en "prepare local pose cache" y luego en "open prepared body pose".  Pero No aparece el esqueleto del jugador. Mensaje amarillo: "Some players have no available joints". Varios mensajes: Orange: home / anatomical left · blue: away / anatomical right · purple: anatomical centre. Circle: detected · square: extrapolated · diamond: unknown. Yellow cross: verified independent XY reference. Ball source: Body Pose.
> 
> Error colours: green ≤ threshold, pink > threshold, grey unavailable. 3D cross: above threshold; diamond: error unavailable. Provider p90 is an estimate, not measured ground truth. No high-error joints are removed.
> 
> Joint XY is already in pitch coordinates. Z is relative to the player centroid, not height above grass. Camera presets use pitch axes; they do not estimate body orientation.
> 
> Nominal data: 25 Hz · measured server updates: 0.00/s · skipped records: 0 · Paused · render submission 7.2 ms. Browser paint rate is separate.

**Reproducción:** Ausencia reproducida con joints nulos; esqueleto válido verificado visualmente.

**Causa:** La selección de jugador persiste al avanzar. T. Mrčela tiene 29/29 joints en Pose 653 (25.12 s), pero 0/29, extrapolated y joints=null en Pose 666 (25.64 s) después de T11. En Pose 740 (28.60 s), Walid Shour sí tiene 29/29. El aviso general también aparece con un jugador válido.

**Clasificación:** Expected scientific/data limitation; Usability problem; Insufficient evidence sobre el frame humano exacto.

**Código / propuesta:** No necesario para mostrar joints válidos. Propuesta opcional P2: distinguir el aviso global del estado del jugador seleccionado, sin sustituirlo automáticamente.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 031–039; browser pose740-walid.jpg, pose740-rotated.jpg, pose740-freke-missing.jpg.

**Incertidumbre:** V02 no anotó frame ni filtros exactos y menciona Prepare local pose cache, acción excluida de esta investigación. No se atribuye su FAIL con certeza a Pose 666.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t12).

### T17 — V02: FAIL

Observación humana ('Guion de pruebas'!K21:L21):

> ¿Cómo selecciono el episodio: Select breakdown candidate: dbc-4aa6770cf81071d0. ?

**Reproducción:** Control y anclas ejercidos para ambos candidatos.

**Causa:** El selector existe sólo después de cargar un Breakdown ejecutado. El ID de candidato no es una opción de Select episode. V02 no explica su ubicación bajo el formulario de parámetros.

**Clasificación:** Usability problem; Missing prerequisite.

**Código / propuesta:** No corrección funcional necesaria. Propuesta P1: format_func con periodo, inicio/final evaluado e ID, manteniendo valores y orden.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 064–077; dos opciones exactas y ocho anclas.

**Incertidumbre:** La dificultad humana es verificable como problema de localización; no hay un registro de sus clics para confirmar qué prerrequisito faltaba.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t17).

### T18 — V02: Bloqueada

Observación humana ('Guion de pruebas'!K22:L22):

> [Sin nota humana adicional; celda vacía]

**Reproducción:** Ejercido con candidato A, sin análisis nuevo.

**Causa:** Bloqueo dependiente de cargar la familia histórica; el primer retorno no equivale a recuperación confirmada.

**Clasificación:** Missing prerequisite; Expected scientific/data limitation.

**Código / propuesta:** No necesario. P1 opcional para etiqueta del candidato.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 077–079; summary y tabla de estados conservados.

**Incertidumbre:** No hay nota humana adicional en V02; no se puede adjudicar el motivo original más allá de la dependencia.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t18).

### T19 — V02: Bloqueada

Observación humana ('Guion de pruebas'!K23:L23):

> [Sin nota humana adicional; celda vacía]

**Reproducción:** Censura reproducida con candidato B.

**Causa:** El horizonte de 5 s desde 40.7 s termina a 45.7 s; la selección autorizada termina a 45.5 s. Faltan 0.2 s.

**Clasificación:** Expected scientific/data limitation; Missing prerequisite.

**Código / propuesta:** No necesario. P1 opcional; preservar censura y límites.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 080; mensaje exacto y window histórico.

**Incertidumbre:** V02 no contiene una nota propia para T19.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t19).

### T20 — V02: Bloqueada

Observación humana ('Guion de pruebas'!K24:L24):

> FIX-001 pendiente; defecto histórico confirmado por Codex.

**Reproducción:** FIX-001 confirmado vigente; handoff ejercido sin AttributeError.

**Causa:** La instrucción V02 «NO ejecutar mientras FIX-001 esté pendiente» corresponde a una base anterior. FIX-001 está implementado y tiene Regression completa.

**Clasificación:** Incorrect validation instruction; Historical software defect resolved by FIX-001.

**Código / propuesta:** Ninguno nuevo. Mantener reparación existente.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 082–085, 221–222; results-FIX-001.md; Regression FIX-001 853 PASS.

**Incertidumbre:** Verificación actual no altera el BLOCKED humano anterior. Los seis paneles tienen evidencia previa FIX-001; aquí se ejercieron orientación e individual.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t20).

### T21 — V02: FAIL

Observación humana ('Guion de pruebas'!K25:L25):

> Se alternó entre los dos equipos.  En shape executed result no se encuentra (2cb038be6be5).

**Reproducción:** Ausencia no reproducida con configuración prescrita; resultado listado y cargado.

**Causa:** El archivo existe, hash/implementación/revisiones coinciden. El selector muestra sólo los primeros 12 caracteres del ID. Equipo y las cuatro poblaciones no lo ocultaron. La causa exacta de la sesión humana permanece desconocida.

**Clasificación:** Not reproducible; Insufficient evidence; posible problema de compatibilidad o prerrequisito sin confirmar.

**Código / propuesta:** No corrección demostrada. P3 opcional: diagnóstico compacto del contexto y búsqueda por identidad/rechazo, usando metadatos existentes.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 040–054, 044–049 (equipo/población), 172 (rechazo fase 50), 176 (restauración); shape-identity.json.

**Incertidumbre:** No existe snapshot de la sesión humana. La comprobación de equipo en listing es preliminar: el modo Phase defending team no lleva team_id en configuración; la carga valida analyzed_team=1802.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t21).

### T22 — V02: Bloqueada

Observación humana ('Guion de pruebas'!K26:L26):

> Instrucciones confusas. No se ejecutó.

**Reproducción:** Seis vistas y cuatro modos Fingerprint ejercidos para ambos candidatos.

**Causa:** Ruta larga y prerrequisito R1 no explícito; V02 conserva una prohibición obsoleta sobre Readiness independiente.

**Clasificación:** Usability problem; Missing prerequisite; Incorrect validation instruction.

**Código / propuesta:** No necesario; P1 opcional para Fingerprint candidate.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 086–102.

**Incertidumbre:** La rotación/selección de todos los gráficos de estas vistas no fue parte de esta prueba de modos.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t22).

### T23 — V02: Bloqueada

Observación humana ('Guion de pruebas'!K27:L27):

> No se ha seleccionado el episodio.

**Reproducción:** Apertura y carga ejercidas; bloqueo inicial no reproducido en ruta completa.

**Causa:** Falta de contexto en la sesión humana sin transición demostrable. En sesión nueva, T08 sólo elige una fila local; navegar directamente a F3.5B reproduce el mensaje de selección ausente. Open Tactical Workbench publica el episodio.

**Clasificación:** Missing prerequisite; Usability problem; Insufficient evidence sobre la sesión humana.

**Código / propuesta:** No corrección funcional demostrada. P4 opcional: indicación clara de selección local frente a episodio abierto, sin duplicar selectores.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 103–114 y 184; fresh local-selection-probe 001–013; ruta principal 001–103.

**Incertidumbre:** La ruta original completa conservó la selección. V02 no registra la transición humana que habría producido la ausencia; no se atribuye a una pérdida automática.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t23).

### T24 — V02: Bloqueada

Observación humana ('Guion de pruebas'!K28:L28):

> No se ha seleccionado el episodio.

**Reproducción:** Orientation View ejercida a 28.600 s.

**Causa:** Dependencia de T23 bloqueada, sin defecto independiente demostrado.

**Clasificación:** Missing prerequisite.

**Código / propuesta:** No corrección funcional demostrada. P4 opcional: indicación clara de selección local frente a episodio abierto, sin duplicar selectores.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 114–115.

**Incertidumbre:** La ruta original completa conservó la selección. V02 no registra la transición humana que habría producido la ausencia; no se atribuye a una pérdida automática.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t24).

### T25 — V02: Bloqueada

Observación humana ('Guion de pruebas'!K29:L29):

> No se ha seleccionado el episodio.

**Reproducción:** Regional Pose View, preset y reset ejercidos.

**Causa:** Dependencia de episodio/resultados; la región visual no altera la población analítica.

**Clasificación:** Missing prerequisite; Usability problem.

**Código / propuesta:** No corrección funcional demostrada. P4 opcional: indicación clara de selección local frente a episodio abierto, sin duplicar selectores.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 116–120.

**Incertidumbre:** La ruta original completa conservó la selección. V02 no registra la transición humana que habría producido la ausencia; no se atribuye a una pérdida automática.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t25).

### T26 — V02: Bloqueada

Observación humana ('Guion de pruebas'!K30:L30):

> No se ha seleccionado el episodio.

**Reproducción:** Vista Individual Analysis, jugador y cámara ejercidos vía API.

**Causa:** Dependencia de T23; se debe escoger un jugador con joints en el frame.

**Clasificación:** Missing prerequisite; Expected scientific/data limitation.

**Código / propuesta:** No corrección funcional demostrada. P4 opcional: indicación clara de selección local frente a episodio abierto, sin duplicar selectores.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 121–123; referencia visual del mismo jugador/frame en pose740-walid.jpg.

**Incertidumbre:** La ruta original completa conservó la selección. V02 no registra la transición humana que habría producido la ausencia; no se atribuye a una pérdida automática. El arrastre de cámara se verificó en F2.2, no en esta vista Workbench; el paso final sigue pendiente de comprobación visual aquí.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t26).

### T27 — V02: Bloqueada

Observación humana ('Guion de pruebas'!K31:L31):

> No se ha seleccionado el episodio.

**Reproducción:** Recuadro de jugador y región verificados en navegador; selector explícito también.

**Causa:** Dependencia de T23; la selección requiere modo correcto y esperar el rerun. Un clic aislado no quedó confirmado; el recuadro pequeño sí.

**Clasificación:** Missing prerequisite; Usability problem.

**Código / propuesta:** No corrección funcional demostrada. P4 opcional: indicación clara de selección local frente a episodio abierto, sin duplicar selectores.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** Browser workbench-region.jpg y browser-final-dom.txt; recuadro T.Ostler observado; API 124–125.

**Incertidumbre:** La ruta original completa conservó la selección. V02 no registra la transición humana que habría producido la ausencia; no se atribuye a una pérdida automática. La prueba gráfica se hizo a 25.100 s/XY 261 (sin Pose exacto), seleccionó T. Ostler · 560987. Repetir en 28.600 s es un paso V03, no una comprobación visual ya realizada.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t27).

### T28 — V02: Bloqueada

Observación humana ('Guion de pruebas'!K32:L32):

> No se ha seleccionado el episodio.

**Reproducción:** Diferencia reproducida y ruta corregida verificada.

**Causa:** T27 deja Tactical View, que avanza 0.1 s sobre XY. V02 espera el siguiente Pose de 0.04 s sin volver a una perspectiva Pose.

**Clasificación:** Incorrect validation instruction; Expected scientific/data limitation.

**Código / propuesta:** No necesario: paso temporal dependiente de perspectiva es comportamiento vigente. Corregir V03, sin cambiar sincronización.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 126–134 y 150–154.

**Incertidumbre:** Play/Pause 1.0 y 4.0 se ejercieron en Tactical View por API. No se midió FPS del navegador; no se certifica fluidez a partir del tiempo de respuesta del servidor.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t28).

### T29 — V02: Bloqueada

Observación humana ('Guion de pruebas'!K33:L33):

> No se ha seleccionado el episodio.

**Reproducción:** Ejemplo existente sin joints localizado; vista/diagnóstico ejercidos.

**Causa:** M. Freke es extrapolated con 0/29 joints en Pose 740. Ausencia esperada; no debe construirse un esqueleto.

**Clasificación:** Expected scientific/data limitation; Missing prerequisite.

**Código / propuesta:** No corrección funcional demostrada. P4 opcional: indicación clara de selección local frente a episodio abierto, sin duplicar selectores.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 135–137; browser pose740-freke-missing.jpg.

**Incertidumbre:** La ruta original completa conservó la selección. V02 no registra la transición humana que habría producido la ausencia; no se atribuye a una pérdida automática.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t29).

### T31 — V02: FAIL

Observación humana ('Guion de pruebas'!K35:L35):

> No están listadas las discrepancias 406/397

**Reproducción:** Hallazgo localizado en informe histórico y actual; exposición UI comprobada vía API.

**Causa:** V02 apunta a F1.4.3 (cobertura), que no es la tabla de discrepancias. El informe guardado actual es más reciente, pero conserva exactamente declared 406 / observed [397].

**Clasificación:** Incorrect validation instruction; Usability problem.

**Código / propuesta:** No necesario para acceder al hallazgo. P5 opcional: enlace/aviso visible desde F1.4.3, usando el informe ya cargado.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API 007 y 192; sci008-reports.json; results-F1.4.md y docs/scientific-issues.md. Informe actual 4b12a861… y original1ac15ce3….

**Incertidumbre:** La API incluye el contenido de expanders estáticos. Se ejerció cargar el informe; la apertura visual de esos expanders no se filmó/capturó en este incremento.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t31).

### T32 — V02: Bloqueada

Observación humana ('Guion de pruebas'!K36:L36):

> No están listadas las discrepancias 406/397

**Reproducción:** Ejemplo incompatible ejercido; nota humana no corresponde a la finalidad de T32.

**Causa:** Cambiar sólo márgenes de la misma fase a 0/3 o10/3 produce compatibilidad parcial por intersección. Fase50 no intersecta el Shape de fase 4 y da rechazo explícito. La nota 406/397 no prueba un fallo de compatibilidad.

**Clasificación:** Incorrect validation instruction; Session-state or compatibility issue (expected); Insufficient evidence sobre la nota humana.

**Código / propuesta:** No necesario. P3 opcional para encontrar un rechazo concreto.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API158–176; rechazo exacto en snapshot172; restauración176.

**Incertidumbre:** No se corrige ni reinterpreta la nota original de T32; posible copia de T31 no demostrada.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t32).

### T33 — V02: Pendiente

Observación humana ('Guion de pruebas'!K37:L37):

> [Sin nota humana adicional; celda vacía]

**Reproducción:** Retorno al origen y viajes a los cuatro motores ejercidos.

**Causa:** Caso pendiente humano; no se demostró defecto. El destino Return to origin depende de desde dónde se abrió Workbench.

**Clasificación:** Usability problem; Not reproducible (no pérdida en ruta comprobada).

**Código / propuesta:** No necesario.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API139–140,155 y 205–222; A/Walid/Individual conservados tras cada motor.

**Incertidumbre:** Se comprobó el contexto mostrado, sin inspección intrusiva del estado privado del servidor; no todos los cursores internos independientes se igualan por contrato.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t33).

### T35 — V02: Pendiente

Observación humana ('Guion de pruebas'!K39:L39):

> No ejecutado. Instrucciones confusas

**Reproducción:** Liberación y reapertura explícitas ejercidas.

**Causa:** V02 no ubica claramente el expander sin prefijo ni describe que se debe volver a listar/cargar evidencia después de reabrir.

**Clasificación:** Usability problem; Missing prerequisite.

**Código / propuesta:** No necesario.

**Cambio del guion:** Sí: usar la ruta explícita propuesta para V03; mantener intactos el estado y la observación humanos de V02.

**Evidencia:** API138,141–154; metadatos de 3504 archivos sin cambios.

**Incertidumbre:** La liberación no es una promesa de RSS inmediata ni una política automática de evicción; TECH-005 se conserva.

[Ruta individual, controles y restauración](uat-001-manual-validation-reference.md#t35).
