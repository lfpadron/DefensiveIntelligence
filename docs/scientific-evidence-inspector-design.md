# Future Scientific Evidence Inspector — design only

No F4.2/F4.3/F4.4 UI is implemented. The future Inspector is a research view linked
to Tactical Workbench evidence, not an alternative analytical engine.

A researcher selects a versioned question/hypothesis and sees protocol status,
estimand, target population, inclusion flow, required-variable evaluability,
independent/cluster-unit inventory, execution/conclusion states and censoring.
Result panels show native-unit effects, separately typed uncertainty and sensitivity,
assumption checks, missingness/quality limitations, issue/gap links and the exact
evidence manifest. Empty/pending states remain visible, including “No determination
can be made from the available evidence.”

Proposed navigation: registry → protocol/analysis plan → flow/evaluability → results
and uncertainty → supporting episode → existing Tactical Workbench → return.
The navigation context stores passport/scientific identity, source revisions,
match/period/phase, episode selection, separate XY/Pose frames, timestamps, selected
candidate, compatible parameters/margins and origin view. Only a verified compatible
reference may be opened. A mismatch explains the missing/incompatible evidence;
it does not run an engine or extend a selection automatically.

Pose is optional and separately gated. An episode lacking Pose support remains
inspectable for H1–H3. Censoring and sample/full distinctions survive all navigation.
A cursor or camera change never changes the hypothesis, population, scientific
identity or effect estimate.

Future export: versioned Evidence Passport + portable references + reproducibility
manifest + Data Gap Analysis. Show scientific versus operational provenance and
historical/exploratory versus prospectively specified roles. No p-value traffic-light
dashboard, success ranking, composite readiness/confidence score or coaching claim
without the approved scientific basis.
