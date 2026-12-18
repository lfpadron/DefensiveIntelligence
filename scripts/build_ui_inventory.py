"""Offline UX-003 source inventory. Never imports UI, opens data or runs an engine.

Static loop instances are expanded; data-dependent instances retain their exact
source template and selection rules. The application never reads these exports.
"""
from __future__ import annotations

import ast
import csv
import hashlib
import io
import json
from pathlib import Path
import sys

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / 'src'))
from defensive_intelligence.navigation_labels import (
    DOCUMENT_ONLY, GROUP_PARENTS, GROUPS, SECTIONS, section_label,
)

WIDGETS = {'button', 'download_button', 'checkbox', 'toggle', 'selectbox', 'multiselect',
           'number_input', 'slider', 'text_input', 'text_area', 'segmented_control',
           'radio', 'pills', 'expander', 'form_submit_button', 'plotly_chart', 'dataframe',
           'altair_chart', 'line_chart', 'bar_chart', 'json', 'image'}
PRESENTATIONS = {'plotly_chart','dataframe','altair_chart','line_chart','bar_chart','json','image'}
VIEW = {
    'quality_ui': 'F1.C', 'tracking_ui': 'F1.2', 'contextual_ui': 'F1.3', 'pose_ui': 'F1.4',
    'acquisition_ui': 'SH.DOWNLOAD',
    'replay_ui': 'F2.1', 'pose_explorer_ui': 'F2.2', 'tactical_ui': 'F2.3',
    'shape_ui': 'F3.1', 'breakdown_ui': 'F3.2', 'recovery_ui': 'F3.3',
    'readiness_ui': 'F3.4', 'intelligence_ui': 'F3.5A', 'workbench_ui': 'F3.5B',
    'evidence_ui': 'SH.EVIDENCE',
    'app_ui': 'SH.NAV', 'match_ui': 'SH.MATCH', 'episode_ui': 'SH.EPISODE', 'moment_picker': 'F2.M',
}
SHARED = {
    'SH.NAV': (None, 'Workspace / shared navigation', ['F1', 'F2', 'F3', 'NAV.4']),
    'SH.MATCH': (None, 'Select match', ['F1', 'F2', 'F3', 'NAV.4']),
    'SH.DATA': (None, 'Dataset to inspect', ['F1.E', 'F1.1']),
    'SH.DOWNLOAD': ('F1', 'Confirm download', ['F1.E', 'F1.2', 'F1.3', 'F1.4']),
    'SH.EPISODE': ('F2', 'Shared episode', ['F2.1', 'F2.2']),
    'SH.EVIDENCE': ('F3', 'Historical result decisions', ['F3.5A', 'F3.5B']),
}
PREREQUISITES = {
    'F1.C': 'Cached source catalog; match selection is optional.',
    'F1.E': 'Select match and dataset. Missing files use the download workflow. Preview requires a local file.',
    'F1.1': 'Select match and dataset. Existing inspection controls can read the full selected source.',
    'F1.2': 'Select match. Local XY and metadata are required for analysis; results appear only after explicit analysis in this session.',
    'F1.3': 'Select match. Local match/XY/events/phases are required; result sections require a session contextual report.',
    'F1.4': 'Select match and sample/full source. Load saved Body Pose report to inspect existing results without analysis.',
    'F2.1': 'Select match; Open local replay. Existing local match/XY/events/phases and valid index are required.',
    'F2.2': 'Select match and Body Pose source; Open prepared Body Pose. Existing prepared cache and metadata are required.',
    'F2.3': 'Select match; Open local episode catalog or Open catalog for Defensive Shape. Episode Summary requires Select episode.',
    'F3.1': 'Select an episode via F2.3 or SH.XY; open local XY inputs. Result panels require a compatible executed Shape bundle.',
    'F3.2': 'Open local XY inputs; select episode or load a saved compatible breakdown analysis. Result panels require an executed compatible result.',
    'F3.3': 'Open local XY inputs for recovery or enter from Breakdown. Load an originating compatible analysis with candidates. Result panels require an existing compatible Recovery result.',
    'F3.4': 'Shared episode required; Open existing local readiness inputs. Result panels require an executed compatible result; reuse via F3.5A for UX-003.',
    'F3.5A': 'Shared episode required; Open existing episode evidence, List saved episode results, choose exact identities and Load selected episode results.',
    'F3.5B': 'Select episode in F2.3; Open Tactical Workbench. Pose and historical results are opened explicitly in SB.4.',
    'F2.M': 'Open an existing Replay or Pose model. Official intervals come from that model context; no importance ranking.',
    'SH.XY': 'Open local XY inputs in Shape or Breakdown; original frame and clock bounds must agree in one period.',
    'SH.NAV': 'Cached catalog available. Secondary navigation follows Workspace. Return buttons additionally require compatible origin state.',
    'SH.MATCH': 'Cached match catalog. The sole selected_match_id is shared by all views.',
    'SH.DATA': 'Data Explorer or Data Integrity active; available kinds come from source catalog and local files.',
    'SH.DOWNLOAD': 'Select a missing official file in an allowed match. Prepare XY or full Pose first. Full Pose requires successful sample analysis in this session.',
    'SH.EPISODE': 'Replay/Pose model open and shared episode compatible with original frame domain and period.',
    'SH.EVIDENCE': 'F3.5A.7 or Workbench sidebar SB.4. List for preliminary decisions. Load for verification of selected identities.',
    'SB.1': 'Always displayed.', 'SB.2': 'Always displayed; No match selected is valid.',
    'SB.3': 'A match is selected.', 'SB.4': 'Tactical Workbench active with an open episode.',
    'NAV.4': 'Existing placeholder only. No scientific evaluation functionality is implemented here.',
}
FUNCTION_SECTIONS = {
    ('quality_ui', 'render_asset'): 'SH.DATA', ('shape_ui', 'custom_interval'): 'SH.XY',
    ('shape_ui', 'result_controls'): 'F3.1.5', ('breakdown_ui', 'derived_catalog'): 'F2.3.1',
    ('breakdown_ui', 'saved_controls'): 'F3.2.5', ('breakdown_ui', 'spatial_temporal'): 'F3.2.1',
    ('recovery_ui', 'spatial'): 'F3.3.1', ('intelligence_ui', 'render_fingerprint'): 'F3.5A.4',
    ('intelligence_ui', 'render_matrix'): 'F3.5A.5', ('intelligence_ui', 'render_quality'): 'F3.5A.6',
    ('tactical_ui', 'render_summary'): 'F2.3.3', ('tactical_ui', 'explorer_toolbar'): 'SH.NAV',
    ('intelligence_ui', 'render_anatomy'): 'F3.5A',
}
SHARED_APPLIES = {
    'F2.M': ['F2.1', 'F2.2'], 'SH.XY': ['F3.1', 'F3.2'],
    'SB.1': ['F1','F2','F3','NAV.4'], 'SB.2': ['F1','F2','F3','NAV.4'],
    'SB.3': ['F1','F2','F3','NAV.4'], 'SB.4': ['F3.5B'],
}


