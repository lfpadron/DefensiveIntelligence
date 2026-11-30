"""Independent, local-only pose replay and exact (never nearest) XY association."""
from collections import Counter
import hashlib
import json
import math
import re
import time
from typing import Any

from .catalog import cache_path, local_path
from .contextual_contracts import integer, number, xy
from .pose_cache import CacheConfig, PoseAccess, cache_folder, ensure_cache
from .pose_contracts import JOINTS, xyz
from .provenance import inspection_source
from .quality import fingerprint
from .replay_context import ReplayContext, read_context
from .replay_engine import ReplayEngine, detection, open_replay
from .replay_index import file_stamp


def verified_source(mid, kind, manifest, tree, root):
    path = local_path(mid,kind,manifest,root)
    if path is None or not path.is_file(): raise ValueError(f'Local {kind} required; no downloads')
    stamp = file_stamp(path); source = inspection_source(mid,kind,manifest,tree,root)
    observed = fingerprint(path); expected = source.get('expected',{})
    if not source.get('revision') or not any(k in expected for k in ('sha256','git_blob_sha1')):
        raise ValueError(f'{kind}: immutable provenance/integrity reference unavailable')
    if any(observed[k]!=v for k,v in expected.items() if k in observed) or file_stamp(path)!=stamp:
        raise ValueError(f'{kind}: source integrity mismatch; preserved')
    return path, dict(source,**observed), stamp


def pose_source(mid, scope, manifest, tree, root):
    if scope not in ('sample','full'): raise ValueError('Unknown pose scope')
    if manifest.get('frame_rate_fps')!=25 or manifest.get('tracking_frame_rate_fps')!=10:
        raise ValueError('Undocumented 25/10 Hz relationship')
    path, source, stamp = verified_source(mid,'pose_sample' if scope=='sample' else 'pose',manifest,tree,root)
    if scope=='full' and (source.get('revision_type')!='commit' or not re.fullmatch('[a-f0-9]{40}',source.get('revision',''))):
        raise ValueError('Full Body Pose requires immutable Hub receipt')
    return path, source, stamp


def prepare_pose_cache(mid, scope, manifest, tree, root, *, config=None, progress=None, cancel=None):
    path, source, _ = pose_source(mid,scope,manifest,tree,root)
    return ensure_cache(path,mid,source,root,config,member=source.get('zip_member') if scope=='full' else None,
                        progress=progress,cancel=cancel)


def pose_quality_reference(mid, scope, sources, root):
    """Read only small checksum-verified historical summaries, never rerun F1.4."""
    try:
        pointer = json.loads(cache_path(f'metadata/pose-reports/{mid}-{scope}.json',root).read_text(encoding='utf-8'))
        folder = cache_path(pointer['folder'],root)
        manifest = json.loads((folder/'manifest.json').read_text(encoding='utf-8'))
        if not manifest.get('count_exact') or not manifest.get('original_unchanged'): return None
        ident = manifest['identity']
        if ident['scope']!=scope or any(ident['hashes'].get(k)!=s['sha256'] for k,s in sources.items()): return None
        if ident['pose_source_revision']!=sources['pose_sample' if scope=='sample' else 'pose']['revision']: return None
        if ident['github_revision']!=sources['match']['revision']: return None
        summaries = {}
        for name in ('body-pose-quality-summary.json','body-pose-xy-sync-summary.json'):
            path = folder/name
            if path.stat().st_size > 16*1024**2: return None
            raw = path.read_bytes()
            if hashlib.sha256(raw).hexdigest()!=manifest['files'][name]['sha256']: return None
            summaries[name] = json.loads(raw)
        return dict(folder=str(folder),identity=ident,summaries=summaries)
    except (OSError,ValueError,KeyError,TypeError): return None


