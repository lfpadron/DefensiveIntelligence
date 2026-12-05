# Registro de cuestiones científicas abiertas

Creado en F1.4, 2026-11-29. Todas las cuestiones continúan **ABIERTAS**.
La aprobación funcional de F1.3 no resuelve estas preguntas. Evidencia histórica:
[results-F1.3.md](../results-F1.3.md), revisión SkillCorner
`4340d274572876239c154c90bc507a9b3250a656`, partido de referencia 1925299.
No se modifican resultados históricos ni elegibilidad.

| ID | Evidencia | Impacto potencial | Tratamiento provisional | Criterio futuro de resolución |
|---|---|---|---|---|
| SCI-001 | Detección/extrapolación varía por fase; 59.308/61.252 observaciones en high_block frente a 157.821/61.101 en low_block | Sesgo de disponibilidad y precisión en comparaciones tácticas | Exportar denominadores, detección y extrapolación por fase; sin inferencias causales | Estudio de cobertura representativo y validación independiente de errores por contexto |
| SCI-002 | 332 inicios on_ball_engagement con conflicto frame/reloj, hasta 4 s | Asociación temporal y distancias espaciales incorrectas si se ignora | Conservar identidad por frame, marcar conflicto; excluir comparaciones que exijan simultaneidad comprobada | Aclaración del proveedor y reproducción del contrato sobre eventos afectados |
| SCI-003 | Transformación documentada produce distancias OBE grandes, hasta 120,4077 m | Interpretación espacial defensiva incierta | No utilizar coordenadas OBE en F1.4; no invertir ejes buscando ajustar resultados | Contrato inequívoco y ejemplos de referencia verificados por proveedor |
| SCI-004 | Solo 2 fases defending_transition en este partido, aunque hay 9 defending_quick_break | Representatividad limitada y posible confusión de categorías | Mantener categorías separadas y presentar escenarios descriptivos | Diseño de muestra más amplio, autorizado posteriormente, y criterio científico explícito |
| SCI-005 | Posesión de tracking y fase difiere en 5.080/34.272 frames comparables | Contexto de posesión no intercambiable entre productos | Conservar ambas fuentes y diferencias; rol de fase según su CSV | Especificación de las respectivas definiciones y validación de casos concretos |
| SCI-006 | Catálogo tiene 20 partidos; disponibilidad no acredita elegibilidad oficial | Riesgo de selección inapropiada para una competición | Todos Unverified; no modificar config/eligibility.json | Evidencia oficial verificable para cada partido y revisión humana |
| SCI-007 | 48 eventos con disruption, código observado 14 ausente de la tabla normativa revisada | Validación categórica incompleta | Conservar etiqueta/código; NOT_EVALUATED para equivalencia normativa | Especificación oficial actualizada que confirme dominio y semántica del código |
| SCI-008 (hallazgo F1.4) | Manifiesto/README llaman phase406 a la muestra; los 309 frames se asocian al índice 397 del CSV de fases de la misma revisión | El nombre de archivo/índice declarado no es una clave contextual fiable | Conservar declaración y resultado observado; unir por intervalos racionales verificados, sin renombrar originales | Aclaración del proveedor sobre la procedencia/versionado de la etiqueta de fase de la muestra |

F1.4 añade evidencia de calidad de pose y sus asociaciones, sin resolver estas
cuestiones ni introducir orientación corporal táctica, mirada, percepción,
intención o toma de decisiones.

## Evidencia F1.4 registrada al iniciar F2.1

Se reutilizan los resultados aceptados de [F1.4](../results-F1.4.md), sin volver
a procesar el completo ni la muestra Body Pose. SCI-001 a SCI-008 se conservan.

