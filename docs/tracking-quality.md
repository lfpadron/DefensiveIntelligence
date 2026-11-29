# F1.2 — XY tracking schema, metrics and interpretation

Analyzer version: `1.0.0`. This is a separate standard-library engine, independent
of Streamlit and of the historical generic integrity inspector. It reads JSONL
incrementally and never changes coordinates, fills gaps, smooths signals or edits
original files. It does not determine competition eligibility or tactical quality.

## Input contract and sources

The [pinned SkillCorner README](https://github.com/SkillCorner/opendata/blob/4340d274572876239c154c90bc507a9b3250a656/README.md#-tracking-data-description)
describes XY frames at 10 Hz, match timestamps, player IDs, a detection flag, ball
coordinates and possession. XY units are metres; the origin is pitch centre, x
along the long side, y along the short side. Actual length and width come from
the match JSON. Body Pose/video frame indices are a different stream and are not
used to calibrate this analyzer.

| Field | Accepted representation | Treatment of absence or invalidity |
|---|---|---|
| JSONL record | Object with `player_data` list of objects | Invalid JSON/UTF-8/structure: malformed frame, retained in counts |
| `frame` | Nonnegative integer, excluding bool | Temporal metrics unavailable for that record |
| `period` | Positive integer | Otherwise `unassigned`; context, not malformed JSON |
| `timestamp` | `HH:MM:SS[.fraction]`; minutes/seconds in 0..59 | Unknown time; no kinematic link |
| `player_id` / metadata `id` | Integer or nonempty string up to 64 characters | Invalid IDs counted; unknown IDs remain distinct from metadata players |
| `x`, `y` | Finite numeric values, excluding bool | Missing and invalid states separately counted |
| `is_detected` | Literal true/false | Null/missing and invalid non-bool values are separate states |
| `ball_data` | Object; x/y and optional z | Missing object differs from object with missing coordinates |
| `possession` | Object, optional group/player ID | Absence does not establish invalid possession |
| metadata participation | `playing_time.by_period` with named period and integer start/end frames | No fixed lineup size or inferred interval from jersey/role |

Blank lines are counted separately and break temporal adjacency. `total_frames`
counts nonblank lines; `valid_frames` means accepted structural frame records,
not that all semantic checks passed. Temporal-invalid records can be structurally
valid. On an aggregation limit, the boundary line may be counted but not processed;
all counts are explicitly partial (`complete=false`, `count_exact=false`).

Metadata is limited to 16 MiB at the UI/CLI boundary. Its file fingerprint is
verified against available receipt/catalog expectations, its match ID is checked,
and its source revision must match the tracking reference. Both fingerprints and
the canonical parsed-metadata hash are retained. Legacy provenance remains a
validation reference; no historic download date is invented.

## Temporal metrics

Per period: frame records, unique `(period, frame)` keys, duplicates, adjacent
out-of-order pairs, frame-ID discontinuities, cadence mismatches, first/last
encountered timestamp, minimum/maximum timestamp and their span in seconds.
Out of order means a negative ID step **or** negative timestamp step. A repeated
record is counted as a duplicate, even if its payload differs; payload equivalence
is not tested. Adjacency follows file order and breaks on malformed/blank/unassigned
records. Ordering is still assessed immediately after a duplicate.

Effective frequency is `(unique_frame_ids - 1) / observed_duration_seconds`, only
when every record of that period has usable time. It is an observed rate, not a
claim about camera/video frequency. Single-frame duration has no rate.

Inferred missing grid frames are `max_id - min_id + 1 - unique_ids`. This inference
is available only when all timestamps agree with one frame/time anchor at nominal
frequency within the configured tolerance. Late-arriving frames therefore close
holes rather than leaving inflated missing counts. It concerns only the observed
ID span: no claim about missing starts/ends outside the file. A hole is **not**
confirmed data loss: sampling, intentional omission and source processing may
explain it. Separate periods are never joined. Halftime is not counted as a gap;
the second-period match clock may overlap first-period stoppage time.

## Coverage and observation denominators

- **Unique players:** distinct valid IDs observed anywhere, with unknown IDs listed.
- **Player observations:** every object in `player_data`, including repeated IDs
  and invalid coordinates. These are not unique players or unique frames.
- **Presence:** one occurrence per ID per frame record. Duplicate IDs do not inflate
  presence; duplicate frame records still contribute to both numerator and denominator.
- **Presence fraction:** `frames_present / period_frame_records`. It describes
  presence across the observed period, not completeness during that player's minutes.
- **Interval coverage:** `present_expected_frames / expected_frames` for usable
  temporal records in the player's metadata participation windows. Start/end are
  treated as **inclusive**; this endpoint convention is an explicit assumption.
  Missing metadata windows yield `NOT_EVALUATED`; a declared empty list represents
  no participation and has a zero denominator / `NOT_APPLICABLE` coverage.
- **Team interval coverage:** sum of matched player-frame presences divided by
  sum of expected player-frame slots. Unknown/incomplete team intervals suppress
  the ratio; partial numeric slot counts remain visible. No 11/22-player constant.
  Substitutions and red-card endpoints follow the windows; card flags alone do not
  invent a removal time. Bench players remain in player tables with zero exposure.
- **Detected fraction:** detected observations / all player observations for that
  team/period/bin. Extrapolated uses the same denominator; missing/invalid flags
  can make the two fractions sum to less than one. Coverage and detection differ.
- **Timeline:** bins use `floor(timestamp_seconds / bin_seconds)`, separately by
  period. The first/last bin can be partial; denominators are actual records, not
  a nominal bin size multiplied by 10 or 22. Zero denominators give null ratios.

All fractions are 0..1, not percentages. Counts with a zero value mean the check
was evaluated and found none; unavailable ratios/dimensions are null with context.
Input records remain untouched even when an observation cannot support a metric.

## Coordinates and apparent movement

XY validity needs both axes finite. Missing takes precedence as the primary state,
but an invalid other axis is also reported. Bounds compare `abs(x)` to length/2
and `abs(y)` to width/2; equality is inside. Players and ball have distinct counters.
Ball z is inspected for validity but excluded from XY speed. Out-of-pitch positions
can be legitimate; there is no clamping, normalization or coordinate correction.

Movement requires adjacent file records, same period, frame step exactly 1 and a
positive timestamp step within 0.02 s of `1 / expected_fps` by default. An absent,
invalid or duplicated entity breaks that entity's chain. Duplicated frames, gaps,
invalid timestamps, malformed records and period changes cannot create a bridge.

For compatible samples: displacement `d = hypot(dx, dy)` metres; velocity vector
`v = (dx/dt, dy/dt)` m/s; apparent speed `hypot(vx, vy)`. Apparent acceleration is
`norm(v_current - v_previous) / ((dt_current + dt_previous)/2)` m/s², between
velocity midpoints. It is not the scalar change in speed. Aggregates retain pair
counts, displacement totals/means/maxima, speed means/maxima and acceleration maxima.

Pair classes are detected/detected, extrapolated/extrapolated, mixed, or unknown
detection state. Acceleration is evaluated only when consecutive velocity intervals
share a class. Class changes are counted as not evaluated; no detected triple is
mixed with extrapolated triples. Mixed-class acceleration is kept separately.
No smoothing is applied, so derivatives are sensitive to coordinate quantization,
identity switches and source estimation. Thresholds are configurable review screens,
not validated physiological limits: defaults are player speed 12 m/s, acceleration
10 m/s², ball speed 40 m/s, acceleration 80 m/s². Extreme values remain candidates,
never confirmed errors. Nonrepresentable arithmetic is reported; overflowing sums
become null while finite means/maxima remain exportable.

Ball continuity is represented by valid/missing coordinate frames and compatible
ball pairs, with the same no-bridge rules. Possession team consistency is evaluated
only for mapped metadata players and recognized `home team` / `away team` groups.
A non-null unknown group is not coerced to a team. A null player ID may legitimately
describe a loose ball; its absence alone is informational.

## Status and independent impact

Existing states are retained: PASS, WARNING, FAIL, NOT_EVALUATED, NOT_APPLICABLE.
They belong to checks, not to judgments about a team/player. Impact categories:

| Impact | Meaning |
|---|---|
| INFORMATIONAL | Availability/context that need not invalidate an observation |
| CONTEXTUAL | Requires game/source context before interpretation |
| ANALYTICAL | Can bias a downstream estimate |
| CRITICAL | Prevents interpreting affected records or arithmetic reliably |
| INTEGRITY | Evidence about file identity or preservation |

Every rule below retains its count, denominator definition, numeric denominator
where meaningful and at most five examples. A positive count uses the listed
status/impact; otherwise the check is PASS when evaluated, NOT_APPLICABLE for a
zero eligible denominator, or NOT_EVALUATED when unavailable. `resource_limit`
and numerical-limit events do not have a meaningful scalar rate denominator.

| Rule | Positive status / impact | Rationale and limit |
|---|---|---|
| malformed_frame | FAIL / CRITICAL | JSON/structure unusable; unrelated well-formed frames still inspected |
| unassigned_period | WARNING / CONTEXTUAL | Transition/context frame; not automatically malformed or missing play |
| invalid_time | WARNING / ANALYTICAL | Assigned-period timing unavailable; no temporal interpolation |
| duplicate_frame | WARNING / ANALYTICAL | Repeated period/ID; not proof of identical payload |
| out_of_order | WARNING / ANALYTICAL | Adjacent ID or time regresses; no sorting/correction |
| discontinuity | WARNING / CONTEXTUAL | Forward ID step >1; not automatically a data-loss event |
| cadence_mismatch | WARNING / ANALYTICAL | Positive ID step and time disagree with configured nominal rate |
| unknown_player | WARNING / ANALYTICAL | ID absent from metadata; original observation retained |
| invalid_player_id | WARNING / ANALYTICAL | Cannot assign a reliable individual identity |
| duplicate_player | WARNING / ANALYTICAL | Repeated ID inside a frame; presence counted once, objects all counted |
| detection_missing | WARNING / CONTEXTUAL | Missing/null flag is not extrapolation |
| detection_invalid | WARNING / ANALYTICAL | Non-bool flag cannot establish detection class |
| xy_missing | WARNING / CONTEXTUAL | At least one coordinate absent; may represent unavailable broadcast coverage |
| xy_invalid | WARNING / CRITICAL | Wrong type/non-finite coordinate; no distance from that sample |
| ball_z_invalid | WARNING / ANALYTICAL | Invalid provided z; XY validity is evaluated independently |
| outside_pitch | WARNING / CONTEXTUAL | Finite point beyond actual pitch bounds; may be legitimate |
| speed_review | WARNING / ANALYTICAL | Apparent speed exceeds configurable screening threshold |
| acceleration_review | WARNING / ANALYTICAL | Apparent acceleration exceeds configurable screening threshold |
| kinematics_nonfinite | WARNING / CRITICAL | Arithmetic/aggregate not representable; no fabricated finite value |
| ball_missing | WARNING / CONTEXTUAL | Missing/non-object ball_data; differs from missing coordinates |
| possession_group_missing | WARNING / CONTEXTUAL | Team possession unavailable; does not imply invalid frame |
| possession_group_unknown | WARNING / CONTEXTUAL | Non-null group cannot be mapped to home/away metadata |
| possession_player_missing | WARNING / INFORMATIONAL | Player attribution unavailable; loose-ball possession can be valid |
| possession_player_unknown | WARNING / ANALYTICAL | Provided ID cannot be mapped to metadata |
| possession_team_mismatch | WARNING / ANALYTICAL | Mapped player's team differs from recognized group; candidate inconsistency |
| resource_limit | NOT_EVALUATED / CRITICAL | Configured bound reached; stream result partial, exactness withheld |
| original_unchanged | PASS/FAIL/NOT_EVALUATED / INTEGRITY | Stream SHA vs post-scan SHA and size/mtime; incomplete scan cannot establish equality |
| expected_content | PASS/FAIL/NOT_EVALUATED / INTEGRITY | Available LFS size/SHA expectation; absence is not corruption |
| pitch_dimensions | PASS/NOT_EVALUATED / CONTEXTUAL | Finite positive actual dimensions needed for bounds |
| participation_intervals | PASS/NOT_EVALUATED / CONTEXTUAL | Metadata availability, not independent validation of lineup accuracy |

Summary FAIL takes priority for malformed records or failed integrity. A stopped
or empty analysis is NOT_EVALUATED. Otherwise any warning yields WARNING. Summary
PASS only describes available completed checks; always inspect NOT_EVALUATED rows.
The historical generic inspector retains its own existing aggregation semantics.

## Download, storage and resource boundaries

The [Git LFS specification](https://github.com/git-lfs/git-lfs/blob/main/docs/spec.md)
defines the content OID and size in a pointer smaller than 1024 bytes. The downloader
supports canonical v1 SHA-256 pointers and fails closed for unsupported extensions.
It resolves the raw pointer at a pinned commit and verifies its Git blob SHA-1
against the catalog. That pointer blob hash is **never** used as the content hash.
The media URL uses the same commit. Response reads are capped at 1 MiB, including
an overflow sentinel byte; both transfer and disk reread verify LFS content size/SHA.

Before transferring, free disk must exceed expected size plus max(16 MiB, 5%). This
is a storage reserve, not a performance target. A temporary file is created in the
destination directory, flushed/fsynced and verified before publication. Windows
uses rename without replacement; POSIX uses atomic link creation without replacement,
then caller-owned temporary cleanup. See [Python filesystem operations](https://docs.python.org/3/library/os.html#os.rename).
A live filesystem probe tests promotion and EEXIST refusal. Unsupported operations
fail before downloading; there is no unsafe copy/replace fallback. Atomic namespace
publication is not a guarantee of power-loss durability or protection from hostile
directory replacement. Local Windows was tested; POSIX/exotic/network filesystems
were not executed in this session.

Caught interruption, HTTP, size/hash, space and publication errors preserve originals
and record a failure event where filesystem permissions permit. A hard process kill
may leave a uniquely named `.part`; it is never treated as a complete original and
is not silently deleted by a different run. No resumable transfer is implemented.
An existing mismatched original is preserved and requires manual review. Pointer
resolution failures occur before a transfer receipt is opened and surface as errors.

Default hard bounds: 1 MiB per JSONL line, 1,000,000 unique period/frame keys,
256 observed player IDs and 256 objects per frame, 16 periods, 30,000 period/time
bins, five examples per rule. Metadata players are also bounded at 256. Aggregations
are capped; no list of every observation or full tracking copy is retained. Tables
are bounded by these configurable limits and metadata team/player counts. Reaching
a bound stops with partial results rather than silently dropping later data.

Elapsed durations use `perf_counter`. Peak memory uses Windows
`GetProcessMemoryInfo.PeakWorkingSetSize` or POSIX `getrusage(RUSAGE_SELF).ru_maxrss`
(bytes converted for platform units). It is a **process-lifetime OS high-water mark
sampled at the stated stage**, not current memory, Python-only allocations or a
phase delta. Fresh CLI processes isolate a run; Streamlit measurements include
previous imports/actions. `execution-metrics.json` samples again after export.

The five requested exports contain source revision, hashes, configuration, units
and denominator definitions. CSV nested fields are JSON-encoded; UTF-8 BOM supports
common spreadsheet tools. Summary JSON includes all aggregate tables. Each run has
its own directory below a content/metadata/version/config identity; a manifest is
written only after all five exports succeed. Interrupted exports are not complete
sets. Original files are read-only; no full tracking is duplicated into a derived
format. Raw and derived files, caches and provenance all remain outside Git.
