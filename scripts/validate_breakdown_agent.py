"""Real HTTP interactions for F3.2; no Body Pose action is invoked."""
import argparse
import json
from pathlib import Path
import time
import urllib.request
from validate_pose_agent import nodes


def main():
    parser = argparse.ArgumentParser(); parser.add_argument('url'); parser.add_argument('match_id'); parser.add_argument('output', type=Path)
    args = parser.parse_args(); args.output.mkdir(parents=True, exist_ok=True)
    protocol = json.load(urllib.request.urlopen(args.url+'/_stcore/agent/openapi.json'))
    assert protocol['info']['x-streamlit-agent-api'] == 'available'
    (args.output/'openapi.json').write_text(json.dumps(protocol), encoding='utf-8')
    snapshot = {}; steps = []
    def request(label, **fields):
        nonlocal snapshot
        if snapshot: fields['session_id'] = snapshot['session_id']
        started = time.perf_counter()
        req = urllib.request.Request(args.url+'/_stcore/agent/interact', data=json.dumps(fields).encode(), headers={'Content-Type': 'application/json'})
        snapshot = json.load(urllib.request.urlopen(req, timeout=60))
        errors = [n for n in nodes(snapshot.get('tree', {})) if n['type'] in ('exception', 'error')]
        assert snapshot.get('status') == 'ready' and not errors, (label, errors)
        steps.append(dict(action=label, seconds=time.perf_counter()-started,
            messages=[n for n in nodes(snapshot['tree']) if n['type'] in ('info', 'warning', 'caption', 'markdown')]))
        (args.output/'last-snapshot.json').write_text(json.dumps(snapshot), encoding='utf-8')
        log = args.output.parent/'streamlit.stderr.log'
        if log.is_file(): assert 'Traceback' not in log.read_text(encoding='utf-8'), label
        print(label, flush=True)
    def action(label): return next(a for a in snapshot['actions'] if a.get('label') == label)
    def element(label): return next(n for n in nodes(snapshot['tree']) if n.get('props', {}).get('label') == label)
    def options(label): return element(label)['props']['options']
    def set_value(label, value): request(label, widget_state={action(label)['key']: value})
    def click(label): request(label, trigger={'key': action(label)['key']})
    def has(value): return any(value in str(n.get('props', {}).get('body')) for n in nodes(snapshot['tree']))
    request('initial')
    set_value('Select match', next(v for v in options('Select match') if '['+args.match_id+']' in v))
    set_value('Workspace', 'Match Replay, Body Pose & Tactical Explorer')
    set_value('Explorer view', 'Tactical Episode Explorer — F2.3'); click('Open catalog for Defensive Shape')
    phase4 = next(v for v in options('Select episode') if v.startswith('Phase 4 ·'))
    set_value('Select episode', phase4); set_value('Seconds before', '2'); set_value('Seconds after', '3')
    request('Open official episode in Breakdown', trigger={'key': 'official_open_breakdown'})
    click('Detect breakdown candidates'); assert has('No candidates under this configuration') and has('184/204')
    request('Detect explicit ANY of all 16 indicators', widget_state={action('Detection indicators')['key']: options('Detection indicators')},
        trigger={'key': action('Detect breakdown candidates')['key']})
    assert has('2 candidates') and len(options('Select breakdown candidate')) == 2
    assert sum(n['type'] == 'image' for n in nodes(snapshot['tree'])) == 2
    click('Confirmation'); click('Representative peak'); click('Evaluated end')
    set_value('Breakdown spatial layers', ['Players', 'Centroid', 'Convex hull'])
    set_value('Timeline indicator', 'Ball–nearest defender distance')
    set_value('Candidate end filter', 'Unknown end'); assert has('No candidates match these display filters')
    set_value('Candidate end filter', 'All'); set_value('Candidate sort', 'Supported duration descending')
    set_value('Breakdown panel', 'Evidence and quality'); set_value('Evidence frame position', 20)
    set_value('Breakdown panel', 'Context'); set_value('Breakdown panel', 'Exports')
    click('Export breakdown analysis'); assert sum(n['type'] == 'download_button' for n in nodes(snapshot['tree'])) == 8
    click('Export selected candidate'); assert sum(n['type'] == 'download_button' for n in nodes(snapshot['tree'])) == 9
    click('Open in Match Replay'); assert has('Derived Breakdown Candidate')
    click('Open candidate in Defensive Shape'); assert has('Fixed analyzed team: 1802')
    assert any(n['type'] == 'image' for n in nodes(snapshot['tree']))
    click('Back to Defensive Breakdown'); assert len(element('Detection indicators')['value']) == 16
    assert has('2 candidates')
    click('Back to Tactical Episode Explorer')
    assert element('Select episode')['value'] == phase4
    assert element('Seconds before')['value'] == '2' and element('Seconds after')['value'] == '3'
    set_value('Executed breakdown analysis', next(v for v in options('Executed breakdown analysis') if '2 candidates' in v))
    click('Review derived analysis'); assert has('2 candidates')
    click('List saved analyses'); assert len(options('Saved analysis identity')) >= 2
    click('Reset exploration parameters'); assert len(element('Detection indicators')['value']) == 1
    set_value('Defensive view', 'Defensive Recovery — F3.3'); assert has('Future increment')
    set_value('Defensive view', 'Defensive Breakdown — F3.2'); assert has('2 candidates')
    (args.output/'agent-results.json').write_text(json.dumps(dict(passed=True, steps=steps), ensure_ascii=False, indent=2), encoding='utf-8')
    print('PASS', len(steps), 'real HTTP interactions', flush=True)


if __name__ == '__main__': main()
