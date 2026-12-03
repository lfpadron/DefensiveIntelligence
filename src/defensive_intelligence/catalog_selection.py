"""Discovery is not selection. Catalog pins bind identity AND content, never mtime."""
import json
import re
from pathlib import Path
from .artifact_contracts import checksum
from .episode_runtime import digest
from .shape_runtime import source_identity
from .episode_catalog import VERSION as CATALOG_VERSION


class AmbiguousCatalog(ValueError): pass


def discover(root, mid, sources=None):
    rows = []; issues = []
    for path in sorted((Path(root)/'derived'/'episode-catalog').glob('*/manifest.json')):
        try:
            if path.stat().st_size > 1024**2: raise ValueError('Oversize catalog manifest')
            receipt = json.loads(path.read_text(encoding='utf-8')); identity = receipt['identity']
            if str(identity['match_id']) != str(mid): continue
            if identity.get('version')!=CATALOG_VERSION: raise ValueError('Unsupported catalog version')
            key = digest(identity)
            if path.parent.name != key: raise ValueError('Catalog identity differs from folder')
            if not re.fullmatch('[a-f0-9]{64}', receipt['sha256']): raise ValueError('Invalid catalog checksum')
            if sources and any(any(identity['sources'].get(k, {}).get(f) != s.get(f) for f in ('sha256','revision')) for k,s in sources.items()):
                continue
            rows.append(dict(pin=key+':'+receipt['sha256'], identity=identity, sha256=receipt['sha256'], logical_path=path.parent.relative_to(root).as_posix()+'/catalog.json'))
        except (OSError, ValueError, KeyError, TypeError) as exc: issues.append(dict(catalog=path.parent.name, reason=str(exc)))
    return rows, issues


def select(root, mid, sources, pin=None):
    rows, issues = discover(root, mid, sources)
    if pin:
        rows = [r for r in rows if r['pin'] == pin]
        if len(rows) != 1: raise ValueError('Pinned catalog absent or incompatible; select an explicit compatible catalog')
    elif len(rows) > 1:
        raise AmbiguousCatalog('Multiple compatible catalogs. Select an explicit catalog pin in Resource settings.')
    if not rows: return None, dict(version='2.0.0', mode='official-phase-fallback', issues=issues)
    row = rows[0]; path = Path(root)/row['logical_path']
    if path.stat().st_size > 32*1024**2 or checksum(path) != row['sha256']: raise ValueError('Selected catalog checksum differs')
    data = json.loads(path.read_text(encoding='utf-8'))
    if str(data.get('match_id')) != str(mid): raise ValueError('Selected catalog match differs')
    receipt = dict(version='2.0.0', mode='explicit-pin' if pin else 'unique-compatible', pin=row['pin'],
        sources=source_identity(sources), catalog_identity=row['identity'], sha256=row['sha256'], logical_path=row['logical_path'])
    return data, dict(receipt, artifact_id=digest(receipt))
