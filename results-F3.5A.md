# F3.5A — Defensive Episode Intelligence

Ejecución iniciada el 2026-12-01; cierre técnico el 2026-12-02,
America/Mexico_City. Las evidencias conservan el directorio fechado al inicio.

Implementada la ficha integrada de episodios con cuatro dimensiones independientes,
resolución de evidencias históricas, catálogo de momentos, tres visualizaciones,
exportaciones y navegación con retorno. Elegibilidad: **Unverified**.
No se inició F3.5B ni F4. La validación técnica no constituye validación científica.

## Baseline, alcance y cambios

F3.4 quedó consolidada en el commit local independiente
`88a02c5d96161dda8472b1276744c81be7323618`, posterior al baseline F3.3
`ff7835ebc6d0bee7cb35a1687ee31c99776d02db`. Antes del commit pasaron las
547 pruebas originales en 54,37 s, compileall, pip check, lock offline, ty y
git diff --check. No se reescribió historia ni se modificaron remotos.

F3.5A añade nueve módulos `intelligence_*`, dos validadores y 46 casos de prueba.
Los cambios en interfaces existentes se limitan a `app_ui.py`, `tactical_ui.py`
y `readiness_ui.py`. Los archivos que participan en los hashes analíticos de
F3.1–F3.4 permanecen intactos. Los nuevos adaptadores tienen versión y hashes
propios; sus cambios crean identidades de exportación distintas.

El contrato independiente de Streamlit conserva selección, márgenes, identidades,
configuraciones ejecutadas, ventanas efectivas, poblaciones, anclas, jugadores,
dominios de frame, procedencia, estados, calidad, advertencias e incertidumbre/
censura resumidas. No contiene las tablas originales completas. El resolver
verifica fuentes, versiones, implementación, checksum y dependencias padre/hijo.
Los resultados alternativos se seleccionan explícitamente; ausencias o
incompatibilidades no provocan cálculos. Un motor sin resultado se puede abrir
en sus controles existentes sin ejecutar su análisis.

La UI nueva está en inglés y mantiene seis vistas exclusivas: Overview, Shape,
Breakdown, Recovery, Readiness y Observation Quality & Provenance. Se conservan
las interfaces individuales y el estado compatible al regresar. Documentación:

- `docs/defensive-episode-contract.md`: contrato, compatibilidad y procedencia.
- `docs/defensive-episode-visualizations.md`: metodología de las tres vistas.
- `docs/tactical-workbench-state.md`: contrato de estado futuro, sin implementar F3.5B.
- `docs/roadmap.md` y `docs/f3.5-design-backlog.md`: secuencia aprobada y F6 OPTIONAL.
- README, contrato común, decisiones, cuestiones científicas y deuda actualizados.

## Pruebas automatizadas y entorno

Entorno Windows, Python 3.14.3, Streamlit 1.67.0 y Plotly 6.9.0, reutilizando
el entorno y las dependencias bloqueadas existentes; sin nuevas dependencias.

| Comprobación final | Resultado |
|---|---|
| pytest offline | **593 passed en 65,33 s**: 547 originales + 46 F3.5A |
| compileall de src, app y validadores | Correcto |
| pip check | No broken requirements found |
| uv lock --check --offline | Correcto, 43 paquetes |
| ty de módulos nuevos, Readiness UI y validadores | All checks passed |
| git diff --check | Correcto; avisos informativos CRLF→LF |
| Streamlit AppTest | Incluido en la suite: vistas, exportación, ausencia de análisis/recargas |
| Servidor Streamlit real | 53 interacciones iniciales y 60 de cierre, sin errores |

Los tests offline bloquean red. Cubren compatibilidad, padres, configuraciones,
fuentes, periodos, poblaciones, anclas, jugadores, intervalos, dominios XY/Pose,
momentos oficiales/derivados/manuales, censura, proporciones negativas y >100%,
tiempos individuales/combinados, matriz angular, ausencia de métricas, reutilización,
retorno, apertura de motores ausentes, exportaciones y portabilidad de rutas.

