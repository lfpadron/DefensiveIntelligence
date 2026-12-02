from unittest.mock import patch
from streamlit.testing.v1 import AppTest

from defensive_intelligence.catalog import write_json_atomic
from defensive_intelligence.replay_engine import open_replay
from test_app import APP, view, button
from test_contextual import contextual_inputs, contextual_metadata


def setup_catalog(inputs):
    root,manifest,tree,paths=inputs
    write_json_atomic(root/'metadata/catalog.json',dict(matches=[dict(id=11),dict(id=22)],manifest=manifest,tree=tree,source=tree['_source']))
    return root


def select(at,label): return next(x for x in at.selectbox if x.label==label)


def test_replay_navigation_layers_exports_no_rescan(contextual_inputs,monkeypatch,tmp_path):
    root=setup_catalog(contextual_inputs);monkeypatch.chdir(tmp_path)
    with patch('defensive_intelligence.replay_ui.open_replay',wraps=open_replay) as opened:
        at=AppTest.from_file(str(APP),default_timeout=30).run()
        at.selectbox(key='selected_match_id').set_value('11').run()
        view(at,'Match Replay — F2.1')
        assert opened.call_count==0
        button(at,'Open local replay').click().run()
        assert not at.exception and not at.error
        assert opened.call_count==1
        assert at.get('image')[0].value[0].startswith('data:image/svg+xml;base64,')
        model=at.session_state['_replays']['11'];engine=model['engine']
        assert model['position']==0
        button(at,'+1').click().run()
        assert model['position']==1
        next(x for x in at.number_input if x.label=='Original frame number').set_value(0)
        button(at,'Go to frame').click().run()
        assert model['position']==0
        button(at,'+1').click().run()
        reads=engine.index.reads
        next(x for x in at.checkbox if x.label=='Rotate view 180 degrees').check().run()
        assert engine.index.reads==reads
        select(at,'Replay sequence').set_value('Phase').run()
        assert model['position']==0
        button(at,'Prepare replay exports').click().run()
        assert model['exports'].is_dir() and len(at.get('download_button'))==4
        view(at,'Tracking Quality');view(at,'Match Replay — F2.1')
        assert select(at,'Replay sequence').value=='Phase'
        assert next(x for x in at.checkbox if x.label=='Rotate view 180 degrees').value
        assert opened.call_count==1 and engine.index.reads==reads
        at.selectbox(key='selected_match_id').set_value('22').run()
        assert button(at,'Open local replay').disabled
        assert not at.get('image')
        at.selectbox(key='selected_match_id').set_value('11').run()
        assert select(at,'Replay sequence').value=='Phase' and opened.call_count==1
        assert not at.exception and not at.error


def test_play_pause_navigation_and_switch_pause(contextual_inputs):
    setup_catalog(contextual_inputs)
    at=AppTest.from_file(str(APP),default_timeout=30).run()
    at.selectbox(key='selected_match_id').set_value('11').run();view(at,'Match Replay — F2.1')
    button(at,'Open local replay').click().run()
    model=at.session_state['_replays']['11']
    button(at,'Play / Pause').click().run()
    assert model['playback'].playing
    view(at,'Match Catalog')
    assert not model['playback'].playing
    view(at,'Match Replay — F2.1')
    button(at,'Last').click().run()
    assert model['position']==1
    button(at,'First').click().run()
    assert model['position']==0


def test_only_active_module_runs_and_filters_survive(catalog_fixture):
    with patch('defensive_intelligence.tracking_ui.render_tracking') as tracking, \
         patch('defensive_intelligence.contextual_ui.render_contextual') as contextual, \
         patch('defensive_intelligence.pose_ui.render_pose') as pose:
        at=AppTest.from_file(str(APP),default_timeout=20).run()
        at.selectbox(key='selected_match_id').set_value('11').run()
        assert not any(x.called for x in (tracking,contextual,pose))
        view(at,'Tracking Quality')
        assert tracking.call_count==1 and not contextual.called and not pose.called
        view(at,'Contextual Quality')
        assert contextual.call_count==1 and tracking.call_count==1 and not pose.called
        view(at,'Body Pose Quality')
        assert pose.call_count==1 and contextual.call_count==1 and tracking.call_count==1
    view(at,'Tracking Quality')
    # A second run after restoring the real renderer.
    at.run();select(at,'Tracking timeline interval (seconds)').set_value(10).run()
    view(at,'Match Catalog');view(at,'Tracking Quality')
    assert select(at,'Tracking timeline interval (seconds)').value==10
    at.selectbox(key='selected_match_id').set_value('22').run()
    assert select(at,'Tracking timeline interval (seconds)').value==5
    at.selectbox(key='selected_match_id').set_value('11').run()
    assert select(at,'Tracking timeline interval (seconds)').value==10


def test_future_views_do_not_execute_engines(catalog_fixture):
    at=AppTest.from_file(str(APP),default_timeout=20).run()
    at.selectbox(key='selected_match_id').set_value('11').run()
    view(at,'Tactical Episode Explorer — F2.3')
    assert any('Local match metadata and phases' in x.value for x in at.info)
    assert not at.get('image') and button(at,'Open local episode catalog') is not None
    at.segmented_control(key='main_view').set_value('3 · Defensive Intelligence').run()
    assert any('No calculation starts automatically' in x.value for x in at.info)
    at.segmented_control(key='defensive_view').set_value('Defensive Breakdown — F3.2').run()
    assert any('Detection is explicit' in x.value for x in at.info)
    at.segmented_control(key='defensive_view').set_value('Defensive Recovery — F3.3').run()
    assert any('Breakdown analysis not evaluated' in x.value for x in at.info)
    for name in ('Defensive Readiness — F3.4',):
        at.segmented_control(key='defensive_view').set_value(name).run()
        assert any('Select an official episode' in x.value for x in at.info)
    at.segmented_control(key='main_view').set_value('Scientific Evaluation').run()
    assert any('Future increment' in x.value for x in at.info)