| ID | Evidencia | Impacto potencial | Tratamiento provisional | Criterio futuro de resolución |
|---|---|---|---|---|
| SCI-009 | Diferencias XY–pose en instantes/jugadores comparables: detectados P1 media 0,2876 m y máximo 31,5407 m; P2 media 0,3280 m y máximo 21,5104 m; flags distintos P1 máximo 55,7184 m | Los productos no son espacialmente intercambiables ni una referencia independiente del otro | F2.1 representa solo XY original; no fusiona, ajusta ni corrige posiciones usando pose | Contrato de centroides y transformaciones verificado, estudio de diferencias por condiciones y validación independiente |
| SCI-010 | 9.890 flags diferentes entre 527.318 observaciones presentes en ambos productos en la sincronización F1.4 | Una observación puede estar detectada en un producto y extrapolada en otro | Conservar y etiquetar flags por fuente; replay usa únicamente el flag XY, sin transferir el de pose | Definición del proveedor y análisis reproducible de discrepancias por producto y sincronización |
| SCI-011 | Dos observaciones Body Pose extrapoladas contienen joints; frames 130295/jugador 795533 y 131495/jugador 560989 en resultados aceptados | No es válido asumir equivalencia absoluta entre is_detected y disponibilidad de articulaciones | Mantener ambas propiedades; no descartar ni reclasificar automáticamente estas observaciones | Aclaración del contrato y validación de los dos registros y de la regla general |
| SCI-012 | 23.018 candidatos de cambios de longitud de segmento >0,2 m en el completo | Posibles discontinuidades anatómicas o de estimación; umbral aún no validado | Tratar como candidatos de revisión, no como defectos certificados ni señal táctica; F2.1 no los procesa | Protocolo anatómico y temporal validado, revisión de referencias independientes y sensibilidad al umbral |

Las cuatro cuestiones nuevas permanecen **ABIERTAS**. No se deduce orientación,
mirada, percepción, intención o causa a partir de estos hallazgos.
## F2.2 update — 2026-11-29

SCI-001–012 remain **OPEN**. No historical count or eligibility was changed.
The replay preserves SCI-008 (declared 406, observed 397), SCI-009/010 separate
product positions/flags, and SCI-011 joints independent of detection flag. The
sample's joint centroid agrees with delivered pose XY within 0.00021809 m;
this verifies the coordinate convention for display, not anatomical accuracy.
Z is not height above the grass. Error thresholds colour observations without
filtering them or treating provider estimates as ground-truth measurements.
No orientation, scanning, gaze, pressure model or tactical inference is introduced.

## F3.1 update — 2026-11-30

SCI-001–012 remain **OPEN**; no historical findings or counts are rewritten.
SCI-008 appears only as historical catalog context; no Body Pose source was opened.

| ID | Evidence | Potential impact | Provisional treatment | Future resolution criterion |
|---|---|---|---|---|
| SCI-013 — OPEN | Reference metadata identifies goalkeepers by name/acronym while their position_group is Other; roles are static match fields and Substitute/unknown roles do not certify outfield status | Broad groups or spatial inference could misidentify a goalkeeper; static roles cannot establish temporary in-match role changes | Require explicit Goalkeeper+GK evidence; unresolved present roles make outfield exclusion not evaluable, while full-team geometry remains available | Provider role/participation contract and independently verified dynamic role changes |
| SCI-014 — OPEN | In real phase 4, detected-only populations contain fewer players and materially smaller hulls than all-valid populations; detection selection is not random sampling or ground truth | Subset geometry can be misread as equivalent full structure, improved compactness or measured reconstruction error | Export counts/coverage and absolute/relative selection sensitivity separately; no weighting, confidence index or effectiveness ranking | Independently justified observation/error model and external reference, under future authorization |

The inherited inclusive participation-window endpoint assumption remains explicit.
Unknown metadata completeness cannot establish an expected roster by itself.
Consecutive frames are correlated; descriptive episode summaries do not create
independent statistical observations. F3.1 makes no causal or effectiveness claim.

## F3.2 update — 2026-11-30

SCI-001–014 remain **OPEN**. Historical counts, eligibility and original products
are unchanged. SCI-008 is historical context only; no Pose source was accessed.

| ID | Evidence | Potential impact | Provisional treatment | Future resolution criterion |
|---|---|---|---|---|
| SCI-015 — OPEN | Phase 4 yields no hull-area candidates in the 72 configured scenarios; an explicit ANY of 16 indicators yields two geometric candidates. Fixed 3/5 s references cannot meet initial coverage with only 2 s of selected pre-context | Candidate meaning depends on reference, metric, thresholds, persistence and availability; neither count nor geometric expansion identifies a tactical error | Publish exact configurations, evaluable denominators, uncertainty and per-indicator evidence; no automatic parameter optimization, EPV selection or universal threshold | Independently specified football interpretation and external validation protocol in a future authorized scientific phase |
| SCI-016 — OPEN | Detected-only membership and missing/changed IDs can alter geometric distributions and the common-player intersection | A common subset controls membership only for that diagnostic; it can be small/selective and does not establish the original full-team geometry or individual responsibility | Preserve candidates with composition warnings, report intersected IDs and reference/pair denominators, compare each population to its own temporal reference; never call sensitivity ground-truth error | Validated observation/composition model and independently verified player participation/roles |

