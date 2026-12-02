# F3.4 — Defensive Readiness Engine

Fecha: 2026-12-01, America/Mexico_City. Partido exclusivo: **1925299**.
Estado: implementación y validación local completadas; **Eligibility: Unverified**.
F3.5 y F4 no iniciados. No publicación, descarga ni modificación de originales.

## Baseline y alcance

F3.3 se consolidó localmente en `ff7835ebc6d0bee7cb35a1687ee31c99776d02db`,
tras **509 pruebas** aprobadas (44,42 s), compilación, dependencias, lockfile,
tipado y auditoría de exclusión de datos. Se preservó el commit F3.2
`7dfe294dbd0aa8c7b16fe2b89923ccc7f9a42f2e` y sus identidades analíticas.
F3.4 se entrega como cambios locales revisables sobre ese baseline, sin commit
automático del nuevo incremento ni cambios de remotos.

Se documentó la metodología antes de calcular métricas. Se revisó el tutorial
oficial de la revisión GitHub `4340d274572876239c154c90bc507a9b3250a656`,
incluyendo `src/features/pose_orientation.py`, blob
`22d07b8a1db592927de2e6b8daa3390d90b49ad0`. El frente estimado usa el vector
hombro izquierdo→derecho rotado +90°, conservando ejes axiales, incertidumbre,
casos degenerados y una opción exclusivamente axial. No se adoptó su asociación
redondeada al frame XY ni una etiqueta automática de fiabilidad.

La aplicación ofrece orientación anatómica y relativa, postura, dinámica circular,
movimiento observado con baseline estrictamente previo, sensibilidad hipotética,
calidad por métrica y censura. No estima mirada, percepción, atención, intención,
reacción cognitiva, rendimiento biomecánico, éxito defensivo o un índice compuesto.

## Pruebas automatizadas

* **547 passed en 41,05 s**, suite offline completa, incluyendo las 509 anteriores.
* **38 passed** de Readiness tras el último ajuste de sus vistas (4,12 s).
* Fixtures: geometrías conocidas, transformación rígida, joints ausentes/nulos/
  no finitos, degeneración, rodilla a 90°, circularidad 359→1 y axial 179→1,
  resultantes opuestas, ambigüedad de signo, huecos y cambios de periodo,
  baseline sin futuro, movimiento previo, cruce transitorio frente a inicio
  confirmado, persistencia, ausencia y censura, perturbación reproducible,
  sincronización exacta, configuración finita, exportaciones y navegación.
* AppTest: ejecución explícita, seis vistas, parámetros, cursor, exportaciones,
  transferencia a Body Pose y retorno con resultado conservado.
* Compilación, `pip check`, `uv lock --check --offline` (43 paquetes) y tipado
  de los módulos/scripts nuevos. No dependencia añadida.

La primera suite intermedia encontró una expectativa antigua que trataba F3.4
como vista futura; se actualizó para comprobar la entrada sin análisis automático.
Una prueba AppTest quedó bloqueada en el entorno restringido: se detuvieron sólo
sus procesos y la misma prueba pasó en ejecución local autorizada. No se
detuvieron los procesos Streamlit del usuario.

## Datos reales: muestra primero

La muestra verificada contiene **309 frames y 143.637 entradas originales de
articulaciones**. Se mantuvo SCI-008: fase declarada **406**, asociación temporal
observada **397**. Los objetos originales compartidos por muestra y completo
coincidieron en sus **309 frames**, sin convertirlo en validación anatómica externa.

La comprobación independiente de la muestra realizó **87.124 comparaciones**:
NumPy vectorial y complejo para ejes, longitudes, ángulos, orientación relativa,
estadísticos circulares, cambios angulares, desplazamiento, velocidades,
persistencia y estados. Tolerancias: absoluta `1e-6`, relativa `1e-10`;
error máximo observado `8,21e-13`. Se verificó también la política axial y la
reutilización sin lecturas nuevas. Sólo después se abrió el completo preparado.

## Datos reales: ventanas del completo

Se ejecutaron **15 casos**, con **124.162 comparaciones independientes** adicionales.
Los identificadores siguientes son parámetros de validación, no reglas de negocio.

