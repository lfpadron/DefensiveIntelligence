# Indexed XY access — format 1

`replay_index.py` is independent of Streamlit and graphics. Original JSONL files
are opened in binary **read-only** mode. SQLite contains offsets and descriptors,
never player payloads. All positions are obtained by seeking and reading the
corresponding original line, then checking its SHA-256.

The external location is `derived/replay-index/<identity>/offsets.sqlite`, under
the configured cache root. Identity hashes a canonical JSON object containing
index format version, match ID, source SHA-256, source size and limits. Limits
default to 1 MiB per line, one million source records, 6,001 records per query.
Changing limits or source hash produces a different index.

`records` stores original nonblank ordinal, binary offset/length, line SHA-256,
period, frame, original timestamp, integer microsecond clock, validity,
player-observation count and ball-XY availability. Invalid lines remain explicit
invalid descriptors. Blank lines are counted separately. Negative/unusable frame
IDs become null in descriptors; raw records are unchanged. Unknown periods use
`unassigned`; they never acquire a contextual association from clock alone.

Indexes on `(period, frame)`, `(period, clock_us)` and `(period, ordinal)` support
exact-frame, half-open frame/time intervals and phase queries. Every result is
ordered by original ordinal, not sorted by clock or renumbered. The selected
index establishes match identity. Duplicate period/frame identities return an
error for a single-frame request; explicit ordinals retain both observations.
An excessive sequence raises an error; it never silently returns a preview.

Preparation verifies the source SHA-256, then tries the existing manifest and
database checksum, internal completion metadata, count and SQLite `quick_check`.
A build streams and hashes the source again, checks file stamps before/after,
commits SQLite to a unique temporary file, flushes it, atomically replaces the
derived database and writes the completion manifest last. Windows needs a writable
handle for flushing the **temporary derived database**, not the original.

Failure/cancellation removes the current process's temporary file. A hard kill
can leave an orphan `.part`; it is never trusted or opened as a completed index.
A missing, corrupt, incompatible or half-published index is rebuilt on the next
explicit preparation. Original files are never a write destination. Runtime
reads check source stamps and per-line hashes; changed inputs require reopening.
Warm frame navigation uses neither full hashing nor a full scan. Matching report
checksums are validated once during preparation, not on every rendered frame.

Alternatives considered: rescanning JSONL has linear navigation cost; loading the
whole match wastes memory; parsed Parquet/Arrow duplicates source payloads and
adds conversion/schema work; an in-memory offsets list loses reuse across runs.
The standard-library SQLite index is portable and supports explicit integrity
and bounded queries without new dependencies. There is no Body Pose ZIP index.
