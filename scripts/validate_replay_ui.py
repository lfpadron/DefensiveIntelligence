"""Explicit local AppTest validation; never executes quality engines or downloads."""
import argparse
from pathlib import Path
import sys
import time
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from streamlit.testing.v1 import AppTest
from defensive_intelligence.catalog import cache_root, cache_path, write_json_atomic
from defensive_intelligence.replay_engine import open_replay
from defensive_intelligence.tracking_quality import peak_memory


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--match',required=True)
    parser.add_argument('--phase',type=int,required=True);parser.add_argument('--output',required=True)
    args=parser.parse_args();root=cache_root()
    if not (root/'metadata/catalog.json').is_file(): raise ValueError('Existing local catalog required')
    result={};app=Path(__file__).resolve().parents[1]/'app.py'
    def button(label): return next(x for x in at.button if x.label==label)
    def select(label): return next(x for x in at.selectbox if x.label==label)
    with patch('defensive_intelligence.replay_ui.open_replay',wraps=open_replay) as opened, \
         patch('defensive_intelligence.catalog.urlopen',side_effect=AssertionError('Network forbidden')):
        started=time.perf_counter();at=AppTest.from_file(str(app),default_timeout=30).run()
        result['app_start_seconds']=time.perf_counter()-started
        at.selectbox(key='selected_match_id').set_value(args.match).run()
        at.segmented_control(key='main_view').set_value('Match Replay, Body Pose & Tactical Explorer').run()
        started=time.perf_counter();button('Open local replay').click().run()
        result['prepare_and_render_seconds']=time.perf_counter()-started
        assert not at.exception and not at.error
        model=at.session_state['_replays'][args.match];engine=model['engine']
        key=next(p['phase_key'] for p in engine.context.phases if p['index']==args.phase)
        select('Replay sequence').set_value('Phase').run()
        select('Replay phase').set_value(key).run()
        button('+1').click().run();position=model['position']
        assert position==1 and at.get('image')
        reads=engine.index.reads
        with patch('defensive_intelligence.replay_engine.fingerprint',side_effect=AssertionError('Unexpected source hash scan')), \
             patch('defensive_intelligence.replay_engine.ensure_index',side_effect=AssertionError('Unexpected index reconstruction')):
            started=time.perf_counter()
            next(x for x in at.checkbox if x.label=='Rotate view 180 degrees').check().run()
            result['visual_filter_seconds']=time.perf_counter()-started
            assert engine.index.reads==reads
            next(x for x in at.checkbox if x.label=='Player trails').check().run()
            result['reads_after_bounded_trail']=engine.index.reads
            result['view_switches_seconds']=[]
            for _ in range(3):
                started=time.perf_counter();at.segmented_control(key='main_view').set_value('Data Quality Inspector').run()
                at.segmented_control(key='quality_view').set_value('Data Explorer').run()
                result['view_switches_seconds'].append(time.perf_counter()-started)
                if 'profile' not in at.session_state: button('Inspect selected file').click().run()
                started=time.perf_counter();at.segmented_control(key='main_view').set_value('Match Replay, Body Pose & Tactical Explorer').run()
                result['view_switches_seconds'].append(time.perf_counter()-started)
                assert model['position']==position and select('Replay phase').value==key
                assert next(x for x in at.checkbox if x.label=='Rotate view 180 degrees').value
            assert opened.call_count==1 and not at.exception and not at.error
        result.update(source_hash_scans_during_filters=0,index_rebuilds_during_navigation=0,
                      prepare_calls=opened.call_count,selected_record=model['position'],render_submission_seconds=model['render_seconds'],
                      peak_memory=peak_memory(),exceptions=0,errors=0)
    write_json_atomic(cache_path(args.output,root),result)
    print(result)


if __name__=='__main__':main()
