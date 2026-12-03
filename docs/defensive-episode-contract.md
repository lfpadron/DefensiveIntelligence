# Integrated Episode Contract — F3.5A

Schema and adapter version 1.0.0. `intelligence_contracts.py` has no Streamlit
dependency. The historical defensive-result envelope remains unchanged. None of
the files included in F3.1–F3.4 implementation hashes is modified.

`EpisodeRequest` carries the original EpisodeSelection, fixed team, explicit XY
population, optional candidate, selected players, optional exact anchor, expected
executed configurations and chosen parent identities. Configuration expectations
are optional: the UI explicitly selects a result identity and displays its actual
configuration. It never pretends a selected alternative used another configuration.

The integrated contract contains match/period/team, original official identity,
optional derived candidate, original frame domain and half-open frame/clock bounds,
margins, requested interval, selected players, anchor, source/product versions,
per-engine references, hashes, availability and observation scope. Each reference
retains its identity, executed configuration, own effective window, reasons and
provenance. Recovery candidate-specific windows/censoring and Readiness movement
states are compact projected evidence, with verified references back to originals.
Presentation state is separate. No full original tables or analysis payloads are
embedded in the integrated contract. Adapter file hashes bind new export identities
to the exact integration implementation, without changing historical result keys.
`observation_evidence` explicitly retains compact candidate uncertainty, original
Recovery summaries/censoring/windows, player movement states/censoring, observation
counts, metric-status counts, issue counts and original warnings. These counts
describe projected rows or metrics; they are not independent samples or scores.

XY and Pose IDs are never interchangeable. All observations carry their own domain,
period, clock and source identity. A timeline cursor preserves these fields. An
exact target period/clock is required for explorer cursor transfer; neighbouring
frames are never substituted. Existing frame/clock validation and indexed access
remain authoritative, including rejection of phase 251's conflicting conversion.

## Evidence resolver

`EvidenceResolver.inventory` reads bounded manifests, not full analysis payloads.
Explicit loads verify completion, identity digest, current engine version and
implementation hashes, original source hashes/revisions, payload checksum and
payload/manifest identity. Parent dependencies are recursively verified: Breakdown
→ Shape; Recovery → exact Breakdown identity; Readiness → originating Breakdown
when present. Parent interval/source/match/period/team mismatches are rejected.
Source stamps guard the live UI against changes after explicit source verification.

Statuses are **Compatible result available**, **Partially compatible result**,
**Incompatible result**, **Missing result**, **Not evaluated**, and **Not applicable**.
Same clock values in different periods are incompatible. Different selected
population, expected configuration, parent, player or anchor is incompatible.
An overlapping but different interval/domain/official identity is partial and
retains its own context. Same-domain equal clock bounds with inconsistent original
frame bounds are rejected. Disjoint intervals are incompatible. Compatibility
does not imply joint availability, evaluability, accuracy or scientific validity.

Multiple compatible results remain explicit choices. Incompatible historical
implementations stay on disk and are listed separately with reasons. No algorithm
chooses the most favourable outcome or runs missing engines. Empty executed
Breakdown evidence produces Recovery Not applicable; it does not suppress
independent available Shape or Readiness. With no selected result, Missing is
different from an engine that has not been evaluated in the current workflow.

Loads parse one bounded historical JSON (maximum 128 MiB), construct a compact
projection and release that full local payload. Only one projection per engine
is held by this resolver; other existing engine/session references may remain.
Views reuse those projections. Manual release drops integration references only.
It deletes no files and makes no promise that Python immediately returns RAM.
TECH-005 remains open; no automatic retention or eviction policy was added.

## Navigation and exports

The shared `_episode_selections` contract remains authoritative. Match-scoped
`_intelligence` preserves the executed request, references, candidate, original
cursor, player and presentation. A return action restores the prior integrated
selection and margins. Explicit navigation may load a chosen original derivative
into the existing engine model or open already prepared Pose inputs. No analysis,
download or cache reconstruction is triggered by navigation. Partial evidence is
inspectable in the integrated context; engine handoff requires full compatibility.
An engine with missing, not-evaluated or non-applicable evidence can still be opened
at its existing controls. This opening never executes an analysis.

The package contains eight named JSON/CSV evidence files, a checksum manifest and
three optional SVG views under external `derived/defensive-episode-exports`.
Null/empty cells remain unavailable. Source-derived observations, existing
analytical values, partial context and censored states remain distinguished.
Historical export folders are not copied or modified. No LLM narrative is generated.


## F3.5B presentation adapter

WorkbenchState 1.0.0 implements the reserved presentation concepts independently
of EpisodeRequest and the immutable scientific identities. Four explicit result
choices are checked together with their Shape/Breakdown parent keys before
combination. A population or source-scope change never relabels loaded evidence.
Partial intervals retain their executed context and unavailable observations.
See tactical-workbench-state.md and workbench-playback.md. No F3 engine or
historical integration result is changed by graphical player/region selection.

## F3.6B operational extension

The scientific selection, population, reference, anchor and censoring contracts
remain unchanged. Catalog receipt v2, ArtifactReference v2, ResourceProfile and
TaskIdentity/checkpoint are separate operational contracts. A portable artifact has
its own representation identity and checksum while retaining its scientific key.
Profile and runtime location never enter that scientific key. See
[operational contracts](f3.6b-operational-contracts.md) for verification, ownership,
invalidation, release and legacy compatibility. A changed catalog pin releases
incompatible session models; it does not rewrite an executed result's receipt.
