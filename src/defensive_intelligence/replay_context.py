"""Bounded contextual parsing and interval lookup; no spatial event interpretation."""
from bisect import bisect_right
import json

from .contextual_contracts import (ContextConfig, Issues, csv_rows, integer, clock_seconds,
                                  EPV_FIELDS, PRESSURE_FIELDS, ticks)
from .contextual_sync import PhaseIndex
from .quality import fingerprint


def read_context(path, mid, *, phases=False):
    issues, stats, records = Issues(), {}, []
    for ordinal, row in csv_rows(path, ContextConfig(), issues, stats):
        if str(row.get('match_id')) != str(mid):
            raise ValueError('Context match ID differs from selected match')
        p, start, end = (integer(row.get(k)) for k in ('period','frame_start','frame_end'))
        rec = dict(match_id=integer(mid), period=p, frame_start=start, frame_end=end,
                   interval_valid=p in (1,2,3,4,5) and start is not None and end is not None and 0 <= start <= end,
                   time_start=row.get('time_start'), time_end=row.get('time_end'))
        if phases:
            rec.update(phase_key=ordinal, index=integer(row.get('index')),
                       team_in_possession_id=integer(row.get('team_in_possession_id')),
                       offensive_phase=row.get('team_in_possession_phase_type'),
                       defensive_phase=row.get('team_out_of_possession_phase_type'))
        else:
            rec.update(event_key=ordinal, event_id=row.get('event_id'), event_type=row.get('event_type'),
                       player_id=integer(row.get('player_id')), team_id=integer(row.get('team_id')),
                       delivered_fields={k:row[k] for k in (*EPV_FIELDS,*PRESSURE_FIELDS) if row.get(k)})
        records.append(rec)
    if not stats.get('complete') or stats.get('malformed_records'):
        raise ValueError('Context CSV is incomplete, malformed or exceeds limits')
    return records


class ReplayContext:
    def __init__(self, mid, phases=(), events=()):
        self.phases = list(phases)
        self.phase_index = PhaseIndex(self.phases, match_id=integer(mid))
        self.phase_by_key = {p['phase_key']:p for p in self.phases}
        self.events = {}
        for event in events:
            if event['interval_valid']:
                self.events.setdefault(event['period'], []).append(event)
        self.starts, self.max_ends = {}, {}
        for p, rows in self.events.items():
            rows.sort(key=lambda e:(e['frame_start'],e['event_key']))
            self.starts[p] = [e['frame_start'] for e in rows]
            maximum = -1; ends = []
            for e in rows:
                maximum = max(maximum, e['frame_end']); ends.append(maximum)
            self.max_ends[p] = ends

    def at(self, period, frame, clock_us):
        period = integer(period)
        if period is None or frame is None:
            return dict(phases=[], events=[], warnings=['Unassigned period or frame: no context association'])
        phases = [self.phase_by_key[k] for k in self.phase_index.at(period,frame)]
        warnings = ['Ambiguous overlapping phases'] if len(phases)>1 else []
        events = []; rows = self.events.get(period,())
        i = bisect_right(self.starts.get(period,()),frame)-1
        while i >= 0 and self.max_ends[period][i] >= frame:
            e = rows[i]; i -= 1
            if e['frame_end'] < frame:
                continue
            roles = [role for role in ('start','end') if e['frame_'+role] == frame]
            # No undocumented inclusive "active" label. Interior is an interval candidate.
            roles = roles or ['interior_candidate']
            conflicts = []
            for role in roles:
                sec = clock_seconds(e.get('time_'+role))
                if sec is not None and clock_us is not None and ticks(sec) != clock_us:
                    conflicts.append(role+'_clock_conflict')
            events.append(dict(e, association=roles, warnings=conflicts))
            if conflicts:
                warnings.append('Event endpoint clock conflict; frame association retained with uncertainty')
        return dict(phases=phases, events=sorted(events,key=lambda e:e['event_key']), warnings=sorted(set(warnings)))


def saved_quality(root, sources):
    """Reuse small completed reports, matching inputs. Never recompute F1 analyses."""
    result = {}
    for family, name in [('tracking-quality','tracking-quality-summary.json'),
                         ('contextual-quality','contextual-sync-summary.json')]:
        base = root/'derived'/family
        candidates = sorted(base.glob('*/*/'+name), key=lambda p:p.stat().st_mtime_ns, reverse=True)
        for path in candidates:
            try:
                if path.stat().st_size > 16*1024*1024:
                    continue
                receipt = json.loads((path.parent/'manifest.json').read_text(encoding='utf-8'))
                report = json.loads(path.read_text(encoding='utf-8'))
                if (family == 'tracking-quality' and receipt.get('complete') is not True) or (
                    family == 'contextual-quality' and (receipt.get('count_exact') is not True or receipt.get('original_unchanged') is not True)):
                    continue
                if family == 'tracking-quality':
                    if (report.get('stream_sha256') != sources['tracking']['sha256'] or
                        report.get('metadata_source',{}).get('sha256') != sources['match']['sha256'] or
                        report.get('source',{}).get('revision') != sources['tracking'].get('revision')):
                        continue
                    integrity = 'Legacy F1.2 manifest: report hash recorded now, not historically certified'
                else:
                    hashes = receipt.get('identity',{}).get('hashes',{})
                    if any(hashes.get(k) != sources[k]['sha256'] for k in sources):
                        continue
                    if receipt.get('identity',{}).get('revision') != sources['tracking'].get('revision'):
                        continue
                    expected = receipt.get('files',{}).get(name,{})
                    if fingerprint(path)['sha256'] != expected.get('sha256'):
                        continue
                    integrity = 'Report checksum matches completed F1.3 manifest'
                result[family] = dict(path=str(path.relative_to(root)), sha256=fingerprint(path)['sha256'],
                                      integrity=integrity, report=report)
                break
            except (OSError,ValueError,KeyError,TypeError):
                continue
    return result
