# Incremental acquisition proposal — no sporting downloads authorized

The [83-row plan](../../research/0.2.0-draft/acquisition-plan.json) records Match ID,
product, fixed revision, dataset/per-match eligibility distinction, required hypotheses,
payload bytes, checksum algorithm/verification scope, local availability, QC gates,
resources, priority and NOT_AUTHORIZED status for every file.

Current official metadata matches the scientific GitHub/HF pins. All 20 tracking
payload sizes/SHA256 values were obtained from small Git LFS pointer blobs, whose
Git SHA1 identities were verified. No tracking bytes were fetched. Pointer bytes
(about 133) are not payload bytes; declared SHA256 is not a verified downloaded file.
For events/phases/metadata, Git blob SHA1 remains clearly labelled where no separate
payload SHA256 is available without acquisition. Pose sizes/checksums come from the
manifest/HF metadata. Local historical hashes for 1925299 retain their existing status.

## Proposed sequence, conditional on later permission

P0: resolve dependent official eligibility/revision and EPV semantic questions. No
organization is contacted by this proposal. Existing 1925299 is an explored reference;
reuse only after separately authorized bounded execution, with no reacquisition.

Proposed first new-match candidate: **1996435** (Sydney FC–Adelaide United). It is the
only other declared Pose match, allowing eventual comparison of information tiers
on the same match. This choice uses product coverage, not EPV, recovery count or
scientific outcome. It is a proposal, not an approved selection or independent
confirmatory holdout; confirm whether anyone has already explored it before assigning
any future confirmatory role.

| Stage | Proposed file | Declared payload bytes | Requirement |
|---|---|---:|---|
| Reuse local | data/matches/1996435/1996435_match.json | 27,830 | Already cached; bytes verified against official Git blob; no download needed |
| P1 | data/matches/1996435/1996435_phases_of_play.csv | 120,335 | Phase/possession/period/frame/time contracts |
| P1, semantic gate | data/matches/1996435/1996435_dynamic_events.csv | 4,964,532 | Event schema, EPV encoding/team/time, missingness and version checks |
| P2 | data/matches/1996435/1996435_tracking_extrapolated.jsonl | 88,634,016 | LFS payload SHA256, identity/composition/flags/clock and bounded QC |
| P3 | raw/1996435.jsonl.zip | 644,327,811 | Separate HF checksum, Pose support/sync/joint/error/period checks |

P1 total declared source bytes: 5,112,697, including 27,830 already cached metadata
bytes. The proposed additional phase/event payloads total 5,084,867 bytes. Metadata
for 2017461 was also already cached and its bytes matched the official Git blob;
this does not select it for analysis or certify match-wide data quality.
This is an original-file size estimate,
not memory, download authorization or scientific sample size. XY and Pose are
separate later permissions; compressed Pose size is not decompressed working memory.
GitHub files retain revision 4340d274572876239c154c90bc507a9b3250a656; Pose retains
HF a62e1ec1e3b82952042a7f7fa9dafd77c0e0822a. Exact hashes are in the machine plan.

Other matches remain later/unselected. Reassess independent information and source
coverage without outcomes after each authorized stage; no whole-catalog batch is
proposed. Physical player-season aggregates are not required event-level outcomes
for H1–H4 and are deferred, including any underlying 175/176 count reconciliation.

## Quality, resources and permission boundary

For a future authorized item, verify immutable revision and payload hash → preserve
external original → check product/period/frame/clock/schema/required variables →
record evaluability and missingness → reuse only compatible indices → authorize
bounded analysis separately. No silent index rebuild, full historical rerun or deletion.

Eco, one worker and sequential admission remain the proposed operational policy.
180 s / 1.5 GiB are existing diagnostic stop limits, not predicted costs or app-global
memory guarantees. Runtime and derivative bytes remain unknown until justified
bounded preparation; reserve original bytes plus derivative/headroom allowance before
future permission. Do not extrapolate a whole match linearly from one old episode.
TECH-005 remains OPEN; no automatic eviction/cache disposal policy is introduced.

Required next permissions are distinct: approval of the exact revised protocol;
explicit source/file acquisition authorization after applicable gates; and a named
descriptive execution scope. Inferential permission cannot bypass unresolved D06.
This plan authorizes none of them, does not contact providers and does not start F4.2.
