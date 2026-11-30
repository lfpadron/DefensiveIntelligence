"""Verified local inputs and externally stored Body Pose QC reports."""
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
from .contextual_pipeline import load_inputs
from .contextual_quality import analyze_events,analyze_phases
from .pose_contracts import VERSION,PoseConfig
from .pose_quality import analyze_pose
from .pose_sync import TrackingIndex
from .provenance import inspection_source,record_event
from .quality import fingerprint,utc_now
from .tracking_download import publish_new
from .tracking_quality import peak_memory

TABLES={
    'body-pose-quality-by-joint.csv':'by_joint',
    'body-pose-quality-joint-coverage.csv':'joint_coverage',
    'body-pose-quality-by-player.csv':'by_player',
    'body-pose-quality-by-period.csv':'by_period',
    'body-pose-quality-by-phase.csv':'by_phase',
    'body-pose-quality-by-team-phase.csv':'by_team_phase',
    'body-pose-quality-timeline.csv':'timeline',
    'body-pose-anatomical-consistency.csv':'anatomy',
    'body-pose-xy-sync-by-period.csv':'sync.by_period',
    'body-pose-xy-sync-by-player.csv':'sync.by_player',
    'body-pose-contextual-coverage.csv':'contextual_coverage',
    'body-pose-event-associations.csv':'event_associations',
    'body-pose-quality-issues.csv':'issues'}
SUMMARIES={'body-pose-quality-summary.json':'quality','body-pose-xy-sync-summary.json':'sync'}
SEMANTICS={
    'scope':'Counts certify this input file, not other matches or a full match when scope is sample',
    'frames':'JSONL frame records; unique aggregation uses first occurrence of period/frame; duplicates invalidate uniqueness certification',
    'players':'Player observations are unique identifiable player objects in each retained frame; metadata roster is not an exposure denominator',
    'joints':'joint_entries_raw counts dictionary entries as official joints_to_frame; analytical counters distinguish known joints and valid xyz',
    'joint_expected':'one opportunity per named joint per is_detected=true player observation; whole missing containers separated from missing keys',
    'errors':'p90_mae_cm in cm is a provider estimate, not measured ground-truth error; high values are not invalid by threshold',
    'quantiles':'approximate bounded log-histogram nearest-rank midpoint; lower/upper bounds exported; means/counts/threshold counts exact',
    'anatomy':'3D internal segment lengths in m; adjacent player/period frames 0.04 s apart only; configurable candidates, no correction or anthropometric truth',
    'z':'relative to player centroid, not height above pitch',
    'sync':'2*pose_frame == 5*tracking_frame, same match/period plus equal microsecond clocks; no new interpolation',
    'phase':'5*start <= 2*pose_frame < 5*end; paired roles counted once; denominators preserve source grid',
    'phase_extent':'expected_slots_within_file_extent clips whole-phase grid to observed pose frame extent; sample edges need not coincide with phase edges',
    'events':'denominator is events whose endpoint lies within observed pose file extent; all-source denominator also retained; no OBE coordinates used',
    'eligibility':'Unverified; no scientific sufficiency or causal interpretation'}


