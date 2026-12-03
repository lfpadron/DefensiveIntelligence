"""Reproducible, read-only audit inputs; outputs belong to external DATA."""
import argparse
from collections import Counter, defaultdict
import json
from importlib import import_module
from pathlib import Path
import re
import subprocess
import sys
import time
from typing import TypedDict
import xml.etree.ElementTree as ET
from resource_probe import PROJECT, portable, save, sha
sys.path.insert(0, str(PROJECT/'src'))
from defensive_intelligence.catalog import cache_root, load_catalog, local_path
from defensive_intelligence.intelligence_resolver import implementation
from defensive_intelligence.episode_runtime import digest


class TestRow(TypedDict):
    module: str
    test: str
    seconds: float


class TestGroup(TypedDict):
    tests: int
    seconds: float


def integrity(baseline, audit, root):
    _, manifest, _, _ = load_catalog(root)
    sources = {k: sha(local_path(baseline['match_id'], k, manifest, root)) for k in baseline['sources_before']}
    history = {k: sha(root/'derived'/('defensive-'+k.split('/')[0])/k.split('/')[1]/'analysis.json') for k in baseline['historical_before']}
    protected = {k: sha(PROJECT/'src'/'defensive_intelligence'/k) for k in audit['analytical_files_unchanged']}
    assert sources == baseline['sources_before']; assert history == baseline['historical_before']
    assert protected == audit['analytical_files_unchanged']
    return dict(sources=sources, historical=history, protected=protected, passed=True)


def classify(path):
    name = path.as_posix().lower()
    if path.suffix in ('.part', '.tmp', '.lock'): return 'incomplete_or_temporary'
    if 'validation' in name or 'resource-characterization' in name: return 'validation_evidence'
    if 'export' in name: return 'exports'
    if 'defensive-' in name and '/derived/' in '/'+name: return 'scientific_result'
    if 'pose-replay' in name: return 'indexed_access_cache'
    if path.suffix in ('.sqlite', '.db') or 'tracking-index' in name: return 'index'
    if name.startswith(('downloads/', 'originals/', 'raw/')): return 'originals'
    if 'quality' in name: return 'quality_evidence'
    return 'metadata_or_unclassified_preserve'


def inventory(root, baseline):
    _, manifest, _, _ = load_catalog(root)
    originals = set()
    for kind in baseline['sources_before']:
        path = local_path(baseline['match_id'], kind, manifest, root)
        if path is None: raise ValueError('Missing authorized original: '+kind)
        originals.add(path.resolve())
    impl = {e: implementation(e) for e in baseline['keys']}
    versions = {e: import_module('defensive_intelligence.'+e+'_runtime').VERSION for e in impl}
    rows = []; groups = defaultdict(lambda: dict(files=0, bytes=0)); manifests = {}
    for p in sorted(root.rglob('manifest.json')):
        if p.stat().st_size > 1024**2: continue
        try:
            m = json.loads(p.read_text(encoding='utf-8'))
            if not isinstance(m, dict): raise ValueError('Manifest is not an object')
            raw_identity = m.get('identity', {})
            identity = raw_identity if isinstance(raw_identity, dict) else {}
            engine = next((e for e in impl if 'defensive-'+e in p.parts), None)
            status = 'unknown_preserve'
            if engine:
                if identity.get('implementation') != impl[engine]: status = 'older_or_unknown_implementation'
                elif (m.get('complete') is True and digest(identity) == p.parent.name and
                      identity.get('version') == versions[engine] and identity.get('sources') and
                      isinstance(identity['sources'], dict) and
                      all(isinstance(v, dict) and v.get('sha256') == baseline['sources_before'].get(k) for k,v in identity['sources'].items())):
                    status = 'current_compatible_manifest'
                else: status = 'current_implementation_unverified_manifest'
            anchor = identity.get('anchor')
            manifests[p.parent] = dict(identity=raw_identity, complete=m.get('complete'), compatibility=status,
                dependencies={k: identity[k] for k in ('shape_identity', 'parent_analysis', 'origin_identity') if k in identity},
                anchor_dependency=anchor.get('origin_identity') if isinstance(anchor, dict) else None)
        except (OSError, ValueError):
            manifests[p.parent] = dict(compatibility='unreadable_preserve')
    for p in sorted(root.rglob('*')):
        if not p.is_file(): continue
        rel = p.relative_to(root); category = 'originals' if p.resolve() in originals else classify(rel)
        meta = manifests.get(p.parent, {})
        if category == 'scientific_result': category = meta.get('compatibility', 'unknown_scientific_preserve')
        size = p.stat().st_size
        row = dict(path=rel.as_posix(), bytes=size, category=category,
                   key=p.parent.name if meta else None, manifest=meta or None, action='KEEP')
        rows.append(row); groups[category]['files'] += 1; groups[category]['bytes'] += size
    return dict(dry_run=True, deleted_files=0, groups=dict(groups), files=rows,
        rule='No age-based disposal. Compatibility is manifest/version/implementation/source-reference metadata only, not rehashing every payload or certifying scientific eligibility. Unknowns, evidence and all dependency closures are preserved.')


