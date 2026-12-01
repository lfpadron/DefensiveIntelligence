import csv
from copy import deepcopy
from dataclasses import replace
import hashlib
import json
from math import cos, sin, pi, sqrt, dist
from xml.etree import ElementTree

import pytest

from defensive_intelligence.episode_selection import EpisodeSelection, publish_episode
from defensive_intelligence.quality import fingerprint
from defensive_intelligence.replay_index import ensure_index
from defensive_intelligence.replay_engine import ReplayEngine
from defensive_intelligence.shape_contracts import ShapeConfig, analyzed_team, POPULATIONS, VALID
from defensive_intelligence.shape_geometry import geometry, convex_hull
from defensive_intelligence.shape_population import PopulationSelector, role
from defensive_intelligence.shape_temporal import calculate
from defensive_intelligence.shape_summaries import sensitivity, quantile
from defensive_intelligence.shape_graphics import series_points, shape_svg, temporal_figure
from defensive_intelligence.shape_exports import export_shape


def players(points, flags=None):
    return [dict(player_id=i+1, team_id=10, xy=p, detection=(flags or ['detected']*len(points))[i],
                 name=str(i+1), number=i+1) for i, p in enumerate(points)]


def geom(points, ball=(0, 0), flags=None):
    return geometry(players(points, flags), dict(xy=ball, detection='extrapolated'))


@pytest.mark.parametrize('points,area,perimeter,width,depth', [
    ([(0, 0), (2, 0), (2, 2), (0, 2)], 4, 8, 2, 2),
    ([(-3, -1), (3, -1), (3, 1), (-3, 1)], 12, 16, 2, 6),
    ([(0, 0), (3, 0), (0, 4)], 6, 12, 4, 3),
    ([(0, 0), (2, 0), (2, 2), (0, 2), (1, 1)], 4, 8, 2, 2),
])
def test_known_geometry(points, area, perimeter, width, depth):
    r = geom(points)
    assert [r['metrics'][k] for k in ('hull_area', 'hull_perimeter', 'width', 'depth')] == [area, perimeter, width, depth]
    assert len(r['pairs']) == len(points)*(len(points)-1)//2


@pytest.mark.parametrize('points', [[(1, -2)], [(1, -2)]*3, [(-4, -3), (0, 0), (4, 3)], [(0, 0), (0, 2)]])
def test_degenerate_area_is_zero_perimeter_not_applicable(points):
    r = geom(points)
    assert r['metrics']['hull_area'] == 0 and r['statuses']['hull_area'] == 'VALID_ZERO'
    assert r['metrics']['hull_perimeter'] is None and r['statuses']['hull_perimeter'] == 'NOT_APPLICABLE'
    assert r['denominators']['hull_area'] == len(points)


def test_empty_and_one_player_minima_are_not_conflated():
    empty = geom([]); one = geom([(0, 0)])
    assert all(v is None for v in empty['metrics'].values())
    assert set(empty['statuses'].values()) == {'INSUFFICIENT_POPULATION'}
    assert one['metrics']['dispersion_rms'] == 0 and one['metrics']['ball_nearest'] == 0
    assert one['statuses']['pair_mean'] == one['statuses']['ball_second'] == 'INSUFFICIENT_POPULATION'


@pytest.mark.parametrize('angle', [0, pi/2, .27, pi])
def test_rigid_motion_invariance_and_centroid(angle):
    points = [(-3, -2), (4, 1), (-1, 5), (1, 0)]
    transformed = [(x*cos(angle)-y*sin(angle)+100, x*sin(angle)+y*cos(angle)-200) for x, y in points]
    a, b = geom(points), geom(transformed, (100, -200))
    for key in ('hull_area', 'hull_perimeter', 'dispersion_rms', 'pair_mean', 'pair_median', 'nearest_mean', 'ball_centroid'):
        assert b['metrics'][key] == pytest.approx(a['metrics'][key], abs=1e-10)
    if angle == pi/2:
        assert b['metrics']['width'] == pytest.approx(a['metrics']['depth'])
        assert b['metrics']['depth'] == pytest.approx(a['metrics']['width'])


