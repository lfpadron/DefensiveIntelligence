import json
from dataclasses import replace
from xml.etree import ElementTree
import pytest

from defensive_intelligence.replay_index import ensure_index, IndexConfig
from defensive_intelligence.replay_context import ReplayContext
from defensive_intelligence.replay_engine import ReplayEngine
from defensive_intelligence.replay_graphics import ViewConfig, render_svg, screen_xy
from defensive_intelligence.replay_playback import Playback
from defensive_intelligence.replay_exports import export_replay
from defensive_intelligence.quality import fingerprint


def record(frame=10,period=1,players=None,ball=None,timestamp=None):
    return dict(frame=frame,period=period,timestamp=timestamp or f'00:00:{(frame-10)/10:05.2f}',
        player_data=[dict(player_id=7,x=0,y=1,is_detected=True)] if players is None else players,
        ball_data=dict(x=1,y=2,is_detected=False) if ball is None else ball,
        possession=dict(player_id=7,group='home team'))


@pytest.fixture
def indexed(tmp_path):
    path=tmp_path/'original.jsonl'
    records=[record(),record(11,players=[dict(player_id=7,x=1,y=2,is_detected=False)]),
        record(12,players=[],ball={}),record(13),record(20,timestamp='00:00:00.40'),
        record(10,2),record(11,2),record(12,None)]
    path.write_text(''.join(json.dumps(r)+'\n' for r in records),encoding='utf-8')
    observed=fingerprint(path)
    index,metrics=ensure_index(path,'11',observed,tmp_path)
    metadata=dict(id=11,pitch_length=105,pitch_width=68,home_team=dict(id=1),away_team=dict(id=2),
        players=[dict(id=7,team_id=1,short_name='<Test & Player>',number=4)])
    return path,index,observed,metrics,ReplayEngine(index,metadata)


def test_index_exact_offsets_reuse_and_period_isolation(indexed,tmp_path):
    path,index,observed,metrics,_=indexed
    assert not metrics['reused'] and index.meta['records']==8
    again,reused=ensure_index(path,'11',observed,tmp_path)
    assert reused['reused'] and again.database==index.database
    assert index.frame(1,10)['record']['period']==1
    assert index.frame(2,10)['record']['period']==2
    assert len(index.times(1,0,.2))==2 and len(index.times(2,0,.2))==2
    assert [r['frame'] for r in index.frames(1,10,13)]==[10,11,12]
    assert index.frame('unassigned',12)['record']['period'] is None
    assert index.frame(1,999) is None
    assert fingerprint(path)==observed


@pytest.mark.parametrize('damage',['receipt','database','missing'])
def test_incomplete_or_damaged_index_rebuilds(indexed,tmp_path,damage):
    path,index,observed,_,_=indexed
    if damage=='receipt': (index.database.parent/'manifest.json').write_text('{}',encoding='utf-8')
    elif damage=='database': index.database.write_bytes(b'incomplete')
    else: (index.database.parent/'manifest.json').unlink()
    rebuilt,metrics=ensure_index(path,'11',observed,tmp_path)
    assert not metrics['reused'] and rebuilt.frame(1,10)
    assert fingerprint(path)==observed


def test_changed_source_is_rejected(indexed,tmp_path):
    path,index,observed,_,engine=indexed
    first=index.frame_rows(1,10)[0];engine.state(first)
    path.write_bytes(path.read_bytes()+b'\n')
    with pytest.raises(ValueError,match='changed'): engine.state(first)
    with pytest.raises(ValueError): ensure_index(path,'11',observed,tmp_path)


def test_cancelled_index_and_limits_preserve_original(indexed,tmp_path):
    path,_,observed,_,_=indexed
    with pytest.raises(InterruptedError): ensure_index(path,'12',observed,tmp_path,cancel=lambda:True)
    assert not list((tmp_path/'derived').rglob('*.part'))
    with pytest.raises(ValueError,match='line limit'): ensure_index(path,'11',observed,tmp_path,IndexConfig(max_line_bytes=5))
    assert fingerprint(path)==observed


def test_ambiguous_identity_does_not_choose_silently(tmp_path):
    path=tmp_path/'duplicate.jsonl';path.write_text((json.dumps(record())+'\n')*2,encoding='utf-8')
    index,_=ensure_index(path,11,fingerprint(path),tmp_path)
    with pytest.raises(ValueError,match='Ambiguous'): index.frame(1,10)
    assert len(index.frame_rows(1,10))==2


