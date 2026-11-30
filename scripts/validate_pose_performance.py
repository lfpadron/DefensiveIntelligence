"""Real local AppTest timings and no-rescan instrumentation (no network)."""
import argparse
import json
from pathlib import Path
import sys
import time
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from streamlit.testing.v1 import AppTest
from defensive_intelligence.catalog import write_json_atomic
from defensive_intelligence.tracking_quality import peak_memory


def main():
    p=argparse.ArgumentParser();p.add_argument('match_id');p.add_argument('output',type=Path);args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True);events=[]
    at=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=45).run()
    def check(label,fn):
        start=time.perf_counter();fn();elapsed=time.perf_counter()-start
        assert not at.exception and not at.error,([x.value for x in at.error],[str(x) for x in at.exception])
        events.append(dict(action=label,seconds=elapsed))
    def select(label):return next(x for x in at.selectbox if x.label==label)
    def button(label):return next(x for x in at.button if x.label==label)
    check('select_match',lambda:at.selectbox(key='selected_match_id').set_value(args.match_id).run())
    at.segmented_control(key='main_view').set_value('Match Replay, Body Pose & Tactical Explorer').run()
    at.segmented_control(key='explorer_view').set_value('Body Pose Explorer — F2.2').run()
    select('Body Pose source').set_value('full').run()
    check('initial_full_open',lambda:button('Open prepared Body Pose').click().run())
    engine=at.session_state['_pose_replays'][(args.match_id,'full')]['engine']
    select('Pose sequence').set_value('Phase').run()
    phase=next(p for p in engine.context.phases if p['index']==4)
    select('Pose phase').set_value(phase['phase_key']).run()
    # Prohibit full hashing, source streaming, cache building and quality recomputation after preparation.
    targets=['pose_cache.fingerprint','pose_cache.pose_stream','pose_replay_engine.fingerprint',
             'pose_replay_engine.ensure_cache','replay_index.fingerprint','pose_pipeline.run_pose']
    from contextlib import ExitStack
    with ExitStack() as stack:
        mocks=[stack.enter_context(patch('defensive_intelligence.'+target,side_effect=AssertionError('Unexpected rescan: '+target))) for target in targets]
        check('next_frame',lambda:button('Pose +1').click().run())
        check('individual_3d',lambda:at.segmented_control(key='pose_view_'+args.match_id).set_value('Individual 3D').run())
        check('camera_change',lambda:select('3D camera').set_value('Top (XY)').run())
        check('player_change',lambda:select('Individual player').set_value(next(iter(engine.players))).run())
        check('motion_view',lambda:at.segmented_control(key='pose_view_'+args.match_id).set_value('Motion sequence').run())
        check('layer_change',lambda:next(x for x in at.checkbox if x.label=='Colour provider error').check().run())
        check('to_xy',lambda:at.segmented_control(key='explorer_view').set_value('Match Replay — F2.1').run())
        check('back_pose',lambda:at.segmented_control(key='explorer_view').set_value('Body Pose Explorer — F2.2').run())
        assert not any(m.called for m in mocks)
    write_json_atomic(args.output/'performance-ui.json',dict(passed=True,events=events,full_rescans=0,
        process_peak=peak_memory(),block_reads=engine.index.reads,cache_records=len(engine.cache)))
    print(json.dumps(events,indent=2));print(peak_memory())


if __name__=='__main__':main()
