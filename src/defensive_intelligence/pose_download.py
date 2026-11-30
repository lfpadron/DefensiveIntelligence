"""Manifest-bound, immutable-Hub, streaming Body Pose transfer with explicit consent."""
import hashlib
import json
from pathlib import PurePosixPath,Path
import os
import re
import shutil
import tempfile
import time
from urllib.parse import quote
from urllib.request import Request,urlopen

from .catalog import local_path,REPO
from .download import DownloadError
from .provenance import source_descriptor,record_event
from .quality import fingerprint,utc_now
from .tracking_download import publish_new,probe_publication,BLOCK_BYTES
from .pose_io import validate_zip

HF_DATASET='SkillCorner/opendata-bodypose'


def _json_url(url):
    with urlopen(Request(url,headers={'User-Agent':'DefensiveIntelligence/0.4'}),timeout=45) as response:
        data=response.read(2*1024**2+1)
    if len(data)>2*1024**2:raise DownloadError('Remote metadata exceeds limit')
    return json.loads(data),data


def resolve_pose(mid,manifest,tree):
    mid=str(mid);github_revision=tree.get('_source',{}).get('revision')
    if not re.fullmatch('[0-9a-f]{40}',github_revision or ''):
        raise DownloadError('Pinned GitHub manifest revision required')
    rel=manifest.get('matches',{}).get(mid,{}).get('file')
    if not rel or PurePosixPath(rel).is_absolute() or '..' in PurePosixPath(rel).parts or '\\' in rel or not rel.endswith('.jsonl.zip'):
        raise DownloadError('Match has no safe manifest Body Pose file')
    if manifest.get('hf_dataset')!=HF_DATASET:
        raise DownloadError('Only the official SkillCorner dataset is supported')
    expected=manifest.get('files',{}).get(rel,{})
    size,sha=expected.get('size_bytes'),expected.get('sha256')
    if type(size) is not int or size<=0 or not re.fullmatch('[0-9a-f]{64}',sha or ''):
        raise DownloadError('Manifest size and SHA-256 are required')
    manifest_path='data/bodypose/MANIFEST.json'
    upstream,raw=_json_url(f'https://raw.githubusercontent.com/{REPO}/{github_revision}/{manifest_path}')
    blob=hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()
    entry=next((x for x in tree.get('tree',[]) if x.get('path')==manifest_path),{})
    if blob!=entry.get('sha') or upstream!=manifest:
        raise DownloadError('Manifest differs from the pinned GitHub source')
    requested=manifest.get('hf_revision')
    if not isinstance(requested,str) or not requested:raise DownloadError('Missing Hub revision')
    info,_=_json_url(f'https://huggingface.co/api/datasets/{HF_DATASET}/revision/{quote(requested,safe="")}?blobs=true')
    revision=info.get('sha')
    if not re.fullmatch('[0-9a-f]{40}',revision or ''):raise DownloadError('Immutable Hub commit unavailable')
    matches=[x for x in info.get('siblings',[]) if x.get('rfilename')==rel]
    if len(matches)!=1:raise DownloadError('Manifest file missing or ambiguous on Hub')
    remote=matches[0];lfs=remote.get('lfs') or {}
    if remote.get('size')!=size or lfs.get('size')!=size or lfs.get('sha256')!=sha:
        raise DownloadError('GitHub manifest and Hub file integrity expectations disagree')
    source=source_descriptor(mid,'pose',manifest,tree)
    source.update(revision=revision,revision_type='commit',hf_requested_revision=requested,
                  manifest_git_blob_sha1=blob,hf_file_git_blob_sha1=remote.get('blobId'),
                  git_lfs_oid_sha256=sha,expected={'size_bytes':size,'sha256':sha},
                  source_url=f'https://huggingface.co/datasets/{HF_DATASET}/resolve/{revision}/{rel}',
                  zip_member=PurePosixPath(rel).name[:-4])
    return source