The first real ANY candidate begins at the first evaluable post-reference instant;
its start is explicitly uncertain. An evaluated threshold end is not confirmed
defensive recovery. Delivered EPV/pressure values remain association context and
were excluded from candidate definition, preserving the possibility of a later
noncircular association study without performing it now.
# F3.3 update — 2026-12-01

SCI-001–016 remain **OPEN**. No historical counts or eligibility are changed.

| ID | Evidence | Potential impact | Provisional treatment | Future resolution criterion |
|---|---|---|---|---|
| SCI-017 — OPEN | The same two historical candidates produce different geometric return/confirmation states under symmetric tolerance, ANY/ALL and persistence; an undershoot can exceed 100% scalar recovery while failing a symmetric band | Geometric return to one frozen reference does not establish restored tactical organization or reduced danger; observation/composition can also condition geometry | Keep independent indicators/peaks, exact parameters, signed timings, quality warnings and unclipped ratios; never optimize against EPV or label tactical success | Independently specified football interpretation and external validation under a future scientific authorization |
| SCI-018 — OPEN | Candidate B has only 4.8 s after its representative peak inside the authorized interval; all 16 ALL scenarios are selection-censored without combined return | Finite follow-up cannot establish that recovery never occurred; first observed return after a gap does not identify crossing time | Export requested/effective horizons, positive evidence separately from censoring, and crossing/start uncertainty; no automatic extension or survival-model inference | Explicitly authorized follow-up and an independently justified observation/censoring model |

## F3.4 update — 2026-12-01

SCI-001–018 remain **OPEN**. Original counts, labels and eligibility are unchanged.
Observable orientation is now authorized; gaze, cognition and tactical effectiveness
remain outside scope. This does not retroactively change earlier scope statements.

| ID | Evidence | Potential impact | Provisional treatment | Future resolution criterion |
|---|---|---|---|---|
| SCI-019 — OPEN | Official tutorial defines estimated shoulder front by left→right rotated +90°; hip/shoulder labels and projected geometry can disagree or degenerate | Anatomical front is an estimate, not independently verified facing, visual access or gaze | Preserve axial-only policy, independent pair metrics and ambiguous sign/resultants; never choose front using ball, opponent or future motion | Independent anatomical reference and explicit convention/label validation |
| SCI-020 — OPEN | At 25 Hz, finite differences amplify jitter; 2/5 cm hypothetical joint perturbations change some angular metrics materially while a common translation preserves them | Raw rates and short-window reorientation can reflect estimation variability; provider p90 is not a calibrated error distribution | Retain originals, explicit retrospective spans, controlled seed/pattern/magnitude and unavailable states; no confidence score or original smoothing | Independently calibrated correlated joint-error model and validated temporal interpretation |
| SCI-021 — OPEN | Operational movement states depend on prior coverage, speed/turn threshold, persistence, pre-existing movement and finite follow-up | An observed change or delay can be mistaken for attention, perception, preparedness or cognitive reaction | Separate first crossing, confirmed-run start and confirmation; export prior-only baseline and censoring; no ranking or optimized thresholds | Separately authorized scientific protocol with independent behavioral evidence |
| SCI-022 — OPEN | Real Pose frames 75601/75602 in period 1 have regressed clocks; period 1 and 2 also share clock 2900 s at different original frames | Naive clock-only joins or forced phase conversion can create false continuity or simultaneity | Preserve periods and original identifiers; reject inconsistent whole-phase transfer; validate bounded consistent observations and keep empty/unassigned frames unevaluable | Provider clarification and independently validated time/period contract; no automatic source correction |

Real phase-4 metadata-team analysis includes 16 delivered player identities;
eight have no evaluable torso orientation in that five-second window. Membership
and delivered XY do not certify an active eleven. Their missing posture is not
zero orientation or poor preparation. No historical population difference is
reinterpreted as temporal recovery. SCI-009/010/011/013/014 remain applicable.

## F3.5A update — 2026-12-01

SCI-001–022 remain **OPEN**, including SCI-008 and the phase-251 frame/clock
conflict. Integration does not independently validate anatomy or tactical meaning.

