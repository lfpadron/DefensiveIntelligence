# D06: evaluability and execution gates — 0.2.0-draft

**D06 remains PENDING_JUSTIFICATION.** Existing engine preconditions describe what can
be computed, not how representative, accurate or practically useful it is. Six
separate axes are mandatory: mathematical evaluability; observation coverage;
population representativeness; practical relevance; independent-cluster adequacy;
statistical inference feasibility.

## Existing mathematical contracts, unchanged

| Quantity | Mathematical/operational requirement | What it does not establish |
|---|---|---|
| Width, depth, rectangle/hull area, centroid/radii/RMS dispersion | At least one distinct identifiable finite-XY player; original unavailable state respected. One point/collinearity can produce VALID_ZERO area | A complete team or scientifically adequate geometry population |
| Hull perimeter | At least three hull vertices and positive area; otherwise NOT_APPLICABLE | Zero perimeter is not silently substituted for degenerate hulls |
| Pair distance, nearest-neighbor summaries | At least two finite-XY players; pair denominator n(n−1)/2; nearest denominator n | Independent player pairs or full-team representativeness |
| Ball-centroid/nearest; second nearest | Valid ball XY and ≥1 player; second nearest requires ≥2 | Correct synchronization or ball measurement accuracy |
| Reference median | At least valid values and valid unique period/frame/clock; strictly past selected reference; original configured min_frames/min_coverage honored | Existing configuration is not a newly justified universal coverage rule |
| Breakdown relative change | Finite original value/reference and nonzero reference for enabled relative criterion; ANY/ALL retains three-valued state | Missing/unevaluable is not a negative control |
| Breakdown persistence | Actual contiguous 100 ms support and elapsed configured duration | Row count alone cannot substitute for elapsed time |
| Recovery band | Finite frozen reference/tolerance; relative band requires nonzero reference; original symmetric/upper rule | Return to band is not tactical success |
| Recovery magnitude/proportion/rate | Own-indicator peak and finite value/reference; proportion denominator peak−reference nonzero; rate additionally needs positive elapsed time | Future peak is not prior evidence; percentage can exceed 100 or be negative |
| Shoulder/hip axes/front | Valid named left/right pair; projected width ≥1e−6 m for axis; estimated front only under original convention | Not gaze; the numerical degeneracy tolerance is not a coverage threshold |
| Torso axis/front | Both shoulder/hip axes; nondegenerate circular resultant. Front additionally requires compatible directions (<90° difference) | No automatic front selection from later motion |
| Inclination/stance/knee quantities | Original required joints; nonzero segment for an angle; finite XYZ; named ankle pair for separation | Joint availability and p90 do not prove anatomical accuracy |
| Circular mean/difference | Valid angles; nonzero resultant (engine EPS 1e−12); axial/directional period respected; ambiguous turn sign retained | No arithmetic-angle averaging or independent-joint inference |
| Observed Pose motion | Same-product positions on valid contiguous 40 ms edges; direction needs nonzero displacement | Source XY interpolation is not new measurement or cognitive response |
| Movement change | Prior speed baseline, ≥2 supported prior edges and original configured coverage; valid subsequent edges and elapsed persistence | Configured minimum_coverage is not a universal scientific sufficiency margin |
| EPV endpoint/contrast | Correct field/event/team/time/encoding; finite usable endpoints and nonempty distinct exposure groups | The model's probability concept does not certify pinned CSV encoding or causal attribution |

Sources: unchanged shape_geometry/shape_contracts, temporal_reference,
breakdown_detectors, recovery_detector/recovery_metrics/recovery_reference,
readiness_geometry/readiness_circular/readiness_movement modules. The revised variable
dictionary cites the engine contract and corrects the parent's recovery percentage/
own-peak description without changing any source engine.

Observation coverage needs requested-slot denominators, detected/extrapolated support,
expected/observed players and variable-specific joint/ball/time availability.
Population representativeness requires a sampling/selection argument. Practical
relevance needs a justified native-unit criterion. Independent-cluster adequacy needs
the actual match/team/player/episode dependence structure. Statistical feasibility
requires an identifiable estimand and defensible assumptions. None is supplied by a
single coverage percentage, universal match count or a mathematically finite result.

## Future execution matrix

| Route | Potentially authorizable description | Blocking requirements | Remaining limitations even if authorized |
|---|---|---|---|
| Source/flow inventory | Product scope, requested/observed variables and eight follow-up categories | Protocol review, dependent source/time rules, explicit execution permission | Declared availability not representativeness |
| H1 geometry | Four populations, prior hull/width/depth/spacing and exposure quartiles | Valid selection/source/population and mathematical support | Selection and composition; no threat/success claim |
| H1/H2/H3 EPV descriptions | Native-unit endpoint, paired-change and landmark case descriptions | Pinned EPV encoding/team/time gates; evaluable detector/reference; explicit execution permission | Endpoint/complete-follow-up selection, no causal effect |
| H2 original candidates | Evaluability, onset/confirmation, deterministic controls/unmatched ledger | Original compatible detector and pre-anchor context only | Historical ANY-16 explored; few independent cases |
| H3 Fingerprint | Prefix indicator/combined states and common-landmark flow | Reference/search-anchor availability, continuity and censoring | Geometric return ≠ success; informative censoring |
| H4 Pose cases | Prior axial/front/stance versus observed subsequent motion | Valid original required joints/clock/positions; prior-only information | Two declared matches, selected player-event cohort, no cognition |
| H5 sensitivity | Hypothetical scenario changes/evaluability, if separately authorized later | Scenario assumptions, seeds, calibration limitations and execution permission | Sensitivity is not truth/CI |
| Statistical inference for H1–H4 | None during this review | D06 unjustified margins/coverage/cluster adequacy and design assumptions, plus source gates | More rows do not eliminate non-identifiability |
| Independent reference tier | Hypothetical external validation design only | Separate design/data permission and competition admissibility; not currently eligible acquisition | May remain nontransportable |

No row authorizes a run today. The machine-readable requirements matrix distinguishes
blocking and nonblocking conditions per route. A descriptive route can retain a
documented scientific limitation; it cannot ignore a missing required variable or
ambiguous synchronization. An exploratory variability pilot would need its own
protocol/amendment, no significance/confirmation claim, and separation from future
confirmatory data. It is not executed here.
