# Evidence Passport review extension — schema 1.1.0

The immutable1.0.0 passport remains valid. A review_passport wraps that original
contract and adds source-verification identity, methodological-decision identity,
inference restrictions and a follow-up ledger. Question, protocol, data foundation,
effective sample, method, result, uncertainty, sensitivity, limitations, data gaps,
evidence improvement, practical application and traceability remain in the base.

The base protocol_version must equal the wrapper's 0.2.0-draft. Synthetic markers
must agree. All execution states remain NOT_EVALUATED; effects/result references
and sample counts remain absent/null. Source and decision references carry exact
scientific IDs and portable logical paths, not personal filesystem locations.
Existing ArtifactReference v2 remains the mechanism for future source/result artifacts.

Inference restrictions explicitly retain D06=PENDING_JUSTIFICATION and
execution_authorized=false. Documentary source verification must not automatically
unlock inference, certify match eligibility or supply a global Confidence Score.
The eight follow-up categories are mandatory and may overlap; no counts or event
ordering are fabricated in review examples.

The [synthetic incomplete example](../../tests/fixtures/research_review/passport.json)
contains no sporting observation. [Schema 1.1.0](../../schemas/research/1.1.0/review-declaration.schema.json)
is structural; the additive semantic validator checks identity, approval boundaries,
source URLs, inference gates and authorization. The original schema, validator,
fixtures and protocol remain unchanged. No full Inspector UI is implemented.

Future interpretation can legitimately remain insufficient, missing, unidentifiable
or inconclusive. Data Gap Analysis and Evidence Improvement Opportunities remain
distinct from automatic tactical recommendations.
