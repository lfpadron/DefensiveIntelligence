# F1.3 — contratos de datos contextuales

Contrato revisado **antes de implementar los motores**, 2026-11-29.
Solo SkillCorner Open Data. Revisión de datos y tutoriales:
`4340d274572876239c154c90bc507a9b3250a656`. No se ejecutaron los notebooks.

## Fuentes primarias verificadas

- [README fijado](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/README.md): unicidad de event_id por partido, EPV/presión solamente en player_possession, fases con balón en juego.
- [Dynamic Events CSV Specifications, 2025-02-16](https://26560301.fs1.hubspotusercontent-eu1.net/hubfs/26560301/Guides/Dynamic%20Events/20250216%20-%20Dynamic%20Events%20CSV%20Specifications.pdf): 89 páginas; pp. 11–12 convenciones espaciales y nulos, 27–31 identidad/tipos/coordenadas, 34 índice de fase.
- [Phases of Play CSV Specifications, 2025-02-16](https://26560301.fs1.hubspotusercontent-eu1.net/hubfs/26560301/Guides/Phases%20of%20Play/20250216%20-%20Phases%20of%20Play%20CSV%20Specifications.pdf): 8 páginas; pp. 3–5 correspondencias y disruption, 6–8 campos y códigos.
- [Tutorial oficial de asociación de eventos y tracking](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/notebooks/tutorials/02_Working_with_Game_Intelligence_and_Dynamic_Events/Part4_Merging_Dynamic_Events_and_Tracking_Data_Tutorial.ipynb): asociación de frame_end con frame, identidad de jugador y transformación por dirección de posesión.
- [Tutorial oficial de tracking por fase](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/notebooks/tutorials/02_Working_with_Game_Intelligence_and_Dynamic_Events/Part7_Pitch_Maps_Tracking_by_Phase_Tutorial.ipynb): intervalos `closed="left"`, fase ofensiva y defensiva simultáneas.

Copias oficiales, hashes, texto extraído y renders de las tablas se conservan en
`<cache>/documentation/F1.3/`. Los documentos GitHub se verificaron contra los blobs
del árbol fijado. Los PDF son documentos externos mutables: se registra su hash de
descarga, sin atribuirles artificialmente una revisión Git. El acceso inicial 403
se resolvió con cabeceras HTTP normales de navegador, sin credenciales.

## Esquema observado y requisitos

Referencia ejecutada: partido 1925299. Eventos: **5.222 filas × 322 columnas**,
5.043.601 bytes; fases: **483 × 44**, 131.104 bytes. Las listas completas de columnas
se conservan en los informes de cobertura y en los inventarios externos
`events-observed-schema.json` / `phases-observed-schema.json`.

"Obligatorio" abajo indica el requisito operativo para una comprobación/asociación,
no una garantía de que SkillCorner complete cada celda. La especificación admite
coordenadas y métricas vacías por cobertura/confianza insuficiente (eventos p. 12).

| Grupo | Campos | Contrato y clasificación |
|---|---|---|
| Identidad de evento | event_id, match_id, event_type | Obligatorios para identificar; event_id es texto, único dentro del partido; no se deduce unicidad global ni se deduplican registros |
| Identidad de fase | index, match_id | index es orden cronológico; repeticiones se informan, sin inventar una garantía de clave universal |
| Referencia temporal | period; frame_start/end; time_start/end | Periodo y partido obligatorios para asociar. Frames enteros referidos al XY extrapolado (eventos p. 27; fases p. 6). Timestamp solo no constituye identidad |
| Tiempos adicionales | duration, minute_start, second_start | duration en segundos. Reloj reinicia a 45 minutos en periodo 2. minute/second son contexto, no una segunda clave independiente |
| Actor | player_id, team_id | Actor del evento y su equipo; se contrastan con metadatos. player_in_possession_id es condicional y no se equipara siempre al actor |
| Tipo/subtipo | event_type_id/type; event_subtype_id/subtype | Tipos 1 off_ball_run, 7 passing_option, 8 player_possession, 9 on_ball_engagement. Subtipo no aplicable en PP/PO; aplicable en OBR/OBE |
| Coordenadas de evento | x_start/y_start; x_end/y_end | Posición del **jugador actor**, no necesariamente balón. Metros, origen central, orientadas según equipo en posesión atacando izquierda→derecha; ausencia opcional/contextual |
| Coordenadas de fase | x_start/y_start; x_end/y_end | Posición del balón; unidades/dirección no se presuponen a partir del nombre. Validez numérica evaluada; comparación espacial de fases queda NOT_EVALUATED si falta convención inequívoca |
| EPV | 12 possession_epv_*, pass_reception_epv_*, pass_epv_* descritos por README | Condicional a player_possession. Presencia/validez finita evaluadas allí; vacío fuera es estructural esperado. No se recalcula EPV ni se exige relleno universal dentro de PP |
| Presión/dificultad | overall_pressure_start/end, reception_difficulty_start, space_constraint_start, time_to_impact_start/end, passing_option_ease_start/end y sus *_id | Condicional a PP. Etiquetas y códigos 1–5 según README; no se calcula presión. Un vacío dentro de PP tiene razón desconocida, no defecto confirmado |
| Fase emparejada | team_in_possession_id, team_in_possession_phase_type/id, team_out_of_possession_phase_type/id | Una fila representa **ambas** perspectivas. Equipo defensor inferible como el otro equipo de metadatos; se indica como inferencia |
| Contexto adicional | attacking_side/id, phase_index, game_state/id, categorías de canal/tercio, indicadores, anchuras/longitudes existentes | Disponibilidad descriptiva; solo se validan dominios verificados. No se calculan métricas tácticas |
| Resto de columnas | Todas las columnas no cubiertas por una regla explícita | Conteos de valores/nulos por tipo; aplicabilidad/semántica NOT_EVALUATED. No se infieren reglas por prefijos de columna |

El informe de cobertura separa `EXPECTED_STRUCTURAL`, `UNEXPECTED_MISSING`,
`OPTIONAL_MISSING` y `UNKNOWN_MISSING_REASON`. Un campo no documentado o una categoría
nueva se conserva y señala; no se corrige ni se considera corrupto automáticamente.
Los indicadores numéricos de EPV presentes se validan como finitos, sin imponer un
rango probabilístico a deltas/valores totales cuyo dominio no está especificado.

## Fases y códigos

| Ofensiva (ID) | Defensiva (ID) |
|---|---|
| build_up (0) | high_block (10) |
| create (1) | medium_block (9) |
| finish (2) | low_block (8) |
| quick_break (3) | defending_quick_break (12) |
| transition (4) | defending_transition (11) |
| chaotic (5) | chaotic (5) |
| direct (6) | defending_direct (15) |
| set_play (7) | defending_set_play (13) |

Se observan esas ocho parejas en el CSV de fases. `defending_transition` es la
categoría oficial consultada para investigar transiciones defensivas; no se agrega
automáticamente `defending_quick_break` a esa categoría.

## Convenciones de sincronización

Primero se valida partido, revisión e integridad. Clave exacta: `(match_id, period,
frame)`. Los relojes solapados entre periodos son válidos y nunca se cruzan.
Tiempos CSV observados: `MM:SS.d` (los minutos pueden superar 59); tracking:
`HH:MM:SS.dd`. Se aceptan ambos formatos y se expresan segundos del reloj de partido.
Resolución interna de comparación: microsegundos; no se inventa precisión de origen.

Las fases se asocian por intervalos **[frame_start, frame_end)**, siguiendo el
tutorial oficial; un frame compartido por dos extremos pertenece a la fase que
empieza. Inicio=fin es válido para un evento puntual, pero una fase de duración
cero no aporta cobertura. Los extremos de eventos se analizan como puntos; no se
supone que un evento completo pertenezca a la fase de su inicio. Se guardan ambos
extremos y el ancla elegida para los porcentajes (inicio por defecto).

La tolerancia temporal por defecto es **0 s**. La aproximación optativa busca el
frame temporalmente más cercano del **mismo periodo**, conservando delta y método.
Empates, claves duplicadas y fases múltiples permanecen ambiguos; no se elige una
fila arbitrariamente. La asociación exacta por frame tiene prioridad sobre tiempo.

Coordenadas de evento → tracking absoluto: invertir ambos ejes cuando el equipo
**en posesión** ataque derecha→izquierda. En on_ball_engagement el actor es defensor:
su dirección no equivale a la del equipo en posesión. Se contrasta dirección con
metadatos y jugador en posesión cuando están disponibles. Se conservan x/y originales,
x/y transformados y fracciones respecto a las dimensiones reales. No se reescala
a 105×68: ambas fuentes usan metros reales. El README advierte precisamente que
no están escaladas a un campo estándar. Una discrepancia espacial es observada,
no una corrección ni prueba de que ambos productos representen idéntico punto.

## Diferencias y límites documentados

1. PDF de eventos p. 28 escribe `defensive_engagement` en la fila textual, pero
   `on_ball_engagement` en la tabla ID y el resto de la especificación. Los datos
   entregan `on_ball_engagement` (9); se adopta esta definición corroborada.
2. PDF ejemplifica timestamps HH:MM:SS.mmm; los CSV usan MM:SS.d. Es diferencia de
   representación; no se modifica el reloj original.
3. EPV y presión/dificultad son extensiones documentadas en el README fijado, no
   en las tablas del PDF de 2025. Condición PP verificable; subcondiciones finas de
   disponibilidad no se inventan. Nulos aplicables se exponen con razón desconocida.
4. Eventos incluyen `disruption` (ID observado 14) en etiquetas de fase; no existe
   esa fila en el CSV de fases. El PDF de fases p. 5 explica que una interrupción
   breve conserva el índice de la fase envolvente. El valor numérico 14 observado
   no se presenta como un código garantizado por la tabla normativa.
5. PDF de fases p. 7 llama por error "x coordinate" a y_start; se valida como el
   campo y recibido sin editarlo. Los campos de dimensiones tácticas presentes solo
   se registran en el inventario, no se recalculan.
6. Intervalos sin fase no prueban pérdida: el contrato define fases con balón en
   juego. Tampoco la igualdad de frames vacíos prueba la causa de esas ausencias.
7. Las ventanas de disponibilidad y los escenarios de cobertura son descriptivos;
   ningún umbral se declara suficiente científicamente ni ninguna asociación causal.
8. Validación posterior del contrato: 332 inicios OBE tienen diferencia entre el
   reloj declarado y el reloj del frame declarado (hasta 4 s). La especificación
   distingue `frame_physical_start` de `frame_start`; no autoriza reemplazar uno por
   otro para corregir los datos. Se conserva la identidad por frame y se informa
   la discrepancia. Esos puntos no aportan diferencias espaciales.
9. La regla literal de orientación del PDF produce diferencias grandes en OBE,
   incluso en extremos con reloj coincidente. Esto deja una incertidumbre de
   interpretación para esa familia: el tutorial de asociación revisado demuestra
   un off-ball run, no resuelve todos los engagements. Las distancias se etiquetan
   como resultados de la transformación documentada, no como errores de tracking
   validados. No se invierten ejes de otra manera buscando minimizar diferencias.
10. La convención semiabierta corresponde a las **fases**. Para el denominador del
    periodo de metadatos se conserva la hipótesis de extremo final inclusivo de
    F1.2, explícita en cada fila; por tanto se cuentan `end_frame-start_frame+1`
    posiciones. No se resta un frame del periodo por trasladar la convención de fase.
