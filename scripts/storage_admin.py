"""KEEP-only storage administration. No deletion API, age policy or automatic cleanup."""
import argparse
import json
from pathlib import Path
from resource_audit import inventory
from resource_probe import save
from defensive_intelligence.catalog import cache_root


def dry_run(root, baseline):
    report=inventory(root,baseline)
    for row in report['files']:
        category=row['category'];meta=row.get('manifest') or {}
        row.update(artifact_identity=meta.get('identity'),dependencies=meta.get('dependencies',{}),
            compatibility=meta.get('compatibility','NOT_VERIFIED'),
            regeneration='Existing sources + exact implementation/configuration required; not performed' if category not in ('originals','metadata_or_unclassified_preserve') else 'Not established; preserve',
            keep_reason='Protected original' if category=='originals' else 'Historical/provenance evidence and dependency closure retained',
            future_action='Review explicit dependency closure and reproducibility before any separately authorized policy')
    return report


def main():
    p=argparse.ArgumentParser();p.add_argument('baseline',type=Path);p.add_argument('output',type=Path);a=p.parse_args()
    if a.output.exists():raise FileExistsError(a.output)
    root=cache_root();report=dry_run(root,json.loads(a.baseline.read_text(encoding='utf-8')))
    save(a.output,report,root)
    print(json.dumps(dict(files=len(report['files']),bytes=sum(r['bytes'] for r in report['files']),deleted_files=0)))


if __name__=='__main__':main()
