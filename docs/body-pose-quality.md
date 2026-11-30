# F1.4 — calidad, sincronización y ejecución

Contrato y fuentes: [body-pose-data-contracts.md](body-pose-data-contracts.md).
Cuestiones no resueltas: [scientific-issues.md](scientific-issues.md).

## Componentes y límites

`pose_download.py` resuelve y vincula manifiesto GitHub y commit Hugging Face.
`pose_io.py` limita y valida ZIP/GZIP. `pose_quality.py` agrega temporalidad,
jugadores, articulaciones, anatomía y fases. `pose_sync.py` asocia cuadrículas
enteras y eventos. `pose_stats.py` implementa distribuciones acotadas.
`pose_pipeline.py` verifica entradas, conserva procedencia y publica derivados.
CLI y Streamlit solo orquestan estos motores; no se añaden dependencias.

Antes de descargar se comprueba autorización del partido y confirmación, tamaño
y SHA-256 del manifiesto contra el metadato LFS de HF, revisión inmutable,
capacidad de publicación sin reemplazo y espacio libre. Reserva: máximo entre
16 MiB y 5 % del archivo. La transferencia se escribe en un temporal del mismo
directorio; se verifica también la huella de los bytes en disco. Un original
existente se verifica y reutiliza, nunca se reemplaza. Interrupciones/fallos
registran rechazo y eliminan solo el temporal propio.

La validación ZIP comprueba el directorio central antes de materializarlo:
máximo dos miembros y 1 MiB de metadatos de directorio. Debe existir exactamente
un JSONL esperado; solo se permite además el AppleDouble documentado, hasta
64 KiB. Se leen todos los bytes de ambos miembros para comprobar CRC. No se
extraen. Un ZIP64 que requiera un directorio fuera de esos límites no está
soportado. Se admiten ZIP_STORED/ZIP_DEFLATED; no cifrado ni otros miembros.

Por defecto: 8 GiB descomprimidos, 4 MiB por línea, un millón de frames, 256 IDs
de jugador, 64 objetos jugador por frame, 30.000 bins y cinco ejemplos por regla.
Las configuraciones quedan en los informes. Un límite o fallo de lectura deja
el informe incompleto/FAIL y no autoriza una descarga completa desde la muestra.
La cancelación propaga una interrupción y no publica un nuevo resultado certificado.
En CLI, Ctrl+C; en Streamlit, el control Stop se procesa en los puntos de progreso.
No se promete recuperación ante corte de energía o terminación forzada del sistema.

## Poblaciones y cobertura

Frames totales incluyen registros leídos; válidos requieren estructura JSON/frame.
Identidades únicas usan periodo + frame. Se informa duplicado/desorden/gap sin
reescribir la secuencia. Los agregados conservan la primera ocurrencia de una
identidad duplicada, y se desactiva la certificación de unicidad de sincronización.
No se certifican conteos exactos a partir de un prefijo limitado.

`joint_entries_raw` cuenta todas las entradas de diccionarios joints de registros
retenidos, equivalente a la unidad de `joints_to_frame`; no triplica XYZ. Los
agregados analíticos excluyen IDs de jugador duplicados dentro de un frame y
separan etiquetas desconocidas. Nunca se mezclan jugadores únicos, observaciones
jugador-frame y articulaciones. Los jugadores sin articulaciones siguen en los
denominadores de disponibilidad. La cobertura por jugador/equipo/periodo usa
observaciones realmente presentes, sin suponer 22 jugadores ni presencia universal.

Para cada articulación se exportan oportunidades de detección, contenedores
completamente ausentes, claves ausentes, XYZ ausente/inválido/válido y error
ausente/inválido. `valid_detected_fraction` = XYZ válidos con flag true /
observaciones jugador-frame con flag true. Se conserva también la presencia
de pose con flag false/unknown como discrepancia contextual.

Frecuencia efectiva = (frames únicos − 1) / duración entre el primer y último
reloj observado del periodo; es descriptiva y se acompaña de discontinuidades,
relojes ausentes/no crecientes y diferencias entre paso de frame y paso de reloj.
El periodo no asignado no recibe frecuencia efectiva. Los cambios de periodo no
se convierten en huecos, y una interrupción no demuestra pérdida de datos.

## Distribuciones y anatomía

Conteos, mínimos/máximos, medias acumuladas y conteos bajo cada umbral son exactos
en el sentido de usar todas las observaciones válidas (con aritmética float para
medias). Los cuantiles son **aproximados** mediante histogramas deterministas:
512 bins, paso relativo r=0,05 y fronteras `s × ((1+r)^k − 1)`. Para errores,
s=0,1 cm; para distancias/cambios, s=0,001 m. Se elige el bin del rango
`ceil(q×n)` y se devuelve su punto medio, junto con límites inferior/superior.
No se retiene una muestra aleatoria ni todas las observaciones. El ancho del bin
es 5 % de (límite inferior + s), no un intervalo de confianza estadístico.
Valores finitos fuera del rango se cuentan como overflow; si el cuantil cae ahí,
su estimación es null y conserva el límite inferior. No se declaran inválidos
por exceder la escala. Histogramas compatibles se combinan al cerrar el análisis.

