# RC-003 · Submission readiness checklist

December 18, 2026 · Reviewed code `41b5f97` · [RC-003 decision and matrix](../results-RC-003.md) · [Evaluator guide V02](evaluator/Defensive_Intelligence_Reproduction_Guide_V02_EN.xlsx) · [Independent procedure](reproducibility-verification.md) · [Competition requirements](https://pysport.org/analytics-cup/editions/analytics-cup2)

**READY FOR SUBMISSION WITH DOCUMENTED LIMITATIONS**

[RC-001](../results-RC-001.md) established historical replay. [RC-002](../results-RC-002.md) independently regenerated the four analyses on `81f0d54` and verified S01, S06, S07 and S08. Those results remain historical evidence. RC-003 reviewed [UX-005](../results-UX-005.md), exercised the evaluator route offline with existing evidence and added S02 as guide-only preparation. The video scope is unchanged.

| Requirement | Status | Evidence | Required action, if any |
|---|---|---|---|
| Portable launch files | PASS | 501 tracked files exported, entry point and configuration present, launcher run from parent directory | None |
| Credentials, personal paths and data exclusion | PASS | Tracked-file and URL review, 14 ignore probes, no match payloads, caches or installed environments tracked | Keep data external |
| SkillCorner sources and license boundaries | PASS | Two official repositories, original software under [MIT](../LICENSE.md), distinct data and dependency terms | None |
| Lock and runtime versions | PASS | Offline lock check, production export comparison, 36 installed pins and pip consistency check | None |
| [README](../README.md) language, length, visuals and links | PASS | US English, 941 whitespace-delimited words, one table, zero figures and six working relative links | Keep V02 and the linked reference documents together |
| Evaluator guide and independent audit | PASS | Two sheets, 33 original steps, 33 Pending dropdowns, 132 formatting rules and editable Notes. Excel opened V02 without repair. Git includes the path in its untracked inventory | Keep verification results in the RC-003 matrix |
| Original wording and video scope | PASS | Project-specific wording reviewed against S01, S06, S07 and S08 only | None |
| Final recording, authorship and participant eligibility | NOT VERIFIED | Scene descriptions supplied, no audiovisual or registration review | Confirm entrant narration, runtime, originality and eligibility before submission |
| Windows installation | PASS | RC-001 tested a fresh Python 3.14.3 environment with local packages. The [launcher](../run.bat) has since changed. The owner separately confirmed clean Windows installation and acquisition | RC-003 did not reinstall or contact the providers |
| Linux and macOS execution | NOT VERIFIED | [run.sh](../run.sh) reviewed only | Test on target systems before claiming support |
| Empty data directory and missing results | WARNING | Offline catalog notice, metadata-only navigation, disabled F2.3, four empty resolver inventories. F3.2 may end silently | Use the README prerequisites and Workbench listing |
| RC-001 B · Historical source and result integrity | PASS | Six original hashes, three database checksums, catalog identity and content, four complete analyses, 38 code hashes | Retain matching receipts and parent results |
| RC-001 C · Local regeneration | PASS | Empty external root, six verified files, pinned metadata and 234 existing events. New XY and full Pose indexes counted 61,301 and 153,252 records | Live acquisition is separate |
| Full Pose cache robustness | WARNING | First parse failed before publication. An unchanged retry passed CRC and matched the historical member digest | Reject incomplete caches. The initial cause remains unresolved |
| RC-002 A · Numerical reproduction | PASS | 1,728,067 equal values including 114,315 nulls. All differences were operational or provenance-related | Preserve missing observations and uncertainty |
| RC-002 B · Computational reproduction | PASS | One fresh call per engine, verified Shape → Breakdown → Recovery dependencies and independent Readiness anchor | Use Automatic with no saved catalog |
| RC-002 C · Digital identity | PASS | Typed Python configuration reproduced all four analysis IDs and both candidates. Historical quality reports were excluded | Preserve integer episode margins, ordered thresholds and 16 players |
| S01 · Foundation | PASS | Match 1925299, six available inputs, revision and Unverified eligibility visible | None |
| S02 · Guide only | PASS | R0 confirmed two of 483 phases, P1 phase 4, 2/3 s margins, 204 XY observations, shared replay and return | Use the episode summary to enter R2 directly |
| Conditional preparation | PASS | Live controls inspected offline. Use the RC-002 procedure before any interactive build for independent regeneration. Existing compatible evidence skips P1–P5 | Keep the same verified chain and use full Pose |
| S06 · Orientation | PASS | A, 28.600 s, exact XY 296 and Pose 740, orientation layer. Indexed window contained 204 XY and 510 Pose observations | None |
| S07 · Pose | PASS | Central third applied, Shour 29/29 detected, Freke 0/29 extrapolated and no joint traces | None |
| S08 · Closing | PASS | Tactical View preserved the episode, candidate, clock and four compatible results | None |
| Workbench messaging | WARNING | No saved pin displays “catalog unavailable”. Earlier-listing warning persisted alongside valid load decisions | Match the active context against Load verification |
| Interactive acquisition | PASS | Owner-reported clean Windows run, UX-005 synthetic transfer and browser checks, 15 focused offline checks in RC-003 | Confirm each missing file separately. Preserve configured restrictions and same-session sample approval |
| Current remote revisions and availability | NOT VERIFIED | GitHub master and Hub main can move. The owner report does not establish the exact remote revisions today | Stop on any missing or mismatched revision, receipt, LFS reference or hash |
| Recalculating historical IDs through the UI alone | LIMITATION | [Margin representation changes the digest](../results-RC-001.md#why-the-historical-ids-differ). The default roster also differs | Use the existing Python contracts in the guide for exact IDs |
| Protected files and protocol | PASS | RC-003 compared 363 files, including six originals, seven historical results, the replay databases and 38 protected code files. Both protocol validators passed | Keep the protocol unapproved and unfrozen |
| Scientific boundaries | PASS | Descriptive only, SCI-008 open, Unverified eligibility, D06 and D11 pending, D12–D14 unauthorized and five hypotheses NOT_EVALUATED | None |
| Public release contents | NOT VERIFIED | Local documentation changes only. Remote repository access and final contents were outside this check | Include the source and all linked documentation in any authorized release. Exclude data and caches |
| Publication and later phases | NOT APPLICABLE | Local documentation only. No publication, remote changes or later work authorized | Keep release actions separate |

## Submission checks

No confirmed defect blocks this documentation release. A missing or incompatible input or result blocks the affected reproduction route. Before submitting, the owner must verify the actual recording, authorship, participant eligibility and public release contents. The local checklist cannot certify those external items. Additional OS tests, browser timing measurements and clearer preliminary listing messages are optional.
