# Official source verification — 2026-12-05

Only official documentation, announcements, rules and catalog/pointer metadata were
consulted. No sporting payload was downloaded. Raw documentation/metadata receipts
and hashes are external under DATA/derived/protocol-review/2026-12-05/. The
[versioned verification record](../../research/0.2.0-draft/source-verification.json)
records URLs, consultation timestamps, revisions/versions, short excerpts, hashes,
verification states and limitations. Search results were followed by direct official
page/document inspection. The PySport JavaScript page was checked in a rendered
browser; its archived HTTP HTML is only an application shell, not the rendered rules.

## Competition edition and rules

The relevant current public page is [Analytics Cup 2.0](https://pysport.org/analytics-cup/editions/analytics-cup2):
football focuses on defensive positioning, with submission scheduled for 18 December 2026
and regional finals in February 2027. The rule permits the supplied current/prior-Cup
SkillCorner datasets and excludes additional sporting data. Reproducibility without
proprietary software, substantial original work, open licensing and an eventual public
code repository excluding data are submission requirements. The page also specifies
a maximum 3-minute entrant-voiced video and a README up to 1000 words/two figures or tables.
These are future release obligations, not authorization to publish now. Registration
was displayed closed; participant registration/eligibility was not investigated.

The [first-edition rules](https://pysport.org/analytics-cup/rules) refer to the
October 2025–February 2026 competition and must not be substituted for Cup 2.0 rules.
No organizer contact, submission, registration, licence acceptance or remote change
was performed. Region/participant eligibility is distinct from dataset eligibility.

## Catalog scope and revisions

The official Cup 2.0 dataset section links SkillCorner/opendata and announces 20 XY
matches, including ten additional matches, and two Pose matches. Its Dynamic Events
wording refers to ten; the pinned tree declares 20 event paths. The latter is file
availability metadata, not a completeness or quality guarantee.

Official [catalog history](https://api.github.com/repos/SkillCorner/opendata/commits?path=data/matches.json&per_page=5)
identifies the September 8, 2026 expansion commit
abbc3ff014230004e94d16058a870ad3be408a70. The earlier October 6, 2025 catalog at
741bdb798b0c1835057e3fa77244c1571a00e4aa contains 10 records; the expansion contains 20.
The commit message also records refreshing six matches' Dynamic Events to v3.
The current README still describes ten. Thus the old announcement/current expansion
explains the count change, while the README/event-scope wording remains inconsistent.

Current GitHub HEAD resolved to the already pinned
4340d274572876239c154c90bc507a9b3250a656. Current HF metadata resolved to the existing
a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a. The scientific pins were not updated.
Current/pinned README, catalog, manifest and tree snapshots are separately receipted.

The [eligibility matrix](../../research/0.2.0-draft/eligibility-matrix.json) records
all 20 IDs and original-ten/additional-ten cohorts from those official catalogs.
Official competition dataset scope is verified through its rule and direct repository
link, not repository availability alone. No explicit immutable per-match/revision
competition whitelist was found; that certification remains PENDING_CONFIRMATION.
Scientific evaluability remains NOT_EVALUATED for every row.

## Physical aggregates and Pose

The official Cup 2.0 page confirms **175** as an announced season-level physical-data
coverage count. It is not a verified census extracted from the aggregate payload.
The [older official submission portal](https://pretalx.pysport.org/skillcorner-x-pysport-analytics-cup-2026/cfp)
instead says 176; preserve that discrepancy and request clarification, not a silent
choice about underlying match coverage.

The [pinned SkillCorner README](https://raw.githubusercontent.com/SkillCorner/opendata/4340d274572876239c154c90bc507a9b3250a656/README.md)
defines player-season aggregates filtered to performances longer than 60 minutes.
They are not match/event-level physical outcomes. No aggregate CSV was retrieved.

The [pinned Pose documentation](https://raw.githubusercontent.com/SkillCorner/opendata/4340d274572876239c154c90bc507a9b3250a656/data/bodypose/README.md)
names 1925299 and 1996435. The manifest/HF metadata declare compressed bytes and SHA256
for each. No ZIP/sample was fetched or parsed. The official documentation distinguishes
25 Hz Pose from 10 Hz tracking/events/phases, separate product positions/flags and
centroid-relative Z. It does not resolve the project's historical sample-phase,
period/clock or OBE conflicts; those issues remain OPEN.

## EPV and remaining verification

The [official EPV introduction](https://landing.skillcorner.com/articles/introducing-skillcorners-expected-possession-value-epv),
dated August 7, 2026, describes each team's near-future scoring probability over 30 seconds
or until a play interruption. The pinned README supplies the twelve field families
and player_possession-only availability. This advances the conceptual semantics,
but does not establish numeric 0–1 versus 0–100 encoding, exact delta/total algebra,
model version/calibration, historical CSV-to-model equivalence or as-of timing.
See the [EPV register](epv-semantics.md). The research 5-second endpoint window does
not redefine the provider's prediction horizon.

Concrete [provider questions](provider-questions.md) cover unresolved whitelist/revision,
event coverage/versioning, 175/176, EPV encoding/attribution and synchronization.
They have **not** been sent. Documentary verification does not certify accuracy,
scientific support or permission to acquire data.
