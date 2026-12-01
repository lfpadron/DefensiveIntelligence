# Defensive Breakdown — references, detectors and execution

The scientific contract is in [the methodology](defensive-breakdown-methodology.md).
All core modules run independently of Streamlit and use existing F3.1 records.

| Module | Responsibility |
|---|---|
| breakdown_contracts | Validated reference/threshold/configuration dataclasses, 16 indicators and units |
| temporal_reference | Period/clock/identity validation, contiguous reference segments, scalar median/SD/MAD, composition and coverage |
| breakdown_detectors | Signed/relative change, backward rate, absolute/relative criteria and three-valued ANY/ALL |
| breakdown_segments | Clock persistence, confirmation, known/unknown ends, bounded grouping and indicator peaks |
| breakdown_quality | Included identities, observation warnings, per-player distances, common-player diagnostic geometry and four-population comparisons |
| breakdown_context | Original phase/event/possession and delivered EPV/pressure association after detection |
| defensive_contracts | Common versioned envelope, F3.1 adapter and compatible candidate navigation |
| breakdown_runtime | Explicit preparation, compatible F3.1 reuse, references/diagnostics reuse and checksum-bound external results |
| breakdown_navigation | Shared selection and stored-metric Shape subset views |
| breakdown_graphics | Result-only timeline, observation markers and compact catalog rows |
| breakdown_exports | Bounded CSV/JSON, provenance/checksums and candidate navigation envelope |
| breakdown_ui | Explicit form, filters, saved results, plots and navigation |

## Reference contract

`ReferenceConfig` accepts fixed / rolling / selected, window_seconds, selected
start/end offsets, minimum frames and minimum nominal slot coverage. Offsets are
relative to the parent episode's start. All modes evaluate only after the
reference interval ends; no future reference values enter detection. A reference
record retains requested and observed clocks, available count, nominal slots,
metric-specific evaluable counts/coverage, median, population SD, MAD, denominator
sets, original record indices, composition sets, issues and evaluability. The
minimum-frame and coverage checks are mathematical/operational exploration
settings, not a scientific sufficiency certification.

References cannot reach outside the selected padded interval. For phase 4 with
2 s before, a fixed 3 or 5 s reference fails the initial 80% coverage requirement;
the app does not fetch extra tracking to make it pass. Rolling references can
become evaluable later. Missing/nonunique clocks, frame IDs and original record
discontinuities create separate segments. No interpolation is performed.

## Indicators and candidate segmentation

Structural expansion uses width, depth, hull/rectangle area, RMS dispersion and
mean centroid distance. Separation adds pair mean/median, nearest mean/median/max
and centroid-distance median/max. Ball-relative indicators use centroid, nearest
and second defender distance. Each indicator stores original value, reference,
absolute/relative change and statuses, original denominator, reference count,
backward rate, effective threshold and a true/false/unknown decision. Nonfinite
derived changes stay unavailable. Rates are not used as hidden detector inputs.

Thresholds may be different by indicator through the pure API. The current UI
offers a shared relative percentage and individual absolute thresholds, with
relative / absolute / both. Both requires every enabled criterion to be evaluable
and strictly exceeded. Across indicators, explicit ANY or ALL uses documented
three-valued logic; unknown is never converted to false or zero.

Candidates retain constituent runs, start/confirmation/last supported/end clocks,
supported duration, full span, start uncertainty, boundary truncation, unknown end,
triggering indicators and per-indicator maximum values/change peaks. First
triggering indicator in configuration order supplies the labelled representative
peak; the timeline's star uses the displayed indicator's own peak. There is no
cross-unit peak sum or weighted score. A merged false gap does not count toward
threshold persistence or supported exceedance duration.

Observation quality never silently filters a candidate. Common-player geometry
uses only stored F3.1 coordinates. An unchanged population reuses original metrics;
a changed subset is cached by frame/population/ID intersection. Per-player and
common-player denominators differ and remain explicit. Neither comparison proves
individual responsibility, equivalent team structure or reconstruction accuracy.

## Runtime, cache and portability

`BreakdownRuntime` takes an existing `ShapeRuntime`. Initial explicit opening
verifies four current XY/context inputs and an existing XY index. This includes
integrity hashes; it is not a full-record analytical rescan. No builder, transfer,
historical quality pipeline or Pose access is invoked. `analyze` requests only the
explicit parent interval from F3.1; matching derivative/memory results are reused.

Identity binds engine/implementation hashes, parent F3.1 identity, four source
identities, parent interval/margins, fixed team, population, reference, thresholds,
combination, persistence and separation. Derivatives live under
`DI_DATA_DIR/derived/defensive-breakdown/<identity>/`. Atomic `.part` replacement
and a completion/checksum manifest gate reuse. A compatible saved set and its
parent F3.1 derivative can be loaded explicitly without calculation. Original
source stamps and index validity are checked before reuse. No absolute personal
path is embedded in persisted scientific identities or source code.

Threshold/persistence/separation changes reuse references, diagnostics and stored
geometry when their configuration is unchanged. Population/reference/indicator
changes may rebuild bounded reference diagnostics, but do not read raw tracking
again when the parent metrics are compatible. UI layers, cursor, filters and
panels operate only on saved results. Recovery, Readiness and F3.5 are absent.

The inherited 6,001 selected-record and 128 MiB serialized-result limits are
operational bounds. Python objects can use more memory before serialization;
multiple viewed analyses can remain in session memory. This is not a streaming
implementation or a memory guarantee. External cache eviction is not automatic.

## Exports and reproducibility

Analysis export includes defensive-breakdown-candidates.csv, timeline.csv,
reference.csv, observation-quality.csv, context.csv, summary.json,
configuration.json (all prefixed defensive-breakdown-) and manifest.json.
Selected-candidate export adds defensive-breakdown-selected-candidate.json.
Each manifest records identity, source/code provenance, units, authorized parent
interval, size and SHA-256 per file. CSV blanks are unavailable, not zeros.
Reference indices always refer to original records inside the analyzed parent
selection. Context boundaries may describe an overlapping official phase/event;
they do not authorize exporting observations beyond that selection.

Offline tests block network transfer. Reproduce the real bounded validation with:

```console
python scripts/validate_breakdown.py MATCH_ID EXTERNAL_OUTPUT_DIRECTORY
python scripts/validate_breakdown_agent.py http://127.0.0.1:8507 MATCH_ID EXTERNAL_OUTPUT_DIRECTORY/agent
```

The second command requires a separately started local Streamlit test instance
with `--server.enableAgentApi=true`. This flag is not committed to app config.
The validation script blocks transfers, Pose/archive opens, index builders and
historical analyzers, checks original hashes, and guards against compatible
geometry recalculation/raw XY reads during parameter exploration. Numerical
verification and rendering timings are not scientific validation or FPS claims.