def typing_rows(text, protected):
    rows = []
    for line in text.splitlines():
        m = re.match(r'(.+?):(\d+):(\d+): (?:error|warning)\[([^]]+)\] (.*)', line)
        if not m: continue
        file, lineno, column, code, message = m.groups()
        missing = any(s in message for s in ('None', 'possibly-unbound', 'not-subscriptable'))
        dependency = any(s in file+message for s in ('plotly', 'pandas', 'numpy', 'streamlit', 'DataFrame', 'Series'))
        numeric = missing or any(s in message for s in ('float', 'int', 'unsupported-operator'))
        source = Path(file.replace('PROJECT/', '').replace('PROJECT\\', ''))
        rows.append(dict(file=source.as_posix(), line=int(lineno), column=int(column), code=code, message=message,
            probable_cause='Optional value narrowing/contract ambiguity' if missing else 'Third-party signatures or dynamic container inference' if dependency else 'Incomplete annotation or inferred heterogeneous container; inspect call contract',
            runtime_risk='Potential invalid value operation; unproven at runtime' if missing else 'Requires call-site review; diagnostic alone does not demonstrate a fault',
            contract_risk='Review producer/consumer types', missing_value_risk=missing, numeric_risk=numeric,
            dependency_compatibility='Review installed stubs/signature' if dependency else 'No dependency mismatch established',
            possible_false_positive='Possible; not confirmed', historical_hash_impact=source.name in protected,
            priority='P1 review' if missing or numeric else 'P2 review',
            correction_group='Nullable boundaries' if missing else 'Dependency adapters' if dependency else 'Typed containers and signatures'))
    return rows


def checks(output, root, audit):
    commands = {
        'compileall': [sys.executable, '-m', 'compileall', '-q', 'src', 'scripts', 'tests', 'app.py'],
        'pip-check': [sys.executable, '-m', 'pip', 'check'],
        'uv-lock': ['uv', 'lock', '--check', '--offline'],
        'git-diff-check': ['git', 'diff', '--check'],
        'ty-workbench': [str(Path(sys.executable).with_name('ty.exe' if sys.platform=='win32' else 'ty')), 'check', *[str(p.relative_to(PROJECT)) for p in (PROJECT/'src/defensive_intelligence').glob('workbench_*.py')]],
        'ty-full-src': [str(Path(sys.executable).with_name('ty.exe' if sys.platform=='win32' else 'ty')), 'check', 'src', '--output-format', 'concise'],
    }
    report = {}
    for label, command in commands.items():
        t = time.perf_counter(); result = subprocess.run(command, cwd=PROJECT, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=120)
        raw = portable(result.stdout+result.stderr, root)
        (output/(label+'.txt')).write_text(raw, encoding='utf-8')
        report[label] = dict(exit_code=result.returncode, seconds=time.perf_counter()-t)
        if label == 'ty-full-src':
            rows = typing_rows(raw, audit['analytical_files_unchanged'])
            save(output/'typing.json', dict(count=len(rows), prior=168, by_file=dict(Counter(r['file'] for r in rows)),
                by_code=dict(Counter(r['code'] for r in rows)), diagnostics=rows), root)
            report[label]['diagnostics'] = len(rows)
        print(label, report[label], flush=True)
    tracked = subprocess.check_output(['git', 'ls-files'], cwd=PROJECT, text=True).splitlines()
    suspects = [p for p in tracked if re.search(r'(^|/)(\.venv|\.cache|downloads|derived|\.env)(/|$)|\.(sqlite|parquet|zip|part)$', p)]
    personal = []
    for p in tracked:
        file = PROJECT/p
        if file.suffix not in ('.py', '.toml', '.md', '.yml', '.yaml', '.bat'): continue
        text = file.read_text(encoding='utf-8', errors='replace')
        # Report locations only, never copy a discovered credential or personal path.
        if re.search(r'[A-Z]:[\\/]Users[\\/]|/home/[a-zA-Z]|gh[pousr]_[A-Za-z0-9]{20,}|sk-[A-Za-z0-9]{20,}', text): personal.append(p)
    report['source_exclusion'] = dict(tracked_files=len(tracked), suspicious_artifacts=suspects, personal_or_secret_patterns=personal)
    save(output/'checks.json', report, root)


def test_inventory(output, root):
    tree = ET.parse(output/'baseline-tests.xml'); rows: list[TestRow] = []
    for case in tree.iter('testcase'):
        rows.append(dict(module=case.attrib.get('classname', 'unknown'), test=case.attrib['name'], seconds=float(case.attrib.get('time', 0))))
    modules: defaultdict[str, TestGroup] = defaultdict(lambda: dict(tests=0, seconds=0.))
    for r in rows:
        modules[r['module']]['tests'] += 1; modules[r['module']]['seconds'] += r['seconds']
    scripts = [p.name for p in (PROJECT/'scripts').glob('validate*.py')]
    save(output/'test-inventory.json', dict(count=len(rows), modules=dict(modules), tests=rows, validation_scripts=scripts,
        duration_note='JUnit case times include setup/call/teardown; suite wall and collection overhead are separate'), root)


def main():
    p = argparse.ArgumentParser(); p.add_argument('mode', choices=('before', 'after', 'checks', 'inventory'))
    p.add_argument('baseline', type=Path); p.add_argument('audit', type=Path); p.add_argument('output', type=Path)
    a = p.parse_args(); root = cache_root()
    if not a.output.resolve().is_relative_to(root.resolve()) or a.output.resolve().is_relative_to(PROJECT):
        raise ValueError('Audit reports must be stored inside external DATA')
    a.output.mkdir(parents=True, exist_ok=True)
    baseline = json.loads(a.baseline.read_text(encoding='utf-8')); audit = json.loads(a.audit.read_text(encoding='utf-8'))
    if a.mode in ('before', 'after'):
        result = integrity(baseline, audit, root); save(a.output/('integrity-'+a.mode+'.json'), result, root)
        print(dict(passed=True, originals=len(result['sources']), historical=len(result['historical']), protected=len(result['protected'])))
    elif a.mode == 'checks': checks(a.output, root, audit); test_inventory(a.output, root)
    else:
        result = inventory(root, baseline); save(a.output/'storage-inventory.json', result, root); print(result['groups'])


if __name__ == '__main__': main()
