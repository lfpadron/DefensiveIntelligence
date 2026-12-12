"""Explicit Body Pose workflow and aggregate quality schematic, never a real pose."""
from .navigation_labels import section_label
import json
import os
from pathlib import Path
import altair as alt
import pandas as pd
from .ui_state import persistent_streamlit as st
from .catalog import local_path
from .match_ui import selected_match_id
from .pose_contracts import PoseConfig,SKELETON
from .pose_download import resolve_pose,download_pose
from .pose_pipeline import run_pose,save_pose,load_saved_pose,TABLES,SUMMARIES

# Arbitrary drawing units. These are not source/player coordinates.
SCHEMATIC={'nose':(0,9.7),'neck':(0,8.6),'lEye':(-.25,9.9),'rEye':(.25,9.9),
    'lEar':(-.6,9.65),'rEar':(.6,9.65),'lShoulder':(-1.2,8.2),'rShoulder':(1.2,8.2),
    'lElbow':(-1.8,6.8),'rElbow':(1.8,6.8),'lWrist':(-2.15,5.5),'rWrist':(2.15,5.5),
    'lThumb':(-1.95,5.05),'rThumb':(1.95,5.05),'lPinky':(-2.45,4.95),'rPinky':(2.45,4.95),
    'midHip':(0,5.5),'lHip':(-.7,5.3),'rHip':(.7,5.3),'lKnee':(-.85,3.3),'rKnee':(.85,3.3),
    'lAnkle':(-.95,1.15),'rAnkle':(.95,1.15),'lHeel':(-.7,.65),'rHeel':(.7,.65),
    'lBigToe':(-1.15,.2),'rBigToe':(1.15,.2),'lSmallToe':(-1.65,.4),'rSmallToe':(1.65,.4)}


def _table(rows):
    table=pd.DataFrame(rows)
    if 'period' in table:table['period']=table['period'].astype('string')
    for col in table:
        if table[col].map(lambda x:isinstance(x,(dict,list,tuple))).any():
            table[col]=table[col].map(lambda x:json.dumps(x,ensure_ascii=False) if isinstance(x,(dict,list,tuple)) else x)
    st.dataframe(table,hide_index=True,width='stretch')


def _skeleton(bundle):
    st.write('Joint quality — aggregate schematic, not a real player pose')
    metric=st.selectbox('Skeleton quality metric',['Availability','Median estimated error','P90 estimated error','Within error scenario'])
    threshold=st.selectbox('Skeleton error scenario (cm)',bundle['configuration']['error_thresholds_cm'])
    nodes=[]
    for r in bundle['quality']['by_joint']:
        err=r['error_cm']
        value=r['valid_detected_fraction'] if metric=='Availability' else err['median'] if metric=='Median estimated error' else err['p90'] if metric=='P90 estimated error' else next(x['fraction'] for x in err['thresholds'] if x['threshold']==threshold)
        x,y=SCHEMATIC[r['joint']];nodes.append(dict(joint=r['joint'],x=x,y=y,value=value,detected_denominator=r['expected_detected_observations']))
    edges=[dict(x=SCHEMATIC[a][0],y=SCHEMATIC[a][1],x2=SCHEMATIC[b][0],y2=SCHEMATIC[b][1]) for a,b in SKELETON]
    line=alt.Chart(pd.DataFrame(edges)).mark_rule(color='#999999',strokeWidth=3).encode(x=alt.X('x:Q',axis=None),x2='x2:Q',y=alt.Y('y:Q',axis=None),y2='y2:Q')
    is_error=metric in ('Median estimated error','P90 estimated error')
    scale=alt.Scale(scheme='viridis') if is_error else alt.Scale(scheme='viridis',domain=[0,1])
    points=alt.Chart(pd.DataFrame(nodes)).mark_circle(size=200).encode(x='x:Q',y='y:Q',color=alt.Color('value:Q',scale=scale,title='cm' if is_error else 'fraction'),tooltip=['joint:N','value:Q','detected_denominator:Q'])
    st.altair_chart((line+points).properties(height=480),width='stretch')
    st.caption('Arbitrary drawing units. Quantiles are approximate; exact counts, means and threshold proportions are retained. No orientation, gaze or player height is inferred.')


