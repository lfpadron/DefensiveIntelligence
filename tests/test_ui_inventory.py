"""UX-003 inventories and the label-only delta are checked without local data."""
import ast
import csv
import hashlib
import json
from pathlib import Path
import sys

from ui_ast import dump_ui_ast

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT / 'scripts'))
from build_ui_inventory import PROJECT as INVENTORY_PROJECT, VIEW, WIDGETS, build, module_constants
from defensive_intelligence.navigation_labels import GROUPS, SECTIONS


class PresentationOnly(ast.NodeTransformer):
    """Erase only the authorized display delta, retaining every behavioral AST node."""
    def __init__(self, module):
        self.constants = module_constants(module)

    def visit_ImportFrom(self, node):
        return None if node.module == 'navigation_labels' else node

    def visit_Call(self, node: ast.Call):
        self.generic_visit(node)
        if isinstance(node.func, ast.Name) and node.func.id == 'section_label':
            ident = ast.literal_eval(node.args[0])
            label = ast.literal_eval(node.args[1]) if len(node.args) > 1 else (
                SECTIONS[ident][1] if ident in SECTIONS else
                next(text for rows in GROUPS.values() for ref, _, text in rows if ref == ident))
            return ast.Constant(label)
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'segmented_control':
            # Only formatting is excluded. Options, defaults, callbacks, keys,
            # persist_state, scope and ordering remain part of the fingerprint.
            node.keywords = [k for k in node.keywords if k.arg != 'format_func']
        if isinstance(node.func, ast.Attribute) and node.func.attr == 'subheader':
            if node.args and isinstance(node.args[0], ast.Name) and node.args[0].id == 'VIEW':
                node.args[0] = ast.Constant(self.constants['VIEW'])
        return node

    def visit_BinOp(self, node: ast.BinOp):
        self.generic_visit(node)
        if isinstance(node.op, ast.Add) and isinstance(node.left, ast.Constant) and isinstance(node.right, ast.Constant):
            if isinstance(node.left.value, str) and isinstance(node.right.value, str):
                return ast.Constant(node.left.value + node.right.value)
        return node


def behavioral_digest(source, module):
    normalized = PresentationOnly(module).visit(ast.parse(source))
    return hashlib.sha256(dump_ui_ast(normalized).encode()).hexdigest()


def test_every_existing_behavioral_node_matches_accepted_baseline():
    fixture = json.loads((PROJECT/'tests/fixtures/ux003-ui-baseline.json').read_text(encoding='utf-8'))
    assert fixture['commit'] == 'b360eb7ec316f11b7cd9cc0ad6ae9eab51c78dba'
    delta = json.loads((PROJECT/'tests/fixtures/fix001-ui-delta.json').read_text(encoding='utf-8'))
    assert set(delta) == {'readiness_ui'}
    guided = json.loads((PROJECT/'tests/fixtures/ux004-ui-delta.json').read_text(encoding='utf-8'))
    assert set(guided) == {'app_ui', 'breakdown_ui', 'recovery_ui', 'intelligence_ui',
                           'workbench_ui', 'pose_ui', 'tactical_ui', 'pose_explorer_ui'}
    delta.update(guided)
    acquisition = json.loads((PROJECT/'tests/fixtures/ux005-ui-delta.json').read_text(encoding='utf-8'))
    assert set(acquisition) == {'app_ui', 'quality_ui', 'tracking_ui', 'contextual_ui', 'pose_ui', 'acquisition_ui'}
    assert acquisition['acquisition_ui']['before'] is None
    fixture['behavioral_sha256']['acquisition_ui'] = None
    for module, expected in fixture['behavioral_sha256'].items():
        if module in delta:
            assert delta[module]['before'] == expected
            expected = delta[module]['after']
        if module in acquisition:
            assert acquisition[module]['before'] == expected
            expected = acquisition[module]['after']
        source = (PROJECT/'src/defensive_intelligence'/f'{module}.py').read_text(encoding='utf-8')
        assert behavioral_digest(source, module) == expected, module


def test_inventory_regeneration_matches_versioned_utf8_exports():
    current = build()
    assert current == json.loads((PROJECT/'docs/ui-navigation-inventory.json').read_text(encoding='utf-8'))
    with (PROJECT/'docs/ui-navigation-inventory.csv').open(encoding='utf-8', newline='') as stream:
        rows = list(csv.DictReader(stream))
    assert len(rows) == len(current['controls'])
    for exported, original in zip(rows, current['controls']):
        assert exported == {k: json.dumps(v, ensure_ascii=False) if isinstance(v, (list, dict)) else '' if v is None else str(v) for k, v in original.items()}


def test_inventory_identifiers_paths_and_required_fields():
    data = build()
    nav = {r['navigation_id']: r for r in data['navigation']}
    assert len(nav) == len(data['navigation'])
    controls = data['controls']
    assert len({r['control_id'] for r in controls}) == len(controls)
    assert all(r['parent_navigation_id'] is None or r['parent_navigation_id'] in nav for r in nav.values())
    for row in controls:
        assert row['navigation_id'] in nav
        for field in ('full_navigation_path','control_type','widget_key','prerequisites','conditional_visibility',
                      'enabled_disabled_conditions','user_action','observable_expected_result',
                      'observable_unexpected_result','implementation_source_reference','verification_status'):
            assert row[field], (row['control_id'], field)
        assert row['verification_status'] in {'SOURCE_VERIFIED','UI_VERIFIED','SOURCE_AND_UI_VERIFIED','NOT_VERIFIED'}
        if row['verification_status'] == 'SOURCE_AND_UI_VERIFIED': assert row['ui_observed']


def test_inventory_covers_every_source_control_call_and_expands_static_loops():
    data = build()
    locations = {r['implementation_source_reference'] for r in data['controls']}
    for module in VIEW:
        path = INVENTORY_PROJECT/'src/defensive_intelligence'/f'{module}.py'
        for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
            if isinstance(node,ast.Call) and isinstance(node.func,ast.Attribute) and node.func.attr in WIDGETS and node.args:
                assert path.relative_to(PROJECT).as_posix()+':'+str(node.lineno) in locations
    labels = [r['visible_control_label'] for r in data['controls']]
    for prefix in ('Shape','Breakdown','Recovery','Readiness'):
        assert prefix+' Workbench result' in labels
        assert prefix+' executed result' in labels
    assert labels.count('Select match') == 1
    assert labels.count('Episode catalog pin') == 1
    assert labels.count('Resource profile') == 1


def test_blocked_actions_are_not_claimed_as_executed():
    for row in build()['controls']:
        if row['verification_status'] == 'NOT_VERIFIED':
            assert not row['ui_exercised'], row['control_id']


def test_inventory_navigation_option_order_and_identity():
    data = build()
    segmented = [r for r in data['controls'] if r['control_type'] == 'segmented_control']
    navigators = [r for r in segmented if isinstance(r['available_options'][0],dict)]
    configurations = [r for r in segmented if r not in navigators]
    assert [(r['visible_control_label'],r['available_options']) for r in configurations] == [('Prior orientation domain',['axial','directional'])]
    assert len(navigators) == len(GROUPS)
    for control in navigators:
        group = next(group for group, rows in GROUPS.items() if [i for i,_,_ in rows] == [o['navigation_id'] for o in control['available_options']])
        assert [o['value'] for o in control['available_options']] == [v for _,v,_ in GROUPS[group]]
