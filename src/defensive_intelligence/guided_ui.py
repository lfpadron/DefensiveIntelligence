"""Display-only explanations for current selections and already loaded observations."""
from .episode_selection import parse_selection
from .pose_contracts import JOINTS


def _clock(us):
    if type(us) is not int or us < 0:
        return 'Unavailable'
    minutes, tenths = divmod((us + 50_000) // 100_000, 600)
    return f'{minutes:02d}:{tenths // 10:02d}.{tenths % 10}'


def candidate_labels(records):
    """Keep only presentation strings and uncertainty, never the underlying timelines."""
    labels = {None: 'None'}
    uncertain = set()
    for record in records:
        key = record['candidate_id']
        c = record.get('original_candidate') or record
        period = c.get('period')
        name = {1: '1H', 2: '2H'}.get(period, f'P{period}' if period else 'Unknown')
        end = c.get('end_us') if c.get('end_known') is not False else None
        labels[key] = f"{name} · {_clock(c.get('start_us'))}–{_clock(end)} · {key}"
        if c.get('start_unknown'):
            uncertain.add(key)
    return labels, uncertain


def candidate_note(selected, uncertain):
    note = 'End marks the first evaluated end. The last true observation may be earlier.'
    if selected in uncertain:
        note += ' Onset uncertain for this candidate.'
    return note


def player_note(snapshot, player_id, name=None):
    if player_id is None:
        return 'No player selected. Choose a player to inspect original joints.'
    snapshot = snapshot or {}
    observations = [p for p in snapshot.get('players', []) if p['player_id'] == player_id]
    player = observations[0] if len(observations) == 1 else {}
    frame = snapshot.get('frame')
    us = snapshot.get('clock_us')
    count = player.get('available_joints')
    clock = f'{us / 1e6:.3f}s' if us is not None else 'unavailable'
    joints = f'{count}/{len(JOINTS)} joints' if count is not None else 'joint count unavailable'
    note = (f"Selected player · {player.get('name') or name or 'Unknown'} · {player_id} · "
            f"Pose frame {frame if frame is not None else 'unavailable'} · match clock {clock} · "
            f"{joints} · {player.get('detection') or 'detection unavailable'}")
    if not snapshot:
        return note + '. No exact Pose observation at this time.'
    if not player:
        return note + '. Player absent or ambiguous at this frame.'
    if count == 0:
        return note + '. No original joints for this player at this frame.'
    return note


def sharing_note(local, raw):
    if raw is None:
        return 'No shared episode available.'
    try:
        shared = parse_selection(raw)
    except ValueError:
        return 'Shared episode unavailable. Review the selection in Tactical Episode Explorer.'
    if shared == local:
        return 'Published to shared analytical context. Episode and margins match.'
    status = 'Shared context differs' if local else 'Shared context'
    return (f'{status} · P{shared.period} · phase {shared.phase_id if shared.phase_id is not None else "custom"} · '
            f'{shared.frame_domain.upper()} [{shared.start_frame}, {shared.end_frame}) · '
            f'before/after {shared.seconds_before:g}/{shared.seconds_after:g}s.')


def sample_phase_note(bundle):
    stage = bundle.get('stage_a') or {}
    issues = bundle.get('quality', {}).get('issues') or []
    if bundle.get('scope') != 'sample' or not any(i.get('rule') == 'sample_phase_reference_difference' for i in issues):
        return None
    declared = stage.get('declared_phase_index')
    observed = stage.get('observed_phase_indices')
    indices = ', '.join(map(str, observed)) if observed else 'unavailable'
    return (f"SCI-008 · Sample phase_index · declared {declared if declared is not None else 'unavailable'} · "
            f"observed {indices}. See F1.4.1 · Body Pose provenance and validation → stage_a "
            "and F1.4.4 · Anatomical consistency and issues → sample_phase_reference_difference.")
