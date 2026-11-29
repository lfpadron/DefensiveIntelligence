"""Incremental, read-only SkillCorner XY quality metrics; no Streamlit dependency."""
from __future__ import annotations

from collections import Counter
from dataclasses import asdict, dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import time

from .quality import fingerprint, utc_now

ANALYZER_VERSION = "1.0.0"
OBSERVATION_COUNTS = ('observations', 'detected', 'extrapolated', 'detection_missing',
                      'detection_invalid', 'xy_valid', 'xy_missing', 'xy_invalid', 'outside_pitch')


@dataclass(frozen=True)
class TrackingConfig:
    bin_seconds: int = 5
    expected_fps: float = 10.0  # SkillCorner XY README, not Body Pose/video frequency.
    timestamp_tolerance_seconds: float = 0.02
    player_speed_review_m_s: float = 12.0
    player_acceleration_review_m_s2: float = 10.0
    ball_speed_review_m_s: float = 40.0
    ball_acceleration_review_m_s2: float = 80.0
    max_line_bytes: int = 1024 * 1024
    max_unique_frames: int = 1_000_000
    max_players: int = 256
    max_periods: int = 16
    max_timeline_bins: int = 30_000
    max_examples_per_rule: int = 5

    def __post_init__(self):
        if self.bin_seconds not in (1, 5, 10):
            raise ValueError("bin_seconds must be 1, 5 or 10")
        for key, value in asdict(self).items():
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or value <= 0:
                raise ValueError(f"{key} must be finite and positive")
            if (key.startswith('max_') or key == 'bin_seconds') and not isinstance(value, int):
                raise ValueError(f"{key} must be an integer")


# Status is the result of a check; impact is its potential analytical consequence.
# Rule text, units and interpretation limits are expanded in docs/tracking-quality.md.
RULES = {
    "malformed_frame": ("FAIL", "CRITICAL", "frame records"),
    "unassigned_period": ("WARNING", "CONTEXTUAL", "valid frame records"),
    "invalid_time": ("WARNING", "ANALYTICAL", "assigned-period frame records"),
    "duplicate_frame": ("WARNING", "ANALYTICAL", "frames with valid IDs"),
    "out_of_order": ("WARNING", "ANALYTICAL", "adjacent within-period temporal pairs"),
    "discontinuity": ("WARNING", "CONTEXTUAL", "adjacent within-period temporal pairs"),
    "cadence_mismatch": ("WARNING", "ANALYTICAL", "adjacent within-period temporal pairs"),
    "unknown_player": ("WARNING", "ANALYTICAL", "player observations"),
    "invalid_player_id": ("WARNING", "ANALYTICAL", "player observations"),
    "duplicate_player": ("WARNING", "ANALYTICAL", "player observations"),
    "detection_missing": ("WARNING", "CONTEXTUAL", "player/ball observations, separately in counters"),
    "detection_invalid": ("WARNING", "ANALYTICAL", "player/ball observations, separately in counters"),
    "xy_missing": ("WARNING", "CONTEXTUAL", "player/ball observations, separately in counters"),
    "xy_invalid": ("WARNING", "CRITICAL", "player/ball observations, separately in counters"),
    "ball_z_invalid": ("WARNING", "ANALYTICAL", "ball observations"),
    "outside_pitch": ("WARNING", "CONTEXTUAL", "finite XY observations with known pitch dimensions"),
    "speed_review": ("WARNING", "ANALYTICAL", "compatible displacement pairs"),
    "acceleration_review": ("WARNING", "ANALYTICAL", "compatible velocity pairs"),
    "kinematics_nonfinite": ("WARNING", "CRITICAL", "candidate displacement pairs"),
    "ball_missing": ("WARNING", "CONTEXTUAL", "valid frame records"),
    "possession_group_missing": ("WARNING", "CONTEXTUAL", "valid frame records"),
    "possession_group_unknown": ("WARNING", "CONTEXTUAL", "valid frame records"),
    "possession_player_missing": ("WARNING", "INFORMATIONAL", "valid frame records"),
    "possession_player_unknown": ("WARNING", "ANALYTICAL", "non-null possession player IDs"),
    "possession_team_mismatch": ("WARNING", "ANALYTICAL", "possession records with mapped player and team"),
    "resource_limit": ("NOT_EVALUATED", "CRITICAL", "input stream"),
}


def finite(value):
    try:
        return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)
    except OverflowError:
        return False


