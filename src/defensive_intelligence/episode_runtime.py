"""Local catalogue lifetime and explicit read-only indexed handoffs. No builders/downloads."""
import hashlib
import json
import time
from typing import Any, cast
from pathlib import Path

from .catalog import local_path, remote_status, write_json_atomic
from .contextual_contracts import clock_seconds
from .episode_catalog import VERSION, build_catalog
from .episode_quality import load_reports
from .episode_selection import resolve_episode
from .pose_cache import CacheConfig, PoseAccess, cache_folder
from .pose_replay_engine import PoseEngine, verified_source, pose_quality_reference
from .replay_context import ReplayContext, read_context, saved_quality
from .replay_engine import ReplayEngine
from .replay_index import IndexConfig, TrackingAccess, index_identity, file_stamp


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, allow_nan=False).encode()).hexdigest()


def index_path(mid, source, root):
    return root/'derived'/'replay-index'/digest(index_identity(mid, source, IndexConfig()))/'offsets.sqlite'


class EpisodeCatalog:
    def __init__(self, mid, manifest, tree, root):
        started = time.perf_counter()
        self.mid, self.root = str(mid), root
        self.sources, self.paths, self.stamps, self.engines = {}, {}, {}, {}
        self.notices = []; availability: dict[str, dict[str, Any]] = {}
        for kind in ('match', 'phases', 'events', 'tracking', 'pose_sample', 'pose'):
            path = local_path(mid, kind, manifest, root)
            availability[kind] = dict(declared=remote_status(mid, kind, manifest, tree), local=bool(path and path.is_file()),
                                      source_verified=False, cache_prepared=False, evaluated=False)
            if path is not None and path.is_file():
                try:
                    path, source, stamp = verified_source(mid, kind, manifest, tree, root)
                    self.paths[kind], self.sources[kind], self.stamps[path] = path, source, stamp
                    availability[kind]['source_verified'] = True
                except (OSError, ValueError, KeyError) as exc:
                    self.notices.append(f'{kind}: {exc}')
        if not {'match', 'phases'} <= self.sources.keys():
            raise ValueError('Verified local match metadata and phases are required; nothing was downloaded')
        revision = self.sources['match']['revision']
        if str(manifest.get('sample', {}).get('match_id')) == self.mid:
            availability['pose_sample']['declared_sample'] = {k: v for k, v in manifest['sample'].items()
                if k in ('phase_index', 'tracking_frame_start', 'tracking_frame_end', 'pose_frames', 'joint_observations')}
            availability['pose_sample']['declaration_note'] = 'Provider declaration only; SCI-008 observed mapping can differ. Never rewrite original phase ID.'
        for k in ('phases', 'events', 'tracking'):
            if k in self.sources and self.sources[k]['revision'] != revision:
                raise ValueError(f'{k}: source revision differs')
        if self.paths['match'].stat().st_size > 16*1024**2: raise ValueError('Metadata limit')
        self.metadata = json.loads(self.paths['match'].read_text(encoding='utf-8'))
        if str(self.metadata.get('id')) != self.mid: raise ValueError('Metadata match differs')
        self.phases = read_context(self.paths['phases'], mid, phases=True)
        self.events = read_context(self.paths['events'], mid) if 'events' in self.paths else []
        self.context = ReplayContext(mid, self.phases, self.events)
        self.reports, notices = load_reports(root, mid, self.sources); self.notices.extend(notices)
        tracking_saved = saved_quality(root, self.sources).get('tracking-quality')
        tracking_reference = None
        if tracking_saved:
            report = tracking_saved['report']
            if (str(report.get('match_id')) == self.mid and report.get('count_exact') is True
                    and report.get('complete') is True and report.get('original_unchanged') is True):
                tracking_reference = dict(sha256=tracking_saved['sha256'], integrity=tracking_saved['integrity'],
                    analyzer_version=report.get('analyzer_version'), scope='source-wide, not per-phase',
                    counts=report.get('counts'), issues=report.get('issues'), semantics=report.get('semantics'),
                    configuration=report.get('configuration'))
        for name, kind in [('xy', 'tracking'), ('pose_full', 'pose'), ('pose_sample', 'pose_sample')]:
            availability[kind]['evaluated'] = name in self.reports
        self.databases = {}
        for domain, kind in [('xy', 'tracking'), ('full', 'pose'), ('sample', 'pose_sample')]:
            if kind not in self.sources: continue
            if domain != 'xy' and (manifest.get('frame_rate_fps') != 25 or manifest.get('tracking_frame_rate_fps') != 10):
                self.notices.append(f'{domain}: undocumented 25/10 Hz relationship; indexed handoff unavailable')
                continue
            source = self.sources[kind]
            path = index_path(mid, source, root) if domain == 'xy' else cache_folder(mid, source, root)/'frames.sqlite'
            try:
                receipt = json.loads((path.parent/'manifest.json').read_text(encoding='utf-8'))
                if not path.is_file() or receipt.get('complete') is not True: continue
                from .pose_cache import identity as pose_identity
                expected = index_identity(mid, source, IndexConfig()) if domain == 'xy' else pose_identity(mid, source, CacheConfig())
                if receipt.get('identity') != expected: continue
                self.databases[domain] = path
                availability[kind]['cache_prepared'] = True
                availability[kind]['cache_verification'] = 'Compatible completion manifest; database verified on explicit indexed access'
            except (OSError, ValueError, KeyError): pass
        provenance = {k: {field: v for field, v in source.items() if field in
            ('sha256', 'git_blob_sha1', 'size_bytes', 'revision', 'revision_type', 'manifest_revision', 'url', 'zip_member')}
            for k, source in self.sources.items()}
        identity = dict(version=VERSION, match_id=self.mid, sources=provenance, availability=availability,
                        tracking_quality_reference=tracking_reference,
                        reports={k: r['provenance'] for k, r in self.reports.items()},
                        implementation={name: hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()
                            for name in ('episode_catalog.py', 'episode_quality.py')},
                        configuration=dict(unit='official phase source row', frame_domain='xy', event_anchor='start'))
        self.key = digest(identity); self.folder = root/'derived'/'episode-catalog'/self.key
        path = self.folder/'catalog.json'; reused = False
        try:
            raw = path.read_bytes()
            receipt = json.loads((self.folder/'manifest.json').read_text(encoding='utf-8'))
            if receipt['identity'] != identity or receipt['sha256'] != hashlib.sha256(raw).hexdigest(): raise ValueError('Catalogue checksum differs')
            self.data = json.loads(raw); reused = True
        except (OSError, ValueError, KeyError):
            self.data = build_catalog(mid, self.phases, self.metadata, self.events, self.reports, availability)
            self.data['provenance'] = provenance; self.data['identity'] = self.key
            self.data['tracking_quality_reference'] = tracking_reference
            write_json_atomic(path, self.data)
            write_json_atomic(self.folder/'manifest.json', dict(identity=identity, sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        self.unchanged()
        self.metrics = dict(initial_seconds=time.perf_counter()-started, reused=reused,
                            derived_bytes=sum(p.stat().st_size for p in self.folder.iterdir()))

    def unchanged(self):
        if any(not p.is_file() or file_stamp(p) != stamp for p, stamp in self.stamps.items()):
            raise ValueError('Local input changed; explicitly reopen and verify the catalogue')

    def engine(self, domain):
        """Open an existing verified index only. Never call ensure_index/ensure_cache."""
        self.unchanged()
        if domain in self.engines:
            self.engines[domain].unchanged(); return self.engines[domain]
        if domain not in self.databases: raise ValueError(f'{domain}: compatible prepared local index unavailable; no cache was built')
        started = time.perf_counter()
        if domain == 'xy':
            if not {'match', 'tracking', 'events', 'phases'} <= self.sources.keys(): raise ValueError('Local XY/context inputs unavailable')
            index = TrackingAccess(self.paths['tracking'], self.databases['xy'], self.sources['tracking'], self.mid)
            engine = ReplayEngine(index, self.metadata, self.context, self.sources)
            engine.quality = saved_quality(self.root, self.sources)
        else:
            kind = 'pose' if domain == 'full' else 'pose_sample'
            source = self.sources[kind]
            if source.get('manifest_revision') != self.sources['match']['revision']:
                raise ValueError('Pose manifest revision differs')
            index = PoseAccess(self.paths[kind], self.databases[domain], source, self.mid)
            xy = None; warnings = []
            if 'xy' in self.databases:
                try: xy = self.engine('xy')
                except (OSError, ValueError, KeyError) as exc:
                    warnings.append(f'XY association unavailable; independent pose retained: {exc}')
            engine = PoseEngine(index, self.metadata, self.context, self.sources, xy)
            engine.scope = domain; engine.warnings = warnings
            relevant = {k: v for k, v in self.sources.items() if k in ('match', 'phases', 'events', 'tracking', kind)}
            # The existing dynamic XY/pose adapters use different optional summary shapes.
            cast(Any, engine).quality = pose_quality_reference(self.mid, domain, relevant, self.root) if 'pose_'+domain in self.reports else None
        engine.input_stamps = self.stamps.copy()
        engine.metrics = dict(reused=True, initial_load_seconds=time.perf_counter()-started,
                             source_verification='Reused catalogue source hashes and unchanged file stamps')
        self.engines[domain] = engine
        return engine


def window_details(engine, selection):
    rows, metadata = resolve_episode(engine, selection)
    rate = metadata['target_frame_rate_hz']; step_us = round(1e6/rate)
    bounds = next((p for p in engine.index.periods() if p['period'] == str(selection.period)), None)
    requested_start = round((clock_seconds(selection.start_timestamp)-selection.seconds_before)*1e6)
    requested_end = metadata['padded_end_us']
    clocks = sorted({r['clock_us'] for r in rows if r['clock_us'] is not None})
    gaps = [dict(start_us=a+step_us, end_us=b, missing_nominal_slots=max(0, (b-a)//step_us-1))
            for a, b in zip(clocks, clocks[1:]) if b-a > step_us]
    extent_start = bounds['first_us'] if bounds else None
    extent_end = bounds['last_us']+step_us if bounds and bounds['last_us'] is not None else None
    details = dict(metadata, requested_start_us=requested_start, requested_end_us=requested_end,
        requested_duration_seconds=(requested_end-requested_start)/1e6,
        source_period_extent_us=[extent_start, extent_end],
        clipped_before_seconds=max(0, min(requested_end, extent_start)-requested_start)/1e6 if extent_start is not None else None,
        clipped_after_seconds=max(0, requested_end-max(requested_start, extent_end))/1e6 if extent_end is not None else None,
        effective_start_us=clocks[0] if clocks else None, effective_end_us=clocks[-1]+step_us if clocks else None,
        effective_observed_seconds=len(clocks)/rate, internal_gaps=gaps,
        observed_seconds_definition='Unique observed clocks / nominal rate; not uninterrupted duration',
        clockless_records=sum(r['clock_us'] is None for r in rows),
        duplicate_clocks=sum(r['clock_us'] is not None for r in rows)-len(clocks),
        boundary_note='Clipped to observed source extent in this period; not a claim about official whistle time. Gaps are not filled.')
    return rows, details
