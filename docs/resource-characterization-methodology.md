# F3.6A resource characterization protocol

Protocol fixed before measurements on 2026-12-03 (America/Mexico_City).
This is a diagnostic increment. No optimization, scientific change, eviction,
system tuning, new dependency or new dataset is authorized.

## Environment and privacy

Observed host: AMD Ryzen 7 5700U, 8 physical cores / 16 logical processors,
14,870,306,816 bytes physical RAM, Windows 11 Home Single Language 64-bit,
version 10.0.26300. Reported maximum clock 1801 MHz is OS metadata, not an
observed operating frequency. Python and installed distribution versions are
recorded with each run. Initial inventory: two unrelated Python processes and
two Codex processes; no Streamlit listener on ports 8501–8510. Do not stop them.
No serial numbers, account names, full command lines or unrelated process
inventories are collected. Paths in published diagnostics are relative to
PROJECT or DATA; raw profiler paths are normalized before persistence.
Temperature, fan speed, power and throttling are **not evaluated**: no reliable
sensor is available through the approved instrumentation. Fan noise alone does
not establish overheating, CPU saturation or a memory leak.

## Sequence and budgets

1. Verify/reuse the existing F3.5B commit, then run the existing 634-test offline
   suite **once**, with JUnit per-test durations; no browser/scientific run in
   parallel. Compile, dependency/lock, scoped typing and full-src typing follow.
2. Hash the six originals, seven reference analyses and protected analytical
   source files once before the scenarios, and once after all scenarios.
3. Inventory cache metadata without parsing complete original datasets.
4. Run one bounded normal scientific/presentation workload, then one equivalent
   workload under cProfile/tracemalloc to estimate instrumentation overhead.
   Warm reuse uses three calls over already prepared results/observations.
5. Run a temporary localhost Streamlit server. One session performs three
   navigation rounds; a second session follows sequentially. Each round visits
   all four perspectives, region/player/graphs, brief playback, catalog return
   and existing explicit reference release. Three rounds are the initial limit;
   expand only when stable and necessary (maximum six). Close sessions and server.
6. Browser characterization follows server-only requests, never concurrently
   with a full suite or scientific profiling. Use original bounded phase-4
   clocks, normal speed and 4×, four perspectives, at most two seconds of wall
   playback per sample unless a complete short interval is necessary.
7. Run only new diagnostic tests after adding scripts. Do not repeat the entire
   regression suite for further statistics. Check source/data integrity last.

All calculations use the explicitly selected historical phase-4 configuration
from the F3.5B validation manifest, match 1925299. Recomputed evidence is written
under a new resource-characterization run, never into historical result folders.
Only existing indexes/segmented caches are opened. Network transfers, index
builders and full quality pipelines are blocked in diagnostic workers.

One workload worker at a time; no process pool and no use of all CPUs by default.
Temporary children identify their actual Python PID (Windows venv launchers can
add a parent). The supervisor records start/end/exit reason and cleans up its
own process tree on cancellation. It never selects user processes by name to
terminate them. Each scientific worker has an initial 180-second wall limit;
stop if measured working set exceeds 1.5 GiB, materially above the historical
~1.25 GiB Streamlit peak. These are **diagnostic stop conditions**, not a product
RAM policy. Do not expand them automatically; report and seek authorization if
more resources are required. Streamlit navigation is bounded by explicit actions
and per-request timeout. Retain failed/partial evidence, never erase originals.

## Measurement definitions

Use perf_counter for elapsed seconds; process_time for in-worker CPU seconds;
Windows GetProcessTimes for target-process user+kernel CPU seconds; PSAPI working
set for resident bytes and lifetime peak. CPU % = 100 × delta CPU / elapsed;
100% equals one logical core. Also report host-normalized % divided by the
observed logical CPU count. Neither measure is GPU load or thermal state.

Sample target resources at 250 ms. Report endpoint and sampled maxima separately
from lifetime peak. Windows I/O transfer counters are logical process read/write
bytes and operations; they are **not physical disk throughput** and include
cache effects. Thread count is an OS process snapshot; Python thread count and
Python allocations are separate. Unsupported metrics are null with a reason,
never zero. On other platforms use available standard-library/procfs mechanisms
or report unavailable. No monitoring package installation.

tracemalloc reports traced current/peak allocations and snapshot differences,
not total native/NumPy/Plotly/OS allocations. cProfile reports Python call costs,
including cumulative/inclusive overlap. Keep raw wall/CPU measurements separate
from profiled measurements; overhead ratios are paired descriptive observations,
not a statistically powered estimate. Monitoring overhead is measured using a
short fixed arithmetic task with and without sampling; no stress workload.

Separate source verification, indexed retrieval, deserialization, scientific
calculation, serialization, output write/export, figure construction and reuse.
Instrument by wrappers/context managers in diagnostic scripts only; preserve
scientific arguments/returns. Compare deterministic scientific content after
excluding documented volatile performance/provenance wrappers, and report any
excluded keys. No numerical tolerance may hide a change to decisions or values.

## Cache and inference limits

Cold = fresh application process/runtime/reference cache. Filesystem/OS caches
are **not flushed or controlled**. Warm = repeat in the same process/window.
Disk reuse, memory reuse and fresh computation are separate labels. Integrity
hashing is sequential I/O, not reparsing/reanalyzing the complete source.

Server timings, HTTP round trips, response bytes and browser DOM-observed clocks
are separate. Transport and browser painting cannot be perfectly isolated with
the current tools; residual differences are not a pure rendering measurement.
Never label server update rate as GPU FPS. Browser/Codex process overhead may be
unattributable; report that limitation rather than attributing an entire shared
process to a tab.

