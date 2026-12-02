from copy import deepcopy
from dataclasses import asdict,replace
import hashlib
import json
from pathlib import Path
from unittest.mock import patch
import pytest
from streamlit.testing.v1 import AppTest
from test_breakdown_runtime import breakdown_inputs,prepared
from test_recovery_runtime import configured
from defensive_intelligence.intelligence_contracts import *
from defensive_intelligence.intelligence_resolver import EvidenceResolver,compatibility,implementation
from defensive_intelligence.intelligence_projections import matrix_points,recovery_fingerprint
from defensive_intelligence.intelligence_moments import build_moments,integrated_timeline,filter_moments
from defensive_intelligence.intelligence_graphics import anatomy_figure,fingerprint_rows
from defensive_intelligence.intelligence_exports import export_episode
from defensive_intelligence.episode_runtime import digest
from defensive_intelligence.recovery_contracts import RecoveryConfig


@pytest.fixture
def inputs(breakdown_inputs):
    service,parent,selection=configured(breakdown_inputs)
    recovery=service.analyze(parent['cache_key'],[c['candidate_id'] for c in parent['candidates']],RecoveryConfig(),selection)
    req=EpisodeRequest(asdict(selection),parent['analyzed_team'])
    resolver=EvidenceResolver(service.root,service.shape.sources)
    return resolver,req,parent,recovery,service


@pytest.mark.parametrize('change,expected',[
    ({'team':99},INCOMPATIBLE),({'selection':{'period':2}},INCOMPATIBLE),
    ({'selection':{'match_id':'other'}},INCOMPATIBLE),({'selection':{'seconds_after':1}},PARTIAL),
    ({'selection':{'phase_id':None}},PARTIAL),({'selection':{'frame_domain':'pose'}},PARTIAL),
    ({'selection':{'start_frame':21}},INCOMPATIBLE),({'configuration':{'population':'full_team'}},INCOMPATIBLE),
    ({'implementation':{}},INCOMPATIBLE),({'sources':{'tracking':{'sha256':'wrong'}}},INCOMPATIBLE)])
def test_compatibility_dimensions(inputs,change,expected):
    resolver,req,parent,_,_=inputs;i=deepcopy(parent['identity'])
    for key,value in change.items():
        if key in ('selection','configuration'):i[key].update(value)
        else:i[key]=value
    assert compatibility('breakdown',i,req,resolver.sources)['status']==expected


def test_config_parent_and_empty_nonintersecting_interval(inputs):
    r,q,b,_,_=inputs
    assert compatibility('breakdown',b['identity'],replace(q,configurations={'breakdown':{}}),r.sources)['status']==INCOMPATIBLE
    assert compatibility('breakdown',b['identity'],replace(q,parents={'shape':'wrong'}),r.sources)['status']==INCOMPATIBLE
    i=deepcopy(b['identity']);i['selection'].update(start_timestamp='01:00',end_timestamp='01:02')
    assert compatibility('breakdown',i,q,r.sources)['status']==INCOMPATIBLE


def test_manifest_inventory_is_lazy_and_explicit_load_reuses(inputs):
    r,q,b,_,service=inputs
    with patch.object(r,'raw',wraps=r.raw) as raw, patch.object(service.shape.xy.index,'read',side_effect=AssertionError('Original read')):
        assert r.inventory('breakdown',q)
        assert raw.call_count==0
        ref=r.resolve('breakdown',b['cache_key'],q)
        assert ref['status']==COMPATIBLE
        assert r.resolve('breakdown',b['cache_key'],q) is ref and raw.call_count==1
        assert r.release()==1


def test_payload_corruption_parent_and_unknown_refs(inputs):
    r,q,b,c,_=inputs
    assert r.resolve('shape',None,q)['status']==MISSING
    assert r.resolve('shape','../escape',q)['status']==INCOMPATIBLE
    parent=r.folder('shape',b['shape_identity'])/'analysis.json';parent.write_bytes(parent.read_bytes()+b' ')
    assert r.resolve('recovery',c['cache_key'],q)['status']==INCOMPATIBLE


