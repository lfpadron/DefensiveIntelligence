# Resultados F3.3 — Defensive Recovery Engine

Fecha: 2026-12-01. Implementación y validación local completadas. Elegibilidad:
**Unverified**. Recuperación geométrica no equivale a recuperación táctica eficaz.

## Baseline y alcance

Se reutilizó el commit F3.2 existente
`7dfe294dbd0aa8c7b16fe2b89923ccc7f9a42f2e`, comparado con F3.1 `86d7fbb`:
29 archivos de código/documentación/pruebas, sin originales ni cachés. No se creó
otro commit equivalente ni se reescribió historia. Antes de modificar F3.3:
**464 pruebas offline aprobadas en 38,01 s**, compileall, pip check, uv lock
--check --offline, ty y auditoría Git. El primer intento dentro del sandbox no
completó pytest y uv encontró acceso denegado en su caché; se repitieron con los
permisos normales autorizados y aprobaron. No fue un fallo de la aplicación.

Se leyó el anexo; estaba truncado al inicio del caso A. El usuario proporcionó
las secciones 19–22 restantes durante el trabajo, incorporadas a esta validación.
La metodología se escribió antes del motor. No se cambió ningún motor analítico
F1/F2/F3.1/F3.2 ni el código histórico del contrato incluido en sus hashes.

Nueva vista **3 · Defensive Intelligence → Defensive Recovery — F3.3**, con
acción desde Breakdown, selección de uno/varios candidatos compatibles, referencia
congelada, horizonte, banda, tolerancia, ANY/ALL, persistencia y ejecución explícita.
Incluye estados/censura, métricas independientes, observación/contexto, timeline,
comparación espacial, navegación y exportaciones. Sin dependencias nuevas.

## Pruebas automatizadas y aplicación

* **509 pruebas offline aprobadas en 45,29 s**: las 464 previas y 45 nuevas.
* Tras el ajuste final de conservación de parámetros: **7 pruebas runtime/AppTest
  aprobadas en 6,34 s**. Ninguna prueba histórica fue eliminada; la comprobación
  de vista futura F3.3 se actualizó a vista disponible sin análisis automático.
* compileall, pip check, ty de módulos/cambios/scripts/pruebas y lock offline
  aprobados. 43 paquetes resueltos; requisitos/lock sin cambios.
* git diff --check sin errores de whitespace. Git avisa de normalización CRLF/LF
  en algunos archivos; no afecta la ejecución.
* **38 interacciones HTTP reales** con agent API de Streamlit, en una instancia
  separada ligada a localhost. Se revisó el log del servidor sin traceback ni
  advertencias nuevas. La instancia temporal se detiene al cerrar la validación.

Los fixtures cubren recuperación completa/parcial/no observada, regreso sin
persistencia, salidas/reentradas, undershoot >100%, referencias fijas/rolling/
seleccionadas congeladas, cero/insuficiencia, tolerancias absolutas/relativas,
ANY/ALL, picos distintos, tiempos con signo, huecos/relojes duplicados/periodos,
frames vacíos, sustitución y pérdida de jugadores, flags desconocidos/extrapolados,
balón ausente, jugadores comunes y sensibilidad entre poblaciones. La exclusión
por participación/expulsión conserva sus pruebas F3.1; la pérdida de miembros se
prueba también en Recovery sin atribuir una causa no observada.

Se verifica censura por selección/periodo/fuente/huecos, no evaluabilidad, ancla
final desconocida, contratos/CSV/JSON/hashes, navegación XY/Pose mediante fixtures,
portabilidad desde otro cwd y ausencia de lecturas/recalculos no solicitados.
La extensión sintética calcula únicamente XY 43–49 y, al ampliar el horizonte,
solo XY 50–54; no recalcula el tramo previo ni usa todo el intervalo autorizado
cuando el horizonte solicitado es menor.

## Fuentes y compatibilidad real — casos A, B y C

