# F1.4 — contrato Body Pose

Revisión documental antes de implementar el motor, 2026-11-29. Fuentes primarias
de SkillCorner fijadas a `4340d274572876239c154c90bc507a9b3250a656`:

- [README Body Pose](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/data/bodypose/README.md).
- [MANIFEST.json](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/data/bodypose/MANIFEST.json).
- [pose_loading.py](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/src/data/pose_loading.py).
- [Tutorial oficial](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/notebooks/tutorials/05_Body_Pose/Part1_Getting_Started_with_Body_Pose.ipynb).
- [Dataset Hugging Face](https://huggingface.co/datasets/SkillCorner/opendata-bodypose).

Copias y hashes de los cuatro documentos GitHub se conservan externamente en
`documentation/F1.4/`, verificadas contra sus Git blobs. No se ejecuta el tutorial:
sus ejemplos de carga completa, orientación y suavizado exceden este alcance.

## Esquema y denominadores

JSONL: un objeto por **frame**, no por jugador ni articulación. El miembro de datos
del ZIP tiene el nombre del archivo sin `.zip`; la muestra usa GZIP. Se leen
incrementalmente sin extracción. La inspección real encontró además el metadato
AppleDouble `__MACOSX/._1925299.jsonl` (2.315 bytes). La primera transferencia,
aunque pasó tamaño/hash, fue rechazada antes de publicación por la regla inicial
de un solo miembro. Se documenta esta diferencia y se admite únicamente el
acompañante `__MACOSX/._<miembro esperado>`, hasta 64 KiB, verificando también
su CRC. Cualquier otro miembro o duplicado continúa rechazado; el metadato no
aporta observaciones y no se extrae.

| Campo | Regla documentada / requisito operativo |
|---|---|
| frame | Entero de la cuadrícula de pose, nominalmente 25 Hz; requerido para sincronización |
| period, timestamp | Periodo y reloj del partido; pueden ser null fuera del juego. No se mezclan periodos |
| player_data | Lista de observaciones jugador-frame; lista vacía es posible |
| player_id | Identidad contrastada con Match Metadata; no se supone una plantilla fija en todos los frames |
| x, y | Posiciones XY en metros sobre el terreno, interpoladas a 25 Hz por el proveedor |
| is_detected | Booleano de disponibilidad de detección; desconocidos separados de true/false |
| joints | Diccionario de articulaciones o null cuando no se resuelve pose; ausencia no equivale automáticamente a corrupción |
| joints[nombre].xyz | Tres coordenadas numéricas finitas, en metros; presencia de una clave no garantiza un vector válido |
| joints[nombre].p90_mae_cm | Error estimado no negativo en centímetros; disponibilidad y validez separadas de xyz |
| ball_data, possession, image_corners_projection | Contexto del frame; no genera articulaciones de jugador ni inferencias tácticas |

Campos operativamente requeridos para una comprobación no son garantías de
relleno universal. Campos desconocidos se conservan como incidencias/esquema no
evaluado, sin inferir su semántica. Distinguir frames, jugadores únicos,
observaciones jugador-frame, contenedores joints y observaciones de articulación.
La definición equivalente a `joints_to_frame` es una observación por entrada del
diccionario joints de cada jugador/frame, no tres observaciones por vector XYZ.

Articulaciones documentadas (29): nose, neck, lEye, rEye, lEar, rEar,
lShoulder, rShoulder, lElbow, rElbow, lWrist, rWrist, lThumb, rThumb, lPinky,
rPinky, midHip, lHip, rHip, lKnee, rKnee, lAnkle, rAnkle, lHeel, rHeel,
lBigToe, rBigToe, lSmallToe, rSmallToe. Las conexiones del esquema proceden
de `SKELETON` en el cargador oficial; su dibujo agregado no representa una pose real.

El proveedor documenta pose solo para jugadores detectados. El denominador
condicional es por ello las observaciones con `is_detected=true`, con 29
articulaciones potenciales por observación. Se separan: ausencia completa de
joints, clave de una articulación ausente y xyz ausente/inválido en una clave.
Pose presente con flag false/unknown se informa como discrepancia contextual;
los productos se generan separadamente y no se borran esas observaciones.
La cobertura no supone que jugadores extrapolados o suplentes deban tener pose.

## Error, geometría y límites

`p90_mae_cm` es una estimación del proveedor del radio de error que contiene
aproximadamente el 90 % de estimaciones respecto a la posición de la articulación,
relativa a la pose. No es un error medido aquí contra ground truth ni una
probabilidad de detección. La mediana o p90 **de este campo** describe su distribución
entre observaciones: es un segundo nivel estadístico, no una recalibración.
Un valor alto no vuelve inválida una articulación; los umbrales son escenarios.

XYZ permite describir distancias internas. Z es fiable respecto al centroide del
jugador, **no** como altura respecto al césped; puede ser negativa. No se estima
estatura, contacto con el suelo ni altura del salto. Las distancias entre hombros,
caderas y segmentos y sus cambios consecutivos son descriptores/candidatos a
revisión, sin normas antropométricas rígidas. La corrección semántica izquierda/
derecha no puede certificarse con estas fuentes; queda NOT_EVALUATED. No se
reconstruyen puntos ni se estiman ángulos tácticos, mirada o intención.

## Tiempo y contexto

Relación oficial: `pose_frame = tracking_frame × 5/2`. Coincidencia exacta de
cuadrícula solo si `2 × pose_frame == 5 × tracking_frame`: pose múltiplo de 5 y
tracking par. Usar enteros, nunca redondear un frame impar de tracking para
producir una supuesta coincidencia. Además se comprueban partido, periodo, reloj
e identidad del jugador. La cuadrícula nominal no demuestra simultaneidad real.
Se mantienen diferenciados nominal, comprobado, discrepante, ambiguo y ausente.
No se interpolan posiciones nuevas; las posiciones ya interpoladas por SkillCorner
se analizan como otro producto y pueden diferir en XY y flags de detección.

Las fases F1.3 `[inicio,fin)` se trasladan racionalmente: pertenencia cuando
`5 × inicio <= 2 × pose_frame < 5 × fin`. Las perspectivas ofensiva/defensiva
de una fila no duplican observaciones. Eventos con frame impar no tienen un punto
pose exactamente coincidente; no se inventa uno. Eventos con conflicto frame/reloj
no acreditan simultaneidad. No se utilizan coordenadas OBE (SCI-003).

El ejemplo ilustrativo del README usa frame 124487 con reloj 00:49:47.48, mientras
que la primera fila real de la muestra es 01:17:34.48, periodo 2. El ejemplo no es
una regla para derivar relojes: se contrastan los timestamps reales de ambas fuentes.

La muestra declara `phase_index=406`. La asociación racional con el CSV fijado
observa sus **309 frames dentro de la fase índice 397**, quick_break /
defending_quick_break, cuyo intervalo completo admite 315 posiciones de pose.
El motor mantiene 406 como referencia declarada y 397 como resultado observado;
no usa el nombre del archivo para asignar contexto. SCI-008 registra esta diferencia.
Los conteos de muestra coinciden y no hay fallo de integridad/procesamiento;
la diferencia contextual no impide la etapa B.

## Revisión, integridad y validación progresiva

El manifiesto apunta a HF `main`, que **no es inmutable**. La consulta inicial
resolvió `a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a`; su metadato LFS concuerda con
623.408.231 bytes y SHA-256
`0415665098d594fb5681815000f7a6312037788a3237910a9f41bb8de5c336a0` para el archivo
autorizado. Son evidencia de esta ejecución, no constantes del motor. Cada
preparación de descarga comprueba de nuevo manifiesto, revisión y expectativas.

Etapa A: muestra existente, **309 frames y 143.637 entradas de articulación**
según manifiesto. Cualquier discrepancia debe explicarse antes de descargar el
completo. La etapa B solo procede con integridad y procesamiento completos de A.
El ZIP se valida por tamaño, SHA-256, nombre único del miembro, límites de
descompresión y CRC. No se descarga el segundo partido. Elegibilidad Unverified.