def open_pose(mid, scope, manifest, tree, root, *, build=False, config=None, xy_engine=None):
    started = time.perf_counter(); config = config or CacheConfig()
    path, source, stamp = pose_source(mid,scope,manifest,tree,root)
    if build:
        access, metrics = ensure_cache(path,mid,source,root,config,member=source.get('zip_member') if scope=='full' else None)
    else:
        access = PoseAccess(path,cache_folder(mid,source,root,config)/'frames.sqlite',source,mid,config)
        metrics = dict(reused=True, cache_bytes=access.database.stat().st_size)
    kind = 'pose_sample' if scope=='sample' else 'pose'
    sources = {kind:source}; stamps = {path:stamp}; warnings = []
    meta_path, sources['match'], stamps_meta = verified_source(mid,'match',manifest,tree,root)
    stamps[meta_path] = stamps_meta
    if meta_path.stat().st_size > 16*1024**2: raise ValueError('Metadata memory limit')
    metadata = json.loads(meta_path.read_text(encoding='utf-8'))
    if str(metadata.get('id'))!=str(mid): raise ValueError('Metadata match mismatch')
    if source.get('manifest_revision')!=sources['match']['revision']:
        raise ValueError('Body Pose manifest and metadata revisions differ')
    context_rows = {}
    for k in ('phases','events'):
        p = local_path(mid,k,manifest,root)
        if p is not None and p.is_file():
            p, sources[k], stamps[p] = verified_source(mid,k,manifest,tree,root)
            if sources[k]['revision']!=sources['match']['revision']: raise ValueError('Context revision mismatch')
            context_rows[k] = read_context(p,mid,phases=k=='phases')
        else: warnings.append(f'Local {k} unavailable; independent Body Pose remains available')
    context = ReplayContext(mid,context_rows.get('phases',()),context_rows.get('events',()))
    if xy_engine is not None:
        xy_engine.unchanged()
        if xy_engine.index.mid!=str(mid) or xy_engine.sources['match']['sha256']!=sources['match']['sha256']:
            raise ValueError('XY replay source does not match Body Pose metadata')
    elif all((p:=local_path(mid,k,manifest,root)) and p.is_file() for k in ('match','tracking','phases','events')):
        try: xy_engine = open_replay(mid,manifest,tree,root)
        except (OSError,ValueError,KeyError) as exc: warnings.append(f'XY association unavailable: {exc}')
    if xy_engine is not None: sources.update(xy_engine.sources)
    engine = PoseEngine(access,metadata,context,sources,xy_engine)
    engine.input_stamps = stamps; engine.scope = scope; engine.warnings = warnings
    engine.metrics = dict(metrics, initial_load_seconds=time.perf_counter()-started)
    engine.quality = pose_quality_reference(mid,scope,sources,root)
    engine.unchanged()
    return engine


def joint_rows(observation):
    container = observation.get('joints')
    status = 'missing' if 'joints' not in observation else 'null' if container is None else 'object' if isinstance(container,dict) else 'invalid'
    joints = container if isinstance(container,dict) else {}
    rows = []
    for name in (*JOINTS, *(k for k in joints if k not in JOINTS)):
        item = joints.get(name); point = xyz(item)
        error = number(item.get('p90_mae_cm')) if isinstance(item,dict) else None
        rows.append(dict(joint=name, present=name in joints, container=status, original=item,
            xyz=point, available=point is not None, p90_mae_cm=error,
            error_status='missing' if not isinstance(item,dict) or 'p90_mae_cm' not in item else
            'valid' if error is not None and error>=0 else 'invalid_or_null'))
    return rows


