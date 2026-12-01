# F3.1 populations and denominators

The analyzed team is resolved once per selection and remains fixed through all
margins. Phase possession, tracking group possession, tracking player-inferred
team and analyzed team are separate fields. User selection does not certify a
defending role. Multiple/invalid phase identities cannot resolve a phase defender.

| Variant | Inclusion | Expected denominator |
|---|---|---|
| full_team | Unique metadata-assigned team players with finite original XY | Active metadata roster, if all relevant windows are interpretable |
| outfield | Same, excluding explicit metadata goalkeepers | Active interpretable non-GK roster; otherwise unknown |
| detected_full_team | full_team restricted to literal detected flag | Same expected full roster, **not** the detected subset size |
| detected_outfield | outfield restricted to literal detected flag | Same expected outfield roster |

Goalkeeper requires `player_role.name=Goalkeeper` **and** `acronym=GK`. The broad
`position_group=Other` is not sufficient; the real reference goalkeepers use it.
Recognized outfield position groups are Center Forward, Central Defender, Full
Back, Midfield and Wide Attacker with explicit non-GK name/acronym. A Substitute
role alone is not evidence of an outfield role. Unknown/conflicting present roles
disable outfield geometry; full-team geometry remains available. Static roles
cannot establish temporary goalkeeper switches (SCI-013).

Participation uses `playing_time.by_period` and the metadata period-name mapping,
with inclusive start/end endpoints inherited from F1.2. Empty windows mean no
declared participation; malformed/missing windows make the denominator unknown.
Substitution/red-card windows change the expected IDs. A red-card flag without
a timed window never invents a dismissal time. No hardcoded 10/11 denominator exists.
If zero players are expected, coverage is not applicable rather than 0/0.

Per-population quality fields have distinct scopes:

- `included`: the usable selected observations; detected/extrapolated/unknown flags
  partition this count. Detection fraction is detected / included.
- `eligible_observations`: uniquely assigned observations for the team/population,
  before XY/detected-only exclusion; `excluded` uses this same denominator.
- `xy_valid / xy_denominator`: finite XY / eligible observations, independently of
  the detected-only filter. Unknown/duplicate identities are separate counters;
  they are not attributed to a guessed team. Other-team observations are separate.
- `excluded_goalkeepers`: explicit GK objects removed before outfield eligibility.
  `unknown_identity_observations` and `duplicate_identity_observations` include all
  unassignable source objects, not an assumed count of missing analyzed-team players.
- `expected_coverage`: included IDs intersect expected IDs / expected IDs.
  Missing and unexpected IDs are exported. Unexpected observed players are measured
  but cannot inflate expected coverage. Declared roster completeness is an assumption,
  not proof that an unlisted participant could not exist.
- Ball availability/flag, source/temporal warnings and role evidence remain visible.

Most metric denominators are included n; pair means/medians use n(n−1)/2; nearest
teammate distributions use n. Non-evaluable metric values stay null with explicit
status and actual population count. Every CSV identifies the frame ordinal,
population and analysis identity. Configuration JSON provides units, source hashes,
semantics and implementation identity. Summary denominators are selected original
records, separated into all/before/official/after intervals. These are different
from nominal frame slots, unique clocks and expected-player coverage.

Sensitivity compares detected-only to all-valid positions within each base
population. It is not reconstruction error. Relative absolute difference is
`abs(D-A)/abs(A)` and is not applicable when A is zero. No detection weighting,
confidence index, scientific cutoff or effectiveness ranking is introduced.
