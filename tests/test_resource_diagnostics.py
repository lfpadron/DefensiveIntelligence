"""Only new diagnostic contracts; never replace regression/scientific validation."""
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time
import pytest

SCRIPTS = Path(__file__).resolve().parents[1]/'scripts'
sys.path.insert(0, str(SCRIPTS))
from resource_probe import canonical, difference, external_output, portable, scientific, snapshot, Sampler, measure_overhead
from resource_audit import classify, typing_rows
from resource_workload import authorized, Calls, guards
from characterize_resources import terminate_owned


def test_scientific_comparison_preserves_nested_missingness_and_decisions():
    a = dict(performance={'seconds':1}, catalog_context={'identity':'a'}, value=None,
             decision=False, nested={'performance':12}, identity={'sources':{'sha256':'a'}})
    b = dict(a, performance={'seconds':5}, catalog_context={'identity':'b'})
    assert canonical(scientific(a)) == canonical(scientific(b))
    for change in (dict(value=0), dict(decision=True), dict(nested={'performance':13}), dict(identity={'sources':{'sha256':'b'}})):
        assert canonical(scientific(a)) != canonical(scientific(dict(a, **change)))


def test_external_output_refuses_history_and_escapes(tmp_path):
    root = tmp_path/'data'; root.mkdir(); history = root/'history'; history.mkdir()
    for path in (history, root, root/'..'/'outside'):
        with pytest.raises((ValueError, FileExistsError)): external_output(path, root)
    assert external_output(root/'new', root).is_dir()


def test_privacy_normalizes_json_and_plain_paths():
    home = Path.home(); values = [str(home/'private'), (home/'private').as_posix()]
    for value in values:
        assert str(home) not in portable(value)
        assert str(home).replace('\\','\\\\') not in portable(json.dumps(value))


def test_metrics_units_and_missing_are_distinct():
    a = dict(wall=1., cpu_seconds=1., read_bytes=100, write_bytes=10, resident_bytes=20)
    b = dict(wall=3., cpu_seconds=2., read_bytes=140, write_bytes=20, resident_bytes=25, peak_bytes=30)
    d = difference(a,b); assert d['cpu_one_core_percent'] == 50; assert d['read_bytes'] == 40
    a['cpu_seconds'] = None; assert difference(a,b)['cpu_seconds'] is None


def test_call_instrumentation_preserves_return_exception_and_arguments():
    calls=Calls(); value=[]
    f=calls.wrap('identity',lambda item:item)
    assert f(value) is value
    def fail(): raise ValueError('expected')
    with pytest.raises(ValueError,match='expected'): calls.wrap('failure',fail)()
    assert calls.rows['identity']['calls']==calls.rows['failure']['calls']==1


def test_historical_interval_cannot_expand():
    selection=dict(match_id='1',period=1,phase_id=4,frame_domain='xy',start_frame=1,end_frame=11,
                   start_timestamp='00:00.0',end_timestamp='00:01.0',seconds_before=0,seconds_after=0)
    authorized(selection,selection)
    for changed in (dict(seconds_after=1),dict(period=2),dict(phase_id=5),dict(match_id='2'),dict(start_frame=2),dict(frame_domain='pose')):
        with pytest.raises(ValueError): authorized(dict(selection,**changed),selection)


@pytest.mark.parametrize('target', ['urllib.request.urlopen','defensive_intelligence.replay_engine.ensure_index',
    'defensive_intelligence.pose_replay_engine.ensure_cache','defensive_intelligence.pose_cache.pose_stream'])
def test_no_network_build_or_full_scan(target):
    module,name=target.rsplit('.',1)
    import importlib
    with guards(),pytest.raises(AssertionError,match='Forbidden'):
        getattr(importlib.import_module(module),name)()


def test_inventory_is_conservative():
    assert classify(Path('derived/resource-characterization/run/part.json'))=='validation_evidence'
    assert classify(Path('derived/result.json.part'))=='incomplete_or_temporary'
    assert classify(Path('mystery.bin'))=='metadata_or_unclassified_preserve'


def test_typing_classification_retains_actual_location_and_hash_impact():
    rows=typing_rows('src/engine.py:12:3: error[invalid-argument-type] None is not float',{'engine.py':'hash'})
    assert len(rows)==1 and rows[0]['historical_hash_impact'] and rows[0]['missing_value_risk']
    assert rows[0]['line']==12 and rows[0]['priority']=='P1 review'


def test_sampler_stops_and_reports_own_process():
    with Sampler(interval=.01) as s: time.sleep(.03)
    assert s.samples and not s.thread.is_alive()
    assert snapshot()['pid'] > 0


def test_cleanup_owns_only_created_child():
    p=subprocess.Popen([sys.executable,'-c','import time;time.sleep(10)'])
    try: terminate_owned(p); assert p.poll() is not None
    finally: terminate_owned(p)


def test_overhead_probe_is_bounded_and_deterministic():
    assert len(measure_overhead(100, 1))==1
    with pytest.raises(ValueError): measure_overhead(2_000_001, 1)


@pytest.mark.parametrize('identity', [{'anchor':'clock-anchor'}, 'opaque-digest', None])
def test_inventory_preserves_heterogeneous_historical_manifests(tmp_path, monkeypatch, identity):
    import resource_audit
    folder=tmp_path/'derived'/'old-format';folder.mkdir(parents=True)
    (folder/'manifest.json').write_text(json.dumps(dict(identity=identity)),encoding='utf-8')
    monkeypatch.setattr(resource_audit,'load_catalog',lambda root:(None,{},None,None))
    result=resource_audit.inventory(tmp_path,dict(match_id='1',sources_before={},keys={}))
    assert result['deleted_files']==0 and result['files'][0]['action']=='KEEP'
    assert result['files'][0]['manifest']['identity']==identity


def test_privacy_redacts_only_new_copy_and_disables_cache_reuse(tmp_path):
    from resource_probe import redact_diagnostic_derivatives, sha
    root=tmp_path/'data';output=root/'run';folder=output/'derived'/'defensive-readiness'/'key';folder.mkdir(parents=True)
    (output/'pid.json').write_text('{}');path=folder/'analysis.json'
    value=dict(quality_reference={'folder':str(Path.home()/'local-report')},value=None,metric=1.25)
    path.write_text(json.dumps(value));manifest=folder/'manifest.json';manifest.write_text(json.dumps(dict(complete=True,sha256=sha(path))))
    changed=redact_diagnostic_derivatives(output,root)
    after=json.loads(path.read_text());receipt=json.loads(manifest.read_text())
    assert changed and after['metric']==1.25 and after['value'] is None
    assert str(Path.home()) not in path.read_text() and not receipt['complete'] and receipt['diagnostic_only']
    assert receipt['sha256']==sha(path)
    with pytest.raises(ValueError):redact_diagnostic_derivatives(root,root)