def test_parent_child_identity_tamper_even_with_valid_checksums(inputs):
    r,q,_,c,_=inputs;i=deepcopy(c['identity']);i['parent_identity']['team']=999;key=digest(i)
    folder=r.folder('recovery',key);folder.mkdir();data=dict(c,identity=i,cache_key=key)
    raw=json.dumps(data).encode();(folder/'analysis.json').write_bytes(raw)
    (folder/'manifest.json').write_text(json.dumps(dict(complete=True,identity=i,sha256=hashlib.sha256(raw).hexdigest())))
    assert 'Parent/child' in r.resolve('recovery',key,q)['reasons'][0]


def test_no_candidate_does_not_invent_recovery(inputs):
    r,q,b,_,service=inputs;c=service.analyze(b['cache_key'],[],RecoveryConfig(),q.selection)
    ref=r.resolve('recovery',c['cache_key'],q)
    assert ref['status']==NOT_APPLICABLE and ref['projection']['moments']==[]


def test_key_moments_and_period_filter(inputs):
    r,q,b,c,service=inputs;e={k:r.resolve(k,v,q) for k,v in [('breakdown',b['cache_key']),('recovery',c['cache_key'])]}
    rows=build_moments(q,service.shape.data['episodes'],e)
    assert any(x['origin']=='Official' for x in rows)
    assert any(x['kind']=='Candidate onset' for x in rows)
    assert filter_moments(rows,period=2)==[]
    assert all(x['kind']=='Candidate onset' for x in filter_moments(rows,kinds=['Candidate onset']))
    assert len({x['moment_id'] for x in rows})==len(rows)


def test_timeline_marker_only_no_interpolation_and_domain_identity(inputs):
    r,q,b,_,_=inputs;e={'breakdown':r.resolve('breakdown',b['cache_key'],q)}
    rows=integrated_timeline(e,build_moments(q,[],e),q)
    fig=anatomy_figure(rows,['Breakdown candidates','Candidate moments'])
    assert all(t.mode=='markers' for t in fig.data)
    assert all(r['frame_domain']=='xy' and r['period']==q.selection['period'] for r in rows)


def test_event_fields_are_not_propagated_between_endpoints(inputs):
    _,q,_,_,_=inputs
    from defensive_intelligence.intelligence_contracts import bounds
    lo,_=bounds(q.selection)
    base=dict(frame_domain='xy',frame=1,period=q.selection['period'],provenance='source',origin='Official',uncertain=False,
        delivered_fields={'epv_start':.2,'epv_end':.7,'pressure':'high'},moment_id='event')
    moments=[dict(base,kind='Dynamic event start',clock_us=lo),dict(base,kind='Dynamic event end',clock_us=lo+100000)]
    rows=[r for r in integrated_timeline({},moments,q) if r['layer']=='EPV and pressure observations']
    assert [(r['metric'],r['clock_us']) for r in rows]==[('epv_start',lo),('pressure',lo),('epv_end',lo+100000)]


def test_fingerprint_unbounded_values_and_individual_timing(inputs):
    _,q,_,c,_=inputs;d=deepcopy(c);cand=d['candidates'][0]
    if len(cand['metrics'])>=2:
        cand['metrics'][0]['proportion']=-23.;cand['metrics'][1]['proportion']=145.
    fp=recovery_fingerprint(d,q);rows=fingerprint_rows(fp)
    assert any(r['proportion']==-23 for r in rows) and any(r['proportion']==145 for r in rows)
    item=fp[0];i=cand['indicator_results'][item['indicator']]['first_return_index']
    assert item['reference']==cand['reference']['metrics'][item['indicator']]
    expected=next((x for x in cand['timeline'] if x['frame_index']==i),None)
    assert item['individual_first_return']==(expected and {k:expected[k] for k in ('frame','clock_us','period')})
    cand['indicator_results']={};fp=recovery_fingerprint(d,q)
    assert all(f['individual_first_return'] is None for f in fp)


