"""Explicit Streamlit controls for F1.2; full work happens only on button presses."""
from __future__ import annotations
from .navigation_labels import section_label

import json
import os
import pandas as pd
from .ui_state import persistent_streamlit as st
from .catalog import local_path
from .match_ui import selected_match_id
from .tracking_inputs import load_tracking_inputs
from .tracking_download import resolve_tracking, download_tracking
from .tracking_quality import TrackingConfig, analyze_tracking
from .tracking_exports import TABLES, save_report, summary_json, table_csv


def render_tracking(manifest, tree, root):
    st.subheader(section_label('F1.2', '4 · Tracking Quality'))
    st.caption('Full XY analysis is explicit. Generic inspection stays independent. Body Pose downloads use the separately authorized Body Pose Quality workflow.')
    mid = selected_match_id()
    if mid is None:
        st.info('Please select a match.')
        return
    path = local_path(mid, 'tracking', manifest, root)
    metadata_path = local_path(mid, 'match', manifest, root)
    present = path.is_file()
    st.caption(f'Local XY: {path.stat().st_size:,} bytes' if present else 'Local XY: not downloaded')
    allowed = {value.strip() for value in os.environ.get('DI_TRACKING_MATCH_IDS', '').split(',') if value.strip()}
    if mid not in allowed:
        st.info('Large download authorization is not configured for this match. Set DI_TRACKING_MATCH_IDS only for explicitly authorized matches. Existing local files can be analyzed.')
    if not present:
        if st.button('Prepare XY download', disabled=mid not in allowed):
            try:
                descriptor = resolve_tracking(mid, manifest, tree)
                st.session_state['tracking_prepared'] = descriptor
            except Exception as exc:
                st.error(f'Could not resolve pinned LFS pointer: {exc}')
        prepared = st.session_state.get('tracking_prepared')
        if prepared and prepared['match_id'] == mid and prepared['revision'] == tree.get('_source', {}).get('revision'):
            st.write(f"Expected XY size: {prepared['expected']['size_bytes']:,} bytes ({prepared['expected']['size_bytes']/1e6:.2f} MB)")
            st.caption(f"SHA-256: {prepared['expected']['sha256']} · revision: {prepared['revision']}")
            confirmed = st.checkbox('I confirm downloading the full XY file for this match',
                                    key=f"confirm_xy_{mid}_{prepared['git_lfs_oid_sha256']}")
            if st.button('Download confirmed XY', disabled=not confirmed or mid not in allowed):
                bar = st.progress(0.0, text='Downloading and verifying XY...')
                try:
                    _, receipt = download_tracking(mid, manifest, tree, root, allowed_match_ids=allowed,
                        confirmed=confirmed, prepared=prepared, progress=lambda n,total: bar.progress(min(n/total,1.0)))
                    st.session_state['tracking_download_receipt'] = receipt
                    st.rerun()
                except Exception as exc:
                    st.error(f'Tracking download failed; existing originals preserved: {exc}')
                finally:
                    bar.empty()
    bins = st.selectbox('Tracking timeline interval (seconds)', [1,5,10], index=1)
    with st.expander(section_label('F1.2.1')):
        st.caption('Screening thresholds only; extreme values are review candidates. Units: m/s and m/s².')
        speed = st.number_input('Player speed (m/s)', min_value=0.1, value=12.0)
        accel = st.number_input('Player acceleration (m/s²)', min_value=0.1, value=10.0)
        ball_speed = st.number_input('Ball speed (m/s)', min_value=0.1, value=40.0)
        ball_accel = st.number_input('Ball acceleration (m/s²)', min_value=0.1, value=80.0)
    config = TrackingConfig(bin_seconds=bins, player_speed_review_m_s=speed,
                            player_acceleration_review_m_s2=accel, ball_speed_review_m_s=ball_speed,
                            ball_acceleration_review_m_s2=ball_accel)
    if not metadata_path.is_file():
        st.info('Download the small match metadata JSON in the explorer before analyzing tracking.')
    if st.button('Analyze complete XY tracking', disabled=not present or not metadata_path.is_file(), type='primary'):
        bar = st.progress(0.0, text='Reading all XY frames...')
        try:
            path, metadata, source, metadata_source = load_tracking_inputs(mid, manifest, tree, root)
            result = analyze_tracking(path, metadata, config=config, source=source, metadata_source=metadata_source,
                                      progress=lambda n,total: bar.progress(min(n/max(total,1),1.0)))
            folder = save_report(result, root)
            st.session_state['tracking_quality'] = (mid, result, str(folder))
        except Exception as exc:
            st.error(f'Tracking analysis failed: {exc}')
        finally:
            bar.empty()
    saved = st.session_state.get('tracking_quality')
    if not saved or saved[0] != mid:
        return
    result = saved[1]
    st.caption(f"Stored result: {result['analyzed_at_utc']} · bin {result['configuration']['bin_seconds']} s. Controls apply on the next analysis. Eligibility is unchanged.")
    a,b,c = st.columns(3)
    a.metric('Tracking quality status', result['status'])
    b.metric('Tracking frames (complete scan)', result['counts']['total_frames'] if result['count_exact'] else 'Not verified')
    c.metric('Unique observed players', result['unique_players_observed'])
    st.write('Player counts per frame (distinct IDs; no fixed expected team size)')
    st.dataframe(pd.DataFrame(result['player_count_distribution']), hide_index=True)
    team = pd.DataFrame(result['by_team'])
    st.write('Detected / extrapolated by team and period (all player observations denominator)')
    st.dataframe(team, hide_index=True)
    if not team.empty:
        plot = team.copy(); plot['team_period'] = plot['team'].astype(str) + ' / ' + plot['period'].astype(str)
        st.bar_chart(plot.set_index('team_period')[['detected_fraction','extrapolated_fraction']])
    timeline = pd.DataFrame(result['timeline'])
    st.write('Coverage over time (metadata participation intervals; inclusive endpoints)')
    if not timeline.empty:
        plot = timeline.copy(); plot['team_period'] = plot['team'].astype(str) + ' / ' + plot['period'].astype(str)
        # Different periods remain separate series even when match clocks overlap.
        st.line_chart(plot.pivot(index='bin_start_seconds', columns='team_period', values='interval_coverage_fraction'))
        with st.expander(section_label('F1.2.2')):
            st.dataframe(timeline, hide_index=True)
    st.write('Issues and checks: status and analytical impact are independent')
    display_issues = pd.DataFrame(result['issues'])
    if 'examples' in display_issues:
        display_issues['examples'] = display_issues['examples'].map(lambda x: json.dumps(x) if isinstance(x,list) else '')
    st.dataframe(display_issues, hide_index=True)
    st.write('By player and period'); st.dataframe(pd.DataFrame(result['by_player']), hide_index=True)
    st.write('Period timing'); st.dataframe(pd.DataFrame(result['by_period']), hide_index=True)
    st.write('Apparent movement'); st.dataframe(pd.DataFrame(result['kinematics']), hide_index=True)
    st.json({'performance':result['performance'], 'identity':result['observed'], 'original_unchanged':result['original_unchanged']}, expanded=False)
    st.caption(f'Derived aggregate files: {saved[2]}')
    st.download_button('Export tracking summary (JSON)', summary_json(result), file_name='tracking-quality-summary.json', mime='application/json')
    for name, key in TABLES.items():
        st.download_button(f'Export tracking {name} (CSV)', table_csv(result,key), file_name=f'tracking-quality-{name}.csv', mime='text/csv')
