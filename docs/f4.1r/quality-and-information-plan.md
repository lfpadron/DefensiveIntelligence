# D07: quality scenarios and incremental information — 0.2.0-draft

Design only. No perturbation, source acquisition or comparison runs in F4.1R.
Preserve seeds 4101/4102/4103 and hypothetical engineering scales from the parent:
dropout 0/5/10/20%; bursts .1/.5/1 s; clock offsets ±.04/±.1/±.2 s; spatial scales
0/.05/.1/.2 m; angular offsets 0/5/10/20°. These are not calibrated error estimates,
universal quality limits or an adequate Monte Carlo sample by themselves.

| Factor | Random design proposal | Structured/correlated counterpart | Interpretation limits |
|---|---|---|---|
| Coverage degradation | Seeded independent missing observation slots | Contiguous bursts, same-player or team-wide dropout, phase-dependent visibility | Dropping independently does not reproduce broadcast selection |
| Spatial perturbation | Seeded bounded XY perturbations at the declared scale | Shared translation/rotation or temporally correlated player/team offsets | Distribution/kernel must be approved; reference is not truth |
| Joint availability | Seeded missing named joints | Whole limb, shoulder/hip pair or whole-player missing sequences | Required-joint loss changes evaluability; no inferred joint repair |
| Joint/angle perturbation | Explicit hypothetical joint noise or angle offset | Correlated body/limb displacement; temporal correlation | Do not derive covariance/SD from p90_mae_cm |
| Temporal alignment | Fixed signed offsets on a copied synchronization map | Product-wide shift, drift or phase-specific offset | No fit chosen for best EPV/movement association |
| Temporal gaps | Random short gaps | Bursts at transitions/period boundaries | Gap censoring is not geometric recovery |
| Population composition | Four original Shape populations | Player entry/exit and fixed common-intersection diagnostics | Different populations are different estimands |
| Parameter sensitivity | Explicit reference/band/persistence/window grid | Selected interactions motivated before outcomes | No parameter ranking by favorable conclusions |

For each future scenario record seed, magnitude, units, affected source/variables,
dependence structure, assumed distribution/kernel (pending where unjustified),
comparison reference, censoring/evaluability rules and limitations. Start with
one-factor scenarios, then separately justified interactions. Paired outputs include
metric changes, candidate overlap/identity, recovery state transitions, evaluability/
retained-unit differences and permitted interpretation. Confidence intervals remain
separate from scenario ranges. No global Confidence Score.

## Incremental information tiers

| Tier | Data | Information that becomes available | Questions still unavailable/non-identifiable |
|---|---|---|---|
| L1 | Match Metadata + Dynamic Events | Event context/actor/team/time and original EPV descriptions if semantics verified; phase descriptions additionally need the phase table | H1 geometry, H2 detector, H3 return and H4 body orientation are unavailable; player-possession changes alone do not identify them |
| L2 | L1 + XY Tracking | Original Shape/Breakdown/Recovery quantities and geometry-based eligibility/control descriptions; phases required for phase anchors | H4 joint/body orientation unavailable; gaze/attention/intent and causal defensive success unidentifiable |
| L3 | L2 + Body Pose | Prior joint-supported axes, estimated front, stance and observed movement under verified synchronization | Gaze, perception, cognitive latency and accurate ground truth still not identified; few Pose matches constrain generalization |
| L4 | Hypothetical independent validated reference observations | Potential measurement/synchronization calibration if appropriately sampled and synchronized | Does not automatically identify causality/cognition or assure transportability; unavailable and not authorized for acquisition |

To compare informational value later, use the same authorized source episode where
possible, keep units/cohorts visible, and report newly evaluable variables/questions,
coverage loss, uncertainty that is reduced or unchanged, resource cost and remaining
construct limits. Do not claim more tiers must improve predictive performance or
scientific conclusions. Do not substitute no-tier availability with a guessed proxy.

L4 is a hypothetical different validation design. It is not an allowed extension of
the Analytics Cup dataset merely because it would be useful scientifically. Competition
rules restrict additional data; any future external reference study requires separate
authorization and an explicitly separate admissibility/design review. No external
data or video is acquired. F6/Coaching Stories remain OPTIONAL and unrelated.
