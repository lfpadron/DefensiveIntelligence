# F3.5B — Tactical Workbench, Single Screen

Validación técnica local del 2026-12-02 (America/Mexico_City). Elegibilidad:
**Unverified**. La presentación de evidencia histórica no valida científicamente
las métricas ni clasifica éxito defensivo. No se inició F4 ni F6.

## Baseline y alcance

F3.5A se consolidó mediante el commit local independiente
`5f6512000e0d422c338727eabbf1a10ac0ee63ae`, después de 593 pruebas offline
(60,56 s), compileall, pip check, lock offline, ty del incremento y diff check.
No se modificaron remotos ni se publicó el repositorio.

F3.5B añade seis módulos `workbench_*`, tres scripts de validación/inspección
y 41 casos de prueba. Sólo adapta `app_ui.py` y `tactical_ui.py` entre las
interfaces preexistentes. Los motores analíticos históricos permanecen intactos.
Estado, controlador, resolución de frames, presentación, navegación y exportación
son independientes de la identidad científica de cada resultado.

Se implementaron las cuatro perspectivas exclusivas, momentos oficiales/derivados/
manuales, un reloj común, selección regional y de jugador, esqueleto 3D y secuencia,
capas, calidad, métricas contextuales, Anatomy, Fingerprint y Matrix, navegación
con retorno y paquetes de exportación. La UI nueva está en inglés. Sólo se utiliza
el partido local 1925299 y ventanas acotadas recuperadas de índices existentes.

Documentación: [Workbench](docs/tactical-workbench.md),
[contrato de estado](docs/tactical-workbench-state.md),
[reloj](docs/workbench-playback.md),
[perspectivas](docs/workbench-perspectives.md),
[contrato integrado](docs/defensive-episode-contract.md).
README, roadmap, backlog F6 OPTIONAL, decisiones, registro científico y deuda
técnica están actualizados. Coaching Stories queda registrado, sin implementar.

## Pruebas y entorno

Windows, Python 3.14.3, Streamlit 1.67.0 y Plotly 6.9.0. Se reutilizaron el entorno
y las dependencias bloqueadas; no se añadieron dependencias ni servicios externos.

| Comprobación | Resultado |
|---|---|
| Suite offline | 634 aprobadas en 61,37 s: 593 históricas + 41 nuevas |
| Streamlit AppTest | Cuatro vistas exclusivas, jugador, paso, Play/Pause, slider y retorno |
| Transferencias en tests | Bloqueadas; la validación real bloquea también análisis, descargas, rescaneos y reconstrucciones |
| Compileall, pip check, lock offline | Aprobados; lock offline: 43 paquetes |
| ty del incremento | Aprobado; diagnósticos heredados separados |
| ty de todo `src` | 168 diagnósticos heredados en 17 archivos históricos; TECH-006 OPEN |
| Navegación Streamlit | 244 interacciones, dos sesiones y tres rondas por sesión |
| Navegador real | Cuatro perspectivas inspeccionadas; selección gráfica y reproducción verificadas separadamente |
| Integridad | Seis originales y siete análisis históricos conservan sus SHA-256 |

La suite cubre estado serializable, dominios XY/Pose, coincidencias exactas,
ausencias, relojes solapados, conflictos, persistencia de cursor/jugador/región,
zoom, jugadores sin joints, compatibilidad, población, gráficos, navegación,
reutilización, liberación, exportación y ejecución desde otro directorio.
Un test específico reproduce un evento atrasado del slider pausado durante Play.
Los controles de tipo del incremento no sustituyen una comprobación limpia de
todo el repositorio: TECH-006 documenta esa limitación explícitamente.

## Casos reales A–N

Los identificadores siguientes son parámetros de validación y no constantes de
negocio. Procedencia: revisiones SkillCorner GitHub
`4340d274572876239c154c90bc507a9b3250a656` y Hugging Face
`a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a`.