Solo partido **1925299**, Brisbane Roar–Perth Glory, 2024-12-21, revisión
`4340d274572876239c154c90bc507a9b3250a656`. Se verificó y cargó el análisis F3.2
`e98a877b01aecf4199ca197e7c8d94aa2e4ea88af0adf431d45b4ad2aca33a4f` con su F3.1
padre, identidades/hashes de fuentes, código y derivados. Configuración histórica:
fase 4/P1, equipo fijo 1802, outfield, ANY de 16 indicadores, referencia fija de
1 s, incremento relativo >20%, persistencia 0,5 s. Se comprobó igualdad de los
candidatos completos con la evidencia histórica; no se repitió su detección.

Selección autorizada: XY 281–434 oficiales con 2 s antes y 3 s después; observaciones
XY 261–464, relojes [25,1;45,5) s, 204 registros. Ninguna ampliación real.

| Candidato | Inicio | Confirmación F3.2 | Último true | Final evaluado | Soporte | Pico representativo |
|---|---:|---:|---:|---:|---:|---:|
| dbc-4aa6770cf81071d0 | 281 | 286 | 299 | 300 | 1,8 s | XY 296, 28,6 s, nearest_median |
| dbc-a27234ef0646f746 | 395 | 400 | 420 | 421 | 2,5 s | XY 417, 40,7 s, ball_centroid |

El inicio de A conserva su incertidumbre. Se conservaron los picos individuales
distintos del representativo. Referencias congeladas en [26,1;27,1) s, con
10 observaciones/10 slots y cobertura 1,0 por indicador:

| Indicador | Mediana (m) | SD poblacional (m) | MAD (m) |
|---|---:|---:|---:|
| nearest_median | 8,685990682 | 0,668695670 | 0,617981079 |
| ball_centroid | 16,233251801 | 1,602367824 | 1,451412388 |
| ball_second | 12,741185370 | 2,825373594 | 2,832945895 |
| ball_nearest | 6,928293458 | 1,399448457 | 1,172359258 |

## Resultados iniciales

Configuración Recovery inicial: indicadores disparadores originales, banda
simétrica relativa ±10%, ALL, persistencia 0,5 s, horizonte 5 s desde el pico
representativo. A usa nearest_median/ball_centroid/ball_second; B usa
ball_centroid/ball_nearest.

**A: RETURN_OBSERVED_NOT_CONFIRMED.** Primer regreso combinado en XY 323,
31,3 s: 4,2 s desde inicio, 3,7 s desde confirmación F3.2, 2,7 s desde pico y
2,3 s desde final evaluado. Estabilidad observada 0,1 s; una salida posterior.
No confirmación. Horizonte completo [28,6;33,6), 50/50 observaciones evaluables.
En ese primer regreso, magnitud/proporción por indicador:

| Indicador | Magnitud (m) | Proporción | Residual (m) |
|---|---:|---:|---:|
| nearest_median | 3,603686765 | 118,301954% | −0,557509889 |
| ball_centroid | 2,795697044 | 85,797638% | 0,462780812 |
| ball_second | 6,682258102 | 113,695584% | −0,804933865 |

**B: CENSORED_BY_SELECTION_LIMIT.** Sin regreso combinado observado. Ventana
solicitada [40,7;45,7), efectiva [40,7;45,5): 4,8 s, 48/48 observaciones
evaluables de 50 slots solicitados. Faltan 0,2 s de autorización; no se buscaron.
No significa que la defensa nunca se recuperó.

## Sensibilidad — casos D y H

32 configuraciones × dos candidatos: tolerancias 5/10/15/20%, persistencias
0,5/1/2/3 s, ALL/ANY, banda simétrica, horizonte 5 s. Se conservaron resultados,
anclas, estabilidad, censura, identidad, configuración y tiempos de cada escenario
en `validation.json`; no se seleccionó una configuración óptima.

| Candidato / regla | Criterio cumplido | Regreso sin confirmar | No observado en ventana completa | Censurado sin regreso |
|---|---:|---:|---:|---:|
| A / ALL | 1 | 11 | 4 | 0 |
| A / ANY | 13 | 3 | 0 | 0 |
| B / ALL | 0 | 0 | 0 | 16 |
| B / ANY | 1 | 11 | 0 | 4 |

