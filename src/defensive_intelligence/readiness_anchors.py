"""Original-frame anchors and verified historical adapters; no candidate detection."""
import hashlib
import json
from .readiness_contracts import EventAnchor
from .recovery_runtime import implementation_hashes as recovery_hashes
from .episode_runtime import digest


def observed_anchor(engine, domain, frame, period, kind, label, **metadata):
    rows = engine.index.frame_rows(period, frame)
    if len(rows) != 1 or rows[0]['clock_us'] is None:
        raise ValueError('Anchor requires one observed original frame and clock in its period')
    row = rows[0]
    return EventAnchor(str(engine.index.mid), int(period), row['clock_us'], frame, domain, kind, label, **metadata)


def verify_anchor(anchor, pose):
    engine = pose if anchor.frame_domain == 'pose' else pose.xy_engine
    if engine is None or str(engine.index.mid) != anchor.match_id: raise ValueError('Anchor source unavailable or match differs')
    observed = observed_anchor(engine, anchor.frame_domain, anchor.frame, anchor.period, anchor.kind, anchor.label)
    if observed.clock_us != anchor.clock_us: raise ValueError('Anchor clock conflicts with original frame')
    exact = pose.index.query('period=? AND clock_us=?', (str(anchor.period), anchor.clock_us))
    return dict(original=anchor.plain(), pose_frame=exact[0]['frame'] if len(exact) == 1 else None,
        association='EXACT_ORIGINAL_CLOCK' if len(exact) == 1 else 'NO_EXACT_POSE_OBSERVATION',
        nominal_pose_frame_numerator=anchor.frame*(5 if anchor.frame_domain == 'xy' else 2),
        nominal_pose_frame_denominator=2, interpolation=False)


def historical_anchors(breakdown, recovery=None, candidate_id=None):
    anchors = []; period = breakdown['selection']['period']; mid = breakdown['selection']['match_id']
    for candidate in breakdown['candidates']:
        cid = candidate['candidate_id']
        if candidate_id is not None and cid != candidate_id: continue
        positions = [('breakdown_onset', candidate['start_index']), ('breakdown_confirmation', candidate['confirmation_index']),
            ('breakdown_representative_peak', candidate['peak_index']), ('breakdown_end', candidate['end_index'])]
        positions.extend(('breakdown_peak:'+name, peak['frame_index']) for name, peak in candidate['peaks'].items())
        for kind, index in positions:
            if index is None: continue
            row = breakdown['timeline'][index]
            anchors.append(EventAnchor(mid, period, row['clock_us'], row['frame'], 'xy', kind,
                f'{cid} · {kind} · XY {row["frame"]}', breakdown['cache_key'], cid,
                bool(candidate.get('start_unknown')) if kind == 'breakdown_onset' else False))
        if recovery is None: continue
        for recovered in recovery['candidates']:
            if recovered['candidate_id'] != cid: continue
            for kind, field in [('recovery_first_return', 'first_return_us'), ('recovery_confirmation', 'confirmation_us')]:
                clock = recovered['summary'].get(field)
                row = next((r for r in recovered['timeline'] if r['clock_us'] == clock), None) if clock is not None else None
                if row is not None:
                    anchors.append(EventAnchor(mid, period, clock, row['frame'], 'xy', kind,
                        f'{cid} · {kind} · XY {row["frame"]}', recovery['cache_key'], cid,
                        bool(recovered['summary'].get('onset_uncertain')), tuple(recovered['summary'].get('censoring', ()))))
    return anchors


def load_recovery(root, key, breakdown):
    """Reuse a completed compatible result without invoking the recovery engine."""
    if len(key) != 64 or any(c not in '0123456789abcdef' for c in key): raise ValueError('Invalid analysis key')
    folder = root/'derived'/'defensive-recovery'/key; path = folder/'analysis.json'
    if path.stat().st_size > 128*1024**2: raise ValueError('Historical result exceeds limit')
    raw = path.read_bytes(); receipt = json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
    result = json.loads(raw); identity = result['identity']
    if (receipt.get('complete') is not True or receipt.get('sha256') != hashlib.sha256(raw).hexdigest()
            or receipt.get('identity') != identity or digest(identity) != key or result.get('cache_key') != key
            or identity['implementation'] != recovery_hashes() or identity['parent_analysis'] != breakdown['cache_key']
            or identity['parent_identity'] != breakdown['identity'] or result['sources'] != breakdown['sources']):
        raise ValueError('Historical recovery identity, checksum or compatibility differs')
    return result
