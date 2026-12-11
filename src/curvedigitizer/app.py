"""Desktop entry point launching the offline pywebview Curve Digitizer workbench."""

import json
import os
import sys
from pathlib import Path
from urllib.parse import unquote, urlsplit
from urllib.request import url2pathname

from . import __version__
from .backend import DesktopApi, DigitizerController


def web_entry_path() -> Path:
    """Resolve the offline bundled index.html for both source and PyInstaller frozen runs."""
    candidates = []
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        candidates.append(Path(sys._MEIPASS) / "curvedigitizer" / "web" / "index.html")
    candidates.append(Path(__file__).resolve().parent / "web" / "index.html")
    for path in candidates:
        if path.is_file():
            return path
    return candidates[-1]


def _is_allowed_local_url(url: str, entry_path: Path) -> bool:
    """Compare a WebView URL against the local entry file using canonical OS paths.

    Handles Unicode/CJK directories, spaces, percent-encoding case differences, and
    Windows drive letter casing consistently across Python and .NET WebView2.
    """
    if not url:
        return True
    parsed = urlsplit(str(url))
    if parsed.scheme.lower() != "file":
        return False
    if parsed.netloc not in ("", "localhost"):
        return False
    try:
        target = os.path.normcase(os.path.realpath(url2pathname(unquote(parsed.path))))
        expected = os.path.normcase(os.path.realpath(str(entry_path)))
        return target == expected
    except Exception:
        return False


def _enable_win_per_monitor_dpi():
    """Enable Per-Monitor V2 DPI awareness on Windows before WinForms/WebView2 initializes."""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        # DPI_AWARENESS_CONTEXT_PER_MONITOR_AWARE_V2 = -4 (Windows 10 1703+ / Windows 11)
        user32 = ctypes.windll.user32
        user32.SetProcessDpiAwarenessContext.argtypes = [ctypes.c_void_p]
        user32.SetProcessDpiAwarenessContext.restype = ctypes.c_bool
        if user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4)):
            return
    except Exception:
        pass
    try:
        import ctypes

        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        pass


def apply_win11_titlebar_theme(title: str, theme: str, hwnd=None):
    """Sync Windows 11 DWM native titlebar dark/light mode and caption color with app theme."""
    if sys.platform != "win32":
        return
    try:
        import ctypes

        user32 = ctypes.windll.user32
        dwmapi = ctypes.windll.dwmapi
        user32.FindWindowW.argtypes = [ctypes.c_wchar_p, ctypes.c_wchar_p]
        user32.FindWindowW.restype = ctypes.c_void_p
        dwmapi.DwmSetWindowAttribute.argtypes = [
            ctypes.c_void_p,
            ctypes.c_uint,
            ctypes.c_void_p,
            ctypes.c_uint,
        ]
        target_hwnd = int(hwnd) if hwnd else user32.FindWindowW(None, title)
        if not target_hwnd:
            return
        is_dark = ctypes.c_int(0 if theme == "light" else 1)
        # DWMWA_USE_IMMERSIVE_DARK_MODE (20 on Win10 20H1+/Win11, 19 on older Win10)
        dwmapi.DwmSetWindowAttribute(target_hwnd, 20, ctypes.byref(is_dark), ctypes.sizeof(is_dark))
        dwmapi.DwmSetWindowAttribute(target_hwnd, 19, ctypes.byref(is_dark), ctypes.sizeof(is_dark))
        # DWMWA_CAPTION_COLOR (35 on Win11): COLORREF is 0x00BBGGRR
        # Light: #F2F4F7 -> 0x00F7F4F2 ; Dark: #21242B -> 0x002B2421
        caption = ctypes.c_int(0x00F7F4F2 if theme == "light" else 0x002B2421)
        dwmapi.DwmSetWindowAttribute(
            target_hwnd, 35, ctypes.byref(caption), ctypes.sizeof(caption)
        )
    except Exception:
        pass


