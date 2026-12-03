from dataclasses import asdict
from copy import deepcopy
from types import SimpleNamespace
from unittest.mock import patch
import hashlib,json
import pytest
from streamlit.testing.v1 import AppTest
from test_episode_selection import engines,selection
from test_contextual import contextual_metadata
from defensive_intelligence.workbench_state import WorkbenchState,PlaybackController,PERSPECTIVES,in_region,apply_graph_selection
from defensive_intelligence.workbench_runtime import WorkbenchRuntime,frame_reference
from defensive_intelligence.workbench_graphics import action_figure,action_svg,contextual_metrics
from defensive_intelligence.workbench_exports import export_workbench


@pytest.fixture
def workbench(tmp_path,contextual_metadata):
    xy,pose=engines(tmp_path,contextual_metadata)
    shape=SimpleNamespace(mid='11',root=tmp_path,xy=xy,metadata=contextual_metadata,sources={},data={'episodes':[]},unchanged=xy.unchanged)
    runtime=WorkbenchRuntime('11',{}, {},tmp_path,selection(seconds_before=.1,seconds_after=.3),shape=shape,pose=pose)
    return runtime,WorkbenchState(asdict(runtime.selection))


def test_serializable_state_keeps_distinct_frame_domains(workbench):
    r,s=workbench;s.seek(200000);r.snapshot(s)
    assert s.source_references['xy']['frame']==2 and s.source_references['pose']['frame']==5
    assert s.source_references['xy']['status']=='Verified exact association'
    copy=WorkbenchState(**json.loads(json.dumps(s.plain())))
    assert copy.requested_us==s.requested_us and copy.selection==s.selection


@pytest.mark.parametrize('clock,xy,pose',[(100000,True,False),(120000,False,True),(200000,True,True),(220000,False,False)])
def test_source_resolution_no_nearest(workbench,clock,xy,pose):
    r,s=workbench;s.seek(clock);r.snapshot(s)
    assert (s.source_references['xy']['frame'] is not None)==xy
    assert (s.source_references['pose']['frame'] is not None)==pose


def test_duplicate_clocks_and_periods_cannot_be_merged():
    row=dict(period='1',clock_us=100000,frame=1,ordinal=0)
    assert frame_reference([row,dict(row,period='2')],1,100000,'xy')[0]['frame']==1
    assert frame_reference([row,row],1,100000,'xy')[0]['status']=='Temporal conflict'
    assert frame_reference([row],1,100000,'xy','Invalid interval')[1] is None


@pytest.mark.parametrize('kind',['Official phase start','Candidate onset','Candidate confirmation','Representative peak','Indicator peak','Evaluated end','Recovery first return','Dynamic event','User-selected frame'])
def test_key_moment_preserves_provenance_and_uncertainty(workbench,kind):
    _,s=workbench;m=dict(kind=kind,clock_us=200000,period=1,frame=2,frame_domain='xy',candidate_id='example',uncertain=True,censoring=['END'],provenance='hash')
    s.choose_moment(m);assert s.key_moment==m and s.candidate=='example' and not s.playing


@pytest.mark.parametrize('perspective',PERSPECTIVES)
def test_perspective_switch_keeps_time_player_and_region(workbench,perspective):
    r,s=workbench;s.seek(100000);s.player_id=1;s.set_region((-10,-5,10,5));s.playing=True
    s.switch(perspective);r.snapshot(s)
    assert s.requested_us==100000 and s.player_id==1 and s.region==(-10,-5,10,5) and not s.playing


def test_nominal_stepping_preserves_missing_slots(workbench):
    r,s=workbench;c=PlaybackController();s.seek(100000);s.switch('Regional Pose View')
    c.move(s,1,r.origin('pose'));assert s.requested_us==120000
    c.move(s,-1,r.origin('pose'));assert s.requested_us==80000
    r.rows['pose']=[x for x in r.rows['pose'] if x['clock_us']!=120000]
    c.move(s,1,r.origin('pose'));assert s.requested_us==120000 and r.snapshot(s) is None


def test_wall_clock_playback_skips_measured_slots_stops_at_end(workbench):
    r,s=workbench;c=PlaybackController();c.start(s,10.);c.advance(s,10.35,r.origin('xy'))
    assert s.requested_us==300000 and c.skipped==2 and c.fps>0
    c.advance(s,20,r.origin('xy'));assert not s.playing and s.requested_us<s.interval[1]


