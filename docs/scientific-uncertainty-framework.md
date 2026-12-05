# Scientific uncertainty framework — 0.1.0-draft

No uncertainty calculation is executed in F4.1. Known limits are not replaced with
invented probability distributions. Use typed uncertainty records in the research
contract; scientific uncertainty is distinct from operational reproducibility.

| Component | Known / unknown | Proposed method and unit | Assumptions and interpretation | Limits / useful improvement |
|---|---|---|---|---|
| Measurement | Provider flags and Pose estimated p90 exist; ground truth and error covariance are absent | Preserve p90 in cm; calibrated paired error study only with independent truth; hypothetical joint/body perturbations separately | Calibration must apply to this population and geometry; centimetres do not translate directly into angular error | No SD/CI from p90 alone; obtain calibration and correlated-error evidence |
| Coverage | Requested/observed/extrapolated slots and joint support can be enumerated; missingness mechanism is unknown | Counts and proportions per player/event/episode/match, with explicit denominators | Describes observed support, not probability that a metric is correct | More frames may retain the same blind spots; obtain representative visibility/roster evidence |
| Synchronization | XY/Pose rates, exact rational matches and historical clock conflicts are known; some event offsets unresolved | Period-local residuals, exact/approximate/ambiguous matches; offset scenario analysis in seconds | Only verified mappings permit simultaneity | Do not infer offsets from best association; obtain source timing specifications or independent synchronization |
| Methodological sensitivity | Reference, population, threshold, persistence and window choices affect results | Prespecified scenario differences/ranges in native units and state transitions | Range is conditional on enumerated scenarios | Stability is not accuracy; justify scenarios and disclose untested alternatives |
| Statistical uncertainty | Rows are dependent; one historical match was explored; effective independent population size unknown | Match-specific effects first; justified cluster intervals only after design and adequacy review | Exchangeability and sampling design must support the target estimand | Few-cluster methods do not create information; new independent representative observations may help |
| Generalization | Source competition/season and selective product coverage are known; Cup eligibility and transportability unresolved | Describe target/source populations and external replication needs | Generalization needs overlap and a defensible sampling/design argument | More of the same selected data may not help; obtain different competitions/conditions under separate authorization |

A **confidence interval** describes sampling uncertainty under an explicit estimator,
sampling unit, dependence model, assumptions and coverage level. A **prediction
interval** concerns a new observation under a predictive model; none is proposed
or implemented in F4.1. A **sensitivity range** spans specified methodological/error
scenarios, not repeated-sampling coverage. A **measurement error estimate** needs
its own calibration and units. A **coverage proportion** is an observed numerator
over a defined denominator. **Unquantifiable** means the present evidence does not
support a numeric uncertainty statement; value must remain null.

Do not show one “confidence” percentage that mixes these concepts. Do not infer
measurement validity from exact engine repetition or cache equality. Statistical
intervals cannot remove synchronization ambiguity, non-identifiability or selection
bias. No narrower-interval promise follows automatically from acquiring more rows.

Future reporting must preserve, per uncertainty record: kind, pending/available/
unquantifiable status, value or null, unit, method, assumptions and limitations.
Available statistical intervals additionally require a level and sampling unit.
Sensitivity/coverage/error records cannot carry a statistical confidence level.
A source's p90 radius may be described textually as a provider percentile; that is
not a CI level in this contract. All unevaluated passport values remain null.
