"""One native, single-use confirmation for all interactive match downloads."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from uuid import uuid4

import streamlit as st

from . import download, pose_download, tracking_download
from .acquisition import check_snapshot, check_space, exclusive_download, preflight
from .catalog import KINDS, local_path
from .download import DownloadError
from .match_ui import selected_match_id

PREPARE = {"tracking": "Prepare XY download", "pose": "Prepare Body Pose download"}
DOWNLOAD = {"tracking": "Download XY", "pose": "Download Body Pose", "events": "Download contextual events CSV"}
REVIEW = "_download_review"
PREPARED = "_download_prepared"


@dataclass(frozen=True)
class Review:
    """A preview is never consent. Each opening has different button keys."""
    path: Path
    reference: dict
    source: dict
    scope: str | None
    token: str = field(default_factory=lambda: uuid4().hex)


def dismiss() -> None:
    st.session_state.pop(REVIEW, None)


def enter_view(match: dict | None, view: str) -> None:
    context = (str(match["id"]) if match else None, view)
    if st.session_state.get("_download_view") != context:
        dismiss()
        st.session_state.pop(PREPARED, None)
        st.session_state["_download_view"] = context
    teams = [(match or {}).get(side) or {} for side in ("home_team", "away_team")]
    st.session_state["_download_teams"] = " vs. ".join(
        team.get("name") or team.get("short_name") or "Unknown team" for team in teams
    )


def _check(mid, kind, manifest, tree, root):
    if selected_match_id() != mid:
        raise DownloadError("The selected match changed. Choose Download again.")
    approval = st.session_state.get("pose_sample_approved", {}).get(mid)
    return preflight(mid, kind, manifest, tree, root, approval)


def _transfer(mid, kind, manifest, tree, root, source):
    if kind not in PREPARE:
        with st.spinner("Downloading and checking the file…"):
            return download.download_asset(mid, kind, manifest, root, tree=tree)

    bar = st.progress(0.0, text="Rechecking the prepared source…")

    def progress(stage, count, total):
        label = "Verifying ZIP" if stage == "validate_zip" else "Downloading"
        bar.progress(min(count / max(total, 1), 1.0), text=f"{label} · {count:,} of {total:,} bytes")

    if kind == "tracking":
        path, receipt = tracking_download.download_tracking(
            mid, manifest, tree, root, allowed_match_ids={mid}, confirmed=True, prepared=source,
            progress=lambda n, total: progress("download", n, total)
        )
        st.session_state["tracking_download_receipt"] = receipt
    else:
        path, receipt = pose_download.download_pose(
            mid, manifest, tree, root, allowed_match_ids={mid}, confirmed=True, prepared=source, progress=progress
        )
    if receipt["status"] != "PASS":
        raise DownloadError("The integrity checks failed. Inspect the source and provenance.")
    return path


@st.dialog("Confirm download", width="medium", on_dismiss=dismiss)
def _dialog(review: Review, mid, kind, manifest, tree, root):
    path, source = review.path, review.source
    st.markdown("Downloading the selected file can take several minutes. Please confirm.")
    size = source["expected"].get("size_bytes")
    volume = "Download size unknown" if size is None else f"{size:,} bytes"
    st.text(f"Match {mid} · {st.session_state['_download_teams']}\n"
            f"{KINDS[kind]} · {path.name} · {volume}")
    host = "Hugging Face" if kind == "pose" else "GitHub"
    st.text(f"Official source · {host} / {source['repository']}\nRevision · {source['revision']}"
            + (f"\nGitHub manifest · {source['manifest_revision']}" if kind == "pose" else ""))
    st.text(f"Destination · {path}")
    st.markdown("Files will be stored outside the project repository.")
    with st.container(horizontal=True, horizontal_alignment="right"):
        if st.button("Cancel", key=f"cancel_{review.token}"):
            dismiss()
            st.rerun()
        confirm = st.button("Confirm", type="primary", key=f"confirm_{review.token}")
    if not confirm:
        return

    # Consume the review before any I/O. A fragment replay has no authority.
    if st.session_state.pop(REVIEW, None) != review:
        st.rerun()
    try:
        check_snapshot(mid, manifest, tree, root)
        current = _check(mid, kind, manifest, tree, root)
        if current != (path, review.reference):
            raise DownloadError("The source changed. Prepare and confirm again.")
        with exclusive_download(path):
            check_space(path, kind, size)
            stored = _transfer(mid, kind, manifest, tree, root, source)
            if stored != path or not path.is_file():
                raise DownloadError("No file was stored at the confirmed destination.")
        st.session_state["_download_result"] = (True, f"Downloaded {path.name} ({path.stat().st_size:,} bytes).")
    except Exception as exc:
        st.session_state["_download_result"] = (False, f"Download failed. {exc}")
    finally:
        st.session_state.pop(PREPARED, None)
    st.rerun()


def render_download(mid: str, kind: str, manifest: dict, tree: dict, root: Path, *, scope=None) -> None:
    """Preparation is metadata only. Only the dialog's Confirm button transfers data."""
    result = st.session_state.pop("_download_result", None)
    if result:
        success, message = result
        (st.success if success else st.error)(message)
    path = local_path(mid, kind, manifest, root)
    if path and path.is_file() and path.stat().st_size:
        dismiss()
        st.session_state.pop(PREPARED, None)
        return

    label = DOWNLOAD.get(kind, f"Download {KINDS[kind]}")
    try:
        path, reference = _check(mid, kind, manifest, tree, root)
    except (DownloadError, OSError, ValueError) as exc:
        dismiss()
        st.session_state.pop(PREPARED, None)
        st.info(str(exc))
        st.button(PREPARE.get(kind, label), disabled=True)
        return

    source = reference
    if kind in PREPARE:
        if st.button(PREPARE[kind]):
            dismiss()
            st.session_state.pop(PREPARED, None)
            resolve = tracking_download.resolve_tracking if kind == "tracking" else pose_download.resolve_pose
            try:
                with st.spinner("Checking official source metadata…"):
                    prepared = resolve(mid, manifest, tree)
                st.session_state[PREPARED] = (path, reference, prepared)
            except Exception as exc:
                st.error(f"Could not prepare the download. {exc}")
        saved = st.session_state.get(PREPARED)
        if not saved or saved[:2] != (path, reference):
            if saved:
                st.warning("The source changed. Prepare the download again.")
            dismiss()
            st.session_state.pop(PREPARED, None)
            return
        source = saved[2]
        st.text(f"Revision · {source['revision']}\nSHA-256 · {source['expected']['sha256']}")

    size = source["expected"].get("size_bytes")
    if kind in PREPARE and size is not None:
        st.caption(f"Download size · {size:,} bytes")
    try:
        check_space(path, kind, size)
    except (DownloadError, OSError) as exc:
        dismiss()
        st.warning(str(exc))
        st.button(label, disabled=True)
        return

    if st.button(label, type="primary"):
        st.session_state[REVIEW] = Review(path, reference, source, scope)
    review = st.session_state.get(REVIEW)
    if review:
        if (review.path, review.reference, review.source, review.scope) != (path, reference, source, scope):
            dismiss()
            st.warning("The selection or source changed. Review the file again.")
            return
        _dialog(review, mid, kind, manifest, tree, root)
