"""Real Streamlit HTTP smoke for the Tactical Episode Explorer."""
import argparse
import json
from pathlib import Path
import time
import urllib.request
from validate_pose_agent import nodes


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('url'); parser.add_argument('match_id')
    parser.add_argument('output', type=Path); args = parser.parse_args(); args.output.mkdir(parents=True, exist_ok=True)
    protocol = json.load(urllib.request.urlopen(args.url+'/_stcore/agent/openapi.json'))
    assert protocol['info']['x-streamlit-agent-api'] == 'available'
    (args.output/'openapi.json').write_text(json.dumps(protocol), encoding='utf-8')
    snapshot = {}; steps = []
    def request(label, **fields):
        nonlocal snapshot
        if snapshot: fields['session_id'] = snapshot['session_id']
        start = time.perf_counter()
        req = urllib.request.Request(args.url+'/_stcore/agent/interact', data=json.dumps(fields).encode(), headers={'Content-Type': 'application/json'})
        snapshot = json.load(urllib.request.urlopen(req, timeout=60))
        errors = [n for n in nodes(snapshot.get('tree', {})) if n['type'] in ('exception', 'error')]
        assert snapshot.get('status') == 'ready' and not errors, (label, errors)
        steps.append(dict(action=label, seconds=time.perf_counter()-start,
            elements=[n for n in nodes(snapshot['tree']) if n['type'] in ('info', 'warning', 'caption', 'markdown')]))
        (args.output/'last-snapshot.json').write_text(json.dumps(snapshot), encoding='utf-8')
        print(label, flush=True)
    def action(label): return next(a for a in snapshot['actions'] if a.get('label') == label)
    def set_value(label, value): request(label, widget_state={action(label)['key']: value})
    def click(label): request(label, trigger={'key': action(label)['key']})
    def options(label): return next(n['props']['options'] for n in nodes(snapshot['tree']) if n.get('props', {}).get('label') == label)
    def assert_shared():
        assert any('before/after 2/3s' in str(n.get('props', {}).get('body')) for n in nodes(snapshot['tree']))
    request('initial')
    set_value('Select match', next(v for v in options('Select match') if '['+args.match_id+']' in v))
    set_value('Workspace', 'Match Replay, Body Pose & Tactical Explorer')
    set_value('Explorer view', 'Tactical Episode Explorer — F2.3')
    click('Open local episode catalog')
    assert options('Quick filter')[0] == 'Defensive transitions (2)'
    assert len(options('Select episode')) == 2
    phase4 = next(v for v in options('Select episode') if v.startswith('Phase 4 ·'))
    set_value('Select episode', phase4)
    set_value('Seconds before', '2'); set_value('Seconds after', '3')
    click('Inspect indexed window'); click('Open in Match Replay'); assert_shared()
    assert any(n['type'] == 'image' for n in nodes(snapshot['tree']))
    click('Back to episode catalog'); click('Open in Body Pose Explorer'); assert_shared()
    assert any(n['type'] == 'plotly_chart' for n in nodes(snapshot['tree']))
    click('Next episode'); assert_shared(); click('Previous episode'); assert_shared()
    click('Back to episode catalog')
    set_value('Quick filter', 'Transitions & quick breaks (11)'); assert len(options('Select episode')) == 11
    set_value('Quick filter', 'Defensive blocks (321)'); assert len(options('Select episode')) == 321
    set_value('Sort episodes', 'Duration')
    click('Reset filters'); assert len(options('Select episode')) == 2
    set_value('Select episode', phase4); click('Prepare episode exports')
    assert sum(n['type'] == 'download_button' for n in nodes(snapshot['tree'])) == 7
    set_value('Quick filter', 'All tactical phases (483)')
    assert not any(n['type'] == 'download_button' for n in nodes(snapshot['tree']))  # stale exports removed
    phase397 = next(v for v in options('Select episode') if v.startswith('Phase 397 ·'))
    set_value('Select episode', phase397)
    assert any('SCI-008' in str(n.get('props', {}).get('body')) for n in nodes(snapshot['tree']))
    set_value('Episode pose source', 'sample'); click('Inspect indexed window')
    click('Open in Body Pose Explorer'); assert_shared()
    click('Back to episode catalog'); click('Clear episode selection')
    (args.output/'agent-results.json').write_text(json.dumps(dict(passed=True, steps=steps), ensure_ascii=False, indent=2), encoding='utf-8')
    print('PASS', len(steps), 'real HTTP interactions', flush=True)


if __name__ == '__main__': main()