@pytest.mark.parametrize('field,value',[('anchor',{'other':True}),('players',(999,)),('candidate_id','foreign')])
def test_readiness_anchor_players_candidate_compatibility(inputs,field,value):
    r,q,b,_,_=inputs
    i=dict(version='1.0.0',selection=q.selection,team_id=q.team_id,sources=r.sources,configuration={},
        implementation=implementation('readiness'),players=[1],anchor={'candidate_id':'candidate-a','origin_identity':b['cache_key']})
    assert compatibility('readiness',i,replace(q,**{field:value}),r.sources)['status']==INCOMPATIBLE


def test_unknown_candidate_does_not_become_empty_compatible_analysis(inputs):
    r,q,b,_,_=inputs
    assert r.resolve('breakdown',b['cache_key'],replace(q,candidate_id='foreign'))['status']==INCOMPATIBLE


def test_fingerprint_distinct_candidates_never_share_category(inputs):
    from defensive_intelligence.intelligence_graphics import fingerprint_figure
    _,q,_,c,_=inputs;fp=recovery_fingerprint(c,q)
    other=deepcopy(fp[0]);other['candidate_id']='second-candidate'
    fig=fingerprint_figure([fp[0],other],'Recovery Magnitude')
    assert len(set(fig.data[0].x))==2


def matrix_fixture():
    return dict(player_id=1,name='Player',source_key='hash',anchor={'period':1,'clock_us':1000000},target='ball',
        angular={d:dict(prior_mean=30,prior_to_post_displacement=20,relative_mean=-15,relative_absolute=15,relative_coverage=1,minimum_coverage=.8,coverage=1,status='EVALUABLE') for d in ('axial','directional')},
        movement=dict(state='MOVEMENT_CHANGE_OBSERVED',preexisting_movement=True,censoring=[],seconds_to_confirmation=.5,
            seconds_to_observed_change=.2,seconds_to_confirmed_change_start=.3,post=dict(net_displacement_m=2,median_speed_mps=1)))


@pytest.mark.parametrize('domain',['axial','directional'])
@pytest.mark.parametrize('reference',['post_displacement','pitch_axis','ball','opponent'])
def test_readiness_domains_targets_and_player_identity(domain,reference):
    points=matrix_points([matrix_fixture()],domain,reference)
    assert points[0]['plot_eligible']==(reference!='opponent')
    assert points[0]['player_id']==1 and points[0]['domain']==domain and points[0]['preexisting_movement']


@pytest.mark.parametrize('state',['MOVEMENT_ALREADY_STARTED','CENSORED','NOT_EVALUATED','CHANGE_NOT_OBSERVED_WITHIN_WINDOW'])
def test_matrix_missing_time_not_zero_and_censor_visible(state):
    r=matrix_fixture();r['movement'].update(state=state,seconds_to_confirmation=None,censoring=['AUTHORIZED_SELECTION_END'])
    p=matrix_points([r])[0]
    assert p['y'] is None and not p['plot_eligible'] and p['state']==state and p['censoring']


def test_axial_directional_cannot_be_pooled():
    with pytest.raises(ValueError):matrix_points([matrix_fixture()],domain='mixed')


def test_sparse_target_is_not_repaired_by_good_orientation_coverage():
    row=matrix_fixture();row['angular']['axial']['relative_coverage']=.2
    point=matrix_points([row],reference='ball')[0]
    assert not point['plot_eligible'] and 'Insufficient prior relative-target coverage' in point['reasons']


