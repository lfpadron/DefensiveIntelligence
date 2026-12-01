# Defensive Recovery engine, references and censoring

F3.3 v1.0.0 is additive. F3.1/F3.2 analytical files and their implementation
identities remain unchanged. The existing F3.2 loader verifies current sources,
analysis identity, code hashes, completion, result checksum and parent F3.1
checksum/code/selection compatibility before Recovery consumes a candidate.

## Modules and data flow

| Module | Responsibility |
|---|---|
| recovery_contracts | Validated immutable bounded configuration; explicit workflow states |
| recovery_reference | Copy the actual originating onset reference, including rolling statistics; freeze alternative populations at the same onset |
| recovery_windows | Intersect requested anchor/horizon with shared authorization and indexed period/source bounds |
| recovery_detector | Independent scalar band decisions and ANY/ALL, with original temporal validity |
| recovery_stability | Continuous original-clock runs, entry/confirmation/exit and explicit censoring |
| recovery_metrics | Signed magnitude, proportion, rate, residual and anchor deltas |
| recovery_quality | Reuse F3.1/F3.2 quality, common-player geometry and context association |
| recovery_runtime | Verify parent, reuse preparation/results, optionally calculate missing authorized tail metrics, persist derivatives |
| recovery_graphics | Plot stored observations/bands/runs; existing F3.1 spatial renderer |
| recovery_navigation / recovery_exports | Additive common envelope, shared XY selection and bounded audit products |
| recovery_ui | Explicit form submission; stored results, controls and navigation |

Frozen reference preparation is keyed by metric bundle, original candidate and
selected indicator tuple. Changing tolerances, persistence, ANY/ALL or band does
not rebuild references or common-player diagnostics. Alternative populations use
their own frozen retrospective reference and do not replace the candidate's
population. A changed composition qualifies geometric interpretation explicitly.

The primary result combines selected indicators. Each indicator also retains
its own status, runs, first return, confirmation, own-peak delta and stability
after confirmation. No cross-unit score or blended peak is created.

## Windows and elapsed support

The search is half-open [anchor, anchor+horizon), clipped by shared authorization
and existing index period/source descriptors. Last sample clock + nominal 0.1 s
defines a navigation/source-slot boundary; it does not supply additional elapsed
persistence. Censoring reasons remain attached even after an observed positive
criterion. Missing clocks/metrics, duplicates, gaps and period changes cannot
join runs. First observed return after unavailable evidence has an uncertain
crossing. The exact state table and formula signs are in the methodology.

If a user confirms an extra interval, only missing tail observations up to the
effective requested horizon are computed through the existing F3.1 calculator
and XY index. Compatible already-prepared tail frames are reused across longer
horizons in the session. No preceding reference is repaired. The original parent
bundle is not mutated. Selection caps remain 6,001 original XY records and 128 MiB
per serialized analytical derivative. Frames keep original XY IDs and ordinals.

## Storage, identity and performance

External directories under the configured cache root:

* `derived/defensive-recovery/<identity>/analysis.json` and `manifest.json`.
* `derived/defensive-recovery-metrics/<identity>/` for explicitly authorized tails.
* `derived/defensive-recovery-exports/<identity>/` for requested products.

Identity includes sources, originating analysis and its full identity, candidate
IDs, fixed team, population through the parent configuration, selection,
recovery configuration and implementation hashes. Writes use temporary files and
atomic replacement; reads verify hashes and bounded size. Parent verification
still occurs on explicit analysis/load, even for warm Recovery results; reported
warm times include it. No whole-match scan, index rebuild, transfer or Pose read.

TECH-005 remains open: byte limits are not a process memory limit, retained result
sets accumulate, and no eviction or automatic deletion is introduced. Cold means
new derivative computation, not an operating-system cold filesystem cache.
