from dataclasses import replace
import gzip
import hashlib
import json
from pathlib import Path
import sqlite3
from unittest.mock import patch
import zipfile
import os
import subprocess
import sys
import pytest

from defensive_intelligence.catalog import write_json_atomic
from defensive_intelligence.pose_cache import CacheConfig, PoseAccess, cache_folder, ensure_cache
from defensive_intelligence.pose_contracts import JOINTS, SKELETON
from defensive_intelligence.pose_exports import export_pose
from defensive_intelligence.pose_graphics import PoseView, collective_svg, skeleton_figure
from defensive_intelligence.pose_replay_engine import PoseEngine, joint_rows, open_pose, map_shared, shared_position
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.replay_engine import ReplayEngine
from defensive_intelligence.replay_index import ensure_index
from test_pose_quality import pose, pose_inputs
from test_contextual import contextual_inputs, contextual_metadata, frame


def cached(tmp_path, rows, config=None, raw=None, zipped=False):
    raw=raw or b''.join(json.dumps(r).encode()+b'\n' for r in rows)
    path=tmp_path/('source.zip' if zipped else 'source.gz')
    if zipped:
        with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:z.writestr('pose.jsonl',raw)
    else: path.write_bytes(gzip.compress(raw))
    source=dict(fingerprint(path),revision='a'*40,manifest_revision='b'*40)
    access,metrics=ensure_cache(path,'11',source,tmp_path,config,member='pose.jsonl' if zipped else None)
    return access,metrics,source,raw


@pytest.mark.parametrize('zipped',[False,True])
def test_lossless_cache_and_bounded_reuse(tmp_path,zipped):
    raw=json.dumps(pose()).replace('0.0,','0.1234567890123456789012345,').encode()+b'\n'+json.dumps(pose(1,joints=False)).encode()+b'\n'
    access,metrics,source,_=cached(tmp_path,[],raw=raw,zipped=zipped)
    rows=access.frames(1,0,2)
    assert b''.join(access.raw_bytes(r) for r in rows)==raw
    assert access.meta['records']==2 and access.meta['joints']==29
    with patch('defensive_intelligence.pose_cache.pose_stream',side_effect=AssertionError('rescan')):
        reused,m=ensure_cache(access.source,'11',source,tmp_path,member='pose.jsonl' if zipped else None)
    assert m['reused'] and reused.read(rows[1])['record']['player_data'][0]['joints'] is None
    assert access.player_times(1,1,0,.1)==rows


@pytest.mark.parametrize('damage',['missing_manifest','incomplete','database','identity','interrupted'])
def test_incomplete_corrupt_stale_recovery(tmp_path,damage):
    access,_,source,_=cached(tmp_path,[pose()]);folder=access.database.parent
    if damage=='missing_manifest': (folder/'manifest.json').unlink()
    elif damage in ('incomplete','identity'):
        meta=json.loads((folder/'manifest.json').read_text())
        if damage=='incomplete':meta['complete']=False
        else:meta['identity']['version']=-1
        write_json_atomic(folder/'manifest.json',meta)
    elif damage=='database':access.database.write_bytes(b'corrupt')
    else:
        (folder/'manifest.json').unlink();(folder/'aborted.part').write_bytes(b'partial')
        write_json_atomic(folder/'status.json',{'state':'building','heartbeat':0})
    new,m=ensure_cache(access.source,'11',source,tmp_path)
    assert not m['reused'] and new.meta['complete'] and new.meta['records']==1


def test_cancel_safely_and_retry(tmp_path):
    path=tmp_path/'s.gz';path.write_bytes(gzip.compress(json.dumps(pose()).encode()))
    source=fingerprint(path);before=path.read_bytes()
    with pytest.raises(InterruptedError):ensure_cache(path,11,source,tmp_path,cancel=lambda:True)
    folder=cache_folder(11,source,tmp_path)
    assert not (folder/'manifest.json').exists() and path.read_bytes()==before
    assert json.loads((folder/'status.json').read_text())['state']=='cancelled'
    assert ensure_cache(path,11,source,tmp_path)[0].meta['complete']


