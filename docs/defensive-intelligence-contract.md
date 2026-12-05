# Common defensive-intelligence result envelope

Schema version **1.0.0**, implemented in `defensive_contracts.py`. This is an
interchange envelope, not the integrated F3.5 product or a unified performance
index. It can wrap Shape and Breakdown now, and future authorized products using
their own evidence schemas. Recovery and Readiness are not implemented.

| Field | Meaning |
|---|---|
| schema_version / engine_version | Separate interchange and analytical versions |
| product / eligibility | Named producer; eligibility remains Unverified |
| match_id / analyzed_team / period | Explicit source match, fixed team and single period |
| episode | Kind and identity; official phase versus derived candidate are distinct |
| frame_domain / interval | Existing EpisodeSelection fields; XY never becomes a Pose ID |
| configuration / indicators | Exact executed settings and named indicators, no implicit defaults |
| evidence / observation_quality / warnings | Product evidence, denominator/availability records and limitations |
| provenance / analysis_identity | Source/implementation hashes and content-bound analysis identity |

`defensive_result` constructs the common envelope. `shape_envelope` is an optional
adapter over an unchanged F3.1 bundle; it does not rewrite historical outputs.
`envelope(result, candidate)` adds parent_selection and interval_semantics for
Breakdown. The original official phase is parent metadata, not the candidate ID.

Candidate navigation publishes a normal `EpisodeSelection` with `phase_id=None`
and `frame_domain='xy'`. It retains match, period, original start frame, exclusive
end frame, original-clock bounds and optional margins. The navigation interval
includes the last observed true record using a nominal following XY slot; this
endpoint does not replace a null/unknown analytical candidate end. A separate
match-scoped `_defensive_origins` sidecar binds the envelope to the exact selection
token. Stale sidecars are not treated as current candidate origins after selection
changes. Existing `_episode_selections` consumers remain compatible.

Opening Shape creates a subset view of stored F3.1 metrics, with an explicit
fixed user-selected team and recomputed descriptive summaries only. It does not
recalculate player geometry or modify the original bundle. Candidate margins are
limited to the explicitly analyzed parent interval; expanding it requires a new
explicit analysis. Catalog filters and official margins remain independently
preserved. The original official-phase catalog is never modified by candidates.

Body Pose remains a distinct frame domain. The Breakdown action only routes to
an already-open Pose explorer; it does not read/open/build Pose during analysis.
Exact cross-product synchronization remains the responsibility of the existing
F2 mechanisms. Actual Pose handoff was not exercised in F3.2 validation because
the authorization forbids Pose reads.

## Additive F3.3 product

Recovery uses the same 1.0.0 common envelope through `recovery_navigation`.
Historical contract code is unchanged because F3.2 provenance hashes include it.
Recovery evidence adds originating candidate/analysis identities, frozen onset
references, requested/effective windows, separate temporal anchors and peaks,
combined and independent indicator states, censoring, metrics, observation quality
and original context. `authorized_selection` remains separate from the narrower
observed navigation interval. See [integration](defensive-recovery-integration.md).

## Additive F3.4 product

The common schema remains **1.0.0**, with `product="Defensive Readiness"` and a
separate product schema 1.0.0. The adapter lives in `readiness_navigation.py`;
historical contract code/hashes are unchanged. An authorized EpisodeSelection,
optional candidate/recovery identity, fixed team, player IDs, original EventAnchor,
executed configuration, independent orientation/stance/movement evidence,
observation quality, censoring and original-source provenance are retained.
`anchor_frame_domain` and `pose_frame_domain` are distinct. An exact-clock cursor
handoff cannot substitute a nearest frame. Recovery and candidates are optional.
See [F3.4 integration](defensive-readiness-integration.md).

## Additive F3.5A episode integration

The historical common schema and its source are unchanged. A separate versioned
Integrated Episode Contract references all four verified products, with per-engine
compatibility, configurations, populations/player cohorts, original intervals,
frame domains, source/derivative hashes and observation scopes. It does not embed
full engine payloads. Presentation state and future workbench fields are separate
from analytical identity. See [contract and resolver](defensive-episode-contract.md)
and [future shared state](tactical-workbench-state.md). Earlier future-tense
descriptions in this document are historical phase boundaries, not current status.

## Additive F4.1 research declarations

Schema 1.0.0 and protocol 0.1.0-draft add separate question, protocol, Evidence Passport,
Data Gap Analysis, flow and source-plan declarations. They reference the original
episode/analysis/source identities without changing protected common engine contracts.
Research identity is distinct from episode identity and operational run identity.
The [Evidence Passport](scientific-evidence-passport.md) preserves separate XY/Pose
frames, explicit anchors/periods/windows, original candidate/configuration references,
quality, uncertainty and censoring. Runtime presentation state cannot change results.

See [structural schema](../schemas/research/1.0.0/declaration.schema.json) and
[semantic validator](../src/defensive_intelligence/research_contracts.py). F3.6B
ArtifactReference v2 remains the portable evidence mechanism. Future navigation and
batch adapters are designs only; all real hypotheses remain NOT_EVALUATED.

## Additive F4.1R review extension

Schema1.1.0 wraps the unchanged original passport with exact source-verification and
methodological-decision references, explicit D06 inference restrictions and an
eight-category follow-up ledger. Parent/revised/decision identities are joined by
an amendment record and an unfilled approval request. Nine user-approved methodological
decisions cannot authorize a new protocol identity or execution automatically.
See [review passport](f4.1r/scientific-evidence-passport.md) and
[review schema](../schemas/research/1.1.0/review-declaration.schema.json). Original
engine contracts, artifact references and all real NOT_EVALUATED states are retained.