| Caso | Evidencia |
|---|---|
| A | Fase 4, P1, selección histórica de 204 XY, márgenes 2/3 s; 510 registros Pose preparados; cálculo inicial sobre 125 instantes y 16 identidades del equipo seleccionado |
| B | `dbc-4aa6770cf81071d0`: anclas XY 281, 286, 296 y 300; incertidumbre del inicio preservada |
| C | `dbc-a27234ef0646f746`: anclas XY 395, 400, 417 y 421 |
| D | Primer retorno histórico A, XY 323 / 31,3 s, sin inventar una confirmación; B conserva su situación censurada F3.3 |
| E | Fase 397, P2; correspondencia muestra/completo y ventana propia sin baseline previo suficiente: movimiento NOT_EVALUATED |
| F | Selección dinámica de fases high_block, medium_block y low_block, sin depender de candidatos |
| G | Fase 251: rechazo explícito de conversión incompatible; intervalo Pose consistente previo con 156 observaciones jugador/frame sin joints; estados NOT_EVALUATED/CENSORED |
| H | 400 observaciones jugador/frame con sincronización exacta y 1.600 Pose-only en A; dos diferencias de flag; relojes coincidentes entre P1/P2 conservan sus periodos |
| I | 18 escenarios: dos candidatos × ventanas 0,2/0,5/1 s × perturbaciones 0/2/5 cm, con tres patrones y semilla explícita |
| J | Recalculo independiente de geometría, circularidad, postura, dinámica, movimiento y estados; total muestra+completo **211.286 comprobaciones** |
| K | Navegación real integrada y transferencias antes pendientes hacia Body Pose |
| L | Parámetros, vistas y reutilización sin descargas, reconstrucciones ni lecturas completas; hashes finales preservados |

El conjunto A incluye miembros del equipo de los metadatos con XY entregado,
incluidos ocho sin orientación del torso evaluable. No certifica un once activo.
El criterio exploratorio produjo 11 cambios de movimiento confirmados y cinco
sin cambio confirmado dentro de la ventana; **no son recuperaciones, puntuaciones
de preparación ni evaluaciones tácticas**. Los resultados por jugador, ancla,
configuración, cobertura y censura están en las exportaciones.

La matriz no eligió una configuración ganadora ni utilizó EPV como objetivo.
El error numérico máximo del recálculo independiente del completo fue `1,14e-12`.
En el primer candidato, las perturbaciones de 2 cm alcanzaron diferencias
angulares de 6,13° (lados opuestos) y 8,55° (direcciones sembradas); a 5 cm,
13,36° y 20,28°. Son máximos entre métricas/observaciones del escenario, no error
real, intervalos de confianza ni un umbral de calidad. La traslación común
preservó la geometría hasta redondeo numérico.

## Problemas encontrados y tratamiento

1. **Relojes Pose regresivos en el límite P1.** Frame 75600: 3023 s;
   75601: 2902,08 s; 75602: 2781,16 s. El mapeador existente rechazó la
   selección completa de fase 251 porque frames y relojes no concordaban.
   Se conservó el rechazo y se validó un intervalo explícito anterior, sin
   reparar datos ni forzar simultaneidad. Se observaron además 25 frames
   iniciales vacíos/unassigned: no se les inventó periodo ni ancla temporal.
2. **Disponibilidad de postura.** Un jugador inicial podía carecer de joints y
   producir un gráfico vacío. La vista inicial elige una postura disponible;
   una selección sin joints muestra su ausencia explícita. Se corrigió también
   la presentación de JSON nulo y el aviso por valor de widget duplicado.
   Las observaciones ausentes siguen presentes en los resultados y denominadores.
3. **Formato temporal y navegación.** Se preserva la selección ante dos formas
   equivalentes de escribir el mismo timestamp. Cambiar realmente de episodio
   no arrastra un candidato o equipo incompatible.
4. **Memoria.** TECH-005 continúa abierta. Pico del proceso de validación completa:
   **2.057.666.560 bytes (~1,92 GiB)**; muestra: 1.073.733.632 bytes. No se añadió
   política de eliminación ni se borraron resultados históricos.

## Aplicación real y evidencias visuales

**47 interacciones HTTP** sobre Streamlit 1.67 verificaron el flujo
Tactical → Breakdown → Recovery → Readiness → Body Pose → retorno → Match Replay,
además de Shape, retorno al catálogo y conservación del ancla/parámetros/márgenes.
Se ejecutaron las transferencias reales Breakdown → Body Pose y Recovery → Body
Pose que estaban pendientes por la prohibición de lectura de las fases anteriores.

La inspección de navegador mostró el esqueleto real de **J. O’Shea (51002)**,
Pose **653**, P1, **25,12 s**, con **29/29 joints**, detección original y ejes
anatómicos superpuestos; también el mapa con ejes axiales/frente estimado y
vectores geométricos. Las capturas se conservan como `readiness-individual.jpg`
y `readiness-map.jpg` en la evidencia externa. No se dibujaron conos de visión.

El servidor de verificación utilizó un puerto local separado (8507), sin cambiar
la configuración permanente ni apagar la instancia del usuario. La Agent API
sirvió para ejecutar la aplicación; las capturas verificaron el renderizado real.
La última ejecución repitió las 47 interacciones con Streamlit arrancado desde
un directorio de trabajo diferente al repositorio; el log final quedó sin errores.

## Rendimiento y almacenamiento

Mediciones locales, sin promesa de FPS ni rendimiento multiplataforma:

