"""Operational adapters; protected scientific implementations remain unchanged."""
import json
from pathlib import Path
import time
from . import shape_runtime as sr
from .catalog_selection import select
from .breakdown_runtime import BreakdownRuntime
from .intelligence_resolver import EvidenceResolver
from .artifact_contracts import checksum
from .readiness_runtime import ReadinessRuntime
from .operational_profiles import BoundedCache


class ManagedShapeRuntime(sr.ShapeRuntime):
    """Same source/index preparation, explicit catalog resolution before any analysis.

    The small preparation adapter avoids calling the legacy mtime selector; numerical
    analyze/unchanged/engine methods are inherited unchanged.
    """
    def __init__(self, mid, manifest, tree, root, *, catalog_pin=None):
        started=time.perf_counter(); self.mid,self.root=str(mid),Path(root)
        self.sources,self.paths,self.stamps={},{},{}
        for kind in ('match','tracking','events','phases'):
            path,source,stamp=sr.verified_source(mid,kind,manifest,tree,root)
            self.sources[kind]=source; self.paths[kind]=path; self.stamps[path]=stamp
        if len({s['revision'] for s in self.sources.values()})!=1: raise ValueError('Source revisions differ')
        if self.paths['match'].stat().st_size>16*1024**2: raise ValueError('Metadata size limit')
        self.metadata=json.loads(self.paths['match'].read_text(encoding='utf-8'))
        if str(self.metadata.get('id'))!=self.mid: raise ValueError('Metadata match differs')
        self.phases=sr.read_context(self.paths['phases'],mid,phases=True); self.events=sr.read_context(self.paths['events'],mid)
        self.context=sr.ReplayContext(mid,self.phases,self.events)
        database=sr.index_path(mid,self.sources['tracking'],self.root)
        if not database.is_file(): raise ValueError('Existing XY index required')
        self.databases={'xy':database}
        index=sr.TrackingAccess(self.paths['tracking'],database,self.sources['tracking'],mid)
        self.xy=sr.ReplayEngine(index,self.metadata,self.context,sr.source_identity(self.sources))
        self.xy.input_stamps=self.stamps; self.xy.quality=sr.saved_quality(self.root,self.sources)
        self.data,self.catalog_provenance=select(self.root,mid,self.sources,catalog_pin)
        self.catalog_pin=catalog_pin; self.reports={}; self.notices=['Catalog context is historical; no new quality assessment.']
        if self.data is None:
            self.data=sr.build_catalog(self.mid,self.phases,self.metadata,self.events,reports={},availability={})
            self.data.update(provenance=sr.source_identity(self.sources),availability={},reports={})
            self.data['identity']=sr.digest(dict(sources=sr.source_identity(self.sources),scope='XY-only official phase fallback'))
            self.notices.append('Official phase fallback; historical coverage unavailable.')
        self.metrics=dict(initial_preparation_seconds=time.perf_counter()-started,pose_reads=0,catalog_snapshot=self.catalog_provenance,
            source_hashes={k:s['sha256'] for k,s in self.sources.items()})
        self.last_result=None; self.last_key=None; self.last_access={}; self.unchanged()


class VerifiedBreakdownRuntime(BreakdownRuntime):
    """One verified parent pair, rehashed at each analysis transaction boundary.

    Hashing detects even changed files with preserved timestamps. Payloads and their
    manifests are independently checked; no duplicate raw JSON is retained.
    """
    def __init__(self, shape_runtime):
        super().__init__(shape_runtime)
        self.parent_loads=0; self.parent_hits=0; self.integrity_bytes=0; self._parent_token=None

    def load(self,key):
        self.shape.unchanged()
        resolver=EvidenceResolver(self.root,self.shape.sources)
        # A fresh resolver forces content rehash, including the parent dependency.
        receipt=resolver.verify('breakdown',key)
        parent=receipt['identity']['shape_identity']
        parent_receipt=resolver.manifest('shape',parent)
        token=(key,receipt['sha256'],parent,parent_receipt['sha256'])
        self.integrity_bytes+=sum((resolver.folder(e,k)/'analysis.json').stat().st_size for e,k in [('breakdown',key),('shape',parent)])
        if token==self._parent_token and self.last_result is not None and self.bundle is not None:
            # Reject in-memory edits as well as disk changes; copies are not trusted.
            if sr.digest(self.last_result)!=self._result_digest or sr.digest(self.bundle)!=self._bundle_digest:
                self._parent_token=None; raise ValueError('Retained parent payload was modified')
            self.parent_hits+=1; self.last_access=dict(reused='verified parent memory',metrics_preparation_seconds=0.)
            return self.last_result
        result=super().load(key); self.parent_loads+=1
        self._parent_token=token; self._result_digest=sr.digest(result); self._bundle_digest=sr.digest(self.bundle)
        return result


class ManagedReadinessRuntime(ReadinessRuntime):
    """One selected observation window; bounded geometry and result caches."""
    def __init__(self,*args,**kwargs):
        super().__init__(*args,**kwargs)
        self.geometry=BoundedCache(4096); self.results=BoundedCache(1); self._window_token=None

    def prepare(self,selection):
        from .episode_selection import parse_selection
        selected=parse_selection(selection)
        if self._window_token!=selected.token:
            self.states.clear(); self.geometry.clear(); self._window_token=selected.token
        # Inspect indexed descriptors before materializing source observations.
        from .readiness_runtime import window_details
        rows,_=window_details(self.pose,selection)
        if len(rows)>5000: raise ValueError('Selected readiness window exceeds 5000 observations; choose a shorter interval')
        return super().prepare(selection)
