import hashlib
import io
from pathlib import Path
from types import SimpleNamespace
import pytest

from defensive_intelligence import tracking_download as td
from defensive_intelligence.catalog import local_path
from defensive_intelligence.provenance import provenance_history


@pytest.fixture
def transfer(catalog_fixture, monkeypatch):
    root, snapshot, _ = catalog_fixture
    tree = dict(snapshot['tree'], _source=snapshot['source'])
    content = b'{"frame":1,"period":1}\n' * 20
    pointer = (f'version https://git-lfs.github.com/spec/v1\noid sha256:{hashlib.sha256(content).hexdigest()}\nsize {len(content)}\n').encode()
    entry = next(x for x in tree['tree'] if x['path'].endswith('11_tracking_extrapolated.jsonl'))
    entry.update(sha=hashlib.sha1(f'blob {len(pointer)}\0'.encode()+pointer).hexdigest(), size=len(pointer))
    def response(data, length=None):
        result = io.BytesIO(data)
        result.headers = {} if length is None else {'Content-Length': str(length)}
        return result
    def open_url(request, **kwargs):
        return response(pointer if 'raw.githubusercontent.com' in request.full_url else content)
    monkeypatch.setattr(td, 'urlopen', open_url)
    return root, snapshot['manifest'], tree, content, pointer, response, open_url


def run(t, **kwargs):
    return td.download_tracking('11', t[1], t[2], t[0], allowed_match_ids={'11'}, confirmed=True, **kwargs)


def test_pinned_lfs_transfer_and_existing_preserved(transfer):
    source = td.resolve_tracking('11', transfer[1], transfer[2])
    assert '/'+('a'*40)+'/' in source['pointer_url']
    assert source['git_blob_sha1'] != source['expected']['sha256']
    assert 'git_blob_sha1' not in source['expected']
    path, report = run(transfer, prepared=source)
    assert path.read_bytes() == transfer[3] and report['status'] == 'PASS'
    assert report['observed']['sha256'] == source['git_lfs_oid_sha256']
    assert run(transfer)[1]['reused_existing']
    path.write_bytes(b'preexisting invalid original')
    with pytest.raises(td.DownloadError, match='preserved'): run(transfer)
    assert path.read_bytes() == b'preexisting invalid original'


@pytest.mark.parametrize('data', [b'', b'version unknown\n', b'a'*1024,
    b'version https://git-lfs.github.com/spec/v1\noid sha256:bad\nsize 12\n'])
def test_reject_bad_pointer(data):
    with pytest.raises(td.DownloadError): td.parse_pointer(data)


@pytest.mark.parametrize('failure', ['short', 'hash', 'oversize', 'length', 'interrupt', 'http'])
def test_transfer_failure_leaves_no_original(transfer, monkeypatch, failure):
    root, manifest, tree, content, pointer, response, original = transfer
    def faulty(request, **kw):
        if 'raw.githubusercontent.com' in request.full_url: return original(request)
        if failure == 'interrupt': raise KeyboardInterrupt()
        if failure == 'http': raise OSError('HTTP connection failed')
        data = {'short': content[:-1], 'hash': b'x'*len(content), 'oversize': content+b'x', 'length': content}[failure]
        return response(data, len(content)+1 if failure == 'length' else None)
    monkeypatch.setattr(td, 'urlopen', faulty)
    with pytest.raises((td.DownloadError, OSError, KeyboardInterrupt)): run(transfer)
    path = local_path('11','tracking',manifest,root)
    assert not path.exists() and not list(path.parent.glob('*.part'))
    assert provenance_history(path.relative_to(root).as_posix(), root)[-1]['validation_status'] == 'FAIL'


def test_atomic_publication_never_replaces_and_probe(tmp_path):
    td.probe_publication(tmp_path)
    partial, dest = tmp_path/'x.part', tmp_path/'original'
    partial.write_bytes(b'new'); dest.write_bytes(b'old')
    with pytest.raises(FileExistsError): td.publish_new(partial, dest)
    assert dest.read_bytes() == b'old' and partial.read_bytes() == b'new'


def test_fail_closed_when_atomic_unavailable(transfer, monkeypatch):
    def unavailable(*a): raise OSError('not supported')
    monkeypatch.setattr(td, 'probe_publication', unavailable)
    with pytest.raises(OSError): run(transfer)
    assert not local_path('11','tracking',transfer[1],transfer[0]).exists()


def test_space_and_authorization(transfer, monkeypatch):
    with pytest.raises(td.DownloadError, match='authorization'):
        td.download_tracking('11',transfer[1],transfer[2],transfer[0],allowed_match_ids={'22'},confirmed=True)
    monkeypatch.setattr(td.shutil,'disk_usage',lambda p: SimpleNamespace(free=1))
    with pytest.raises(td.DownloadError, match='space'): run(transfer)


def test_pointer_blob_mismatch_and_confirmation_change(transfer):
    source=td.resolve_tracking('11',transfer[1],transfer[2])
    source['expected']['size_bytes']+=1
    with pytest.raises(td.DownloadError,match='changed'): run(transfer,prepared=source)
    next(x for x in transfer[2]['tree'] if x['path'].endswith('11_tracking_extrapolated.jsonl'))['sha']='f'*40
    with pytest.raises(td.DownloadError,match='Pointer Git blob'): run(transfer)


def test_interruption_after_partial_write(transfer,monkeypatch):
    class Interrupted(io.BytesIO):
        headers={}
        calls=0
        def read(self,n):
            self.calls+=1
            if self.calls==2: raise KeyboardInterrupt()
            return super().read(min(n,10))
    original=transfer[-1]
    monkeypatch.setattr(td,'urlopen',lambda req,**kw: original(req) if 'raw.githubusercontent.com' in req.full_url else Interrupted(transfer[3]))
    with pytest.raises(KeyboardInterrupt): run(transfer)
    path=local_path('11','tracking',transfer[1],transfer[0])
    assert not path.exists() and not list(path.parent.glob('*.part'))
    assert provenance_history(path.relative_to(transfer[0]).as_posix(),transfer[0])[-1]['validation']['downloaded_bytes']==10


def test_destination_race_never_overwrites(transfer,monkeypatch):
    publish=td.publish_new
    monkeypatch.setattr(td,'probe_publication',lambda p:'synthetic probe')
    def race(partial,destination):
        destination.write_bytes(b'other process original')
        publish(partial,destination)
    monkeypatch.setattr(td,'publish_new',race)
    with pytest.raises(FileExistsError): run(transfer)
    assert local_path('11','tracking',transfer[1],transfer[0]).read_bytes()==b'other process original'