def test_process_interruption_releases_lock_and_recovers(tmp_path):
    path=tmp_path/'interrupted.gz'
    path.write_bytes(gzip.compress(b''.join(json.dumps(pose(i)).encode()+b'\n' for i in range(600))))
    before=fingerprint(path)
    code='''import os,sys
from pathlib import Path
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.pose_cache import ensure_cache
source=Path(sys.argv[1]); root=Path(sys.argv[2])
def progress(status):
    if status.get('frames',0)>=500:os._exit(42)
ensure_cache(source,11,fingerprint(source),root,progress=progress)
'''
    env=dict(os.environ,PYTHONPATH=str(Path(__file__).resolve().parents[1]/'src'))
    child=subprocess.run([sys.executable,'-c',code,str(path),str(tmp_path)],env=env,timeout=30,capture_output=True)
    assert child.returncode==42,child.stderr
    folder=cache_folder(11,before,tmp_path)
    assert not (folder/'manifest.json').exists() and list(folder.glob('*.part'))
    access,metrics=ensure_cache(path,11,before,tmp_path)
    assert access.meta['records']==600 and not metrics['reused'] and fingerprint(path)==before


@pytest.mark.parametrize('config',[CacheConfig(max_records=1),CacheConfig(max_line_bytes=20),CacheConfig(max_uncompressed_bytes=20)])
def test_build_resource_limits(tmp_path,config):
    with pytest.raises(ValueError,match='limit'):cached(tmp_path,[pose(),pose(1)],config)


def test_disk_limit_and_writer_lock(tmp_path):
    path=tmp_path/'s.gz';path.write_bytes(gzip.compress(json.dumps(pose()).encode()));source=fingerprint(path)
    with patch('defensive_intelligence.pose_cache.shutil.disk_usage') as usage:
        usage.return_value.free=0
        with pytest.raises(ValueError,match='space'):ensure_cache(path,11,source,tmp_path)
    folder=cache_folder(11,source,tmp_path)
    with sqlite3.connect(folder/'writer.sqlite') as lock:
        lock.execute('BEGIN IMMEDIATE')
        with pytest.raises(ValueError,match='Another'):ensure_cache(path,11,source,tmp_path)


def test_queries_memory_duplicates_and_source_change(tmp_path):
    cfg=CacheConfig(block_frames=1,memory_blocks=2,max_sequence_records=2)
    access,_,_,_=cached(tmp_path,[pose(),pose(1),pose(2),pose(2)],cfg)
    with pytest.raises(ValueError,match='limit'):access.frames(1,0,5)
    for i in range(3):access.read(access.query('ordinal=?',(i,))[0])
    assert len(access.blocks)==2
    with pytest.raises(ValueError,match='Ambiguous'):access.frame(1,2)
    with access.source.open('ab') as output:output.write(b'changed')
    with pytest.raises(ValueError,match='changed'):access.frames(1,0,1)


def test_joint_missing_null_invalid_and_29_segments():
    assert len(JOINTS)==29 and len(SKELETON)==28
    for value,status in [({},'missing'),({'joints':None},'null'),({'joints':[]},'invalid')]:
        rows=joint_rows(value);assert len(rows)==29 and all(not j['available'] and j['container']==status for j in rows)
    player=pose()['player_data'][0];del player['joints']['nose'];player['joints']['neck']['p90_mae_cm']=10000
    rows=joint_rows(player);assert not rows[0]['present'] and rows[1]['available'] and rows[1]['p90_mae_cm']==10000


@pytest.mark.parametrize('scenario,expected',[('exact','verified'),('pose_only','pose_only'),('clock','conflict'),('no_xy','nominal_unverified'),('period','nominal_unverified'),('missing_clock','unavailable'),('duplicate','conflict')])
def test_exact_sync_and_conflicts(tmp_path,contextual_metadata,scenario,expected):
    rows=[pose(1 if scenario=='pose_only' else 0,period=2 if scenario=='period' else 1)]
    if scenario=='clock': rows[0]['timestamp']='00:00:01.00'
    if scenario=='missing_clock':rows[0]['timestamp']=None
    access,_,_,_=cached(tmp_path,rows)
    xy_path=tmp_path/'xy.jsonl';xy_raw=json.dumps(frame()).encode()+b'\n'
    xy_path.write_bytes(xy_raw* (2 if scenario=='duplicate' else 1))
    idx,_=ensure_index(xy_path,11,fingerprint(xy_path),tmp_path)
    reference=None if scenario=='no_xy' else ReplayEngine(idx,contextual_metadata)
    engine=PoseEngine(access,contextual_metadata,xy_engine=reference)
    state=engine.state(access.query('1')[0])
    assert state['synchronization']['status']==expected
    assert state['players'][0]['xy']==(-2,-3)
    if expected!='verified':assert state['players'][0]['xy_reference']['status']=='unavailable'


