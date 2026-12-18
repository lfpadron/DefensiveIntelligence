import json
from pathlib import Path
from unittest.mock import patch
from streamlit.testing.v1 import AppTest
from defensive_intelligence.catalog import local_path
from defensive_intelligence.tracking_quality import analyze_tracking
from test_tracking_quality import frame
from test_app import button, metric

APP=Path(__file__).resolve().parents[1]/'app.py'


def test_tracking_analysis_exports_and_no_automatic_rescan(catalog_fixture,monkeypatch,tmp_path):
    root,snapshot,_=catalog_fixture
    path=local_path('11','tracking',snapshot['manifest'],root)
    path.write_text('\n'.join(json.dumps(frame(n)) for n in range(3))+'\n',encoding='utf-8')
    monkeypatch.chdir(tmp_path)
    with patch('defensive_intelligence.tracking_ui.analyze_tracking',wraps=analyze_tracking) as scans:
        at=AppTest.from_file(str(APP),default_timeout=20).run()
        at.selectbox(key='selected_match_id').set_value('11').run()
        assert scans.call_count==0
        button(at,'Analyze complete XY tracking').click().run()
        assert not at.exception and not at.error
        assert metric(at,'Tracking frames (complete scan)')=='3'
        assert scans.call_count==1
        assert at.session_state['tracking_quality'][1]['original_unchanged']
        next(x for x in at.selectbox if x.label=='Tracking timeline interval (seconds)').set_value(10).run()
        assert scans.call_count==1
        assert at.session_state['tracking_quality'][1]['configuration']['bin_seconds']==5
        button(at,'Analyze complete XY tracking').click().run()
        assert scans.call_count==2
        assert at.session_state['tracking_quality'][1]['configuration']['bin_seconds']==10
        assert not at.exception and not at.error
        assert len(list(Path(at.session_state['tracking_quality'][2]).glob('tracking-quality-*')))==5


def test_tracking_confirmation_scoped_to_match(catalog_fixture,monkeypatch):
    root,snapshot,_=catalog_fixture
    monkeypatch.setenv('DI_TRACKING_MATCH_IDS','11, 33')
    descriptor={'repository':'SkillCorner/opendata','match_id':'11','revision':'a'*40,'expected':{'size_bytes':999,'sha256':'b'*64},'git_lfs_oid_sha256':'b'*64}
    def download(mid,manifest,tree,cache,**kwargs):
        assert mid=='11' and kwargs['confirmed'] is True and kwargs['allowed_match_ids']=={'11'}
        p=local_path(mid,'tracking',manifest,cache)
        assert p is not None
        p.write_text(json.dumps(frame())+'\n',encoding='utf-8')
        return p,{'status':'PASS'}
    with patch('defensive_intelligence.tracking_download.resolve_tracking',return_value=descriptor),patch('defensive_intelligence.tracking_download.download_tracking',side_effect=download) as transfer:
        at=AppTest.from_file(str(APP),default_timeout=20).run()
        at.selectbox(key='selected_match_id').set_value('11').run()
        assert not button(at,'Prepare XY download').disabled
        button(at,'Prepare XY download').click().run()
        button(at,'Download XY').click().run()
        assert transfer.call_count == 0
        assert any('999 bytes' in x.value for x in at.text)
        button(at,'Confirm').click().run()
        assert transfer.call_count==1 and not at.exception and not at.error
        at.selectbox(key='selected_match_id').set_value('22').run()
        assert button(at,'Prepare XY download').disabled
        assert transfer.call_count==1


def test_tracking_no_default_download_authorization(catalog_fixture,monkeypatch):
    monkeypatch.delenv('DI_TRACKING_MATCH_IDS',raising=False)
    at=AppTest.from_file(str(APP),default_timeout=20).run()
    at.selectbox(key='selected_match_id').set_value('11').run()
    assert not button(at,'Prepare XY download').disabled
    assert not any(x.label == 'Confirm' for x in at.button)
    assert button(at,'Analyze complete XY tracking').disabled
    assert not at.exception and not at.error
