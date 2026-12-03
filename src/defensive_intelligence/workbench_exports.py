"""Small snapshot package; immutable references, no complete historical table copies."""
import hashlib,json
from .episode_runtime import digest
from .workbench_graphics import action_svg,contextual_metrics
from .intelligence_contracts import integrated_contract


def export_workbench(runtime,state,snapshot):
    contract=integrated_contract(runtime.request,runtime.evidence)
    payloads={'workbench-state.json':state.plain(),'episode-and-moment.json':dict(selection=state.selection,moment=state.key_moment),
        'compatible-results.json':contract,'perspective.json':dict(perspective=state.perspective,region=state.region,player=state.player_id,layers=state.layers,camera=state.camera),
        'contextual-metrics.json':contextual_metrics(runtime,state,snapshot),
        'provenance.json':dict(sources=runtime.resolver.sources,frames=state.source_references,windows=runtime.windows,errors=runtime.errors,eligibility='Unverified')}
    from pathlib import Path
    implementation={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in Path(__file__).parent.glob('workbench_*.py')}
    key=digest(dict(payloads=payloads,implementation=implementation));folder=runtime.root/'derived'/'tactical-workbench-exports'/key;folder.mkdir(parents=True,exist_ok=True)
    for name,data in payloads.items():(folder/name).write_text(json.dumps(data,ensure_ascii=False,allow_nan=False,indent=2),encoding='utf-8')
    (folder/'action.svg').write_text(action_svg(runtime,state,snapshot),encoding='utf-8')
    files={p.name:dict(sha256=hashlib.sha256(p.read_bytes()).hexdigest(),bytes=p.stat().st_size) for p in folder.iterdir() if p.name!='manifest.json'}
    (folder/'manifest.json').write_text(json.dumps(dict(schema_version='1.0.0',complete=True,key=key,implementation=implementation,files=files),indent=2),encoding='utf-8')
    return folder
