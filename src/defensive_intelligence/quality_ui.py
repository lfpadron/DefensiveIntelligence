"""Existing discovery and integrity views, rendered independently."""
from .navigation_labels import section_label
import os
from pathlib import Path
import pandas as pd
from .ui_state import persistent_streamlit as st

from .catalog import (
    KINDS, asset_rel, cache_root, load_catalog, local_path, match_table, remote_status,
)
from .download import download_asset
from . import profiler, provenance, download
from .audit import audit_catalog, load_eligibility
from .download import BLOCKED_KINDS
from .provenance import inspect_asset, provenance_history
from .quality import report_csv, report_json
from .match_ui import render_match_selector, render_selected_match



def render_catalog(matches, manifest, tree, cache, ROOT):
    rows = match_table(matches, manifest, tree, cache)
    eligibility_path = Path(os.environ.get("DI_ELIGIBILITY_FILE", str(ROOT / "config" / "eligibility.json"))).expanduser()
    if not eligibility_path.is_absolute():
        eligibility_path = ROOT / eligibility_path
    try:
        eligibility = load_eligibility(eligibility_path)
    except (OSError, ValueError) as exc:
        st.warning(f"Eligibility configuration could not be loaded; all matches remain Unverified: {exc}")
        eligibility = {}
    audit_rows = audit_catalog(matches, manifest, tree, eligibility)
    audit_by_id = {row["ID"]: row for row in audit_rows}
    for row in rows:
        row["Eligibility"] = audit_by_id[row["ID"]]["Eligibility"]
        row["Metadata anomaly"] = audit_by_id[row["ID"]]["Anomaly"]
    st.subheader(section_label('F1.C', '1 · Match catalog'))
    cols = st.columns(4)
    cols[0].metric("Matches in matches.json", len(matches))
    cols[1].metric("Matches with Body Pose", len(set(manifest.get("matches", {})) & {str(m.get("id")) for m in matches}))
    cols[2].metric("Remote file index", "Available" if tree.get("tree") is not None else "Unknown")
    cols[3].metric("Local data directory", "Ready" if cache.is_dir() else "Not created")
    st.caption("X = present in official source; ? = status unknown. Each source has a separate local availability column. The catalog does not imply cup eligibility.")
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
    st.download_button("Export catalog to CSV", pd.DataFrame(rows).to_csv(index=False).encode("utf-8-sig"), file_name="skillcorner_catalog.csv", mime="text/csv")
    with st.expander(section_label('F1.C.1')):
        st.caption("Catalog membership does not confirm competition eligibility. Confirmed/Excluded require evidence in the eligibility configuration.")
        st.dataframe(pd.DataFrame(audit_rows), hide_index=True, width="stretch")
        st.download_button("Export catalog audit (CSV)", pd.DataFrame(audit_rows).to_csv(index=False).encode("utf-8-sig"),
                           file_name="catalog_audit.csv", mime="text/csv")
        if tree.get("_source"):
            st.json(tree["_source"], expanded=False)


def render_asset(selected, manifest, tree, cache, view):
    asset_rows = []
    for kind, title in KINDS.items():
        rel = asset_rel(selected, kind, manifest)
        status = remote_status(selected, kind, manifest, tree)
        path = local_path(selected, kind, manifest, cache)
        asset_rows.append({"Type": title, "Remote": "X" if status else ("?" if status is None else ""),
                           "Local": "X" if path and path.is_file() and path.stat().st_size > 0 else "",
                           "Path / file": rel or "—", "Size on disk (MB)": round(path.stat().st_size / 1_000_000, 2) if path and path.is_file() else None})
    st.dataframe(pd.DataFrame(asset_rows), hide_index=True, width="stretch")

    available_types = [k for k in KINDS if remote_status(selected, k, manifest, tree) is not False or ((asset_path := local_path(selected, k, manifest, cache)) is not None and asset_path.exists())]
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

    if view == "Data Explorer":
        if not exists:
            st.info("This dataset is listed remotely but has not been downloaded to the local cache. Record counts require the complete file.")
            if kind in BLOCKED_KINDS:
                st.warning("Use Tracking Quality for explicitly authorized XY downloads. Full Body Pose remains disabled.")
            if st.button(f"Download {KINDS[kind]}", type="primary", disabled=kind in BLOCKED_KINDS):
                try:
                    with st.spinner("Downloading file to local cache and validating... (large downloads may take time)"):
                        path = download.download_asset(selected, kind, manifest, cache, tree=tree)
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
                        output = profiler.profile(path, kind, full=runfull)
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
                    with st.expander(section_label('F1.E.1')):
                        st.write(info["column_names"])
                st.download_button("Export preview (CSV)", pd.DataFrame(info["preview"]).to_csv(index=False).encode("utf-8-sig"), file_name=f"{selected}_{kind}_preview.csv", mime="text/csv")


    else:
        st.subheader(section_label('F1.1', '3 · Data Quality Inspector'))
        st.caption("Read-only content checks. Missing files are NOT_EVALUATED. A PASS applies only to the checks actually completed; eligibility is separate.")
        quality_full = st.checkbox("Complete quality scan", value=True,
                                   help="Reads the full selected local file, verifies available hashes and counts records. Preview mode does not certify full integrity.")
        if st.button("Run quality inspection", type="primary"):
            try:
                with st.spinner("Validating local file..."):
                    quality = provenance.inspect_asset(selected, kind, manifest, tree, cache, full=quality_full)
                st.session_state["quality"] = (selected, kind, quality)
            except Exception as exc:
                st.error(f"Quality inspection failed: {exc}")
        saved_quality = st.session_state.get("quality")
        if saved_quality and saved_quality[:2] == (selected, kind):
            quality = saved_quality[2]
            c1, c2, c3 = st.columns(3)
            c1.metric("Quality status", quality["status"])
            c2.metric("Verified records", quality["records"] if quality["count_exact"] else "Not verified")
            c3.metric("Malformed records", quality["malformed_records"])
            st.caption(f"Result mode: {quality['mode']} · Checked: {quality['checked_at_utc']}. Run again after changing the file or scan options.")
            st.dataframe(pd.DataFrame(quality["checks"]), hide_index=True, width="stretch")
            st.json(quality, expanded=False)
            st.download_button("Export quality (JSON)", report_json(quality),
                               file_name=f"{selected}_{kind}_quality.json", mime="application/json")
            st.download_button("Export quality (CSV)", report_csv(quality),
                               file_name=f"{selected}_{kind}_quality.csv", mime="text/csv")
        if path:
            try:
                history = provenance_history(path.relative_to(cache).as_posix(), cache)
                with st.expander(section_label('F1.1.1')):
                    if history:
                        st.json(history, expanded=False)
                    else:
                        st.caption("No recorded receipt. Existing F0 files retain an unknown download time; inspection records a validation reference without inventing their history.")
            except (OSError, ValueError, KeyError) as exc:
                st.warning(f"Provenance could not be read: {exc}")