| ID | Evidence | Potential impact | Provisional treatment | Future resolution criterion |
|---|---|---|---|---|
| SCI-023 — OPEN | The historical 16-player phase-4 Readiness result has 11 confirmed movement changes but only four points jointly meeting prior angular coverage and available confirmation timing for the default matrix | Conditioning on observable posture and motion can change the displayed cohort; visual distribution is not a validated association | Keep all rows, explicit overlapping exclusion reasons, requested-slot denominators, separate populations and no regression/ranking/significance | Separately authorized F4 protocol specifying target population, missingness, correlated observations and independent validity evidence |


## F3.5B update — 2026-12-02

SCI-001–023 remain **OPEN**. Presentation does not resolve scientific questions.
Regional visibility and selected-player availability are distinct from original
metric populations; zoom never supplies a new collective estimate. Directional
arrows are display conventions over original/existing evidence, not gaze or intent.
SCI-008 sample/full separation, SCI-022 temporal conflicts and SCI-023 matrix cohort
restrictions remain explicit. No F4 association, causal interpretation or readiness
score was introduced. No new scientific method was added.

## F3.6A update — 2026-12-03

SCI-001–023 remain **OPEN**. Exact repetition of bounded historical calculations
under instrumentation supports technical reproducibility, not scientific validity
or eligibility. Resource costs, cadence and cache lifetime are operational matters.
No new uncertainty/degradation experiment, parameter search, multi-match inference
or outcome classification was performed. F4.1–F4.4 and Data Quality Requirements /
Sensitivity Map are proposals only; original observations are not ground truth,
sensitivity ranges are not confidence intervals, and frames/joints are dependent.

## F3.6B update — 2026-12-03

SCI-001–023 remain **OPEN**, without new scientific conclusions. Exact equality of
the four historical engines and all three operational profiles establishes bounded
technical reproducibility only. Preserve candidate A's uncertain onset, candidate
B's available-horizon censoring, unconfirmed combined recovery, Readiness missing
and non-evaluable states, SCI-008 sample/full distinction and phase-251 clock/frame
conflict. Existing historical evidence and hashes remain intact; no new experiment
on those alternate cases was run. Scientific Evidence Inspector and Data Gap
Analysis are documented future F4 concepts, not executable features or confidence
scores. “No determination can be made from the available evidence.” remains a valid
prospective outcome with a documented reason, not an optimization failure.

## F4.1 update — 2026-12-03

SCI-001–023 remain **OPEN**. The versioned
[issue-to-hypothesis map](../research/0.1.0-draft/scientific-issues.json) records every
issue's affected hypotheses/variables, historical evidence, risk, mitigation,
residual limit, exclusion implication and future research need. The
[initial data gaps](../research/0.1.0-draft/data-gaps.json) are acquisition/design
proposals, not resolved issues or causal claims. No historical result is changed.

The protocol distinguishes simultaneous population differences (SCI-014) from
temporal recovery, candidate onset uncertainty from right-censoring (SCI-015/018),
prior body orientation from future movement/gaze (SCI-019/021), and joint support
from independent sample size (SCI-020/023). SCI-002/003/008/022 remain synchronization
gates. Local official README announcements of 10 XY/events and 2 Pose matches differ
from 20 declared XY/event/phase/metadata paths in the pinned tree; the physical175
announcement and Cup eligibility remain unconfirmed. No source-count inference
resolves SCI-006. All real hypotheses are NOT_EVALUATED, pending protocol approval.

## F4.1R update — 2026-12-05

SCI-001–023 remain OPEN. Official documentary verification now establishes the
Cup2.0 dataset-level scope, the ten-to-twenty catalog expansion and the physical175
announcement. An older official portal says176; underlying aggregate membership,
per-match/revision certification and event-version comparability remain unresolved.
Current GitHub/HF metadata matches the existing scientific pins; none was advanced.
See [verification](f4.1r/official-source-verification.md) and the revised issue map.

Current EPV documentation clarifies a30-second/interruption probability concept;
pinned CSV encoding/algebra/model equivalence/as-of attribution remain pending.
No scientific hypothesis was evaluated. Existing synchronization, composition,
onset, censoring, joint/angular and selected-cohort limitations remain in force.

The original F4.1 variable dictionary misstated Recovery proportion as a fraction
and described a representative peak. Existing recovery_metrics/recovery_detector
actually use100 times the ratio and each indicator's own peak. The revised0.2.0
dictionary corrects this documentary mismatch; the original draft, engines and
historical results remain byte-identical. Nine methodological decisions are recorded
as approved by the supplied addendum; D06 and exact revised-protocol approval remain
pending. No issue is closed by this review.
