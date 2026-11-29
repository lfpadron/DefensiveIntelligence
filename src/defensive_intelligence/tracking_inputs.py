"""Resolve local inputs without downloading or relabelling unverified metadata."""
import json
from .catalog import local_path
from .provenance import inspection_source
from .quality import fingerprint


def load_tracking_inputs(mid, manifest, tree, root):
    path = local_path(mid, 'tracking', manifest, root)
    metadata_path = local_path(mid, 'match', manifest, root)
    if not path.is_file() or not metadata_path.is_file():
        raise ValueError('Tracking and match metadata must be local')
    if metadata_path.stat().st_size > 16 * 1024 * 1024:
        raise ValueError('Metadata exceeds the 16 MiB JSON limit')
    source = inspection_source(mid, 'tracking', manifest, tree, root)
    metadata_source = inspection_source(mid, 'match', manifest, tree, root)
    if source.get('revision') != metadata_source.get('revision'):
        raise ValueError('Tracking and metadata source revisions differ')
    before = fingerprint(metadata_path)
    for key, expected in metadata_source.get('expected', {}).items():
        if key in before and before[key] != expected:
            raise ValueError('Match metadata failed expected integrity; original preserved')
    metadata = json.loads(metadata_path.read_text(encoding='utf-8'))
    if str(metadata.get('id')) != str(mid):
        raise ValueError('Metadata match ID differs from selected match')
    if fingerprint(metadata_path) != before:
        raise ValueError('Metadata changed while being read')
    return path, metadata, source, dict(metadata_source, **before)