def _show_fatal_notice(title: str, message: str):
    """Display a clear native notice when a required OS runtime (e.g. WebView2) is missing."""
    if sys.platform == "win32":
        try:
            import ctypes

            ctypes.windll.user32.MessageBoxW(None, str(message), str(title), 0x10)
            return
        except Exception:
            pass
    print(f"{title}: {message}", file=sys.stderr)


def _check_windows_renderer(controller):
    """Verify Windows has Edge WebView2 (or CEF) rather than deprecated MSHTML."""
    if sys.platform != "win32":
        return None
    init_err = None
    try:
        from webview.guilib import initialize as init_webview_guilib

        backend = init_webview_guilib()
        renderer = getattr(backend, "renderer", "unknown")
    except Exception as exc:
        renderer = "error"
        init_err = exc
    if renderer not in ("edgechromium", "cef"):
        msg = controller.t("dlg_webview2_missing")
        if init_err is not None:
            msg = f"{msg}\n\nDetails: {init_err}"
        _show_fatal_notice(
            f"Curve Digitizer v{__version__}",
            msg,
        )
        sys.exit(2)
    return renderer


def main(argv=None):
    """Launch the pywebview desktop workbench or headless runtime self-test."""
    args = sys.argv if argv is None else argv
    if any(flag in args[1:] for flag in ("-V", "--version")):
        print(f"Curve Digitizer {__version__}")
        return
    if any(flag in args[1:] for flag in ("-h", "--help")):
        print(
            f"Curve Digitizer {__version__}\n"
            "Usage: curve-digitizer [--version] [--check-runtime REPORT_JSON]"
        )
        return

    if len(args) == 3 and args[1] == "--check-runtime":
        # Never pollute a portable bundle directory with build/self-test preferences.
        report_file = Path(args[2]).resolve()
        os.environ.setdefault("CURVE_DIGITIZER_SETTINGS", str(report_file.with_suffix(".prefs.json")))
        controller = DigitizerController()
        try:
            from .runtime_check import check_runtime

            check_runtime(controller, str(report_file))
        except Exception as exc:
            report_file.write_text(
                json.dumps({"passed": False, "error": str(exc)}, indent=2), encoding="utf-8"
            )
            sys.exit(1)
        return

    import webview

    _enable_win_per_monitor_dpi()
    controller = DigitizerController()
    renderer = _check_windows_renderer(controller)
    api = DesktopApi(controller)
    entry = web_entry_path()
    entry_uri = entry.as_uri()
    title = controller.t("app_title", version=__version__)
    bg_hex = "#F2F4F7" if controller.theme == "light" else "#21242B"
    window = webview.create_window(
        title,
        url=entry_uri,
        js_api=api._create_js_bridge(),
        width=1440,
        height=900,
        min_size=(1060, 680),
        background_color=bg_hex,
        text_select=False,
    )
    api._bind_window(window)

    nav_hooked = [False]

    def _install_pre_navigation_guard():
        if nav_hooked[0]:
            return
        try:
            native = getattr(window, "native", None)
            wv = getattr(native, "webview", None)
            if wv is not None and hasattr(wv, "NavigationStarting"):
                def _on_nav_starting(_sender, nav_args):
                    try:
                        uri = str(getattr(nav_args, "Uri", "") or "")
                        if uri and not _is_allowed_local_url(uri, entry):
                            nav_args.Cancel = True
                    except Exception:
                        pass

                wv.NavigationStarting += _on_nav_starting
                nav_hooked[0] = True
        except Exception:
            pass

    def _on_shown():
        _install_pre_navigation_guard()
        apply_win11_titlebar_theme(window.title, controller.theme, hwnd=api._window_hwnd())

    def _guard_local_navigation():
        try:
            cur = window.get_current_url() or ""
            if cur and not _is_allowed_local_url(cur, entry):
                window.load_url(entry_uri)
        except Exception:
            pass

    window.events.before_show += _install_pre_navigation_guard
    window.events.shown += _on_shown
    window.events.loaded += _guard_local_navigation
    start_kwargs = {"debug": False}
    if renderer in ("edgechromium", "cef"):
        start_kwargs["gui"] = renderer
    webview.start(**start_kwargs)
