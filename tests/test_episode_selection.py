from dataclasses import asdict,replace
import json
from unittest.mock import patch
import pytest
from streamlit.testing.v1 import AppTest

from defensive_intelligence.episode_selection import EpisodeSelection,clear_episode,map_boundary,parse_selection,publish_episode,resolve_episode
from defensive_intelligence.pose_replay_engine import PoseEngine,open_pose
from defensive_intelligence.replay_context import ReplayContext
from defensive_intelligence.replay_engine import ReplayEngine
from defensive_intelligence.replay_index import ensure_index
from defensive_intelligence.quality import fingerprint
from test_app import APP,view
from test_contextual import contextual_inputs,contextual_metadata,frame
from test_pose_quality import pose,pose_inputs
from test_pose_replay import cached
from test_replay_app import setup_catalog
from test_pose_explorer_app import button


def selection(**changes):
    return replace(EpisodeSelection('11',1,None,'xy',1,3,'00:00:00.10','00:00:00.30'),**changes)


def engines(tmp_path,metadata):
    path=tmp_path/'xy.jsonl'
    path.write_text('\n'.join(json.dumps(frame(i,p)) for p in (1,2) for i in range(10)))
    index,_=ensure_index(path,11,fingerprint(path),tmp_path)
    xy=ReplayEngine(index,metadata)
    pose_index,_,_,_=cached(tmp_path,[pose(i,period=p) for p in (1,2) for i in range(25)])
    return xy,PoseEngine(pose_index,metadata,xy_engine=xy)


@pytest.mark.parametrize('changes',[{'period':0},{'period':True},{'match_id':11},{'frame_domain':'tracking'},
    {'start_frame':1.2},{'end_frame':1},{'end_timestamp':'bad'},{'end_timestamp':'00:00:00.01'},
    {'seconds_before':-1},{'seconds_after':float('inf')},{'seconds_before':True},{'phase_id':-1},
    {'seconds_after':1e308},{'end_frame':2**63},{'end_timestamp':'999999999999999999:00:00'}])
def test_invalid_episode_contract(changes):
    with pytest.raises(ValueError):selection(**changes)


def test_explicit_domain_required_and_state_roundtrip():
    payload=asdict(selection());del payload['frame_domain']
    with pytest.raises(ValueError):parse_selection(payload)
    state={};sel=selection(seconds_before=.1,seconds_after=.2)
    token=publish_episode(state,sel)
    assert state['selected_match_id']=='11' and parse_selection(state['_episode_selections']['11']).token==token
    publish_episode(state,asdict(replace(sel,match_id='22')))
    clear_episode(state,'11')
    assert '22' in state['_episode_selections'] and '11' not in state['_episode_selections']


def test_rational_interval_mapping_not_nearest_synchronization(tmp_path,contextual_metadata):
    xy,body=engines(tmp_path,contextual_metadata)
    xy_rows,xmeta=resolve_episode(xy,selection());pose_rows,pmeta=resolve_episode(body,selection())
    assert [r['frame'] for r in xy_rows]==[1,2]
    assert [r['frame'] for r in pose_rows]==[3,4,5,6,7]
    assert pmeta['mapped_start_frame']==3 and pmeta['mapped_end_frame_exclusive']==8
    assert pmeta['endpoint_verification']=={'start':'verified','end':'verified'}
    assert body.state(pose_rows[0])['synchronization']['status']=='pose_only'
    assert body.state(pose_rows[2])['synchronization']['status']=='verified'
    assert map_boundary(1,'xy','pose')==3 and map_boundary(3,'pose','xy')==2


def test_episode_padding_and_clock_overlap_stay_in_period(tmp_path,contextual_metadata):
    xy,body=engines(tmp_path,contextual_metadata)
    sel=selection(period=2,seconds_before=.1,seconds_after=.1)
    rows,meta=resolve_episode(body,sel)
    assert len(rows)==10 and {r['period'] for r in rows}=={'2'}
    assert meta['base_records']==5 and meta['padded_start_us']==0 and meta['padded_end_us']==400000
    rows,_=resolve_episode(xy,sel);assert [r['frame'] for r in rows]==[0,1,2,3]


