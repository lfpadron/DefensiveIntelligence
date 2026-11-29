# F1.3 — sincronización contextual

Versión del analizador: `1.0.0`. Contratos y fuentes en
[contextual-data-contracts.md](contextual-data-contracts.md).

## Flujo y procedencia

`contextual_quality.py` analiza CSV de eventos y fases sin Streamlit ni red.
`contextual_sync.py` asocia sus proyecciones con el tracking leído línea a línea.
`contextual_pipeline.py` valida entradas, preservación y exportaciones;
`contextual_cli.py` y `contextual_ui.py` son puntos de entrada independientes.

Se exige identidad de partido, revisión fijada e iguales revisiones para todas
las fuentes. Las expectativas proceden del recibo de descarga original o, cuando
no existe, de una referencia de validación del catálogo. No se inventa una fecha
de descarga. Se contrastan tamaño, SHA-256/LFS y Git blob disponibles. Metadatos
sin identidad, expectativas insuficientes, revisiones mezcladas o huellas distintas
impiden la asociación. Los originales se abren solo para lectura; una segunda
huella y el hash de la lectura incremental comprueban conservación.

## Identidad y extremos

- El partido se fija tras validar las entradas. Cada consulta usa periodo y frame.
  Timestamps iguales de dos periodos nunca se unen entre sí.
- Se consultan ambos extremos de cada evento. La configuración elige inicio o fin
  para las tablas de cohortes y los puntos de la línea temporal.
- Una clave de frame única gana frente a un candidato por reloj. Dos registros
  de tracking con la misma clave producen `AMBIGUOUS`, no elección arbitraria.
- Si no hay frame exacto, se busca el reloj más cercano dentro del mismo periodo.
  Tolerancia configurable entre 0 y 5 s, por defecto 0. `EXACT` por reloj exige
  igualdad a microsegundos; `APPROXIMATE` conserva delta, método y tolerancia.
  Empates de distancia son `AMBIGUOUS`; sin candidato, `NOT_FOUND`. Sin identidad,
  periodo o referencia utilizables, `NOT_EVALUATED`.
- Un frame exacto cuyo reloj contradice el evento sigue siendo una coincidencia
  de identidad, con advertencia explícita. Se excluye su distancia espacial.
- Las fases son `[inicio,fin)`. Un barrido de extremos genera segmentos disjuntos
  por periodo; la consulta puntual es binaria. Una fila ya contiene los roles
  ofensivo y defensivo y se cuenta una vez. Filas redundantes o incompatibles
  superpuestas quedan ambiguas; no se deduplican ni se corrigen.
- La pertenencia a una fase es independiente del éxito de encontrar tracking.
  Usa el frame del evento si está disponible; un fallback temporal aporta el frame
  observado solo si falta el original. No se afirma cobertura de todo el evento
  a partir de uno de sus extremos.

## Denominadores, estados e interpretaciones

`total_records` cuenta filas CSV observadas; `valid_records` excluye anchuras
malformadas. `complete` significa lectura terminada, no ausencia de defectos.
`count_exact` certifica conteo completo y conservación, no validez semántica.
Un límite de recursos deja la lectura incompleta y ninguna asociación parcial
puede certificar unicidad frente a candidatos aún no leídos.

Los campos de eventos tienen denominador por tipo y aplicabilidad. Un nulo fuera
del dominio aplicable es estructural; dentro de él puede ser inesperado, opcional
o de razón desconocida. Para EPV/presión no se inventan subcondiciones de relleno.
Los campos sin contrato se registran como desconocidos, sin inventar reglas.
`PASS`, `WARNING`, `FAIL`, `NOT_EVALUATED` y `NOT_APPLICABLE` son estados distintos;
su impacto contextual, analítico o de integridad se conserva en las incidencias.

La cohorte EPV exige al menos uno de los 12 campos finitos en `player_possession`.
Presión exige una pareja etiqueta/ID válida en `overall_pressure_start` o `end`.
La cohorte adicional presión/dificultad admite cualquiera de las ocho medidas.
Disponibilidad de cualquier campo no significa que todos estén presentes.
Tracking utilizable para el evento significa un extremo asociado sin ambigüedad,
XY finitos del actor identificado y XY finitos del balón. No es un certificado de
precisión ni de disponibilidad durante todo el evento.

