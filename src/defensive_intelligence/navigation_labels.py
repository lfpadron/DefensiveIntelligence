"""UX-003 display-only navigation references; no I/O or Streamlit state."""

# Group -> (navigation ID, original option value, original visible label).
# Existing option values/order are deliberately owned by the UI, not this registry.
GROUPS = {
    'main_view': (
        ('F1', 'Data Quality Inspector', 'Data Quality Inspector'),
        ('F2', 'Match Replay, Body Pose & Tactical Explorer', 'Match Replay, Body Pose & Tactical Explorer'),
        ('F3', '3 · Defensive Intelligence', '3 · Defensive Intelligence'),
        ('NAV.4', 'Scientific Evaluation', 'Scientific Evaluation'),
    ),
    'quality_view': (
        ('F1.C', 'Match Catalog', 'Match Catalog'),
        ('F1.E', 'Data Explorer', 'Data Explorer'),
        ('F1.1', 'Data Integrity', 'Data Integrity'),
        ('F1.2', 'Tracking Quality', 'Tracking Quality'),
        ('F1.3', 'Contextual Quality', 'Contextual Quality'),
        ('F1.4', 'Body Pose Quality', 'Body Pose Quality'),
    ),
    'explorer_view': (
        ('F2.1', 'Match Replay — F2.1', 'Match Replay — F2.1'),
        ('F2.2', 'Body Pose Explorer — F2.2', 'Body Pose Explorer — F2.2'),
        ('F2.3', 'Tactical Episode Explorer — F2.3', 'Tactical Episode Explorer — F2.3'),
    ),
    'defensive_view': (
        ('F3.1', 'Defensive Shape — F3.1', 'Defensive Shape — F3.1'),
        ('F3.2', 'Defensive Breakdown — F3.2', 'Defensive Breakdown — F3.2'),
        ('F3.3', 'Defensive Recovery — F3.3', 'Defensive Recovery — F3.3'),
        ('F3.4', 'Defensive Readiness — F3.4', 'Defensive Readiness — F3.4'),
        ('F3.5A', 'Defensive Episode Intelligence — F3.5A', 'Defensive Episode Intelligence — F3.5A'),
        ('F3.5B', 'Tactical Workbench — F3.5B', 'Tactical Workbench — F3.5B'),
    ),
    'Pose view': (
        ('F2.2.1', 'Individual 3D', 'Player skeleton (3D)'),
        ('F2.2.2', 'Collective', 'Full pitch'),
        ('F2.2.3', 'Motion sequence', 'Player motion'),
    ),
    'Shape panel': tuple((f'F3.1.{i}', v, v) for i, v in enumerate(
        ('Spatial and temporal', 'Summary', 'Observation sensitivity', 'Context and quality', 'Exports'), 1)),
    'Breakdown panel': tuple((f'F3.2.{i}', v, v) for i, v in enumerate(
        ('Timeline and space', 'Evidence and quality', 'Context', 'Exports'), 1)),
    'Recovery panel': tuple((f'F3.3.{i}', v, v) for i, v in enumerate(
        ('Timeline and space', 'Metrics and quality', 'Frozen reference', 'Context', 'Exports'), 1)),
    'Readiness view': tuple((f'F3.4.{i}', v, v) for i, v in enumerate(
        ('Orientation map', 'Individual Body Pose', 'Timeline', 'Player comparison', 'Quality and sensitivity', 'Exports'), 1)),
    'Episode intelligence view': tuple((f'F3.5A.{i}', v, v) for i, v in enumerate(
        ('Overview', 'Shape', 'Breakdown', 'Recovery', 'Readiness', 'Observation Quality & Provenance'), 1)),
    'Fingerprint view': tuple((f'F3.5A.4.{i}', v, v) for i, v in enumerate(
        ('Recovery Magnitude', 'Recovery Timing', 'Stability', 'Observation Quality'), 1)),
    'Perspective': tuple((f'F3.5B.{i}', v, v) for i, v in enumerate(
        ('Tactical View', 'Orientation View', 'Regional Pose View', 'Individual Analysis'), 1)),
    'Analytics view': tuple((f'F3.5B.5.{i}', v, v) for i, v in enumerate(
        ('Contextual metric', 'Anatomy', 'Recovery Fingerprint', 'Readiness Matrix', 'Observation details'), 1)),
}

GROUP_PARENTS = {
    'main_view': None, 'quality_view': 'F1', 'explorer_view': 'F2', 'defensive_view': 'F3',
    'Pose view': 'F2.2', 'Shape panel': 'F3.1', 'Breakdown panel': 'F3.2',
    'Recovery panel': 'F3.3', 'Readiness view': 'F3.4', 'Episode intelligence view': 'F3.5A',
    'Fingerprint view': 'F3.5A.4', 'Perspective': 'F3.5B', 'Analytics view': 'F3.5B.5',
}

