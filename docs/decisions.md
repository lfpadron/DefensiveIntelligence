# Technical decisions — F1.1

1. **Preserve an accepted baseline.** Commit `9a1eeac` contains the reviewed F0 state, after removing its personal checkout path and strengthening ignores. The configured author name was supplied by the user; identity stays in Git configuration/history, not application source. F1.1 changes remain separately reviewable. No remote was created.

2. **One dependency source with compatible launchers.** Runtime/dev ranges live in `pyproject.toml`; uv 0.11.15 generated a universal `uv.lock`. Both existing requirements files are generated pinned/hash exports. The app is a non-packaged source project (`tool.uv.package=false`), so no editable local path is embedded in exports. uv is an optional development tool, not a runtime service. The existing pip launchers continue working and bootstrap pip if uv omitted it. Python 3.12+ is declared; Windows/Python 3.14.3 is the executed platform. [uv locking and syncing](https://docs.astral.sh/uv/concepts/projects/sync/), [uv project layout](https://docs.astral.sh/uv/concepts/projects/layout/).

3. **No new runtime dependency for integrity.** Hashing, JSON, CSV, ZIP, GZIP, provenance and eligibility use the standard library. JSON is bounded in memory; JSONL/CSV and compressed payloads are incremental. JSONL is the supported path for large streaming records. No database, private API, account, cloud analysis service or tactical metric is introduced.

4. **Coherent source snapshots.** Resolve a commit before reading the three catalog documents. Publish the validated snapshot atomically, or preserve the last usable snapshot. A Git tree SHA is never represented as a commit. Legacy F0 metadata remains readable, with unknown revision clearly marked. Do not retroactively invent download history.

5. **Separate receipt from inspection.** Each event is an external immutable JSON file with explicit scope, expected values and observed fingerprints. Reinspection uses the original transfer receipt when present. An existing file without a receipt gets `observed_existing`, with a null download timestamp and current metadata only as a validation reference. Local records are not cryptographically signed or protected against user edits.

6. **Preserve originals and enforce this phase's limits.** Full tracking and Body Pose downloads are blocked at both UI and Python API. The small official manifest sample is permitted, capped at 20 MiB like other small downloads. No API flag silently bypasses this. Rejected transfers leave failure events; cached failures are preserved for review rather than overwritten.

7. **Portable file publication.** Transfers use an exclusively created `.part`; a final path is also created exclusively and copied in bounded blocks after integrity verification. Hard-link promotion was rejected after Windows sandbox tests showed a filesystem permission failure; it would also restrict caches on filesystems without hard links. Final publication is therefore not an atomic rename: a crash can leave an incomplete destination plus `.part`, which inspection flags. Existing originals are never overwritten. Concurrent processes are not a supported orchestration mode; a competing partial is preserved and the attempt fails explicitly.

8. **Keep uncertainty visible.** Missing assets and unavailable expected hashes are `NOT_EVALUATED`, not evidence of corruption. Legitimate null/empty values produce `WARNING`. Unsupported formats and incomplete previews do not become summary `PASS` solely because a path exists. Exact counts come from completed parsing, not manifest numbers or preview length. Without trusted expectations, syntactically valid truncation may remain undetectable.

9. **Eligibility is configuration, not inference.** `Confirmed`, `Excluded` and `Unverified` are separate from file availability. Human-reviewed evidence is required for a confirmed/excluded configuration entry. A generic metadata anomaly rule reports `not_started` with play data without rewriting status or excluding the match. No actual match ID appears in business rules.

10. **Tests distinguish environments and evidence.** Unit tests use generated synthetic fixtures and block application HTTP calls. AppTest is included in the offline suite but needs local OS sockets; sandbox restrictions were handled by running it with appropriate local permissions. Separate real-data checks use only the official small assets already authorized. No passing result is inferred for other operating systems, Python versions, remote CI, full tracking or full Body Pose.

11. **Scope boundary.** Dependency locking was authorized now by the F1.1 brief even though it appeared later in the original F0 roadmap. Structural checks do not implement semantic tracking/pose schemas, timestamp continuity, coverage, orientation, defensive metrics or EPV. Stop at F1.1 and wait for explicit F1.2 authorization.

## F1.2 decisions (2026-11-28)

12. **Preserve the existing F1.1 commit.** On entry the working tree was clean at
`055528b3145725f6c94d623b7061b6e0188591de`, a child of F0 `9a1eeac`. It already
contained F1.1 and the user's publication helper. Reuse that independent commit
rather than duplicating it or rewriting history. An `origin` already existed;
F1.2 never changes or contacts it. The original 90 tests passed before changes.

13. **Separate full XY from the accepted small downloader.** Keep historical generic
inspection and its full-file guards unchanged. New `tracking_download.py` uses pinned
LFS content expectations and atomic no-replace publication; it does not reuse the
small downloader's exclusive-copy method. This resolves the F1.1 limitation without
changing historical reports. Full Body Pose remains blocked.

14. **Authorization belongs to the execution.** F1.2 originally required an explicit
environment list in the UI. [UX-005](data-integrity.md#interactive-downloads) makes
the list optional and retains any configured restrictions. Consent applies once
to the reviewed file. The CLI's explicit download flag still applies only to its
single match argument. The reference match remains an execution parameter.
Its eligibility remains Unverified.

15. **No guessed lineup or missing-frame truth.** Coverage follows metadata participation
windows with a documented inclusive-endpoint assumption; substitutions, red-card
endpoints and bench players do not require a 22-player rule. Temporal grid holes
are inferred only within a consistent observed period. Null-period transition
frames and missing possession attribution are contextual. No source observations
are corrected, deleted, resampled or silently interpolated.

16. **Independent status and impact.** A contextual WARNING is not an integrity FAIL.
Apparent movement thresholds are review parameters, not validated biomechanical
limits. Units, pair selection, denominators and non-evaluated cases travel with
exports. The generic F1.1 inspector keeps its original results.

17. **Bounded analysis and observable cost.** Standard-library streaming, capped
identity/bin structures and examples, no database or new dependency. Real elapsed
time and OS memory high-water marks are recorded before setting any performance
target. Independent run folders avoid mixing summaries from repeated analyses.

18. **Keep the inherited publication helper portable.** Remove its embedded personal
repository URL; use existing `origin` or explicit `DI_PUBLISH_REPO_URL`. Preserve
the helper's workflow, but execute no publication command. Parser validation only;
push behavior is deliberately untested in this phase.

19. **Close F1.2 only.** Document real warnings and Windows-only execution evidence.
No full Body Pose, other full match, tactical metrics, EPV, smoothing, correction,
remote changes or publication. F1.3 requires new authorization.

## F1.3 decisions (2026-11-29)

20. **Consolidate the approved baseline separately.** The accepted F1.2 changes
were still uncommitted. All 144 tests, compileall, pip check, offline lock check
and diff checks passed before local commit
`b7db3d92826e69d4623450d444e8d1f7a4e71176`. No history was rewritten, remote changed
or publication helper executed. F1.3 remains a separate reviewable working diff.

21. **Contracts precede code.** Read pinned README/tutorials and official CSV
specifications, inspect actual headers and values, then document applicable,
optional and unknown fields. Download only the authorized event CSV and official
documentation; reuse other inputs. Validate all revisions and fingerprints.
Unknown legacy download dates stay unknown. Body Pose sample is hashed only.

22. **Preserve temporal identity and uncertainty.** Match + period + frame is the
primary key. Period clocks may overlap. Time fallback has explicit configurable
tolerance and tie handling. Exact frame identity does not hide conflicting clocks;
those points are excluded from spatial distance calculation. Both event endpoints
are retained. Truncated analysis cannot certify uniqueness.

23. **One phase row, two roles.** Use the tutorial's half-open phase intervals and
an interval sweep. Do not expand phases into per-frame copies or count both roles
twice. Preserve the prior inclusive metadata-end assumption separately. Report
redundant/incompatible overlaps and uncovered intervals without calling gaps loss.
Defending team is explicitly inferred from the other metadata team.

24. **Conditional metrics remain delivered attributes.** EPV and pressure apply
to player possessions. Nulls elsewhere are structurally expected; reasons within
the applicable type may be unknown. Do not infer fine applicability for the
remaining 322-column schema, recalculate EPV or construct pressure/tactical models.
Observed `disruption` labels remain unchanged; normative code validation is unresolved.

25. **Spatial transformation is not correction.** Apply the official possession
orientation and actual pitch dimensions, retain originals, and distinguish
detected/extrapolated observations. Large OBE distances under this convention
expose unresolved interpretation; do not choose a different rotation simply to
minimize them or label them validated tracking error. No comparison of phase
coordinates without an unambiguous contract.

26. **Operational availability is not scientific sufficiency.** Report empty-frame
set equality, conditional event cohorts, phase/team coverage and configurable
transition scenarios with denominators. Actor XY + ball XY at one endpoint is a
narrow availability definition. A phase with any-player XY + ball XY need not have
complete team coverage. No causal claim or definitive study threshold follows.

27. **Bound resource use and separate views from computation.** Stream JSONL,
index only event queries and interval endpoints, retain bounded identities/bins.
Use existing pandas/Altair/Streamlit dependencies. Export each table separately
outside the repo with hashes/settings/units. Streamlit stores the completed result;
changing period/window/settings does not rescan. Normalize mixed period labels
for Arrow rendering without altering source values.

28. **Close F1.3 with explicit limitations.** Preserve 144 previous tests and add
43 offline tests, including AppTest. Validate real exports, hashes, HTTP startup
and actual data in AppTest. Windows is the executed platform; F1.3 manual browser
review and Linux/macOS execution are not claimed. Eligibility stays Unverified.
No F1.4, new matches, full Body Pose, remote changes or repository publication.

## F1.4 — Body Pose Quality

29. **Reuse the accepted F1.3 baseline.** The equivalent independent commit
`445b8c3613821046bd534848a70d2a922cbbad5d` already exists. The 187 baseline tests,
compileall, pip check, uv lock check and diff check passed. Do not duplicate the
commit, rewrite history or invoke publication scripts. The F1.4 attachment now
authorizes exactly one full Body Pose match after the sample gate; historical
scope restrictions above describe their respective phases.

30. **Resolve provenance before transfer.** Discover the match ZIP from the
official manifest, verify the pinned Git blob, resolve an immutable Hugging Face
commit, and require matching LFS size/SHA-256. Display size, require explicit
confirmation and an authorized match parameter, check disk space, stream to a
same-filesystem temporary file, validate size/hash/CRC and publish without
replacement. Existing originals are verified and reused. No full JSON extraction.

31. **Accept only the observed bounded ZIP companion.** The official ZIP includes
the expected JSONL and a small `__MACOSX/._<member>` AppleDouble entry. An initial
strict single-member validation correctly withheld publication. Permit only this
exact optional companion, capped at 64 KiB and CRC-checked; still reject other or
duplicate entries, ambiguous members and excessive directory/decompressed sizes.
This explicit compatibility decision does not weaken the content hash check.

32. **Separate counting from interpretation.** Raw joint dictionary entries match
the official sample counting definition (309 frames / 143637 entries). Report
player observations, detected exposure, complete missing joint containers, missing
joint keys and invalid coordinates separately. Provider error estimates are not
measured truth; error scenarios are configurable descriptions, never validity rules.
Z is relative to the centroid and cannot establish height above the pitch.

33. **Use bounded distributions with stated precision.** Retain fixed logarithmic
histograms and exact counts, means, extrema and configured threshold counts.
Quantiles are bucket midpoint approximations with exported interval bounds.
Aggregate sufficient statistics after streaming instead of retaining every joint.
Anatomical segment changes are review candidates; left/right correctness remains
not evaluated without an independent reference. No reconstruction or correction.

34. **Prove temporal coincidence beyond a nominal grid.** Use `2P = 5T`, then
check match, period, clocks and player identity. Export nominal and clock-verified
matches, presence asymmetries, detection flags and XY differences separately.
Do not round frame identifiers, compare across periods or introduce interpolation.
Use half-open phase intervals and separate event/source denominators. OBE spatial
coordinates remain excluded; delivered EPV/pressure fields remain unchanged.

35. **Keep the sample phase discrepancy visible.** Counts and integrity pass,
but the manifest's phase 406 label disagrees with the pinned phase CSV: all sample
frames fall in phase 397. Record SCI-008 and both references; neither edit originals
nor silently relabel the sample. This contextual warning does not block the
integrity/count gate. SCI-001 through SCI-007 remain open and historical reports
are preserved.

36. **Separate calculation from interaction.** Explicit analysis creates external
hash/configuration/version identified bundles. Filters and the 29-node aggregate
schematic use saved aggregates, without scanning the original again. The schematic
uses arbitrary drawing coordinates and cannot represent a real player's pose,
orientation or gaze. Reuse existing dependencies and expose progress/cancellation.

37. **Report measured behavior and limits.** Measure wall time, process peak memory
and export bytes on the executed platform. Preserve logs of two interrupted full
analysis attempts; a detached process retry reuses the verified ZIP. Their unknown
termination cause is not claimed as a data defect. Offline tests block network;
real-data checks are separate. Eligibility remains Unverified, no F2 is started,
and no scientific sufficiency, causal effect or tactical metric is asserted.

38. **Reuse the accepted baseline.** Commit `6605e82` already contains F1.4 and
UX-001, with 257 offline tests (the 242 F1.4 tests plus 15 shared-selection cases).
F2.1 does not duplicate that commit or rewrite history. SCI-009..012 and
TECH-001..002 record accepted evidence without reprocessing pose.

39. **Index original binary offsets.** Standard-library SQLite stores bounded
descriptors, match/period/frame and clocks. Hash/version/configuration identity,
completion receipt and atomic replacement allow persistent reuse and recovery.
Source JSONL stays read-only. Decoded payloads use a 512-record LRU; sequences
are bounded to 6,001 records. No new dependency or Body Pose random-access layer.

40. **Render original states in SVG.** Metadata supplies pitch dimensions; y is
negated only on screen, optional rotation is explicit. Missing observations are
not carried forward, out-of-pitch points expand the view, detection has shapes
as well as colours, and trails break on discontinuities. Streamlit's native
image element displays SVG; the initial HTML approach was invisible in browser.

41. **Make replay scheduling explicit.** Nonblocking fragments target five
updates per second and select existing records using elapsed time and nominal
10 Hz. Record skips and measured server rate are visible. Browser DOM observations
are measured separately; neither CPU SVG timing nor source frequency proves
10 FPS. Context preserves period identity, ambiguities and endpoint conflicts;
interior event candidates are not certified active intervals.

42. **Execute one view and retain compatible state.** Conditional segmented
navigation replaces the stacked page. Native tabs' default eager execution is
unsuitable; page navigation would introduce a different routing model. Existing
quality engines are unchanged. Persistent widget values are separate from
widget lifetime; reports and replay objects are match-scoped. Tests formerly
asserting simultaneous views now visit each view and retain the same assertions.

43. **Keep evidence and exports external.** SVG, frame CSV, original sequence JSON,
source/configuration metadata, index and measurements stay in the configured
cache. No new data downloads, Body Pose processing, tactical metrics, publication
or F2.2 functionality are part of F2.1. Multiplatform/remote CI remain unexecuted.
# F2.2 decisions — 2026-11-29

- F2.1 was consolidated in local commit `f611f5c` after its 285-test baseline.
  F2.2 does not rewrite historical analysis results or publish Git history.
- Benchmark the local sample before choosing lossless 25-frame zlib blocks in
  SQLite. Raw numeric lexemes and null/missing fields survive. ZIP offsets are
  never treated as random access. See [cache contract](pose-replay-cache.md).
- Use a portable one-shot Python subprocess with external heartbeat/log/cancel
  files and an OS-released SQLite writer lock. Recovery restarts safely; it does
  not claim resumable compressed offsets or a diagnosed F1.4 interruption cause.
- Require exact period/frame/clock/player correspondence for XY comparisons.
  Keep pose XY independent and continue pose display if XY becomes unavailable.
- Reuse the documented 29 joints/28 edges and verify absolute joint XY on the
  entire sample before plotting. Z and provider errors retain their limitations.
- Add Plotly for local interactive 3D and browser PNG export; native Streamlit
  remains the UI. Add `ty` only to development dependencies. Regenerate portable
  uv lock and hashed pip exports; no mandatory CDN or proprietary dependency.
- Export bounded explicit selections. Decimal serializes original joint numbers;
  complete selected-frame JSONL preserves raw bytes. Static XZ SVG is labelled
  separately from arbitrary interactive 3D camera views.
- F2.2 addendum (2026-11-30): receive external match-scoped episode selections in
  both explorers with a mandatory frame domain. Use rational interval boundaries,
  original period clocks and existing bounded indexes. Keep exact synchronization
  independent of interval conversion; preserve provenance in exports. No F2.3
  catalogue, tactical filters or analytical engine changes are introduced.
- Follow-up explicitly authorized on 2026-11-30: add a visible official-moment
  picker in both explorers, defaulting to five-second margins, and make the
  individual skeleton the visible default. This supersedes deferral of that
  picker alone. No importance ranking or tactical detection is inferred. Keep
  zero-duration events as points with padded windows. See
  [UX correction validation](../results-F2.2-UX.md).

# F2.3 decisions — 2026-11-30

- Consolidate accepted F2.2 locally as `bc868d6` after 341 baseline tests. Do not
  push, alter remotes or revise historical results.
- Use one catalogue record per official phase source row. Keep paired roles
  together and preserve unknown categories. Duplicate phase identities are
  visible but cannot be sent through an ambiguous shared contract.
- Adapt checksum-verified F1.3/F1.4 tables instead of rescanning originals or
  rerunning quality engines. Keep the F1.2 legacy provenance limitation visible.
  All historical input hashes must be locally verifiable for current reuse.
- Distinguish source declarations, local files, prepared cache manifests and
  evaluated coverage. Keep sample/full report scopes and team/all-player
  denominators separate. Defender all-joint coverage remains unknown because
  historical team aggregates cannot supply it.
- Make quality filters optional, with explicit unknown inclusion. Never silently
  replace an empty quick-filter result or claim a scientific acceptance cutoff.
- Preserve original timeline bins and endpoint warnings. Do not apportion
  aggregate bins, fill gaps, use OBE coordinates or infer tactical importance.
- Reuse the shared selection and bounded indexes. F2.3 opens existing caches
  directly, without builder calls; period/source clipping is descriptor-based.
  Preserve the distinction between rational bounds and exact synchronization.
- Keep external, identity/checksum-bound catalogue caches and descriptive exports.
  Invalidate stale downloads after filter/selection changes. No dependency or
  proprietary service is introduced; SCI-001..012 and TECH-003/004 stay open.

# F3.1 decisions — 2026-11-30

- Consolidate accepted F2.3 as local commit `d90754a76f57db264a342061e0c55a823e802a5d`
  after all 377 baseline tests and environment checks. No push or remote change.
- Establish the methodology document before metric implementation. Distinguish
  mathematical minima from scientific sufficiency, and observed compactness from
  effectiveness. All new geometry uses original XY metres and equal player weights.
- Separate contracts, population selection, observation quality, geometry, temporal
  analysis, summaries, runtime, exports and UI. Reuse F1/F2 contracts without changing
  historical analytical engines or results. No new dependencies are needed.
- Fix the analyzed team for the entire selection and margins. Resolve phase defender
  from official phase possession plus the other metadata team, or explicitly select
  a team without asserting a defending role in every frame.
- Compute four populations independently; retain true/extrapolated/unknown flags.
  Require explicit metadata goalkeeper evidence, preserve incomplete roles/windows
  as unknown, and never assume expected populations of 10/11. Keep inclusive F1.2
  participation endpoints as an explicit inherited assumption.
- Use Andrew monotone-chain hull construction. Point/segment/collinear hulls have
  valid zero planar area; only a nondegenerate polygon has the reported perimeter.
  Retain coincident player identities and all nearest-distance ties.
- Treat detected-only differences as selection sensitivity. Relative differences
  with zero all-valid denominator are not applicable, including 0/0. No confidence
  weighting, pressure surrogate, hypothesis test or performance index is introduced.
- Open only four current sources and the existing XY index. Add an explicit XY-only
  catalog entry for the new workflow; historical catalog Pose fields remain labelled
  as previous context. Do not open Pose files or rebuild indexes in F3.1.
- Bind external interval derivatives to source/implementation hashes and configuration.
  Keep a 6,001-record index bound and 128 MiB derived-JSON operational cap. Reuse
  metrics for display changes, preserve gaps and expose per-bin observation counts.
- Use existing SVG pitch conventions with native `st.image` after browser inspection
  showed the HTML display path omitted the SVG. Keep Plotly from the existing replay/
  catalog stack for point selection; shorten the axis title for narrow viewports.
- Verify geometry independently using supporting-edge enumeration, unshifted shoelace
  and direct moments/distances. Tolerances are numerical (1e-8 absolute, 1e-10 relative),
  not scientific acceptance cutoffs. Windows-only validation does not close TECH-002.

# F3.2 decisions — 2026-11-30

- Consolidate F3.1 as `86d7fbb1ca4397783db1186323fec40082d8211e` after the exact
  412-test baseline and required environment checks. No history rewrite, push,
  remote change or subir_repo.bat execution. F3.2 changes remain reviewable locally.
- Write the operational methodology before engine code. Use the term Defensive
  Breakdown Candidate throughout; do not equate expansion, separation or a threshold
  end with error, pressure, threat or recovery. Keep Unverified eligibility.
- Make every reference retrospective, including user-selected references. This is
  a conservative documented choice: no selected reference may end after the evaluated
  clock. Reference context must already be inside the explicitly selected margins.
- Preserve four F3.1 populations and original metric definitions. Separate temporal
  changes within each population from simultaneous population sensitivity. Recalculate
  only diagnostic common-player subsets from stored coordinates, with explicit
  intersection and per-metric/reference denominators; never reread originals for this.
- Use signed absolute change, relative change only with a nonzero reference, and
  backward original-clock rates. Reject nonfinite derived values. Combine enabled
  criteria within an indicator by AND and indicators by explicit three-valued ANY/ALL.
- Confirm persistence using elapsed original clocks, excluding an unproven terminal
  slot. Never bridge unknown/discontinuous/other-period observations. Minimum-separation
  grouping retains separate confirmed runs and does not count false gaps as persistence.
- Record known threshold ends separately from nominal navigation endpoints and unknown
  ends. Choose a labelled representative peak from the first triggering indicator;
  chart stars track the displayed indicator's own maximum change. Do not sum mixed units.
- Add a versioned common envelope without altering EpisodeSelection or F3.1 historical
  results. Derived phase_id is null; parent official identity stays in the sidecar.
  Candidate Shape views reuse original metrics and only rebuild descriptive summaries.
- Extend the existing native Streamlit/Plotly/SVG stack without dependencies. Detection
  is submitted explicitly through a form; result inspection never triggers detection.
  Keep saved analyses distinguishable by phase, population, reference and indicator count.
- Reuse only verified XY/context inputs and completed derivatives. No Pose reads,
  index rebuilds, historical QC, new downloads or automatic whole-match detection.
  No Body Pose transfer was tested; the action routes only to an already-open explorer.
- Evaluate a predeclared 72-scenario hull matrix and an explicit 16-indicator ANY
  configuration. Use its candidates to exercise navigation; do not select parameters
  by maximizing candidate count or EPV association. Report the 24 unevaluable scenarios
  separately from the 48 evaluated scenarios with no candidates.
- Retain scientific/technical limitations and report Windows-only checks. F3.3,
  Readiness, F3.5 and F4 remain unauthorized and unimplemented.
# F3.3 decisions — 2026-12-01

* Reuse existing F3.2 commit `7dfe294dbd0aa8c7b16fe2b89923ccc7f9a42f2e` after
  464 baseline tests; no duplicate commit, history rewrite or remote operation.
* Write recovery methodology before the engine. Freeze the actual per-indicator
  reference at original candidate onset, including retrospective rolling values.
* Add the Recovery product through the existing common-envelope constructor;
  leave historical contract/engine code hashes unchanged so real F3.2 IDs remain
  compatible. No candidate identities are application business constants.
* Use geometric criteria with independent per-indicator evidence and ANY/ALL;
  retain signed timing, unclipped percentages, missingness and composition warnings.
* Preserve positive observations and independent censoring reasons together.
  A censored negative observation never becomes 'defense never recovered'.
* Require explicit extra-interval confirmation in UI. Calculate only missing
  indexed tail metrics through existing F3.1 code, reuse prepared tails, and cap
  processing at the effective horizon. Real validation uses no extension.
* Retain the established Plotly/pitch renderer, native Streamlit forms and common
  state. No dependencies, cloud requirement, CSS or new scientific model.
* Validate real cases only on match 1925299. Block transfers, Pose/archive reads,
  raw XY reads after input verification, index rebuilding and historical reruns.
  Preserve all older derivative iterations; TECH-005 remains open.

## F3.4 — 2026-12-01

* Consolidated F3.3 locally as `ff7835ebc6d0bee7cb35a1687ee31c99776d02db`
  after its 509 tests and baseline checks. No history rewrite or publication.
* Defined Readiness methodology before implementing metrics. Reviewed the pinned
  official tutorial and `src/features/pose_orientation.py`; preserve its +90°
  labeled shoulder convention as an estimate, not gaze or verified anatomy.
* Kept axial/directional domains distinct and used circular statistics. The
  0.5 s retrospective request uses a reported 0.48 s supported endpoint span at
  25 Hz. No original smoothing, nearest-frame synchronization or automatic sign
  selection by ball/motion was adopted.
* Used only verified local originals and existing indexed/segmented caches,
  validating the sample first. Kept historical analytical engines and common
  contract hashes unchanged. Extended the common product through a new adapter.
* Preserved the phase-251 mapper rejection caused by regressed original Pose
  clocks; validated a bounded consistent Pose interval separately. Unassigned
  empty frames remain unassigned. No correction or period assignment was invented.
* Exposed required joints, detection, source p90, perturbation scenarios and true
  unknown error as different concepts. No quality weight or composite score.
* Used native Streamlit forms, persisted state and existing Plotly/SVG skeletons.
  Real browser inspection led to an available-posture initial player and explicit
  absence message, plus a guard against rendering a null JSON object. This affects
  presentation only and does not drop unavailable observations from analysis.
* Preserved equivalent timestamp spellings during navigation, distinguished a
  transient first threshold crossing from the onset of a confirmed run, and
  instrumented anatomical, temporal, movement, sensitivity and indexed-access time.
* Retained all original and historical data and all derivative iterations.
  TECH-005 remains open; no eviction policy, dependency, remote change or F3.5
  implementation was introduced. The approved F3.5 concepts are backlog only.

## F3.5A — 2026-12-01

* Consolidated F3.4 in the explicitly authorized local commit
  `88a02c5d96161dda8472b1276744c81be7323618`, after 547 tests and environment checks.
  No remotes, publication or historical rewrite.
* Implemented new contract/resolver/projection modules. Historical engine hash
  files remain byte-identical; integration has separate adapter hashes.
* Used manifest-only discovery and explicit identity selection. No automatic
  preference by recovery count, movement result, EPV association or recency.
* Verified exact parent dependencies and original sources before evidence reuse.
  Temporal overlap is partial context; disjoint periods, incompatible populations,
  anchors/configurations and original frame/clock inconsistencies are rejected.
* Used native Streamlit controls and the existing Plotly/SVG visualization stack,
  with only the active view rendered. No new dependency, CSS or cloud service.
* Kept individual Recovery timing distinct from ANY/ALL timing. Visual review
  exposed overlapping categories across candidates; added an explicit fingerprint
  candidate selector and identity-qualified multi-candidate plotting categories.
* Readiness matrix uses existing prior metrics; relative-target summaries apply
  the existing circular method and separate target coverage. Four jointly
  evaluable historical points are not conflated with eleven movement changes.
* Preserved original domains, exact-clock cursor handoffs, SCI-008, phase-251
  rejection, missing/censored rows and full executed configurations on return.
* Instrumented validation and Streamlit processes separately. Manual integration
  reference release does not evict other engine state or delete files. TECH-005
  stays open. No future regional/playback/synchronization interface was added.


## F3.5B — 2026-12-02

* Consolidated F3.5A as local commit `5f6512000e0d422c338727eabbf1a10ac0ee63ae` after 593 offline tests and environment checks. No publication or remote edits.
* Added independent Workbench state, controller, frame resolver, presentation adapters, navigation and exports. Historical analytical hash files are unchanged.
* Preserved integer requested clocks, separate original XY/Pose IDs, exact rational association and source-exclusive/absent/conflicting states. Nominal stepping keeps holes visible.
* Explicitly selected result families validate parent identities together; no default favouring recovery count, EPV or recency. Region affects visibility only.
* Reused native Streamlit, Plotly, existing SVG and 3D renderers. One active perspective, one optional contextual graph, bounded presentation references, no new dependency.
* Kept source controls in the sidebar. Separated rectangular region selection from single-player selection, with numeric/roster alternatives. Single-point box selection was exercised in the browser; ambiguous multi-point navigation is rejected.
* Browser validation exposed a partial-render delta-path failure during playback which API/AppTest did not expose. Playback actions were moved to pre-render callbacks and the panel placed in a stable named container/fragment; browser regression results are recorded in results-F3.5B.md.
* A delayed browser event from the paused slider reset an active 3D clock. A dedicated live slider plus a playback-ownership guard fixes it; the regression has an offline test and real-browser end-of-window checks. Moment/graph/perspective navigation now runs before rendering, with stable availability placeholders.
* Existing dataclass instances can outlive module reloads. Workbench converts selection boundaries to dictionaries and explicitly reopens an outdated presentation wrapper. Live replacement of all historical engine classes is not promised: restart the development session after code changes.
* TECH-005 remains open. Release removes Workbench references, not other engine sessions or historical files. F6 Coaching Stories is OPTIONAL after F5, without implementation or technology choice.

* Final browser regression completed all four perspectives to the authorized end. The initial 100 ms timer overloaded client delta delivery; playback now requests max(500 ms, twice the prior panel-render duration). Report measured updates and skipped slots, never promise nominal source FPS. Deselecting a segmented perspective retains the active view.

## F3.6A — 2026-12-03

* Reused existing equivalent F3.5B commit `d16d2129d370659ad5d15f836d21475d1caa36e3`; no duplicate commit, remote edit or publication. Ran the 634-test baseline once and reused JUnit durations.
* Fixed the measurement protocol before workloads; ran science, profiled science, two sequential API sessions and then browser playback. Standard-library/Windows counters only; no dependency, OS or thermal changes.
* New diagnostic evidence uses new external folders. Source integrity, historical derivatives and protected code are checked before/after. Existing scientific functions and production UI are unchanged.
* Compared exact scientific payloads including missingness and censoring. Kept both catalog receipts separately after a failed comparison exposed TECH-007; no epsilon or hidden scientific-field exclusion.
* Measured normal and profiled costs separately. Reported logical I/O, source clocks, server updates and automation latency without claiming physical-disk throughput, GPU FPS or temperature.
* Used diagnostic-only agent TTL to verify session closure; source caches and allocator capacity are distinct from released projections. Retained TECH-005 and all historical evidence; inventory/retention proposal is dry-run only.
* Classified the 168 actual typing findings as triage, not confirmed runtime bugs. New diagnostics receive focused tests and scoped typing. No historical engines are edited to silence warnings.
* Registered the official slogan, three narratives, one-data/one-engine principle, proposed Eco/Balanced/Performance profiles, F3.6B matrix and F4.1–F4.4 backlog. Coaching Stories stays OPTIONAL F6; no optimization or future scientific work started.
* Final privacy inspection identified machine-local quality provenance (TECH-008). After exact comparison, normalized only `quality_reference.folder` in two new diagnostic copies and marked their manifests diagnostic-only/non-reusable. Historical results remain untouched; the new evidence tree has no personal path findings.
# F3.6B decisions — 2026-12-03

- Keep all 38 protected analytical files unchanged. Add preparation, verification,
  portability and resource adapters; do not create a second numerical engine.
- Explicitly pin the historical catalog by identity and payload checksum. Ambiguity
  is an actionable state, never resolved by filesystem timestamp.
- Rehash derivative dependencies at explicit analysis/load boundaries, including
  same-timestamp edits; reuse parsed parents only after validation. Original-source
  full hashes are verified at opening and audit boundaries, not every cursor action.
- Coalesce one integrated timeline per changed evidence family. Reuse projections
  only while their request and verified artifact identity remain compatible.
- Preserve the approved return-to-match behavior with one inactive return context,
  two retained matches maximum. Clear inactive observation caches; release the oldest
  context on a third match. Explicit release removes all session model aliases.
  The first immediate-drop policy failed seven regression checks and was corrected.
- Two historical test mocks now target the preparation adapter; their behavioral
  assertions remain unchanged. No original test or acceptance criterion was removed.
- Portable Readiness v2 initially duplicated the complete per-frame payload and
  measured 10.206 s in the first worker. Version 2.1 exports small portable provenance
  with the existing scientific tables. Its paired measurement verifies identical
  table/configuration checksums. Preserve the first diagnostic export as evidence.
- Single-task checkpoint location is separate from DATA-relative artifact resolution.
  Cancellation survives reopening; completion rechecks an external cancellation.
- No extra profiler run, numerical precision reduction, scientific parameter search,
  persistent deletion policy, multi-match executor, F4/F6 implementation or publication.

## F4.1 — Protocol and scientific contracts, 2026-12-03

- Consolidated F3.6B locally as c7ef12802b2589f537c96e8c15c586da5234c776 after the
  initial 690-test Regression, source/integrity checks and six-file browser-evidence
  inspection. No remote operation or publication.
- Added a draft DI-F4 protocol, five question/hypothesis records, variable dictionary,
  issue/gap/source/acquisition registries and an explicit approval decision list.
  One primary candidate question; all real hypotheses NOT_EVALUATED. No definitive
  freeze and no retrospective confirmation of explored match1925299.
- Schema 1.0.0 uses a common canonical declaration identity, separate runtime metadata,
  a published structural exchange schema and stdlib semantic validation. No dependency
  added and no generic JSON Schema implementation claimed. Reuse ArtifactReference v2
  for portable hash-verified references; keep existing TaskIdentity/Checkpoint intact.
- Denominators retain units and primary reason partitions; censoring is a separate
  overlapping axis. Statistical intervals, sensitivity, error and coverage are typed
  separately. Incomplete passports cannot invent results or independent N.
- Official local README announcement counts and pinned-tree declarations differ in
  scope. Preserve both, including checksum algorithm/payload versus LFS-pointer
  distinctions. Physical175 provenance and Cup eligibility remain pending.
- Scientific design choices are proposals requiring approval, especially estimands,
  windows/controls/landmarks, practical margins, coverage and independent-cluster
  adequacy. No new scientific model, EPV association or multi-match execution.

## F4.1R — Review and official verification, 2026-12-05

- Preserve user-committed F4.1 (a6a646c), original scientific identity a938d726…
  and all its pinned files. New scientific content is additive0.2.0-draft under
  research/0.2.0-draft and docs/f4.1r; no original protocol overwrite.
- Record the user's dated2026-12-04 approval of D01–D05 and D07–D10; D06 has no
  approval date and remains PENDING_JUSTIFICATION. Method approval is not approval
  of the generated protocol, acquisition, execution or publication.
- Add review schema1.1.0 and a stdlib semantic validator wrapping the unchanged
  original contract. Exact-identity amendment/approval bridges avoid circular hashes.
  Incomplete review passports add source verification and inferential restrictions.
- Verify official documentation/catalog/LFS-pointer metadata only. No sporting payload
  fetched, parsed or scientifically evaluated. Dataset scope, immutable match/revision
  certification and scientifically evaluable N are separate. Physical175 is verified
  as an announcement; the older176 statement remains an explicit discrepancy.
- Retain scientific source pins. Read small LFS pointer metadata to obtain declared
  payload bytes/SHA256, never treat pointer size or Git blob SHA1 as payload verification.
  Existing metadata for1996435/2017461 matches official Git blobs and needs no download.
- Recommend1996435 as the first future additional match because of product overlap,
  with phase/events before XY and Pose; every acquisition remains NOT_AUTHORIZED.
- Correct only the revised dictionary's Recovery percentage/own-indicator-peak wording.
  No engine, historical result, formula, UI, statistical method or scientific worker
  changes. All real hypotheses remain NOT_EVALUATED; stop at F4.1R.

## F4.1R and UX-002 — Administrative closure, 2026-12-05

Explicit user decisions, recorded separately from the immutable scientific draft:

| Decision | Status |
|---|---|
| UX-002 — Visual acceptance | APPROVED |
| D06 — Practical relevance, coverage and inference | PENDING_JUSTIFICATION |
| D11 — Protocol 0.2.0-draft | PENDING_APPROVAL |
| D12 — Protocol freeze | NOT_AUTHORIZED |
| D13 — Dataset acquisition | NOT_AUTHORIZED |
| D14 — Scientific execution | NOT_AUTHORIZED |
| D15 — Provider questions | DRAFT_PREPARATION_AUTHORIZED |

User observations: None. Preserve the nine approvals D01–D05 and D07–D10, their
2026-12-04 provenance and all outstanding conditions. UX acceptance is not scientific
approval. The [administrative record](../research/administrative/2026-12-05-closure.json)
binds these decisions to revised identity
09f880f620eae4dc06f69f5e6049b008bea251f90284b0093266733e9f639de9 without editing it.

F4.1R and UX-002 were consolidated independently as a0f19bb and e12fd6b. The shared
test-profile file was staged with its verified F4.1R bytes for the first commit and
the UX-only addition for the second, preserving worktree bytes and Git history.
Administrative documentation follows separately. No push or remote change.

The nine baseline provider questions retain their exact wording and IDs in an
[unsent register](f4.1r/provider-correspondence.md). Recipient/priority/impact mappings
are administrative routing proposals. Responses, sources and dates remain null;
no contact is authorized. Future evidence requires explicit review of affected
fields and any necessary amendment; no automatic protocol edit, approval or freeze.
No unjustified inference, scientific run, new functionality, download or F4.2 work.

## UX-003 — Navigation references, 2026-12-10

- Prefix existing segmented navigation through `format_func`; raw options, keys,
  callbacks, ordering and shared selection remain unchanged. Keep old English
  labels and phase decorations, including the legacy `3 ·` main label.
- Use F1.C/F1.E for the actual catalog/explorer nested under F1. NAV.4 identifies
  the existing Scientific Evaluation placeholder without claiming F4 functionality.
  SB.1–SB.4 follow actual sidebar containers; the catalog pin stays inside SB.3.
- Keep seven identity-sensitive toggle/lazy-expander labels unchanged; assign
  documentation references rather than new containers or replacement widget keys.
  The inventory lists the exact exception set and all actual control instances.
- Generate the UTF-8 inventory offline from UI source only; statically expand
  control loops and retain source templates for dynamic values. The application
  never reads these exports. Separate source, browser observation and action evidence.
- Reuse local match 1925299 and selected historical results. The disk-reused
  Readiness route exposes an inherited dict/period handoff defect; report it without
  a functional repair, historical rewrite or compensating scientific run.
- Keep this increment independently reviewable against b360eb7. Await explicit
  visual acceptance. D06/D11 remain pending; D12–D14 remain NOT_AUTHORIZED and D15
  remains draft-only. No scientific approval follows from a navigation change.

## FIX-001 — Canonical historical Readiness boundary (2026-12-10)

ManagedReadinessRuntime already deserialized the selection but discarded that
canonical value at both preparation calls. Pass the validated EpisodeSelection
to the existing indexed window and parent preparation. Validate descriptors and
the existing 5000-observation cap before replacing the prior window cache. Keep
all protected scientific files unchanged. At the UI boundary, reject malformed
or incompatible integrated selections explicitly and display preparation errors.

Keep the original UX-003 behavioral fingerprint fixture immutable. A separate
`tests/fixtures/fix001-ui-delta.json` records only the authorized readiness_ui
before/after fingerprint; every other UI behavioral fingerprint remains identical.
Focused handoff tests assert the new behavior and forbid automatic analysis.
The two-record Pose navigation test holds only its UI playback clock steady;
production playback and all original assertions remain unchanged.

The user's two explicit follow-ups authorize visible F3/F3-subview label cleanup.
Keep the original registry options/labels for history and selection identity;
apply the cleanup only in the display map. No F2 or other label cleanup is inferred.
Preserve the user's staged UX-003 changes; deliver FIX-001 as a separate unstaged
increment and await explicit acceptance without committing or publishing.
