# Tactical episode catalogue — F2.3

The unit is one original `phases_of_play` CSV row, not separate attacking and
defending episodes. Source row ordinal disambiguates the catalogue identifier
`match:pPERIOD:phaseINDEX:rowORDINAL`. Duplicate period/phase IDs remain visible
with a warning; handoff is disabled because the shared contract cannot identify
them uniquely. Invalid intervals also remain visible. Categories are discovered
from the source. Unknown/new categories are never renamed or discarded.

The eight quick filters are descriptive subsets of official defensive categories:
Defensive transitions; Defending quick breaks; Transitions & quick breaks;
Defensive blocks; High block; Medium block; Low block; All tactical phases.
The first visit to each match defaults to Defensive transitions. A zero-result
filter stays empty. Counts beside quick filters describe the full catalogue;
the result count reflects the intersection with advanced filters.

Advanced filters combine defender, period, original defensive/offensive category,
duration, XY/detection/ball/pose coverage, ball/pose/EPV/pressure availability and
descriptive QC status. Numeric ranges require an explicit checkbox and an
independent include-unknown choice. Fractions use 0..1. Measured zero is numeric;
unknown is null. No QC threshold is active initially and none claims scientific
sufficiency. Reset restores these defaults without altering source data.

The table displays 10, 25 or 50 rows per page. Sorting includes period-safe
chronology, duration, XY/detection/pose coverage and phase ID. Unknown sort values
remain last even in descending order. Previous/Next uses the entire filtered,
sorted set, not just the visible page. It stops at the ends, without wrapping.

## Inputs, lifetime and cache

`episode_catalog.py` performs pure joins; `episode_quality.py` adapts historical
aggregates; `episode_filters.py` handles pure queries; `episode_runtime.py` owns
verified local inputs and indexed access; `tactical_ui.py` renders one active
view; `episode_exports.py` produces bounded descriptive files.

Opening explicitly verifies already-local sources once (streaming fingerprints,
not archive decompression or quality reanalysis). Metadata/phases are required;
events, tracking and pose are optional. F1.3/F1.4 reports require matching source
hashes, revisions, supported analyzer version, exact completion, unchanged-input
receipt, matching row identity/configuration and table checksums. If any original
input required by a report is missing, that report is not used as current evidence.
This conservative policy can leave indicators unknown even when an old report exists.

F1.2 source-wide counts/issues are referenced separately. Its legacy manifest did
not certify report output checksums historically; the hash is captured now and
labelled accordingly. Its global counters are never assigned to individual phases.

`derived/episode-catalog/<identity>/` resides under the external data root. Identity
includes source hashes/revisions, report hashes/configuration, source/cache
availability, catalogue version and adapter implementation hashes. The JSON has
its own checksum and an atomic manifest. Corrupt derivatives may be rebuilt from
the small inputs/reports; original indexes and archives are never rebuilt by F2.3.
Ordinary filter/selection/navigation runs use memory and unchanged file stamps.
Explicit reopen revalidates hashes. Input mutation requires a fresh open.

Selected timelines reuse whole original aggregate bins overlapping the requested
interval, retaining original resolution and counts. They show official phase
endpoints, original dynamic-event starts, EPV/pressure cohort availability and
F1.3 temporal conflicts. No bin is apportioned to a clipped phase or interpolated.
Unplotted/unavailable information is labelled; it is not evidence of absence.
No OBE coordinates or inferred tactical importance are used.

## Exports

`Prepare episode exports` writes `catalog.csv`, `filtered-catalog.csv`,
`selected-episode.json`, `filters.json`, `selection.json`, `provenance.json` and
`manifest.json` below `derived/episode-exports/`. Filter/selection/margin changes
hide stale downloads until prepared again. CSV cells carry source hashes,
catalogue identity, origins and denominator definitions. Empty cells/JSON null
are unknown, not zeros. Summary/provenance preserve report scopes and source-wide
issues. Formula-leading source strings are escaped in CSV. No original frame
payloads or all-player joint sequences are exported by this module.
