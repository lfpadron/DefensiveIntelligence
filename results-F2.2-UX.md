# F2.2 — corrección de acceso al esqueleto y momentos visibles

30 de noviembre de 2026. Solicitud: hacer visible la figura individual y permitir
elegir momentos oficiales con cinco segundos antes y después en ambos exploradores.
La solicitud autoriza este selector concreto, anteriormente diferido en la adenda;
no introduce un motor de valoración táctica ni el módulo F2.3 completo.

## Correcciones

- **Player skeleton (3D)**, **Full pitch** y **Player motion** aparecen como botones
  visibles al comienzo de Body Pose Explorer, antes incluso de abrir la caché.
  Esqueleto individual es el valor predeterminado. El completo se preselecciona
  solo si ya existe localmente; no se descarga ni construye automáticamente.
- La apertura independiente salta al primer frame con entradas de joints dentro
  del intervalo inicial. Una selección explícita de momento conserva el inicio
  de su intervalo, incluidos los márgenes. Si el jugador anterior carece de joints
  allí y existe otro disponible, se selecciona uno disponible con explicación.
  No se cambia de jugador automáticamente en cada paso de reproducción.
- **Key moments** aparece en ambos exploradores después de abrir los datos. Su
  lista inicial contiene transiciones defensivas y defensa de contraataque según
  categorías oficiales, ordenadas por periodo/tiempo. Otras listas muestran todas
  las fases, engagements, carreras sin balón, posesiones y opciones de pase.
- **Seconds before moment / Seconds after moment** parten de 5. **Open selected
  moment** publica la selección común y **Release shared episode** la libera.
  Se preservan los identificadores originales XY/pose y la procedencia del
  registro elegido en los metadatos de exportación.
- Eventos instantáneos conservan duración cero y admiten márgenes no vacíos;
  no se les añade una duración artificial. Los límites de registros permanecen.
  Una muestra sin datos para el momento muestra una indicación para usar el
  completo local, sin inventar frames ni efectuar descargas.

## Validación

- **341 pruebas offline aprobadas en 36,73 s**, incluyendo regresión del jugador
  sin joints, persistencia entre exploradores, márgenes exactos para eventos
  instantáneos, categorías dinámicas y ausencia de rescaneos durante navegación.
- `ty` en todos los Python tocados en esta corrección: correcto.
  `compileall`, `pip check` y `git diff --check`: correctos.
- API de Streamlit real: 24 interacciones del recorrido habitual aprobadas;
  17 interacciones adicionales de esqueleto/momentos aprobadas después de la
  corrección del jugador inicial. Arranque limpio del servidor temporal 8507.
- Partido real 1925299: **11 momentos** en la lista inicial (2 transiciones y
  9 defending quick breaks). Fase 4, periodo 1, 00:27.1–00:42.5 con márgenes ±5:
  **254 frames XY / 635 frames Body Pose**. Verificados ambos exploradores,
  cambios de modo y selección de un evento instantáneo de posesión.
- Inspección visual en navegador: selector, márgenes y figura 3D real con 29/29
  joints. Sin errores ni warnings de consola del navegador; log limpio del
  servidor de validación tras el arranque final.
- **La instancia existente del usuario en localhost:8501 también se comprobó**:
  muestra los tres botones nuevos, lista Key moments, fase 4 con ±5 y esqueleto
  del jugador N. Pennington. Se dejó la sesión de revisión abierta en ese puerto.
  No se detuvo esa instancia. Se cerró únicamente el servidor temporal 8507.
- Los hashes de los seis originales coinciden con la evidencia anterior de F2.2.
  No hubo descargas, reconstrucción del completo, cambios de motores analíticos,
  dependencias nuevas, commit ni publicación. El trabajo anterior se conserva.

Evidencia fuera del repositorio, en
`<external cache>/derived/explorer-ux-validation/20261130/`: `integrity.json`,
`agent/`, `moments/results.json`, logs y capturas `di-ux-*.jpg`.
El recorrido es reproducible con `scripts/validate_explorer_ux.py`.

No se repitió el benchmark integral de rendimiento de F2.2 ni la validación
multiplataforma. Los límites y cuestiones científicas previos permanecen abiertos.
La lista usa etiquetas del proveedor; no afirma que sean un ranking exhaustivo
de relevancia táctica o un catálogo de goles, tiros y otros eventos no disponibles
en los productos utilizados.
