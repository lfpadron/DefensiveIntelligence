from pathlib import Path
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from defensive_intelligence.catalog import write_json_atomic,local_path
from defensive_intelligence.pose_pipeline import run_pose,TABLES,SUMMARIES
from test_contextual import contextual_inputs,contextual_metadata
from test_pose_quality import pose_inputs
from test_app import button,metric

APP=Path(__file__).resolve().parents[1]/'app.py'


def select(at,label):return next(x for x in at.selectbox if x.label==label)


def catalog(inputs):
    root,manifest,tree,paths,sample=inputs
    manifest.setdefault('matches',{'11':{'file':'raw/11.jsonl.zip'}})
    manifest.setdefault('files',{'raw/11.jsonl.zip':{'size_bytes':100,'sha256':'c'*64}})
    write_json_atomic(root/'metadata/catalog.json',{'matches':[{'id':11,'home_team':{'short_name':'A'},'away_team':{'short_name':'B'}}],
        'manifest':manifest,'tree':tree,'source':tree['_source']})
    return root,manifest,tree


def test_pose_ui_analysis_schematic_filters_exports_and_saved_report(pose_inputs,monkeypatch,tmp_path):
    root,manifest,tree=catalog(pose_inputs);monkeypatch.chdir(tmp_path)
    with patch('defensive_intelligence.pose_ui.run_pose',wraps=run_pose) as scans:
        at=AppTest.from_file(str(APP),default_timeout=30).run()
        at.selectbox(key='selected_match_id').set_value('11').run()
        assert not at.exception and not at.error and scans.call_count==0
        button(at,'Analyze Body Pose quality').click().run()
        assert not at.exception and not at.error and scans.call_count==1
        assert metric(at,'Body Pose frame records')=='2' and metric(at,'Body Pose joint observations')=='58'
        assert at.session_state['pose_quality'][2]['stage_a']['approved']
        folder=Path(at.session_state['pose_quality'][3]);assert all((folder/n).is_file() for n in [*TABLES,*SUMMARIES])
        for value in ['Median estimated error','P90 estimated error','Within error scenario']:
            select(at,'Skeleton quality metric').set_value(value).run()
        select(at,'Skeleton error scenario (cm)').set_value(20.0).run()
        next(x for x in at.slider if x.label.startswith('Body Pose time window')).set_value((0.0,.4)).run()
        select(at,'Body Pose bin size (seconds)').set_value(10).run()
        assert scans.call_count==1 and at.session_state['pose_quality'][2]['configuration']['bin_seconds']==5
        button(at,'Load saved Body Pose report').click().run()
        assert not at.exception and not at.error and scans.call_count==1


def test_pose_ui_full_download_requires_stage_a_authorization_and_confirmation(pose_inputs,monkeypatch):
    root,manifest,tree=catalog(pose_inputs);monkeypatch.setenv('DI_POSE_MATCH_IDS','11, 22')
    source={'repository':'SkillCorner/opendata-bodypose','manifest_revision':'a'*40,'match_id':'11','revision':'b'*40,'expected':{'size_bytes':100,'sha256':'c'*64}}
    def download(mid,m,t,cache,**kw):
        assert mid=='11' and kw['confirmed'] and kw['allowed_match_ids']=={'11'}
        p=local_path(mid,'pose',m,cache)
        assert p is not None
        p.parent.mkdir(parents=True,exist_ok=True)
        p.write_bytes(b'synthetic zip')
        return p,{'status':'PASS'}
    with patch('defensive_intelligence.pose_download.resolve_pose',return_value=source),patch('defensive_intelligence.pose_download.download_pose',side_effect=download) as transfer:
        at=AppTest.from_file(str(APP),default_timeout=30).run()
        at.selectbox(key='selected_match_id').set_value('11').run()
        assert button(at,'Prepare Body Pose download').disabled
        button(at,'Analyze Body Pose quality').click().run()
        assert not button(at,'Prepare Body Pose download').disabled
        button(at,'Prepare Body Pose download').click().run()
        button(at,'Download Body Pose').click().run()
        assert transfer.call_count == 0
        button(at,'Confirm').click().run()
        assert transfer.call_count==1 and not at.exception and not at.error


def test_pose_ui_no_default_download_and_missing_files(catalog_fixture,monkeypatch):
    monkeypatch.delenv('DI_POSE_MATCH_IDS',raising=False)
    at=AppTest.from_file(str(APP),default_timeout=20).run()
    at.selectbox(key='selected_match_id').set_value('11').run()
    assert button(at,'Prepare Body Pose download').disabled and button(at,'Analyze Body Pose quality').disabled
    assert not at.exception and not at.error