def identifier(value):
    return str(value) if not isinstance(value, bool) and isinstance(value, (int, str)) and 0 < len(str(value)) <= 64 else None


def seconds(value):
    if not isinstance(value, str) or len(value) > 32:
        return None
    try:
        h, m, s = value.split(":")
        hh, mm, ss = int(h), int(m), float(s)
        if hh < 0 or not 0 <= mm < 60 or not 0 <= ss < 60 or not math.isfinite(ss):
            return None
        return 3600 * hh + 60 * mm + ss
    except (ValueError, OverflowError):
        return None


def peak_memory():
    """OS process lifetime high-water mark, not allocation profiling or phase delta."""
    try:
        if os.name == "nt":
            import ctypes
            from ctypes import wintypes
            class Counters(ctypes.Structure):
                _fields_ = [('cb', wintypes.DWORD), ('PageFaultCount', wintypes.DWORD)] + [
                    (name, ctypes.c_size_t) for name in ('PeakWorkingSetSize', 'WorkingSetSize',
                    'QuotaPeakPagedPoolUsage', 'QuotaPagedPoolUsage', 'QuotaPeakNonPagedPoolUsage',
                    'QuotaNonPagedPoolUsage', 'PagefileUsage', 'PeakPagefileUsage')]
            counter = Counters(); counter.cb = ctypes.sizeof(counter)
            kernel = ctypes.WinDLL('kernel32', use_last_error=True)
            psapi = ctypes.WinDLL('psapi', use_last_error=True)
            kernel.GetCurrentProcess.restype = wintypes.HANDLE
            psapi.GetProcessMemoryInfo.argtypes = [wintypes.HANDLE, ctypes.POINTER(Counters), wintypes.DWORD]
            if not psapi.GetProcessMemoryInfo(kernel.GetCurrentProcess(), ctypes.byref(counter), counter.cb):
                raise OSError(ctypes.get_last_error())
            return {'bytes': counter.PeakWorkingSetSize, 'method': 'Windows GetProcessMemoryInfo.PeakWorkingSetSize; process lifetime'}
        import resource, sys
        value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        return {'bytes': int(value * (1 if sys.platform == 'darwin' else 1024)),
                'method': 'getrusage(RUSAGE_SELF).ru_maxrss; process lifetime'}
    except (ImportError, OSError, AttributeError):
        return {'bytes': None, 'method': 'NOT_EVALUATED: OS high-water API unavailable'}


def ratio(numerator, denominator):
    return numerator / denominator if denominator else None


def metadata_index(metadata):
    periods = {str(p.get('name')): str(p.get('period')) for p in metadata.get('match_periods', [])}
    players = {}
    for item in metadata.get('players', []):
        pid = identifier(item.get('id'))
        if pid is None:
            continue
        playing = item.get('playing_time') or {}
        by_period = playing.get('by_period')
        windows = []
        valid = isinstance(by_period, list)
        for window in by_period or []:
            start, end = window.get('start_frame'), window.get('end_frame')
            period = periods.get(window.get('name'))
            if period is None or type(start) is not int or type(end) is not int or end < start:
                valid = False
            else:
                windows.append((period, start, end))
        players[pid] = {'team': identifier(item.get('team_id')) or 'unknown',
                        'name': item.get('short_name') or '', 'windows': windows if valid else None,
                        'red_card': item.get('red_card'), 'start_time': item.get('start_time'), 'end_time': item.get('end_time')}
    teams = {side: identifier((metadata.get(side + '_team') or {}).get('id')) for side in ('home', 'away')}
    return players, teams