El servidor temporal se ejecutó desde un directorio de trabajo diferente al
repositorio, con ruta absoluta a app.py y dirección local 127.0.0.1:8508. Se
inspeccionaron visualmente Anatomy, Fingerprint y Matrix en el navegador real.
El registro final no contiene traceback, errores de serialización Arrow ni avisos
por asignar simultáneamente default y session_state a widgets.

## Validación real A–L

Sólo partido **1925299**, Brisbane Roar / Perth Glory, 2024-12-21. Fuentes locales
SkillCorner: GitHub `4340d274572876239c154c90bc507a9b3250a656` y Hugging Face
`a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a`. IDs y valores se usan como parámetros
de validación, nunca como reglas de negocio.

| Caso | Evidencia y resultado |
|---|---|
| A | Cuatro resultados compatibles. Fase 4, P1, XY [281,435), márgenes 2/3 s; 204 frames seleccionados, reloj [25,1;45,5) s. |
| B | `dbc-4aa6770cf81071d0`: onset 281, confirmación 286, pico representativo 296, final evaluado 300; inicio incierto conservado. |
| C | Primer regreso combinado XY 323 / 31,3 s; 2,7 s desde pico, estabilidad 0,1 s, sin confirmación. Proporciones históricas verificadas con tolerancia absoluta 1e-6 puntos porcentuales. |
| D | `dbc-a27234ef0646f746`: CENSORED_BY_SELECTION_LIMIT, 4,8 s disponibles de 5 s solicitados. Sin ampliar la selección ni convertir censura en ausencia definitiva. |
| E | 16 jugadores históricos, 11 cambios confirmados, **4 puntos conjuntamente evaluables** en axial/post-displacement/confirmation. Los restantes conservan razones de ausencia y sus valores originales. |
| F | Fase 397/P2, resultado full y ventana propia; 3 jugadores con movimiento NOT_EVALUATED. Catálogo histórico verificado conserva SCI-008: muestra declarada 406 frente a observada 397, y cobertura por scope sample/full. |
| G | Fase 251: rechazada conversión del intervalo XY incompatible con reloj Pose. El resultado histórico de intervalo Pose explícito conserva 1 NOT_EVALUATED y 2 CENSORED; no se inventa sincronización. |
| H | hull_area: cero candidatos, Recovery Not applicable; Shape y Readiness siguen disponibles de forma independiente. |
| I | Población, ancla y configuración diferentes: Incompatible. Intervalo solapado distinto: Partially compatible, con contexto propio. |
| J | Ruta literal Tactical → integrada → Shape → Breakdown → Recovery → Readiness → Body Pose → Match Replay → regreso; además retorno individual desde cada motor. Márgenes 2/3 s conservados. |
| K | Inventario sin parsear análisis; siete cargas explícitas para los casos, 52.028.821 bytes JSON leídos; cero descargas, reconstrucciones o llamadas analíticas. Cambiar vistas reutiliza proyecciones: cero recargas. |
| L | SHA-256 idénticos antes/después para seis originales y siete análisis históricos utilizados, incluidos padres verificados. |

Identidades principales del caso A:

| Motor | Identidad |
|---|---|
| Shape | `2cb038be6be552d3171ca03f8f35a19a4107c5e3b227e4ed30e0862d120dbf74` |
| Breakdown | `e98a877b01aecf4199ca197e7c8d94aa2e4ea88af0adf431d45b4ad2aca33a4f` |
| Recovery | `f44726194d69de625490c020a1177dab6afa9a543c3925c7cb64edc67cf63097` |
| Readiness | `aaf8d81d94c1ba7493d91be2edb018f03654a3357e723a9065dc55bfac36691b` |

Breakdown reutiliza ANY de 16 indicadores, referencia fija de 1 s, incremento
relativo >20% y persistencia 0,5 s. Recovery conserva banda simétrica relativa
10%, ALL, persistencia 0,5 s y horizonte 5 s desde el pico. No se optimizaron
parámetros por resultados favorables.

| Indicador | Proporción en regreso combinado | Primer regreso individual desde ancla | Confirmación individual |
|---|---:|---:|---:|
| nearest_median | 118,301953950843% | 0,5 s | 2,6 s |
| ball_centroid | 85,797638275167% | 0,2 s | 2,6 s |
| ball_second | 113,695583782421% | 2,7 s | No disponible |