| Operación | Medición |
|---|---:|
| Apertura fría de fuentes/índices, auditoría independiente | 7,30 s |
| Lectura fría de ventana, 510 estados Pose y 102 accesos XY exactos | 2,16 s + 0,148 s de consulta |
| Ventana caliente | 0 lecturas originales; consulta de índice ~0,131 s |
| Geometría anatómica, 2.000 observaciones jugador/frame | 0,284 s |
| Ensamblado de observaciones, incluyendo esa geometría | 0,817 s |
| Dinámica circular / movimiento / sensibilidad | 0,032 / 0,016 / 0,038 s |
| Cálculo total con observaciones preparadas | 1,047 s |
| Matriz de 18 escenarios | 4,97 s, sin releer estados Pose |
| Reutilización de resultado en disco / memoria | 0,353 / 0,0028 s |

`anatomical_seconds` es parte de `observation_assembly_seconds`; no deben sumarse
como etapas disjuntas. El archivo `final-audit.json` incluye tiempos de generación
de SVG, figura 3D y timeline; `agent-results.json` contiene cada navegación y
render de servidor, y los manifiestos registran exportación. No se midió latencia
de pintura GPU ni se optimizó reproducción a 25 FPS.

Inventario final: **78** carpetas de resultados Readiness retenidas, **39**
compatibles con la implementación final al auditar; **710.199.793 bytes** de
análisis y **423.285.012 bytes** de exportaciones. Incluye iteraciones previas,
conservadas deliberadamente. Pose replay: **702.908.830 bytes**; índice XY:
**9.404.885 bytes**. El inventario completo externo conserva también F1–F3.3.

## Integridad y procedencia

GitHub: `4340d274572876239c154c90bc507a9b3250a656`.
Hugging Face Pose: `a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a`.
SHA-256 antes/después y al cierre, todos iguales:

| Original | SHA-256 |
|---|---|
| Metadata | `f4345b32c0fdd7c9990df70050b3a74f57b1992cf762e20f2a4d309bd2fba7d2` |
| XY | `48528be40ad82fa3e2b232e1af8d311705f7d6d119925ef199d2b59ea36fd3c9` |
| Events | `2557acbdcba6547d764b9f7c277c3d7e81a4d58692d6c20c2bfa28625ae0cce3` |
| Phases | `a1682a736a9cf1c311cb799f0a949f7e023dca4ebaa9dd294b138e8929271274` |
| Pose muestra | `eb10f537c5c3b3c80018d5670f16cb788b14a3529d0be0b36a077bd1b41aeb4a` |
| Pose completo | `0415665098d594fb5681815000f7a6312037788a3237910a9f41bb8de5c336a0` |

Se bloquearon explícitamente descargas, recorridos de archivo Pose, constructores
de índices y reanálisis históricos durante la validación. El hash del ZIP implica
leer sus bytes comprimidos, autorizado para integridad; no implica reprocesar
Body Pose completo. No se ejecutó `subir_repo.bat`.

## Entregables y reproducción

Código: módulos `readiness_*`, integración de navegación, pruebas offline y
scripts `validate_readiness.py`, `validate_readiness_full.py`,
`validate_readiness_agent.py`, `audit_readiness.py`. Documentos: README,
metodología, motor/calidad/persistencia/censura, integración, contrato común,
decisiones, cuestiones científicas y deuda técnica. Backlog F3.5 aprobado:
Defensive Episode Intelligence, Anatomy of a Defensive Breakdown y Defensive
Recovery Fingerprint, **sin interfaz ni motor F3.5**.

Evidencia externa, relativa a `DI_DATA_DIR` o a la raíz de caché predeterminada:

* `derived/readiness-validation/2026-12-01/sample-validation.json`
* `derived/readiness-validation/2026-12-01/full-validation.json`
* `derived/readiness-validation/2026-12-01/final-audit.json`
* `derived/readiness-validation/2026-12-01/agent/agent-results.json`
* `derived/defensive-readiness/<identidad>/analysis.json` y manifiesto
* `derived/defensive-readiness-exports/<identidad>/`: ocho CSV, JSON y SVG

Los scripts aceptan partido, identidades y carpeta de evidencia como argumentos.
No hay rutas de usuario ni candidatos reales codificados en los módulos de negocio.
La ejecución de la aplicación sigue siendo `streamlit run app.py` desde un clon
con dependencias instaladas; datos y cachés permanecen externos.

Estado Git al cierre: **13 archivos modificados y 23 nuevos**, todos Python o
Markdown; 36 archivos auditados. No datos, cachés, credenciales ni rutas personales
incorporados al código. Los motores analíticos históricos y el archivo del
contrato común conservaron sus hashes. `git diff --check` pasó; sólo avisos
habituales de normalización CRLF/LF. No cambios de remotos ni publicación.

No ejecutado: clon remoto/CI Linux/macOS, calibración anatómica independiente,
validación cognitiva/táctica, modelos predictivos, análisis de causalidad,
significancia estadística, rendimiento biomecánico, evaluación F4 o política de
evicción. La comprobación matemática valida la implementación, no esas hipótesis.
SCI-001–022 y TECH-001–005 permanecen abiertas. Se detiene el trabajo en F3.4.
