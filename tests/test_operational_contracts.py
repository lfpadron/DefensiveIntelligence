from dataclasses import replace
import json
import os
from pathlib import Path
import shutil
from types import SimpleNamespace
import pytest
from defensive_intelligence.artifact_contracts import reference,portable_artifact,ArtifactReference
from defensive_intelligence.catalog_selection import discover,select,AmbiguousCatalog
from defensive_intelligence.episode_runtime import digest
from defensive_intelligence.operational_profiles import PROFILES,BoundedCache,profile,bound_runtime
from defensive_intelligence.incremental_task import TaskIdentity,Checkpoint
from defensive_intelligence.session_resources import release_session,maintain_session


def catalog(root,n):
    identity=dict(match_id='fixture',version='1.0.0',variant=n,sources={'tracking':{'sha256':'source','revision':'revision'}})
    folder=root/'derived'/'episode-catalog'/digest(identity);folder.mkdir(parents=True)
    path=folder/'catalog.json';path.write_text(json.dumps(dict(match_id='fixture',episodes=[n])),encoding='utf-8')
    from defensive_intelligence.artifact_contracts import checksum
    sha=checksum(path);(folder/'manifest.json').write_text(json.dumps(dict(identity=identity,sha256=sha)),encoding='utf-8')
    return digest(identity)+':'+sha,path


def test_catalog_discovery_is_not_selection(tmp_path):
    a,_=catalog(tmp_path,1);b,_=catalog(tmp_path,2)
    assert len(discover(tmp_path,'fixture')[0])==2
    with pytest.raises(AmbiguousCatalog):select(tmp_path,'fixture',{})
    assert select(tmp_path,'fixture',{},a)[0]['episodes']==[1]
    assert select(tmp_path,'fixture',{},b)[0]['episodes']==[2]


def test_catalog_mtime_order_independent(tmp_path):
    a,p=catalog(tmp_path,1);b,q=catalog(tmp_path,2)
    before=select(tmp_path,'fixture',{},a)
    os.utime(p,(1,1));os.utime(q,(999999,999999))
    assert select(tmp_path,'fixture',{},a)==before
    with pytest.raises(AmbiguousCatalog):select(tmp_path,'fixture',{})


@pytest.mark.parametrize('case',['absent','checksum','source','identity','version'])
def test_catalog_rejects_bad_pin(tmp_path,case):
    pin,path=catalog(tmp_path,1);sources={}
    if case=='absent':pin='0'*64+':'+pin[65:]
    if case=='checksum':path.write_text('{}',encoding='utf-8')
    if case=='source':sources={'tracking':{'sha256':'different'}}
    if case=='identity':
        m=path.parent/'manifest.json';data=json.loads(m.read_text());data['identity']['version']='tampered';m.write_text(json.dumps(data))
    if case=='version':
        m=path.parent/'manifest.json';data=json.loads(m.read_text());data['identity']['version']='future';m.write_text(json.dumps(data))
    with pytest.raises(ValueError):select(tmp_path,'fixture',sources,pin)


def test_absent_catalog_has_explicit_fallback(tmp_path):
    data,receipt=select(tmp_path,'fixture',{})
    assert data is None and receipt['mode']=='official-phase-fallback'


def test_portable_reference_relocated_roots_and_identity(tmp_path):
    a=tmp_path/'first';b=tmp_path/'second';a.mkdir();b.mkdir()
    p=a/'result.json';p.write_text('evidence');shutil.copyfile(p,b/p.name)
    ref=reference(p,a,{'revision':'explicit'})
    assert ref.resolve(a).read_bytes()==ref.resolve(b).read_bytes()
    assert reference(b/p.name,b,ref.provenance)==ref
    (b/p.name).write_text('tampered')
    with pytest.raises(ValueError):ref.resolve(b)


@pytest.mark.parametrize('bad',['../outside','/outside','C:/personal/path','folder\\path'])
def test_unsafe_logical_reference(tmp_path,bad):
    with pytest.raises(ValueError):ArtifactReference('bad','bad',bad,{}).resolve(tmp_path)


def test_portable_new_identity_does_not_mutate_legacy(tmp_path):
    p=tmp_path/'derived'/'qc';p.mkdir(parents=True)
    legacy=dict(cache_key='scientific',quality_reference={'folder':str(p)},summary={'value':None})
    before=json.dumps(legacy);portable=portable_artifact(legacy,tmp_path)
    assert json.dumps(legacy)==before
    assert portable['payload']['quality_reference']['folder']==dict(root='DATA',logical_path='derived/qc')
    assert portable['identity']['scientific_identity']=='scientific' and portable['artifact_id']!='scientific'
    assert str(tmp_path) not in json.dumps(portable)


@pytest.mark.parametrize('name',list(PROFILES))
def test_profiles_bound_only_operational_resources(name):
    p=profile(name);xy=SimpleNamespace(cache=BoundedCache(1000,((n,n) for n in range(700))))
    engine=SimpleNamespace(xy=xy,results={n:n for n in range(5)})
    bound_runtime(engine,name)
    assert len(xy.cache)<=p.xy_records and len(engine.results)<=p.results
    assert p.scientific_workers==1 and p.preload is False


def test_cache_eviction_and_hits():
    c=BoundedCache(2);c['a']=1;c['b']=2;assert c.get('a')==1;c['c']=3
    assert list(c)==['a','c'] and c.get('b') is None and c.evictions==1 and c.hits==1
    with pytest.raises(ValueError):profile('magic')


