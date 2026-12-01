"""One row per source phase. Pure descriptive joins, never tactical classification."""
from collections import Counter
from dataclasses import asdict

from .contextual_contracts import clock_seconds
from .episode_selection import EpisodeSelection, map_boundary

VERSION = '1.0.0'
UNITS = {
    'intervals': 'Original XY [start,end), original period and clock; pose bounds ceil(5*XY/2). Conversion is not exact synchronization.',
    'xy_coverage': 'unique compatible XY frames / original XY integer frame slots',
    'usable_coverage': 'F1.3 usable frames (at least one finite player XY AND finite ball XY) / original XY slots; not 22-player completeness',
    'detection_coverage': 'detected player observations / all player observations, including unknown detection flags; all teams',
    'ball_coverage': 'frames with finite ball XY / original XY slots',
    'pose_coverage': 'F1.4 unique pose frames / whole-phase nominal pose slots; scope is explicit',
    'pose_container_coverage': 'observations with joints container / all observed player objects; all teams',
    'joint_valid_fraction': 'valid XYZ joint entries / reported joint entries; NOT expected roster*frames*29 coverage',
    'defender_pose_coverage': 'defending-team observations with joints container / defending-team player observations',
    'defender_detected_pose_coverage': 'defending-team detected observations with joints / defending-team detected observations',
    'defender_joint_coverage': 'unknown: historical team/phase reports do not supply valid joint counts',
    'events': 'Official event start frame in half-open phase interval, same period. Overlapping phases may share an event; phases never duplicated by role.',
    'epv_pressure': 'F1.3 selected start-endpoint cohorts only. EPV any finite PP field; pressure validated overall pressure label+ID. Missing report = unknown.',
    'qc_status': 'Descriptive review/partial/evaluated/unknown; no scientific sufficiency threshold. Global issues do not certify per-phase absence.',
    'unknown': 'JSON null / empty CSV cell. Measured zero is distinct. Fractions 0..1, times seconds.',
    'timeline': 'Whole original aggregate bins overlapping selected interval; counts are not clipped or apportioned. Event endpoints remain original.',
}


def ratio(n, d):
    return n/d if isinstance(n, (int, float)) and isinstance(d, (int, float)) and d > 0 else None


def one(rows, **keys):
    found = [r for r in rows if all(r.get(k) == v for k, v in keys.items())]
    return found[0] if len(found) == 1 else {}