def run_pose(mid,manifest,tree,root,*,scope='sample',config=None,progress=None,cancel=None):
    if scope not in ('sample','full'):raise ValueError('Scope must be sample or full')
    config=config or PoseConfig();started=time.perf_counter()
    paths,inputs,metadata,github_revision=load_inputs(mid,manifest,tree,root)
    kind='pose_sample' if scope=='sample' else 'pose'
    path=local_path(str(mid),kind,manifest,root)
    if path is None or not path.is_file():raise ValueError(f'Local {scope} Body Pose required; no automatic download')
    source=inspection_source(str(mid),kind,manifest,tree,root)
    if source.get('manifest_revision')!=github_revision:raise ValueError('Incompatible Body Pose manifest revision')
    if scope=='full' and (source.get('revision_type')!='commit' or not re.fullmatch('[0-9a-f]{40}',source.get('revision') or '')):
        raise ValueError('Immutable Hub download provenance required')
    if manifest.get('frame_rate_fps')!=25 or manifest.get('tracking_frame_rate_fps')!=10:
        raise ValueError('Undocumented frame rate relationship')
    if kind not in inputs:
        before=fingerprint(path)
        for key,value in source['expected'].items():
            if key in before and before[key]!=value:raise ValueError('Body Pose original integrity mismatch; preserved')
        inputs[kind]={'source':source,'observed_before':before,'integrity_status':'PASS','usage':'analysis'}
        paths[kind]=path
    else:inputs[kind]['usage']='analysis'
    event_report=analyze_events(paths['events'],metadata)
    phase_report=analyze_phases(paths['phases'],metadata)
    if not event_report['count_exact'] or not phase_report['count_exact'] or 'FAIL' in (event_report['status'],phase_report['status']):
        raise ValueError('Contextual CSV inputs failed complete validation')
    validation_seconds=time.perf_counter()-started
    indexed=time.perf_counter();index=TrackingIndex(paths['tracking'],config,progress,cancel)
    index_seconds=time.perf_counter()-indexed
    try:
        result=analyze_pose(path,metadata,index,phase_report['phases'],event_report['events'],
            member=source.get('zip_member') if scope=='full' else None,config=config,progress=progress,cancel=cancel)
    finally:index.close()
    if index.sha256!=inputs['tracking']['observed_before']['sha256']:
        result['issues'].append(dict(rule='tracking_index_hash_changed',status='FAIL',impact='INTEGRITY',count=1,examples=[]));result['status']='FAIL'
    post_started=time.perf_counter();unchanged=True
    for name,p in paths.items():
        entry=inputs[name];after=fingerprint(p);same=after==entry['observed_before']
        entry.update(observed_after=after,original_unchanged=same);unchanged &=same
        record_event(p.relative_to(root.resolve()).as_posix(),root,entry['source'],
            {'status':'PASS' if same else 'FAIL','scope':'body_pose_read_only_integrity','observed':after},event='pose_validation')
    if not unchanged:result['status']='FAIL';result['issues'].append(dict(rule='original_changed',status='FAIL',impact='INTEGRITY',count=1,examples=[]))
    stage_a=None
    if scope=='sample':
        expected=manifest.get('sample',{})
        stage_a={'expected_frames':expected.get('pose_frames'),'observed_frames':result['counts'].get('frame_records',0),
                 'expected_joint_observations':expected.get('joint_observations'),'observed_joint_observations':result['counts'].get('joint_entries_raw',0)}
        stage_a['declared_phase_index']=expected.get('phase_index')
        stage_a['observed_phase_indices']=[r['index'] for r in result['by_phase'] if r.get('frames')]
        if expected.get('phase_index') is not None and expected['phase_index'] not in stage_a['observed_phase_indices']:
            result['issues'].append(dict(rule='sample_phase_reference_difference',status='WARNING',impact='CONTEXTUAL',count=1,
                examples=[{'declared':expected['phase_index'],'observed':stage_a['observed_phase_indices']}]))
            if result['status']=='PASS':result['status']='WARNING'
        stage_a['approved']=bool(result['complete'] and unchanged and result['status']!='FAIL' and
            stage_a['expected_frames']==stage_a['observed_frames'] and stage_a['expected_joint_observations']==stage_a['observed_joint_observations'])
    envelope={'schema_version':1,'analyzer_version':VERSION,'analyzed_at_utc':utc_now(),'match_id':str(mid),
              'scope':scope,'github_revision':github_revision,'pose_source_revision':source['revision'],
              'configuration':asdict(config),'inputs':inputs,'units_and_denominators':SEMANTICS,
              'original_unchanged':unchanged,'count_exact':result['complete'] and unchanged,'status':result['status'],
              'stage_a':stage_a,'quality':result,
              'performance':{'initial_validation_seconds':validation_seconds,'tracking_index_seconds':index_seconds,
                             'post_validation_seconds':time.perf_counter()-post_started,'total_seconds':time.perf_counter()-started,
                             'process_peak_after_analysis':peak_memory()}}
    return envelope