class Unknown:
    def __init__(self, expression): self.expression = expression
    def __repr__(self): return '{' + self.expression + '}'


def concrete(value):
    if isinstance(value, Unknown): return False
    if isinstance(value, (list, tuple)): return all(concrete(x) for x in value)
    if isinstance(value, dict): return all(concrete(k) and concrete(v) for k, v in value.items())
    return True


def display(value):
    if isinstance(value, Unknown): return 'Source expression: ' + value.expression
    if isinstance(value, str): return value
    return repr(value)


def evaluate(node, env):
    """Small AST interpreter for static strings/options, never Python eval/exec."""
    if node is None: return None
    expr = ast.unparse(node)
    try:
        if isinstance(node, ast.Constant): return node.value
        if isinstance(node, ast.Name): return env.get(node.id, Unknown(expr))
        if isinstance(node, (ast.List, ast.Tuple, ast.Set)):
            values=[]
            for item in node.elts:
                if isinstance(item, ast.Starred): values.extend(evaluate(item.value,env))
                else: values.append(evaluate(item,env))
            return tuple(values) if isinstance(node,ast.Tuple) else values
        if isinstance(node, ast.Dict):
            return {evaluate(k,env): evaluate(v,env) for k,v in zip(node.keys,node.values) if k is not None}
        if isinstance(node, (ast.ListComp,ast.DictComp,ast.GeneratorExp)):
            scopes=[dict(env)]
            for generator in node.generators:
                children=[]
                for scope in scopes:
                    values=evaluate(generator.iter,scope)
                    if not isinstance(values,(list,tuple,dict)):return Unknown(expr)
                    for value in values:
                        child=dict(scope);assign(generator.target,value,child)
                        predicates=[evaluate(test,child) for test in generator.ifs]
                        if not all(concrete(p) for p in predicates):return Unknown(expr)
                        if all(predicates):children.append(child)
                scopes=children
            if isinstance(node,ast.DictComp):return {evaluate(node.key,s):evaluate(node.value,s) for s in scopes}
            return [evaluate(node.elt,s) for s in scopes]
        if isinstance(node,ast.Compare):
            left=evaluate(node.left,env);right=evaluate(node.comparators[0],env)
            if concrete(left) and concrete(right) and len(node.ops)==1:
                op=node.ops[0]
                if isinstance(op,ast.Eq):return left==right
                if isinstance(op,ast.NotEq):return left!=right
                if isinstance(op,ast.In):return left in right
                if isinstance(op,ast.NotIn):return left not in right
        if isinstance(node,ast.IfExp):
            condition=evaluate(node.test,env)
            if concrete(condition):return evaluate(node.body if condition else node.orelse,env)
        if isinstance(node, ast.Subscript): return evaluate(node.value,env)[evaluate(node.slice,env)]
        if isinstance(node, ast.UnaryOp):
            v=evaluate(node.operand,env)
            if concrete(v):
                if isinstance(node.op,ast.USub): return -v
                if isinstance(node.op,ast.Not): return not v
        if isinstance(node, ast.BinOp):
            a,b=evaluate(node.left,env),evaluate(node.right,env)
            if concrete(a) and concrete(b):
                if isinstance(node.op,ast.Add):return a+b
                if isinstance(node.op,ast.Mult):return a*b
                if isinstance(node.op,ast.Sub):return a-b
                if isinstance(node.op,ast.Div):return a/b
        if isinstance(node, ast.JoinedStr):
            parts=[]
            for x in node.values:
                if isinstance(x,ast.Constant):parts.append(x.value)
                else:
                    value=evaluate(x.value,env)
                    if not concrete(value):return Unknown(expr)
                    parts.append(format(value, evaluate(x.format_spec,env) or ''))
            return ''.join(parts)
        if isinstance(node,ast.Call):
            args=[evaluate(a,env) for a in node.args]
            if isinstance(node.func,ast.Name):
                name=node.func.id
                if name=='section_label':return section_label(*args)
                if name in ('list','tuple','sorted','enumerate','zip','range','len','str','int','float','min','max','round') and all(concrete(a) for a in args):
                    fn={'list':list,'tuple':tuple,'sorted':sorted,'enumerate':enumerate,'zip':zip,'range':range,'len':len,'str':str,'int':int,'float':float,'min':min,'max':max,'round':round}[name]
                    result=fn(*args)
                    return list(result) if name in ('enumerate','zip','range') else result
                # zip/enumerate can expand known containers with symbolic values.
                if name=='enumerate' and isinstance(args[0],(list,tuple)):return list(enumerate(args[0]))
                if name=='zip' and all(isinstance(a,(list,tuple)) for a in args):return list(zip(*args))
            elif isinstance(node.func,ast.Attribute):
                if node.func.attr=='columns' and args and concrete(args[0]):
                    count=args[0] if isinstance(args[0],int) else len(args[0])
                    return [Unknown('column '+str(i)) for i in range(count)]
                value=evaluate(node.func.value,env)
                if isinstance(value,dict) and node.func.attr in ('items','keys','values'):
                    return list(getattr(value,node.func.attr)())
                if isinstance(value,dict) and node.func.attr=='get' and args and concrete(args[0]):
                    return value.get(*args)
                if isinstance(value,str) and node.func.attr in ('title','upper','lower','replace','capitalize','endswith','startswith') and all(concrete(a) for a in args):
                    return getattr(value,node.func.attr)(*args)
    except (TypeError,KeyError,ValueError,IndexError,AttributeError): pass
    return Unknown(expr)


