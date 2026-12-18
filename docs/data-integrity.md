# Data provenance and integrity — F1.1

## Boundaries

The only dataset is SkillCorner Open Data. The app uses public, unauthenticated official endpoints. It does not send source files or data to an analysis service. Inspection code is independent of Streamlit and performs no network operations.

All original assets, provenance events and catalog caches live under `DI_DATA_DIR` or the default external cache `~/.cache/defensive-intelligence`. The code repository contains no downloaded dataset. Temporary test data is synthetic and created outside the project by pytest.

## Interactive downloads

Select a match in **F1 · Data Quality Inspector**. **SB.1 · Data settings** shows the external cache. A directory inside the project is rejected. Use the following controls for missing files.

| View | File and steps |
|---|---|
| F1.E · Data Explorer | Choose **Dataset to inspect** and download **Match metadata**, **Phases of play**, and **Body Pose (sample)** separately. Only the official sample match has that sample. |
| F1.2 · Tracking Quality | **Prepare XY download** verifies the commit-pinned Git LFS pointer. Review the content size and SHA-256, then choose **Download XY**. |
| F1.3 · Contextual Quality | Select **Download contextual events CSV**. The same confirmation and restrictions apply to Dynamic events in F1.E. |
| F1.4 · Body Pose Quality | With the four match inputs and official sample local, select **sample** and run **Analyze Body Pose quality**. When it passes the sample gate, use **Prepare Body Pose download** and **Download Body Pose**. |

**Prepare** retrieves only source metadata. **Confirm download** shows the match and teams, file, size, official repository, revision, and external destination. **Download size unknown** means the catalog supplies no size. **Cancel**, Esc, the close button, and a click outside dismiss the request without transferring a file. Choose **Confirm** once to acquire only the displayed file. A change of match, dataset, view, destination, or source invalidates the review. Catalog refresh is a separate metadata operation.

