# Body Pose replay cache, version 1

The source GZIP or ZIP is never extracted or rewritten. An explicit preparation
streams it once into external SQLite compressed blocks. A block contains up to
25 original JSONL lines or 4 MiB, whichever bound is reached first. Zlib level 6
preserves every original byte, including nulls, missing fields and numeric lexemes.
Offsets describe the **decompressed cached block**, not the compressed source ZIP.

`derived/pose-replay/<identity>/frames.sqlite` contains:

- `blocks`: compressed bytes, uncompressed length and SHA-256.
- `records`: original ordinal, block/offset/length, line SHA-256, period, original
  25 Hz frame, original clock in microseconds, player IDs and observation counts.
- `metadata`: exact complete counts, source identity, CRC and completion status.

The identity hashes format version, match, source SHA-256/size, immutable revision,
manifest revision and all cache configuration. `manifest.json` is published last;
it includes the SQLite checksum. Opening explicitly verifies source and database
hashes, embedded metadata, row count and SQLite integrity. Ordinary navigation
checks file size/mtime/ctime and hashes only the selected block/line. Source edits
require an explicit reopen. A stat check does not certify adversarial undetectable
filesystem changes; explicit reopen performs full verification.

Queries use indexes on period/frame and period/clock. Player queries first bound
the interval, then filter its small ID arrays. They never scan the compressed
source or load all joints. Limits: 1,501 selected frames, 8 GiB uncompressed input,
one million source records, 4 MiB per line/block and 256 players per frame. A query
over the sequence limit fails and asks for a narrower selection; it never silently
returns a preview. The read LRU holds at most eight decompressed blocks (32 MiB
worst case) and the engine at most 32 parsed frames. Actual measured memory is in
the F2.2 results; Python object overhead is additional to raw byte bounds.

## Comparison before selection

The official 309-frame sample was measured before choosing the format. Independent
frame blocks used 2,543,616 bytes and median 0.654 ms retrieval; 25-frame blocks
used 2,076,672 bytes and 2.872 ms. Both preserved raw bytes. The prototype included
geometry analysis and tracemalloc: build times ~3.65 s are **not production build
times**. Python traced peaks were 1.87/3.59 MB respectively. The 25-frame choice
saved 18.4% and enables a small reusable one-second block cache. SQLite provides
portable atomic publication and indexed descriptors without another runtime
dependency. Columnar conversion was not benchmarked: preserving heterogeneous
missing/null fields and raw number precision would require an additional schema
and a lossless source-payload companion. No performance claim is made for it.

## Jobs, cancellation and recovery

Preparation can run as a one-shot `sys.executable -m defensive_intelligence.pose_worker`
subprocess. It uses `CREATE_NO_WINDOW` on Windows and `start_new_session` on POSIX;
no WMI, service or cloud dependency. Inputs are passed in a local request JSON,
never shell-interpolated. It does not call network loaders. Progress, heartbeat,
PID, log and cancellation marker live under external `derived/pose-replay-jobs`.

An SQLite OS write lock serializes builders and is automatically released after
process death. The output is a unique `.part` until completion. CRC, source hash,
count references where supplied, disk reserves and cancellation are checked.
The source must still have the same hash before publication. Failed or cancelled
owned temporary files are removed, and no complete manifest is written.

Recovery **restarts the incremental traversal**; it does not resume a partial ZIP
offset. After a hard process termination, an orphan `.part` may remain and is
ignored, never opened as complete. Remove only such derived orphan files after
confirming no active job. A stale heartbeat is labelled uncertain, not proof that
the process died. Retry is safe because the OS lock rejects an active second
writer. Existing originals and historical F1 reports are never cleanup targets.

Initial disk reserve is max(64 MiB, three times compressed source size), checked
again during construction. This is a conservative practical reserve, not a
guarantee for arbitrary compression ratios. Exhaustion fails safely. Cache hashes
on explicit open incur a sequential **derived database** read; frame/player/camera
navigation never performs it. Interrupted build counts are progress, not certified
complete counts.
