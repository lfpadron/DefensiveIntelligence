# Defensive Recovery — operational methodology (F3.3)

Version 1.0.0, established 2026-12-01 before engine implementation. Eligibility
remains **Unverified**. A Defensive Recovery Candidate is an observed return of
selected scalar geometry to a frozen reference range. It is neither tactical
success nor reduced danger. A breakdown threshold ending is a separate event.
Alternative Reorganization remains future research. No universal thresholds,
weighted scores, orientation, pressure model or causal claims are introduced.

## Population, references and authorization

Consume an explicitly executed compatible F3.2 result, its original candidates,
configuration and checksum-verified F3.1 parent. Keep match, period, fixed team
and original population. Never rerun breakdown to manufacture candidates.
At each candidate's observed onset, copy the actual F3.2 reference independently
for each indicator, including rolling references. Freeze median, population SD,
MAD, requested/observed origin, frame indexes, counts, coverage, compositions,
denominators, evaluability, configuration and provenance. Future observations
cannot repair an insufficient reference. Missing candidates and unevaluated
breakdown/recovery are separate workflow states.

Search from the selected representative peak (default), observed onset,
confirmation, or evaluated end. Preserve separate indicator peaks. A search
horizon of 3/5/10/15 seconds or a bounded custom duration is measured from this
anchor. It intersects the explicitly authorized shared selection, source and
period. No automatic extension. UI shows any proposed extra interval and requires
an explicit confirmation before publishing a longer shared selection. Only its
missing F3.1 frame metrics may be calculated through the existing XY index.
Original parent observations/references remain immutable. No Body Pose access.

## Criteria and time support

For value v, frozen median r and tolerance d, the symmetric criterion is
r-d <= v <= r+d; expansion-only upper criterion is v <= r+d. Relative tolerance
d=abs(r)*q is unavailable for r=0; an explicitly chosen absolute d uses the
indicator's original unit (metres or square metres). Exploratory relative q is
5/10/15/20%; persistence is 0.5/1/2/3 seconds. No automatic optimization.
ANY is true if at least one evaluable criterion is true; ALL is false if any is
false. Otherwise unavailable participating evidence propagates as unknown.
Indicators and populations retain separate evidence; no composite score.

Persistence is elapsed microseconds between valid original observations with
same period, consecutive XY frame and record ordinal, and exactly 0.1 s clock
steps. A false/unknown criterion or discontinuity closes the run. No terminal
duration is invented. Record every entry, exit, re-entry, first return,
confirmation and post-return stability. First return is the first in-range
observation; where its predecessor is unavailable, the crossing time is unknown.
An anchor already in range also has an uncertain crossing. Never bridge gaps.
Overlapping clocks/frame identities invalidate affected observations.

## Result and censoring semantics

| State | Meaning |
|---|---|
| RECOVERY_CRITERION_MET | At least one continuous in-range run meets elapsed persistence; still only geometric, with quality qualifications |
| RETURN_OBSERVED_NOT_CONFIRMED | An in-range observation exists, but no supported run meets persistence |
| RECOVERY_NOT_OBSERVED_WITHIN_WINDOW | Evaluated requested horizon completes without an observed return |
| CENSORED_BY_DATA_GAP | Missing/non-evaluable temporal or metric evidence prevents a complete negative observation |
| CENSORED_BY_PERIOD_END | Observed period boundary limits the search before its requested end |
| CENSORED_BY_SOURCE_END | Last available source period ends before requested horizon; no claim about match completion |
| CENSORED_BY_SELECTION_LIMIT | Shared authorization ends before the requested horizon |
| NOT_EVALUATED | No compatible/evaluable frozen reference or no evaluable recovery observation |
| NOT_APPLICABLE | Selected end anchor is unknown, or no selected candidate exists (workflow separately reports why) |

Positive observed return/confirmation takes precedence in the primary state;
independent censoring reasons and horizon completeness remain attached, including
gaps before a later return and truncation after confirmation. An unconfirmed
return can therefore also be censored. No state means 'never recovered'.
Period/source limits are derived from existing index descriptors, not archives.

## Independent per-indicator metrics

For each observed value and its own F3.2 peak p at time tp:

* Magnitude p-v in original units; signed (negative means further expansion).
* Proportion 100*(p-v)/(p-r), denominator p-r; unavailable when zero/nonfinite.
  Values below 0 or above 100 are retained, not effectiveness scores.
* Rate (p-v)/(t-tp) in unit/s only for positive elapsed time; otherwise null.
* Residual v-r in original units.
* Signed return deltas from onset, confirmation, representative peak and known
  candidate end, in seconds. Negative end delta means return precedes formal
  multindicator end. Start uncertainty remains attached.
* Time to confirmed stability from the search anchor; supported run duration,
  observed subsequent exits and re-entries; unknown exits remain distinct.
  Report elapsed stability after confirmation separately from the whole run.
* Coverage = evaluable unique observations / nominal 0.1 s slots in the effective
  interval; also report requested slots, available rows and no invented samples.

## Observation and context

Keep F3.1 quality, IDs/counts, detected/extrapolated/unknown flags, expected
coverage, missing players, ball availability and composition relative to frozen
reference. A changed or deficient population can yield observable scalar return,
but it is explicitly **composition-conditioned geometry**, never confirmed
defensive recovery. Common-player geometry is a separate diagnostic using the
intersection with reference frames. Compare all four populations to their own
onset-frozen reference; do not silently replace the candidate population. These
are sensitivity diagnostics, not error against ground truth.

Retain original phases, fixed team, tracking/phase possession, delivered Dynamic
Events, EPV and pressure. Record context changes. EPV/pressure never enter the
criterion, are not interpolated, and unresolved OBE coordinates are not used.
Statistical reference formation is never drawn: spatial comparison uses a real
representative reference frame plus real onset/peak/return/confirmation/end frames.