def build_catalog(mid, phases, metadata, events=(), reports=None, availability=None):
    reports = reports or {}; availability = availability or {}
    xy = reports.get('xy', {}).get('tables', {})
    scope = 'full' if 'pose_full' in reports else 'sample' if 'pose_sample' in reports else None
    pose = reports.get('pose_'+str(scope), {}).get('tables', {})
    teams = [metadata.get(k, {}).get('id') for k in ('home_team', 'away_team')]
    identities = Counter((p['period'], p['index']) for p in phases)
    result = []
    for p in phases:
        key = p['phase_key']; issues = []
        start, end = clock_seconds(p['time_start']), clock_seconds(p['time_end'])
        valid = p['interval_valid'] and start is not None and end is not None and end > start and p['frame_end'] > p['frame_start']
        if not valid: issues.append('Invalid or empty original interval')
        ambiguous = identities[p['period'], p['index']] > 1
        if ambiguous: issues.append('Duplicate phase identity; shared handoff disabled')
        possessing = p['team_in_possession_id']
        known_roles = possessing is not None and all(t is not None for t in teams) and possessing in teams and len(set(teams)) == 2
        defending = next((t for t in teams if t != possessing), None) if known_roles else None
        x = one(xy.get('phases', ()), phase_key=key, index=p['index'], period=p['period'],
                frame_start=p['frame_start'], frame_end=p['frame_end'])
        q = one(pose.get('phases', ()), phase_key=key, index=p['index'], period=p['period'])
        # Report hashes include the exact phase file, so ordinal+period+ID are stable.
        d = one(pose.get('teams', ()), phase_key=key, team_id=defending) if defending is not None else {}
        pose_by_scope = {s: one(reports.get('pose_'+s, {}).get('tables', {}).get('phases', ()),
            phase_key=key, index=p['index'], period=p['period']) for s in ('full', 'sample')}
        declared_phase = availability.get('pose_sample', {}).get('declared_sample', {}).get('phase_index')
        sample_frames = pose_by_scope['sample'].get('frames')
        if sample_frames and declared_phase is not None and declared_phase != p['index']:
            issues.append(f'SCI-008: sample declared phase {declared_phase}; historical report maps observations to original phase {p["index"]}')
        anchored = [e for e in events if e['interval_valid'] and valid and e['period'] == p['period']
                    and p['frame_start'] <= e['frame_start'] < p['frame_end']]
        event_keys = {e['event_key'] for e in anchored}
        assessments = [e for e in xy.get('events', ()) if e.get('endpoint') == 'start' and e.get('event_row') in event_keys]
        for field in ('ambiguous_candidate_frames', 'possession_team_disagreement_frames'):
            if x.get(field, 0): issues.append(f'{field}: {x[field]:g}')
        if any(e.get('time_references_consistent') is False or e.get('match_status') not in ('EXACT', 'MATCHED', 'exact') for e in assessments):
            issues.append('Event temporal association requires review (see original F1.3 statuses)')
        if x and x.get('frames') is not None and x.get('expected_frame_slots') is not None and x['frames'] < x['expected_frame_slots']: issues.append('Incomplete XY phase coverage')
        if q and q.get('frames') is not None and q.get('expected_whole_phase_pose_slots') is not None and q['frames'] < q['expected_whole_phase_pose_slots']: issues.append('Partial pose source coverage')
        if q and q.get('frames_without_joints', 0): issues.append('Pose frames without joints')
        for name, report in reports.items():
            for issue in report['tables'].get('issues', ()):
                examples = issue.get('examples') or []
                if any(isinstance(e, dict) and e.get('phase_key') == key for e in examples):
                    issues.append(f"{name}: {issue.get('rule')} (report example; not exhaustive)")
        expected = p['frame_end']-p['frame_start'] if valid else None
        pose_expected = map_boundary(p['frame_end'], 'xy', 'pose')-map_boundary(p['frame_start'], 'xy', 'pose') if valid else None
        row = dict(episode_id=f'{mid}:p{p["period"]}:phase{p["index"]}:row{key}', match_id=str(mid),
            phase_id=p['index'], source_row=key, period=p['period'], offensive_phase=p['offensive_phase'],
            defensive_phase=p['defensive_phase'], possession_team=possessing, defending_team=defending,
            defending_team_evidence='other metadata team' if defending is not None else 'unknown',
            frame_domain='xy', start_frame=p['frame_start'], end_frame=p['frame_end'],
            start_timestamp=p['time_start'], end_timestamp=p['time_end'], start_seconds=start, end_seconds=end,
            duration_seconds=end-start if valid else None, selectable=bool(valid and not ambiguous),
            xy_expected=expected, xy_available=x.get('frames'), xy_usable=x.get('usable_frames'),
            xy_coverage=ratio(x.get('frames'), expected), usable_coverage=ratio(x.get('usable_frames'), expected),
            player_observations=x.get('player_observations'), detected=x.get('detected'), extrapolated=x.get('extrapolated'),
            detection_unknown=x.get('detection_unknown'), detection_coverage=x.get('detected_fraction'),
            ball_frames=x.get('ball_xy_frames'), ball_coverage=ratio(x.get('ball_xy_frames'), expected),
            ball_available=(x['ball_xy_frames'] > 0) if x.get('ball_xy_frames') is not None else None,
            defender_xy_observations=x.get('out_of_possession_observations'),
            defender_detected=x.get('out_of_possession_detected'), defender_extrapolated=x.get('out_of_possession_extrapolated'),
            pose_scope=scope, pose_by_scope=pose_by_scope, pose_expected=pose_expected, pose_extent_expected=q.get('expected_slots_within_file_extent'),
            pose_frames=q.get('frames'), pose_coverage=ratio(q.get('frames'), pose_expected),
            pose_player_observations=q.get('player_observations'), pose_with_joints=q.get('with_joints'),
            pose_available=(q['with_joints'] > 0) if q.get('with_joints') is not None else None,
            pose_container_coverage=ratio(q.get('with_joints'), q.get('player_observations')),
            joint_entries=q.get('joint_observations'), valid_joint_xyz=q.get('valid_joint_xyz'),
            joint_valid_fraction=ratio(q.get('valid_joint_xyz'), q.get('joint_observations')),
            defender_pose_observations=d.get('player_observations'), defender_with_joints=d.get('with_joints'),
            defender_pose_coverage=ratio(d.get('with_joints'), d.get('player_observations')),
            defender_detected_pose_coverage=ratio(d.get('detected_with_joints'), d.get('detected')),
            defender_joint_coverage=None,
            event_count=len(anchored) if availability.get('events', {}).get('local', True) else None,
            event_types=dict(Counter(e['event_type'] for e in anchored)),
            epv_available=any(e.get('has_epv') is True for e in assessments) if x and len(assessments) == len(anchored) else None,
            pressure_available=any(e.get('has_pressure') is True for e in assessments) if x and len(assessments) == len(anchored) else None,
            qc_status='Review' if issues else 'Evaluated' if x and q else 'Partial evaluation' if x or q else 'Unknown',
            qc_issues=sorted(set(issues)))
        result.append(row)
    return dict(version=VERSION, match_id=str(mid), episodes=result, units_and_denominators=UNITS,
                categories=dict(Counter(p['defensive_phase'] or 'Unknown' for p in phases)), availability=availability,
                reports={k: v['provenance'] for k, v in reports.items()}, eligibility='Unverified')


