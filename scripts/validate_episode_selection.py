"""Validate externally supplied episodes using already-local indexes and real app state."""
import argparse
from contextlib import ExitStack
from dataclasses import asdict,replace
from pathlib import Path
import sys
import time
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from streamlit.testing.v1 import AppTest
from defensive_intelligence.catalog import cache_root,load_catalog,local_path,write_json_atomic
from defensive_intelligence.episode_selection import EpisodeSelection,publish_episode,resolve_episode
from defensive_intelligence.quality import fingerprint


def main():
    parser=argparse.ArgumentParser();parser.add_argument('match_id');parser.add_argument('phase_id',type=int)
    parser.add_argument('output',type=Path);args=parser.parse_args()
    root=cache_root();_,manifest,_,_=load_catalog(root)
    paths={}
    for kind in ('match','tracking','events','phases','pose_sample','pose'):
        path=local_path(args.match_id,kind,manifest,root)
        if path is None or not path.is_file():raise ValueError(f'Already-local {kind} required')
        paths[kind]=path
    before={k:fingerprint(p) for k,p in paths.items()}
    at=AppTest.from_file(str(Path(__file__).resolve().parents[1]/'app.py'),default_timeout=45).run()
    def button(label):return next(x for x in at.button if x.label==label)
    def view(label):at.segmented_control(key='explorer_view').set_value(label).run()
    def check():assert not at.exception and not at.error,([str(x) for x in at.exception],[x.value for x in at.error])
    at.selectbox(key='selected_match_id').set_value(args.match_id).run()
    at.segmented_control(key='main_view').set_value('Match Replay, Body Pose & Tactical Explorer').run()
    view('Match Replay — F2.1');button('Open local replay').click().run();check()
    xy=at.session_state['_replays'][args.match_id];engine=xy['engine']
    phase=next(p for p in engine.context.phases if p['index']==args.phase_id)
    first=engine.index.frame_rows(phase['period'],phase['frame_start'])[0]
    end=engine.index.frame_rows(phase['period'],phase['frame_end'])[0]
    selection=EpisodeSelection(args.match_id,phase['period'],args.phase_id,'xy',first['frame'],end['frame'],
        first['timestamp'],end['timestamp'],2,3)
    common={};publish_episode(common,selection)
    for key,value in common.items():at.session_state[key]=value
    at.run();check()
    view('Body Pose Explorer — F2.2')
    next(x for x in at.selectbox if x.label=='Body Pose source').set_value('full').run()
    button('Open prepared Body Pose').click().run();check()
    body=at.session_state['_pose_replays'][(args.match_id,'full')]
    forward_xy=xy['episode_metadata']
    targets=['pose_cache.fingerprint','pose_cache.pose_stream','pose_replay_engine.fingerprint',
             'pose_replay_engine.ensure_cache','replay_index.fingerprint','pose_pipeline.run_pose']
    with ExitStack() as stack:
        mocks=[stack.enter_context(patch('defensive_intelligence.'+target,side_effect=AssertionError('Unexpected rescan: '+target))) for target in targets]
        assert xy['episode_metadata']['token']==body['episode_metadata']['token']
        rows,meta=resolve_episode(body['engine'],selection)
        assert meta['records']>meta['base_records'] and all(r['period']==str(phase['period']) for r in rows)
        # A pose-only boundary remains distinct when the episode is received by XY.
        base,_=resolve_episode(body['engine'],replace(selection,seconds_before=0,seconds_after=0))
        pose_engine=body['engine'];probe=base[len(base)//2]
        player_id=next(p['player_id'] for p in pose_engine.state(probe)['players'] if p['available_joints'])
        player_timings=[]
        pose_engine.cache.clear();pose_engine.index.blocks.clear()
        for label in ('empty_application_lru','repeat'):
            started=time.perf_counter();player=next(p for p in pose_engine.state(probe)['players'] if p['player_id']==player_id)
            player_timings.append(dict(condition=label,milliseconds=(time.perf_counter()-started)*1000,
                player_id=player_id,frame=probe['frame'],joints=len(player['joints'])))
        last=body['engine'].index.frame_rows(phase['period'],meta['mapped_end_frame_exclusive'])[0]
        reverse=EpisodeSelection(args.match_id,phase['period'],args.phase_id,'pose',base[0]['frame'],last['frame'],
            base[0]['timestamp'],last['timestamp'])
        common={};publish_episode(common,reverse)
        for key,value in common.items():at.session_state[key]=value
        at.run();check();button('Pose +1').click().run();check()
        view('Match Replay — F2.1');check()
        reverse_metadata=dict(xy=xy['episode_metadata'],pose=body['episode_metadata'])
        assert reverse_metadata['xy']['token']==reverse_metadata['pose']['token']
        assert reverse_metadata['xy']['endpoint_verification']=={'start':'verified','end':'verified'}
        button('Release shared episode').click().run();check()
        view('Body Pose Explorer — F2.2');check();assert body['episode_metadata'] is None
        assert not any(m.called for m in mocks)
    after={k:fingerprint(p) for k,p in paths.items()};assert before==after
    result=dict(passed=True,selection=asdict(selection),forward_xy=forward_xy,forward_pose=meta,reverse=reverse_metadata,
        player_in_frame_timings=player_timings,os_cache_purged=False,
        full_rescans_during_navigation=0,originals_unchanged=True,sources_before=before,sources_after=after)
    write_json_atomic(args.output/'episode-selection.json',result)
    print('PASS: shared real episode, both frame domains, padding, release, no rescans; six original hashes unchanged')
    print('Forward XY base/padded:',forward_xy['base_records'],forward_xy['records'],
        '; pose:',meta['base_records'],meta['records']);print(player_timings)


if __name__=='__main__':main()
