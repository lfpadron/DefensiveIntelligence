"""Read-only manifests and explicit one-result loads. No analytical execution paths."""
import hashlib
import json
from pathlib import Path
import re
import time
from .episode_runtime import digest
from .episode_selection import parse_selection
from .shape_runtime import source_identity
from .intelligence_contracts import (ENGINES, COMPATIBLE, PARTIAL, INCOMPATIBLE, MISSING,
    NOT_APPLICABLE, bounds)

MAX_BYTES = 128*1024**2


def implementation(engine):
    # These functions hash unchanged historical modules; they perform no analysis.
    from importlib import import_module
    return import_module('.'+engine+'_runtime', __package__).implementation_hashes()


def identity_selection(identity): return identity.get('selection', identity.get('authorization'))


def compatibility(engine, identity, request, sources):
    """Strict mismatches reject; temporal intersections are explicitly partial."""
    reasons = []; partial = []
    try:
        s = parse_selection(identity_selection(identity)); wanted = parse_selection(request.selection)
        if s.match_id != wanted.match_id: reasons.append('Match differs')
        if s.period != wanted.period: reasons.append('Period differs; overlapping clocks are not simultaneous')
        if s.phase_id != wanted.phase_id: partial.append('Official episode identity differs')
        a, b = bounds(s); lo, hi = bounds(wanted)
        if b <= lo or a >= hi: reasons.append('No authorized temporal intersection')
        elif a != lo or b != hi: partial.append('Different interval; evidence retains its own context')
        if s.frame_domain != wanted.frame_domain: partial.append('Different frame domain; no inferred frame synchronization')
        elif a == lo and b == hi and (s.start_frame, s.end_frame) != (wanted.start_frame, wanted.end_frame):
            reasons.append('Original frame and clock bounds disagree')
        team = identity.get('team', identity.get('team_id', identity.get('configuration', {}).get('team_id')))
        # Shape phase-defending mode is resolved against the actual payload on load.
        if team is not None and team != request.team_id: reasons.append('Analyzed team differs')
        config = identity['configuration']
        population = config.get('population', identity.get('parent_identity', {}).get('configuration', {}).get('population'))
        if population is not None and population != request.population: reasons.append('Population differs')
        if engine in request.configurations and config != request.configurations[engine]: reasons.append('Executed configuration differs')
        for kind, source in identity['sources'].items():
            if kind not in sources or source != sources[kind]: reasons.append('Unverified source hash/revision: '+kind)
        if identity.get('implementation') != implementation(engine): reasons.append('Historical implementation differs')
        if engine == 'breakdown' and request.parents.get('shape') not in (None, identity.get('shape_identity')):
            reasons.append('Shape parent differs')
        if engine == 'recovery':
            if request.parents.get('breakdown') not in (None, identity.get('parent_analysis')): reasons.append('Breakdown parent differs')
            if request.candidate_id and request.candidate_id not in identity.get('candidates', []): reasons.append('Candidate absent')
        if engine == 'readiness':
            anchor = identity['anchor']
            if request.anchor is not None and anchor != request.anchor: reasons.append('Anchor differs')
            if request.candidate_id is not None and anchor.get('candidate_id') not in (None, request.candidate_id): reasons.append('Readiness candidate differs')
            if anchor.get('origin_identity') and request.parents.get('breakdown') not in (None, anchor['origin_identity']):
                reasons.append('Readiness originating analysis differs')
            if request.players and not set(request.players) <= set(identity['players']): reasons.append('Selected players absent')
    except (ValueError, KeyError, TypeError) as exc: reasons.append('Invalid identity: '+str(exc))
    return dict(status=INCOMPATIBLE if reasons else PARTIAL if partial else COMPATIBLE,
        reasons=reasons+partial)


