"""Local, provenance-checked contextual analysis and external aggregate exports."""
from __future__ import annotations
from dataclasses import asdict
import csv
import hashlib
import io
import json
from pathlib import Path
import re
import tempfile
import time
from uuid import uuid4
from .catalog import local_path,cache_path,write_json_atomic
from .provenance import inspection_source,provenance_history,record_event
from .quality import fingerprint,utc_now
from .tracking_download import publish_new
from .tracking_quality import peak_memory
from .contextual_contracts import ContextConfig,VERSION
from .contextual_quality import analyze_events,analyze_phases
from .contextual_sync import synchronize

TABLES={
    'dynamic-events-by-type.csv':('events','by_type'),
    'dynamic-events-field-coverage.csv':('events','field_coverage'),
    'phases-quality-by-type.csv':('phases','by_type'),
    'contextual-sync-by-period.csv':('sync','by_period'),
    'contextual-sync-by-team-period.csv':('sync','by_team_period'),
    'contextual-sync-by-phase.csv':('sync','by_phase'),
    'contextual-sync-issues.csv':('sync','issues'),
    'contextual-timeline.csv':('sync','timeline'),
    'contextual-event-associations.csv':('sync','event_associations'),
    'contextual-transition-scenarios.csv':('sync','transition_scenarios')}
SUMMARIES={'dynamic-events-quality-summary.json':'events','phases-quality-summary.json':'phases','contextual-sync-summary.json':'sync'}
SEMANTICS={
    'temporal_identity':'match_id + period + frame; timestamp never alone',
    'phase_intervals':'[start,end); paired offensive/defensive roles count once per frame',
    'time_units':'match-clock seconds; comparison rounded to microseconds, source precision unchanged',
    'spatial_units':'actual pitch metres, centred; original and transformed coordinates retained',
    'spatial_interpretation':'documented possession-direction transform, not a validated error metric; frame/clock conflicts excluded; OBE orientation ambiguity remains unresolved',
    'event_tracking_usable':'unique selected endpoint match with finite actor XY and finite ball XY; not whole-event coverage',
    'cohorts':'EPV: any finite one of 12 PP fields; pressure: valid overall_pressure_start/end label+ID; pressure_or_difficulty: any of 8 measures',
    'coverage_denominator':'integer frame slots in half-open phase interval; unique compatible frame IDs as numerator',
    'timeline_denominator':'observed_tracking_fraction uses nominal bin_seconds * fps; partial edge bins are not loss; other availability fractions use observed frames; bins with tracking observations only',
    'detection_denominator':'all player observations, including unknown flags; fractions 0..1',
    'empty_equivalence':'no player objects versus no finite ball XY, on the same unique tracking frame population',
    'sufficiency':'scenario thresholds only, no scientific sufficiency or causal claim',
    'unclassified_fields':'null availability described by event type, semantic applicability NOT_EVALUATED'}


def load_inputs(mid,manifest,tree,root):
    paths={kind:local_path(str(mid),kind,manifest,root) for kind in ('match','tracking','events','phases')}
    sample=local_path(str(mid),'pose_sample',manifest,root)
    if sample and sample.is_file():paths['pose_sample']=sample
    inputs={};revisions=set()
    for kind,path in paths.items():
        if path is None or not path.is_file():raise ValueError(f'Local {kind} file is required; no automatic download')
        source=inspection_source(str(mid),kind,manifest,tree,root)
        if str(source.get('match_id'))!=str(mid):raise ValueError('Source match identity differs')
        revision=source.get('revision')
        if not revision or not re.fullmatch('[0-9a-f]{40}',revision):raise ValueError('Pinned source revisions required for contextual synchronization')
        revisions.add(revision)
        observed=fingerprint(path);compared=0
        for key,value in source.get('expected',{}).items():
            actual_key='sha256' if key=='git_lfs_oid_sha256' else key
            if actual_key in observed:
                compared+=1
                if observed[actual_key]!=value:raise ValueError(f'{kind} integrity mismatch; original preserved')
        if not compared:raise ValueError(f'{kind} has no verifiable source expectations')
        history=provenance_history(path.relative_to(root.resolve()).as_posix(),root)
        receipt=any(x['event']=='download' and x['stored'] for x in history)
        inputs[kind]={'source':source,'observed_before':observed,'reference_basis':'download_receipt' if receipt else 'catalog_validation_reference',
                      'usage':'preservation_only' if kind=='pose_sample' else 'analysis','integrity_status':'PASS'}
    if len(revisions)!=1:raise ValueError('Incompatible source revisions; contextual join refused')
    if paths['match'].stat().st_size>16*1024*1024:raise ValueError('Metadata JSON limit exceeded')
    metadata=json.loads(paths['match'].read_text(encoding='utf-8'))
    if str(metadata.get('id'))!=str(mid):raise ValueError('Metadata match identity differs')
    return paths,inputs,metadata,revisions.pop()


