"""Windows desktop entry point. Only the local server owns a Streamlit runtime."""
from __future__ import annotations

import ctypes
from ctypes import wintypes
import os
from pathlib import Path
import socket
import sys
import threading
import time
import traceback

TITLE = "Defensive Intelligence"
HOST = "127.0.0.1"
FROZEN = getattr(sys, "frozen", False)
ASSETS = Path(__file__).resolve().parent
ROOT = ASSETS if FROZEN else ASSETS.parent
LOG = Path(os.environ.get("LOCALAPPDATA", Path.home())) / TITLE / "desktop.log"


def first_window() -> bool:
    """Keep the mutex handle for the lifetime of this process."""
    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.CreateMutexW.restype = wintypes.HANDLE
    kernel.CreateMutexW.argtypes = (ctypes.c_void_p, wintypes.BOOL, wintypes.LPCWSTR)
    if not kernel.CreateMutexW(None, False, r"Local\DefensiveIntelligence.Desktop"):
        raise ctypes.WinError(ctypes.get_last_error())
    if ctypes.get_last_error() != 183:  # ERROR_ALREADY_EXISTS
        return True
    user = ctypes.windll.user32
    user.FindWindowW.restype = wintypes.HWND
    user.FindWindowW.argtypes = (wintypes.LPCWSTR, wintypes.LPCWSTR)
    handle = user.FindWindowW(None, TITLE)
    if handle:
        hwnd = wintypes.HWND(handle)
        if user.IsIconic(hwnd):
            user.ShowWindow(hwnd, 9)  # SW_RESTORE
        user.SetForegroundWindow(hwnd)
    return False


def show_error(error: BaseException) -> None:
    traceback.print_exception(error)
    ctypes.windll.user32.MessageBoxW(
        None, f"Could not start {TITLE}.\n\n{error}\n\nDiagnostic log\n{LOG}", TITLE, 0x10
    )


def serve(window, closed: threading.Event) -> None:
    """Run ASGI on a socket reserved by Windows until the native window closes."""
    try:
        import webview

        if webview.renderer != "edgechromium":
            raise RuntimeError("Install Microsoft Edge WebView2 Runtime and try again.")
        from streamlit import App, config
        import uvicorn

        if closed.is_set():
            return
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            sock.bind((HOST, 0))
            port = sock.getsockname()[1]
            app = App(str(ROOT / "app.py"))
            config.get_config_options(force_reparse=True, options_from_flags={
                "global.developmentMode": False, "server.address": HOST,
                "server.port": port, "server.baseUrlPath": "", "server.headless": True,
                "server.fileWatcherType": "none", "server.enableAgentApi": False,
                "browser.gatherUsageStats": False,
            })
            server = uvicorn.Server(uvicorn.Config(
                app, host=HOST, port=port, access_log=False, log_level="warning",
                proxy_headers=False, timeout_graceful_shutdown=3,
            ))
            thread = threading.Thread(target=server.run, kwargs={"sockets": [sock]},
                                      name="desktop-server", daemon=True)
            thread.start()
            try:
                deadline = time.monotonic() + 45
                while not server.started:
                    if closed.wait(0.05):
                        return
                    if not thread.is_alive() or time.monotonic() >= deadline:
                        raise RuntimeError("The local server did not start.")
                window.load_url(f"http://{HOST}:{port}/")
                while not closed.wait(0.5):
                    if not thread.is_alive():
                        raise RuntimeError("The local server stopped unexpectedly.")
            finally:
                server.should_exit = True
                thread.join(timeout=6)
    except Exception as error:
        if not closed.is_set():
            show_error(error)
            window.destroy()


def desktop() -> None:
    import webview

    webview.settings["ALLOW_DOWNLOADS"] = True  # native Save As for exports
    webview.settings["ALLOW_FILE_URLS"] = False
    window = webview.create_window(
        TITLE, html=(ASSETS / "loading.html").read_text(encoding="utf-8"),
        width=1360, height=900, min_size=(850, 540), maximized=True,
        background_color="#102840", text_select=True, zoomable=True,
    )
    if window is None:
        raise RuntimeError("Windows could not create the application window.")
    closed = threading.Event()
    window.events.closed += closed.set
    icon = ASSETS / "shield.ico"
    try:
        webview.start(serve, (window, closed), gui="edgechromium",
                      icon=str(icon) if icon.exists() else None)
    finally:
        closed.set()


def main() -> int:
    if FROZEN:
        # Never load project configuration from the directory used to open the exe.
        os.chdir(ROOT)
    sys.path.insert(0, str(ROOT / "src"))
    if sys.argv[1:3] == ["-m", "defensive_intelligence.pose_worker"]:
        if len(sys.argv) != 4:
            return 2
        request = Path(sys.argv[3])
        try:
            from defensive_intelligence.pose_worker import run
            run(request)
        except Exception as error:
            # The worker reports status to the UI and re-raises for CLI users.
            # Never turn a cancelled/failed background job into a modal crash.
            try:
                with request.with_name("worker.log").open("a", encoding="utf-8") as log:
                    traceback.print_exception(error, file=log)
            except OSError:
                pass
            return 1
        return 0
    if not first_window():
        return 0
    try:
        if sys.stderr is None:
            LOG.parent.mkdir(parents=True, exist_ok=True)
            sys.stderr = sys.stdout = LOG.open("w", encoding="utf-8", buffering=1)
        desktop()
    except Exception as error:
        show_error(error)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
