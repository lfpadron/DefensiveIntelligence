# UAT-001 — Resultados de investigación V02

2026-12-11. Diagnóstico/documentación finalizados; correcciones propuestas pendientes de
autorización. No se cambió la aplicación ni se sustituyeron resultados humanos.

## Registro humano y base real

Fuente: `Defensive_Intelligence_Guion_Validacion_V02_results.xlsx`, Guion de pruebas,
K5:L41. **19 PASS, 4 FAIL, 12 Bloqueada, 2 Pendiente**; 37 casos,18 no PASS.
SHA-256 del libro antes/después:
`9d9bd2735454a35df23fc9f40e187cf1c4888e442f81a7b8f8739f2cfd6ce0dc`.
No se editó ni se produjo un reemplazo XLSX.

Git inicial limpio en `bd7b06a797a78bf226c8c06553f781f107c51f6f` (`actualizar títulos`).
UX-003, FIX-001 y la limpieza de títulos F3 ya están incorporados en esa base.
Se confirmó el uso de selección canónica en la reparación de Readiness y su evidencia
de validación; el handoff histórico también se volvió a ejercer sin AttributeError.
La referencia del V02 a b360eb7/833 casos y FIX-001 pendiente está desactualizada.

## Hallazgos principales

| Caso | Resultado actual, separado de la observación humana |
|---|---|
| T21 / DIAG-001 | Shape 2cb038be6be5… existe, verifica hash/implementación/fuentes, aparece y carga como compatible para fase 4/2–3. No se reprodujo su ausencia. Los cambios de equipo/población no lo ocultaron. La causa exacta humana queda abierta. |
| T23–T29 / DIAG-002 | La ruta completa conserva selección. Una sesión nueva reproduce el bloqueo si sólo se elige la fila en T08 y se navega directamente a F3.5B. El botón Open Tactical Workbench publica la selección. No se demostró que ésta fuera la causa del incidente humano. |
| T12 / DIAG-003 | Esqueleto válido verificado visualmente: Walid Shour, Pose 740,28.60 s,29/29 joints. Mrčela en Pose 666 y Freke en Pose 740 ofrecen ejemplos reales sin joints. El aviso general puede coexistir con un esqueleto válido. |
| T17–T19 | Dos candidatos y ocho anclas verificadas; selector localizado. A muestra retorno31.3 s sin confirmación conjunta; B conserva censura por 0.2 s de horizonte fuera de selección. |
| T20 | FIX-001 vigente. La prohibición temporal del V02 debe retirarse de V03. Ningún nuevo análisis Readiness. |
| T28 | Instrucción incorrecta: T27 deja Tactical View, cuyo siguiente frame es XY 297/28.700 s. Para Pose 741/28.640 s debe volver a Individual Analysis. Ambos recorridos comprobados. |
| T31 / DIAG-004 | La discrepancia406/397 está en ambos informes. La UI la expone en F1.4.1 stage_a y F1.4.4 issues; V02 apunta a F1.4.3. |
| T32 | Ejemplo incompatible verificado usando fase 50: No authorized temporal intersection. Márgenes distintos con intersección sólo producen compatibilidad parcial. La nota humana406/397 de esta fila no demuestra un problema de compatibilidad. |
| T33/T35 | Ida y vuelta a origen y cuatro motores preserva el contexto Workbench comprobado. Release Workbench references libera memoria de trabajo; reapertura requiere volver a listar/cargar. No borra archivos. |

No se confirmó un nuevo defecto científico. Las propuestas P1–P5 son mejoras de
presentación/diagnóstico, **no implementadas**: etiquetas de candidato, aviso de joints
por jugador, diagnóstico de compatibilidad, explicación del handoff y enlace a SCI-008.
No se relajan reglas de compatibilidad ni se infieren nuevas categorías.

## Comprobaciones realizadas

- Ruta normal mediante API de la instancia local:222 acciones; segunda sesión nueva:13.
  Sin inyección de estado, cálculos nuevos, preparación de caché ni reconstrucción de índices.
- Reproducción respetó T01–T13 → T21 → T14–T20; después los casos restantes factibles,
  con pruebas adicionales de restauración. Los detalles y sus límites están en la guía.
- Navegador: esqueleto con 29 joints, rotación/zoom, jugador sin joints, selección gráfica
  de jugador mediante recuadro y selección de región. Sin errores de consola observados.