# Non-tab sections have their own stable references. Shared sections are listed once.
SECTIONS = {
    'SB.1': (None, 'Data settings'),
    'SB.2': (None, 'Selected match:'),
    'SB.3': (None, 'Resource settings'),
    'SB.4': (None, 'Sources and executed results'),
    'F1.C.1': ('F1.C', 'Catalog audit and eligibility'),
    'F1.E.1': ('F1.E', 'Available fields'),
    'F1.1.1': ('F1.1', 'File provenance'),
    'F1.2.1': ('F1.2', 'Apparent movement review thresholds'),
    'F1.2.2': ('F1.2', 'Timeline numerators and denominators'),
    'F1.3.1': ('F1.3', 'Verified input provenance and preservation'),
    'F1.3.2': ('F1.3', 'Dynamic Events Inspector'),
    'F1.3.3': ('F1.3', 'Phases of Play Inspector'),
    'F1.3.4': ('F1.3', 'Contextual issues and execution metrics'),
    'F1.4.1': ('F1.4', 'Body Pose provenance and validation'),
    'F1.4.2': ('F1.4', 'Body Pose / XY synchronization'),
    'F1.4.3': ('F1.4', 'Body Pose phase and event coverage'),
    'F1.4.4': ('F1.4', 'Anatomical consistency and issues'),
    'F2.M': ('F2', 'Key moments'),
    'F2.1.1': ('F2.1', 'Visual layers and players'),
    'F2.1.2': ('F2.1', 'Jump to original frame'),
    'F2.1.3': ('F2.1', 'Replay provenance and performance'),
    'F2.2.4': ('F2.2', 'Pose display and quality'),
    'F2.2.5': ('F2.2', 'Pose provenance and performance'),
    'F2.2.6': ('F2.2', 'Per-player availability and product differences'),
    'F2.3.1': ('F2.3', 'Derived Breakdown Candidates'),
    'F2.3.2': ('F2.3', 'Official SkillCorner Phases'),
    'F2.3.2.1': ('F2.3.2', 'Advanced filters (optional)'),
    'F2.3.3': ('F2.3', 'Episode Summary'),
    'F2.3.3.1': ('F2.3.3', 'Indicators, denominators and timeline details'),
    'F2.3.4': ('F2.3', 'Catalog provenance and performance'),
    'SH.XY': (None, 'Custom XY interval (one period)'),
    'F3.1.6': ('F3.1', 'Provenance, interval coverage and performance'),
    'F3.2.5': ('F3.2', 'Saved compatible breakdown analyses'),
    'F3.2.6': ('F3.2', 'Absolute thresholds by indicator'),
    'F3.2.7': ('F3.2', 'Executed analysis'),
    'F3.2.8': ('F3.2', 'Executed configuration, provenance and performance'),
    'F3.3.6': ('F3.3', 'Recovery provenance and performance'),
    'F3.4.7': ('F3.4', 'Explicit original frame anchor'),
    'F3.4.2.1': ('F3.4.2', 'Original joint inspection'),
    'F3.5A.7': ('F3.5A', 'Choose executed configurations'),
    'F3.5A.8': ('F3.5A', 'Key moments and original observations'),
    'F3.5A.9': ('F3.5A', 'Integrated exports and session measurements'),
    'F3.5A.6.1': ('F3.5A.6', 'Shape evidence'),
    'F3.5A.6.2': ('F3.5A.6', 'Breakdown evidence'),
    'F3.5A.6.3': ('F3.5A.6', 'Recovery evidence'),
    'F3.5A.6.4': ('F3.5A.6', 'Readiness evidence'),
    'F3.5B.5': ('F3.5B', 'Show contextual analytics'),
    'F3.5B.6': ('F3.5B', 'Player, region and visual layers'),
    'F3.5B.7': ('F3.5B', 'Observation quality'),
    'F3.5B.8': ('F3.5B', 'Workbench exports and measurements'),
}

# These labels participate in Streamlit's generated widget identity. Keep them
# unchanged; their reference belongs to the inventory, not a new keyed widget.
DOCUMENT_ONLY = frozenset({
    'F3.5A.9', 'F3.5A.6.1', 'F3.5A.6.2', 'F3.5A.6.3', 'F3.5A.6.4',
    'F3.5B.5', 'F3.5B.8',
})

_LABELS = {ident: text for rows in GROUPS.values() for ident, _, text in rows}
_LABELS.update({ident: text for ident, (_, text) in SECTIONS.items()})
# FIX-001 user-requested display cleanup; the original options/labels above stay
# available for identity checks and the historical before/after inventory.
_LABELS['F3'] = 'Defensive Intelligence'
_LABELS.update({ident: text.removesuffix(' — '+ident)
                for ident, _, text in GROUPS['defensive_view']})
_OPTIONS = {group: {value: ident for ident, value, _ in rows} for group, rows in GROUPS.items()}


def section_label(navigation_id: str, original_label: str | None = None) -> str:
    """Format an existing section without reading data or assigning state."""
    label = _LABELS[navigation_id] if original_label is None else original_label
    if navigation_id in DOCUMENT_ONLY:
        return label
    return f'{navigation_id} · {label}'


def format_navigation(group: str, value: str) -> str:
    """Return display text only; callers keep their original options and keys."""
    return section_label(_OPTIONS[group][value])
