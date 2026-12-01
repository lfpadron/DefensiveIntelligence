# F2.3 — Tactical Episode Explorer: resultados

Fecha: 2026-11-30. Validación local en Windows, Python 3.14.3 y Streamlit 1.67.0.

## Consolidación y alcance

F2.2 quedó consolidado, sin publicación, en
`bc868d687bd73aa5db29ef33c1abaddfa9835cf4`, sobre F2.1
`f611f5cc2ae4b9023e0c0eb65c5d4a7869f0008e`. La base pasó **341 pruebas**:
las 338 del anexo más tres regresiones de la corrección de interfaz.
También pasaron compileall, pip check, uv lock --check, ty y git diff --check.

F2.3 añade catálogo por fase oficial, filtros opcionales, resumen, línea temporal,
márgenes, navegación compartida y exportaciones descriptivas. Los motores F1 y
los resultados históricos no se modificaron. No se ejecutaron análisis F1 sobre
los originales, descargas, reconstrucciones de índices, publicación ni F3/F4.
SCI-001..012 y TECH-003/004 permanecen abiertos; elegibilidad **Unverified**.

## Pruebas y verificaciones

- **377 pruebas offline**: 341 existentes y 36 nuevas de F2.3. La suite bloquea
  conexiones de datos y usa fixtures en cachés temporales externos.
- Casos nuevos: fases duplicadas/desconocidas, roles ausentes, integridad y
  compatibilidad de informes, denominadores, cero/desconocido, filtros opcionales,
  orden por periodo, paginación, vacío/reset, bins sin interpolación, recortes y
  huecos, exportaciones, recuperación de un derivado corrupto y portabilidad de cwd.
- AppTest: ida/vuelta entre catálogo, XY y pose; márgenes; filtros; cambio de
  partido; selección compartida y liberación. Body Pose sigue disponible cuando
  faltan eventos o el índice XY derivado está dañado; no lo reconstruye.
- **28 interacciones HTTP** con una instancia real de Streamlit y su API local,
  incluyendo full/sample, anterior/siguiente, filtros, exportaciones y eliminación
  de enlaces de descarga obsoletos al cambiar la selección/configuración.
- Revisión visual en navegador: tabla, resumen, márgenes 5/5, línea temporal y
  esqueleto 3D real con 29/29 joints. Se corrigieron decimales excesivos y se
  unificaron colores por fuente. Navegación de retorno conserva la selección.
- compileall, ty sobre Python modificado/nuevo, pip check, uv lock --check y
  git diff --check: aprobados. Lockfile: 43 paquetes; sin dependencias nuevas.

La instancia de validación usa localhost:8507 y se detiene al terminar. La
instancia previa del usuario en el puerto 8501 no se detuvo. Las opciones de
agent API se pasaron solo por CLI, sin modificar la configuración del proyecto.

## Casos reales A–J

Partido de referencia **1925299**, exclusivamente con productos ya locales.
Revisión GitHub `4340d274572876239c154c90bc507a9b3250a656`; revisión del full Body
Pose en Hugging Face `a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a`.
Estos identificadores y conteos son parámetros de validación, no reglas de negocio.

| Caso | Resultado observado |
|---|---|
| A | 483 fases, sin duplicarlas por perspectiva ofensiva/defensiva; ocho categorías originales |
| B | 2 transiciones: fase 4, P1 XY `[281,435)`; fase 50, P1 XY `[5438,5549)` |
| C | Transiciones + defending quick breaks: 11 |
| D | Bloques: 321 = 66 high + 160 medium + 95 low |
| E | Fase 4, antes 2 s/después 3 s: XY 154 base/204 con márgenes; pose 385 base/510 con márgenes. Abre ambos exploradores y retorna conservando estado |
| F | Fase original 397, P2: 309 observaciones de la muestra. Se conserva fase declarada 406 y advertencia SCI-008; no se reescriben IDs |
| G | Fase 251 visible: XY 2/87 frames, utilizables 1/87; pose full 5/217 slots de fase, frente a 5 slots dentro de la extensión del archivo. Se muestran por separado |
| H | Selección dinámica de una fase cercana al inicio de periodo: fase 0, P1. Antes 10 s: recorte de 7.1 s a la extensión observada, 47 frames XY; sin cruce de periodo |
| I | Filtros, orden, anterior/siguiente, apertura XY/pose y retorno: 0 rescaneos completos de originales durante navegación, 0 descargas y 0 reconstrucciones |
| J | Fixtures con productos ausentes y entrada real 2017461 sin metadata/fases locales suficientes: apertura deshabilitada con explicación; no se descarga nada |

Las categorías restantes son defending_direct 42, chaotic 96 y defending_set_play
13; defending_quick_break contiene 9. No se creó una categoría disruption ni un
detector de rupturas. Los eventos dinámicos siguen siendo contexto de la fase.

## Rendimiento

Medición con `perf_counter`, proceso local de validación y archivos del sistema
operativo potencialmente calientes; no se purgó la caché del SO. La medición puede
coincidir con otras verificaciones, por lo que no es un benchmark aislado ni una
promesa de latencia. Los tiempos de navegación no son FPS de reproducción.

| Operación | Tiempo observado |
|---|---:|
| Primera apertura/construcción, incluyendo verificación de fuentes e informes | 6.93 s |
| Reapertura del catálogo persistido, volviendo a verificar fuentes/informes | 3.35 s |
| Reutilización en sesión, comprobación de stamps | 0.22 ms |
| Filtro | 0.23 ms |
| Ordenación | 0.46 ms |
| Construcción del contrato de selección | 0.057 ms |
| Preparación de Episode Summary | 0.043 ms |
| Primera apertura/verificación del índice XY existente | 0.118 s |
| Primera apertura/verificación del caché pose full existente | 2.31 s |
| Resolución de ventana XY / pose | 40 / 147 ms |
| Apertura desde UI con acceso preparado, XY / pose | 0.195 / 0.530 s |
| Regreso al catálogo | 0.068 s |