Las magnitudes se refieren a anclas originales de evaluación, no a supuestos
cruces simultáneos individuales. Los valores >100% se muestran sin recorte.
Una confirmación individual no equivale a confirmación del criterio combinado.

## Rendimiento y memoria

Mediciones del proceso final de validación, separado del proceso Streamlit.
Frío significa proceso/resolver nuevo; no se vació ni controló la caché del
sistema operativo. No son benchmarks aislados ni garantías de latencia.

| Operación | Segundos | RAM residente tras operación |
|---|---:|---:|
| Verificación de fuentes / apertura fría | 2,334 | 52.928.512 B |
| Inventario de manifiestos | 0,974 | 59.019.264 B |
| Carga Shape | 0,150 | 81.461.248 B |
| Carga Breakdown | 0,169 | 86.437.888 B |
| Carga Recovery | 0,037 | 86.740.992 B |
| Carga Readiness de 16 jugadores | 0,572 | 171.241.472 B |
| Tres rondas de vistas calientes | 0,394 | 176.590.848 B |
| Reutilización caliente de proyección verificada | 0,0021 | 176.664.576 B |
| Exportación integrada | 0,548 | 177.635.328 B |
| Liberación de referencias integradas | 0,144 | 152.530.944 B |

Pico del proceso final de validación: **218.013.696 B**, aproximadamente 208 MiB.
Proyecciones serializadas: Shape 1.902.847 B, Breakdown 239.393 B,
Recovery 138.813 B y Readiness 6.057.961 B. El contrato evita duplicar las
tablas completas; la proyección Readiness conserva diagnósticos por observación.

El proceso Streamlit real se midió por su PID de servidor, separado del lanzador
Python y del cliente de validación. Primera sesión registrada (`agent-final`):

| Operación | Segundos | RAM residente |
|---|---:|---:|
| Estado inicial | 1,817 | 156.545.024 B |
| Abrir evidencias existentes | 1,133 | 177.954.816 B |
| Cargar los cuatro resultados | 2,060 | 295.735.296 B |
| Exportar | 1,903 | 298.233.856 B |
| Abrir Readiness individual | 8,558 | 667.738.112 B |
| Abrir Body Pose | 3,365 | 705.126.400 B |
| Liberar referencias integradas | 1,717 | 715.390.976 B |

Los cambios ordinarios de vista/dominio/métrica tardaron 0,421–1,206 s, incluyendo
rerender y protocolo local. Pico de esa sesión: **829.218.816 B**. El cliente de
validación alcanzó 32.817.152 B, independiente del servidor.

La segunda sesión de cierre y la revisión visual se hicieron sobre el mismo
servidor caliente, con otras referencias de sesión retenidas: pico acumulado
**1.343.979.520 B** y residente tras liberar la ficha **1.302.032.384 B**.
La carga de cuatro resultados tardó 2,326 s y la exportación 2,299 s. El retorno
caliente a Readiness tardó 3,591 s. Estos datos muestran el coste de conservar
varios motores/sesiones, no un pico atribuible íntegramente a Readiness.

TECH-005 permanece abierta. La liberación manual sólo afecta a la integración;
otros motores, sesiones y el asignador Python pueden retener RAM. No se
implementó eliminación, retención automática ni política de evicción.

## Almacenamiento, exportaciones y evidencias

Todo permanece bajo la caché externa configurable `DI_DATA_DIR` (o su ubicación
predeterminada); ninguna ruta personal es necesaria para ejecutar el proyecto.
Inventario final, incluidas revisiones históricas conservadas:

| Directorio bajo derived | Archivos | Bytes |
|---|---:|---:|
| defensive-shape | 72 | 160.970.229 |
| defensive-breakdown | 520 | 730.717.276 |
| defensive-recovery | 154 | 123.400.376 |
| defensive-readiness | 158 | 739.593.436 |
| defensive-readiness-exports | 195 | 423.285.012 |
| defensive-episode-exports | 84 | 58.768.918 |
| pose-replay | 8 | 702.908.830 |
| replay-index | 2 | 9.404.885 |

