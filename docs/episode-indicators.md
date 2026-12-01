# Episode indicators and denominators

These indicators describe data availability, not defensive performance or
scientific sufficiency. Eligibility remains **Unverified**. Original categories,
periods, frame bounds and clock strings are preserved. Durations and ratios are
derived and source/report hashes accompany exports. Blank historical cells remain
unknown; a missing report never supplies zero counters.

| Indicator | Numerator | Denominator / scope |
|---|---|---|
| XY coverage | F1.3 unique compatible phase frames | Integer XY slots in original `[start,end)` |
| Usable XY coverage | Frames with at least one finite player XY **and** finite ball XY | Original XY slots; not completeness of 22 players |
| Detection coverage | Detected player observations | All observed player objects, including unknown flags; all teams |
| Extrapolated/unknown counts | Historical player observations with each flag state | Counts, not substitutes for missing frames |
| Ball coverage | Frames with finite ball XY | Original XY slots |
| Defender XY observations | F1.3 out-of-possession observations | Metadata identifies the other team; no inference when team identity is ambiguous |
| Pose frame coverage | F1.4 unique phase pose frames | Whole-phase slots: `ceil(5*end/2)-ceil(5*start/2)` |
| Pose extent expected slots | F1.4 original count | Separate clipped file-extent denominator; never replaces whole-phase expectation |
| Pose container coverage | Observations with a joints container | All observed player objects, all teams; not roster exposure |
| Joint validity fraction | Valid XYZ joint entries | Reported joint entries, not expected player×frame×29 opportunities |
| Defender pose coverage | Defender observations with joints | Defender observed player objects |
| Defender detected pose coverage | Defender detected observations with joints | Defender detected player observations |
| Defender all-joint coverage | Unavailable in historical team/phase tables | Unknown; never multiply containers by 29 to invent it |

Full and sample aggregates remain separate in `pose_by_scope`. The main table
uses a compatible full report when available, otherwise sample. Declared sample
phase/frame/count metadata, locally verified sources, compatible prepared cache
manifests and evaluated report coverage are separate fields. A prepared manifest
does not claim a verified database until explicit indexed access succeeds.

Dynamic events use the original event start frame inside the phase, with the same
period. A shared event in overlapping official phases does not duplicate either
phase. EPV availability reuses F1.3 finite player-possession EPV fields; pressure
reuses validated overall-pressure label/ID pairs, not the broader difficulty
cohort. Their absence is false only with complete compatible evidence. Temporal
endpoint consistency is independent of these delivered field values.

QC labels are **Unknown**, **Partial evaluation**, **Evaluated** and **Review**.
They describe report availability or concrete source/association issues; none
means scientifically accepted. Bounded source-wide issue examples cannot prove
that an unlisted phase has no issues. SCI-001..012 remain open. SCI-008 retains
the provider sample declaration and its independently observed phase mapping.

Window diagnostics use only bounded indexed descriptors. The effective first
and last available clocks, clipping against that source's observed extent in the
selected period, clockless/duplicate observations and internal nominal-grid gaps
are explicit. Clipping is not a claim about whistle time. Unique observed clocks
divided by nominal rate is labelled observed-slot seconds, not uninterrupted
duration. Missing frames are never filled or carried forward.