class EvidenceResolver:
    def __init__(self, root, sources):
        self.root = Path(root); self.sources = source_identity(sources)
        self.loads = 0; self.bytes_read = 0; self.projections = {}; self.verified = {}; self.timings = []
        self.inventory_issues = {}

    def folder(self, engine, key):
        if engine not in ENGINES or not re.fullmatch('[a-f0-9]{64}', key): raise ValueError('Invalid evidence reference')
        return self.root/'derived'/('defensive-'+engine)/key

    def manifest(self, engine, key):
        path = self.folder(engine, key)/'manifest.json'
        if path.stat().st_size > 1024**2: raise ValueError('Oversize evidence manifest')
        m = json.loads(path.read_text(encoding='utf-8')); identity = m['identity']
        if m.get('complete') is not True or digest(identity) != key: raise ValueError('Incomplete or invalid identity digest')
        if identity['implementation'] != implementation(engine): raise ValueError('Historical implementation incompatible')
        from importlib import import_module
        if identity.get('version') != import_module('.'+engine+'_runtime', __package__).VERSION: raise ValueError('Engine version differs')
        return m

    def inventory(self, engine, request):
        rows = []; issues = []
        for p in sorted((self.root/'derived'/('defensive-'+engine)).glob('*/manifest.json')):
            try:
                m = self.manifest(engine, p.parent.name); i = m['identity']
                if str(identity_selection(i)['match_id']) != str(request.selection['match_id']): continue
                row = dict(engine=engine, key=p.parent.name, sha256=m['sha256'], identity=i,
                    **compatibility(engine, i, request, self.sources))
                rows.append(row)
            except (OSError, ValueError, KeyError, TypeError) as exc:
                issues.append(dict(key=p.parent.name,status=INCOMPATIBLE,reason=str(exc)))
        self.inventory_issues[engine] = issues
        return rows

    def verify(self, engine, key, stack=()):
        if (engine, key) in stack: raise ValueError('Cyclic evidence dependency')
        m = self.manifest(engine, key); i = m['identity']; path = self.folder(engine, key)/'analysis.json'
        stat = path.stat(); stamp = (stat.st_size, stat.st_mtime_ns, m['sha256'])
        if stat.st_size > MAX_BYTES: raise ValueError('Oversize historical result')
        # At explicit result-load boundaries rehash even when timestamps match.
        # Cursor/figure interactions never call resolve and do not rehash results.
        with path.open('rb') as f: sha = hashlib.file_digest(f, 'sha256').hexdigest()
        if sha != m['sha256']: raise ValueError('Historical result checksum differs')
        self.verified[engine, key] = stamp
        while len(self.verified)>32:self.verified.pop(next(iter(self.verified)))
        for kind, source in i['sources'].items():
            if self.sources.get(kind) != source: raise ValueError('Source hash or revision differs: '+kind)
        trail = (*stack, (engine, key))
        if engine == 'breakdown':
            parent = self.verify('shape', i['shape_identity'], trail)['identity']
            if parent['selection'] != i['selection'] or parent['sources'] != i['sources']:
                raise ValueError('Shape parent interval/source differs')
        if engine == 'recovery':
            parent = self.verify('breakdown', i['parent_analysis'], trail)
            if parent['identity'] != i['parent_identity']: raise ValueError('Parent/child identity differs')
            ps=parse_selection(parent['identity']['selection']);rs=parse_selection(i['authorization'])
            if (ps.match_id,ps.period)!=(rs.match_id,rs.period) or i['team']!=parent['identity']['team']:
                raise ValueError('Recovery parent match/period/team differs')
        if engine == 'readiness' and i['anchor'].get('origin_identity'):
            parent = self.verify('breakdown', i['anchor']['origin_identity'], trail)
            ps = parse_selection(parent['identity']['selection']); rs = parse_selection(i['selection'])
            if (ps.match_id, ps.period) != (rs.match_id, rs.period): raise ValueError('Anchor parent context differs')
        return m

    def raw(self, engine, key):
        m = self.verify(engine, key); path = self.folder(engine, key)/'analysis.json'
        with path.open(encoding='utf-8') as f: data = json.load(f)
        self.loads += 1; self.bytes_read += path.stat().st_size
        if data['identity'] != m['identity'] or data['cache_key'] != key or data['version'] != m['identity']['version']:
            raise ValueError('Payload identity/version differs')
        return data

    def resolve(self, engine, key, request):
        started = time.perf_counter()
        if key is None: return dict(engine=engine, status=MISSING, reasons=['No result selected'])
        try:
            m = self.verify(engine, key); verdict = compatibility(engine, m['identity'], request, self.sources)
            ref = dict(engine=engine, key=key, sha256=m['sha256'], identity=m['identity'], **verdict)
            if verdict['status'] == INCOMPATIBLE: return ref
            token = digest(dict(key=key, request=request.plain(), sha256=m['sha256']))
            cached = self.projections.get(engine)
            if cached and cached[0] == token: return cached[1]
            from .intelligence_projections import project
            data = self.raw(engine, key)
            if data['analyzed_team'] != request.team_id: return dict(ref, status=INCOMPATIBLE, reasons=['Actual analyzed team differs'])
            if engine=='breakdown' and request.candidate_id and not any(c['candidate_id']==request.candidate_id for c in data['candidates']):
                return dict(ref,status=INCOMPATIBLE,reasons=['Candidate absent from the selected originating analysis'])
            ref['projection'] = project(engine, data, request)
            ref['effective_window'] = ref['projection']['effective_window']
            ref['observation_scope'] = dict(population=request.population if engine!='readiness' else 'Explicit original player IDs',
                players=m['identity'].get('players'),scope=m['identity'].get('scope'),
                evaluability='Per-observation status; compatibility does not establish evaluability')
            if engine == 'recovery' and not data['candidates']: ref['status'] = NOT_APPLICABLE
            self.projections[engine] = (token, ref)
            self.timings.append(dict(engine=engine, seconds=time.perf_counter()-started, bytes=(self.folder(engine,key)/'analysis.json').stat().st_size))
            self.timings[:]=self.timings[-64:]
            return ref
        except (OSError, ValueError, KeyError, TypeError) as exc:
            self.projections.pop(engine,None)
            return dict(engine=engine, key=key, status=INCOMPATIBLE, reasons=[str(exc)])

    def release(self):
        count = len(self.projections); self.projections.clear(); self.verified.clear(); self.timings.clear(); return count
