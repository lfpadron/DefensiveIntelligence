"""UX-001: one session-owned match selection for every Streamlit section."""
from .navigation_labels import section_label
from datetime import date
import json

import streamlit as st

from .catalog import local_path

SELECTED_MATCH_KEY = "selected_match_id"
MONTHS = ("January", "February", "March", "April", "May", "June", "July",
          "August", "September", "October", "November", "December")


def selected_match_id():
    """UI modules must read this shared value; None means no match is selected."""
    return st.session_state.get(SELECTED_MATCH_KEY)


def render_match_selector(matches):
    labels = {str(m["id"]): f"{str(m.get('date_time', ''))[:10]} · {m.get('home_team', {}).get('short_name', '?')} vs {m.get('away_team', {}).get('short_name', '?')} [{m['id']}]" for m in matches}
    if selected_match_id() not in labels:
        st.session_state[SELECTED_MATCH_KEY] = None
    st.selectbox("Select match", options=list(labels), index=None,
                 format_func=lambda mid: labels[mid], key=SELECTED_MATCH_KEY,
                 placeholder="Please select a match.")
    return selected_match_id()


def render_selected_match(match, manifest, root):
    """Use catalog and already-cached small match metadata, without fetching data."""
    with st.sidebar:
        st.divider()
        st.markdown('**'+section_label('SB.2')+'**')
        if match is None:
            st.write("No match selected")
            return
        metadata = dict(match)
        path = local_path(match["id"], "match", manifest, root)
        try:
            cached = json.loads(path.read_text(encoding="utf-8")) if path is not None else {}
            if isinstance(cached, dict) and str(cached.get("id")) == str(match["id"]):
                metadata.update({key: value for key, value in cached.items() if value is not None})
        except (OSError, ValueError):
            pass  # An absent/unreadable local file does not prevent catalog display.
        teams = []
        for side in ("home", "away"):
            team = metadata.get(f"{side}_team") or {}
            catalog_team = match.get(f"{side}_team") or {}
            teams.append(team.get("name") or team.get("short_name") or
                         catalog_team.get("name") or catalog_team.get("short_name") or "Unknown team")
        home_score, away_score = metadata.get("home_team_score"), metadata.get("away_team_score")
        if home_score is not None and away_score is not None:
            st.write(f"{teams[0]} {home_score} – {teams[1]} {away_score}")
        else:
            st.write(f"{teams[0]} vs. {teams[1]}")
        try:
            day = date.fromisoformat(str(metadata.get("date_time", ""))[:10])
            st.write(f"{MONTHS[day.month - 1]} {day.day}, {day.year}")
        except ValueError:
            st.write("Date unavailable")
        st.caption(f"Match ID: {match['id']}")
