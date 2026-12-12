# UX-004 · Navegación guiada y localización de evidencia

11 de diciembre de 2026 · Streamlit 1.67.0 · Partido local 1925299 · Perfil Eco
Base `bd7b06a797a78bf226c8c06553f781f107c51f6f` · Pendiente de aceptación humana.

Las cinco mejoras están implementadas. **El criterio de no ejecutar nuevos análisis durante la validación quedó incumplido** por una ejecución adicional de calidad de la muestra F1.4. La referencia al informe original quedó restaurada. Se conservan los dos informes y el registro de la incidencia.

## Incidencia durante la comprobación de F1.4.3

Al repetir la captura en el navegador dirigí la interacción a `Load saved Body Pose report`. Hubo una espera agotada y, en ese intervalo, se generó otro informe de calidad de la muestra a las 16:29:31 de Ciudad de México. Los registros de interfaz disponibles no permiten establecer qué evento exacto activó el cálculo. El código del control de carga sigue leyendo el informe existente. Los recorridos por API registran la acción de carga y ninguna acción de análisis.

- La ejecución adicional usó la muestra local, validó eventos y fases, recorrió el XY local y construyó en memoria el índice temporal de sincronización de F1.4. Quedaron **18 archivos nuevos del informe y 5 registros de procedencia** en el almacenamiento externo. No hubo adquisición de datos. Los índices persistentes de reproducción y las cachés preparadas conservan sus tamaños y fechas.
- Cambió el puntero `metadata/pose-reports/1925299-sample.json`. Tres sesiones previas identifican el informe original de `2026-12-11T19:02:00.877216Z` con carpeta `4b12a861bcfe44b5b2cd36d90a025f1d`. El adicional es de `2026-12-11T22:29:31.674583Z`, carpeta `95a914999c2143778ef033e48f8b2f50`. Ambos manifiestos conservan la misma identidad.
- Verifiqué las huellas de ambos informes y restauré atómicamente la referencia previa. La recarga con `load_saved_pose` validó el SHA-256 original `57128958fec3647e66befc40311180851df0997ae83e37bef27a7f57c1c78a64`. De los 3 504 archivos externos iniciales fuera de validación, 3 503 conservan tamaño y fecha. El único con nueva fecha es el puntero restaurado. Se conservaron las 23 altas externas.
- El estado `WARNING`, `stage_a` y el contenido de `quality` coinciden al excluir sus métricas de rendimiento. También coinciden los mensajes SCI-008 observados antes y después. La captura publicada de P5 corresponde a la segunda pasada. El [registro de integridad](docs/evidence/ux-004/integrity.json) incluye huellas, altas externas y referencia activa.

## Resultado de cada propuesta

| Propuesta | Estado y cambio comprobado | Evidencia |
|---|---|---|
| P1 · Candidatos | Implementada. El ID aislado pasa a incluir periodo, inicio y primer final evaluado. El texto adjunto conserva el inicio incierto. | [Desplegable](docs/evidence/ux-004/p1-candidates.jpg) y API 34–44, 73–74, 98–114 |
| P2 · Articulaciones | Implementada para el jugador y fotograma activos. Se separa el aviso global de la ficha individual con nombre, ID, fotograma Pose, reloj, conteo y detección. La ausencia es explícita. | [F2.2 Walid](docs/evidence/ux-004/p2-walid.jpg) y [Freke](docs/evidence/ux-004/p2-freke.jpg) · [Workbench Walid](docs/evidence/ux-004/p2-workbench-walid.jpg) y [Freke](docs/evidence/ux-004/p2-workbench-freke.jpg) |
| P3 · Resultados | Implementada. Se muestran partido, catálogo, episodio, periodo, límites originales, márgenes, revisiones, equipo y población. Los dictámenes existentes distinguen listado preliminar y verificación de carga. La tabla identifica cada prefijo y clave completa. | [Listado](docs/evidence/ux-004/p3-listing.jpg), [carga](docs/evidence/ux-004/p3-loaded.jpg), [parcial](docs/evidence/ux-004/p3-partial.jpg) y [rechazo](docs/evidence/ux-004/p3-rejection.jpg) |
| P4 · Selección | Implementada. El resumen distingue selección local, ausencia de episodio compartido, coincidencia y diferencia. Las vistas F3 sin contexto indican cómo publicarlo con los botones existentes. | [Solo local](docs/evidence/ux-004/p4-local.jpg), [publicada](docs/evidence/ux-004/p4-shared.jpg) y [márgenes distintos](docs/evidence/ux-004/p4-different.jpg) |
| P5 · SCI-008 | Implementada. F1.4.3 explica la discrepancia solo si el informe sample contiene la regla y remite a F1.4.1 y F1.4.4. Se preservan índice declarado 406, observado 397 y la distinción respecto a phase_key. | [Referencia en cobertura](docs/evidence/ux-004/p5-sample.jpg), API 4 y comprobación del informe restaurado |