def test_empty_frames_no_carry_forward_and_detection(indexed):
    _,index,_,_,engine=indexed
    one=engine.state(index.frame_rows(1,10)[0]);two=engine.state(index.frame_rows(1,11)[0])
    empty=engine.state(index.frame_rows(1,12)[0])
    assert one['players'][0]['detection']=='detected' and two['players'][0]['detection']=='extrapolated'
    assert empty['players']==[] and empty['ball']['xy'] is None
    assert one['players'][0]['xy']==(0,1)
    assert one['tracking_possession']['player_id']==7 and one['phase_possession']==[]


def test_trails_break_missing_and_frame_gaps(indexed):
    _,index,_,_,engine=indexed
    trails=engine.trails(index.frame_rows(1,11)[0],2)
    assert len(trails)==2 # one player + one ball segment in a continuous pair
    assert next(t for t in trails if t['entity']=='7')['detection']=='mixed'
    assert engine.trails(index.frame_rows(1,12)[0],2)==[]
    assert engine.trails(index.frame_rows(1,13)[0],2)==[]
    assert engine.trails(index.frame_rows(1,20)[0],2)==[]
    assert len(engine.trails(index.frame_rows(2,11)[0],2))==2
    assert engine.trails(index.frame_rows('unassigned',12)[0],2)==[]


def test_graphics_dimensions_originals_escaped_labels_and_rotation(indexed):
    _,index,_,_,engine=indexed;state=engine.state(index.frame_rows(1,10)[0])
    before=json.dumps(state,sort_keys=True)
    config=ViewConfig(names=True,selected=(7,),rotate=True)
    svg=render_svg(state,config)
    ElementTree.fromstring(svg)
    assert 'width="105.0" height="68.0"' in svg and '&lt;Test &amp; Player&gt;' in svg
    assert '#fef08a' in svg and screen_xy((3,5))==(3,-5) and screen_xy((3,5),True)==(-3,5)
    assert json.dumps(state,sort_keys=True)==before
    assert '<rect x="-.85"' not in render_svg(engine.state(index.frame_rows(1,11)[0]),replace(config,extrapolated=False))


def test_context_half_open_phases_endpoint_conflicts_and_overlap(indexed):
    _,index,_,_,engine=indexed
    phase=dict(match_id=11,period=1,frame_start=10,frame_end=12,interval_valid=True,phase_key=1,index=4,
        team_in_possession_id=2,offensive_phase='transition',defensive_phase='defending_transition')
    event=dict(event_key=1,event_id='e',match_id=11,period=1,frame_start=10,frame_end=13,interval_valid=True,time_start='00:01',time_end='00:00.30')
    engine.context=ReplayContext(11,[phase,dict(phase,phase_key=2,index=5)],[event])
    start=engine.state(index.frame_rows(1,10)[0]);inside=engine.state(index.frame_rows(1,11)[0])
    assert len(start['context']['phases'])==2
    assert 'start_clock_conflict' in start['context']['events'][0]['warnings']
    assert inside['context']['events'][0]['association']==['interior_candidate']
    assert engine.state(index.frame_rows(1,12)[0])['context']['phases']==[]
    assert engine.state(index.frame_rows(2,10)[0])['context']['events']==[]
    assert len(index.phase(phase))==2


def test_cached_states_and_layers_do_not_rescan(indexed):
    _,index,_,_,engine=indexed;row=index.frame_rows(1,10)[0]
    for rotate in (False,True,False): render_svg(engine.state(row),ViewConfig(rotate=rotate))
    assert index.reads==1 and len(engine.cache)==1


def test_nonblocking_playback_skips_without_interpolation():
    play=Playback();play.start(10,0,1)
    assert play.advance(10.21,100)==2 and play.skipped==1 and play.presented==1
    play.playing=False
    assert play.advance(20,100)==2
    play.start(20,98,2)
    assert play.advance(21,100)==99 and not play.playing
    assert play.fps==1


def test_exports_original_data_and_visual_metadata(indexed,tmp_path):
    path,index,observed,_,engine=indexed;rows=index.frames(1,10,14)
    folder=export_replay(engine,rows[0],rows,ViewConfig(rotate=True),tmp_path)
    metadata=json.loads((folder/'metadata.json').read_text(encoding='utf-8'))
    assert metadata['visual_transform']=='180 degree rotation' and metadata['sequence_records']==4
    data=json.loads((folder/'sequence.json').read_text(encoding='utf-8'))
    assert data[0]['record']['player_data'][0]['x']==0 and data[2]['record']['player_data']==[]
    assert json.loads((folder/'manifest.json').read_text(encoding='utf-8'))['complete']
    ElementTree.parse(folder/'frame.svg')
    assert fingerprint(path)==observed


