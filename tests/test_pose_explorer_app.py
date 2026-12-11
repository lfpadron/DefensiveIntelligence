from unittest.mock import patch
from types import SimpleNamespace
import time
from streamlit.testing.v1 import AppTest
from defensive_intelligence.pose_replay_engine import open_pose
from test_app import APP,view
from test_replay_app import setup_catalog,select
from test_pose_quality import pose_inputs
from test_contextual import contextual_inputs,contextual_metadata


def button(at,label):return next(b for b in at.button if b.label==label)


def test_pose_views_player_camera_layers_exports_persist_without_rescan(pose_inputs):
    root,manifest,tree,paths,sample=pose_inputs
    setup_catalog((root,manifest,tree,paths))
    open_pose('11','sample',manifest,tree,root,build=True)
    at=AppTest.from_file(str(APP),default_timeout=30).run()
    at.selectbox(key='selected_match_id').set_value('11').run();view(at,'Body Pose Explorer — F2.2')
    assert not at.get('image')
    button(at,'Open prepared Body Pose').click().run()
    assert not at.exception and not at.error and at.get('plotly_chart')
    assert at.segmented_control(key='pose_view_11').value=='Individual 3D'
    model=at.session_state['_pose_replays'][('11','sample')]
    with patch('defensive_intelligence.pose_cache.pose_stream',side_effect=AssertionError('rescan')),\
         patch('defensive_intelligence.pose_cache.fingerprint',side_effect=AssertionError('full hash')):
        button(at,'Pose +1').click().run();assert model['position']==1
        at.segmented_control(key='pose_view_11').set_value('Individual 3D').run()
        assert at.get('plotly_chart') and not at.exception and not at.error
        select(at,'3D camera').set_value('Top (XY)').run()
        next(c for c in at.checkbox if c.label=='Colour provider error').check().run()
        button(at,'Prepare pose exports').click().run()
        assert model['exports'].is_dir()
        at.segmented_control(key='pose_view_11').set_value('Motion sequence').run()
        assert at.get('plotly_chart') and not at.exception and not at.error
        view(at,'Match Catalog');view(at,'Body Pose Explorer — F2.2')
        assert at.segmented_control(key='pose_view_11').value=='Motion sequence' and model['position']==1
        assert select(at,'3D camera').value=='Top (XY)'
        assert len([s for s in at.selectbox if s.key=='selected_match_id'])==1
        button(at,'Pose first').click().run()
        # Two observations last only 40 ms. Hold this UI's playback clock steady
        # so the navigation assertion cannot race the natural end of playback.
        clock = SimpleNamespace(perf_counter=lambda: 100.0, time=time.time)
        with patch('defensive_intelligence.pose_explorer_ui.time', clock):
            button(at,'Pose play / pause').click().run();assert model['playback'].playing
            view(at,'Match Replay — F2.1');assert not model['playback'].playing
        view(at,'Body Pose Explorer — F2.2')
        at.selectbox(key='selected_match_id').set_value('22').run()
        assert button(at,'Open prepared Body Pose').disabled and not at.get('plotly_chart')


def test_no_automatic_build_or_quality_on_pose_navigation(catalog_fixture):
    with patch('defensive_intelligence.pose_explorer_ui.launch') as launch,patch('defensive_intelligence.pose_explorer_ui.open_pose') as opened:
        at=AppTest.from_file(str(APP),default_timeout=30).run()
        at.selectbox(key='selected_match_id').set_value('11').run();view(at,'Body Pose Explorer — F2.2')
        assert not launch.called and not opened.called
        assert button(at,'Prepare local pose cache').disabled
        assert at.segmented_control(key='pose_view_11').options==['F2.2.1 · Player skeleton (3D)','F2.2.2 · Full pitch','F2.2.3 · Player motion']
        assert not at.exception


def test_shared_time_handoff_preserves_original_frame_grids(pose_inputs):
    root,manifest,tree,paths,sample=pose_inputs
    setup_catalog((root,manifest,tree,paths));open_pose('11','sample',manifest,tree,root,build=True)
    at=AppTest.from_file(str(APP),default_timeout=30).run()
    at.selectbox(key='selected_match_id').set_value('11').run();view(at,'Match Replay — F2.1')
    button(at,'Open local replay').click().run()
    view(at,'Body Pose Explorer — F2.2');button(at,'Open prepared Body Pose').click().run()
    button(at,'Use shared XY time').click().run()
    assert at.session_state['_pose_replays'][('11','sample')]['handoff']['clock_us']==0
    view(at,'Match Replay — F2.1');button(at,'Use shared Body Pose time').click().run()
    assert at.session_state['_replays']['11']['handoff']['clock_us']==0
    assert not at.exception and not at.error