| Caso | Evidencia y resultado |
|---|---|
| A | Fase 4, periodo 1; márgenes 2/3 s; 204 descriptores XY y 510 Pose en [25,1;45,5). Apertura desde catálogo y selección compartida |
| B | `dbc-4aa6770cf81071d0`: inicio XY 281, confirmación 286, pico 296, final 300. Se conserva inicio incierto |
| C | Primer regreso XY 323 a 31,3 s; Fingerprint navega a ese reloj original. No se inventa confirmación combinada |
| D | Tactical → Orientation → Regional → Individual → Regional → Tactical conserva reloj, jugador y región; las referencias efectivas se resuelven por fuente |
| E | Región real alrededor del jugador seleccionado; contiene posturas y marcadores sin joints. Las métricas colectivas existentes permanecen idénticas |
| F | Walid Shour, 287934, postura evaluable a 28,6 s / Pose 740; esqueleto 3D, secuencia y métricas existentes. Selector accesible y selección gráfica verificados |
| G | Jugador real sin joints: ausencia explícita; no se dibuja una postura ficticia |
| H | `dbc-a27234ef0646f746` conserva `CENSORED_BY_SELECTION_LIMIT`; no se amplía la ventana |
| I | Fase 397, periodo 2: SCI-008 visible; sample y full permanecen separados |
| J | Fase 251 conserva el rechazo de conversión Pose; XY sigue disponible. No se fuerza sincronización |
| K | Fixtures sin fuente/métricas y apertura real sólo XY: funcionamiento parcial sin análisis ni descarga automática |
| L | Acceso desde Tactical Explorer, Episode Intelligence, Breakdown, Recovery y Readiness, más regreso conservando configuración |
| M | Tres rondas del runtime y seis rondas del servidor; cero lecturas completas adicionales de resultados, consultas nuevas de ventana, descargas, rescaneos o reconstrucciones durante la reutilización medida |
| N | Seis originales y siete análisis contrastados antes/después y con el baseline F3.5A |

El navegador verificó selección de jugador mediante un pequeño rectángulo sobre
un único marcador (T. Mrčela, 560989), preservando región y tiempo. Matrix abrió
Individual Analysis en el jugador/instante originales (27,1 s; XY 281), mostrando
la falta de observación Pose exacta. No se afirma que un clic simple funcione
uniformemente en todos los navegadores; el rectángulo de un punto y el selector
de plantilla son alternativas verificadas. Una selección de varios puntos no
escoge automáticamente el más favorable.

## Rendimiento, memoria y almacenamiento

Las mediciones completas están en los JSON externos. «Frío» significa nuevo
runtime/resolver/proceso; la caché del sistema operativo no se vació ni controló.
No se atribuye el pico acumulado del proceso exclusivamente a un motor.

Medición independiente de referencia (`final/validation.json`): apertura XY con
verificación 0,513 s; apertura del índice Pose full existente 2,966 s; proyecciones
compatibles iniciales 1,145 s. Render de perspectivas 0,006–0,020 s y exportaciones
0,021–0,028 s, sin incluir transporte ni pintura del navegador. Tres rondas
calientes de presentación/reproducción/gráfico: 7,790 s; liberación: 0,099 s.
Pico 290,26 MiB y memoria final 235,76 MiB en ese proceso independiente.

La prueba de navegación `closure/agent/agent-results.json` incluye 244 acciones:
servidor inicial 148,0 MiB, máximo de vida 1254,89 MiB y final 1121,68 MiB;
cliente de validación máximo 31,26 MiB. Promedios: perspectiva 0,762 s,
región 0,746 s, jugador 0,699 s, gráfica 0,731 s, exportación 1,158 s,
liberación 2,347 s y apertura Workbench 1,463 s. Son mediciones de ese recorrido,
anterior a los últimos ajustes de callbacks del reproductor, no un benchmark
del navegador final. La comprobación visual posterior cubre esos ajustes.

La regresión final en navegador completó las cuatro perspectivas a velocidad 4×
y se detuvo en el límite autorizado, sin errores de consola: Tactical 2,10
actualizaciones/s (159 slots omitidos); Orientation 2,08 (413); Regional 2,04
(413); Individual 1,73 (414). A velocidad 1× Orientation midió 1,91/s y 389
slots omitidos. Son saltos de la rejilla nominal, no datos interpolados ni FPS
de GPU. La cadencia de solicitudes se ajustó a max(0,5 s, dos veces la duración
del panel anterior) después de observar fallos con solicitudes cada 0,1 s.

TECH-005 permanece OPEN. Hay memoria retenida tras liberar Workbench; otras
vistas, cachés existentes y el asignador mantienen referencias/capacidad. Estas
mediciones no demuestran por sí mismas una fuga. El caché de presentación tiene
un máximo de 12 observaciones; XY conserva su límite de 512 y Pose 32. No hay
una política global de presupuesto RAM ni eliminación automática de históricos.

Inventario de derivados conservados al cierre:

