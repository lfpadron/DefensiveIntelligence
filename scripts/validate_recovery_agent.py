"""Explicit local HTTP navigation checks for F3.3; never click Pose or extension."""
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
        assert snapshot.get('status') == 'ready' and not errors, (label, errors)
        steps.append(dict(action=label, seconds=time.perf_counter()-t))
        (args.output/'last-snapshot.json').write_text(json.dumps(snapshot), encoding='utf-8')
        log = args.output.parent/'streamlit.stderr.log'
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
    click('Open Defensive Shape'); click('Calculate defensive shape')
    change('Defensive view', 'Defensive Breakdown — F3.2')
    click('List saved analyses')
    change('Saved analysis identity', next(v for v in options('Saved analysis identity') if args.parent_identity[:10] in v))
    click('Load saved analysis'); assert has('2 candidates')
    click('Open Defensive Recovery'); assert has('Recovery analysis not evaluated')
    request('Analyze both historical candidates', widget_state={action('Breakdown candidates')['key']: options('Breakdown candidates')}, trigger={'key': action('Analyze defensive recovery')['key']})
    assert sum(n['type'] == 'image' for n in nodes(snapshot['tree'])) == 2
    click('First return'); click('Indicator peak'); click('Horizon last observation')
    change('Recovery spatial layers', ['Players', 'Centroid', 'Convex hull'])
    change('Recovery panel', 'Frozen reference'); change('Recovery panel', 'Metrics and quality'); change('Recovery panel', 'Context')
    change('Recovery panel', 'Exports'); click('Export recovery analysis')
    assert sum(n['type'] == 'download_button' for n in nodes(snapshot['tree'])) == 9
    click('Export selected recovery and spatial views')
    assert sum(n['type'] == 'download_button' for n in nodes(snapshot['tree'])) >= 14
    change('Displayed recovery candidate', options('Displayed recovery candidate')[1])
    assert has('Extra requested interval')
    assert not element('Open in Body Pose Explorer')['value'] if 'value' in element('Open in Body Pose Explorer') else True
    click('Open in Match Replay'); assert has('Defensive Recovery Candidate')
    click('Back to Defensive Recovery')
    assert element('Search horizon (seconds)')['value'] == 5.0
    click('Open Defensive Shape'); assert has('Defensive Recovery Candidate')
    click('Back to Defensive Recovery')
    click('Open Defensive Breakdown'); assert has('2 candidates')
    click('Open Defensive Recovery'); assert not has('Recovery analysis not evaluated')
    click('Back to Tactical Episode Explorer'); assert element('Select episode')['value'] == phase
    assert element('Seconds before')['value'] == '2' and element('Seconds after')['value'] == '3'
    change('Workspace', '3 · Defensive Intelligence'); change('Defensive view', 'Defensive Recovery — F3.3')
    click('Reset parameters'); assert not has('Recovery analysis not evaluated')
    change('Recovery panel', 'Timeline and space')
    (args.output/'agent-results.json').write_text(json.dumps(dict(passed=True, steps=steps), ensure_ascii=False, indent=2), encoding='utf-8')
    print('PASS', len(steps), 'real HTTP interactions', flush=True)


if __name__ == '__main__': main()
