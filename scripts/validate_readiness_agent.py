"""Real local Streamlit interactions, including previously pending Pose handoffs."""
import argparse
import json
from pathlib import Path
import time
import urllib.request
from validate_pose_agent import nodes


def main():
    p = argparse.ArgumentParser(); p.add_argument('url'); p.add_argument('match_id'); p.add_argument('parent_identity'); p.add_argument('output', type=Path)
    args = p.parse_args(); args.output.mkdir(parents=True, exist_ok=True)
    protocol = json.load(urllib.request.urlopen(args.url+'/_stcore/agent/openapi.json'))
    assert protocol['info']['x-streamlit-agent-api'] == 'available'
    (args.output/'openapi.json').write_text(json.dumps(protocol), encoding='utf-8')
    snapshot = {}; steps = []
    def request(label, **fields):
        nonlocal snapshot
        if snapshot: fields['session_id'] = snapshot['session_id']
        t = time.perf_counter()
        req = urllib.request.Request(args.url+'/_stcore/agent/interact', data=json.dumps(fields).encode(), headers={'Content-Type': 'application/json'})
        snapshot = json.load(urllib.request.urlopen(req, timeout=60))
        errors = [n for n in nodes(snapshot.get('tree', {})) if n['type'] in ('exception', 'error')]
        (args.output/'last-snapshot.json').write_text(json.dumps(snapshot), encoding='utf-8')
        assert snapshot.get('status') == 'ready' and not errors, (label, errors)
        steps.append(dict(action=label, seconds=time.perf_counter()-t))
        log = args.output.parent/'streamlit-final.stderr.log'
        if not log.is_file(): log = args.output.parent/'streamlit.stderr.log'
        if log.is_file(): assert 'Traceback' not in log.read_text(encoding='utf-8'), label
        print(label, flush=True)
    def action(label): return next(a for a in snapshot['actions'] if a.get('label') == label)
    def element(label): return next(n for n in nodes(snapshot['tree']) if n.get('props', {}).get('label') == label)
    def options(label): return element(label)['props']['options']
    def change(label, value): request(label, widget_state={action(label)['key']: value})
    def click(label): request(label, trigger={'key': action(label)['key']})
    def has(text): return any(text in str(n.get('props', {}).get('body')) for n in nodes(snapshot['tree']))
    request('initial')
    change('Select match', next(v for v in options('Select match') if '['+args.match_id+']' in v))
    change('Workspace', 'Match Replay, Body Pose & Tactical Explorer')
    change('Explorer view', 'Tactical Episode Explorer — F2.3'); click('Open catalog for Defensive Shape')
    phase = next(v for v in options('Select episode') if v.startswith('Phase 4 ·'))
    change('Select episode', phase); change('Seconds before', '2'); change('Seconds after', '3')
    click('Open Defensive Breakdown'); click('Open local XY inputs')
    click('List saved analyses')
    change('Saved analysis identity', next(v for v in options('Saved analysis identity') if args.parent_identity[:10] in v))
    click('Load saved analysis'); assert has('2 candidates')
    click('Open Defensive Recovery')
    request('Analyze both historical recovery candidates', widget_state={action('Breakdown candidates')['key']: options('Breakdown candidates')}, trigger={'key': action('Analyze defensive recovery')['key']})
    click('Open Defensive Readiness'); click('Open existing local readiness inputs')
    anchor = next(v for v in options('Temporal anchor') if 'breakdown_representative_peak' in v)
    change('Temporal anchor', anchor)
    verified = json.loads((args.output.parent/'full-validation.json').read_text(encoding='utf-8'))
    observed_ids = [p['player_id'] for p in verified['cases']['A_phase4_defending_team']['players'] if p['evaluable_orientation'] > 0][:3]
    selected_options = [v for v in options('Analyzed players (one, several or full metadata team)') if any(v.endswith(' · '+str(pid)) for pid in observed_ids)]
    assert len(selected_options) == 3
    request('Analyze three observed defenders', widget_state={action('Analyzed players (one, several or full metadata team)')['key']: selected_options}, trigger={'key': action('Analyze selected readiness window')['key']})
    assert has('Executed anchor') and has('original Body Pose')
    assert any(n['type'] == 'image' for n in nodes(snapshot['tree']))
    analysis_key = action('Readiness player')['key'].removeprefix('readiness_player_')
    calculated = json.loads((args.output.parents[2]/'defensive-readiness'/analysis_key/'analysis.json').read_text(encoding='utf-8'))
    posture = next(r for r in calculated['by_frame'] if r['anatomy']['available_joints'] and r['synchronization']['status'] == 'verified')
    change('Readiness player', next(v for v in options('Readiness player') if v.endswith(' · '+str(posture['player_id']))))
    sequence = [r for r in calculated['by_frame'] if r['player_id'] == posture['player_id']]
    change('Original Pose observation', next(i for i, r in enumerate(sequence) if r['ordinal'] == posture['ordinal']))
    player = element('Readiness player')['value']
    change('Readiness view', 'Individual Body Pose'); change('Readiness camera', 'Side (YZ)')
    assert any(n['type'] == 'plotly_chart' for n in nodes(snapshot['tree']))
    (args.output/'individual-snapshot.json').write_text(json.dumps(snapshot), encoding='utf-8')
    change('Readiness view', 'Timeline'); change('Readiness view', 'Player comparison')
    change('Readiness view', 'Quality and sensitivity'); change('Readiness view', 'Exports'); click('Prepare readiness exports')
    assert sum(n['type'] == 'download_button' for n in nodes(snapshot['tree'])) >= 11
    click('Open in Body Pose Explorer'); assert has('Player skeleton')
    assert any(n['type'] == 'plotly_chart' for n in nodes(snapshot['tree']))
    click('Back to Defensive Readiness'); assert element('Temporal anchor')['value'] == anchor and element('Readiness player')['value'] == player
    click('Open in Match Replay'); click('Back to Defensive Readiness')
    click('Open Defensive Shape'); click('Back to Defensive Readiness')
    click('Open Defensive Breakdown'); click('Open in Body Pose Explorer'); assert has('Derived Breakdown Candidate')
    click('Back to Defensive Breakdown'); click('Open Defensive Recovery')
    click('Open in Body Pose Explorer'); assert has('Defensive Recovery Candidate')
    click('Back to Defensive Recovery'); click('Open Defensive Readiness')
    assert element('Temporal anchor')['value'] == anchor
    request('Change angular window and persistence', widget_state={action('Retrospective angular window (s)')['key']: '1.0', action('Observed change persistence (s)')['key']: .4}, trigger={'key': action('Analyze selected readiness window')['key']})
    change('Readiness view', 'Orientation map'); change('Orientation layers', ['axis', 'front', 'target'])
    click('Back to Tactical Episode Explorer')
    assert element('Select episode')['value'] == phase and element('Seconds before')['value'] == '2' and element('Seconds after')['value'] == '3'
    click('Open Defensive Readiness'); assert element('Temporal anchor')['value'] == anchor
    change('Readiness view', 'Individual Body Pose')
    (args.output/'agent-results.json').write_text(json.dumps(dict(passed=True, steps=steps, final_session_id=snapshot['session_id']), ensure_ascii=False, indent=2), encoding='utf-8')
    print('PASS', len(steps), 'real HTTP interactions', flush=True)


if __name__ == '__main__': main()