@pytest.mark.parametrize('bad',[(-1,1,-2,3),(0,0,0,2),(0,0,float('inf'),2)])
def test_invalid_regions_rejected(workbench,bad):
    with pytest.raises(ValueError):workbench[1].set_region(bad)


def test_region_membership_uses_original_anchor_not_joints(workbench):
    _,s=workbench;apply_graph_selection(s,{'selection':{'box':[dict(x=[-2,3],y=[-1,4])]}},'action')
    assert in_region({'xy':[3,4]},s.region)
    assert not in_region({'xy':None,'joints':[dict(xyz=[0,0,0])]},s.region)
    before=s.requested_us;s.set_region(None);assert s.requested_us==before


def test_bidirectional_graph_selection_player_and_clock(workbench):
    _,s=workbench;apply_graph_selection(s,{'selection':{'points':[{'customdata':['player',1]}]}},'action');assert s.player_id==1
    apply_graph_selection(s,{'selection':{'points':[{'customdata':[1,'xy',2,1,'hash',200000]}]}},'timeline');assert s.requested_us==200000
    apply_graph_selection(s,{'selection':{'points':[{'customdata':[1,1,120000,'hash']}]}},'matrix');assert s.perspective=='Individual Analysis' and s.requested_us==120000
    with pytest.raises(ValueError):s.seek(100000,2)


def test_empty_pose_never_blocks_tactical(workbench):
    r,s=workbench;r.pose=None;r.rows.pop('pose');s.seek(200000)
    assert r.snapshot(s) is not None
    s.switch('Individual Analysis');assert r.snapshot(s) is None
    assert 'No exact observation' in action_svg(r,s,None)


def test_unavailable_player_has_no_skeleton_or_fake_metric(workbench):
    r,s=workbench;s.seek(200000);s.switch('Individual Analysis');s.player_id=999
    snap=r.snapshot(s);fig=action_figure(r,s,snap)
    assert not fig.data and 'unavailable' in action_svg(r,s,snap)
    assert contextual_metrics(r,s,snap)['status']=='Compatible Readiness observation unavailable'


def test_reuse_window_state_and_release_without_deleting(workbench):
    r,s=workbench;s.seek(200000);r.snapshot(s);reads=r.shape.xy.index.reads;queries=r.window_queries
    for _ in range(3):
        for p in PERSPECTIVES:s.switch(p);r.snapshot(s);action_figure(r,s,r.snapshot(s))
    assert r.window_queries==queries
    s.switch('Tactical View');r.snapshot(s);assert r.shape.xy.index.reads==reads
    paths=list(r.root.rglob('*'));r.release();assert not r.states and not r.evidence and all(p.exists() for p in paths)


def test_export_hashes_no_full_historical_payloads_and_portability(workbench,tmp_path,monkeypatch):
    r,s=workbench;s.seek(200000);snap=r.snapshot(s);other=tmp_path/'other';other.mkdir();monkeypatch.chdir(other)
    folder=export_workbench(r,s,snap);manifest=json.loads((folder/'manifest.json').read_text())
    assert len(manifest['files'])==7
    for name,info in manifest['files'].items():assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==info['sha256']
    assert str(r.root) not in (folder/'workbench-state.json').read_text()


def test_apptest_exclusive_views_players_graphs_and_no_analysis(workbench):
    r,s=workbench;s.seek(200000)
    def app():
        import streamlit as st
        from defensive_intelligence.workbench_ui import render_workbench
        render_workbench('11',{}, {},st.session_state['root'])
    at=AppTest.from_function(app,default_timeout=30);at.session_state['root']=r.root
    model=dict(state=s,runtime=r,controller=PlaybackController(),measurements=[],exports=None)
    at.session_state['_workbenches']={'11':model};at.session_state['_episode_selections']={'11':s.selection}
    with patch.object(r.resolver,'raw',side_effect=AssertionError('Unexpected analysis reload')):
        at.run();assert not at.exception
        for p in PERSPECTIVES:
            at.segmented_control(key='wb_perspective_11').set_value(p).run();assert not at.exception
            assert len(at.get('plotly_chart'))==1
        at.selectbox(key='wb_player_11').set_value(1).run();assert s.player_id==1 and not at.exception
        at.button(key='wb_next').click().run();assert s.requested_us==240000
        at.button(key='wb_play').click().run();assert s.playing and not at.exception
        assert at.slider(key='wb_live_time_11').disabled
        at.button(key='wb_pause').click().run();assert not s.playing and not at.exception
        assert not at.slider(key='wb_time_11').disabled
        at.button(key='wb_return').click().run();assert not at.exception


