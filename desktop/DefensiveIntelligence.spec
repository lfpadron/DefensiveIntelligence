"""Windows x64 one-file build. Keep runtime resources on an explicit allowlist."""
from pathlib import Path
from PyInstaller.utils.hooks import collect_data_files, collect_submodules, copy_metadata

desktop = Path(SPECPATH)
root = desktop.parent
src = root / "src"
package = src / "defensive_intelligence"
icon = root / "build" / "shield.ico"

# Draw the same mark at each Windows icon size during the build.
from PIL import Image, ImageDraw

mark = Image.new("RGBA", (256, 256))
draw = ImageDraw.Draw(mark)
draw.rounded_rectangle((0, 0, 255, 255), radius=56, fill="#102840")
draw.polygon([(128, 26), (212, 54), (207, 136), (190, 172), (160, 201),
              (128, 224), (96, 201), (66, 172), (49, 136), (44, 54)], fill="#56E0C3")
draw.polygon([(128, 46), (192, 68), (187, 132), (174, 159), (147, 186),
              (128, 200), (109, 186), (82, 159), (69, 132), (64, 68)], fill="#102840")
draw.line([(89, 110), (128, 144), (167, 110)], fill="#F4FAFF", width=10)
for x, y in [(89, 110), (128, 144), (167, 110)]:
    draw.ellipse((x-14, y-14, x+14, y+14), fill="#F4FAFF")
mark.save(icon)

# Several historical evidence checks read the original bytes of adjacent .py
# files. Preserve the src layout used by app.py, including dynamically loaded UI.
resources = [
    (str(root / "app.py"), "."),
    (str(root / "config" / "eligibility.json"), "config"),
    (str(package / "*.py"), "src/defensive_intelligence"),
    (str(desktop / "loading.html"), "."),
    (str(desktop / "config.toml"), ".streamlit"),
    (str(icon), "."),
]
resources += collect_data_files("streamlit", subdir="static") + copy_metadata("streamlit")
resources += collect_data_files("webview", subdir="js")
resources += copy_metadata("plotly")
hidden = ["defensive_intelligence." + p.stem for p in package.glob("*.py") if p.stem != "__init__"]
# Streamlit inserts this import into the entry script's AST at runtime.
hidden += ["streamlit.runtime.scriptrunner.magic_funcs"]
hidden += collect_submodules("plotly.graph_objs") + ["plotly.io._json", "plotly.io._templates"]

a = Analysis([str(desktop / "launcher.py")], pathex=[str(src)], datas=resources,
             hiddenimports=hidden, excludes=["tkinter", "pytest"])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, a.binaries, a.datas, [], name="Defensive Intelligence",
          icon=str(icon), console=False, upx=False)