class PoseEngine(ReplayEngine):
    def __init__(self,index,metadata,context=None,sources=None,xy_engine=None):
        super().__init__(index,metadata,context,sources)
        self.xy_engine = xy_engine; self.scope = 'unknown'; self.warnings = []

    def raw(self, descriptor):
        result = super().raw(descriptor)
        while len(self.cache)>32: self.cache.popitem(last=False)
        return result

    def synchronization(self, descriptor, record):
        frame, period, clock = descriptor['frame'], descriptor['period'], descriptor['clock_us']
        result: dict[str, Any] = dict(status='pose_only', nominal_grid=False, tracking_frame=None, xy_state=None, reason='Not on the shared 200 ms grid')
        if frame is None or period=='unassigned':
            return dict(result,status='unavailable',reason='Known period and original frame required')
        if len(self.index.frame_rows(period,frame))!=1:
            return dict(result,status='conflict',reason='Duplicate Body Pose frame identity')
        if (2*frame)%5: return result
        result.update(nominal_grid=True,tracking_frame=2*frame//5,status='nominal_unverified',reason='XY source unavailable')
        if self.xy_engine is None: return result
        try:
            candidates = self.xy_engine.index.frame_rows(period,result['tracking_frame'])
        except (OSError,ValueError) as exc:
            return dict(result,status='unavailable',reason=f'XY reference cannot be verified: {exc}')
        if not candidates: return dict(result,reason='No XY frame in the same period')
        if len(candidates)!=1: return dict(result,status='conflict',reason='Duplicate XY frame identity')
        row = candidates[0]
        if clock is None or row['clock_us'] is None:
            return dict(result,status='unavailable',reason='Clock missing; nominal grid alone is insufficient')
        if clock!=row['clock_us']:
            return dict(result,status='conflict',reason='Original clocks disagree')
        try:xy_state=self.xy_engine.state(row)
        except (OSError,ValueError) as exc:
            return dict(result,status='unavailable',reason=f'XY reference cannot be verified: {exc}')
        return dict(result,status='verified',reason='Exact match, period, integer grid and clock',xy_state=xy_state)

    def state(self, descriptor):
        raw = self.raw(descriptor)['record']; sync = self.synchronization(descriptor,raw)
        frame = descriptor['frame']; period = integer(descriptor['period'])
        keys = self.context.phase_index.at(period,2*frame//5) if period is not None and frame is not None else []
        phases = [self.context.phase_by_key[k] for k in keys]
        xy_players = (sync['xy_state'] or {}).get('players',[])
        counts = Counter(p['player_id'] for p in xy_players)
        pose_counts = Counter(integer(p.get('player_id')) for p in raw['player_data'])
        players = []
        for observation in raw['player_data']:
            pid = integer(observation.get('player_id')); meta = self.players.get(pid,{})
            rows = joint_rows(observation)
            ref = next((p for p in xy_players if p['player_id']==pid),None)
            comparison: dict[str, Any] = dict(status='unavailable',xy=None,detection=None,distance_m=None,flag_difference=None)
            if pid is not None and ref is not None and counts[pid]==1 and pose_counts[pid]==1:
                comparison.update(status='verified',xy=ref['xy'],detection=ref['detection'],
                    flag_difference=observation.get('is_detected')!=ref['original'].get('is_detected'))
                if xy(observation) and ref['xy']: comparison['distance_m']=math.dist(xy(observation),ref['xy'])
            elif counts[pid]>1 or pose_counts[pid]>1: comparison['status']='conflict'
            players.append(dict(player_id=pid,team_id=meta.get('team_id'),name=meta.get('short_name') or meta.get('last_name',''),
                number=meta.get('number'),original=observation,xy=xy(observation),joints=rows,
                detection=detection(observation.get('is_detected')),xy_reference=comparison,
                available_joints=sum(j['available'] for j in rows),joint_container=rows[0]['container']))
        warnings = list(self.warnings)
        if not players: warnings.append('No player observations; no previous positions carried forward')
        if any(p['available_joints']==0 for p in players): warnings.append('Some players have no available joints')
        if any(p['xy_reference']['flag_difference'] for p in players): warnings.append('Detection flags differ between independently generated products')
        if len(phases)>1: warnings.append('Overlapping phase associations')
        ball = raw.get('ball_data')
        return dict(match_id=self.index.mid,period=descriptor['period'],frame=frame,timestamp=descriptor['timestamp'],
            clock_us=descriptor['clock_us'],ordinal=descriptor['ordinal'],pitch=dict(length_m=self.length,width_m=self.width),
            teams=self.teams,players=players,ball=dict(original=ball,xy=xy(ball),detection=detection(ball.get('is_detected')) if isinstance(ball,dict) else 'unknown',source='Body Pose'),
            tracking_possession=raw.get('possession'),context=dict(phases=phases),synchronization=sync,
            warnings=warnings,provenance=dict(sources=self.sources,scope=self.scope,eligibility='Unverified'))

    def motion(self, rows, player_id, max_postures=12):
        if not 1<=max_postures<=50 or len(rows)>self.index.config.max_sequence_records:
            raise ValueError('Motion selection exceeds bounds')
        # Explicit evenly spaced original records; missing frames are retained as unavailable.
        indices = sorted({round(i*(len(rows)-1)/max(1,min(max_postures,len(rows))-1)) for i in range(min(max_postures,len(rows)))})
        result = []
        for i in indices:
            state = self.state(rows[i]); candidates = [p for p in state['players'] if p['player_id']==player_id]
            result.append(dict(frame=state['frame'],timestamp=state['timestamp'],period=state['period'],
                               player=candidates[0] if len(candidates)==1 else None))
        return result


def shared_position(state, source):
    return dict(match_id=state['match_id'],period=state['period'],clock_us=state.get('clock_us'),
                phases=[p['phase_key'] for p in state['context']['phases']],source=source)


def map_shared(index, shared):
    if shared.get('match_id')!=index.mid or shared.get('period')=='unassigned' or shared.get('clock_us') is None:
        return None
    rows = index.query('period=? AND clock_us=?',(shared['period'],shared['clock_us']))
    return rows[0] if len(rows)==1 else None