Los 32 resultados B conservan además censura de seguimiento, incluso si su estado
principal registra regreso/confirmación. Por ejemplo, B con ANY/20%/0,5 s tiene
primer regreso a 41,1 s y confirmación a 45,4 s en una entrada posterior;
la estabilidad del tramo confirmado es 0,5 s. No se unen las salidas intermedias.
A con ALL/20%/0,5 s confirma a 31,6 s, con 0,6 s de estabilidad observada.

Horizontes 3/5/10/15 s con los demás valores iniciales: A conserva regreso sin
confirmación en ventanas completas. B con 3 s termina sin regreso observado;
con 5/10/15 s conserva solo 4,8 s efectivos y censura de selección. Nunca se
extendió automáticamente la búsqueda. Las censuras por periodo/fuente/huecos
se probaron con fixtures, sin descargar ni abrir otra selección real.

## Casos E, F, G e I

E: se cargó el análisis histórico hull_area sin candidatos; salida Recovery vacía,
estado de flujo **No breakdown candidates**, sin inventar recuperaciones.
F: fase 251 histórica, 0/2 observaciones F3.2 evaluables; flujo **Breakdown analysis
not evaluated**, Recovery vacía. Los fixtures verifican vacíos/huecos dentro de
una búsqueda iniciada y que no se conviertan en regresos.

G: en el mismo XY 281, hull_area full_team=1577,7134 m² (11 jugadores),
outfield=1111,10495 m² (10), detected_full_team=detected_outfield=362,7824 m²
(6). Diferencia simultánea entre poblaciones, **no recuperación temporal**.
Se exportan referencias propias, valores/denominadores de las cuatro poblaciones,
IDs comunes, detección/extrapolación, composición y contexto. No ground truth.

I: verificador independiente por ordenamiento/mediana, aritmética directa y
segmentación temporal separada del motor: **66.623 comparaciones numéricas,
error máximo 0**, tolerancias absoluta 1e−9 y relativa 1e−10. Se verifican
referencias/bandas/magnitud/proporción/residual/tasa, anclas, persistencia,
estabilidad, decisiones, estados y censura de cada escenario real. Esto valida
la implementación aritmética; no es evaluación científica del criterio.

## Navegación, visualización y reutilización — J y K

38 interacciones reales: Tactical → Shape → Breakdown cargado → Recovery →
Replay → Recovery → Shape → Recovery → Breakdown → Recovery → Tactical.
Se conservaron fase, candidatos, configuración compatible y márgenes oficiales
2/3 s. Se comprobaron reset, filtros conservados, paneles, capas, anclas,
exportación de 9 archivos básicos y exportación seleccionada con contrato/SVGs.
No se pulsó Body Pose ni Confirm extended shared selection con datos reales.

La revisión adicional en navegador confirmó **First return → cursor 62 → XY 323
a 31,3 s**, junto al frame real representativo XY 275 a 26,5 s. Capturas
`defensive-recovery-timeline.jpg` y `defensive-recovery-spatial.jpg` en la carpeta
externa de evidencia. Formas y símbolos corresponden a observaciones originales;
ninguna formación sintética representa la mediana.

Durante toda la validación numérica se bloquearon transferencias, lectura Pose/
archivos comprimidos, reconstrucción de índices, QC histórico, nuevo F3.2,
recalcular F3.1 y lectura de filas XY tras abrir/verificar las fuentes. Contadores:
**0 transferencias, 0 lecturas Pose, 0 lecturas XY analíticas nuevas, 0
reconstrucciones, 0 extensiones reales**. Cambiar parámetros reutilizó referencias
y diagnósticos; capas/cursor/vistas usan evidencia ya calculada.

## Rendimiento y almacenamiento

Mediciones de una ejecución Windows; caché fría significa derivado nuevo, no
caché del sistema operativo controlada. Pico de memoria del proceso completo:
239.161.344 bytes (228,08 MiB), no atribuible exclusivamente al detector.

