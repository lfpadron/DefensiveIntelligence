"""Real local Streamlit agent-API validation; prepares XY-only session, never Pose."""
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
        # Check real server logs after each interaction; never suppress a traceback.
        log = args.output.parent/'streamlit.stderr.log'
        if log.is_file(): assert 'Traceback' not in log.read_text(encoding='utf-8'), label
        print(label, flush=True)
    def action(label): return next(a for a in snapshot['actions'] if a.get('label') == label)
    def set_value(label, value): request(label, widget_state={action(label)['key']: value})
    def click(label): request(label, trigger={'key': action(label)['key']})
    def options(label): return next(n['props']['options'] for n in nodes(snapshot['tree']) if n.get('props', {}).get('label') == label)
    def has(text): return any(text in str(n.get('props', {}).get('body')) for n in nodes(snapshot['tree']))
    request('initial')
    set_value('Select match', next(v for v in options('Select match') if '['+args.match_id+']' in v))
    set_value('Workspace', 'Match Replay, Body Pose & Tactical Explorer')
    set_value('Explorer view', 'Tactical Episode Explorer — F2.3'); click('Open catalog for Defensive Shape')
    assert options('Quick filter')[0] == 'Defensive transitions (2)'
    phase4 = next(v for v in options('Select episode') if v.startswith('Phase 4 ·'))
    set_value('Select episode', phase4); set_value('Seconds before', '2'); set_value('Seconds after', '3')
    click('Open Defensive Shape'); set_value('Analyzed team mode', 'Phase defending team')
    click('Calculate defensive shape'); assert has('204 original XY records') and has('margins −2 / +3 s')
    assert any(n['type'] == 'image' for n in nodes(snapshot['tree']))
    click('Next frame'); set_value('Frame position', 20)
    for population in ('Outfield', 'Detected full team', 'Detected outfield', 'Full team'):
        set_value('Geometry population', population)
    for indicator in ('Hull area', 'Centroid', 'Dispersion', 'Spacing', 'Ball-relative', 'Observation coverage'):
        set_value('Temporal indicator', indicator)
    set_value('Visual aggregation (seconds)', '1 s · mean of available observations')
    set_value('Shape panel', 'Summary'); set_value('Summary interval', 'official')
    set_value('Shape panel', 'Observation sensitivity'); set_value('Shape panel', 'Context and quality')
    set_value('Shape panel', 'Exports'); click('Export selected defensive shape')
    assert sum(n['type'] == 'download_button' for n in nodes(snapshot['tree'])) == 8
    click('Open selection in Match Replay'); assert has('before/after 2/3s')
    click('Back to episode catalog')
    assert phase4 in options('Select episode') and options('Quick filter')[0] == 'Defensive transitions (2)'
    click('Open Defensive Shape'); assert has('204 original XY records')
    set_value('Defensive view', 'Defensive Breakdown — F3.2'); assert has('Future increment')
    set_value('Defensive view', 'Defensive Shape — F3.1')
    (args.output/'agent-results.json').write_text(json.dumps(dict(passed=True, steps=steps), ensure_ascii=False, indent=2), encoding='utf-8')
    print('PASS', len(steps), 'real HTTP interactions', flush=True)


if __name__ == '__main__': main()