def download_pose(mid,manifest,tree,root,*,allowed_match_ids,confirmed,prepared=None,
                  max_uncompressed_bytes=8*1024**3,progress=None,cancel=None):
    if not confirmed or str(mid) not in {str(x) for x in allowed_match_ids}:
        raise DownloadError('Explicit match authorization and confirmation required')
    source=resolve_pose(mid,manifest,tree)
    if prepared is not None and source!=prepared:
        raise DownloadError('Prepared source changed; prepare and confirm again')
    destination=local_path(str(mid),'pose',manifest,root)
    relative=destination.relative_to(root.resolve()).as_posix();expected=source['expected']
    report={'status':'FAIL','scope':'body_pose_download_integrity','expected':expected,
            'source':source,'observed':{},'download_seconds':0.0,'validation_seconds':0.0,'downloaded_bytes':0}
    partial=None;published=False
    try:
        if destination.exists():
            started=time.perf_counter();report['observed']=fingerprint(destination)
            if any(report['observed'][k]!=v for k,v in expected.items()):
                raise DownloadError('Existing original differs; preserved without replacement')
            report['zip']=validate_zip(destination,source['zip_member'],max_uncompressed_bytes,cancel=cancel)
            report.update(status='PASS',reused_existing=True,validation_seconds=time.perf_counter()-started)
            record_event(relative,root,source,report,event='inspection');return destination,report
        report['publication_method']=probe_publication(destination.parent)
        reserve=max(16*BLOCK_BYTES,expected['size_bytes']//20)
        free=shutil.disk_usage(destination.parent).free
        report.update(free_bytes_before=free,reserved_bytes=reserve)
        if free<expected['size_bytes']+reserve:raise DownloadError('Insufficient disk space')
        with tempfile.NamedTemporaryFile(mode='wb',prefix=destination.name+'.',suffix='.part',dir=destination.parent,delete=False) as target:
            partial=Path(target.name);started=time.perf_counter();digest=hashlib.sha256()
            with urlopen(Request(source['source_url'],headers={'User-Agent':'DefensiveIntelligence/0.4'}),timeout=90) as response:
                length=response.headers.get('Content-Length')
                if length is not None and int(length)!=expected['size_bytes']:
                    raise DownloadError('HTTP Content-Length differs from manifest')
                while block:=response.read(min(BLOCK_BYTES,expected['size_bytes']-report['downloaded_bytes']+1)):
                    if cancel and cancel():raise InterruptedError('Download cancelled')
                    report['downloaded_bytes']+=len(block)
                    if report['downloaded_bytes']>expected['size_bytes']:raise DownloadError('Transfer exceeds manifest size')
                    target.write(block);digest.update(block)
                    if progress:progress('download',report['downloaded_bytes'],expected['size_bytes'])
            target.flush();os.fsync(target.fileno())
        report['download_seconds']=time.perf_counter()-started
        if report['downloaded_bytes']!=expected['size_bytes'] or digest.hexdigest()!=expected['sha256']:
            raise DownloadError('Incomplete transfer or SHA-256 mismatch')
        started=time.perf_counter();report['observed']=fingerprint(partial)
        if any(report['observed'][k]!=v for k,v in expected.items()):raise DownloadError('Stored temporary integrity mismatch')
        callback=(lambda n,total:progress('validate_zip',n,total)) if progress else None
        report['zip']=validate_zip(partial,source['zip_member'],max_uncompressed_bytes,callback,cancel)
        report['validation_seconds']=time.perf_counter()-started
        if cancel and cancel():raise InterruptedError('Publication cancelled')
        publish_new(partial,destination);published=True;report['status']='PASS'
        record_event(relative,root,source,report,event='download',downloaded_at_utc=utc_now())
        return destination,report
    except BaseException as exc:
        report.update(error=f'{type(exc).__name__}: {exc}',published=published)
        try:record_event(relative,root,source,report,event='download_rejected',stored=published)
        except OSError:pass
        raise
    finally:
        if partial is not None:partial.unlink(missing_ok=True)
