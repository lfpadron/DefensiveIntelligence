"""Independent replay states from original observations, with bounded frame caching."""
from collections import OrderedDict, Counter
import json
import time

from .catalog import local_path
from .contextual_contracts import integer, number, xy
from .provenance import inspection_source
from .quality import fingerprint
from .replay_index import ensure_index, file_stamp
from .replay_context import ReplayContext, read_context, saved_quality


def detection(value):
    return 'detected' if value is True else 'extrapolated' if value is False else 'unknown'


def open_replay(mid, manifest, tree, root):
    """Explicit local verification. Does not download or run a quality analysis."""
    started = time.perf_counter(); sources = {}; paths = {}; stamps = {}
    for kind in ('match','tracking','events','phases'):
        path = local_path(mid,kind,manifest,root)
        if not path or not path.is_file():
            raise ValueError(f'Local {kind} required; replay never downloads data')
        stamps[kind] = file_stamp(path)
        observed = fingerprint(path)
        source = inspection_source(mid,kind,manifest,tree,root)
        if not source.get('revision'):
            raise ValueError(f'{kind}: source revision unavailable')
        if any(observed[k] != v for k,v in source.get('expected',{}).items() if k in observed):
            raise ValueError(f'{kind}: expected integrity differs; original preserved')
        if not any(k in source.get('expected',{}) for k in ('sha256','git_blob_sha1')):
            raise ValueError(f'{kind}: no expected source integrity; verify provenance first')
        sources[kind] = dict(source, **observed); paths[kind] = path
    if len({s['revision'] for s in sources.values()}) != 1:
        raise ValueError('Replay source revisions differ')
    if paths['match'].stat().st_size > 16*1024*1024:
        raise ValueError('Metadata exceeds bounded JSON limit')
    metadata = json.loads(paths['match'].read_text(encoding='utf-8'))
    if str(metadata.get('id')) != str(mid):
        raise ValueError('Metadata match ID differs')
    context = ReplayContext(mid, read_context(paths['phases'],mid,phases=True), read_context(paths['events'],mid))
    index, metrics = ensure_index(paths['tracking'],mid,sources['tracking'],root)
    if any(file_stamp(paths[k]) != stamps[k] for k in paths):
        raise ValueError('An input changed during replay preparation')
    engine = ReplayEngine(index,metadata,context,sources)
    engine.input_stamps = {paths[k]:stamps[k] for k in paths}
    engine.quality = saved_quality(root,sources)
    engine.metrics = dict(index=metrics, initial_load_seconds=time.perf_counter()-started)
    return engine


