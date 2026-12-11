"""Small, optional local preferences. Never prevent startup on invalid settings."""

import json
import os
import sys
import tempfile
from pathlib import Path

from .i18n import normalize_language


def settings_path():
    """Return platform-appropriate path for user preferences."""
    override = os.environ.get("CURVE_DIGITIZER_SETTINGS")
    if override:
        return Path(override)
    if getattr(sys, "frozen", False):
        folder = Path(sys.executable).resolve().parent
        if (folder / "portable.flag").is_file():
            return folder / "data" / "preferences.json"
    if os.name == "nt":
        base = Path(os.environ.get("LOCALAPPDATA") or str(Path.home()))
    elif sys.platform == "darwin":
        base = Path.home() / "Library" / "Application Support"
    else:
        base = Path(os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config"))
    return base / "CurveDigitizer" / "preferences.json"


def load_preferences():
    """Load validated preferences, falling back to an empty dict on any error."""
    try:
        path = settings_path()
        if path.stat().st_size > 65536:
            return {}
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return {}
        recent = data.get("recent_files", [])
        last_dir = data.get("last_directory", "")
        result = {
            "recent_files": [p for p in recent if isinstance(p, str)][:6]
            if isinstance(recent, list)
            else [],
            "last_directory": last_dir if isinstance(last_dir, str) else "",
        }
        widths = data.get("panel_widths")
        if (
            isinstance(widths, list)
            and len(widths) == 2
            and all(type(v) in (int, float) and 0 < v < 10000 for v in widths)
        ):
            result["panel_widths"] = widths
        lang = normalize_language(data.get("language"))
        if lang:
            result["language"] = lang
        canvas_mat = data.get("canvas_mat")
        if canvas_mat in ("graphite", "mid", "light"):
            result["canvas_mat"] = canvas_mat
        theme = data.get("theme")
        if theme in ("dark", "light"):
            result["theme"] = theme
        if isinstance(data.get("preview_open"), bool):
            result["preview_open"] = data["preview_open"]
        return result
    except (OSError, ValueError):
        return {}


def save_preferences(data):
    """Atomically write preferences via a unique temp file; ignore OS errors to never block UX."""
    tmp_path = None
    try:
        path = settings_path()
        path.parent.mkdir(parents=True, exist_ok=True)
        fd, tmp_name = tempfile.mkstemp(dir=str(path.parent), prefix=".prefs_", suffix=".tmp")
        tmp_path = Path(tmp_name)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            json.dump(data, stream, ensure_ascii=False, indent=2)
            stream.flush()
        os.replace(tmp_path, path)
    except OSError:
        if tmp_path is not None:
            tmp_path.unlink(missing_ok=True)