| Operación | Tiempo |
|---|---:|
| Apertura/verificación XY y contexto | 0,550 s |
| Primer análisis de ambos candidatos, con persistencia del derivado | 0,767 s |
| Congelación de referencias | 0,00609 s |
| Preparación de diagnósticos/calidad | 0,18610 s |
| Detección inicial | 0,00281 s |
| Matriz de 32 configuraciones y verificaciones independientes | 18,523 s |
| Acceso caliente en memoria, incluida verificación del padre | 0,474 s |
| Acceso caliente en disco, incluida verificación del padre | 0,497 s |
| Tres exportaciones (conjunto y dos candidatos) | 0,200 s |
| Dos figuras y cuatro geometrías SVG | 0,208 s |

Derivado inicial: 1.644.044 bytes. Las medidas finales de navegación y cambio de
parámetros están en `agent/agent-results.json` y `validation.json`. No se afirman
FPS ni rendimiento de reproducción. Inventario numérico al validar: 152 archivos
Recovery, 122.440.859 bytes; 76 archivos de exportaciones, 16.730.925 bytes;
cero derivados de métricas extra. Incluye iteraciones anteriores conservadas.
El inventario final tras UI figura en `final-preservation.json`, con conjuntos
compatibles separados del total retenido. TECH-005 permanece abierto.
Inventario final: 154 archivos Recovery, 123.400.376 bytes y 39 conjuntos
compatibles; 76 archivos exportados, 16.722.869 bytes; cero métricas extra.

## Artefactos, preservación y límites

Todo resultado está fuera del repositorio, bajo la caché configurada:
`derived/recovery-validation/2026-12-01/` contiene validación, matriz, hashes,
logs, protocolo/snapshots HTTP, capturas y auditoría final.

Exportaciones principales en `derived/defensive-recovery-exports/`:

* Conjunto: `6b80fcd9c9e94ece9c1436e27db1eb7a800d96332c301e68b7eef285f2a8435d`.
* A: `e8eb8178d7ccdb8d6be9a28a58a1ca39e09109652ac184ca4884d521393c1fc4`.
* B: `a52d740a5c80de8d4d0cd1a92bb826665266cb41d10a22c67586e7cfd1abc799`.

Cada exportación incluye las seis tablas CSV solicitadas, summary/configuration
JSON y manifest SHA-256; las seleccionadas agregan contrato y SVGs reales.
Unidades, denominadores, referencias, anclas, configuración y fuentes se conservan.

Hashes de originales utilizados, idénticos antes/después:

| Fuente | SHA-256 |
|---|---|
| Metadata | f4345b32c0fdd7c9990df70050b3a74f57b1992cf762e20f2a4d309bd2fba7d2 |
| XY | 48528be40ad82fa3e2b232e1af8d311705f7d6d119925ef199d2b59ea36fd3c9 |
| Events | 2557acbdcba6547d764b9f7c277c3d7e81a4d58692d6c20c2bfa28625ae0cce3 |
| Phases | a1682a736a9cf1c311cb799f0a949f7e023dca4ebaa9dd294b138e8929271274 |

No descargas, lectura/reprocesamiento Pose, cambios de originales, nuevos índices,
QC histórico, publicación, cambios de remotos ni ejecución de subir_repo.bat.
La extensión real, transferencia real a Body Pose, Linux/macOS, clon limpio y CI
remoto no se ejecutaron. La extensión/ruta Pose se verificaron con fixtures.
Sin nuevas dependencias; rutas/cachés portables y fuentes exclusivamente abiertas.
La instancia temporal 8507 quedó cerrada; la instancia del usuario en 8501
permaneció activa y no se reinició.

SCI-001–016 y TECH-001–005 siguen abiertos; se documentan SCI-017/018. No se
resolvieron cuestiones científicas previas. No se implementó Readiness,
Alternative Reorganization, F3.5 ni F4. F3.3 queda como cambios locales revisables:
30 archivos, 10 modificados y 20 nuevos, exclusivamente Python/Markdown.
El trabajo se detiene aquí a la espera de nueva autorización.