class ReplayEngine:
    def __init__(self, index, metadata, context=None, sources=None):
        self.index, self.metadata = index, metadata
        self.context = context or ReplayContext(index.mid)
        self.sources = sources or {}; self.input_stamps = {}; self.quality = {}; self.metrics = {}
        self.players = {integer(p.get('id')):p for p in metadata.get('players',[])}
        self.teams = [metadata.get(k,{}) for k in ('home_team','away_team')]
        self.length, self.width = number(metadata.get('pitch_length')), number(metadata.get('pitch_width'))
        if not self.length or not self.width or self.length <= 0 or self.width <= 0:
            raise ValueError('Finite positive pitch dimensions required from metadata')
        self.cache = OrderedDict()

    def unchanged(self):
        self.index.unchanged()
        if any(file_stamp(path) != stamp for path,stamp in self.input_stamps.items()):
            raise ValueError('A replay input changed; reopen and verify inputs')

    def raw(self, descriptor):
        self.unchanged(); key = descriptor['ordinal']
        if key not in self.cache:
            self.cache[key] = self.index.read(descriptor)
            if len(self.cache)>512:
                self.cache.popitem(last=False)
        self.cache.move_to_end(key)
        return self.cache[key]

    def state(self, descriptor):
        raw = self.raw(descriptor)['record']; record = raw or {}
        players = []
        for observation in record.get('player_data',[]):
            pid = integer(observation.get('player_id')); meta = self.players.get(pid,{})
            players.append(dict(player_id=pid, team_id=meta.get('team_id'), name=meta.get('short_name') or
                ' '.join(str(meta.get(k) or '') for k in ('first_name','last_name')).strip(), number=meta.get('number'),
                original=dict(observation), xy=xy(observation), detection=detection(observation.get('is_detected'))))
        ball = record.get('ball_data')
        context = self.context.at(descriptor['period'],descriptor['frame'],descriptor['clock_us'])
        warnings = list(context['warnings'])
        if raw is None: warnings.append('Malformed original record: no observations rendered')
        if not players: warnings.append('No player observations in this frame')
        if xy(ball) is None: warnings.append('Ball position unavailable in this frame')
        ids = Counter(p['player_id'] for p in players)
        if any(pid is None or count>1 for pid,count in ids.items()): warnings.append('Missing or duplicate player identity')
        if any(p['xy'] is None for p in players): warnings.append('Player coordinates unavailable')
        if any(p['player_id'] not in self.players for p in players): warnings.append('Unknown metadata player')
        if any(abs(p['xy'][0])>self.length/2 or abs(p['xy'][1])>self.width/2 for p in players if p['xy']):
            warnings.append('Player position outside pitch; view expands to include it')
        if xy(ball) is not None and (abs(xy(ball)[0])>self.length/2 or abs(xy(ball)[1])>self.width/2):
            warnings.append('Ball position outside pitch; view expands to include it')
        possession = record.get('possession') or {}
        # group is a delivered label; a team inferred from a player is labelled separately.
        possession_player = integer(possession.get('player_id')) if isinstance(possession,dict) else None
        inferred = self.players.get(possession_player,{}).get('team_id')
        group=possession.get('group') if isinstance(possession,dict) else None
        group_team=self.metadata.get('home_team' if group=='home team' else 'away_team',{}).get('id') if group in ('home team','away team') else None
        phase_teams = [p['team_in_possession_id'] for p in context['phases']]
        if group_team is not None and any(t!=group_team for t in phase_teams):
            warnings.append('Tracking group and phase possession disagree')
        if group_team is not None and inferred is not None and group_team!=inferred:
            warnings.append('Tracking group and possessing player team disagree')
        if inferred is not None and phase_teams and any(t != inferred for t in phase_teams):
            warnings.append('Tracking player team and phase possession disagree')
        return dict(match_id=self.index.mid, period=descriptor['period'], frame=descriptor['frame'],
            timestamp=descriptor['timestamp'], ordinal=descriptor['ordinal'], teams=self.teams,
            pitch=dict(length_m=self.length,width_m=self.width), players=players,
            ball=dict(original=ball,xy=xy(ball),detection=detection(ball.get('is_detected')) if isinstance(ball,dict) else 'unknown'),
            tracking_possession=possession, tracking_group_team=group_team, tracking_player_team_inferred=inferred, phase_possession=phase_teams,
            context=context, quality=dict(warnings=warnings, observed=len(players),
                detected=sum(p['detection']=='detected' for p in players), extrapolated=sum(p['detection']=='extrapolated' for p in players),
                unknown=sum(p['detection']=='unknown' for p in players)),
            provenance=dict(sources=self.sources, original_record=dict(descriptor), eligibility='Unverified'))

    def trails(self, descriptor, seconds=2.0):
        if not 0 < seconds <= 10: raise ValueError('Trail window must be in (0,10] seconds')
        if descriptor['clock_us'] is None or descriptor['period']=='unassigned': return []
        end = descriptor['clock_us']/1e6
        rows = self.index.times(descriptor['period'],max(0,end-seconds),end+0.000001)
        rows = [r for r in rows if r['ordinal']<=descriptor['ordinal']]
        segments = {}; previous = None; previous_entities = {}
        for row in rows:
            state = self.state(row); entities = {}
            counts = Counter(p['player_id'] for p in state['players'])
            for p in state['players']:
                if p['player_id'] is not None and counts[p['player_id']]==1 and p['xy'] is not None:
                    entities[str(p['player_id'])] = (p['xy'],p['detection'],p['team_id'])
            if state['ball']['xy'] is not None:
                entities['ball'] = (state['ball']['xy'],state['ball']['detection'],None)
            continuous = previous is not None and row['ordinal']==previous['ordinal']+1 and row['offset']==previous['offset']+previous['length']
            continuous = continuous and row['frame'] is not None and previous['frame'] is not None and row['frame']==previous['frame']+1
            continuous = continuous and 80_000 <= row['clock_us']-previous['clock_us'] <= 120_000
            if not continuous: segments = {}
            segments = {key:segments.get(key,[]) for key in entities}
            if continuous:
                for key in entities.keys() & previous_entities.keys():
                    a,b = previous_entities[key],entities[key]
                    status = 'unknown' if 'unknown' in (a[1],b[1]) else a[1] if a[1]==b[1] else 'mixed'
                    segments[key].append(dict(entity=key,start=a[0],end=b[0],detection=status,team_id=b[2]))
            previous, previous_entities = row,entities
        return [segment for history in segments.values() for segment in history]
