# Official EPV semantics register — 0.2.0-draft

The [machine-readable register](../../research/0.2.0-draft/epv-semantics.json) separates
each field's meaning, perspective, temporal attribution, availability, scale status,
sources and limits. Original values remain unmodified. No new EPV association is run.

| Field family | Documentary meaning | Remaining boundary |
|---|---|---|
| possession_epv_for_start / possession_epv_for_end | Attacking-team value at player-possession start/end | Map original event team to fixed defending/opponent perspective; confirm exact sample/time encoding |
| possession_epv_against_start / possession_epv_against_end | Opposing threat component at those possession boundaries | Do not assume a complement 1−for or switch team perspective silently |
| possession_epv_delta_for / possession_epv_delta_against | Change over possession in each component | Exact sign/algebra, normalization and native numeric unit need confirmation |
| possession_epv_total | Net possession contribution | “Net” does not fully specify the pinned formula or establish a probability bound |
| pass_reception_epv_for / pass_reception_epv_against | Value at pass reception for the two perspectives | Confirm receiver/team, timing and linkage to the containing possession row |
| pass_epv_delta_for / pass_epv_delta_against / pass_epv_total | Pass contribution components/net value | Do not pool with possession endpoints or assume identical event attribution |

The [pinned README](https://raw.githubusercontent.com/SkillCorner/opendata/4340d274572876239c154c90bc507a9b3250a656/README.md)
documents these fields on player_possession rows, absent on other event types.
That structural absence differs from an expected field missing inside a supported
row. Neither becomes zero. Do not interpolate or infer numerical range from examples.

The [current provider model description](https://landing.skillcorner.com/articles/introducing-skillcorners-expected-possession-value-epv)
defines scoring probability over 30 seconds or until interruption and describes use of
tracking context. That is a model-level probability concept. It is not a verified
mapping from every pinned CSV scalar to a calibrated probability, percentage or
percentage-point delta. Preserve separate statuses: conceptual meaning documented;
pinned CSV scale/algebra/model-equivalence/as-of attribution PENDING_CONFIRMATION.

Before future native-unit EPV contrasts, confirm exact numeric encoding, definitions
of total/deltas, team attribution at turnovers/pass reception, timestamp/frame boundaries,
model revision, calibration and possible retrospective inputs. A numeric comparison
without these checks cannot support a practical margin. In particular, a possession
ending before the 5-second research horizon is not automatically random missingness
and does not justify appending zero. The model's 30-second target and research 5-second
event selection are different concepts.

Epistemic limits remain: EPV is modeled threat, not observed scoring or causal
defensive success. Agreement with an EPV change does not validate a geometric detector.
Do not tune Shape/Breakdown/Recovery parameters or choose control matches by EPV.
