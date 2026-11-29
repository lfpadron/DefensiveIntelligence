"""Read-only Dynamic Events and Phases engines. Unknown semantics stay explicit."""
from collections import Counter, defaultdict
from .contextual_contracts import (ContextConfig,Issues,csv_rows,number,integer,clock_seconds,
    fraction,EVENT_TYPES,SUBTYPES,OFFENSIVE,DEFENSIVE,PHASE_PAIRS,SIDES,EPV_FIELDS,
    PRESSURE_FIELDS,PRESSURE_LABELS,DIFFICULTY_LABELS,COMMON_FIELDS,EVENT_REQUIRED,PHASE_REQUIRED)


def _metadata(metadata):
    metadata=metadata or {}
    players={integer(p.get('id')):integer(p.get('team_id')) for p in metadata.get('players',[])}
    teams={integer((metadata.get(x+'_team') or {}).get('id')) for x in ('home','away')}-{None}
    return integer(metadata.get('id')),players,teams


def _category(row,label,id_field,mapping,issues,ordinal,applicable=True):
    if not applicable: return
    text=row.get(label,''); code=integer(row.get(id_field))
    if not text and code is None: return
    if text not in mapping:
        issues.add('unknown_category:'+label,status='NOT_EVALUATED',impact='CONTEXTUAL',example={'row':ordinal,'value':text}); return
    if code!=mapping[text]:
        issues.add('category_id_mismatch:'+label,example={'row':ordinal,'label':text,'id':row.get(id_field)})


def _base(row,ordinal,issues):
    record={'row_number':ordinal,'match_id':integer(row.get('match_id')),'period':integer(row.get('period'))}
    for side in ('start','end'):
        record['frame_'+side]=integer(row.get('frame_'+side))
        record['time_'+side]=row.get('time_'+side,'')
        record['time_'+side+'_seconds']=clock_seconds(row.get('time_'+side))
        record['x_'+side]=number(row.get('x_'+side));record['y_'+side]=number(row.get('y_'+side))
        for axis in ('x','y'):
            field=axis+'_'+side
            if row.get(field) and record[field] is None:
                issues.add('invalid_coordinate',impact='CRITICAL',example={'row':ordinal,'field':field})
    record['original_coordinates']={k:row.get(k) for k in ('x_start','y_start','x_end','y_end')}
    record['duration_seconds']=number(row.get('duration'))
    record['attacking_side']=row.get('attacking_side','')
    record['interval_valid']=True
    for start,end in (('frame_start','frame_end'),('time_start_seconds','time_end_seconds')):
        if record[start] is not None and record[end] is not None and record[end]<record[start]:
            record['interval_valid']=False
    if record['duration_seconds'] is not None and record['duration_seconds']<0: record['interval_valid']=False
    if not record['interval_valid']: issues.add('invalid_interval',impact='CRITICAL',example=ordinal)
    if record['period'] not in (1,2,3,4,5): issues.add('invalid_or_missing_period',example=ordinal)
    for endpoint in ('start','end'):
        f=record['frame_'+endpoint]
        if f is None and record['time_'+endpoint+'_seconds'] is None:
            issues.add('no_temporal_reference:'+endpoint,example=ordinal)
        if f is not None and f<0: issues.add('negative_frame_reference',example=ordinal)
    _category(row,'attacking_side','attacking_side_id',SIDES,issues,ordinal)
    return record


def _field_rule(field,event_type):
    if event_type not in EVENT_TYPES: return None,'UNKNOWN_MISSING_REASON'
    if field in EPV_FIELDS or field in PRESSURE_FIELDS or field in {x+'_id' for x in PRESSURE_FIELDS}:
        return event_type=='player_possession','UNKNOWN_MISSING_REASON'
    if field in ('event_subtype','event_subtype_id'):
        return event_type in ('off_ball_run','on_ball_engagement'),'UNEXPECTED_MISSING'
    if field=='frame_physical_start': return event_type=='on_ball_engagement','OPTIONAL_MISSING'
    if field in ('player_in_possession_id','player_in_possession_name'):
        return event_type!='player_possession','OPTIONAL_MISSING'
    if field in EVENT_REQUIRED: return True,'UNEXPECTED_MISSING'
    if field in COMMON_FIELDS or field in ('index','event_type_id'): return True,'OPTIONAL_MISSING'
    return None,'UNKNOWN_MISSING_REASON'