Segmentos: hombros, caderas, torso, brazos, antebrazos, muslos y piernas bilaterales.
Distancias 3D internas, sin usar Z como elevación. Cambios comparables solo entre
el mismo jugador/periodo, frames consecutivos y relojes separados 0,04 s.
El umbral configurable de cambio (0,2 m por defecto) produce **candidatos a
revisión**, no rechazo ni diagnóstico anatómico. Se exportan también longitudes
cero y distribuciones completas agregadas. No se certifica corrección izquierda/
derecha, no se reconstruyen puntos y no se estima orientación táctica.

## Asociación entre fuentes

Se indexa XY una vez en un mapa acotado de `(periodo,frame) → offset en disco`.
No se guardan objetos de jugadores de todo el tracking. Cada pose de cuadrícula
coincidente consulta su línea XY por offset. Relación exacta: `2P=5T`; no se
redondea ni se interpola. Un frame con periodo distinto, clave duplicada o reloj
no coincidente no contribuye a diferencias espaciales. Los relojes se comparan
en microsegundos; la transformación de cuadrícula es exclusivamente entera.

Los conteos distinguen cuadrícula nominal, clave encontrada, reloj comprobado,
ausencia, ambigüedad y discrepancia. En los frames comprobados se comparan IDs
únicos de jugador, presencia solo en una fuente, flags y XY. Las diferencias se
agrupan por periodo, jugador y clase de detección. El producto Body Pose puede
incluir jugadores que no aparecen en XY; no se eliminan por esa diferencia.

Fases: consulta racional `5×inicio <= 2×pose_frame < 5×fin`. Una fila aporta dos
roles y una sola población de observaciones. Se exportan observaciones por equipo
en cada fase, hombros/caderas/cabeza disponibles y errores. El denominador de
frames se calcula en la cuadrícula de 25 Hz, tanto para toda la fase como para
la porción dentro de la extensión observada del archivo. Los metadatos de muestra
no autorizan a llamar ausencia al resto del partido.

Eventos: ambos extremos conservan la cuadrícula de origen. Un frame impar de
10 Hz queda NOT_ON_POSE_GRID; conflictos de reloj no acreditan simultaneidad.
El denominador principal usa extremos dentro de la extensión del archivo pose;
se retiene además el total de eventos de la fuente. Disponibilidad simultánea
exige pose del actor con XYZ válido, XY del mismo actor en ambas fuentes y
coincidencia temporal comprobada. EPV/presión son atributos entregados de PP,
según F1.3. No se usa ninguna coordenada de OBE. No se afirma disponibilidad
durante todo el evento ni suficiencia científica.

## Rendimiento, almacenamiento y UI

Coste principal O(F + J + X + E + F log P), donde F son frames pose, J
articulaciones, X frames XY indexados, E extremos de eventos y P fases.
No hay producto cartesiano. Memoria acotada por identidades de frame, offsets,
histogramas por jugador/periodo/articulación y fase, bins, eventos y ejemplos.
No hay DataFrame de todas las articulaciones, extracción ni copia de originales.
Las tablas finales contienen agregados; exportar todas las articulaciones no
está habilitado. Cada tabla se serializa por separado.

Las identidades de resultados incorporan configuración, versión, revisiones GH/HF,
alcance y hashes de las entradas. Archivos externos: dos resúmenes JSON, trece
CSV, snapshot JSON de agregados para recarga, manifiesto de huellas y métricas.
La procedencia/unidades por fila CSV favorece mover tablas, a costa de tamaño.
El snapshot no contiene observaciones individuales de articulaciones y se
comprueba por hash antes de recargarlo; carga limitada a 128 MiB.

Solo el botón Analyze vuelve a leer fuentes completas. Cargar un informe verifica
el snapshot guardado, no rehace la validación de originales. Cambiar periodo,
ventana o métrica del esquema no vuelve a analizar. El esqueleto de 29 nodos
usa coordenadas arbitrarias de dibujo y colores de calidad agregada; no es una
pose real. No hay animación ni vista 3D. Cambiar umbrales de análisis requiere
una ejecución explícita; seleccionar un escenario ya calculado es un filtro.

Las mediciones usan `perf_counter` y el pico de memoria de vida del proceso
(Windows PeakWorkingSetSize); no son RAM incremental exclusivamente del motor.
Descarga, validación, indexado, procesamiento y exportación se registran separados.
Ver [results-F1.4.md](../results-F1.4.md) para resultados ejecutados y limitaciones.