### Ejemplos y límites de interpretación

- `dbc-4aa6770cf81071d0` se presenta como `1H · 00:27.1–00:29.0 · dbc-4aa6770cf81071d0`. Inicio incierto, última observación verdadera XY 299 y primer final evaluado XY 300.
- `dbc-a27234ef0646f746` se presenta como `1H · 00:38.5–00:41.1 · dbc-a27234ef0646f746`. Última verdadera XY 420 y primer final evaluado XY 421. Se conservó la censura de Recovery sin extender la selección.
- Los seis selectores conservan sus valores, orden, claves, valores iniciales y callbacks. Se mantuvo `None` en los dos que lo admitían. La proyección de Recovery conserva cinco campos de presentación del candidato original para la huella, incluso si se abre sin Breakdown. No hay otra lectura para formatear las etiquetas.
- Antes, `Some players have no available joints` podía interpretarse como una ausencia individual. En Pose 740 a 28.600s, XY 296, Walid Shour 287934 tiene 29/29 y estado `detected`. M. Freke 50999 tiene 0/29 y estado `extrapolated`. Se comprobó también que al avanzar a Pose 741 permanece Freke. No se completan articulaciones.
- **Límite de P2**. La presentación no sustituye al jugador al consultar un fotograma o avanzar dentro del intervalo. Al abrir expresamente un intervalo diferente con `Open selected moment`, F2.2 conserva su inicialización histórica y puede elegir un jugador con articulaciones. La prueba existente exige ese comportamiento. La selección entre intervalos queda fuera de este cambio de presentación.
- Shape `2cb038be6be5` figura compatible en fase 4 con 2/3, parcial con 0/3 y excluido en fase 50 con `No authorized temporal intersection` y `Official episode identity differs`. R0/R1 y el recorrido directo de Workbench terminaron restaurados en fase 4 con 2/3. La tabla de carga puede conservar un contexto anterior mientras cambian los controles. Volver a listar y elegir expresamente las identidades.
- Antes de listar, o al dejar una dimensión sin elegir, la compatibilidad queda sin evaluar. Un listado local vacío y sin incidencias permite informar que no se hallaron resultados en ese alcance. Los descartes y errores de manifiesto muestran sus motivos. En Workbench se avisa si cambió el contexto de un listado anterior. No se añadió un segundo criterio de compatibilidad.
- Al volver de Workbench, Shape puede retener `User-selected team`. Restaurar `Analyzed team mode` a `Phase defending team` recuperó la vista histórica sin ejecutar `Calculate defensive shape` (API 94–96). Es una diferencia de configuración existente.

## Verificación

| Perfil de cierre | Resultado | Tiempo pytest | Tiempo del proceso de pruebas |
|---|---:|---:|---:|
| Development | 364 aprobadas | 51,89 s | 53,30 s |
| Regression sin conexión | 868 aprobadas | 79,48 s | 81,06 s |
| Regression final del parche | 868 aprobadas | 81,53 s | 82,88 s |

La última repetición siguió a la normalización del salto de línea final del inventario Markdown. Se compararon las identidades con el último Regression de FIX-001. Se conservaron las 853 y se añadieron 15. Los XML de cierre no contienen omisiones ni fallos. Se fijó un delta AST separado para los ocho módulos de interfaz modificados y una comparación específica de llamadas a selectores contra la base. Se mantuvieron las referencias anteriores y la prueba de cambio de intervalo.

La primera pasada Development detectó la falta de procedencia de catálogo en una entrada parcial de Workbench. Ahora se indica `unavailable`. Una ejecución focalizada aislada quedó pendiente y se detuvo. Su repetición completó 20 pruebas. La primera Regression dio 866 aprobadas y un fallo al cambiar de momento porque se había alterado la inicialización del jugador. Se restauró la regla previa y se añadió una prueba del avance dentro del intervalo actual. Los recuentos de la tabla corresponden a la repetición completa posterior.

