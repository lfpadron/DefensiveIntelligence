# Scientific Evidence Passport — contract 1.0.0

The passport is a portable declaration about one research question/hypothesis under
an exact protocol. It is not the tactical episode identity, a runtime run ID, a
confidence score or a completed Scientific Evidence Inspector.

The [structural schema](../schemas/research/1.0.0/declaration.schema.json) describes
the common envelope. The [semantic validator](../src/defensive_intelligence/research_contracts.py)
enforces state, identity, absence of invented results, denominator, censoring,
portable-reference and uncertainty rules. Schema-only validation is insufficient
for those cross-field invariants. No JSON Schema dependency or generic engine is added.

| Required content | Meaning / allowed pending value |
|---|---|
| passport_id, research_question_id, hypothesis_id | Stable scientific labels, never an operational session ID |
| protocol_id, protocol_scientific_id; envelope protocol_version | Exact versioned approved/draft declaration binding |
| data_foundation | Source revisions/checksums, product scope, eligibility and historical-versus-new provenance |
| selection | Population, inclusion/exclusion, anchor, period, window and frame-product distinction |
| effective_sample | Full named flow contract, or null before denominators exist |
| method, configuration | Estimand, comparison and frozen scientific parameters |
| status | Feasibility, execution, conclusion, summary and explicit basis |
| result_references, effects | Existing verified portable results or empty list/null when unevaluated |
| uncertainty, sensitivity | Separately typed records; pending values null |
| quality, censoring | Source support/limitations and independent follow-up/onset status |
| limitations, data_gaps, improvement_plan | Present limits and proposals with residual uncertainty |
| practical_application | Permissible interpretation; may state no recommendation justified |
| workbench_references | Compatible source/analysis references for future navigation, not a new calculation |
| reproducibility_manifest | Source/engine/protocol/registry/configuration identities and declared implementation versions |

The envelope carries schema_version, kind, protocol_version, synthetic, content and
scientific_id. Canonical UTF-8 sorted JSON rejects NaN/Infinity. Runtime profile,
worker count, elapsed time and run ID may be separate runtime_metadata; changing them
does not change scientific identity. Scientific configuration cannot be hidden there.
Changing a source checksum, protocol version, estimator, window or population changes
scientific identity. No personal filesystem paths belong in the envelope.

Artifact references reuse F3.6B ArtifactReference v2: sha256, logical_path relative
to configured DATA, provenance, version and identity. Offline resolution checks the
reference identity, containment/symlink escape and file hash. It does not download,
rebuild or accept a same-named replacement. Historical artifact bytes/IDs remain
unchanged; any new portable representation has its own representation identity.

The [incomplete synthetic example](../tests/fixtures/research/passport.json) is marked
synthetic:true and contains no real effect, interval, result artifact or sample size.
Synthetic examples are not scientific evidence. A real F4.1 passport cannot claim
execution. Available results in a future contract increment must have traceable
references, meaningful units and a reviewed conclusion basis.

Future export is a standalone JSON declaration plus references/manifest, with no
bundled originals. Future Workbench navigation must validate compatibility before
sharing selection, candidate, parameter and margin state. A failed/missing reference
produces a data gap, not a silent recomputation. No passport UI/export button is
implemented in F4.1; validation CLI checks declarations only.
