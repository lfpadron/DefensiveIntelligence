from unittest.mock import patch
import pytest
from streamlit.testing.v1 import AppTest

from defensive_intelligence.episode_selection import resolve_episode
from defensive_intelligence.moment_picker import moments,selection_for
from defensive_intelligence.pose_replay_engine import open_pose
from defensive_intelligence.replay_context import ReplayContext
from test_app import APP,view
from test_replay_app import setup_catalog,select
from test_pose_explorer_app import button
from test_pose_quality import pose_inputs
from test_contextual import contextual_inputs,contextual_metadata
from test_episode_selection import engines


def phase(index,category='defending_transition',**changes):
    return dict(dict(index=index,phase_key=index,match_id=11,period=1,frame_start=1,frame_end=3,
        interval_valid=True,time_start='00:00:00.10',time_end='00:00:00.30',defensive_phase=category,
        team_in_possession_id=100,offensive_phase='transition'),**changes)


def test_moments_are_delivered_sorted_categories_not_fixed_match_cases():
    context=ReplayContext(11,[phase(73),phase(22,'medium_block'),phase(90,'defending_quick_break',period=2),
        phase(8,time_end=None),phase(9,interval_valid=False)])
    items=moments(context,'Defensive transitions & quick breaks')
    assert [x['row']['index'] for x in items]==[73,90]
    assert len(moments(context,'All official phases'))==3
    selection=selection_for(11,items[0])
    assert selection.phase_id==73 and selection.seconds_before==selection.seconds_after==5
    assert selection.frame_domain=='xy'


def test_instantaneous_event_uses_exact_padding_without_fabricated_duration(tmp_path,contextual_metadata):
    xy,pose=engines(tmp_path,contextual_metadata)
    row=dict(event_id='instant',event_key=1,event_type='player_possession',match_id=11,period=1,
        frame_start=2,frame_end=2,time_start='00:00:00.20',time_end='00:00:00.20',interval_valid=True)
    context=ReplayContext(11,events=[row]);item=moments(context,'Player possessions')[0]
    selection=selection_for(11,item,before=.1,after=.1)
    a,ma=resolve_episode(xy,selection);b,mb=resolve_episode(pose,selection)
    assert [r['frame'] for r in a]==[1,2] and [r['frame'] for r in b]==[3,4,5,6,7]
    assert ma['padded_start_us']==100000 and mb['padded_end_us']==300000
    assert selection.start_frame==selection.end_frame and ma['base_records']==0
    with pytest.raises(ValueError):selection_for(11,item,before=0,after=0)


def test_visible_picker_shares_five_second_margins_and_origin_between_explorers(pose_inputs):
    root,m,t,paths,_=pose_inputs;setup_catalog((root,m,t,paths));open_pose('11','sample',m,t,root,build=True)
    at=AppTest.from_file(str(APP),default_timeout=30).run()
    at.selectbox(key='selected_match_id').set_value('11').run();view(at,'Match Replay — F2.1')
    button(at,'Open local replay').click().run()
    assert len(select(at,'Select moment').options)==1
    button(at,'Open selected moment').click().run()
    xy=at.session_state['_replays']['11'];metadata=xy['episode_metadata']
    assert metadata['selection']['seconds_before']==metadata['selection']['seconds_after']==5
    assert metadata['official_moment']['original']['index']==0
    view(at,'Body Pose Explorer — F2.2');button(at,'Open prepared Body Pose').click().run()
    body=at.session_state['_pose_replays'][('11','sample')]
    with patch('defensive_intelligence.pose_cache.pose_stream',side_effect=AssertionError('rescan')),\
         patch('defensive_intelligence.pose_cache.fingerprint',side_effect=AssertionError('hash')):
        assert at.get('plotly_chart') and at.segmented_control(key='pose_view_11').value=='Individual 3D'
        assert body['episode_metadata']['token']==metadata['token']
        assert select(at,'Select moment').value==0
        select(at,'Individual player').set_value(2).run()
        assert not at.get('plotly_chart')
        select(at,'Moment list').set_value('Player possessions').run()
        button(at,'Open selected moment').click().run()
        assert select(at,'Individual player').value==1 and at.get('plotly_chart')
        assert body['episode_metadata']['official_moment']['kind']=='event'
        view(at,'Match Replay — F2.1')
        assert select(at,'Moment list').value=='Player possessions'
        assert xy['episode_metadata']['token']==body['episode_metadata']['token']
        button(at,'Release shared episode').click().run()
        assert not at.session_state['_moment_origins']
        assert not at.exception and not at.error
