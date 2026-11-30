import hashlib
import io
import json
import zipfile
from contextlib import nullcontext
from unittest.mock import patch
import pytest
from defensive_intelligence.pose_download import resolve_pose,download_pose
from defensive_intelligence.pose_io import validate_zip
from defensive_intelligence.download import DownloadError


def archive_bytes(member='11.jsonl',content=b'{}\n',compression=zipfile.ZIP_STORED):
    out=io.BytesIO()
    with zipfile.ZipFile(out,'w',compression=compression) as z:z.writestr(member,content)
    return out.getvalue()


@pytest.fixture
def transfer(tmp_path,monkeypatch):
    data=archive_bytes();sha=hashlib.sha256(data).hexdigest();rel='raw/11.jsonl.zip'
    manifest={'hf_dataset':'SkillCorner/opendata-bodypose','hf_revision':'main','matches':{'11':{'file':rel}},'files':{rel:{'size_bytes':len(data),'sha256':sha}}}
    raw=json.dumps(manifest).encode();tree={'_source':{'revision':'a'*40},'tree':[{'path':'data/bodypose/MANIFEST.json','sha':hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest()}]}
    info={'sha':'b'*40,'siblings':[{'rfilename':rel,'size':len(data),'lfs':{'size':len(data),'sha256':sha}}]}
    class Response(io.BytesIO):
        headers={}
    def response(request,**kwargs):
        url=request.full_url
        return Response(raw if 'raw.githubusercontent' in url else json.dumps(info).encode() if '/api/' in url else data)
    monkeypatch.setattr('defensive_intelligence.pose_download.urlopen',response)
    return tmp_path/'cache',manifest,tree,data,info


def test_manifest_resolved_to_immutable_hub_and_streamed_zip(transfer):
    root,m,t,data,_=transfer;source=resolve_pose('11',m,t)
    assert source['revision']=='b'*40 and '/main/' not in source['source_url']
    p,r=download_pose('11',m,t,root,allowed_match_ids={'11'},confirmed=True,prepared=source)
    assert p.read_bytes()==data and r['status']=='PASS' and r['zip']['crc_status']=='PASS'
    _,again=download_pose('11',m,t,root,allowed_match_ids={'11'},confirmed=True)
    assert again['reused_existing'] and not list(p.parent.glob('*.part'))


@pytest.mark.parametrize('field,value',[('size',1),('sha256','c'*64)])
def test_manifest_hub_mismatch_refused(transfer,field,value):
    root,m,t,_,info=transfer;info['siblings'][0]['lfs'][field]=value
    with pytest.raises(DownloadError,match='disagree'):resolve_pose('11',m,t)


def test_main_is_not_immutable(transfer):
    _,m,t,_,info=transfer;info['sha']='main'
    with pytest.raises(DownloadError,match='Immutable'):resolve_pose('11',m,t)


@pytest.mark.parametrize('confirmed,allowed',[(False,{'11'}),(True,set()),(True,{'22'})])
def test_explicit_authorization_required(transfer,confirmed,allowed):
    root,m,t,_,_=transfer
    with pytest.raises(DownloadError,match='authorization'):download_pose('11',m,t,root,allowed_match_ids=allowed,confirmed=confirmed)


@pytest.mark.parametrize('alter',['short','same_size_bad_hash','long','cancel'])
def test_failed_transfer_never_publishes_and_cleans_partial(transfer,alter):
    root,m,t,data,_=transfer;source=resolve_pose('11',m,t)
    bad=data[:-1] if alter=='short' else b'x'+data[1:] if alter=='same_size_bad_hash' else data+b'x' if alter=='long' else data
    response=io.BytesIO(bad);response.headers={}
    with patch('defensive_intelligence.pose_download.resolve_pose',return_value=source),patch('defensive_intelligence.pose_download.urlopen',return_value=response):
        with pytest.raises((DownloadError,InterruptedError)):
            download_pose('11',m,t,root,allowed_match_ids={'11'},confirmed=True,cancel=lambda:alter=='cancel')
    assert not list(root.rglob('*.zip')) and not list(root.rglob('*.part'))


