# RC-002 · Submission readiness checklist

December 17, 2026 · Reviewed code `81f0d54` · [Current decision](../results-RC-002.md) · [Reproduction guide](reproducibility-verification.md) · [RC-001 baseline](../results-RC-001.md) · [Competition requirements](https://pysport.org/analytics-cup/editions/analytics-cup2)

Installation and historical replay retain the RC-001 evidence. The four scenes below were checked again using only the independently regenerated results. The three RC-002 assessments separate numerical, computational and identity checks.

| Requirement | Status | Evidence | Required action, if any |
|---|---|---|---|
| Portable launch files | PASS | 501 tracked files exported, entry point and configuration present, launcher run from parent directory | None |
| Credentials, personal paths and data exclusion | PASS | Tracked-file and URL review, 14 ignore probes, no match payloads, caches or installed environments tracked | Keep data external |
| SkillCorner sources and license boundaries | PASS | Two official repositories, original software under [MIT](../LICENSE.md), distinct data and dependency terms | None |
| Lock and runtime versions | PASS | Offline lock check, production export comparison, 36 installed pins and pip consistency check | None |
| [README](../README.md) language, length, visuals and links | PASS | US English, 964 whitespace tokens, one table, zero figures, four working relative links | Keep the RC-001 configuration and RC-002 guide with the README |
| Original wording and video scope | PASS | Project-specific wording reviewed against S01, S06, S07 and S08 only | None |
| Final recording, authorship and participant eligibility | NOT VERIFIED | Scene descriptions supplied, no audiovisual or registration review | Confirm entrant narration, runtime, originality and eligibility before submission |
| RC-001 A · Windows installation | PASS | Fresh Python 3.14.3 environment, offline package resources, unchanged [run.bat](../run.bat), HTTP 200 and ready app sessions | Offline use requires all pinned packages. Plotly came from uv |
| Linux and macOS execution | NOT VERIFIED | [run.sh](../run.sh) reviewed only | Test on target systems before claiming support |
| Empty data directory and missing results | WARNING | Offline catalog notice, metadata-only navigation, disabled F2.3, four empty resolver inventories. F3.2 may end silently | Use the README prerequisites and Workbench listing |
| RC-001 B · Historical source and result integrity | PASS | Six original hashes, three database checksums, catalog identity and content, four complete analyses, 38 code hashes | Retain matching receipts and parent results |
| RC-001 C · Local regeneration | PASS | Empty external root, six verified files, pinned metadata and 234 existing events. New XY and full Pose indexes counted 61,301 and 153,252 records | Live acquisition is separate |
| Full Pose cache robustness | WARNING | First parse failed before publication. An unchanged retry passed CRC and matched the historical member digest | Reject incomplete caches. The initial cause remains unresolved |
| RC-002 A · Numerical reproduction | PASS | 1,728,067 equal values including 114,315 nulls. All differences were operational or provenance-related | Preserve missing observations and uncertainty |
| RC-002 B · Computational reproduction | PASS | One fresh call per engine, verified Shape → Breakdown → Recovery dependencies and independent Readiness anchor | Use Automatic with no saved catalog |
| RC-002 C · Digital identity | PASS | Typed Python configuration reproduced all four analysis IDs and both candidates. Historical quality reports were excluded | Preserve integer episode margins, ordered thresholds and 16 players |
| S01 · Foundation | PASS | Match 1925299, six available inputs, revision and Unverified eligibility visible | None |
| S06 · Orientation | PASS | A, 28.600 s, exact XY 296 and Pose 740, orientation layer. Indexed window contained 204 XY and 510 Pose observations | None |
| S07 · Pose | PASS | Central third applied, Shour 29/29 detected, Freke 0/29 extrapolated and no joint traces | None |
| S08 · Closing | PASS | Tactical View preserved the episode, candidate, clock and four compatible results | None |
| Workbench messaging | WARNING | No saved pin displays “catalog unavailable”. Earlier-listing warning persisted alongside valid load decisions | Match the active context against Load verification |
| Acquisition from current services | NOT VERIFIED | The local snapshot and receipts passed. GitHub master and Hub main can move. A clone contains no inputs | Require matching official revisions, LFS and Hub evidence. Stop on mismatch |
| Recalculating historical IDs through the UI alone | LIMITATION | [Margin representation changes the digest](../results-RC-001.md#why-the-historical-ids-differ). The default roster also differs | Use the existing Python contracts in the guide for exact IDs |
| Protected files and protocol | PASS | 347 files unchanged, including seven historical results and 38 protected code files. Both protocol validators passed | Keep the protocol unapproved and unfrozen |
| Scientific boundaries | PASS | Descriptive only, SCI-008 open, Unverified eligibility, D06 and D11 pending, D12–D14 unauthorized and five hypotheses NOT_EVALUATED | None |
| Public release contents | NOT VERIFIED | Local documentation changes only. Remote repository access and final contents were outside this check | Include the source and all linked documentation in any authorized release. Exclude data and caches |
| Publication and later phases | NOT APPLICABLE | Local documentation only. No publication, remote changes or later work authorized | Keep release actions separate |
