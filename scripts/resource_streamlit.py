"""Temporary diagnostic entry point around the actual F3.5B validation shell.

Run: streamlit run scripts/resource_streamlit.py [localhost flags] -- BASELINE OUTPUT
No UI, science, state contract or persistent application instrumentation changes.
"""
import json
import os
from pathlib import Path
import runpy
import sys
import time
from unittest.mock import patch
import streamlit as st
from streamlit.runtime.scriptrunner import get_script_run_ctx
from resource_probe import PROJECT, portable, save, snapshot, difference
from resource_workload import Calls

sys.path.insert(0, str(PROJECT/'src'))
from defensive_intelligence.catalog import cache_root
from defensive_intelligence import workbench_ui

output = Path(sys.argv[2]).resolve(); root = cache_root().resolve()
if not output.is_relative_to(root) or output.is_relative_to(PROJECT):
    raise ValueError('Diagnostic output must be external DATA')
output.mkdir(parents=True, exist_ok=True)
save(output/'server-pid.json', dict(pid=os.getpid(), parent_pid=os.getppid()))
before = snapshot(); cpu = time.process_time(); calls = Calls()
try:
    from contextlib import ExitStack
    with ExitStack() as stack:
        for name in ('action_svg', 'action_figure', 'integrated_figure'):
            if hasattr(workbench_ui, name):
                stack.enter_context(patch.object(workbench_ui, name, calls.wrap(name, getattr(workbench_ui, name))))
        runpy.run_path(str(PROJECT/'scripts/inspect_workbench.py'), run_name='__main__')
finally:
    ctx = get_script_run_ctx(); models = st.session_state.get('_workbenches', {})
    retained = []
    for mid, model in models.items():
        runtime = model['runtime']; state = model['state']; controller = model['controller']
        retained.append(dict(match_id=mid, perspective=state.perspective, requested_us=state.requested_us,
            speed=state.speed, playing=state.playing, updates=controller.updates, skipped=controller.skipped,
            source_references=state.source_references, presentation_states=len(runtime.states),
            xy_raw_cache=len(runtime.shape.xy.cache), pose_raw_cache=len(runtime.pose.cache) if runtime.pose else 0,
            projections=len(runtime.resolver.projections), visual_rows={k:len(v) for k,v in runtime.visual_rows.items()},
            window_queries=runtime.window_queries, full_result_loads=runtime.resolver.loads,
            last_render_seconds=model.get('last_render_seconds'), evidence_count=len(runtime.evidence),
            measurements=len(model.get('measurements', []))))
    record = dict(session_id=ctx.session_id if ctx else None, **difference(before, snapshot()),
        process_time_seconds=time.process_time()-cpu, calls=calls.rows, retained=retained,
        session_keys={k:type(v).__name__ for k,v in st.session_state.items()})
    with (output/'reruns.jsonl').open('a', encoding='utf-8') as f:
        f.write(portable(json.dumps(record, ensure_ascii=False), root)+'\n')