def test_compact_contract_exports_manifest_and_portability(inputs,tmp_path,monkeypatch):
    r,q,b,c,service=inputs;e={k:r.resolve(k,v,q) for k,v in [('shape',b['shape_identity']),('breakdown',b['cache_key']),('recovery',c['cache_key'])]}
    contract=integrated_contract(q,e);assert all('projection' not in ref and 'timeline' not in ref for ref in contract['results'].values())
    moments=build_moments(q,service.shape.data['episodes'],e);timeline=integrated_timeline(e,moments,q)
    elsewhere=tmp_path/'different cwd';elsewhere.mkdir();monkeypatch.chdir(elsewhere)
    folder=export_episode(r.root,contract,timeline,moments,e)
    receipt=json.loads((folder/'manifest.json').read_text())
    assert len(receipt['files'])==11
    for name,entry in receipt['files'].items():assert hashlib.sha256((folder/name).read_bytes()).hexdigest()==entry['sha256']
    assert str(r.root) not in (folder/'defensive-episode-summary.json').read_text()


def test_restore_navigation_preserves_presentation(inputs):
    from defensive_intelligence.intelligence_navigation import restore
    _,q,_,_,_=inputs;state={'_intelligence':{q.selection['match_id']:{'request':q,'player_id':9,'cursor':{'clock_us':1}}}}
    restore(state,q.selection['match_id'])
    assert state['_episode_selections'][q.selection['match_id']]==q.selection
    assert state['_intelligence'][q.selection['match_id']]['player_id']==9


def test_contract_keeps_censoring_quality_and_uncertainty(inputs):
    r,q,b,c,_=inputs
    evidence={e:r.resolve(e,k,q) for e,k in [('breakdown',b['cache_key']),('recovery',c['cache_key'])]}
    contract=integrated_contract(q,evidence)
    assert contract['official_episode']['phase_id']==q.selection['phase_id']
    recovery=contract['observation_evidence']['recovery']
    assert recovery['candidates'][0]['summary']==c['candidates'][0]['summary']
    assert recovery['quality_observations']>0
    assert 'timeline' not in recovery and 'quality' not in recovery


@pytest.mark.parametrize('target',['shape','breakdown','recovery','readiness'])
def test_missing_engine_opens_without_loading_or_calculating(inputs,monkeypatch,target):
    import streamlit as st
    from defensive_intelligence.intelligence_navigation import navigate
    r,q,_,_,service=inputs;mid=q.selection['match_id']
    state={'_intelligence':{mid:dict(request=q,resolver=r,shape=service.shape,evidence={})}}
    monkeypatch.setattr(st,'session_state',state)
    with patch.object(r,'raw',side_effect=AssertionError('No result may load')):
        navigate(mid,target,{}, {},r.root)
    assert state['_requested_defensive_'+target]
    assert state['_episode_selections'][mid]==q.selection


def test_streamlit_views_and_lazy_execution(inputs):
    r,q,b,c,service=inputs
    def app():
        import streamlit as st
        from defensive_intelligence.intelligence_ui import render_intelligence
        render_intelligence('11',{}, {},st.session_state['root'])
    at=AppTest.from_function(app,default_timeout=30)
    at.session_state['root']=r.root;at.session_state['_episode_selections']={'11':q.selection}
    e={k:r.resolve(k,v,q) for k,v in [('shape',b['shape_identity']),('breakdown',b['cache_key']),('recovery',c['cache_key'])]}
    moments=build_moments(q,service.shape.data['episodes'],e)
    at.session_state['_intelligence']={'11':dict(shape=service.shape,resolver=r,source_stamps={},request=q,evidence=e,
        timeline=integrated_timeline(e,moments,q),moments=moments,official=None,measurements=[],inventory=None)}
    with patch.object(r,'raw',side_effect=AssertionError('Unexpected derivative reload')),patch.object(service.shape,'analyze',side_effect=AssertionError('Unexpected analysis')):
        at.run();assert not at.exception
        for view in ('Shape','Breakdown','Recovery','Readiness','Observation Quality & Provenance','Overview'):
            at.segmented_control(key='intelligence_view_11').set_value(view).run();assert not at.exception
        next(x for x in at.button if x.key=='intelligence_export').click().run();assert not at.exception