- **Inventario actual:853 pruebas recogidas**, mismos IDs que la última Regression completa.
  Última Regression: **853 PASS**,77.71 s pytest/79.04 s runner, cierre FIX-001 del 2026-12-10.
  Evidencia revisada: profile.json, log y recibos FIX-001. Development previo FIX-001:346 PASS.
- No se ejecutó una nueva suite unitaria ni Regression: este incremento sólo añade
  documentación/evidencia y no cambia código ejecutable. La colección y las comprobaciones
  de integridad/documentos sí se ejecutaron en este incremento.

La [validación documental](docs/evidence/uat-001/documentation-validation.json) confirma
las 18 fichas/filas CSV con todos los campos, observaciones humanas sin cambios,
enlaces locales válidos y ausencia de diferencias en src/tests/research.

No se repitió cada gesto del guion: T36 exportación era opcional y no se ejecutó;
la rotación de Individual Analysis en Workbench queda para revalidación humana
(sí comprobada en F2.2). T27 gráfico se verificó a 25.100 s/XY 261, no a 28.600 s.
Los expanders estáticos F1.4 se inspeccionaron por su contenido en la API; no se capturó
su apertura visual. La animación no constituye una medición de FPS del navegador.
Las acciones no ejercidas no se presentan como PASS actual.

## Integridad y restricciones

Se verificaron antes de la interacción y al cerrar: **6 originales,7 análisis históricos
y 38 archivos protegidos**, sin cambios de SHA-256. La revisión de protocolo verificó
los 24 documentos F4.1 originales y el conjunto revisado; los archivos versionados previos
estaban idénticos antes de escribir la documentación UAT. Un inventario adicional de
3504 archivos externos, tomado durante la investigación después de abrir Workbench,
no mostró cambios posteriores de tamaño/mtime ni archivos añadidos/eliminados.
Ese inventario complementario no sustituye los hashes inicial/final de los límites6/7/38.

Identidad científica conservada:
`09f880f620eae4dc06f69f5e6049b008bea251f90284b0093266733e9f639de9`.
Protocolo 0.2.0-draft sigue DRAFT_PENDING_APPROVAL; no congelado. D06, TECH-005,
SCI-008 y demás cuestiones científicas/deuda previas no se resuelven en este incremento.

No hubo descargas deportivas, nuevas ejecuciones científicas, regeneración histórica,
preparación de caché, indexación, modificación de originales, F4.2, contacto con proveedor,
commit, push ni publicación. La instancia propia 8507 quedó cerrada; no se detuvo el
servidor del usuario. Las lecturas de originales para verificar hashes no son análisis
ni reconstrucción de sus contenidos; se reutilizaron las ventanas indexadas existentes.

## Entregables y revisión

- [Hallazgos y clasificación](docs/uat-001-findings.md).
- [CSV de 18 casos, todos los campos requeridos](docs/uat-001-findings.csv).
- [Rutas individuales y restauraciones para V03](docs/uat-001-manual-validation-reference.md).
- [Evidencia estructurada de acciones](docs/evidence/uat-001/route-observations.json),
  [integridad](docs/evidence/uat-001/verification.json) y
  [registro humano preservado](docs/evidence/uat-001/workbook-reference.json).

Cambios de este incremento: esos tres documentos, este informe, evidencia en
`docs/evidence/uat-001/`, una nota aditiva en CODEX_TASK.md y una excepción específica
en .gitignore para que el CSV documental sea revisable/versionable. Ningún archivo de src,
tests, dependencias o research se modifica. Todo queda como delta de trabajo revisable
sobre bd7b06a; no se consolida con un commit sin aceptación.

![Esqueleto real, Walid Shour, Pose 740](docs/evidence/uat-001/pose740-walid.jpg)

![Selección de región verificada](docs/evidence/uat-001/workbench-region.jpg)

Los errores auxiliares de inspección (codificación de consola, forma del árbol API,
validación de multiselect del helper y una espera temprana del navegador) se corrigieron
sin tocar la aplicación; no hubo traceback en el log de su servidor. La navegación
rápida del navegador se repitió esperando el handoff explícito. No se atribuyen esos
incidentes de automatización a defectos del producto.

**Cierre:** detener UAT-001 y esperar autorización explícita antes de implementar
cualquiera de las propuestas. La aceptación humana y la edición de un eventual libro
V03 permanecen pendientes.