El paquete final del episodio/configuración ocupa **8.658.840 B** en
`derived/defensive-episode-exports/291f34dcb0fc318bf6a21782c42becaa8649cd47714410da4ee1068aeafa7068/`.
Incluye los ocho JSON/CSV requeridos, `manifest.json` y tres SVG estáticos.
Los once archivos de contenido tienen tamaños y SHA-256 en el manifiesto.
Las representaciones estáticas son resúmenes: las tablas adjuntas conservan
valores completos, estados ausentes/censurados y referencias. Las iteraciones
previas se retuvieron y explican la diferencia entre paquete final y almacenamiento
total; no se eliminaron evidencias.

Evidencia bajo `derived/intelligence-validation/2026-12-01/`:

- `validation.json`: casos A–I/K/L, mediciones, hashes, identidades e inventario.
- `agent-final/agent-results.json`: primera sesión real, 53 interacciones.
- `agent-closure/agent-results.json`: ruta literal y retornos, 60 interacciones.
- `final-checks.json`: comandos finales, salidas, códigos y tiempos.
- `final-audit.json`: estado Git, integridad de exportaciones y cierre del servidor.
- `episode-anatomy.jpg`, `recovery-fingerprint.jpg`, `readiness-matrix.jpg`:
  capturas reales inspeccionadas; sin modificar sus datos.
- `streamlit-final.stdout.log` y `streamlit-final.stderr.log`: servidor local.

## Problemas encontrados, decisiones y límites

Se corrigieron durante la revisión: mezcla de tipos de episode_id que disparaba
un aviso Arrow; defaults de widgets en Readiness que competían con session_state;
selección de candidato en handoffs; categorías de Fingerprint que solapaban
candidatos; reducción circular axial/direccional de referencias relativas;
cobertura insuficiente del objetivo geométrico; y duplicación temporal de campos
EPV start/end. Los valores de evento sin reloj propio quedan identificados como
contexto, sin inferir una marca de medición. Una aserción de prueba que buscaba
la palabra projection en todo el JSON se sustituyó por una comprobación estructural
al añadir hashes de adaptadores. El validador usa el campo real qc_issues para
verificar SCI-008 y la carpeta correcta de exportaciones Readiness.

La apertura de evidencias verifica por streaming los hashes de archivos locales;
esto lee bytes de los originales para integridad, pero no reprocesa tracking ni
Body Pose. La ficha consume derivados. La navegación explícita a los exploradores
reutiliza los índices existentes y puede leer ventanas visuales acotadas. No se
repitieron análisis de calidad ni se reconstruyeron índices válidos.

El límite de 128 MiB del JSON histórico es operacional, no un presupuesto de RAM.
Los SVG resumen la evidencia y no son una reproducción idéntica de la interfaz.
Las ventanas y anclas de Matrix se eligen mediante identidades históricas explícitas;
una configuración nueva se calcula únicamente desde el motor correspondiente.
Las pruebas reales de navegación se realizaron antes del último enriquecimiento
del contrato exportado y de la ruta para motores sin resultado; estos cambios se
verificaron después mediante la suite completa, AppTest y exportación real final.

No se probaron Linux/macOS, despliegue remoto, un clon limpio en otra máquina,
largas sesiones productivas ni rendimiento sostenido de reproducción. No se
afirma aceptación científica, causalidad, mirada, percepción, reacción cognitiva,
éxito defensivo o asociación validada. SCI-001–022 y TECH-001–005 siguen abiertas.
No se identificó un criterio funcional F3.5A pendiente dentro del entorno probado;
las limitaciones anteriores se mantienen explícitas.

## Estado Git y cierre

Rama local existente: `master`. HEAD permanece en el baseline F3.4 `88a02c5`.
Los cambios F3.5A se entregan en el árbol de trabajo, sin commit adicional ni
publicación. No se ejecutó subir_repo.bat, no se tocaron remotos y no se añadieron
datos, cachés, secretos ni binarios de evidencia al repositorio. La auditoría
registra la lista completa de archivos modificados/nuevos y las diferencias.
Resultado de la auditoría: 10 archivos modificados, 17 nuevos y 38 archivos
analíticos históricos sin cambios. Servidor temporal 8508 cerrado; las instancias
Streamlit del usuario se conservaron.

F3.5A concluida técnicamente. Detenerse aquí y esperar autorización para F3.5B.
