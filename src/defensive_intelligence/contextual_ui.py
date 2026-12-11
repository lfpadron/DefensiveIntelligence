"""Contextual Timeline Explorer: explicit scans, cheap view-only filters."""
from .navigation_labels import section_label
import json
import os
import altair as alt
import pandas as pd
from .ui_state import persistent_streamlit as st
from .catalog import local_path
from .match_ui import selected_match_id
from .download import download_asset
from .contextual_contracts import ContextConfig,fraction
from .contextual_pipeline import run_contextual,save_contextual,summary_json,table_csv,SUMMARIES,TABLES


def _issues(rows):
    frame=pd.DataFrame(rows)
    if 'examples' in frame:frame['examples']=frame['examples'].map(lambda x:json.dumps(x,ensure_ascii=False))
    st.dataframe(frame,hide_index=True)


def render_contextual(manifest,tree,root):
    st.subheader(section_label('F1.3', '5 · Contextual Data Quality'))
    st.caption('Match + period + frame. Phase gaps and missing conditional metrics are not automatically data loss. Eligibility is unchanged.')
    mid=selected_match_id()
    if mid is None:
        st.info('Please select a match.')
        return
    paths={k:local_path(mid,k,manifest,root) for k in ('match','tracking','events','phases')}
    st.dataframe(pd.DataFrame([{'dataset':k,'local':p.is_file(),'bytes':p.stat().st_size if p.is_file() else None,
        'integrity':'Not evaluated in this table; press Analyze for verification'} for k,p in paths.items()]),hide_index=True)
    allowed={x.strip() for x in os.environ.get('DI_CONTEXT_MATCH_IDS','').split(',') if x.strip()}
    if not paths['events'].is_file():
        confirmed=st.checkbox('Confirm downloading the Dynamic Events CSV for this match',disabled=mid not in allowed,
                              key=f'confirm_events_{mid}')
        if st.button('Download contextual events CSV',disabled=not confirmed or mid not in allowed):
            try:
                download_asset(mid,'events',manifest,root,tree=tree);st.rerun()
            except Exception as exc:st.error(f'Events download failed: {exc}')
        st.caption('Only explicitly authorized matches in DI_CONTEXT_MATCH_IDS can use this download control. Reuse existing tracking and phases.')
    bins=st.selectbox('Contextual bin size (seconds)',[1,5,10],index=1)
    tolerance=st.number_input('Contextual matching tolerance (seconds)',min_value=0.0,max_value=5.0,value=0.0,step=0.05)
    anchor=st.selectbox('Event endpoint for cohort percentages',['start','end'])
    thresholds=st.multiselect('Transition coverage scenarios',[0.25,0.5,0.75,0.9,0.95,1.0],default=[0.5,0.75,0.9,0.95,1.0])
    available=all(p.is_file() for p in paths.values())
    if st.button('Analyze contextual quality',type='primary',disabled=not available or not thresholds):
        bar=st.progress(0.0,text='Validating sources and streaming tracking...')
        try:
            config=ContextConfig(bin_seconds=bins,tolerance_seconds=tolerance,event_anchor=anchor,coverage_thresholds=tuple(thresholds))
            bundle=run_contextual(mid,manifest,tree,root,config,progress=lambda n,total:bar.progress(min(n/max(total,1),1.0)))
            folder=save_contextual(bundle,root);st.session_state['contextual_quality']=(mid,bundle,str(folder))
        except Exception as exc:st.error(f'Contextual analysis failed: {exc}')
        finally:bar.empty()
    previous=st.session_state.get('contextual_quality')
    if not previous or previous[0]!=mid:return
    bundle=previous[1];events=bundle['events'];phases=bundle['phases'];sync=bundle['sync']
    st.caption(f"Saved analysis: {bundle['analyzed_at_utc']} · tolerance {bundle['configuration']['tolerance_seconds']} s · anchor {bundle['configuration']['event_anchor']}. Analysis settings apply only on the next button press.")
    a,b,c=st.columns(3);a.metric('Contextual quality status',bundle['status'])
    b.metric('Dynamic event records',events['statistics']['total_records']);c.metric('Phase records',phases['statistics']['total_records'])
    with st.expander(section_label('F1.3.1')):
        st.json(bundle['inputs'],expanded=False)
    with st.expander(section_label('F1.3.2')):
        st.dataframe(pd.DataFrame(events['by_type']),hide_index=True)
        st.dataframe(pd.DataFrame(events['by_subtype']),hide_index=True)
        for name,rows in events['distributions'].items():
            st.write(f'Events by {name}');st.dataframe(pd.DataFrame(rows),hide_index=True)
        st.write('Field coverage by type: applicable denominators, expected structural absence and unknown reasons')
        st.dataframe(pd.DataFrame(events['field_coverage']),hide_index=True);_issues(events['issues'])
    with st.expander(section_label('F1.3.3')):
        st.dataframe(pd.DataFrame(phases['by_type']),hide_index=True)
        st.dataframe(pd.DataFrame(phases['distributions']),hide_index=True)
        st.dataframe(pd.DataFrame(phases['field_coverage']),hide_index=True)
        st.dataframe(pd.DataFrame(phases['interval_segments']),hide_index=True);_issues(phases['issues'])
    st.write('Synchronization and conditional cohorts')
    st.caption('Spatial differences follow the documented possession-direction transform; engagement-event orientation remains unresolved. Frame/clock conflicts are excluded from spatial comparisons.')
    for rows in (sync['by_period'],sync['by_team_period']):
        table=pd.DataFrame(rows)
        if 'period' in table:table['period']=table['period'].astype('string')
        st.dataframe(table,hide_index=True)
    st.dataframe(pd.DataFrame(sync['cohorts']),hide_index=True)
    st.json({'event_matches':sync['event_match_counts'],'empty_frame_equivalence':sync['empty_frame_equivalence'],
             'observed_time_differences':sync['observed_time_differences'],'observed_spatial_differences':sync['observed_spatial_differences']},expanded=False)
    st.write('Defensive transition coverage scenarios — no scientific sufficiency threshold selected')
    st.dataframe(pd.DataFrame(sync['transition_scenarios']),hide_index=True)
    st.dataframe(pd.DataFrame([p for p in sync['by_phase'] if p['defensive_phase']=='defending_transition']),hide_index=True)
    st.write('Contextual Timeline Explorer')
    st.caption('Event markers show availability of any delivered EPV/pressure field in that event, not a continuous or endpoint-specific value.')
    timeline=pd.DataFrame(sync['timeline'])
    if not timeline.empty:
        period=st.selectbox('Contextual period',sorted(timeline['period'].unique().tolist()))
        visible=timeline[timeline['period']==period].copy()
        lower=float(visible['bin_start_seconds'].min());upper=float((visible['bin_start_seconds']+visible['bin_seconds']).max())
        window=st.slider('Contextual time window (match-clock seconds)',min_value=lower,max_value=upper,
                         value=(lower,upper),step=0.1,key=f"context_window_{mid}_{period}_{bundle['analyzed_at_utc']}")
        visible=visible[(visible['bin_start_seconds']+visible['bin_seconds']>window[0]) & (visible['bin_start_seconds']<=window[1])].copy()
        visible['ball_fraction']=visible['ball_xy_frames']/visible['frames']
        visible['player_fraction']=visible['any_player_xy_frames']/visible['frames']
        domain=alt.Scale(domain=list(window))
        st.caption('Tracking proportion uses nominal bin duration × frame rate; partial edge bins do not imply data loss. Other availability proportions use observed frames.')
        quality=alt.Chart(visible).transform_fold(['observed_tracking_fraction','player_fraction','ball_fraction','detected_fraction','extrapolated_fraction'],as_=['measure','fraction']).mark_line(point=True).encode(
            x=alt.X('bin_start_seconds:Q',scale=domain,title='Match clock (s)'),y=alt.Y('fraction:Q',scale=alt.Scale(domain=[0,1])),color='measure:N',
            tooltip=['bin_start_seconds:Q','measure:N','fraction:Q','frames:Q','player_observations:Q']).properties(height=170,title='Binned availability and detection proportions')
        phase_lanes=[]
        for p in sync['by_phase']:
            if p['period']!=period or p['time_start_seconds'] is None or p['time_end_seconds'] is None:continue
            if p['time_end_seconds']<window[0] or p['time_start_seconds']>window[1]:continue
            for role,label in [('Offensive',p['offensive_phase']),('Defensive',p['defensive_phase'])]:
                phase_lanes.append(dict(start=max(window[0],p['time_start_seconds']),end=min(window[1],p['time_end_seconds']),role=role,phase=label,index=p['index']))
        charts=[quality]
        if phase_lanes:
            charts.append(alt.Chart(pd.DataFrame(phase_lanes)).mark_bar().encode(x=alt.X('start:Q',scale=domain),x2='end:Q',y='role:N',color='phase:N',tooltip=['phase:N','index:Q','start:Q','end:Q']).properties(height=80,title='Paired phase intervals [start,end)'))
        possession=[]
        for _,r in visible.iterrows():
            for group,count in r['possession_groups'].items():
                possession.append(dict(start=r['bin_start_seconds'],end=r['bin_start_seconds']+r['bin_seconds'],group=group,fraction=fraction(count,r['frames']),frame_count=count,denominator=r['frames']))
        if possession:
            charts.append(alt.Chart(pd.DataFrame(possession)).mark_rect().encode(x=alt.X('start:Q',scale=domain),x2='end:Q',y='group:N',color='group:N',opacity=alt.Opacity('fraction:Q',scale=alt.Scale(domain=[0,1])),tooltip=['group:N','frame_count:Q','denominator:Q','fraction:Q']).properties(height=90,title='Observed possession availability'))
        points=[dict(time=r['reference_time_seconds'],event_type=r['event_type'],event_id=r['event_id'],
            availability='EPV + pressure' if r['has_epv'] and r['has_pressure'] else 'EPV' if r['has_epv'] else 'Pressure' if r['has_pressure'] else 'Neither',
            epv=r['epv_values'].get('possession_epv_total'),match_status=r['match_status'],phase_status=r['phase_status'])
            for r in sync['event_associations'] if r['period']==period and r['endpoint']==bundle['configuration']['event_anchor']
            and r['reference_time_seconds'] is not None and window[0]<=r['reference_time_seconds']<=window[1]]
        if points:
            charts.append(alt.Chart(pd.DataFrame(points)).mark_point(filled=True,size=30).encode(x=alt.X('time:Q',scale=domain),y='event_type:N',color='availability:N',tooltip=['event_id:N','time:Q','availability:N','epv:Q','match_status:N','phase_status:N']).properties(height=130,title='Discrete dynamic events — EPV is not interpolated'))
        st.altair_chart(alt.vconcat(*charts).resolve_scale(color='independent').resolve_scale(x='shared'),width='stretch')
        st.dataframe(visible,hide_index=True)
        st.dataframe(pd.DataFrame(points),hide_index=True)
    with st.expander(section_label('F1.3.4')):
        _issues(sync['issues']);st.json(bundle['performance'],expanded=False)
    st.caption(f'Derived reports: {previous[2]}')
    for name,section in SUMMARIES.items():st.download_button('Export '+name,summary_json(bundle,section),file_name=name,mime='application/json')
    for name,(section,table) in TABLES.items():st.download_button('Export '+name,table_csv(bundle,section,table),file_name=name,mime='text/csv')