Cobertura de fase = frames únicos con al menos un jugador XY y balón XY / posiciones
enteras de su intervalo. Se exportan además presencia de tracking, observaciones
por equipo, detecciones, extrapolaciones y banderas desconocidas. Detecciones /
observaciones incluye desconocidas en el denominador. La tabla por equipo/periodo
usa todos los frames únicos observados del periodo; sumar ambos equipos duplica
perspectivas y **no** debe usarse como total global. Los 19 frames sin periodo
quedan en `unassigned`, sin forzar una asignación.

Los escenarios de transición usan exclusivamente `defending_transition`; sus
umbrales configurables son descriptivos. La disponibilidad de un jugador no
garantiza cobertura del equipo completo ni suficiencia para un estudio futuro.
Los detalles por equipo y número de observaciones permiten revisar esa limitación.
Intervalos sin fase no prueban pérdida, porque el contrato limita las fases al
balón en juego. La igualdad de ausencias tampoco identifica su causa.

## Espacio y timeline

Las diferencias espaciales comparan actor con actor, nunca jugador con balón.
Se conservan coordenadas originales y transformadas, dimensiones reales, método
y detección/extrapolación. Solo se comparan coincidencias exactas sin conflicto
temporal. La regla de dirección del equipo en posesión procede del PDF; su
interpretación para OBE permanece incierta, y los resultados bajo esa regla
no son una medida validada de error. No hay corrección automática ni umbral de
aceptación espacial. Coordenadas de fases no se comparan espacialmente.

La línea temporal muestra bins de 1, 5 o 10 s con observaciones, disponibilidad
de jugadores/balón, detección/extrapolación, perspectivas de fase, posesión y
eventos discretos. Los bins parciales de los bordes no se interpretan como pérdida.
La fracción de tracking usa `bin_seconds × nominal_fps`; otras disponibilidades
usan frames observados. Los eventos sin un bin de tracking se cuentan aparte y
siguen en las asociaciones; no se inventan frames. Se dibujan puntos de eventos,
sin interpolar EPV. Los filtros solo consultan el resultado guardado en la sesión.

## Coste y límites

Sean F frames, E eventos, P fases y C campos CSV. Lectura CSV O(E×C), índice de
fases O(P log P), consultas por frame O(log P + solapamientos). Los candidatos
temporales se indexan por periodo y reloj; lectura O(F log E + K), donde K son
las coincidencias dentro de la tolerancia. La tolerancia amplia puede aumentar K;
no se materializa un producto cartesiano. Memoria O(E + P×A + F_identidades + bins),
donde A es el límite de fases activas. Se guardan solo candidatos exactos/más
cercanos y resúmenes; no se conserva el tracking completo ni se crea otra copia.

Límites por defecto: 20 MiB por CSV, 100.000 filas, 1.024 columnas, 1 MiB por
campo/línea, 1.000.000 identidades de frame, 30.000 bins, 32 fases activas y cinco
ejemplos por regla. Metadatos JSON limitados a 16 MiB. Los límites son parámetros
del motor y quedan en las exportaciones. Una superposición patológica que supere
el límite de fases aborta explícitamente. No hay dependencias nuevas: Altair y
pandas ya estaban incluidos en el entorno fijado de Streamlit.

## Persistencia y reproducción

Cada ejecución crea un directorio externo con identidad derivada de versión,
revisión, configuración y hashes, más un identificador de ejecución. Se publican
tres JSON y diez CSV, junto con `manifest.json` y `execution-metrics.json`.
Los CSV incluyen configuración, unidades y hashes en cada fila para poder mover
una tabla sin perder contexto; esto aumenta su tamaño. Se serializa una tabla
cada vez, aunque la tabla mayor aumenta el pico de memoria durante exportación.
Los JSON resumen referencian las tablas voluminosas y sus conteos.

Se miden tiempo de análisis/exportación, bytes derivados y pico del proceso
(en Windows, `PeakWorkingSetSize`, acumulado durante su vida, no incremento
atribuible únicamente al motor). Las mediciones CLI y Streamlit no son directamente
intercambiables. Los resultados reales y las limitaciones están en
[results-F1.3.md](../results-F1.3.md).