def render_pose(manifest,tree,root):
    st.subheader(section_label('F1.4', '6 · Body Pose Quality'))
    st.caption('25 Hz pose · 10 Hz XY · exact integer-grid comparison. Eligibility stays Unverified.')
    mid=selected_match_id()
    if mid is None:
        st.info('Please select a match.')
        return
    sample=local_path(mid,'pose_sample',manifest,root);full=local_path(mid,'pose',manifest,root)
    entry=manifest.get('matches',{}).get(mid,{})
    expected=manifest.get('files',{}).get(entry.get('file'),{})
    _table([dict(source=name,local=bool(p and p.is_file()),bytes=p.stat().st_size if p and p.is_file() else None) for name,p in [('sample',sample),('full',full)]])
    st.caption('Presence is not an integrity certificate. Analyze to verify originals; saved reports show the validation recorded at that time.')
    scope=st.selectbox('Body Pose source',['sample','full'])
    allowed={x.strip() for x in os.environ.get('DI_POSE_MATCH_IDS','').split(',') if x.strip()}
    approved=st.session_state.get('pose_sample_approved',{}).get(mid,False)
    if full is not None and not full.is_file():
        st.write(f"Full ZIP expected size: {expected.get('size_bytes','unknown')} bytes.")
        if st.button('Prepare Body Pose download',disabled=mid not in allowed or not approved):
            try:st.session_state['pose_prepared']=(mid,resolve_pose(mid,manifest,tree))
            except Exception as exc:st.error(f'Pose preparation failed: {exc}')
        prepared=st.session_state.get('pose_prepared')
        if prepared and prepared[0]==mid:
            st.json(prepared[1],expanded=False)
            confirmed=st.checkbox('I confirm this full Body Pose ZIP download',
                                  key=f"confirm_pose_{mid}_{prepared[1]['revision']}_{prepared[1]['expected']['sha256']}")
            if st.button('Download confirmed Body Pose',disabled=not confirmed or not approved or mid not in allowed):
                bar=st.progress(0.0,text='Downloading confirmed ZIP...')
                try:
                    download_pose(mid,manifest,tree,root,allowed_match_ids=allowed,confirmed=confirmed,prepared=prepared[1],progress=lambda stage,n,total:bar.progress(min(n/max(total,1),1.0),text=stage))
                    st.rerun()
                except Exception as exc:st.error(f'Pose download failed; no unverified original accepted: {exc}')
                finally:bar.empty()
        st.caption('Download requires DI_POSE_MATCH_IDS, successful sample analysis in this session, source preparation and confirmation.')
    bins=st.selectbox('Body Pose bin size (seconds)',[1,5,10],index=1)
    threshold_text=st.text_input('Body Pose error scenarios (cm, comma-separated)','10,20,40')
    change=st.number_input('Segment length change review threshold (m)',min_value=0.0,value=.2,step=.05)
    path=sample if scope=='sample' else full
    ready=bool(path and path.is_file() and all(local_path(mid,k,manifest,root).is_file() for k in ('match','tracking','events','phases')))
    if st.button('Analyze Body Pose quality',disabled=not ready,type='primary'):
        bar=st.progress(0.0,text='Verifying local originals...')
        try:
            config=PoseConfig(bin_seconds=bins,error_thresholds_cm=tuple(float(x) for x in threshold_text.split(',')),segment_change_review_m=change)
            def progress(stage,n,total):bar.progress(min(n/total,1.0) if total else 0.0,text=f'{stage}: {n:,} bytes')
            bundle=run_pose(mid,manifest,tree,root,scope=scope,config=config,progress=progress)
            folder=save_pose(bundle,root);st.session_state['pose_quality']=(mid,scope,bundle,str(folder))
            if scope=='sample':
                gates=dict(st.session_state.get('pose_sample_approved',{}));gates[mid]=bundle['stage_a']['approved'];st.session_state['pose_sample_approved']=gates
                st.rerun()
        except Exception as exc:st.error(f'Pose analysis failed: {exc}')
        finally:bar.empty()
    if st.button('Load saved Body Pose report'):
        try:
            bundle,folder=load_saved_pose(mid,scope,root);st.session_state['pose_quality']=(mid,scope,bundle,str(folder))
        except Exception as exc:st.info(f'No verified saved report loaded: {exc}')
    previous=st.session_state.get('pose_quality')
    if not previous or previous[:2]!=(mid,scope):return
    bundle=previous[2];q=bundle['quality'];folder=Path(previous[3]);counts=q['counts']
    st.caption(f"Saved {bundle['scope']} analysis: {bundle['analyzed_at_utc']}. Settings apply only on the next analysis; filters never rescan.")
    a,b,c,d=st.columns(4);a.metric('Body Pose quality status',bundle['status']);b.metric('Body Pose frame records',counts.get('frame_records',0));c.metric('Body Pose joint observations',counts.get('joint_entries_raw',0));d.metric('Body Pose unique players',q['unique_players'])
    with st.expander(section_label('F1.4.1')):st.json({'inputs':bundle['inputs'],'stage_a':bundle['stage_a'],'archive':q['archive'],'crc':q['crc_status']},expanded=False)
    _skeleton(bundle)
    _table([dict(joint=r['joint'],expected_detected=r['expected_detected_observations'],
        available_xyz=r.get('xyz_valid',0),valid_detected_fraction=r['valid_detected_fraction'],
        error_observations=r['error_cm']['count'],mean_error_cm=r['error_cm']['mean'],
        approximate_median_cm=r['error_cm']['median'],approximate_p90_cm=r['error_cm']['p90'],
        approximate_p95_cm=r['error_cm']['p95']) for r in q['by_joint']])
    st.write('Player and team coverage');_table(q['by_player'])
    players=pd.DataFrame(q['by_player'])
    if not players.empty:
        fields=[f for f in ('player_observations','detected','extrapolated','with_joints','without_joints','shoulders_available_observations','hips_available_observations','head_available_observations') if f in players]
        _table(players.groupby('team_id',dropna=False)[fields].sum().reset_index().to_dict('records'))
    st.write('Temporal coverage');_table(q['by_period']);timeline=pd.DataFrame(q['timeline'])
    if not timeline.empty:
        period=st.selectbox('Body Pose period',sorted(timeline['period'].unique().tolist()))
        visible=timeline[timeline['period']==period].copy();lo=float(visible['bin_start_seconds'].min());hi=float((visible['bin_start_seconds']+visible['bin_seconds']).max())
        window=st.slider('Body Pose time window (match-clock seconds)',min_value=lo,max_value=hi,value=(lo,hi),step=.1,key=f'pose_window_{mid}_{scope}_{period}_{bundle["analyzed_at_utc"]}')
        visible=visible[(visible['bin_start_seconds']+visible['bin_seconds']>window[0]) & (visible['bin_start_seconds']<=window[1])]
        st.altair_chart(alt.Chart(visible).mark_line(point=True).encode(x='bin_start_seconds:Q',y=alt.Y('detected_pose_fraction:Q',scale=alt.Scale(domain=[0,1])),tooltip=['bin_start_seconds:Q','detected_pose_fraction:Q','frames:Q']),width='stretch');_table(visible.to_dict('records'))
    with st.expander(section_label('F1.4.2')):
        st.json(q['sync']['counts']);_table(q['sync']['by_period']);_table(q['sync']['by_player']);_table(q['sync']['xy_differences'])
    with st.expander(section_label('F1.4.3')):
        from .guided_ui import sample_phase_note
        note = sample_phase_note(bundle)
        if note: st.info(note)
        st.caption('Paired roles count once. Event denominators use endpoints within this file extent. No OBE coordinates are used.')
        _table(q['by_phase']);_table(q['by_team_phase']);_table(q['contextual_coverage'])
    with st.expander(section_label('F1.4.4')):_table(q['anatomy']);_table(q['issues']);st.json(bundle['performance'],expanded=False)
    st.caption(f'External derived reports: {folder}')
    for name in [*SUMMARIES,*TABLES]:st.download_button('Export '+name,(folder/name).read_bytes(),file_name=name,mime='application/json' if name.endswith('.json') else 'text/csv')