| Familia | Archivos | Bytes |
|---|---:|---:|
| Workbench exports (todas las iteraciones) | 192 | 9 615 599 |
| Defensive Shape | 72 | 160 970 229 |
| Defensive Breakdown | 520 | 730 717 276 |
| Defensive Recovery | 154 | 123 400 376 |
| Defensive Readiness | 158 | 739 593 436 |
| Pose replay | 8 | 702 908 830 |
| Índice XY | 2 | 9 404 885 |

El inventario, incluyendo evidencias de validación, se guarda en
`release/final-audit.json`. Se conservan
todas las iteraciones previas de derivados y exportaciones; ninguna se eliminó.
Los archivos grandes originales se verifican por hash, pero su acceso visual
usa índices y segmentos acotados. La lectura secuencial para SHA-256 no equivale
a reprocesar el tracking o analizar de nuevo Body Pose.

## Evidencias y exportaciones

Raíz configurable: `$DI_DATA_DIR/derived/workbench-validation/2026-12-02`
(con el directorio de caché externo predeterminado cuando no se define DI_DATA_DIR).
No se incluyen estos datos ni capturas en Git.

| Artefacto | Contenido |
|---|---|
| `baseline.json` | Commit F3.5A y controles previos |
| `release/validation.json` | Casos A–N, referencias, tiempos, hashes e inventario de derivados |
| `closure/agent/agent-results.json` | 244 interacciones y memoria separada cliente/servidor |
| `release/pytest.txt`, `release/checks.json` | Resultado final de pruebas y herramientas |
| `release/final-audit.json` | Estado Git, fuentes analíticas, almacenamiento y manifest de evidencias |
| `release/tactical-action.jpg`, `release/orientation-action.jpg`, `release/regional-action.jpg`, `release/individual-action.jpg` | Capturas reales de las cuatro perspectivas a 28,6 s |
| `browser-four-perspectives.json`, `browser-deselect.txt`, `browser-orientation-paced.txt`, `player-selection.txt`, `matrix-navigation.txt` | Estado visible, selección gráfica y regresiones de reproducción |
| `release/*.svg` | Representaciones estáticas de las cuatro perspectivas |

Los paquetes bajo `derived/tactical-workbench-exports/<hash>` contienen seis JSON,
un SVG y manifest SHA-256: estado, selección/momento, referencias compatibles,
perspectiva/región/jugador, métricas contextuales y procedencia. La identidad
incluye los hashes de implementación de Workbench. No se copian tablas históricas
completas. La exportación individual es XZ estática; la vista interactiva es 3D.

## Problemas, decisiones y límites de aceptación

La inspección real detectó fallos que AppTest y la API no exponen: un evento
atrasado del slider reiniciaba el reloj y ciertos reruns producían errores de
árbol delta en el cliente. Se separó el slider de reproducción, se protegió la
propiedad del reloj y se movieron las acciones temporales a callbacks anteriores
al render. El panel usa contenedores estables y una cadencia ajustada a las mediciones.
También se protege la deselección del botón de perspectiva: siempre se mantiene
una vista activa, con prueba offline y comprobación real del estado seleccionado. Las evidencias finales distinguen
los intentos fallidos de los recorridos correctos.

La frecuencia efectiva es la medida del servidor; no se promete vídeo a 10/25 FPS
ni se atribuye esa frecuencia a la pintura del navegador. Los saltos nominales
se muestran y no generan observaciones sintéticas. No se midió FPS de GPU/cliente.
La actualización de código requiere reiniciar la sesión/proceso para evitar
instancias de clases antiguas durante desarrollo.

Linux/macOS, un clon remoto limpio, otros navegadores y rendimiento de producción
no se probaron. No se publicó ni se descargó nada para verificarlos. Se conserva
portabilidad de rutas y dependencias y la ejecución local desde otro directorio.
SCI-001–023 y TECH-001–005 siguen abiertas; no se resolvieron cuestiones científicas
previas fuera de alcance. TECH-006 registra el tipado heredado.

Git al cierre: rama `master`, HEAD `5f6512000e0d422c338727eabbf1a10ac0ee63ae`;
11 archivos modificados y 14 nuevos (25 en total), sin datos, cachés ni temporales.
Los 38 archivos incluidos en la auditoría analítica histórica conservan sus bytes.
F3.5B queda como cambios locales revisables sobre el baseline F3.5A. No se altera
la historia ni se crea un commit de F3.5B sin necesidad. Al cierre se detienen
únicamente los servidores de validación; la instancia del usuario se conserva.
Detenerse aquí y esperar autorización para la siguiente fase.