def rows_for(bundle,table):
    result=bundle['quality']
    for name in table.split('.'):result=result[name]
    return result


def summary_bytes(bundle,kind):
    out={k:v for k,v in bundle.items() if k!='quality'}
    if kind=='quality':
        out['quality']={k:v for k,v in bundle['quality'].items() if k not in set(TABLES.values())|{'sync'}}
        out['quality']['by_joint']=bundle['quality']['by_joint']
    else:out['sync']=bundle['quality']['sync']
    out['exported_tables']={name:len(rows_for(bundle,table)) for name,table in TABLES.items()}
    return json.dumps(out,ensure_ascii=False,allow_nan=False,indent=2).encode('utf-8')


def table_bytes(bundle,table):
    rows=rows_for(bundle,table)
    common={'match_id':bundle['match_id'],'source_scope':bundle['scope'],'analyzer_version':VERSION,
            'github_revision':bundle['github_revision'],'pose_source_revision':bundle['pose_source_revision'],
            'count_exact':bundle['count_exact'],'configuration_json':json.dumps(bundle['configuration'],sort_keys=True),
            'input_sha256_json':json.dumps({k:v['observed_before']['sha256'] for k,v in bundle['inputs'].items()},sort_keys=True),
            'units_and_denominators_json':json.dumps(SEMANTICS,sort_keys=True)}
    fields=list(common)+sorted({k for r in rows for k in r}-common.keys())
    stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fieldnames=fields);writer.writeheader()
    for row in rows:
        data=dict(common,**row)
        writer.writerow({k:json.dumps(v,ensure_ascii=False,allow_nan=False) if isinstance(v,(dict,list,tuple)) else v for k,v in data.items()})
    return stream.getvalue().encode('utf-8-sig')


def save_pose(bundle,root):
    identity={k:bundle[k] for k in ('analyzer_version','scope','github_revision','pose_source_revision','configuration')}
    identity['hashes']={k:v['observed_before']['sha256'] for k,v in bundle['inputs'].items()}
    key=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest()
    folder=cache_path(f'derived/body-pose-quality/{key}/{uuid4().hex}',root);folder.mkdir(parents=True)
    started=time.perf_counter();files={}
    def output():
        for name,kind in SUMMARIES.items():yield name,summary_bytes(bundle,kind)
        for name,table in TABLES.items():yield name,table_bytes(bundle,table)
        yield 'body-pose-analysis.json',json.dumps(bundle,ensure_ascii=False,allow_nan=False).encode('utf-8')
    for name,data in output():
        with tempfile.NamedTemporaryFile(dir=folder,suffix='.part',delete=False) as f:temporary=Path(f.name);f.write(data)
        try:publish_new(temporary,folder/name)
        finally:temporary.unlink(missing_ok=True)
        files[name]={'size_bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
    write_json_atomic(folder/'manifest.json',{'identity':identity,'files':files,'count_exact':bundle['count_exact'],'original_unchanged':bundle['original_unchanged']})
    write_json_atomic(folder/'execution-metrics.json',{'export_seconds':time.perf_counter()-started,
        'exported_bytes':sum(x['size_bytes'] for x in files.values()),'process_peak_after_export':peak_memory()})
    write_json_atomic(cache_path(f'metadata/pose-reports/{bundle["match_id"]}-{bundle["scope"]}.json',root),
        {'folder':folder.relative_to(root.resolve()).as_posix(),'snapshot_sha256':files['body-pose-analysis.json']['sha256']})
    return folder


def load_saved_pose(mid,scope,root):
    pointer=cache_path(f'metadata/pose-reports/{mid}-{scope}.json',root)
    info=json.loads(pointer.read_text(encoding='utf-8'));folder=cache_path(info['folder'],root)
    path=folder/'body-pose-analysis.json'
    if path.stat().st_size>128*1024**2:raise ValueError('Saved aggregate report exceeds memory limit')
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=info['snapshot_sha256']:raise ValueError('Saved report integrity mismatch')
    bundle=json.loads(raw)
    if bundle['match_id']!=str(mid) or bundle['scope']!=scope:raise ValueError('Saved report identity differs')
    return bundle,folder