def test_flags_pose_xy_and_shared_period_time(tmp_path,contextual_metadata):
    p=pose(detected=False);p['player_data'][0]['x']=20
    access,_,_,_=cached(tmp_path,[p,pose(0,period=2)])
    xy_path=tmp_path/'xy.jsonl';xy_path.write_text(json.dumps(frame()))
    idx,_=ensure_index(xy_path,11,fingerprint(xy_path),tmp_path)
    engine=PoseEngine(access,contextual_metadata,xy_engine=ReplayEngine(idx,contextual_metadata))
    state=engine.state(access.query('ordinal=0')[0]);player=state['players'][0]
    assert player['xy']==(20,-3) and player['xy_reference']['xy']==(-2,-3)
    assert player['xy_reference']['flag_difference'] and player['xy_reference']['distance_m']==22
    shared=shared_position(state,'Body Pose');assert map_shared(idx,shared)['period']=='1'
    shared['period']='2';assert map_shared(idx,shared) is None
    xy_path.write_text('changed')
    independent=engine.state(access.query('ordinal=0')[0])
    assert independent['players'][0]['xy']==(20,-3) and independent['synchronization']['status']=='unavailable'


def test_duplicate_pose_identity_prevents_verified_sync(tmp_path,contextual_metadata):
    access,_,_,_=cached(tmp_path,[pose(),pose()])
    engine=PoseEngine(access,contextual_metadata)
    assert engine.state(access.query('ordinal=0')[0])['synchronization']['status']=='conflict'


def test_field_geometry_uses_absolute_joints_and_expands_view(tmp_path,contextual_metadata):
    p=pose();p['player_data'][0]['joints']['nose']['xyz']=[200,20,1]
    access,_,_,_=cached(tmp_path,[p]);engine=PoseEngine(access,contextual_metadata)
    svg=collective_svg(engine.state(access.query('1')[0]))
    assert 'cx="200.0" cy="-20.0"' in svg
    import re
    match=re.search('viewBox="([^"]+)"',svg);assert match is not None
    box=[float(x) for x in match.group(1).split()]
    assert box[0]+box[2]>=202


def test_visual_transforms_do_not_mutate_sources(tmp_path,contextual_metadata):
    access,_,_,raw=cached(tmp_path,[pose(),pose(1,joints=False)])
    engine=PoseEngine(access,contextual_metadata);rows=access.frames(1,0,2);state=engine.state(rows[0])
    before=json.dumps(state,sort_keys=True)
    view=PoseView(center=True,rotate=True,quality=True,error_threshold_cm=1)
    figure=skeleton_figure(engine.motion(rows,1,2),view)
    assert figure.layout.meta['available_points']==29
    assert sum(len(t.x) for t in figure.data if 'markers' in t.mode)==29
    svg=collective_svg(state,view);assert 'Original Body Pose joints' in svg
    assert json.dumps(state,sort_keys=True)==before
    assert b''.join(access.raw_bytes(r) for r in rows)==raw


def test_exports_precision_nulls_bounds_portability(tmp_path,contextual_metadata,monkeypatch):
    raw=(json.dumps(pose()).replace('0.0,','0.1234567890123456789012345,')+'\n'+json.dumps(pose(1,joints=False))+'\n').encode()
    access,_,_,raw=cached(tmp_path,[],raw=raw)
    engine=PoseEngine(access,contextual_metadata);engine.scope='sample';rows=access.frames(1,0,2)
    monkeypatch.chdir(tmp_path)
    folder=export_pose(engine,rows[0],rows,PoseView(),tmp_path,player_id=1)
    assert (folder/'sequence.jsonl').read_bytes()==raw
    assert len(json.loads((folder/'joints.json').read_text()))==29
    assert '0.1234567890123456789012345' in (folder/'joints.json').read_text()
    assert '0.1234567890123456789012345' in (folder/'joints.csv').read_text(encoding='utf-8-sig')
    assert json.loads((folder/'metadata.json').read_text())['eligibility']=='Unverified'
    assert (folder/'individual-xz.svg').is_file()
    with pytest.raises(ValueError):export_pose(engine,rows[0],[],PoseView(),tmp_path)


def test_preparation_and_reading_never_reanalyze(pose_inputs):
    root,manifest,tree,_,_=pose_inputs
    with patch('defensive_intelligence.pose_pipeline.run_pose',side_effect=AssertionError('reanalysis')):
        engine=open_pose('11','sample',manifest,tree,root,build=True)
    assert engine.index.meta['records']==2
    rows=engine.index.query('1')
    with patch('defensive_intelligence.pose_cache.pose_stream',side_effect=AssertionError('rescan')),patch('defensive_intelligence.pose_cache.fingerprint',side_effect=AssertionError('hash')):
        engine.state(rows[0]);engine.motion(rows,1);engine.index.player_times(1,1,0,1)
