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