For the reference episode, compare both immutable revisions with the [README](../README.md#data-and-reproducibility) before proceeding. Stop if either differs. A legacy catalog without a pinned commit needs a successful refresh for new interactive downloads. Refresh can change revisions. Preserve a prepared snapshot when reproducing a previous result. Live availability remains unverified.

### Optional match restrictions

Ordinary users can leave all three variables unset. Administrators can restrict interactive acquisition using comma-separated match IDs. Leading and trailing spaces are ignored. An explicitly empty list permits no matches. A listed ID still requires confirmation. Local inspection is independent of these lists.

- `DI_TRACKING_MATCH_IDS` covers XY.
- `DI_CONTEXT_MATCH_IDS` covers the events CSV in both views.
- `DI_POSE_MATCH_IDS` covers the full archive. The official sample keeps its manifest-based availability.

These settings have always applied to the interface. The existing command-line flags (`--download-confirmed` for tracking and Pose, `--download-events-confirmed` for context) and programmatic authorization arguments are unchanged. UI confirmation does not set environment variables or grant reusable permission to scripts.

### Integrity and recovery

- An approved sample is valid in the same session for that match, catalog revision and local inputs. Loading a report alone does not approve a sample. After a change, verify the five inputs and repeat the sample check. The full ZIP still requires the official manifest, an immutable Hub commit, matching size and SHA-256, member and CRC checks, and the existing decompression limit.
- Free space is checked before the dialog and again at transfer. XY and full Pose reserve the larger of 16 MiB or 5% in addition to the file. Small assets temporarily need two copies. If the catalog omits the size, the check budgets two 20 MiB limits. This budget is independent of the displayed download size.
- The app checks the saved catalog again on confirmation. Large transfers also resolve the source again and reject any difference. An exclusive `.download.lock` directory beside the destination prevents simultaneous interactive transfers, including from another app session using that cache. An abrupt process exit can leave a lock. Check for a running transfer before investigating a stale lock. The app leaves preexisting files and locks alone.
- After a failure, inspect the message and **F1.1 · Data Integrity**. Inspect existing files there too. A presence indicator does not certify integrity. Keep the original and its provenance together. A successful transfer alone does not establish a record count.

See the [clean-install acceptance procedure](ux-005-manual-acceptance.md).

## Catalog snapshots and revisions

An online refresh resolves `SkillCorner/opendata`'s `master` reference to a Git commit. The three documents (matches, Body Pose manifest, recursive Git tree) are fetched at that commit, validated and published together as `metadata/catalog.json`. A failed/partial refresh preserves the previous snapshot; mixed revisions are not published. A truncated Git tree cannot establish complete availability.

`source.revision` is the **commit SHA**. The tree document's `sha` is a **Git tree object**, not a commit and not a file checksum. F0's three separate metadata files remain untouched; their revision is unknown until a new online refresh succeeds. Download URLs are pinned when the snapshot provides a commit.

## Provenance records

Records are separate JSON files under `provenance/<hash-of-relative-path>/<event-id>.json`. Each event has a unique ID and is written atomically. Existing events are not rewritten; the raw asset is not touched by inspection. These local records are an audit trail, not a signed/tamper-proof ledger.

| Field | Meaning |
|---|---|
| `schema_version`, `event_id` | Format version and unique event identifier |
| `event` | `download`, `inspection`, `observed_existing`, or `rejected_download` |
| `recorded_at_utc` | UTC time at which this provenance event was recorded |
| `downloaded_at_utc` | Actual completion time for a new successful transfer; otherwise null |
| `source_role` | `download_receipt` for the original transfer; otherwise `validation_reference` |
| `storage_relative_path` | POSIX-style path relative to the external cache, without personal paths |
| `stored` | Whether an original exists following this event; rejected transfers are false |
| `source.match_id`, `source.kind` | Asset identification, discovered from the catalog/manifest |
| `source.source_url`, `source.repository` | Official source URL and repository identifier |
| `source.revision`, `source.revision_type` | Commit when available; otherwise explicitly unknown or a manifest reference |
| `source.manifest_revision` | Git commit from which the manifest was obtained |
| `source.git_blob_sha1` | Blob ID in the Git tree; may identify an LFS pointer rather than the actual object |
| `source.git_lfs_oid_sha256` | LFS content OID when available; unknown in ordinary tree metadata |
| `expected` | Trusted size and available checksum/record-count expectations |
| `observed` | Measured byte count, content SHA-256 and Git Blob SHA-1 when computed |
| `validation_status`, `validation` | State, scope and individual checks actually performed |

Inspection reuses an original download receipt's source, so refreshing the catalog cannot silently redefine the asset's expected checksum. An old F0 file without a receipt is compared with the current catalog as a **validation reference**. Even if its bytes match, the app does not claim to know its original download date or revision.

A download receipt's initial validation scope is `download_integrity` (transfer length and available hashes). Its `format` check remains `NOT_EVALUATED` until an inspection event parses the file. Later events do not fabricate a new download timestamp. Consult the original `download` event for that timestamp.

## Three different identifiers

- Content SHA-256: `SHA256(file_bytes)`; used for an observed fingerprint and comparisons only when an expected content digest is available.
- Git Blob SHA-1: `SHA1(b"blob " + ascii(byte_length) + b"\0" + file_bytes)` for this repository's Git object format. It is never compared to a raw content SHA-256.
- Git LFS OID: the `oid sha256:...` in a pointer identifies the **missing object's content**. A Git tree's SHA/size may describe the small pointer instead; the downloader/inspector must not mistake that for the full content's expected size/hash.

The inspector detects pointer prefixes in any supported extension, records an available LFS OID and size, and fails content validation because the original object is unresolved. It does not retrieve the full LFS object. When no expected content digest exists, `sha256` is `NOT_EVALUATED` even though the observed SHA-256 is recorded. A matching Git Blob is an independent completed integrity check.

## Quality states and counts

| State | Meaning |
|---|---|
| `PASS` | This specific check completed and satisfied its criterion |
| `WARNING` | An observation needs interpretation, such as legitimate null/empty values or a partial alongside an original |
| `FAIL` | A definite failure, e.g. wrong hash/size, unresolved pointer, malformed structure, empty bytes or broken compression |
| `NOT_EVALUATED` | The file is absent, an expectation is unavailable, the format is unsupported, or the scan did not complete |
| `NOT_APPLICABLE` | The check has no meaning for this asset, such as compression on a plain CSV |

Summary precedence is failure, warning, then completed checks. An otherwise successful inspection with format not evaluated stays `NOT_EVALUATED`. A `PASS` is not a certificate of domain validity: some hash checks may still be unverified.

- CSV records exclude the header; quoted multiline cells are supported. Empty/duplicate headers, mismatched row widths and quote-parser errors fail validation.
- JSON records are top-level array elements, object keys, or one scalar. Ordinary JSON is parsed completely only below the 16 MiB safety ceiling.
- JSONL records are nonblank object lines. A malformed line is recorded and later lines are still inspected. Scalars and non-standard NaN/Infinity constants are rejected.
- `records_seen`, `valid_records` and `malformed_records` describe the observed portion. `records` is set only when parsing completes without malformed records, with `count_exact=true`. A preview never implies a full CSV/JSONL count, even if no problem was seen.
- Plain JSON may have an exact count in preview mode because the whole bounded document was actually parsed.
- The manifest's sample frame count, when available, is compared only after an exact count. It is not used as an observed count.
- Nulls, blank strings and empty lists/objects are counted recursively. Array positions use `[]` in field paths. These counts describe values, not player quality or tactical conclusions.
- A file changed during inspection invalidates the count and produces `FAIL`. Expected checksum mismatches do not alter the original.

## Containers, limits and incomplete files

GZIP and ZIP are streamed; archives are never extracted. ZIP currently requires exactly one non-directory JSON, JSONL or CSV payload. Full scans read to EOF and verify container CRC/trailers. A preview does not certify those trailers or an unread tail. Unsupported extensions remain unverified.

A 0-byte file fails. A missing file is not evaluated. An orphan `.part` produces a warning with the original still not evaluated. A selected `.part` itself fails as incomplete. Malformed/truncated streams, expected length mismatches, CRC failures and hash mismatches fail. A syntactically valid truncation cannot be detected reliably without external expectations; no stronger claim is made.

Limits: small downloads 20 MiB; ordinary JSON 16 MiB; streamed line 8 Mi characters; stored detailed issues 20; null/empty field paths 1,000 per category; nested statistics depth 64. Reaching a parse limit prevents certification; limiting only detailed field statistics is disclosed as a warning. CSV uses Python's configured field-size ceiling. Full scans are synchronous and can take time. No performance claim for multi-GB assets has been tested.

## Exports

JSON preserves the complete quality result. CSV contains one row per check, overall status, identity, counts and JSON-encoded cells for source, expected/observed integrity, field statistics and issues. CSV uses UTF-8 BOM. Neither format modifies originals. Download button contents are tested by Streamlit AppTest; the F1.1 report states what was and was not exercised in a browser.

## Catalog audit

The catalog's live membership is distinct from competition eligibility. The default configuration has no confirmed/excluded IDs, so every match is `Unverified`. Explicit `Confirmed`/`Excluded` entries require an evidence reference. Evidence is supplied and reviewed by a human; the application does not decide its authority.

`not_started_with_data` means original status `not_started` plus at least one available play-data asset (tracking, events, phases, pose or pose sample). Match metadata alone does not trigger it. This warning never changes original status or eligibility. IDs and dates are not hardcoded into the rule.