def task():return TaskIdentity('fixture',{'period':1},{'threshold':.2},{'revision':'x'},{'engine':'hash'})


def test_checkpoint_cancel_resume_reuse(tmp_path):
    path=tmp_path/'result';path.write_text('evidence');ref=reference(path,tmp_path,{})
    job=Checkpoint(tmp_path,task());assert job.start();assert job.commit_step('shape',ref)
    job.cancel();assert not job.commit_step('recovery',ref)
    resumed=Checkpoint(tmp_path,task());assert resumed.data['state']=='CANCELLED'
    assert resumed.start() and resumed.data['completed']['shape']==ref.plain()
    assert resumed.commit_step('recovery',ref);resumed.complete(['shape','recovery'])
    assert not Checkpoint(tmp_path,task()).start()


def test_checkpoint_tamper_and_incompatible_task(tmp_path):
    path=tmp_path/'result';path.write_text('evidence');job=Checkpoint(tmp_path,task());job.start()
    job.commit_step('shape',reference(path,tmp_path,{}));path.write_text('different')
    with pytest.raises(ValueError):Checkpoint(tmp_path,task())
    changed=replace(task(),scientific_configuration={'threshold':.3})
    assert changed.key!=task().key and Checkpoint(tmp_path,changed).data['state']=='PENDING'


def test_checkpoint_error_and_required_steps(tmp_path):
    job=Checkpoint(tmp_path,task());job.start()
    with pytest.raises(ValueError):job.complete(['required'])
    job.fail('step','fixture failure');assert Checkpoint(tmp_path,task()).data['errors']==[{'stage':'step','message':'fixture failure'}]


def test_checkpoint_external_cancellation_before_completion(tmp_path):
    first=Checkpoint(tmp_path,task());first.start();second=Checkpoint(tmp_path,task());second.cancel()
    first.complete([]);assert first.data['state']=='CANCELLED'


def test_checkpoint_storage_root_separate_from_artifact_root(tmp_path):
    data=tmp_path/'data';data.mkdir();runs=tmp_path/'runs';p=data/'result';p.write_text('result')
    first=Checkpoint(data,task(),checkpoint_root=runs);first.start();first.commit_step('result',reference(p,data,{}));first.cancel()
    resumed=Checkpoint(data,task(),checkpoint_root=runs)
    assert resumed.data['state']=='RUNNING' and resumed.data['cancellation_requested']
    resumed.start();resumed.complete(['result']);assert not Checkpoint(data,task(),checkpoint_root=runs).start()


def test_artifact_identity_cannot_be_relabelled(tmp_path):
    p=tmp_path/'a';p.write_text('data');ref=reference(p,tmp_path,{})
    with pytest.raises(ValueError,match='identity'):replace(ref,artifact_id='wrong').resolve(tmp_path)


def test_release_drops_all_runtime_aliases_without_gc_loop():
    import weakref
    class Runtime: pass
    runtime=Runtime();ref=weakref.ref(runtime)
    state={'_shapes':{'one':{'runtime':runtime}},'_workbench_pending':{'one':{'shape':runtime}},'_readiness':{'one':{'runtime':runtime}}}
    del runtime;release_session(state)
    assert ref() is None


def test_profiles_and_storage_commands_are_explicit():
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
    from test_profile import command,PROFILES as tests
    assert tests['regression']==['tests'] and 'scientific-validation' not in tests
    with pytest.raises(ValueError):command('scientific-validation')
    assert 'pytest' in command('smoke')


def test_storage_dry_run_preserves_unknown_and_incomplete(tmp_path,monkeypatch):
    import sys
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
    import resource_audit
    from storage_admin import dry_run
    monkeypatch.setattr(resource_audit,'load_catalog',lambda root:([],{}, {},[]))
    a=tmp_path/'unknown.bin';a.write_bytes(b'preserve');b=tmp_path/'partial.part';b.write_bytes(b'incomplete')
    before={p.name:p.read_bytes() for p in (a,b)}
    report=dry_run(tmp_path,dict(match_id='fixture',sources_before={},keys={}))
    assert report['deleted_files']==0 and all(r['action']=='KEEP' and r['keep_reason'] and r['future_action'] for r in report['files'])
    assert before=={p.name:p.read_bytes() for p in (a,b)}


def test_session_release_does_not_touch_other_session_or_selection():
    first={'_shapes':{'one':{'runtime':object()}},'_episode_selections':{'one':{'frame':1}}}
    second={'_shapes':{'one':{'runtime':object()}}}
    assert release_session(first)==1
    assert first['_episode_selections']['one']['frame']==1 and second['_shapes']['one']


def test_match_switch_cleans_old_aliases():
    source=SimpleNamespace(cache={'record':'heavy'},states={'frame':'heavy'})
    state={'_resource_match':'one','_resource_match_history':['one'],'_shapes':{'one':{'runtime':source}},'_pose_replays':{('one','full'):{}},'_workbench_pending':{'one':{}}}
    maintain_session(state,'two','Eco')
    assert not source.cache and not source.states and state['_shapes']['one'] and not state['_workbench_pending']
    maintain_session(state,'three','Eco')
    assert not any(state[k] for k in ('_shapes','_pose_replays','_workbench_pending'))