def assign(target,value,env):
    if isinstance(target,ast.Name):env[target.id]=value
    elif isinstance(target,(ast.Tuple,ast.List)) and isinstance(value,(tuple,list)):
        for k,v in zip(target.elts,value):assign(k,v,env)


_CONSTANTS = {}


def module_constants(module, seen=None):
    if module in _CONSTANTS:return dict(_CONSTANTS[module])
    seen=set() if seen is None else seen
    if module in seen:return {}
    seen.add(module);path=PROJECT/'src/defensive_intelligence'/f'{module}.py'
    if not path.is_file():return {}
    env={}
    for n in ast.parse(path.read_text(encoding='utf-8')).body:
        if isinstance(n,ast.ImportFrom) and n.level and n.module:
            imported=module_constants(n.module,seen)
            for name in n.names:
                if name.name in imported:env[name.asname or name.name]=imported[name.name]
        elif isinstance(n,ast.Assign):
            for target in n.targets:assign(target,evaluate(n.value,env),env)
    seen.remove(module)
    _CONSTANTS[module]=dict(env)
    return env


def navigation_rows():
    rows=[]
    for group,items in GROUPS.items():
        for ident,value,text in items:
            rows.append(dict(navigation_id=ident,parent_navigation_id=GROUP_PARENTS[group],
                original_label=text,visible_label=section_label(ident),internal_option=value,
                kind='placeholder' if ident=='NAV.4' else 'segmented navigation',group=group,
                verification_status='SOURCE_VERIFIED'))
    for ident,(parent,text) in SECTIONS.items():
        rows.append(dict(navigation_id=ident,parent_navigation_id=parent,original_label=text,
            visible_label=section_label(ident),internal_option=None,kind='functional section',
            group=None,verification_status='SOURCE_VERIFIED'))
    for ident,(parent,text,_) in SHARED.items():
        rows.append(dict(navigation_id=ident,parent_navigation_id=parent,original_label=text,
            visible_label=text,internal_option=None,kind='shared control location (documentation reference)',
            group=None,verification_status='SOURCE_VERIFIED'))
    return rows


def ancestry(ident,nav):
    chain=[]
    while ident:
        row=nav[ident];chain.insert(0,row);ident=row['parent_navigation_id']
    return chain


