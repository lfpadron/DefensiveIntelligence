"""Explain existing resolver responses. No discovery or compatibility decisions here."""
import streamlit as st

from .intelligence_contracts import COMPATIBLE, PARTIAL, INCOMPATIBLE, NOT_APPLICABLE

UNKNOWN = 'Compatibility not evaluated or unknown'
NOT_FOUND = 'Result not found in listed local manifests for this match'


def context_lines(shape, request, sources):
    s = request.selection
    teams = {t['id']: t.get('name') for t in shape.xy.teams}
    pin = (getattr(shape, 'catalog_provenance', None) or {}).get('pin')
    catalog = '/'.join(k[:12] for k in pin.split(':')) if pin else 'unavailable'
    matches = [row for row in shape.data['episodes'] if s['phase_id'] is not None and
               row['phase_id'] == s['phase_id'] and row['period'] == s['period']]
    episode = matches[0].get('episode_id') if len(matches) == 1 else None
    revisions = {}
    for kind, source in sources.items():
        revisions.setdefault(source.get('revision') or 'unavailable', []).append(kind)
    groups = ' · '.join(f"{', '.join(kinds)} {revision[:12]}" for revision, kinds in revisions.items())
    return (
        f"Match {s['match_id']} · catalog {catalog} · episode {episode or 'unavailable'} · P{s['period']}",
        f"Original {s['frame_domain'].upper()} [{s['start_frame']}, {s['end_frame']}) · "
        f"{s['start_timestamp']}–{s['end_timestamp']} · before/after {s['seconds_before']:g}/{s['seconds_after']:g}s",
        f"Team {teams.get(request.team_id) or 'unknown'} ({request.team_id}) · XY population {request.population}",
        f"Source revisions · {groups or 'unavailable'}",
    )


def show_context(shape, request, sources, listed):
    st.caption('  \n'.join(context_lines(shape, request, sources)))
    if listed:
        st.caption('Preliminary listing · Find results by the first 12 ID characters. Load your choices to verify payloads, team and dependencies.')
    else:
        st.caption(UNKNOWN + '. List local results to inspect saved identities.')


def decision(row):
    status = row.get('status')
    if status not in (COMPATIBLE, PARTIAL, INCOMPATIBLE, NOT_APPLICABLE):
        status = UNKNOWN
    reasons = row.get('reasons') or ([row['reason']] if row.get('reason') else [])
    return ' · '.join([status, *reasons])


def result_line(row):
    key = row.get('key')
    return (key[:12] + ' · ' if key else '') + decision(row)


def decision_row(row):
    key = row.get('key')
    return {'ID': key[:12] if key else '—', 'Decision and reasons': decision(row), 'Full ID': key}


def show_listing(rows, issues, selected, loaded=None):
    if not rows and not issues:
        st.caption(NOT_FOUND)
        return
    for row in rows:
        if row.get('key') == selected and row.get('reasons'):
            st.caption(result_line(row))
    rejected = [r for r in rows if r['status'] not in (COMPATIBLE, PARTIAL)] + issues
    if rejected:
        # The full keys remain available for disambiguating identical prefixes.
        for row in rejected:
            if loaded and row.get('key') == loaded:
                st.caption('Previously loaded ID · ' + result_line(row))
        st.dataframe([decision_row(r) for r in rejected],
                     hide_index=True, alt='Historical results and explicit rejection reasons')


def show_loaded(request, evidence):
    s = request.selection
    st.caption(f"Load verification · phase {s['phase_id']} · P{s['period']} · "
               f"before/after {s['seconds_before']:g}/{s['seconds_after']:g}s · "
               f"team {request.team_id} · {request.population}")
    st.dataframe([{'Dimension': engine.title(), **decision_row(row)} for engine, row in evidence.items()],
                 hide_index=True, alt='Loaded result identities, compatibility and reasons')
