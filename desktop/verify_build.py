"""Check the one-file archive without launching the GUI or accessing match data."""
from pathlib import Path

from PyInstaller.archive.readers import CArchiveReader


def verify(root: Path) -> None:
    archive = CArchiveReader(str(root / "dist" / "Defensive Intelligence.exe"))
    contents = {Path(name): name for name in archive.toc}
    for resource in ("streamlit/static/index.html", "shield.ico", "loading.html",
                     ".streamlit/config.toml", "plotly/validators/_validators.json",
                     "webview/lib/runtimes/win-x64/native/WebView2Loader.dll"):
        if Path(resource) not in contents:
            raise ValueError(f"Missing desktop resource {resource}")

    modules = archive.open_embedded_archive("PYZ.pyz").toc
    for module in ("streamlit.runtime.scriptrunner.magic_funcs", "plotly.graph_objs._scatter3d",
                   "webview.platforms.edgechromium", "uvicorn.protocols.http.h11_impl"):
        if module not in modules:
            raise ValueError(f"Missing runtime module {module}")

    sources = sorted((root / "src" / "defensive_intelligence").glob("*.py"))
    for source in [root / "app.py", root / "config" / "eligibility.json", *sources]:
        relative = source.relative_to(root)
        if archive.extract(contents[relative]) != source.read_bytes():
            raise ValueError(f"Bundled bytes differ from {relative}")
    print(f"Desktop resources and {len(sources)} application modules verified.")


if __name__ == "__main__":
    verify(Path(__file__).resolve().parents[1])
