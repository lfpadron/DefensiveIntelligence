"""Defensive Intelligence — SkillCorner Open Data Explorer v0.1."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

import pandas as pd
import streamlit as st

from defensive_intelligence.catalog import (
    KINDS, asset_rel, cache_root, load_catalog, local_path, match_table, remote_status,
)
from defensive_intelligence.download import download_asset
from defensive_intelligence.profiler import profile

st.set_page_config(page_title="Defensive Intelligence | SkillCorner Explorer", layout="wide", page_icon="⚽")
st.title("⚽ Defensive Intelligence")
st.caption("SkillCorner Open Data Explorer · reproducible dataset discovery and quality baseline")

cache = cache_root()
with st.sidebar:
    st.header("Data settings")
    st.code(str(cache), language=None)
    st.caption("Override this path with the DI_DATA_DIR environment variable.")
    if st.button("Refresh online catalog", help="Fetch matches.json, the Body Pose manifest and GitHub file tree"):
        st.session_state["refresh_catalog"] = True
    st.divider()
    st.info("The catalog is small. Large tracking and pose datasets are **never downloaded automatically**.")
    st.markdown("[Official dataset](https://github.com/SkillCorner/opendata) · [Body Pose](https://huggingface.co/datasets/SkillCorner/opendata-bodypose)")

refresh = bool(st.session_state.pop("refresh_catalog", False))
with st.spinner("Reading catalog metadata..."):
    matches, manifest, tree, warnings = load_catalog(cache, refresh=refresh)
for warning in warnings:
    st.warning(warning)
if not matches:
    st.error("No match catalog available. Check your connection and select 'Refresh online catalog'.")
    st.stop()
rows = match_table(matches, manifest, tree, cache)
st.subheader("1 · Match catalog")
cols = st.columns(4)
cols[0].metric("Matches in matches.json", len(matches))
cols[1].metric("Matches with Body Pose", len(set(manifest.get("matches", {})) & {str(m.get("id")) for m in matches}))
cols[2].metric("Remote file index", "Available" if tree.get("tree") is not None else "Unknown")
cols[3].metric("Local data directory", "Ready" if cache.is_dir() else "Not created")
st.caption("X = present in official source; ? = status unknown. Each source has a separate local availability column. The catalog does not imply cup eligibility.")
st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
st.download_button("Export catalog to CSV", pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig"), file_name="skillcorner_catalog.csv", mime="text/csv")

st.subheader("2 · Inspect a match")
labels = {str(m["id"]): f"{str(m.get('date_time', ''))[:10]} · {m.get('home_team', {}).get('short_name', '?')} vs {m.get('away_team', {}).get('short_name', '?')} [{m['id']}]" for m in matches}
selected = st.selectbox("Select match", options=list(labels), format_func=lambda x: labels[x])
match = next(m for m in matches if str(m["id"]) == selected)
st.json(match, expanded=False)

asset_rows = []
for kind, title in KINDS.items():
    rel = asset_rel(selected, kind, manifest)
    status = remote_status(selected, kind, manifest, tree)
    path = local_path(selected, kind, manifest, cache)
    asset_rows.append({"Type": title, "Remote": "X" if status else ("?" if status is None else ""),
                       "Local": "X" if path and path.is_file() and path.stat().st_size > 0 else "",
                       "Path / file": rel or "—", "Size on disk (MB)": round(path.stat().st_size / 1_000_000, 2) if path and path.is_file() else None})
st.dataframe(pd.DataFrame(asset_rows), hide_index=True, width="stretch")

available_types = [k for k in KINDS if remote_status(selected, k, manifest, tree) is not False or (local_path(selected, k, manifest, cache) and local_path(selected, k, manifest, cache).exists())]
if not available_types:
    st.warning("No assets reported for this match. Refresh online catalog.")
    st.stop()
kind = st.selectbox("Dataset to inspect", available_types, format_func=lambda k: KINDS[k])
path = local_path(selected, kind, manifest, cache)
exists = bool(path and path.is_file() and path.stat().st_size > 0)
if kind == "pose":
    attrs = manifest.get("files", {}).get(asset_rel(selected, kind, manifest), {})
    if attrs:
        st.caption(f"Official compressed archive: {attrs.get('size_bytes', 0) / 1e6:.1f} MB; SHA-256 documented in MANIFEST.json. Full uncompressed pose data is ~3.3 GB per match.")
if not exists:
    st.info("This dataset is listed remotely but has not been downloaded to the local cache. Record counts require the complete file.")
    if st.button(f"Download {KINDS[kind]}", type="primary"):
        try:
            with st.spinner("Downloading file to local cache and validating... (large downloads may take time)"):
                path = download_asset(selected, kind, manifest, cache)
            st.success(f"Downloaded {path.name} ({path.stat().st_size / 1e6:.1f} MB)")
            st.rerun()
        except Exception as exc:
            st.error(f"Download failed: {exc}")
    if kind == "pose" and manifest.get("sample", {}).get("match_id") is not None:
        sample_match = manifest["sample"]["match_id"]
        st.caption(f"For a small demonstration, choose 'Body Pose (sample)' for match {sample_match}. The sample is not a complete match.")
else:
    st.success(f"Local: `{path}` ({path.stat().st_size / 1e6:.2f} MB)")
    runfull = st.checkbox("Full scan: exact record count and quality metrics", value=False,
                          help="This reads the full file sequentially. Large pose files can take time; preview reads only 10 records.")
    if st.button("Inspect selected file", type="primary"):
        try:
            with st.spinner("Reading file..." if not runfull else "Streaming full file and counting records..."):
                output = profile(path, kind, full=runfull)
            st.session_state["profile"] = (selected, kind, runfull, output)
        except Exception as exc:
            st.error(f"Inspection failed: {exc}")
    previous = st.session_state.get("profile")
    if previous and previous[:2] == (selected, kind):
        info = previous[3]
        a, b, c = st.columns(3)
        a.metric("Records", f"{info['rows']:,}" if info.get("rows") is not None else "Not counted (preview)")
        b.metric("Columns (preview)", info.get("columns") or "—")
        c.metric("File size", f"{info['file_size_bytes'] / 1e6:.2f} MB")
        st.caption("Record = CSV row, JSON element/key, or JSONL time frame (not individual player).")
        details = {k: v for k, v in info.items() if k not in {"preview", "column_names", "filename", "format", "file_size_bytes"} and v is not None}
        if details:
            st.json(details, expanded=False)
        st.markdown("**First 10 records / frames**")
        preview_df = pd.DataFrame(info["preview"])
        if info["format"] == "JSON" and "value" in preview_df:
            # JSON metadata mixes numbers, text and booleans in one display column.
            preview_df["value"] = preview_df["value"].astype("string")
        st.dataframe(preview_df, hide_index=True, width="stretch")
        if info.get("column_names"):
            with st.expander("Available fields"):
                st.write(info["column_names"])
        st.download_button("Export preview (CSV)", pd.DataFrame(info["preview"]).to_csv(index=False).encode("utf-8-sig"), file_name=f"{selected}_{kind}_preview.csv", mime="text/csv")

st.divider()
st.caption("Source: SkillCorner Open Data · Original data remains owned and credited to SkillCorner. No statistical conclusions are computed in this exploratory version.")