def test_existing_corrupt_original_is_preserved(transfer):
    from defensive_intelligence.catalog import local_path
    root,m,t,_,_=transfer;p=local_path('11','pose',m,root);p.parent.mkdir(parents=True);p.write_bytes(b'original')
    with pytest.raises(DownloadError,match='preserved'):download_pose('11',m,t,root,allowed_match_ids={'11'},confirmed=True)
    assert p.read_bytes()==b'original'


def test_crc_corruption_rejected(tmp_path):
    data=bytearray(archive_bytes(content=b'hello world'));data[30+len('11.jsonl')]^=1
    p=tmp_path/'bad.zip';p.write_bytes(data)
    with pytest.raises(zipfile.BadZipFile):validate_zip(p,'11.jsonl',1000)


@pytest.mark.parametrize('members',[['wrong.jsonl'],['11.jsonl','extra.txt'],['11.jsonl','11.jsonl']])
def test_unexpected_or_ambiguous_members_rejected(tmp_path,members):
    p=tmp_path/'bad.zip'
    with pytest.warns(UserWarning,match='Duplicate name') if len(set(members))<len(members) else nullcontext():
        with zipfile.ZipFile(p,'w') as z:
            for m in members:z.writestr(m,b'{}')
    with pytest.raises(ValueError,match='members'):validate_zip(p,'11.jsonl',1000)


def test_decompression_limit_and_crc_complete_read(tmp_path):
    p=tmp_path/'compressed.zip';p.write_bytes(archive_bytes(content=b'x'*10000,compression=zipfile.ZIP_DEFLATED))
    with pytest.raises(ValueError,match='limit'):validate_zip(p,'11.jsonl',9999)
    assert validate_zip(p,'11.jsonl',10000)['read_bytes']==10000


def test_documented_appledouble_companion_is_bounded_and_crc_checked(tmp_path):
    p=tmp_path/'official-layout.zip'
    with zipfile.ZipFile(p,'w') as z:
        z.writestr('11.jsonl',b'{}\n');z.writestr('__MACOSX/._11.jsonl',b'metadata')
    report=validate_zip(p,'11.jsonl',1000)
    assert report['read_bytes']==3 and report['ancillary_metadata'][0]['crc_status']=='PASS'
    with zipfile.ZipFile(p,'w') as z:
        z.writestr('11.jsonl',b'{}');z.writestr('__MACOSX/._11.jsonl',b'x'*65537)
    with pytest.raises(ValueError,match='ancillary'):validate_zip(p,'11.jsonl',1000)


def test_prepared_source_changed_requires_new_review(transfer):
    root,m,t,_,_=transfer;source=resolve_pose('11',m,t);source['revision']='c'*40
    with pytest.raises(DownloadError,match='changed'):download_pose('11',m,t,root,allowed_match_ids={'11'},confirmed=True,prepared=source)


def test_insufficient_disk_space_stops_before_transfer(transfer):
    from types import SimpleNamespace
    root,m,t,_,_=transfer
    with patch('defensive_intelligence.pose_download.shutil.disk_usage',return_value=SimpleNamespace(free=0)):
        with pytest.raises(DownloadError,match='disk space'):download_pose('11',m,t,root,allowed_match_ids={'11'},confirmed=True)
    assert not list(root.rglob('*.zip'))


def test_connection_interruption_removes_only_own_partial(transfer):
    root,m,t,data,_=transfer;source=resolve_pose('11',m,t)
    class Interrupted(io.BytesIO):
        headers={}
        def read(self,n=-1):
            if self.tell():raise OSError('interrupted connection')
            return super().read(10)
    with patch('defensive_intelligence.pose_download.resolve_pose',return_value=source),patch('defensive_intelligence.pose_download.urlopen',return_value=Interrupted(data)):
        with pytest.raises(OSError,match='interrupted'):download_pose('11',m,t,root,allowed_match_ids={'11'},confirmed=True)
    assert not list(root.rglob('*.zip')) and not list(root.rglob('*.part'))