def analyze_events(path,metadata=None,config=None):
    config=config or ContextConfig(); issues=Issues(config.max_examples);stats={}
    mid,players,teams=_metadata(metadata)
    if not metadata: issues.add('metadata_unavailable',status='NOT_EVALUATED',impact='CONTEXTUAL')
    types=Counter();subtypes=Counter();periods=Counter();team_counts=Counter();player_counts=Counter()
    coverage={};records=[];seen=set();enums=defaultdict(lambda:defaultdict(set))
    missing_ids=Counter();duplicate_ids=0;temporal=Counter();coordinates=Counter()
    for ordinal,row in csv_rows(path,config,issues,stats):
        typ=row.get('event_type',''); types[typ]+=1; subtypes[(typ,row.get('event_subtype',''))]+=1
        periods[row.get('period','')]+=1;team_counts[row.get('team_id','')]+=1;player_counts[row.get('player_id','')]+=1
        # Include absent documented columns, not just columns present in the header.
        fields=set(stats['columns']) | set(EVENT_REQUIRED) | set(EPV_FIELDS) | set(PRESSURE_FIELDS) | {x+'_id' for x in PRESSURE_FIELDS}
        for field in fields:
            applicable,missing_class=_field_rule(field,typ)
            c=coverage.setdefault((typ,field),dict(event_type=typ,field=field,column_present=field in stats['columns'],
                type_records=0,applicable_records=0,not_applicable_records=0,unknown_applicability_records=0,
                present_applicable=0,missing_applicable=0,expected_structural_missing=0,unexpected_structural_present=0,
                present_unknown=0,missing_unknown=0,missing_class=missing_class))
            c['type_records']+=1; present=bool(row.get(field,''))
            if applicable is True:
                c['applicable_records']+=1;c['present_applicable' if present else 'missing_applicable']+=1
            elif applicable is False:
                c['not_applicable_records']+=1;c['unexpected_structural_present' if present else 'expected_structural_missing']+=1
            else:
                c['unknown_applicability_records']+=1;c['present_unknown' if present else 'missing_unknown']+=1
        rec=_base(row,ordinal,issues)
        rec.update(event_id=row.get('event_id',''),event_type=typ,event_subtype=row.get('event_subtype',''),
            team_id=integer(row.get('team_id')),player_id=integer(row.get('player_id')),
            player_in_possession_id=integer(row.get('player_in_possession_id')),phase_index=integer(row.get('phase_index')))
        for key in EVENT_REQUIRED:
            if not row.get(key): missing_ids[key]+=1;issues.add('missing_required:'+key,example=ordinal)
        if rec['event_id']:
            key=(rec['match_id'],rec['event_id'])
            if key in seen: duplicate_ids+=1;issues.add('duplicate_event_id',example=ordinal)
            seen.add(key)
        if mid is not None and rec['match_id']!=mid: issues.add('match_id_mismatch',status='FAIL',impact='INTEGRITY',example=ordinal)
        for key in ('player_id','player_in_possession_id'):
            pid=rec[key]
            if pid is not None and metadata and pid not in players: issues.add('unknown_'+key,example=ordinal)
            if row.get(key) and pid is None: issues.add('invalid_numeric_id:'+key,example=ordinal)
        if metadata and rec['team_id'] not in teams: issues.add('unknown_team_id',example=ordinal)
        if rec['player_id'] in players and players[rec['player_id']]!=rec['team_id']:
            issues.add('actor_team_mismatch',example=ordinal)
        _category(row,'event_type','event_type_id',EVENT_TYPES,issues,ordinal)
        _category(row,'event_subtype','event_subtype_id',SUBTYPES,issues,ordinal,typ in ('off_ball_run','on_ball_engagement'))
        for prefix,mapping in [('team_in_possession_phase_type',OFFENSIVE),('team_out_of_possession_phase_type',DEFENSIVE)]:
            _category(row,prefix,prefix+'_id',mapping,issues,ordinal)
        for label in stats['columns']:
            if label+'_id' in row and row.get(label) and row.get(label+'_id'):
                enums[label][row[label+'_id']].add(row[label])
        rec['epv_values']={}
        rec['pressure_values']={}
        if typ=='player_possession':
            for field in EPV_FIELDS:
                if row.get(field):
                    value=number(row[field])
                    if value is None: issues.add('invalid_epv_number',example={'row':ordinal,'field':field})
                    else: rec['epv_values'][field]=value
            for field in PRESSURE_FIELDS:
                label=row.get(field,'');code=integer(row.get(field+'_id'))
                mapping=PRESSURE_LABELS if field.startswith('overall_pressure') else DIFFICULTY_LABELS
                _category(row,field,field+'_id',mapping,issues,ordinal)
                if label in mapping and code==mapping[label]: rec['pressure_values'][field]={'label':label,'id':code}
        rec['has_epv']=bool(rec['epv_values'])
        rec['has_pressure']=any(k.startswith('overall_pressure') for k in rec['pressure_values'])
        rec['has_pressure_or_difficulty']=bool(rec['pressure_values'])
        for endpoint in ('start','end'):
            temporal[endpoint+'_frame_available']+=rec['frame_'+endpoint] is not None
            temporal[endpoint+'_time_available']+=rec['time_'+endpoint+'_seconds'] is not None
            coordinates[endpoint+'_xy_valid']+=rec['x_'+endpoint] is not None and rec['y_'+endpoint] is not None
        records.append(rec)
    for row in coverage.values():
        row['availability_fraction']=fraction(row['present_applicable'],row['applicable_records'])
        row['status']='NOT_EVALUATED' if row['unknown_applicability_records'] else 'NOT_APPLICABLE' if not row['applicable_records'] else 'PASS'
        if row['missing_applicable'] and row['missing_class']=='UNEXPECTED_MISSING':
            row['status']='WARNING'
            if row['field'] not in EVENT_REQUIRED:
                issues.add('missing_conditional:'+row['field'],count=row['missing_applicable'],example=row['event_type'])
        elif row['missing_applicable'] and row['missing_class']=='UNKNOWN_MISSING_REASON':
            row['status']='NOT_EVALUATED'
        if row['unexpected_structural_present']:
            issues.add('unexpected_conditional_value',count=row['unexpected_structural_present'],example={'type':row['event_type'],'field':row['field']})
    for label,values in enums.items():
        for code,labels in values.items():
            if len(labels)>1: issues.add('observed_id_label_conflict',example={'field':label,'id':code,'labels':sorted(labels)[:5]})
    stats.update(column_count=len(stats['columns']),missing_identifiers=dict(missing_ids),duplicate_event_ids=duplicate_ids,
        temporal_availability=dict(temporal),coordinate_availability=dict(coordinates))
    return dict(status=issues.status(),statistics=stats,count_exact=stats['complete'],
        by_type=[{'event_type':t,'records':n,'denominator':stats['valid_records']} for t,n in types.items()],
        by_subtype=[dict(event_type=t,event_subtype=s,records=n) for (t,s),n in subtypes.items()],
        distributions={key:[{'value':k,'records':v} for k,v in data.items()] for key,data in
                       [('period',periods),('team',team_counts),('player',player_counts)]},
        field_coverage=list(coverage.values()),issues=issues.result(),events=records)