def test_same_size_stale_source_hash_is_rejected(indexed,tmp_path):
    path,index,observed,_,_=indexed
    data=path.read_bytes().replace(b'"x": 0',b'"x": 9',1)
    path.write_bytes(data)
    assert path.stat().st_size==observed['size_bytes']
    with pytest.raises(ValueError,match='hash differs'): ensure_index(path,11,observed,tmp_path)


def test_binary_offsets_unicode_crlf_and_malformed_records(tmp_path):
    path=tmp_path/'unicode.jsonl'
    path.write_bytes((json.dumps(dict(record(),note='é球'),ensure_ascii=False)+'\r\n\r\ninvalid\r\n'+json.dumps(record(-1))).encode('utf-8'))
    index,_=ensure_index(path,11,fingerprint(path),tmp_path)
    assert index.meta['records']==3 and index.meta['blank_lines']==1
    assert index.frame(1,10)['record']['note']=='é球'
    invalid=index.query('valid=0')[0]
    assert index.read(invalid)['record'] is None
    negative=index.query('frame IS NULL AND valid=1')[0]
    assert index.read(negative)['record']['frame']==-1


@pytest.mark.parametrize('start,end',[(2,1),(float('nan'),1),(0,float('inf'))])
def test_time_intervals_reject_bad_bounds(indexed,start,end):
    with pytest.raises(ValueError): indexed[1].times(1,start,end)


def test_index_configuration_and_sequence_limits(indexed,tmp_path):
    path,_,observed,_,_=indexed
    index,metrics=ensure_index(path,11,observed,tmp_path,IndexConfig(max_sequence_records=2))
    assert not metrics['reused']
    with pytest.raises(ValueError,match='narrow'): index.frames(1,10,30)
    with pytest.raises(ValueError): IndexConfig(max_records=0)
    with pytest.raises(ValueError): index.phase(dict(match_id=22,interval_valid=True))


def test_outside_pitch_and_unknown_positions_remain_visible(indexed):
    _,index,_,_,engine=indexed;state=engine.state(index.frame_rows(1,10)[0])
    state['players'][0].update(xy=(80,40),detection='unknown')
    svg=render_svg(state,ViewConfig(selected=(7,)))
    root=ElementTree.fromstring(svg);bounds=list(map(float,root.attrib['viewBox'].split()))
    assert bounds[0]+bounds[2]>=84 and bounds[1]<=-44
    assert 'translate(80 -40)' in svg and 'L 1.1 0' in svg
    assert 'translate(-80 40)' in render_svg(state,ViewConfig(rotate=True))


def test_export_refuses_mixed_periods(indexed,tmp_path):
    _,index,_,_,engine=indexed
    one=index.frame_rows(1,10)[0];two=index.frame_rows(2,10)[0]
    with pytest.raises(ValueError,match='cross periods'):
        export_replay(engine,one,[one,two],ViewConfig(),tmp_path)


def test_context_parser_excludes_all_event_coordinates(tmp_path):
    from defensive_intelligence.replay_context import read_context
    p=tmp_path/'events.csv'
    p.write_text('match_id,period,frame_start,frame_end,event_id,event_type,x_start,y_start,possession_epv_total\n11,1,10,12,e1,on_ball_engagement,99,88,0.25\n',encoding='utf-8')
    events=read_context(p,11)
    assert 'x_start' not in events[0] and events[0]['delivered_fields']=={'possession_epv_total':'0.25'}
    with pytest.raises(ValueError,match='match ID'): read_context(p,22)


def test_saved_context_report_reuse_requires_matching_checksum(tmp_path):
    from defensive_intelligence.replay_context import saved_quality
    from defensive_intelligence.catalog import write_json_atomic
    sources={k:{'sha256':k} for k in ('match','tracking','events','phases')}
    folder=tmp_path/'derived/contextual-quality/identity/run';folder.mkdir(parents=True)
    path=folder/'contextual-sync-summary.json';write_json_atomic(path,dict(status='WARNING'))
    receipt=dict(count_exact=True,original_unchanged=True,identity=dict(hashes={k:k for k in sources}),
                 files={path.name:fingerprint(path)})
    write_json_atomic(folder/'manifest.json',receipt)
    assert 'contextual-quality' in saved_quality(tmp_path,sources)
    path.write_text('{}',encoding='utf-8')
    assert saved_quality(tmp_path,sources)=={}
