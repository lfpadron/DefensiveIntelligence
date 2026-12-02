"""Bounded read-only indexed observations, reusable geometry and external derivatives."""
from collections import Counter
from dataclasses import asdict
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import time
from typing import Any, cast
from .catalog import write_json_atomic
from .contextual_contracts import clock_seconds
from .episode_runtime import digest, window_details
from .episode_selection import parse_selection
from .pose_replay_engine import open_pose
from .readiness_anchors import verify_anchor
from .readiness_contracts import VERSION
from .readiness_geometry import anatomical
from .readiness_context import relative_target, delivered_context
from .readiness_temporal import validity, dynamics
from .readiness_movement import movement_edges, analyze_movement
from .readiness_sensitivity import sensitivity
from .readiness_circular import relative
from .shape_runtime import source_identity

MAX_BYTES = 128*1024**2
IMPLEMENTATION = ('readiness_contracts.py', 'readiness_circular.py', 'readiness_geometry.py', 'readiness_context.py',
    'readiness_temporal.py', 'readiness_movement.py', 'readiness_sensitivity.py', 'readiness_anchors.py', 'readiness_runtime.py')


def implementation_hashes():
    return {n: hashlib.sha256(Path(__file__).with_name(n).read_bytes()).hexdigest() for n in IMPLEMENTATION}


