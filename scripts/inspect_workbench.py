"""Explicit visual-validation entry point seeded from a prior local validation report.

Run with Streamlit and pass the validation JSON after --. This invokes the actual
application shell/renderers; it does not modify the production entry workflow.
"""
from contextlib import ExitStack
from dataclasses import asdict
import json
from pathlib import Path
import sys
from unittest.mock import patch
import streamlit as st
PROJECT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(PROJECT/'src'))
from defensive_intelligence.catalog import cache_root,load_catalog
from defensive_intelligence.workbench_runtime import WorkbenchRuntime
from defensive_intelligence.workbench_state import WorkbenchState,PlaybackController
from defensive_intelligence.workbench_navigation import VIEW
from defensive_intelligence.app_ui import main


with ExitStack() as guards:
    for target in ('urllib.request.urlopen','defensive_intelligence.catalog.urlopen',
        'defensive_intelligence.pose_replay_engine.ensure_cache','defensive_intelligence.replay_engine.ensure_index',
        'defensive_intelligence.shape_runtime.calculate','defensive_intelligence.breakdown_runtime.analyze_prepared',
        'defensive_intelligence.recovery_runtime.calculate','defensive_intelligence.readiness_runtime.ReadinessRuntime.analyze'):
        guards.enter_context(patch(target,side_effect=AssertionError('Visual validation forbids transfer/build/analysis: '+target)))
    if '_visual_validation_initialized' not in st.session_state:
        report=json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'));root=cache_root();_,manifest,tree,_=load_catalog(root)
        mid=report['match_id']
        history=json.loads((root/'derived'/'defensive-shape'/report['keys']['shape']/'analysis.json').read_text(encoding='utf-8'))
        receipt=history['catalog_context'];pin=receipt['identity']+':'+receipt['sha256'];del history
        runtime=WorkbenchRuntime(mid,manifest,tree,root,report['cases']['A']['selection'],catalog_pin=pin)
        runtime.open_pose('full');runtime.load_results(report['keys'])
        state=WorkbenchState(asdict(runtime.selection));state.choose_moment(report['cases']['B']['Representative peak']['key_moment'])
        state.player_id=report['cases']['F']['player_id'];state.set_region(report['cases']['E']['region'])
        state.result_identities=report['keys'];state.origin=dict(view='Tactical Episode Explorer — F2.3',selection=state.selection)
        st.session_state['_workbenches']={mid:dict(state=state,runtime=runtime,controller=PlaybackController(),measurements=[],exports=None)}
        st.session_state['_episode_selections']={mid:state.selection};st.session_state['selected_match_id']=mid
        st.session_state['main_view']='3 · Defensive Intelligence';st.session_state['defensive_view']=VIEW
        st.session_state['_visual_validation_initialized']=True
        st.session_state['_catalog_pin']=pin;st.session_state['_catalog_choice_'+mid]=pin
    main(PROJECT)