def effect(label,method):
    low=label.lower()
    blocked=any(s in low for s in ('download confirmed','prepare xy download','prepare body pose download',
        'download contextual','refresh online','analyze complete','analyze contextual','analyze body pose',
        'calculate defensive','detect breakdown','analyze defensive recovery','analyze selected readiness',
        'prepare local pose cache','confirm extended shared')) or low.startswith('download {kinds')
    if blocked:return ('NOT_VERIFIED','Do not activate during UX-003: acquisition, reconstruction or a new analytical run requires separate authorization.',
        'Existing authorized workflow would report progress/result or an explicit error; no execution claim is made here.')
    if method=='expander':return ('SOURCE_VERIFIED','Expand/collapse this section.','The existing contained controls/evidence become visible; selection stays compatible.')
    if method=='download_button':return ('SOURCE_VERIFIED','Activate only to save an already prepared local export.','Browser offers the named file; source and scientific identities stay unchanged.')
    if method=='plotly_chart':return ('SOURCE_VERIFIED','Use the chart controls; if on_select is configured, select an original observation/region as documented.','View/cursor/region changes according to the existing callback; missing observations stay missing.')
    if method=='dataframe':return ('SOURCE_VERIFIED','Inspect the table; use its built-in search/column/fullscreen/CSV toolbar where available.','Only table presentation or a local export changes; scientific records remain unchanged.')
    if method in PRESENTATIONS:return ('SOURCE_VERIFIED','Inspect this component and expand its native tree/menu/fullscreen controls where available.','Only the presentation changes. Native controls depend on the installed Streamlit renderer; no analysis is submitted.')
    if method in ('button','form_submit_button'):
        if 'export' in low:return ('SOURCE_VERIFIED','Click '+label+' after its prerequisites.','A prepared export receipt and download controls appear, or an explicit unavailable/error message.')
        if any(s in low for s in ('play','pause','frame','step','record','moment','start','end')):return ('SOURCE_VERIFIED','Click '+label+' after opening the compatible bounded selection.','The original-frame cursor/play state changes according to the named action; bounds and XY/Pose domains stay explicit.')
        if any(s in low for s in ('open','back','return','review')):return ('SOURCE_VERIFIED','Click '+label+'.','The named existing view/input/evidence opens, or an explicit incompatibility/unavailable message; no implicit analysis.')
        if 'load' in low or 'list' in low:return ('SOURCE_VERIFIED','Click '+label+' and inspect the returned identities/status.','Existing compatible items/results appear; incompatible or missing evidence is explicit.')
        if 'release' in low or 'clear' in low:return ('SOURCE_VERIFIED','Click '+label+' only when intentionally releasing that selection/session reference.','The named reference/selection is cleared; original files and historical analyses remain on disk.')
        return ('SOURCE_VERIFIED','Click '+label+'; submit form inputs together where applicable.','The named existing action is applied, or a visible validation message explains invalid input.')
    if method=='segmented_control':return ('SOURCE_VERIFIED','Choose one displayed navigation option.','Only the chosen existing perspective/panel renders; the raw selected value is unchanged by its prefix.')
    return ('SOURCE_VERIFIED','Set '+label+' within its documented options/range. Submit its form if applicable.',
        'The visible selection/value updates. Analysis settings apply only after the existing explicit analysis action; display controls update the current view.')