def test_centroid_rms_and_unique_pairs_nearest_ties():
    r = geom([(0, 0), (2, 0), (0, 2), (2, 2)])
    assert r['geometry']['centroid'] == (1, 1)
    assert r['metrics']['dispersion_rms'] == pytest.approx(sqrt(2))
    assert r['metrics']['pair_mean'] == pytest.approx((8+4*sqrt(2))/6)
    assert len(r['pairs']) == 6 and len({tuple(p[:2]) for p in r['pairs']}) == 6
    assert r['players'][0]['nearest_ids'] == [2, 3]
    assert r['metrics']['nearest_sd'] == 0 and r['denominators']['nearest_mean'] == 4
    assert r['denominators']['pair_mean'] == 6


def test_ball_absent_tied_distances_and_detection():
    r = geom([(-1, 0), (1, 0), (5, 0)], flags=['extrapolated', 'detected', 'unknown'])
    assert r['metrics']['ball_nearest'] == r['metrics']['ball_second'] == 1
    assert r['ball_order'][0]['tied_ids'] == [1, 2]
    assert r['ball_order'][0]['detection'] == 'extrapolated' and r['ball_order'][1]['player_id'] == 2
    missing = geom([(0, 0), (1, 1)], None)
    assert missing['statuses']['ball_nearest'] == 'MISSING_DATA' and missing['metrics']['ball_nearest'] is None


@pytest.fixture
def shape_metadata():
    return dict(id=11, pitch_length=105, pitch_width=68, home_team=dict(id=10), away_team=dict(id=20),
        match_periods=[dict(period=1, name='period_1'), dict(period=2, name='period_2')],
        players=[dict(id=i, team_id=10, short_name=f'P{i}', number=i,
            player_role=dict(name='Goalkeeper' if i == 1 else 'Centre back', acronym='GK' if i == 1 else 'CB',
                             position_group='Other' if i == 1 else 'Central Defender'),
            playing_time=dict(by_period=[dict(name='period_1', start_frame=10, end_frame=20),
                                         dict(name='period_2', start_frame=10, end_frame=20)])) for i in (1, 2, 3, 4)])


@pytest.fixture
def shape_engine(tmp_path, shape_metadata):
    path = tmp_path/'xy.jsonl'; records = []
    for period in (1, 2):
        for i in (10, 11, 12, 13, 15):
            ps = [dict(player_id=n, x=x, y=y, is_detected=n != 2) for n, (x, y) in enumerate([(0, 0), (4, 0), (0, 3), (4, 3)], 1)]
            if i == 12: ps = []
            records.append(dict(frame=i, period=period, timestamp=f'00:00:0{(i-10)/10:.1f}',
                player_data=ps, ball_data={} if i == 12 else dict(x=0, y=0, is_detected=True),
                possession=dict(group='home team' if i < 12 else 'away team')))
    path.write_text(''.join(json.dumps(r)+'\n' for r in records), encoding='utf-8')
    index, _ = ensure_index(path, '11', fingerprint(path), tmp_path)
    return ReplayEngine(index, shape_metadata)


def selected():
    return EpisodeSelection('11', 1, None, 'xy', 10, 16, '00:00:00.0', '00:00:00.6')


def test_population_gk_detection_and_denominators(shape_engine):
    s = shape_engine.state(shape_engine.index.frame_rows(1, 10)[0]); selector = PopulationSelector(shape_engine.metadata, 10)
    results = {p: selector.select(s, p) for p in POPULATIONS}
    assert [results[p]['quality']['included'] for p in POPULATIONS] == [4, 3, 3, 2]
    assert [results[p]['quality']['expected_count'] for p in POPULATIONS] == [4, 3, 4, 3]
    assert results['detected_outfield']['quality']['expected_coverage'] == 2/3
    assert results['full_team']['quality']['detection_fraction'] == 3/4
    assert role(shape_engine.metadata['players'][0]) == 'goalkeeper'  # broad Other != unknown GK