def test_pose_domain_can_be_received_by_xy_without_faking_shared_frames(tmp_path,contextual_metadata):
    xy,body=engines(tmp_path,contextual_metadata)
    sel=selection(frame_domain='pose',start_frame=3,end_frame=8,start_timestamp='00:00:00.12',end_timestamp='00:00:00.32')
    rows,meta=resolve_episode(xy,sel,source_index=body.index)
    assert [r['frame'] for r in rows]==[2,3] and meta['target_frame_domain']=='xy'
    assert all(v=='verified' for v in meta['endpoint_verification'].values())
    _,unverified=resolve_episode(xy,sel)
    assert unverified['warnings'] and unverified['endpoint_verification']['start']=='unavailable'


def test_wrong_match_clock_phase_and_source_index_rejected(tmp_path,contextual_metadata):
    xy,body=engines(tmp_path,contextual_metadata)
    with pytest.raises(ValueError,match='match'):resolve_episode(xy,selection(match_id='22'))
    with pytest.raises(ValueError,match='conflict'):resolve_episode(body,selection(start_timestamp='00:00:00.11'))
    with pytest.raises(ValueError,match='domain'):resolve_episode(xy,selection(),source_index=body.index)
    xy.context=ReplayContext(11,[dict(match_id=11,period=1,index=9,phase_key=0,interval_valid=True,frame_start=6,frame_end=8)])
    with pytest.raises(ValueError,match='overlap'):resolve_episode(xy,selection(phase_id=9))


def test_external_episode_exceeds_existing_bound_instead_of_truncating(tmp_path,contextual_metadata):
    from defensive_intelligence.pose_cache import CacheConfig
    access,_,_,_=cached(tmp_path,[pose(i) for i in range(25)],CacheConfig(max_sequence_records=2))
    engine=PoseEngine(access,contextual_metadata)
    with pytest.raises(ValueError,match='limit'):resolve_episode(engine,selection())


def test_common_episode_consumed_and_exported_by_both_views_without_rescan(pose_inputs):
    root,m,t,paths,_=pose_inputs;setup_catalog((root,m,t,paths));open_pose('11','sample',m,t,root,build=True)
    at=AppTest.from_file(str(APP),default_timeout=30).run()
    common={};sel=selection(start_frame=0,end_frame=2,start_timestamp='00:00:00.00',end_timestamp='00:00:00.20',phase_id=0)
    publish_episode(common,sel)
    for key,value in common.items():at.session_state[key]=value
    at.run();view(at,'Match Replay — F2.1');button(at,'Open local replay').click().run()
    xy=at.session_state['_replays']['11']
    assert xy['episode_metadata']['target_frame_domain']=='xy' and xy['episode_metadata']['records']==2
    view(at,'Body Pose Explorer — F2.2');button(at,'Open prepared Body Pose').click().run()
    body=at.session_state['_pose_replays'][('11','sample')]
    assert body['episode_metadata']['target_frame_domain']=='pose' and body['episode_metadata']['mapped_end_frame_exclusive']==5
    with patch('defensive_intelligence.pose_cache.pose_stream',side_effect=AssertionError('rescan')),\
         patch('defensive_intelligence.pose_cache.fingerprint',side_effect=AssertionError('hash')):
        button(at,'Prepare pose exports').click().run()
        metadata=json.loads((body['exports']/'metadata.json').read_text())
        assert metadata['episode_selection']['selection']==asdict(sel)
        view(at,'Match Replay — F2.1')
        assert xy['episode_metadata']['token']==body['episode_metadata']['token']
        button(at,'Prepare replay exports').click().run()
        metadata=json.loads((xy['exports']/'metadata.json').read_text())
        assert metadata['episode_selection']['selection']['frame_domain']=='xy'
        button(at,'Release shared episode').click().run()
        assert not at.session_state['_episode_selections']
        view(at,'Body Pose Explorer — F2.2');assert body['episode_metadata'] is None
        assert not at.exception and not at.error