class ReadinessRuntime:
    def __init__(self, shape, manifest=None, tree=None, scope='sample', pose=None):
        started = time.perf_counter(); self.shape = shape; self.root = shape.root; self.mid = shape.mid
        self.pose = pose or open_pose(self.mid, scope, manifest, tree, self.root, build=False, xy_engine=shape.xy)
        self.pose.unchanged(); self.shape.unchanged()
        if str(self.pose.index.mid) != self.mid: raise ValueError('Pose match differs')
        for kind, source in shape.sources.items():
            if self.pose.sources.get(kind, {}).get('sha256') != source['sha256']: raise ValueError('Pose/XY source identity differs')
        self.sources = source_identity(self.pose.sources); self.states = {}; self.geometry = {}; self.results = {}
        self.last_access = {}; self.initial_seconds = time.perf_counter()-started; self.read_count = 0

    def unchanged(self): self.shape.unchanged(); self.pose.unchanged()

    def prepare(self, selection):
        selection = parse_selection(selection); self.unchanged()
        started = time.perf_counter(); rows, window = window_details(self.pose, selection); query_seconds = time.perf_counter()-started
        started = time.perf_counter(); reads = self.read_count
        xy_reads = self.pose.xy_engine.index.reads if self.pose.xy_engine is not None else 0
        for row in rows:
            if row['ordinal'] not in self.states:
                self.states[row['ordinal']] = self.pose.state(row); self.read_count += 1
        self.last_preparation = dict(index_query_seconds=query_seconds, pose_states_with_exact_xy_seconds=time.perf_counter()-started,
            pose_state_reads=self.read_count-reads, exact_xy_index_reads=(self.pose.xy_engine.index.reads-xy_reads) if self.pose.xy_engine is not None else 0)
        return rows, window

    def analyze(self, selection, anchor, team_id, players, config):
        started = time.perf_counter(); selection = parse_selection(selection); self.unchanged()
        if anchor.match_id != self.mid or anchor.period != selection.period: raise ValueError('Anchor match/period differs')
        if selection.match_id != self.mid: raise ValueError('Selection match differs')
        players = sorted(set(players))
        metadata = self.pose.players
        if not players or any(p not in metadata or metadata[p].get('team_id') != team_id for p in players):
            raise ValueError('Select original metadata players from one fixed analyzed team')
        lo = round((clock_seconds(selection.start_timestamp)-selection.seconds_before)*1e6)
        hi = round((clock_seconds(selection.end_timestamp)+selection.seconds_after)*1e6)
        if not lo <= anchor.clock_us < hi: raise ValueError('Anchor lies outside the authorized selection')
        association = verify_anchor(anchor, self.pose)
        identity = dict(version=VERSION, match_id=self.mid, sources=self.sources, selection=asdict(selection),
            scope=self.pose.scope, anchor=anchor.plain(), team_id=team_id, players=players, configuration=config.plain(), implementation=implementation_hashes())
        key = digest(identity); folder = self.root/'derived'/'defensive-readiness'/key; path = folder/'analysis.json'
        reused = None; result: Any = self.results.get(key); reads_before = self.read_count
        if result is not None: reused = 'memory'
        else:
            try:
                if path.stat().st_size <= MAX_BYTES:
                    raw = path.read_bytes(); receipt = json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
                    if receipt['complete'] and receipt['identity'] == identity and hashlib.sha256(raw).hexdigest() == receipt['sha256']:
                        result = json.loads(raw); reused = 'disk'
            except (OSError, ValueError, KeyError): pass
        if result is None:
            prep = time.perf_counter(); rows, selected_window = self.prepare(selection); prep_seconds = time.perf_counter()-prep
            pre_start = max(lo, anchor.clock_us-round(config.pre_seconds*1e6)); post_end = min(hi, anchor.clock_us+round(config.post_seconds*1e6))
            censoring = []
            if post_end < anchor.clock_us+round(config.post_seconds*1e6): censoring.append('AUTHORIZED_SELECTION_END')
            extent = selected_window['source_period_extent_us']
            if extent[1] is None or extent[1] < anchor.clock_us+round(config.post_seconds*1e6): censoring.append('SOURCE_PERIOD_END')
            window = dict(pre_start_us=pre_start, post_end_us=post_end,
                requested_pre_start_us=anchor.clock_us-round(config.pre_seconds*1e6), requested_post_end_us=anchor.clock_us+round(config.post_seconds*1e6),
                authorized_start_us=lo, authorized_end_us=hi, source_period_extent_us=extent, censoring=censoring,
                interval_semantics='Pre [start,anchor); post [anchor,end); original 25 Hz observations only')
            active = [r for r in rows if r['clock_us'] is not None and pre_start <= r['clock_us'] < post_end]
            flags = validity(active); by_frame: list[dict[str, Any]] = []; by_player: list[dict[str, Any]] = []
            scenarios = []; geometry_new = 0
            stages = dict(anatomical_seconds=0.0, observation_assembly_seconds=0.0, circular_temporal_seconds=0.0,
                movement_seconds=0.0, sensitivity_seconds=0.0)
            for pid in players:
                observations: list[dict[str, Any]] = []; candidates = {}; player_start = time.perf_counter()
                for descriptor, valid in zip(active, flags):
                    state = self.states[descriptor['ordinal']]; found = [p for p in state['players'] if p['player_id'] == pid]
                    player: Any = found[0] if len(found) == 1 else dict(player_id=pid, team_id=team_id, xy=None, original={}, detection='unknown', xy_reference={})
                    gkey = (descriptor['ordinal'], pid, config.front_convention, config.error_review_cm)
                    if gkey not in self.geometry:
                        t = time.perf_counter(); self.geometry[gkey] = anatomical(player['original'], config); geometry_new += 1
                        stages['anatomical_seconds'] += time.perf_counter()-t
                    anatomy = deepcopy(self.geometry[gkey]); sync = state['synchronization']
                    record = dict(match_id=self.mid, period=selection.period, frame=state['frame'], frame_domain='pose',
                        ordinal=state['ordinal'], clock_us=state['clock_us'], timestamp=state['timestamp'], player_id=pid, team_id=team_id,
                        temporal_valid=valid, player_status='PRESENT' if len(found) == 1 else 'MISSING_OR_DUPLICATE', xy=player['xy'],
                        is_detected=player['original'].get('is_detected'), detection=player['detection'], anatomy=anatomy,
                        relative=relative_target(state, player, anatomy, config),
                        synchronization={k: v for k, v in sync.items() if k != 'xy_state'}, xy_comparison=player.get('xy_reference'),
                        context=delivered_context(state, self.pose))
                    observations.append(record); candidates[descriptor['ordinal']] = player['original']
                stages['observation_assembly_seconds'] += time.perf_counter()-player_start
                t = time.perf_counter(); dynamics(observations, config); stages['circular_temporal_seconds'] += time.perf_counter()-t
                t = time.perf_counter(); movement_edges(observations)
                if config.target == 'movement':
                    for row in observations:
                        heading = row['movement']['direction']
                        row['relative'].update(source='Body Pose continuous preceding displacement', heading=heading,
                            axial=relative(row['anatomy']['metrics']['torso_axis']['value'], heading, True),
                            directional=relative(row['anatomy']['metrics']['torso_front']['value'], heading))
                motion = analyze_movement(observations, anchor, window, config)
                stages['movement_seconds'] += time.perf_counter()-t
                by_player.append(dict(player_id=pid, team_id=team_id, name=metadata[pid].get('short_name'),
                    observations=len(observations), evaluable_orientation=sum(r['anatomy']['metrics']['torso_axis']['value'] is not None for r in observations),
                    detected_observations=sum(r['is_detected'] is True for r in observations),
                    extrapolated_with_joints=sum(r['is_detected'] is False and bool(r['anatomy']['available_joints']) for r in observations),
                    movement=motion))
                # Explicit deterministic coverage of the window, not a favorable frame search.
                sampled = sorted({round(i*(len(observations)-1)/max(1, min(5, len(observations))-1)) for i in range(min(5, len(observations)))})
                t = time.perf_counter()
                for index in sampled:
                    row = observations[index]
                    scenarios.extend(dict(s, player_id=pid, period=selection.period, pose_frame=row['frame'], clock_us=row['clock_us'])
                        for s in sensitivity(candidates[row['ordinal']], row['anatomy'], config, f'{self.mid}:{selection.period}:{row["frame"]}:{pid}'))
                stages['sensitivity_seconds'] += time.perf_counter()-t
                by_frame.extend(observations)
            result = cast(dict[str, Any], dict(version=VERSION, eligibility='Unverified', cache_key=key, identity=identity, sources=self.sources,
                selection=asdict(selection), anchor=association, analyzed_team=team_id, players=players, configuration=config.plain(),
                window=window, by_frame=by_frame, by_player=by_player, sensitivity=scenarios,
                quality_reference=self.pose.quality, summary=dict(player_observations=len(by_frame), selected_players=len(players),
                    original_pose_frames=len(active), selected_interval_pose_frames=len(rows),
                    synchronization=dict(Counter(r['synchronization']['status'] for r in by_frame)),
                    movement_states=dict(Counter(p['movement']['state'] for p in by_player))),
                performance=dict(preparation_seconds=prep_seconds, indexed_preparation=self.last_preparation, **stages,
                    geometry_calculations=geometry_new, calculation_seconds=time.perf_counter()-started),
                semantics=dict(sensitivity='Up to five evenly spaced original observations per selected player; hypothetical, not calibrated uncertainty',
                    unavailable='Null is never zero; no interpolation or propagation', angular='Degrees CCW from +X; axial modulo 180; directional modulo 360',
                    temporal='Retrospective windows; raw differences are noise sensitive', eligibility='Unverified',
                    interpretation='Observable posture and movement only; not gaze, cognitive readiness, reaction time or tactical success')))
            raw = json.dumps(result, ensure_ascii=False, allow_nan=False, separators=(',', ':')).encode('utf-8')
            if len(raw) > MAX_BYTES: raise ValueError('Bounded derivative exceeds 128 MiB; choose fewer players or shorter windows')
            folder.mkdir(parents=True, exist_ok=True); temporary = folder/'analysis.json.part'; temporary.write_bytes(raw); temporary.replace(path)
            write_json_atomic(folder/'manifest.json', dict(complete=True, identity=identity, sha256=hashlib.sha256(raw).hexdigest()))
        self.unchanged(); self.results[key] = result
        self.last_access = dict(reused=reused, seconds=time.perf_counter()-started, pose_observation_reads=self.read_count-reads_before,
            derived_bytes=path.stat().st_size, geometry_calculations=0 if reused else result['performance']['geometry_calculations'])
        return result
