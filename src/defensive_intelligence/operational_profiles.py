"""Operational limits, deliberately absent from scientific configuration/identity."""
from collections import OrderedDict
from dataclasses import asdict, dataclass
import os


@dataclass(frozen=True)
class ResourceProfile:
    name: str
    xy_records: int
    pose_records: int
    presentation_states: int
    results: int
    refresh_seconds: float
    scientific_workers: int = 1
    preload: bool = False

    def plain(self): return asdict(self)


PROFILES = {p.name:p for p in (
    ResourceProfile('Eco',128,8,6,1,1.),
    ResourceProfile('Balanced',256,16,9,2,.75),
    ResourceProfile('Performance',512,32,12,3,.5))}


def profile(name=None):
    name = name or os.environ.get('DI_RESOURCE_PROFILE','Eco')
    if name not in PROFILES: raise ValueError('Unknown operational resource profile')
    return PROFILES[name]


class BoundedCache(OrderedDict):
    """LRU container compatible with existing source caches. No disk eviction."""
    def __init__(self, limit, values=()):
        if limit < 1: raise ValueError('Positive capacity required')
        self.limit = limit; self.hits = 0; self.misses = 0; self.evictions = 0
        super().__init__(); self.update(values)

    def __setitem__(self, key, value):
        super().__setitem__(key,value); self.move_to_end(key)
        while len(self)>self.limit: self.popitem(last=False); self.evictions += 1

    def get(self,key,default=None):
        if key in self:
            self.hits += 1; self.move_to_end(key); return self[key]
        self.misses += 1; return default


def bound_runtime(runtime, name=None):
    """Call between transactions only; retain the active scientific window intact."""
    p = profile(name); seen = set()
    def visit(obj):
        if obj is None or id(obj) in seen: return
        seen.add(id(obj))
        for attr in ('shape','xy','pose','breakdown'): visit(getattr(obj,attr,None))
        if hasattr(obj,'cache'):
            limit = p.pose_records if hasattr(obj,'scope') else p.xy_records
            if not isinstance(obj.cache,BoundedCache) or obj.cache.limit!=limit: obj.cache = BoundedCache(limit,obj.cache)
        for attr in ('results','extensions'):
            value=getattr(obj,attr,None)
            if value is not None and (not isinstance(value,BoundedCache) or value.limit!=p.results):setattr(obj,attr,BoundedCache(p.results,value))
        if hasattr(obj,'prepared') and isinstance(obj.prepared,dict) and hasattr(obj,'extensions'):
            if not isinstance(obj.prepared,BoundedCache) or obj.prepared.limit!=32*p.results:obj.prepared = BoundedCache(32*p.results,obj.prepared)
        if hasattr(obj,'presentation_limit'):
            obj.presentation_limit = p.presentation_states
            while len(obj.states)>obj.presentation_limit:obj.states.popitem(last=False)
    visit(runtime)
    return p