@pytest.mark.parametrize('damage', ['missing_gk', 'conflicting_gk', 'substitute'])
def test_unknown_roles_block_outfield_only(shape_engine, damage):
    meta = deepcopy(shape_engine.metadata)
    if damage == 'missing_gk': meta['players'][0]['player_role'] = {}
    elif damage == 'conflicting_gk': meta['players'][0]['player_role']['acronym'] = 'CB'
    else: meta['players'][1]['player_role'] = dict(name='Substitute', acronym='SUB', position_group='Other')
    selector = PopulationSelector(meta, 10); state = shape_engine.state(shape_engine.index.frame_rows(1, 10)[0])
    assert selector.select(state, 'outfield')['statuses']['width'] == 'NOT_EVALUATED'
    assert selector.select(state, 'full_team')['statuses']['width'] in VALID


def test_substitution_expulsion_incomplete_windows_and_no_constant_roster(shape_metadata):
    meta = deepcopy(shape_metadata); meta['players'][1]['playing_time']['by_period'][0]['end_frame'] = 12
    meta['players'][1]['red_card'] = True
    meta['players'][2]['playing_time']['by_period'][0]['start_frame'] = 13
    selector = PopulationSelector(meta, 10)
    assert selector.expected(1, 12, False) == [1, 2, 4]
    assert selector.expected(1, 13, False) == [1, 3, 4]
    assert selector.expected(1, 21, False) == []
    meta['players'][3].pop('playing_time')
    assert PopulationSelector(meta, 10).expected(1, 12, False) is None


def test_invalid_duplicate_unknown_and_unknown_flag_accounting(shape_engine):
    state = shape_engine.state(shape_engine.index.frame_rows(1, 10)[0]); state = deepcopy(state)
    state['players'][0]['original']['x'] = None; state['players'][0]['xy'] = None
    state['players'][1]['detection'] = 'unknown'; state['players'].append(deepcopy(state['players'][2]))
    unknown = deepcopy(state['players'][3]); unknown['player_id'] = 999; state['players'].append(unknown)
    r = PopulationSelector(shape_engine.metadata, 10).select(state, 'full_team')
    assert r['quality']['included'] == 2 and r['quality']['unknown_detection'] == 1
    assert r['quality']['duplicate_identity_observations'] == 2 and r['quality']['unknown_identity_observations'] == 1
    assert r['quality']['xy_availability'] == 2/3


def test_phase_team_is_explicit_fixed_and_ambiguous_rejected(shape_metadata):
    phases = [dict(period=1, index=4, interval_valid=True, team_in_possession_id=20)]
    s = replace(selected(), phase_id=4)
    assert analyzed_team(shape_metadata, phases, s, ShapeConfig()) == 10
    with pytest.raises(ValueError, match='Unique'): analyzed_team(shape_metadata, phases*2, s, ShapeConfig())
    assert analyzed_team(shape_metadata, phases, s, ShapeConfig('User-selected team', 20)) == 20


def test_temporal_empty_gaps_periods_summaries_and_fixed_team(shape_engine):
    bundle = calculate(shape_engine, selected(), ShapeConfig('User-selected team', 10))
    frames = bundle['frames']; assert len(frames) == 5 and {f['period'] for f in frames} == {1}
    assert {f['analyzed_team'] for f in frames} == {10}
    assert {f['tracking_group_team'] for f in frames} == {10, 20}
    empty = frames[2]['populations']['full_team']
    assert empty['metrics']['width'] is None and empty['statuses']['width'] == 'MISSING_DATA'
    assert empty['geometry'] == {} and frames[4]['segment'] == 1
    summary = next(s for s in bundle['summary'] if s['zone'] == 'all' and s['population'] == 'full_team' and s['metric'] == 'width')
    assert summary['evaluable'] == 4 and summary['non_evaluable'] == 1 and summary['coverage'] == .8
    for bin_seconds in (0, .5, 1):
        series = series_points(frames, 'full_team', 'width', bin_seconds)
        assert series.count(None) == 2 and sum(p['count'] for p in series if p) == 4
    assert quantile([0, 10], .25) == 2.5


def test_shared_selection_margins_and_pose_identity(shape_engine):
    selection = replace(selected(), start_frame=11, end_frame=13, start_timestamp='00:00:00.1', end_timestamp='00:00:00.3', seconds_before=.1, seconds_after=.1)
    state = {}; publish_episode(state, selection)
    b = calculate(shape_engine, state['_episode_selections']['11'], ShapeConfig('User-selected team', 10))
    assert [f['zone'] for f in b['frames']] == ['before', 'official', 'official', 'after']
    with pytest.raises(ValueError, match='XY selection'):
        calculate(shape_engine, replace(selection, frame_domain='pose'), ShapeConfig('User-selected team', 10))