def selection_for_episode(row, before=5.0, after=5.0):
    if not row['selectable']: raise ValueError('Invalid or ambiguous phase cannot be sent to an explorer')
    return EpisodeSelection(row['match_id'], row['period'], row['phase_id'], 'xy', row['start_frame'],
                            row['end_frame'], row['start_timestamp'], row['end_timestamp'], before, after)


def episode_summary(catalog, row, before=5.0, after=5.0):
    selection = asdict(selection_for_episode(row, before, after)) if row['selectable'] else None
    return dict(episode=row, selection=selection, requested_duration_seconds=(row['duration_seconds']+before+after)
                if row['duration_seconds'] is not None else None, availability=catalog['availability'],
                units_and_denominators=UNITS, provenance=catalog.get('provenance', {}), reports=catalog['reports'],
                tracking_quality_reference=catalog.get('tracking_quality_reference'),
                field_origin=dict(original=['match_id', 'phase_id', 'period', 'offensive_phase', 'defensive_phase',
                    'possession_team', 'start_frame', 'end_frame', 'start_timestamp', 'end_timestamp'],
                    other='Derived from metadata or compatible F1 aggregate reports; null means unknown'),
                eligibility='Unverified')


def selected_timeline(row, events, reports, before=5.0, after=5.0):
    if row['start_seconds'] is None or row['end_seconds'] is None: return {}
    start, end = row['start_seconds']-before, row['end_seconds']+after
    result = {'events': [e for e in events if e['period'] == row['period'] and
              (s := clock_seconds(e['time_start'])) is not None and start <= s < end]}
    result['associations'] = [e for e in reports.get('xy', {}).get('tables', {}).get('events', ())
        if e.get('period') == row['period'] and e.get('reference_time_seconds') is not None
        and start <= e['reference_time_seconds'] < end]
    for name, report in reports.items():
        result[name] = [b for b in report['tables'].get('timeline', ()) if b.get('period') == row['period']
            and b.get('bin_start_seconds') is not None and b['bin_start_seconds'] < end
            and b['bin_start_seconds']+b.get('bin_seconds', 0) > start]
    return result
