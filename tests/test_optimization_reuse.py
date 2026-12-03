import json
import os
from unittest.mock import patch
import pytest
from test_breakdown_runtime import breakdown_inputs,prepared
from test_recovery_runtime import configured
from test_workbench import workbench
from test_contextual import contextual_metadata
from defensive_intelligence.managed_runtime import VerifiedBreakdownRuntime,ManagedShapeRuntime
from defensive_intelligence.operational_profiles import bound_runtime,PROFILES
from defensive_intelligence.shape_contracts import ShapeConfig
from defensive_intelligence.intelligence_contracts import MISSING
from defensive_intelligence.workbench_state import PERSPECTIVES


def test_verified_parent_reuses_and_detects_memory_edit(breakdown_inputs):
    service,parent,selection=configured(breakdown_inputs)
    runtime=VerifiedBreakdownRuntime(service.shape);key=parent['cache_key']
    first=runtime.load(key)
    assert runtime.load(key) is first and runtime.parent_loads==1 and runtime.parent_hits==1
    first['summary']['candidates']=999
    with pytest.raises(ValueError,match='modified'):runtime.load(key)


def test_verified_parent_detects_disk_edit_same_timestamp(breakdown_inputs):
    service,parent,_=configured(breakdown_inputs);runtime=VerifiedBreakdownRuntime(service.shape)
    runtime.load(parent['cache_key']);p=runtime.root/'derived/defensive-breakdown'/parent['cache_key']/'analysis.json'
    stat=p.stat();raw=p.read_bytes();p.write_bytes(raw[:-1]+b' ');os.utime(p,ns=(stat.st_atime_ns,stat.st_mtime_ns))
    with pytest.raises(ValueError,match='checksum'):runtime.load(parent['cache_key'])


def test_optimized_preparation_never_calls_mtime_selector(breakdown_inputs):
    root,manifest,tree,_=breakdown_inputs
    with patch('defensive_intelligence.shape_runtime.catalog_snapshot',side_effect=AssertionError('mtime selection')):
        runtime=ManagedShapeRuntime('11',manifest,tree,root)
    assert runtime.catalog_provenance['mode']=='official-phase-fallback'


def test_resource_profiles_exact_scientific_equivalence(breakdown_inputs):
    root,manifest,tree,_=breakdown_inputs;old,selection=prepared(breakdown_inputs)
    expected=old.analyze(selection,ShapeConfig())
    for name in PROFILES:
        runtime=ManagedShapeRuntime('11',manifest,tree,root);bound_runtime(runtime,name)
        result=runtime.analyze(selection,ShapeConfig())
        # JSON roundtrip turns geometry tuples into lists; all scientific fields remain.
        assert json.dumps(result,sort_keys=True)==json.dumps(expected,sort_keys=True)
        assert result['cache_key']==expected['cache_key']


def test_timeline_batch_and_warm_reuse(workbench):
    runtime,_=workbench
    refs={e:dict(engine=e,status=MISSING,reasons=['fixture']) for e in ('shape','breakdown','recovery','readiness')}
    with patch.object(runtime.resolver,'resolve',side_effect=lambda e,*a:refs[e]):
        before=runtime.timeline_rebuilds;runtime.load_results({})
        assert runtime.timeline_rebuilds==before+1
        runtime.load_results({});assert runtime.timeline_rebuilds==before+1
        runtime.release();runtime.load_results({});assert runtime.timeline_rebuilds==before+2


@pytest.mark.parametrize('name',list(PROFILES))
def test_three_rounds_four_views_cache_bounds(workbench,name):
    runtime,state=workbench
    bound_runtime(runtime,name);state.player_id=1;state.set_region((-10,-5,10,5))
    for round_number in range(3):
        for view in PERSPECTIVES:
            state.switch(view)
            for clock in range(0,400000,40000):state.seek(clock);runtime.snapshot(state)
            assert len(runtime.states)<=runtime.presentation_limit
            assert state.player_id==1 and state.region==(-10,-5,10,5)
        runtime.release();assert not runtime.evidence and not runtime.states and not runtime.resolver.projections