def analyze_phases(path,metadata=None,config=None):
    config=config or ContextConfig();issues=Issues(config.max_examples);stats={}
    mid,players,teams=_metadata(metadata);records=[];types=Counter();distribution=Counter();seen=set();coverage=Counter()
    if not metadata: issues.add('metadata_unavailable',status='NOT_EVALUATED',impact='CONTEXTUAL')
    for ordinal,row in csv_rows(path,config,issues,stats):
        rec=_base(row,ordinal,issues)
        rec.update(phase_key=ordinal,index=integer(row.get('index')),team_in_possession_id=integer(row.get('team_in_possession_id')),
            offensive_phase=row.get('team_in_possession_phase_type',''),defensive_phase=row.get('team_out_of_possession_phase_type',''))
        rec['team_out_of_possession_id']=next(iter(teams-{rec['team_in_possession_id']})) if len(teams)==2 and rec['team_in_possession_id'] in teams else None
        rec['defending_team_evidence']='INFERRED_OTHER_METADATA_TEAM' if rec['team_out_of_possession_id'] is not None else 'NOT_EVALUATED'
        for field in stats['columns']: coverage[(field,bool(row.get(field)))]+=1
        for field in PHASE_REQUIRED:
            if not row.get(field): issues.add('missing_required:'+field,example=ordinal)
        if mid is not None and rec['match_id']!=mid: issues.add('match_id_mismatch',status='FAIL',impact='INTEGRITY',example=ordinal)
        if metadata and rec['team_in_possession_id'] not in teams: issues.add('unknown_possession_team',example=ordinal)
        key=(rec['match_id'],rec['index'])
        if key in seen: issues.add('repeated_phase_index',example=ordinal)
        seen.add(key)
        for prefix,mapping in [('team_in_possession_phase_type',OFFENSIVE),('team_out_of_possession_phase_type',DEFENSIVE)]:
            _category(row,prefix,prefix+'_id',mapping,issues,ordinal)
        expected=PHASE_PAIRS.get(rec['offensive_phase'])
        if expected is not None and rec['defensive_phase']!=expected: issues.add('incompatible_phase_pair',example=ordinal)
        start,end=rec['frame_start'],rec['frame_end']
        rec['expected_frame_slots']=end-start if start is not None and end is not None and end>=start else None
        rec['frame_duration_seconds']=rec['expected_frame_slots']/config.nominal_fps if rec['expected_frame_slots'] is not None else None
        if rec['expected_frame_slots']==0: issues.add('zero_duration_phase',impact='CONTEXTUAL',example=ordinal)
        if rec['frame_duration_seconds'] is not None and rec['duration_seconds'] is not None and abs(rec['frame_duration_seconds']-rec['duration_seconds'])>0.000001:
            issues.add('phase_duration_reference_difference',impact='CONTEXTUAL',example=ordinal)
        for role,label in [('offensive',rec['offensive_phase']),('defensive',rec['defensive_phase'])]: types[(role,label)]+=1
        distribution[(rec['period'],rec['team_in_possession_id'])]+=1
        records.append(rec)
    from .contextual_sync import PhaseIndex
    index=PhaseIndex(records,config,integer((metadata or {}).get('id')))
    issues.rows.update(index.issues.rows)
    stats['column_count']=len(stats['columns'])
    return dict(status=issues.status(),statistics=stats,count_exact=stats['complete'],phases=records,
        by_type=[dict(role=role,phase_type=t,phases=n,denominator=stats['valid_records']) for (role,t),n in types.items()],
        distributions=[dict(period=p,team_in_possession_id=t,phases=n) for (p,t),n in distribution.items()],
        field_coverage=[dict(field=f,present=coverage[(f,True)],missing=coverage[(f,False)],denominator=stats['valid_records']) for f in stats['columns']],
        interval_segments=index.segment_summary(metadata or {}),issues=issues.result())