Memory growth after first use, cache retention, allocator capacity, traced live
objects and reproducible monotonic growth are different findings. Three rounds
and two sequential sessions cannot prove long-run stability or a leak. No batch
throughput or multi-match resource claim is extrapolated without explicit
assumptions. F4 hypotheses, quality degradation experiments and F3.6B changes
remain proposals only.

## Executed adjustments and limits

The first normal worker stopped at an exact-comparison assertion: Shape's
`catalog_context` receipt now points to a newer compatible F2.3 catalog. Inspection
confirmed that the runtime chooses the newest compatible catalog by mtime and
that its receipt is not a geometric input. Both receipt hashes/identities are kept
in the report. The scientific comparison excludes only top-level `performance`
and `catalog_context`; it includes identities, sources, parameters, all nested
values, absence, populations, decisions and censoring. No numeric tolerance is
used. The failed attempt is retained, then one complete normal and one complete
profiled scenario were run. This is TECH-007, not an altered historical result.

The diagnostic process sampler uses a separate supervisor. Stage snapshots add
measurable overhead to very short calls: ~10 ms reuse figures are not pure
function latency. Aggregate hot-call wrappers use only perf_counter/process_time.
Three 2,000,000-iteration arithmetic pairs measured startup plus one 250 ms
sampler tick (each task was ~0.2 s); ratios ranged 0.997–1.155. This short noisy
probe does not bound steady-state monitoring overhead. The complete profiler pair
includes exact comparisons and exports; wall-limited presentation loops perform
different numbers of updates. Compare equivalent scientific stages as well as
the descriptive total, never claim a controlled application-wide 5× slowdown.

Source integrity hashing performed by existing runtime initialization is part of
the measured application cost and can reread original bytes. This is distinct
from archive parsing, full tracking/Pose scans or index reconstruction. The
audit's own six-original/seven-result checks run only before and after scenarios.

A temporary inspection server established the real protocol, then closed. The
measured server used CLI-only `agentSessionTTL=10`, `agentMaxSessions=2`, disabled
usage statistics and disabled file watching. The API has no close endpoint;
expiry was verified with `unknown_session`, before opening the next session.
The production configuration is unchanged. Three rounds per session were enough;
no six-round expansion or broad raw-engine navigation was performed. The later
browser was a third session after both API sessions expired.

The diagnostic wrapper records full-script runs, including internal rerun chains;
not every fragment-only update passes its finalizer. HTTP latency includes server
execution, protocol serialization, local transport and client decoding. It cannot
be subtracted from unmatched script samples to infer pure transport/paint time.
Browser measurements requested a 1.1 s hold after visible Playing, then waited for
visible Paused. Total automation duration was 2.934–3.992 s including acknowledgements;
actual original-clock progress and update counts are recorded separately. This
exceeds the nominal two-second wall sample budget because of control/DOM latency,
not a longer source interval search. One unsettled preliminary sample and a stale
dropdown action were excluded after inspecting state. No console errors/warnings.

The normal worker's Workbench borrows the already-open Shape/Pose sources. Its
window preparation is warm-source access, not a fresh process benchmark. The
Streamlit initial sessions separately measure fresh per-session preparation.
OS file cache, browser paint, GPU/physical-disk activity, thermal state and
cross-platform deployment were not measured. Inclusive cProfile costs must not
be added together. Storage final inventory is a point-in-time snapshot before
writing the inventory itself.

## Reproduction

Install the existing locked development environment, then run scripts with that
environment's Python from any working directory. Paths below are placeholders,
not source constants or a request to fetch data:

```text
python scripts/resource_audit.py before VALIDATION_JSON F35B_AUDIT_JSON NEW_EXTERNAL_RUN
python scripts/characterize_resources.py VALIDATION_JSON NEW_EXTERNAL_RUN/normal
python scripts/characterize_resources.py VALIDATION_JSON NEW_EXTERNAL_RUN/profiled --profile
python scripts/resource_server.py VALIDATION_JSON NEW_EXTERNAL_RUN/server --port 8507
python scripts/resource_agent.py http://127.0.0.1:8507 VALIDATION_JSON NEW_EXTERNAL_RUN/server
python scripts/resource_audit.py inventory VALIDATION_JSON F35B_AUDIT_JSON NEW_EXTERNAL_RUN/inventory
python scripts/resource_audit.py after VALIDATION_JSON F35B_AUDIT_JSON NEW_EXTERNAL_RUN
```

Use absolute script paths when outside the checkout. Supply only an explicitly
authorized historical validation manifest. Workers refuse existing output folders.
`stop-request.json` inside the newly created server folder requests owned teardown;
Ctrl+C also tears down owned children. The server has a 20-minute safety deadline,
1.5 GiB working-set stop, and each HTTP call has a 60-second timeout. Scientific
workers retain the 180-second limit. Do not rerun the initial full suite simply
to reproduce report aggregation: use its preserved JUnit and test inventory.
Diagnostic scripts and reports are optional; normal app startup is unchanged.

Final privacy inspection found inherited `quality_reference.folder` absolute
paths in the two newly computed Readiness copies. After equality measurements,
the diagnostic exporter normalizes that field and updates **only those new
copies'** receipts, setting `complete=false, diagnostic_only=true` to prevent
analytical cache reuse. Pre-redaction checksums and the redacted field name are
retained; all original/historical files are untouched. Equality results refer to
the pre-redaction in-memory payloads. This export-only treatment is TECH-008;
it does not silently add scientific exclusions to the comparison. A focused test
checks unchanged numeric/null values, correct checksum, cache rejection flags
and refusal to operate on the DATA root. New report paths are privacy-audited.