- [Ruta de cierre por API](docs/evidence/ux-004/api-route.json) con 131 acciones y [ruta directa a Workbench](docs/evidence/ux-004/api-workbench-direct.json) con 63 acciones en sesión independiente. El segundo recorrido precedió a la restauración de la inicialización de intervalo de F2.2. La ruta final volvió a comprobar ambas vistas de jugador. Se verificaron 204 observaciones XY, 510 de Pose, la navegación sin publicar, los retornos y los dos conjuntos de anclas.
- [Observaciones visuales](docs/evidence/ux-004/ui-observations.json) con 13 capturas. Se verificaron la lista de candidatos F3.2, F2.2, Individual Analysis, F3.5A y sus rechazos, el resumen F2.3 y SCI-008. La carga explícita de SB.4 desde catálogo, los restantes selectores de candidato, la sesión sin traspaso en F3 y los cuatro retornos de motor se verificaron por API. No se atribuye verificación visual nueva a todos los controles.
- Los gestos de cámara, región y selección gráfica, la fluidez de reproducción, todas las capas, la liberación de referencias y la apertura de fase 251 siguen como pasos manuales donde se indica. Se verificó la opción de fase 251 sin abrirla. No se exportaron nuevos resultados científicos.
- [Guía V03 con R0, R1 y R2](docs/ui-manual-validation-reference.md) y [delta CSV](docs/ux-004-validation-delta.csv) con 30 casos, incluidos los 18 sin PASS humano. Las instrucciones anteriores y los campos de observación y estado proceden de V02. El libro permanece igual, con 19 PASS, 4 FAIL, 12 bloqueados y 2 pendientes. La validación técnica no cambia esos resultados.
- [Inventario Markdown](docs/ui-navigation-inventory.md), [CSV](docs/ui-navigation-inventory.csv) y [JSON](docs/ui-navigation-inventory.json) regenerados con 116 referencias, incluidas las documentales, y 682 controles o componentes. Las referencias de documentación no crean nuevos selectores.

### Evidencia visual representativa

Las trece capturas están enlazadas en la tabla de propuestas.

![P1. Dos candidatos con inicio y final evaluado](docs/evidence/ux-004/p1-candidates.jpg)

![P2. Walid Shour con 29 articulaciones y aviso global](docs/evidence/ux-004/p2-workbench-walid.jpg)

![P2. M. Freke en el mismo instante con cero articulaciones](docs/evidence/ux-004/p2-workbench-freke.jpg)

![P3. Identidad histórica incompatible en la fase 50](docs/evidence/ux-004/p3-rejection.jpg)

![P4. Los márgenes editados localmente difieren del episodio publicado](docs/evidence/ux-004/p4-different.jpg)

![P5. Referencia a la discrepancia de la muestra en F1.4.3](docs/evidence/ux-004/p5-sample.jpg)

## Integridad y alcance

Huellas coincidentes de 6 originales, 7 análisis históricos y 38 archivos analíticos protegidos. Se validaron los 24 archivos originales de F4.1, los vínculos y las huellas del paquete revisado y las 14 declaraciones. La identidad permanece en `09f880f620eae4dc06f69f5e6049b008bea251f90284b0093266733e9f639de9`. D06 sigue en PENDING_JUSTIFICATION, D11 en PENDING_APPROVAL y D12, D13 y D14 en NOT_AUTHORIZED. Sin congelación, F4.2, contacto con el proveedor ni publicación.

## Archivos y revisión independiente

- En `src/defensive_intelligence/` se añadieron `guided_ui.py` y `evidence_ui.py`. Cambiaron `app_ui.py`, `tactical_ui.py`, `pose_ui.py`, `pose_explorer_ui.py`, `breakdown_ui.py`, `recovery_ui.py`, `intelligence_ui.py`, `workbench_ui.py` e `intelligence_projections.py`.
- En automatización cambiaron `scripts/build_ui_inventory.py`, `scripts/test_profile.py` y `tests/test_ui_inventory.py`. Se añadieron `tests/fixtures/ux004-ui-delta.json` y `tests/test_guided_ui.py`.
- En documentación cambiaron la guía manual y las tres ediciones del inventario. Se añadieron `docs/.gitignore` para incluir solo el nuevo CSV, el delta, `docs/evidence/ux-004/` y este informe.
- Git local en `master` con HEAD sin cambios respecto de `origin/master`. UX-004 comprende 16 archivos modificados y 24 nuevos. Se entrega un parche binario local separado contra la base. Se comprobó su aplicación en una carpeta temporal con los archivos de la versión de partida y se compararon los 40 archivos resultantes, incluidas las 13 imágenes. No se preparó ningún archivo en el índice ni se creó un commit.
- UAT-001 permanece separado con sus cambios previos en `.gitignore`, `CODEX_TASK.md`, `results-UAT-001.md`, `docs/uat-001-*` y `docs/evidence/uat-001/`. Sus huellas permanecen iguales. Las instrucciones de entrega de UX-004 constan en este informe.

Los servidores temporales de validación están cerrados. El trabajo se detiene a la espera de aceptación explícita.
