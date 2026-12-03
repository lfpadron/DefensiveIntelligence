"""Portable v2 references; runtime paths never participate in artifact identity."""
from dataclasses import asdict, dataclass
import hashlib
import json
from pathlib import Path, PurePosixPath
from .episode_runtime import digest


def checksum(path):
    with Path(path).open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


@dataclass(frozen=True)
class ArtifactReference:
    artifact_id: str
    sha256: str
    logical_path: str
    provenance: dict
    version: str = '2.0.0'

    def resolve(self, root):
        identity=dict(version=self.version,sha256=self.sha256,logical_path=self.logical_path,provenance=self.provenance)
        if self.version!='2.0.0' or digest(identity)!=self.artifact_id: raise ValueError('Artifact identity differs')
        relative = PurePosixPath(self.logical_path)
        if relative.is_absolute() or '..' in relative.parts or ':' in self.logical_path or '\\' in self.logical_path:
            raise ValueError('Artifact reference must be relative to the configured data root')
        path = (Path(root)/relative).resolve()
        if not path.is_relative_to(Path(root).resolve()): raise ValueError('Artifact escapes data root')
        if checksum(path) != self.sha256: raise ValueError('Artifact checksum differs')
        return path

    def plain(self): return asdict(self)


def reference(path, root, provenance):
    logical = Path(path).resolve().relative_to(Path(root).resolve()).as_posix()
    sha = checksum(path)
    identity = dict(version='2.0.0', sha256=sha, logical_path=logical, provenance=provenance)
    return ArtifactReference(digest(identity), sha, logical, provenance)


def portable_payload(value, root):
    """Copy only containers, preserving every scalar except resolved filesystem locations.

    Legacy payloads are never rewritten. Unknown absolute locations fail closed.
    """
    if isinstance(value, dict): return {k: portable_payload(v, root) for k,v in value.items()}
    if isinstance(value, (list, tuple)): return [portable_payload(v, root) for v in value]
    if isinstance(value, str) and (Path(value).is_absolute() or (len(value)>2 and value[1:3] in (':/', ':\\'))):
        path = Path(value).resolve()
        if not path.is_relative_to(Path(root).resolve()): raise ValueError('Unresolved legacy filesystem location')
        return dict(root='DATA', logical_path=path.relative_to(Path(root).resolve()).as_posix())
    return value


def portable_artifact(result, root):
    payload = portable_payload(result, root)
    identity = dict(version='2.0.0', scientific_identity=result['cache_key'], representation='portable', payload_sha256=digest(payload))
    return dict(identity=identity, artifact_id=digest(identity), payload=payload,
                semantics='New representation; historical identity and bytes remain unchanged')


def export_portable(result, root, destination=None):
    from .catalog import write_json_atomic
    artifact = portable_artifact(result, root)
    folder = Path(destination or root)/'derived'/'portable-artifacts'/artifact['artifact_id']
    folder.mkdir(parents=True, exist_ok=True)
    path = folder/'artifact.json'
    if not path.exists(): write_json_atomic(path, artifact)
    elif json.loads(path.read_text(encoding='utf-8')) != artifact: raise ValueError('Existing artifact differs')
    return reference(path, root, result['identity'])