def analyze_tracking(path: Path, metadata: dict, *, config: TrackingConfig | None = None,
                     source: dict | None = None, metadata_source: dict | None = None, progress=None) -> dict:
    config = config or TrackingConfig()
    source = source or {}
    started = time.perf_counter()
    before = path.stat()
    memory_before = peak_memory()
    players, sides = metadata_index(metadata)
    if len(players) > config.max_players:
        raise ValueError('Metadata exceeds configured player limit')
    pitch = (metadata.get('pitch_length'), metadata.get('pitch_width'))
    pitch_known = all(finite(x) and x > 0 for x in pitch)
    counts = Counter()
    issues = {}
    periods, player_rows, teams, timeline = {}, {}, {}, {}
    distribution = Counter()
    seen_frames = set()
    observed_ids = set()
    unknown_ids = set()
    kinematics = {}
    previous_objects = {}
    previous_frame = None
    digest = hashlib.sha256()
    bytes_read = 0
    complete = True

    def issue(rule, context=None, amount=1):
        if rule not in issues:
            status, impact, denominator = RULES[rule]
            issues[rule] = dict(rule=rule, status=status, impact=impact, count=0,
                                denominator_definition=denominator, examples=[])
        row = issues[rule]; row['count'] += amount
        if context is not None and len(row['examples']) < config.max_examples_per_rule:
            row['examples'].append(context)

    def player_row(pid, period):
        key = (pid, period)
        if key not in player_rows:
            meta = players.get(pid, {})
            player_rows[key] = dict(player_id=pid, period=period, team=meta.get('team', 'unknown'),
                                   name=meta.get('name', ''), metadata_known=pid in players,
                                   intervals_known=meta.get('windows') is not None,
                                   expected_frames=0, present_expected_frames=0, counts=Counter())
        return player_rows[key]

    def observe(obj, kind, context, target_counters):
        flag = obj.get('is_detected')
        category = 'detected' if flag is True else 'extrapolated' if flag is False else 'detection_missing' if flag is None else 'detection_invalid'
        xy = (obj.get('x'), obj.get('y'))
        state = 'xy_missing' if any(x is None for x in xy) else 'xy_valid' if all(finite(x) for x in xy) else 'xy_invalid'
        for target in target_counters:
            target['observations'] += 1; target[category] += 1; target[state] += 1
        counts[kind + '_observations'] += 1
        counts[kind + '_' + category] += 1; counts[kind + '_' + state] += 1
        period_row = periods[context['period']]
        for name in ('observations', category, state):
            period_row[kind + '_' + name] = period_row.get(kind + '_' + name, 0) + 1
        if category.startswith('detection_'):
            issue(category, context)
        if state != 'xy_valid':
            issue(state, context)
            # A missing axis must not hide a non-finite/wrongly typed other axis.
            if state == 'xy_missing' and any(x is not None and not finite(x) for x in xy):
                issue('xy_invalid', context); counts[kind + '_xy_invalid_components_with_missing'] += 1
        elif pitch_known and (abs(xy[0]) > pitch[0] / 2 or abs(xy[1]) > pitch[1] / 2):
            counts[kind + '_outside_pitch'] += 1
            period_row[kind + '_outside_pitch'] = period_row.get(kind + '_outside_pitch', 0) + 1
            issue('outside_pitch', dict(context, x=xy[0], y=xy[1]))
            for target in target_counters: target['outside_pitch'] += 1
        return (xy if state == 'xy_valid' else None), category

    def movement(key, xy, detection, temporal, compatible, context, current):
        if xy is None or temporal is None:
            return
        old = previous_objects.get(key) if compatible else None
        velocity = None
        if old:
            old_xy, old_detection, old_temporal, old_velocity = old
            dt = temporal[2] - old_temporal[2]
            dx, dy = xy[0] - old_xy[0], xy[1] - old_xy[1]
            vx, vy = dx / dt, dy / dt
            speed = math.hypot(vx, vy)
            if not math.isfinite(speed):
                issue('kinematics_nonfinite', context)
                current[key] = (xy, detection, temporal, None)
                return
            cat = detection if detection == old_detection and detection in ('detected', 'extrapolated') else 'unknown' if detection.startswith('detection_') or old_detection.startswith('detection_') else 'mixed'
            kind = key[0]
            row = kinematics.setdefault((kind, cat), {'kind': kind, 'detection_class': cat,
                'pairs': 0, 'displacement_sum_m': 0.0, 'max_displacement_m': 0.0, 'speed_sum_m_s': 0.0, 'max_speed_m_s': 0.0,
                'mean_displacement_m': 0.0, 'mean_speed_m_s': 0.0,
                'acceleration_pairs': 0, 'max_acceleration_m_s2': None, 'speed_review_candidates': 0,
                'acceleration_review_candidates': 0})
            displacement = math.hypot(dx, dy)
            row['pairs'] += 1
            for sum_key, mean_key, value in (('displacement_sum_m','mean_displacement_m',displacement), ('speed_sum_m_s','mean_speed_m_s',speed)):
                row[mean_key] += (value - row[mean_key]) / row['pairs']
                if row[sum_key] is not None:
                    total = row[sum_key] + value
                    row[sum_key] = total if math.isfinite(total) else None
                    if row[sum_key] is None: issue('kinematics_nonfinite', dict(context, aggregate=sum_key))
            row['max_displacement_m'] = max(row['max_displacement_m'], displacement)
            row['max_speed_m_s'] = max(speed, row['max_speed_m_s'])
            counts[kind + '_compatible_pairs'] += 1
            if speed > getattr(config, kind + '_speed_review_m_s'):
                row['speed_review_candidates'] += 1
                issue('speed_review', dict(context, speed_m_s=speed, detection_class=cat))
            velocity = (vx, vy, dt, cat)
            # Classify acceleration only when the two velocity intervals share a class.
            # Mixed/unknown intervals remain explicitly separate from detected/extrapolated.
            if old_velocity and old_velocity[3] == cat:
                ax, ay, old_dt, _ = old_velocity
                accel = math.hypot(vx - ax, vy - ay) / ((dt + old_dt) / 2)
                if not math.isfinite(accel):
                    issue('kinematics_nonfinite', context)
                    current[key] = (xy, detection, temporal, None)
                    return
                row['acceleration_pairs'] += 1; counts[kind + '_acceleration_pairs'] += 1
                row['max_acceleration_m_s2'] = max(row['max_acceleration_m_s2'] or 0, accel)
                if accel > getattr(config, kind + '_acceleration_review_m_s2'):
                    row['acceleration_review_candidates'] += 1
                    issue('acceleration_review', dict(context, acceleration_m_s2=accel, detection_class=cat))
            elif old_velocity:
                counts[kind + '_acceleration_class_change_not_evaluated'] += 1
        current[key] = (xy, detection, temporal, velocity)

    with path.open('rb') as stream:
        while raw := stream.readline(config.max_line_bytes + 1):
            digest.update(raw); bytes_read += len(raw)
            if len(raw) > config.max_line_bytes:
                issue('resource_limit', {'reason': 'max_line_bytes', 'line': counts['total_frames'] + 1})
                complete = False; break
            if not raw.strip():
                counts['blank_lines'] += 1
                previous_frame = None; previous_objects = {}
                continue
            counts['total_frames'] += 1
            try:
                frame = json.loads(raw)
                if not isinstance(frame, dict) or not isinstance(frame.get('player_data'), list) or any(not isinstance(p, dict) for p in frame['player_data']):
                    raise ValueError('Expected an object with player_data list of objects')
            except (ValueError, UnicodeError, RecursionError) as exc:
                counts['malformed_frames'] += 1
                issue('malformed_frame', {'line': counts['total_frames'], 'reason': str(exc)[:150]})
                previous_frame = None; previous_objects = {}; continue
            pid_values = {identifier(p.get('player_id')) for p in frame['player_data']} - {None}
            raw_period = frame.get('period')
            period = str(raw_period) if type(raw_period) is int and raw_period > 0 else 'unassigned'
            fid = frame.get('frame')
            valid_fid = type(fid) is int and fid >= 0
            ts = seconds(frame.get('timestamp'))
            temporal = (period, fid, ts) if period != 'unassigned' and valid_fid and ts is not None else None
            context = {'line': counts['total_frames'], 'period': period, 'frame': fid if valid_fid else None}
            key = (period, fid) if valid_fid else None
            bin_key = (period, int(ts // config.bin_seconds)) if temporal else None
            if (len(observed_ids | pid_values) > config.max_players or len(frame['player_data']) > config.max_players
                or (period not in periods and len(periods) >= config.max_periods)
                or (key is not None and key not in seen_frames and len(seen_frames) >= config.max_unique_frames)
                or (bin_key is not None and bin_key not in timeline and len(timeline) >= config.max_timeline_bins)):
                issue('resource_limit', dict(context, reason='configured aggregation limit'))
                complete = False; break
            counts['valid_frames'] += 1
            row = periods.setdefault(period, {'period': period, 'frame_records': 0, 'temporal_frames': 0,
                'unique_frame_ids': 0, 'duplicate_frames': 0, 'out_of_order_pairs': 0, 'discontinuities': 0,
                'adjacent_temporal_pairs': 0, 'cadence_mismatches': 0, 'first_timestamp_seconds': None,
                'last_timestamp_seconds': None, 'min_timestamp_seconds': None, 'max_timestamp_seconds': None,
                'min_frame_id': None, 'max_frame_id': None, 'grid_consistent': True, '_anchor': None})
            row['frame_records'] += 1
            duplicate = key is not None and key in seen_frames
            if valid_fid:
                counts['frames_with_valid_id'] += 1
                if duplicate:
                    counts['duplicate_frames'] += 1; row['duplicate_frames'] += 1; issue('duplicate_frame', context)
                else:
                    seen_frames.add(key); row['unique_frame_ids'] += 1
                row['min_frame_id'] = min(fid, row['min_frame_id']) if row['min_frame_id'] is not None else fid
                row['max_frame_id'] = max(fid, row['max_frame_id']) if row['max_frame_id'] is not None else fid
            if period == 'unassigned':
                counts['unassigned_period_frames'] += 1; issue('unassigned_period', context)
            elif temporal is None:
                counts['invalid_temporal_frames'] += 1; issue('invalid_time', context)
            if temporal:
                row['temporal_frames'] += 1
                if row['_anchor'] is None:
                    row['_anchor'] = (fid, ts); row['first_timestamp_seconds'] = ts
                af, at = row['_anchor']
                row['grid_consistent'] &= abs((ts - at) - (fid - af) / config.expected_fps) <= config.timestamp_tolerance_seconds
                row['last_timestamp_seconds'] = ts
                row['min_timestamp_seconds'] = min(ts, row['min_timestamp_seconds']) if row['min_timestamp_seconds'] is not None else ts
                row['max_timestamp_seconds'] = max(ts, row['max_timestamp_seconds']) if row['max_timestamp_seconds'] is not None else ts
            compatible = False
            if temporal and previous_frame and period == previous_frame[0]:
                row['adjacent_temporal_pairs'] += 1; counts['adjacent_temporal_pairs'] += 1
                delta_frame, dt = fid - previous_frame[1], ts - previous_frame[2]
                if delta_frame < 0 or dt < 0:
                    row['out_of_order_pairs'] += 1; counts['out_of_order_pairs'] += 1; issue('out_of_order', context)
                if delta_frame > 1:
                    row['discontinuities'] += 1; counts['discontinuities'] += 1
                    issue('discontinuity', dict(context, frame_step=delta_frame, delta_seconds=dt))
                if delta_frame > 0 and (dt <= 0 or abs(dt - delta_frame / config.expected_fps) > config.timestamp_tolerance_seconds):
                    row['cadence_mismatches'] += 1; counts['cadence_mismatches'] += 1; issue('cadence_mismatch', context)
                compatible = not duplicate and delta_frame == 1 and dt > 0 and abs(dt - 1 / config.expected_fps) <= config.timestamp_tolerance_seconds
            # No bridging absent entities, malformed lines, duplicates, periods or gaps.
            if not compatible:
                previous_objects = {}
            current_objects = {}
            observed_ids.update(pid_values)
            unknown_ids.update(pid_values - players.keys())
            bin_row = None
            if bin_key:
                bin_row = timeline.setdefault(bin_key, {'period': period, 'bin_start_seconds': bin_key[1] * config.bin_seconds,
                    'bin_seconds': config.bin_seconds, 'frame_records': 0, 'counts': Counter(), 'teams': {}})
                bin_row['frame_records'] += 1
            team_ids = set(sides.values()) - {None}
            team_ids.update(meta['team'] for meta in players.values())
            team_ids.add('unknown')
            tc = {}
            for team in team_ids:
                tr = teams.setdefault((period, team), {'period': period, 'team': team, 'frame_records': 0,
                    'expected_player_frames': 0, 'present_expected_player_frames': 0, 'presence_player_frames': 0, 'counts': Counter()})
                tr['frame_records'] += 1; tc[team] = tr
                if bin_row:
                    bin_row['teams'].setdefault(team, Counter())['frame_records'] += 1
            for pid, meta in players.items():
                pr = player_row(pid, period)
                eligible = temporal and meta['windows'] is not None and any(p == period and start <= fid <= end for p, start, end in meta['windows'])
                if eligible:
                    present = int(pid in pid_values)
                    pr['expected_frames'] += 1; pr['present_expected_frames'] += present
                    tc[meta['team']]['expected_player_frames'] += 1; tc[meta['team']]['present_expected_player_frames'] += present
                    if bin_row:
                        bin_row['teams'][meta['team']]['expected_player_frames'] += 1
                        bin_row['teams'][meta['team']]['present_expected_player_frames'] += present
            repeated = Counter(identifier(p.get('player_id')) for p in frame['player_data'])
            seen_players = set(); frame_teams = Counter()
            for obj in frame['player_data']:
                pid = identifier(obj.get('player_id'))
                team = players.get(pid, {}).get('team', 'unknown')
                pc = dict(context, entity='player', player_id=pid)
                if pid is None: issue('invalid_player_id', pc); counts['invalid_player_id_observations'] += 1
                elif pid not in players: issue('unknown_player', pc); counts['unknown_player_observations'] += 1
                if pid is not None and pid in seen_players:
                    issue('duplicate_player', pc); counts['duplicate_player_observations'] += 1
                pr = player_row(pid, period) if pid is not None else None
                if pid is not None and pid not in seen_players:
                    pr['counts']['frames_present'] += 1; frame_teams[team] += 1
                    tc[team]['presence_player_frames'] += 1
                    if bin_row: bin_row['teams'][team]['presence_player_frames'] += 1
                seen_players.add(pid)
                targets = [tc[team]['counts']]
                if pr: targets.append(pr['counts'])
                if bin_row: targets.extend([bin_row['counts'], bin_row['teams'][team]])
                xy, detection = observe(obj, 'player', pc, targets)
                if pid is not None and repeated[pid] == 1:
                    movement(('player', pid), xy, detection, temporal, compatible, pc, current_objects)
            for team in team_ids:
                distribution[(period, team, frame_teams[team])] += 1
            distribution[(period, 'all', len(pid_values))] += 1
            ball = frame.get('ball_data')
            if isinstance(ball, dict):
                counts['ball_data_frames'] += 1
                bc = dict(context, entity='ball')
                xy, detection = observe(ball, 'ball', bc, [])
                if ball.get('z') is None: counts['ball_z_missing'] += 1
                elif not finite(ball['z']): counts['ball_z_invalid'] += 1; issue('ball_z_invalid', bc)
                else: counts['ball_z_valid'] += 1
                movement(('ball',), xy, detection, temporal, compatible, bc, current_objects)
            else:
                counts['ball_missing_frames'] += 1; issue('ball_missing', context)
            possession = frame.get('possession')
            possession = possession if isinstance(possession, dict) else {}
            group, poss_pid = possession.get('group'), identifier(possession.get('player_id'))
            group_team = sides.get('home' if group == 'home team' else 'away' if group == 'away team' else '')
            if group is None: counts['possession_group_missing'] += 1; issue('possession_group_missing', context)
            else:
                counts['possession_group_present'] += 1
                if group_team is None: counts['possession_group_unknown'] += 1; issue('possession_group_unknown', context)
            if possession.get('player_id') is None:
                counts['possession_player_missing'] += 1; issue('possession_player_missing', context)
            else:
                counts['possession_player_present'] += 1
                if poss_pid not in players: counts['possession_player_unknown'] += 1; issue('possession_player_unknown', context)
                elif group_team is not None:
                    counts['possession_team_comparable'] += 1
                    if players[poss_pid]['team'] != group_team:
                        counts['possession_team_mismatch'] += 1; issue('possession_team_mismatch', dict(context, player_id=poss_pid, group=group))
            previous_frame = temporal
            previous_objects = current_objects if not duplicate else {}
            if progress and counts['total_frames'] % 1000 == 0:
                progress(bytes_read, before.st_size)

    analysis_seconds = time.perf_counter() - started
    # Always reread the original after analysis. Compare to the streamed digest and stat.
    check_started = time.perf_counter()
    after_hash = fingerprint(path)
    verification_seconds = time.perf_counter() - check_started
    after = path.stat()
    unchanged = complete and digest.hexdigest() == after_hash['sha256'] and before.st_size == after.st_size and before.st_mtime_ns == after.st_mtime_ns
    expected = source.get('expected', {})
    matches_expected = all(after_hash.get(k) == v for k, v in expected.items() if k in ('sha256', 'size_bytes')) if expected else None
    checks = [dict(rule='original_unchanged', status='PASS' if unchanged else 'FAIL' if complete else 'NOT_EVALUATED', impact='INTEGRITY'),
              dict(rule='expected_content', status='PASS' if matches_expected else 'FAIL' if matches_expected is False else 'NOT_EVALUATED', impact='INTEGRITY'),
              dict(rule='pitch_dimensions', status='PASS' if pitch_known else 'NOT_EVALUATED', impact='CONTEXTUAL'),
              dict(rule='participation_intervals', status='PASS' if players and all(x['windows'] is not None for x in players.values()) else 'NOT_EVALUATED', impact='CONTEXTUAL')]
    period_result = []
    for period, row in periods.items():
        row.pop('_anchor')
        for kind in ('player', 'ball'):
            for name in OBSERVATION_COUNTS:
                row.setdefault(kind + '_' + name, 0)
            if not pitch_known: row[kind + '_outside_pitch'] = None
        duration = row['max_timestamp_seconds'] - row['min_timestamp_seconds'] if row['temporal_frames'] else None
        row['observed_duration_seconds'] = duration
        row['effective_frequency_hz'] = ratio(row['unique_frame_ids'] - 1, duration) if row['temporal_frames'] == row['frame_records'] else None
        infer = row['grid_consistent'] and row['temporal_frames'] == row['frame_records'] and row['unique_frame_ids'] > 0
        row['inferred_missing_grid_frames'] = row['max_frame_id'] - row['min_frame_id'] + 1 - row['unique_frame_ids'] if infer else None
        row['missing_inference_status'] = 'INFERRED' if infer else 'NOT_EVALUATED'
        period_result.append(row)
    player_result = []
    for (pid, period), row in player_rows.items():
        pc = row.pop('counts'); row.update({k: pc[k] for k in OBSERVATION_COUNTS})
        if not pitch_known: row['outside_pitch'] = None
        row['observations'] = pc['observations']; row['frames_present'] = pc['frames_present']
        row['period_frame_records'] = periods[period]['frame_records']
        row['presence_fraction'] = ratio(row['frames_present'], row['period_frame_records'])
        if not row['intervals_known'] or period == 'unassigned':
            row['expected_frames'] = row['present_expected_frames'] = None
        row['interval_coverage_fraction'] = ratio(row['present_expected_frames'], row['expected_frames'])
        row['interval_coverage_status'] = 'NOT_EVALUATED' if row['expected_frames'] is None else 'NOT_APPLICABLE' if row['expected_frames'] == 0 else 'MEASURED_WITH_INTERVAL_ASSUMPTION'
        player_result.append(row)
    team_result = []
    for row in teams.values():
        tc = row.pop('counts'); row.update({k: tc[k] for k in OBSERVATION_COUNTS})
        if not pitch_known: row['outside_pitch'] = None
        row['detected_fraction'] = ratio(row.get('detected', 0), row.get('observations', 0))
        row['extrapolated_fraction'] = ratio(row.get('extrapolated', 0), row.get('observations', 0))
        team_players = [p for p in players.values() if p['team'] == row['team']]
        row['intervals_known'] = bool(team_players) and all(p['windows'] is not None for p in team_players) and row['period'] != 'unassigned'
        row['interval_coverage_fraction'] = ratio(row['present_expected_player_frames'], row['expected_player_frames']) if row['intervals_known'] else None
        row['interval_coverage_status'] = 'NOT_EVALUATED' if not row['intervals_known'] else 'NOT_APPLICABLE' if not row['expected_player_frames'] else 'MEASURED_WITH_INTERVAL_ASSUMPTION'
        team_result.append(row)
    timeline_result = []
    for row in timeline.values():
        row.update(row.pop('counts')); trows = row.pop('teams')
        for team, tc in trows.items():
            for name in (*OBSERVATION_COUNTS, 'expected_player_frames', 'present_expected_player_frames', 'presence_player_frames'):
                tc.setdefault(name, 0)
            team_intervals_known = teams[(row['period'],team)]['intervals_known']
            timeline_result.append(dict(period=row['period'], bin_start_seconds=row['bin_start_seconds'],
                bin_seconds=config.bin_seconds, team=team, **tc,
                intervals_known=team_intervals_known,
                detected_fraction=ratio(tc['detected'], tc['observations']),
                extrapolated_fraction=ratio(tc['extrapolated'], tc['observations']),
                interval_coverage_fraction=ratio(tc['present_expected_player_frames'], tc['expected_player_frames']) if team_intervals_known else None))
    for rule, (status, impact, denominator) in RULES.items():
        if rule not in issues:
            issues[rule] = dict(rule=rule, status='PASS' if complete and counts['valid_frames'] else 'NOT_EVALUATED', impact=impact,
                                count=0, denominator_definition=denominator, examples=[])
    numeric_denominators = {
        'malformed_frame': counts['total_frames'], 'unassigned_period': counts['valid_frames'],
        'invalid_time': counts['valid_frames'] - counts['unassigned_period_frames'],
        'duplicate_frame': counts['frames_with_valid_id'],
        **{k: counts['adjacent_temporal_pairs'] for k in ('out_of_order','discontinuity','cadence_mismatch')},
        **{k: counts['player_observations'] for k in ('unknown_player','invalid_player_id','duplicate_player')},
        **{k: counts['player_observations'] + counts['ball_observations'] for k in ('detection_missing','detection_invalid','xy_missing','xy_invalid')},
        'ball_z_invalid': counts['ball_observations'],
        'outside_pitch': counts['player_xy_valid'] + counts['ball_xy_valid'] if pitch_known else None,
        'speed_review': counts['player_compatible_pairs'] + counts['ball_compatible_pairs'],
        'acceleration_review': counts['player_acceleration_pairs'] + counts['ball_acceleration_pairs'],
        **{k: counts['valid_frames'] for k in ('ball_missing','possession_group_missing','possession_group_unknown','possession_player_missing')},
        'possession_player_unknown': counts['possession_player_present'],
        'possession_team_mismatch': counts['possession_team_comparable'],
    }
    for rule, row in issues.items():
        row['denominator'] = numeric_denominators.get(rule)
        if row['count'] == 0 and rule in numeric_denominators:
            if row['denominator'] is None: row['status'] = 'NOT_EVALUATED'
            elif row['denominator'] == 0: row['status'] = 'NOT_APPLICABLE'
    checks.extend(issues.values())
    for kind in ('player', 'ball'):
        for name in OBSERVATION_COUNTS:
            counts.setdefault(kind + '_' + name, 0)
    statuses = {x['status'] for x in checks}
    status = 'FAIL' if 'FAIL' in statuses else 'NOT_EVALUATED' if not complete or not counts['valid_frames'] else 'WARNING' if 'WARNING' in statuses else 'PASS'
    result = dict(schema_version=1, analyzer_version=ANALYZER_VERSION, analyzed_at_utc=utc_now(),
        match_id=str(metadata.get('id', source.get('match_id', 'unknown'))), status=status,
        complete=complete, count_exact=complete and unchanged, source=source,
        metadata_source=dict(metadata_source or {}, parsed_metadata_sha256=hashlib.sha256(json.dumps(metadata, sort_keys=True).encode()).hexdigest()),
        configuration=asdict(config), observed=after_hash, stream_sha256=digest.hexdigest() if complete else None,
        original_unchanged=unchanged if complete else None, pitch_length_m=pitch[0] if finite(pitch[0]) else None, pitch_width_m=pitch[1] if finite(pitch[1]) else None,
        counts={**{k: counts[k] for k in ('total_frames','valid_frames','malformed_frames','duplicate_frames','discontinuities','out_of_order_pairs')}, **counts},
        unique_players_observed=len(observed_ids), player_ids=sorted(observed_ids), unknown_player_ids=sorted(unknown_ids),
        by_period=period_result, by_player=player_result, by_team=team_result, timeline=timeline_result,
        player_count_distribution=[dict(period=p, team=t, unique_players=n, frame_records=c) for (p,t,n),c in sorted(distribution.items())],
        kinematics=list(kinematics.values()), issues=checks,
        performance={'analysis_seconds': analysis_seconds, 'post_analysis_validation_seconds': verification_seconds,
                     'process_peak_memory_before': memory_before, 'process_peak_memory_after': peak_memory()},
        semantics={'coordinate_units': 'metres, pitch-centred; XY only for movement; original coordinates unchanged',
                   'time_units': 'seconds; period-local comparisons of match timestamps',
                   'fractions': '0..1; numerators and denominators retained in each table',
                   'presence_denominator': 'valid frame records in the period, including duplicates and empty frames; within-frame IDs counted once',
                   'detection_denominator': 'all player observations including duplicate IDs, missing and invalid flags',
                   'interval_denominator': 'valid temporal frame records within inclusive metadata start_frame/end_frame windows; no fixed team size',
                   'missing_grid_frames': 'inferred holes between min/max IDs only when timestamps fit nominal cadence; not confirmed data loss',
                   'kinematics': 'adjacent file records, same period, frame step 1, positive nominal dt; absent/duplicate entity breaks chain',
                   'review_thresholds': 'configurable screening values, not physiological limits or confirmed errors',
                   'limits': 'hard bounds stop analysis; incomplete counts never certified; reports contain aggregates and capped examples'})
    if progress: progress(bytes_read, before.st_size)
    return result