Pico de memoria del proceso: **335,110,144 bytes (~319.6 MiB)**, obtenido mediante
Windows `GetProcessMemoryInfo.PeakWorkingSetSize`; incluye lectura de informes,
apertura de índices y AppTest. Catálogo y manifiesto: aproximadamente 3.01 MB;
exportaciones de validación: aproximadamente 3.01 MB. La inspección de una ventana
solo consulta descriptores indexados y lee los frames seleccionados al visualizar.

## Integridad de originales

Los seis SHA-256, verificados antes/después, permanecen iguales:

| Producto | SHA-256 |
|---|---|
| Metadata | `f4345b32c0fdd7c9990df70050b3a74f57b1992cf762e20f2a4d309bd2fba7d2` |
| XY | `48528be40ad82fa3e2b232e1af8d311705f7d6d119925ef199d2b59ea36fd3c9` |
| Events | `2557acbdcba6547d764b9f7c277c3d7e81a4d58692d6c20c2bfa28625ae0cce3` |
| Phases | `a1682a736a9cf1c311cb799f0a949f7e023dca4ebaa9dd294b138e8929271274` |
| Pose sample | `eb10f537c5c3b3c80018d5670f16cb788b14a3529d0be0b36a077bd1b41aeb4a` |
| Pose full | `0415665098d594fb5681815000f7a6312037788a3237910a9f41bb8de5c336a0` |

## Evidencia y reproducibilidad

Todo lo siguiente está bajo el caché externo configurado, no dentro de Git:

- `derived/tactical-validation/2026-11-30/tactical-validation.json`: casos A–J,
  mediciones, hashes y ruta relativa de las exportaciones.
- `derived/tactical-validation/2026-11-30/agent/agent-results.json`: recorridos HTTP;
  `openapi.json` y `last-snapshot.json`: protocolo y estado final.
- `derived/tactical-validation/2026-11-30/visual/`: capturas
  `defensive-intelligence-f23-catalog.jpg`, `defensive-intelligence-f23-timeline.jpg`
  y `defensive-intelligence-f23-pose.jpg`.
- `derived/episode-exports/<identity>/`: catálogo completo/filtrado CSV, resumen,
  filtros, contrato, procedencia y manifiesto SHA-256.

Reproducir en cualquier clon, con los mismos datos previamente preparados:

```text
python -m pytest -q
python scripts/validate_tactical.py 1925299 <external-output-directory>
python scripts/validate_tactical_agent.py http://127.0.0.1:8507 1925299 <external-output-directory>
```

El segundo script requiere una instancia local de validación con agent API
activada explícitamente por CLI. No cambia puertos/configuración del usuario.
Los scripts reales no son pruebas offline para CI; las 377 pruebas sí lo son.

## Limitaciones y problemas encontrados

- Los informes históricos no proporcionan joints válidos por equipo y fase.
  La cobertura de contenedores del defensor se calcula con su propio denominador;
  la cobertura de todos sus joints permanece **desconocida**. No se inventa con
  `observaciones × 29`, ni se reanaliza el archivo completo para completarla.
- Celdas vacías de contadores históricos permanecen desconocidas, incluso cuando
  otros indicadores permiten sospechar cero. Por ejemplo, la fase 251 conserva
  sus cinco frames sin joints y el contador vacío de contenedores por separado.
- F1.2 conserva su limitación de manifiesto legado: se registra el hash actual del
  informe, sin afirmar una certificación histórica inexistente. F1.3/F1.4 sí
  exigen los checksums de sus manifiestos y todos los originales compatibles.
- Los bins de timeline mantienen su resolución original. No se puede determinar
  desde ellos la disponibilidad exacta dentro de una fracción de bin. La
  inspección indexada aporta recortes/huecos del episodio seleccionado, no joints
  agregados nuevos ni umbrales científicos de suficiencia.
- Permanecen los límites existentes de 6001 frames XY y 1501 frames pose. Una
  ventana demasiado larga se rechaza explícitamente. No se optimizaron FPS.
- Se corrigió un aviso de Streamlit por asignar simultáneamente default y Session
  State al selector de fuente pose. El servidor final no registra excepciones ni
  avisos nuevos; AppTest conserva su aviso esperado de contexto en modo bare.
- Dos ejecuciones iniciales bajo el sandbox no avanzaron en las pruebas de UI;
  se interrumpieron y se repitieron con acceso a procesos/temporales locales.
  Las ejecuciones completas autorizadas terminaron satisfactoriamente.
- No se probó despliegue remoto/GitHub Cloud, Linux/macOS, otros navegadores ni
  otros partidos completos. No se publicó para probarlos. La portabilidad se
  conserva mediante rutas relativas/configurables, lockfile y pruebas desde otro cwd.

## Estado de entrega

F2.2 está en el commit local indicado; F2.3 queda como cambios de trabajo revisables,
sin commit adicional ni push. Se modifican ocho archivos existentes de navegación,
documentación y prueba de vista habilitada; se añaden trece archivos de catálogo,
adaptadores, filtros, UI, exportación, pruebas, validadores y documentación.
No hay archivos originales, cachés, credenciales, rutas personales o servicios
propietarios incorporados al código. No se alteraron remotos ni se ejecutó
`subir_repo.bat`. El trabajo se detiene en F2.3.