def test_missing_shape_metrics_are_explicit(workbench):
    r,s=workbench;s.seek(200000)
    assert contextual_metrics(r,s,r.snapshot(s))['status']=='Compatible Shape observation unavailable'


def test_layers_do_not_leave_hidden_player_markers(workbench):
    r,s=workbench;s.seek(200000);s.layers=[]
    assert not action_figure(r,s,r.snapshot(s)).data


def test_manual_original_frame_rejects_missing_clock(workbench):
    r,s=workbench;s.seek(200000);r.manual_moment(s)
    assert s.key_moment['frame']==2 and s.key_moment['origin']=='User'
    s.seek(220000)
    with pytest.raises(ValueError,match='exact original'):r.manual_moment(s)


def test_cross_result_parents_are_supplied_to_resolver(workbench):
    r,_=workbench;seen=[]
    def resolve(engine,key,request):
        seen.append(request.parents)
        return dict(status='Missing result',engine=engine)
    with patch.object(r.resolver,'resolve',side_effect=resolve):
        r.load_results({'shape':'first','breakdown':'second','recovery':'third'})
    assert seen and all(p=={'shape':'first','breakdown':'second','recovery':'third'} for p in seen)


def test_equal_clocks_do_not_override_frame_mapping_conflict(workbench):
    r,s=workbench;s.seek(200000)
    r.rows['pose']=[dict(row,frame=999) if row['clock_us']==200000 else row for row in r.rows['pose']]
    r.snapshot(s)
    assert all(ref['status']=='Temporal conflict' for ref in s.source_references.values())


def test_foreign_dataclass_selection_after_module_reload(workbench):
    from dataclasses import fields,make_dataclass
    r,_=workbench;original=r.request_bounds
    old=make_dataclass('EarlierEpisodeSelection',[(f.name,f.type) for f in fields(r.selection)])
    r.selection=old(**asdict(r.selection));assert r.request_bounds==original
    r.rows.clear();r.prepare();assert r.rows['xy'] and r.rows['pose']


def test_unknown_serialized_version_is_rejected(workbench):
    _,s=workbench
    with pytest.raises(ValueError,match='version'):WorkbenchState(**dict(s.plain(),schema_version='future'))


def test_graphical_region_never_changes_selected_player(workbench):
    _,s=workbench;s.player_id=1
    event={'selection':{'box':[{'x':[0,10],'y':[0,10]}],'points':[{'customdata':['player',2]}]}}
    apply_graph_selection(s,event,'action');assert s.player_id==1 and s.region==(0,0,10,10)
    s.interaction='Select player';apply_graph_selection(s,event,'action');assert s.player_id==2
    event['selection']['points'].append({'customdata':['player',3]})
    with pytest.raises(ValueError,match='exactly one'):apply_graph_selection(s,event,'action')


def test_delayed_paused_slider_event_cannot_reset_playback(workbench):
    from defensive_intelligence.workbench_ui import seek_timeline
    _,s=workbench;s.seek(200000);s.playing=True
    with patch('defensive_intelligence.workbench_ui.st.session_state',{'slider':.1}):
        seek_timeline({'state':s},'slider')
        assert s.playing and s.requested_us==200000
        s.playing=False;seek_timeline({'state':s},'slider')
        assert not s.playing and s.requested_us==100000


def test_deselecting_perspective_retains_one_active_view(workbench):
    from defensive_intelligence.workbench_ui import change_perspective
    _,s=workbench;prior=s.perspective
    with patch('defensive_intelligence.workbench_ui.st.session_state',{'view':None}),patch('defensive_intelligence.workbench_ui.st.rerun'):
        change_perspective({'state':s},'view')
    assert s.perspective==prior