def build():
    _CONSTANTS.clear()
    navigation=navigation_rows(); nav={r['navigation_id']:r for r in navigation};controls=[]
    by_original={text:ident for ident,(_,text) in SECTIONS.items()}
    for module,default_section in VIEW.items():
        path=PROJECT/'src/defensive_intelligence'/f'{module}.py'
        source=path.read_text(encoding='utf-8');tree=ast.parse(source);global_env=module_constants(module)
        wrapped='persistent_streamlit as st' in source
        def emit(n,env,ctx,func,section,sidebar,form):
            method=n.func.attr
            if not n.args:return
            if module=='acquisition_ui' and func=='render_download':
                for kind,title in env['KINDS'].items():
                    if isinstance(n.args[0],ast.Subscript) and kind not in env['PREPARE']:
                        continue
                    label=env['DOWNLOAD'].get(kind, 'Download '+title)
                    emit_concrete(n,dict(env,kind=kind,label=label),[title,*ctx],func,section,sidebar,form)
                return
            label=evaluate(n.args[0],env);label_text=display(label)
            if method in PRESENTATIONS:
                label=next((evaluate(k.value,env) for k in n.keywords if k.arg=='alt'),Unknown('unlabelled '+method+' in '+func))
                label_text=display(label)
            keywords={k.arg:k.value for k in n.keywords if k.arg}
            kw=lambda key,default=None:evaluate(keywords[key],env) if key in keywords else default
            if method=='segmented_control' and module=='app_ui':
                for group in ('main_view','quality_view','explorer_view','defensive_view'):
                    new_env=dict(env,label={'main_view':'Workspace','quality_view':'Quality view','explorer_view':'Explorer view','defensive_view':'Defensive view'}[group],
                        options=[v for _,v,_ in GROUPS[group]],key=group)
                    emit_concrete(n,new_env,ctx,func,'SH.NAV',sidebar,form)
                return
            emit_concrete(n,env,ctx,func,section,sidebar,form)

        def emit_concrete(n,env,ctx,func,section,sidebar,form):
            method=n.func.attr;keywords={k.arg:k.value for k in n.keywords if k.arg}
            kw=lambda key,default=None:evaluate(keywords[key],env) if key in keywords else default
            label=evaluate(n.args[0],env);label_text=display(label)
            if method in PRESENTATIONS:
                label=kw('alt',Unknown('Unlabelled '+method+' in '+func));label_text=display(label)
            if method=='expander':
                if isinstance(n.args[0],ast.Call) and isinstance(n.args[0].func,ast.Name) and n.args[0].func.id=='section_label':section=evaluate(n.args[0].args[0],env)
                elif concrete(label) and label in by_original:section=by_original[label]
            if module=='app_ui' and label_text in ('Resource profile','Episode catalog pin','Release session memory'):section='SB.3';sidebar=True
            if module=='app_ui' and label_text=='Refresh online catalog':section='SB.1';sidebar=True
            if module=='quality_ui':
                if label_text=='Dataset to inspect':section='SH.DATA'
                elif any("view == 'Data Explorer'" in c for c in ctx) and not section.startswith('F1.E.'):section='F1.E'
                elif func=='render_asset' and section=='SH.DATA':section='F1.1'
            group=env.get('key') if module=='app_ui' and method=='segmented_control' else label_text
            options=evaluate(n.args[1],env) if len(n.args)>1 and method in ('selectbox','multiselect','radio','pills','segmented_control') else kw('options')
            if method=='segmented_control' and group in GROUPS:
                options=[dict(value=value,label=section_label(ident),navigation_id=ident) for ident,value,_ in GROUPS[group]]
            dynamic=options is not None and not concrete(options)
            options_expr=ast.unparse(n.args[1]) if len(n.args)>1 and method in ('selectbox','multiselect','radio','pills','segmented_control') else ast.unparse(keywords['options']) if 'options' in keywords else ''
            kind='Static options' if options is not None and not dynamic else 'No option list'
            if dynamic:
                kind=('Scientific-configuration-dependent options' if any(x in options_expr for x in ('result','threshold','metric','configuration','reference','INDICATOR')) else
                    'Episode-dependent options' if any(x in options_expr for x in ('candidate','moment','phase','episode','filtered','rows')) else
                    'Match-dependent options' if any(x in options_expr for x in ('team','player','labels','matches','period','available_types')) else 'Data-dependent options')
            minimum=kw('min_value',evaluate(n.args[1],env) if len(n.args)>1 and method in ('number_input','slider') else None)
            maximum=kw('max_value',evaluate(n.args[2],env) if len(n.args)>2 and method in ('number_input','slider') else None)
            value=kw('default',kw('value',evaluate(n.args[3],env) if len(n.args)>3 and method in ('number_input','slider') else None))
            if value is None:
                if method=='selectbox':
                    index=kw('index',evaluate(n.args[2],env) if len(n.args)>2 else 0)
                    value=options[index] if isinstance(options,(list,tuple)) and isinstance(index,int) and 0<=index<len(options) else index if index is None else Unknown('index='+display(index)+'; see options')
                elif method in ('checkbox','toggle','button','form_submit_button'):value=False
                elif method=='multiselect':value=[]
                elif method=='text_input':value=evaluate(n.args[1],env) if len(n.args)>1 else ''
                elif method=='expander':value=kw('expanded',False)
                elif method=='number_input':value=minimum if minimum is not None else '0 unless initialized through its existing session-state key'
                elif method=='slider':value=minimum
            key=kw('key');key_text=display(key) if key is not None else 'Implicit Streamlit-generated ID (no explicit key)'
            if wrapped and method in ('selectbox','multiselect','slider','number_input','checkbox','text_input'):
                key_text='_view_<24 SHA256 chars>; original key argument: '+display(key)+'; see ui_state.PersistentStreamlit'
            status,action,expected=effect(label_text,method)
            gate_note=''
            if module in ('tracking_ui','contextual_ui') and any('previous' in c for c in ctx):
                status='NOT_VERIFIED'
                gate_note='Result control requires a session quality analysis. UX-003 did not rerun that analysis; source inspection only.'
            if method=='button' and ('Download ' in label_text or 'download ' in label_text):status='NOT_VERIFIED';action='Do not activate: sporting-data acquisition is outside UX-003.'
            if label_text in ('Inspect selected file','Run quality inspection'):
                action='For UX-003 use phases preview only; do not run a full-file or new quality analysis.'
                if label_text=='Run quality inspection':status='NOT_VERIFIED'
            chain=ancestry(section,nav)
            default_view=VIEW[module]
            prerequisites=PREREQUISITES.get(section,PREREQUISITES.get(default_view,'Existing section prerequisites apply.'))
            applies=SHARED.get(section,(None,None,[]))[2] or SHARED_APPLIES.get(section,[default_view])
            if module=='acquisition_ui':
                status='SOURCE_VERIFIED'
                gate_note='UX-005 uses simulated transfers only. See tests/test_acquisition.py and results-UX-005.md.'
                if func=='render_download':
                    applies={'tracking':['F1.2'], 'pose':['F1.4'], 'events':['F1.E','F1.3']}.get(env['kind'],['F1.E'])
                    action='Review the source and storage requirements.'
                    expected='Preparation reads metadata only. Download opens Confirm download. A blocked action explains the prerequisite.'
                else:
                    action='Review the selected match, file, revision and destination. Choose '+label_text+'.'
                    expected=('Dismiss without authorization or transfer.' if label_text=='Cancel' else
                              'Start one transfer after rechecking the source and prerequisites. Show the outcome.')
            if func=='explorer_toolbar':applies=['F2.1','F2.2','F3.1','F3.2']
            full=' > '.join(r['visible_label'] for r in chain)
            if sidebar:full='Sidebar > '+full
            ident_source=f'{module}:{func}:{n.lineno}:{method}:{label_text}:{key_text}:{ast.unparse(n)}'
            cid='C-'+hashlib.sha256(ident_source.encode()).hexdigest()[:12]
            row=dict(navigation_id=section,parent_navigation_id=nav[section]['parent_navigation_id'],
                main_tab_label=chain[0]['visible_label'] if chain[0]['navigation_id'] in ('F1','F2','F3','NAV.4') else 'Shared; see applies_to',
                sub_tab_label=chain[1]['visible_label'] if len(chain)>1 else '',
                third_level_or_section_label=chain[2]['visible_label'] if len(chain)>2 else nav[section]['visible_label'],
                sidebar_section=nav[section]['visible_label'] if sidebar else 'Select match and shell navigation move into Sidebar only in Tactical Workbench' if module in ('app_ui','match_ui') else '',
                full_navigation_path=full,applies_to=applies,control_id=cid,visible_control_label=label_text,
                applicable_navigation_paths=[' > '.join(item['visible_label'] for item in ancestry(ref,nav)) for ref in applies],
                label_kind='Exact' if concrete(label) else 'Data-dependent label template; evaluate from documented source',
                control_type=method,widget_key=key_text,declared_widget_key=ast.unparse(keywords['key']) if 'key' in keywords else None,
                options_kind=kind,available_options=options if concrete(options) else display(options),options_source=options_expr,
                display_rule=ast.unparse(keywords['format_func']) if 'format_func' in keywords else 'Original values displayed directly',
                allowed_input_range=dict(minimum=display(minimum),maximum=display(maximum),step=display(kw('step','Streamlit default'))),
                default_value=display(value),default_rule='Existing saved session value takes precedence where configured; '+ast.unparse(keywords['index']) if 'index' in keywords else 'Existing value/default/session initialization in the source; no UX-003 default change',
                prerequisites=prerequisites,conditional_visibility=' AND '.join(ctx) or 'Visible when the parent function/section prerequisites hold',
                enabled_disabled_conditions='Disabled when '+ast.unparse(keywords['disabled']) if 'disabled' in keywords else 'Enabled whenever rendered; parent/form prerequisites apply',
                form=form,user_action=action,observable_expected_result=expected,
                observable_unexpected_result='Exception, duplicate selector, changed match/pin/episode without its explicit action, wrong original frame domain, hidden required controls, or a new automatic download/analysis.',
                validation_evidence=['tests/test_app.py','tests/test_navigation_labels.py'] if module in ('app_ui','match_ui','quality_ui') else ['tests/test_navigation_labels.py','Historical module report/tests; source reference below'],
                implementation_source_reference=path.relative_to(PROJECT).as_posix()+':'+str(n.lineno),
                source_function=func,source_call=ast.get_source_segment(source,n),
                verification_status=status,verification_note=gate_note or 'Source inspected. UI observation and execution must be recorded separately; no visual claim from AST or agent API.',
                ui_observed=False,ui_exercised=False)
            if label_text in ('Select breakdown candidate', 'Breakdown candidates', 'Displayed recovery candidate',
                              'Episode candidate context', 'Fingerprint candidate', 'Displayed candidate'):
                row['display_rule'] += ' — Period · start–first evaluated end · candidate ID. Unknown bounds stay unavailable. See UX-004 validation delta.'
            controls.append(row)

        def calls(expr,env,ctx,func,section,sidebar,form):
            if isinstance(expr,ast.IfExp):
                calls(expr.test,env,ctx,func,section,sidebar,form)
                calls(expr.body,env,ctx+[ast.unparse(expr.test)],func,section,sidebar,form)
                calls(expr.orelse,env,ctx+['NOT ('+ast.unparse(expr.test)+')'],func,section,sidebar,form)
                return
            if isinstance(expr,(ast.ListComp,ast.DictComp,ast.GeneratorExp)):
                scopes=[dict(env)]
                for generator in expr.generators:
                    children=[]
                    for scope in scopes:
                        values=evaluate(generator.iter,scope)
                        if isinstance(values,(list,tuple,dict)) and len(values)<=150:
                            for value in values:
                                child=dict(scope);assign(generator.target,value,child);children.append(child)
                        else:children.append(scope)
                    scopes=children
                for scope in scopes:
                    for part in ([expr.key,expr.value] if isinstance(expr,ast.DictComp) else [expr.elt]):
                        calls(part,scope,ctx,func,section,sidebar,form)
                return
            if isinstance(expr,ast.Call) and isinstance(expr.func,ast.Attribute) and expr.func.attr in WIDGETS:
                emit(expr,env,ctx,func,section,sidebar,form)
            for child in ast.iter_child_nodes(expr):
                if not isinstance(child,ast.Lambda):calls(child,env,ctx,func,section,sidebar,form)

        def walk(nodes,env,ctx,func,section,sidebar=False,form=''):
            for n in nodes:
                if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef)):
                    walk(n.body,dict(global_env),[],n.name,FUNCTION_SECTIONS.get((module,n.name),default_section));continue
                if isinstance(n,ast.If):
                    calls(n.test,env,ctx,func,section,sidebar,form)
                    condition=ast.unparse(n.test);child_section=section
                    if isinstance(n.test,ast.Compare) and isinstance(n.test.left,ast.Name) and len(n.test.comparators)==1 and isinstance(n.test.comparators[0],ast.Constant):
                        value=n.test.comparators[0].value
                        candidate_groups={'panel':['Shape panel','Breakdown panel','Recovery panel','Readiness view'],
                            'view':['Episode intelligence view','Fingerprint view'], 'kind':['Analytics view']}.get(n.test.left.id,[])
                        for group in candidate_groups:
                            for ident,internal,_ in GROUPS[group]:
                                if internal==value and ident.startswith(default_section+'.'):child_section=ident
                    walk(n.body,dict(env),ctx+[condition],func,child_section,sidebar,form)
                    walk(n.orelse,dict(env),ctx+['NOT ('+condition+')'],func,section,sidebar,form)
                    if not n.orelse and any(isinstance(child,(ast.Return,ast.Raise)) for child in n.body):
                        ctx=ctx+['NOT ('+condition+')']
                    continue
                if isinstance(n,ast.For):
                    values=evaluate(n.iter,env)
                    if module=='intelligence_ui' and func=='render_quality' and ast.unparse(n.target)=='(engine, ref)':
                        values=[(engine,Unknown('evidence for '+engine)) for engine in global_env['ENGINES']]
                    if isinstance(values,(list,tuple,dict)) and len(values)<=150:
                        for value in values:
                            branch=dict(env);assign(n.target,value,branch);walk(n.body,branch,ctx,func,section,sidebar,form)
                    else:walk(n.body,dict(env),ctx+['For each '+ast.unparse(n.target)+' from '+ast.unparse(n.iter)],func,section,sidebar,form)
                    continue
                if isinstance(n,ast.With):
                    child_section=section;side=sidebar;current_form=form
                    for item in n.items:
                        expr=item.context_expr;string=ast.unparse(expr)
                        if 'st.sidebar' in string:side=True
                        if isinstance(expr,ast.Call) and isinstance(expr.func,ast.Attribute):
                            if expr.func.attr=='expander':
                                emit(expr,env,ctx,func,section,side,form)
                                label=evaluate(expr.args[0],env)
                                if isinstance(expr.args[0],ast.Call) and isinstance(expr.args[0].func,ast.Name) and expr.args[0].func.id=='section_label':child_section=evaluate(expr.args[0].args[0],env)
                                elif concrete(label) and label in by_original:child_section=by_original[label]
                            if expr.func.attr=='form':current_form=ast.unparse(expr.args[0])
                    walk(n.body,env,ctx,func,child_section,side,current_form);continue
                if isinstance(n,ast.Try):
                    walk(n.body,dict(env),ctx,func,section,sidebar,form)
                    for h in n.handlers:walk(h.body,dict(env),ctx+['Exception handler '+ast.unparse(h.type)],func,section,sidebar,form)
                    walk(n.finalbody,dict(env),ctx,func,section,sidebar,form);continue
                calls(n,env,ctx,func,section,sidebar,form)
                if isinstance(n,ast.Assign):
                    for target in n.targets:assign(target,evaluate(n.value,env),env)

        walk(tree.body,global_env,[],'module',default_section)
    # The same source call can be traversed for static loop contexts not affecting
    # its identity. Keep a single authoritative row and retain applicable sources.
    unique={}
    for row in controls:
        if row['control_id'] not in unique:unique[row['control_id']]=row
    controls=list(unique.values())
    references={row['navigation_id']:[] for row in navigation}
    for module in VIEW:
        path=PROJECT/'src/defensive_intelligence'/f'{module}.py'
        for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Name) and node.func.id=='section_label' and node.args and isinstance(node.args[0],ast.Constant):
                references[node.args[0].value].append(path.relative_to(PROJECT).as_posix()+':'+str(node.lineno))
    for row in controls:
        references[row['navigation_id']].append(row['implementation_source_reference'])
        if row['control_type']=='segmented_control' and isinstance(row['available_options'],list):
            for option in row['available_options']:
                if isinstance(option,dict) and 'navigation_id' in option:references[option['navigation_id']].append(row['implementation_source_reference'])
    for row in navigation:
        ident=row['navigation_id']
        row['full_navigation_path']=' > '.join(item['visible_label'] for item in ancestry(ident,nav))
        row['implementation_source_references']=sorted(set(references[ident]))
        row['prefix_location']='Documentation only: identity-sensitive widget label retained' if ident in DOCUMENT_ONLY else 'Existing navigation option / functional section'
        if ident in {'F1.2.2','F1.3.1','F1.3.2','F1.3.3','F1.3.4'}:
            row['verification_status']='NOT_VERIFIED'
    inventory=dict(schema_version='1.0',increment='UX-005',baseline='81f0d54',encoding='UTF-8',
        scope='Implemented application only; Scientific Evaluation is a placeholder',
        navigation=navigation,controls=controls)
    for logical in ('docs/evidence/ux-003/ui-observations.json', 'docs/evidence/fix-001/ui-observations.json',
                    'docs/evidence/ux-004/ui-observations.json'):
        evidence_path=PROJECT/logical
        if not evidence_path.is_file():continue
        evidence=json.loads(evidence_path.read_text(encoding='utf-8'))
        for observation in evidence['observations']:
            view=observation['view'];labels=observation['labels']
            for row in navigation:
                if row['visible_label'] in labels and row['verification_status']!='NOT_VERIFIED':row['verification_status']='SOURCE_AND_UI_VERIFIED'
            for row in controls:
                applies=(row['navigation_id'].startswith(view) or view in row['applies_to'] or row['source_function']=='navigation' or row['navigation_id'].startswith(('SB.','SH.')))
                if applies and row['visible_control_label'] in labels:
                    row['ui_observed']=True
                    row['ui_exercised']=row['ui_exercised'] or row['visible_control_label'] in observation.get('exercised',[])
                    row['validation_evidence']=list(dict.fromkeys(row['validation_evidence']+[logical]))
                    row['verification_note']='Observed in the running browser; exercised='+str(row['ui_exercised'])+'. Representative screenshots are listed in the observation record. Scope-blocked actions were not executed.'
                    if row['verification_status']!='NOT_VERIFIED':row['verification_status']='SOURCE_AND_UI_VERIFIED'
    # JSON's array representation is authoritative for tuple-valued source options.
    return json.loads(json.dumps(inventory,ensure_ascii=False))