def test_sensitivity_zero_denominator_and_missing(shape_engine):
    b = calculate(shape_engine, selected(), ShapeConfig('User-selected team', 10))
    differences = sensitivity(b['frames'][0]); row = next(r for r in differences if r['population'] == 'full_team' and r['metric'] == 'hull_area')
    assert row['all_valid'] == 12 and row['detected_only'] == 6 and row['relative_difference'] == .5
    ball = next(r for r in differences if r['population'] == 'full_team' and r['metric'] == 'ball_nearest')
    assert ball['absolute_difference'] == 0 and ball['relative_difference'] is None and ball['relative_status'] == 'NOT_APPLICABLE'
    assert all(r['status'] == 'NOT_EVALUATED' for r in sensitivity(b['frames'][2]))


def test_exports_hashes_selected_interval_static_and_no_reads(shape_engine, tmp_path):
    b = calculate(shape_engine, selected(), ShapeConfig('User-selected team', 10))
    b.update(cache_key='test', identity=dict(implementation={}), catalog_context=None)
    reads = shape_engine.index.reads
    folder = export_shape(b, tmp_path)
    receipt = json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    for name, info in receipt['files'].items():
        assert hashlib.sha256((folder/name).read_bytes()).hexdigest() == info['sha256']
    with (folder/'defensive-shape-by-frame.csv').open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 20 and {r['period'] for r in rows} == {'1'}
    assert next(r for r in rows if r['frame'] == '12')['width'] == ''
    svg = shape_svg(b, 0, 'full_team'); assert ElementTree.fromstring(svg).tag.endswith('svg')
    assert 'stroke-dasharray' in svg and 'full_team' in svg
    assert '<polygon' not in shape_svg(b, 2, 'full_team')
    figure = temporal_figure(b, 'full_team', 'Width and depth')
    assert figure.data[0].connectgaps is False
    assert shape_engine.index.reads == reads


def test_duplicate_clock_and_nonadjacent_frame_break_segments(shape_engine):
    from defensive_intelligence.shape_temporal import contiguous
    a = dict(period='1', ordinal=1, frame=11, clock_us=100000)
    assert not contiguous(a, dict(a, ordinal=2, frame=12))
    assert not contiguous(a, dict(a, ordinal=2, frame=13, clock_us=200000))
    assert not contiguous(a, dict(a, ordinal=2, period='2', frame=12, clock_us=200000))
    assert contiguous(a, dict(a, ordinal=2, frame=12, clock_us=200000))


def test_ambiguous_metadata_and_unknown_identity_are_not_assigned(shape_engine):
    state = shape_engine.state(shape_engine.index.frame_rows(1, 10)[0])
    meta = deepcopy(shape_engine.metadata); meta['players'].append(dict(meta['players'][0], team_id=20))
    r = PopulationSelector(meta, 10).select(state, 'full_team')
    assert r['quality']['included'] == 3 and r['quality']['duplicate_identity_observations'] == 1
    assert r['quality']['expected_count'] is None and 1 not in [p['player_id'] for p in r['players']]
    unknown = deepcopy(state); unknown['players'] = [dict(state['players'][0], player_id=999)]
    assert PopulationSelector(meta, 10).select(unknown, 'full_team')['statuses']['width'] == 'IDENTITY_UNKNOWN'


def test_no_expected_roster_does_not_create_division_by_zero(shape_engine):
    state = deepcopy(shape_engine.state(shape_engine.index.frame_rows(1, 10)[0])); state['frame'] = 30
    r = PopulationSelector(shape_engine.metadata, 10).select(state, 'full_team')
    assert r['quality']['expected_count'] == 0 and r['quality']['expected_coverage_status'] == 'NOT_APPLICABLE'
    assert r['quality']['expected_coverage'] is None and len(r['quality']['unexpected_ids']) == 4
    assert r['metrics']['width'] == 3  # Observations are retained, not forced into a roster template.
