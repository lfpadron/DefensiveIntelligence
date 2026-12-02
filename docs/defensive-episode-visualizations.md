# F3.5A descriptive visualizations

These adapters expose existing results. They do not redefine any analytical
engine, introduce an index, rank players, infer tactical success, or perform F4.

## Anatomy of a Defensive Breakdown

Selectable layers expose original phases, Shape metrics, combined Breakdown
decisions, onset/confirmation/representative and per-indicator peaks/evaluated end,
Recovery first return/confirmation/excursions/reentries/stability, selected-player
Readiness, delivered Dynamic Events, EPV/pressure endpoints, and observation
availability. Only one period is displayed. XY resolves at 0.1 s and Pose at
0.04 s; event fields retain their original endpoint meaning and uncertain clock
association. There is no interpolation, carry-forward or line across missing data.
Markers retain period/domain/frame/provenance for selection and handoff. Missing
layers show an explicit state. An official exclusive boundary is a catalog moment,
not a fabricated last observation. Unknown candidate ends/confirmations are absent.

The key-moment catalog is a projection of the official catalog plus loaded
derivatives; it never edits SkillCorner phases or runs whole-match detectors.
Filters cover episode, type, team, current selected period and availability.
An original observed frame may also supply a manual cursor. Official, derived and
user origins, candidate identity, uncertainty and censoring remain distinct.

## Defensive Recovery Fingerprint

Choose a candidate explicitly, then Magnitude, Timing, Stability or Observation
Quality. Magnitude copies each indicator's signed p-v, 100*(p-v)/(p-r), v-r,
frozen r, units, denominator and original evaluation anchor. Negative proportions
and values above 100% remain unbounded. They are not tactical effectiveness.

Timing uses each indicator's actual first-return and confirmation indexes in its
own F3.3 timeline, relative to the original search anchor. Combined ANY/ALL timing
is a separate panel and is never assigned to individual indicators. Missing
individual evidence stays unavailable. Magnitudes observed at the combined first
return are labelled as such; they do not imply individual simultaneous crossings.
Stability retains individual runs, required persistence, known/unknown exits,
reentries, supported duration and independent censoring. Observation Quality keeps
population, detected/extrapolated ranges, composition conditioning, coverage,
warnings and evaluability. Per-observation diagnostics remain in the quality panel.

## Defensive Readiness Matrix

One row is one original player / executed anchor / configuration. One angular
domain is selected at a time. Prior pitch-axis means and prior-to-post-displacement
angles reuse F3.4's circular summaries and differences. Ball/opponent/teammate
references are available only when that target was actually evaluated in the
selected historical result. Their prior signed relative observations are summarized
with the existing circular function (axial doubling versus directional), then
reduced by circular distance to zero; axial distance stays 0–90°, directional
absolute distance 0–180°. This is an explicit descriptive projection, not a new
Readiness engine, a gaze estimate, or a transformation mixing both domains.

Requested pre-window slots (ceil(seconds*25)) are the coverage denominator.
Orientation and relative-target coverage are checked separately against that
result's executed minimum; available body angles cannot repair a missing target.
Only temporally valid original prior observations participate. Future observations
never determine the prior anatomical front. The post displacement direction is
an explicitly named retrospective comparison, not a prior perception claim.

Movement choices reuse first transient crossing, first confirmed-run onset,
confirmation, net displacement or median speed. No event produces a fabricated
zero. Preexisting movement, unconfirmed/no observed change, censoring and
non-evaluability remain separate fields. All selected rows stay in the table;
plot-eligible count, filtered count, overlapping exclusion reasons and censored
count are shown. A selected point keeps player/anchor/source identity and opens
existing Readiness or Body Pose. Windows/anchors are chosen through explicit
historical result identities; a new calculation requires the existing engine.

Sensitivity scenarios, original joint availability/error estimates, circular
coverage, synchronization and anatomical warnings accompany evidence. Provider
error, hypothetical sensitivity and actual unknown error are different. No
regression, significance test, causal association or global confidence score.

Static SVG exports use the same selected evidence: Anatomy availability lanes,
per-indicator/anchor recovery proportions, and the axial post-displacement versus
confirmation matrix. Nulls are omitted from marks with counts retained; full
metric values, identities and missing/censored rows remain in the companion CSVs.