def export(inventory):
    folder=PROJECT/'docs';folder.mkdir(exist_ok=True)
    (folder/'ui-navigation-inventory.json').write_text(json.dumps(inventory,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    buf=io.StringIO(newline='');writer=csv.DictWriter(buf,fieldnames=list(inventory['controls'][0]))
    writer.writeheader()
    for row in inventory['controls']:
        writer.writerow({k:json.dumps(v,ensure_ascii=False) if isinstance(v,(list,dict)) else v for k,v in row.items()})
    (folder/'ui-navigation-inventory.csv').write_text(buf.getvalue(),encoding='utf-8',newline='')
    export_markdown(inventory,folder)


def export_markdown(inventory, folder):
    """Human-readable companion; the same records own all three exports."""
    def cell(value):
        text=json.dumps(value,ensure_ascii=False) if isinstance(value,(list,dict)) else str(value or '—')
        return text.replace('|','\\|').replace('\n','<br>')
    lines=['# UX-005 — Implemented UI navigation and controls','',
        'Based on `81f0d54`. See [interactive acquisition](data-integrity.md#interactive-downloads) and [UX-005 results](../results-UX-005.md).',
        'See the [V03 validation delta](ux-004-validation-delta.csv) and [UX-004 results](../results-UX-004.md) '
        'for current candidate labels, player availability, listing decisions, sharing and SCI-008. '
        'Earlier observations retain their original scope.',
        'This inventory describes actual Streamlit controls, not the development roadmap. '
        'See [manual validation](ui-manual-validation-reference.md), [automation reference](ui-automation-reference.md) '
        'and [results](../results-UX-003.md).','',
        '## Reading the inventory','',
        'The application uses segmented controls, exposed by the browser as radio groups; it has no native navigation tabs. '
        'Select `Workspace`, then `Quality view`, `Explorer view` or `Defensive view`, then the relevant panel. '
        'Main navigation and the sole `Select match` move into the sidebar in Tactical Workbench; they are not duplicated.', '',
        '`F1.C` and `F1.E` locate the older catalog/explorer inside the current F1 workspace without assigning fictitious scientific phases. '
        '`NAV.4` identifies the existing Scientific Evaluation placeholder; no F4 execution is implemented. '
        '`SB.1` Data settings, `SB.2` Selected match, `SB.3` Resource settings and the Workbench-only `SB.4` reflect actual containers. '
        'The catalog pin is an existing control inside SB.3, not a separate section.', '',
        'FIX-001 includes the user-requested F3 display cleanup: `F3 · Defensive Intelligence` '
        'and `F3.1 · Defensive Shape` (likewise the other five F3 subviews). Original option values remain unchanged. '
        'Other labels retain the UX-003 presentation. The Readiness historical handoff and newly observed controls '
        'are documented in [results-FIX-001](../results-FIX-001.md); the UX-003 evidence is preserved.', '',
        'Seven references remain documentation-only because their existing labels identify a toggle or rerun-aware, '
        'implicitly keyed expander: '+', '.join('`'+i+'`' for i in sorted(DOCUMENT_ONLY))+'. '
        'Changing those labels would change existing widget identity; no replacement container or selector was introduced. '
        'Other expanders are presentation sections, not keyed session-state selectors.', '',
        'Each CSV row represents one application widget/component, including a statically expanded loop instance. '
        'A dynamic file, row or JSON tree is a documented template, never a fabricated list of data. '
        'Native table/chart/tree subcontrols are owned by their component row: their varying accessible names and actions '
        'are specified in the automation reference. Framework chrome (Deploy/main menu/scrollbars) is not application navigation.', '',
        '`SOURCE_VERIFIED` means source inspected, not visually verified. `SOURCE_AND_UI_VERIFIED` additionally requires '
        'a browser observation; `ui_exercised` separately identifies an action. `NOT_VERIFIED` means acquisition, new analysis '
        'or a blocked prerequisite prevented execution. A visible blocked button may have `ui_observed=true` while its action stays NOT_VERIFIED. '
        'Agent API checks are functional server evidence only. No UI_VERIFIED-only entry is needed because every control has source evidence.', '',
        'Shared controls have one authoritative row and `applies_to` lists the views. `SH.*` are documentation locations, '
        'except the existing custom XY expander whose visible prefix is SH.XY. Options/ranges derived from original data '
        'retain their source expression and display rule. Session values can override initial defaults.', '',
        '## Before / after hierarchy','',
        '| ID | Parent | Before (exact label) | After (exact label) | Kind | Verification |',
        '|---|---|---|---|---|---|']
    for row in inventory['navigation']:
        lines.append('| '+' | '.join(cell(row[k]) for k in ('navigation_id','parent_navigation_id','original_label','visible_label','kind','verification_status'))+' |')
    lines+=['','## Complete control reference','',f'{len(inventory["controls"])} source widget/component records. '
        'Search by the visible label, navigation ID, control ID or source function. JSON and CSV retain the same fields.', '']
    labels={r['navigation_id']:r['visible_label'] for r in inventory['navigation']}
    for section in labels:
        rows=[r for r in inventory['controls'] if r['navigation_id']==section]
        if not rows:continue
        lines+=['### '+section+' — '+labels[section],'']
        for row in rows:
            lines+=['#### '+row['control_id']+' — '+row['visible_control_label'],'',
                '| Field | Implemented value |','|---|---|']
            for field,value in row.items():
                if field in ('control_id','source_call'):continue
                lines.append('| '+field.replace('_',' ')+' | '+cell(value)+' |')
            lines+=['','<details><summary>Exact source call</summary>','','```python',row['source_call'],'```','','</details>','']
    (folder/'ui-navigation-inventory.md').write_text('\n'.join(lines).rstrip()+'\n',encoding='utf-8')


if __name__=='__main__':
    inventory=build();export(inventory)
    print(json.dumps(dict(navigation=len(inventory['navigation']),controls=len(inventory['controls']))))