def run_contextual(mid,manifest,tree,root,config=None,progress=None):
    config=config or ContextConfig();started=time.perf_counter()
    paths,inputs,metadata,revision=load_inputs(mid,manifest,tree,root)
    events=analyze_events(paths['events'],metadata,config)
    phases=analyze_phases(paths['phases'],metadata,config)
    sync=synchronize(paths['tracking'],events['events'],phases['phases'],metadata,config,progress)
    unchanged=True;validation_started=time.perf_counter()
    for kind,path in paths.items():
        observed=fingerprint(path);entry=inputs[kind];entry['observed_after']=observed
        same=observed==entry['observed_before']
        if kind=='tracking' and sync['complete']:same &= sync['tracking_stream_sha256']==observed['sha256']
        entry['original_unchanged']=same;unchanged &=same
        record_event(path.relative_to(root.resolve()).as_posix(),root,entry['source'],
            {'status':'PASS' if same else 'FAIL','observed':observed,'scope':'contextual_read_only_integrity'},event='contextual_validation')
    validation_seconds=time.perf_counter()-validation_started
    complete=events['statistics']['complete'] and phases['statistics']['complete'] and sync['complete']
    if not unchanged:sync['issues'].append(dict(rule='original_changed',status='FAIL',impact='INTEGRITY',count=1,examples=[]));sync['status']='FAIL'
    if not complete:sync['status']='NOT_EVALUATED' if sync['status']!='FAIL' else 'FAIL'
    # CSV identity/semantic issues travel with the synchronization report too.
    sync['association_status']=sync['status']
    sync['issues']=[dict(x,source='events') for x in events['issues']]+[dict(x,source='phases') for x in phases['issues']]+[dict(x,source='sync') for x in sync['issues']]
    statuses={events['status'],phases['status'],sync['status']}
    status='FAIL' if 'FAIL' in statuses else 'NOT_EVALUATED' if not complete else 'WARNING' if statuses-{'PASS'} else 'PASS'
    sync['status']=status
    envelope=dict(schema_version=1,analyzer_version=VERSION,analyzed_at_utc=utc_now(),match_id=str(mid),revision=revision,
        configuration=asdict(config),inputs=inputs,units_and_denominators=SEMANTICS,
        original_unchanged=unchanged,complete=complete,count_exact=complete and unchanged)
    events.pop('events');phases.pop('phases')
    bundle=dict(envelope,status=status,events=events,phases=phases,sync=sync,
        performance={'total_processing_seconds':time.perf_counter()-started,'post_validation_seconds':validation_seconds,'memory_after_processing':peak_memory()})
    return bundle


def summary_json(bundle,section):
    report={k:v for k,v in bundle.items() if k not in ('events','phases','sync')}
    content={k:v for k,v in bundle[section].items() if k not in ('event_associations','timeline','by_phase')}
    report.update(section=section,section_result=content,
        exported_tables={name:len(bundle[s][table]) for name,(s,table) in TABLES.items() if s==section})
    return json.dumps(report,ensure_ascii=False,allow_nan=False,indent=2).encode('utf-8')


def table_csv(bundle,section,table):
    rows=bundle[section][table]
    context={'match_id':bundle['match_id'],'source_revision':bundle['revision'],'analyzer_version':bundle['analyzer_version'],
        'count_exact':bundle['count_exact'],'configuration_json':json.dumps(bundle['configuration'],sort_keys=True),
        'input_sha256_json':json.dumps({k:v['observed_before']['sha256'] for k,v in bundle['inputs'].items()},sort_keys=True),
        'units_and_denominators_json':json.dumps(bundle['units_and_denominators'],sort_keys=True)}
    names=list(context)+sorted({k for row in rows for k in row}-context.keys())
    out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=names);writer.writeheader()
    for row in rows:
        merged=dict(context);merged.update(row)
        writer.writerow({k:json.dumps(v,ensure_ascii=False,allow_nan=False) if isinstance(v,(dict,list,tuple)) else v for k,v in merged.items()})
    return out.getvalue().encode('utf-8-sig')


def save_contextual(bundle,root):
    identity={'version':VERSION,'configuration':bundle['configuration'],'revision':bundle['revision'],
              'hashes':{k:v['observed_before']['sha256'] for k,v in bundle['inputs'].items()}}
    digest=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    folder=cache_path(f'derived/contextual-quality/{digest}/{uuid4().hex}',root);folder.mkdir(parents=True)
    started=time.perf_counter();files={}
    def outputs():
        for name,section in SUMMARIES.items():yield name,summary_json(bundle,section)
        for name,(section,table) in TABLES.items():yield name,table_csv(bundle,section,table)
    for name,data in outputs():
        with tempfile.NamedTemporaryFile(dir=folder,suffix='.part',delete=False) as f:
            temporary=Path(f.name);f.write(data)
        try:publish_new(temporary,folder/name)
        finally:temporary.unlink(missing_ok=True)
        files[name]={'size_bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
    write_json_atomic(folder/'manifest.json',{'identity':identity,'files':files,'count_exact':bundle['count_exact'],'original_unchanged':bundle['original_unchanged']})
    write_json_atomic(folder/'execution-metrics.json',{'export_seconds':time.perf_counter()-started,
        'exported_bytes':sum(x['size_bytes'] for x in files.values()),'process_peak_after_export':peak_memory()})
    return folder
