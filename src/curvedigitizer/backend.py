"""Pure-Python headless state controller and pywebview RPC bridge for Curve Digitizer."""

import base64
import ctypes
import io
import math
import os
import sys
import threading
from pathlib import Path
from statistics import median

from PIL import Image, ImageDraw, ImageGrab

from . import __version__
from .algorithms import TracingError, clip_trace_x, correct_trace, interp1d, smooth_trace, trace_curve
from .export import (
    atomic_write_bytes,
    format_export_rows_with_precision,
    write_csv,
    write_maxwell_tab,
)
from .i18n import TRANSLATIONS, detect_default_language, normalize_language, tr
from .preferences import load_preferences, save_preferences


def _render_pdf_page_from_bytes(pdf_bytes, page_index=0):
    """Render one page from PDF bytes using pypdfium2 (safe for non-ASCII Windows paths)."""
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(pdf_bytes)
    try:
        total = len(doc)
        if total == 0:
            raise ValueError("PDF has no pages.")
        idx = max(0, min(total - 1, int(page_index)))
        page = doc[idx]
        try:
            page_w = max(1.0, float(page.get_width()))
            page_h = max(1.0, float(page.get_height()))
            max_side = max(page_w, page_h)
            scale = max(2.0, min(4.0, 2400.0 / page_w))
            if max_side * scale > 4800.0:
                scale = max(0.5, 4800.0 / max_side)
            pil_img = page.render(scale=scale).to_pil()
            return pil_img.convert("RGB"), total, idx
        finally:
            page.close()
    finally:
        doc.close()


def _pdf_page_count_from_bytes(pdf_bytes):
    import pypdfium2 as pdfium

    doc = pdfium.PdfDocument(pdf_bytes)
    try:
        return len(doc)
    finally:
        doc.close()


def _to_rgb_on_white(img):
    """Composite transparent images (RGBA/LA/palette/tRNS, including 16-bit gray) onto white."""
    info = getattr(img, "info", {}) or {}
    has_trns = "transparency" in info
    if img.mode.startswith("I"):
        # Pillow's convert("RGBA") downshifts 16-bit grayscale before/without matching 16-bit tRNS keys.
        trns = info.get("transparency")
        trns_int = trns if isinstance(trns, int) else None
        getter = getattr(img, "get_flattened_data", img.getdata)
        raw = list(getter())
        is_16 = (
            img.mode.startswith("I;16")
            or (max(raw, default=0) > 255)
            or (trns_int is not None and trns_int > 255)
        )
        out = bytearray(len(raw))
        for i, v in enumerate(raw):
            if trns_int is not None and v == trns_int:
                out[i] = 255
            else:
                g = (v >> 8) if is_16 else v
                out[i] = 0 if g < 0 else (255 if g > 255 else g)
        gray = Image.frombytes("L", img.size, bytes(out))
        return gray.convert("RGB")
    has_alpha = img.mode in ("RGBA", "LA", "PA", "RGBa") or has_trns
    if has_alpha:
        rgba = img.convert("RGBA")
        bg = Image.new("RGB", rgba.size, (255, 255, 255))
        bg.paste(rgba, mask=rgba.getchannel("A"))
        return bg
    if img.mode == "RGB":
        return img.copy()
    return img.convert("RGB")


def _copy_text_to_clipboard(text: str, hwnd=None) -> bool:
    """Copy Unicode text to the Windows clipboard using a valid owner HWND per Win32 contract."""
    if sys.platform != "win32" or not hwnd:
        return False
    CF_UNICODETEXT = 13
    GMEM_MOVEABLE = 0x0002
    user32 = ctypes.windll.user32
    kernel32 = ctypes.windll.kernel32
    kernel32.GlobalAlloc.argtypes = [ctypes.c_uint, ctypes.c_size_t]
    kernel32.GlobalAlloc.restype = ctypes.c_void_p
    kernel32.GlobalLock.argtypes = [ctypes.c_void_p]
    kernel32.GlobalLock.restype = ctypes.c_void_p
    kernel32.GlobalUnlock.argtypes = [ctypes.c_void_p]
    kernel32.GlobalFree.argtypes = [ctypes.c_void_p]
    user32.OpenClipboard.argtypes = [ctypes.c_void_p]
    user32.SetClipboardData.argtypes = [ctypes.c_uint, ctypes.c_void_p]
    user32.SetClipboardData.restype = ctypes.c_void_p

    raw = (text + "\x00").encode("utf-16-le")
    h_mem = kernel32.GlobalAlloc(GMEM_MOVEABLE, len(raw))
    if not h_mem:
        return False
    ptr = kernel32.GlobalLock(h_mem)
    if not ptr:
        kernel32.GlobalFree(h_mem)
        return False
    try:
        ctypes.memmove(ptr, raw, len(raw))
    finally:
        kernel32.GlobalUnlock(h_mem)
    if not user32.OpenClipboard(int(hwnd)):
        kernel32.GlobalFree(h_mem)
        return False
    try:
        if not user32.EmptyClipboard():
            kernel32.GlobalFree(h_mem)
            return False
        if not user32.SetClipboardData(CF_UNICODETEXT, h_mem):
            kernel32.GlobalFree(h_mem)
            return False
        return True
    finally:
        user32.CloseClipboard()


def _build_sample_bh_pdf_bytes() -> bytes:
    """Build a compact in-memory vector PDF (Helvetica + anti-aliased B-H curves)."""
    pw, ph = 600.0, 400.0
    left, right, bottom, top = 72.0, 560.0, 62.0, 352.0  # PDF coordinates (y upward)
    w_span, h_span = right - left, top - bottom

    ops = []
    # White page background
    ops.append(f"1 1 1 rg 0 0 {pw:.1f} {ph:.1f} re f")

    # Minor vertical & horizontal gridlines (20 x 16 subdivisions)
    ops.append("0.93 0.94 0.96 RG 0.45 w")
    for i in range(1, 20):
        if i % 2 == 0:
            continue
        gx = left + i * w_span / 20.0
        ops.append(f"{gx:.2f} {bottom:.2f} m {gx:.2f} {top:.2f} l S")
    for j in range(1, 16):
        if j % 2 == 0:
            continue
        gy = bottom + j * h_span / 16.0
        ops.append(f"{left:.2f} {gy:.2f} m {right:.2f} {gy:.2f} l S")

    # Major gridlines (10 X divisions, 8 Y divisions)
    ops.append("0.84 0.87 0.90 RG 0.7 w")
    for i in range(1, 10):
        gx = left + i * w_span / 10.0
        ops.append(f"{gx:.2f} {bottom:.2f} m {gx:.2f} {top:.2f} l S")
    for j in range(1, 8):
        gy = bottom + j * h_span / 8.0
        ops.append(f"{left:.2f} {gy:.2f} m {right:.2f} {gy:.2f} l S")

    # Smooth curves starting cleanly at (0, 0) up to H=1000 A/m
    def curve_ops(fn, rgb_cmd, width_pt):
        lines = [f"{rgb_cmd} {width_pt:.2f} w 1 J 1 j"]
        steps = 200
        for k in range(steps + 1):
            fx = k / float(steps)
            h_val = fx * 1000.0
            b_val = fn(h_val)
            x = left + fx * w_span
            y = bottom + (b_val / 1.6) * h_span
            lines.append(f"{x:.2f} {y:.2f} {'m' if k == 0 else 'l'}")
        lines.append("S")
        return "\n".join(lines)

    # Secondary curve: 100 C (Crimson, lets users test colored-curve mode)
    ops.append(
        curve_ops(
            lambda h: 1.32 * math.tanh(h / 245.0) + 0.00009 * h,
            "0.78 0.19 0.24 RG",
            1.9,
        )
    )
    # Primary curve: 25 C (Deep slate black, classic B-H saturation knee)
    ops.append(
        curve_ops(
            lambda h: 1.48 * math.tanh(h / 210.0) + 0.00010 * h,
            "0.09 0.12 0.16 RG",
            2.2,
        )
    )

    # Crisp plot frame and outer tick marks
    ops.append(f"0.18 0.22 0.28 RG 1.1 w {left:.2f} {bottom:.2f} {w_span:.2f} {h_span:.2f} re S")
    ops.append("0.18 0.22 0.28 RG 0.9 w")
    for i in range(11):
        gx = left + i * w_span / 10.0
        ops.append(f"{gx:.2f} {bottom:.2f} m {gx:.2f} {bottom - 4.5:.2f} l S")
    for j in range(9):
        gy = bottom + j * h_span / 8.0
        ops.append(f"{left:.2f} {gy:.2f} m {left - 4.5:.2f} {gy:.2f} l S")

    # Clean legend card placed in uncluttered lower-right quadrant
    lx1, ly1, lw, lh = right - 148.0, bottom + 18.0, 134.0, 46.0
    ops.append(f"0.99 0.995 1 rg {lx1:.2f} {ly1:.2f} {lw:.2f} {lh:.2f} re f")
    ops.append(f"0.78 0.82 0.87 RG 0.7 w {lx1:.2f} {ly1:.2f} {lw:.2f} {lh:.2f} re S")
    ops.append(f"0.09 0.12 0.16 RG 2.1 w {lx1 + 10:.2f} {ly1 + 31:.2f} m {lx1 + 34:.2f} {ly1 + 31:.2f} l S")
    ops.append(f"0.78 0.19 0.24 RG 1.8 w {lx1 + 10:.2f} {ly1 + 14:.2f} m {lx1 + 34:.2f} {ly1 + 14:.2f} l S")

    # Vector Helvetica typography (title, axes, ticks, legend)
    def text_op(font_tag, size, x, y, txt, rgb="0.18 0.22 0.28"):
        safe = txt.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")
        return f"BT /{font_tag} {size:.1f} Tf {rgb} rg 1 0 0 1 {x:.2f} {y:.2f} Tm ({safe}) Tj ET"

    ops.append(
        text_op(
            "F2",
            12.0,
            left + 95.0,
            top + 18.0,
            "Sample Silicon Steel B-H Magnetization Curve",
            "0.10 0.14 0.20",
        )
    )
    ops.append(text_op("F2", 10.0, left + 165.0, 20.0, "Magnetic Field Strength H (A/m)", "0.18 0.22 0.28"))
    ops.append(text_op("F2", 10.0, 14.0, top + 16.0, "Flux Density B (T)", "0.18 0.22 0.28"))

    for i in range(11):
        gx = left + i * w_span / 10.0
        lbl = str(i * 100)
        offset = len(lbl) * 2.5
        ops.append(text_op("F1", 8.8, gx - offset, bottom - 16.0, lbl, "0.24 0.29 0.36"))
    for j in range(9):
        gy = bottom + j * h_span / 8.0
        lbl = f"{j * 0.2:.1f}"
        ops.append(text_op("F1", 8.8, left - 22.0, gy - 3.0, lbl, "0.24 0.29 0.36"))

    ops.append(text_op("F1", 8.8, lx1 + 41.0, ly1 + 28.0, "25 C (Primary)", "0.12 0.16 0.22"))
    ops.append(text_op("F1", 8.8, lx1 + 41.0, ly1 + 11.0, "100 C (Color)", "0.65 0.14 0.19"))

    stream = ("\n".join(ops) + "\n").encode("ascii")
    objects = [
        b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n",
        b"2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj\n",
        (
            f"3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 {pw:.0f} {ph:.0f}] "
            "/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >> endobj\n"
        ).encode("ascii"),
        b"4 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica >> endobj\n",
        b"5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold >> endobj\n",
        f"6 0 obj << /Length {len(stream)} >> stream\n".encode("ascii") + stream + b"endstream endobj\n",
    ]
    out = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(out))
        out.extend(obj)
    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets[1:]:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(
        f"trailer << /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(out)


def _generate_sample_bh_plot() -> Image.Image:
    """Render a publication-grade anti-aliased B-H plot via pypdfium2 (with 2x SSAA fallback)."""
    try:
        import pypdfium2 as pdfium

        pdf_bytes = _build_sample_bh_pdf_bytes()
        doc = pdfium.PdfDocument(pdf_bytes)
        try:
            page = doc[0]
            try:
                pil_img = page.render(scale=2.0).to_pil()
                return pil_img.convert("RGB")
            finally:
                page.close()
        finally:
            doc.close()
    except Exception:
        # 2x supersampled Pillow fallback (never blocks even without pypdfium2)
        w, h = 1920, 1280
        left, right, top, bottom = 220, 1780, 140, 1080
        img = Image.new("RGB", (w, h), (255, 255, 255))
        draw = ImageDraw.Draw(img)
        for i in range(1, 10):
            gx = round(left + i * (right - left) / 10.0)
            draw.line((gx, top, gx, bottom), fill=(224, 229, 236), width=2)
        for j in range(1, 8):
            gy = round(bottom - j * (bottom - top) / 8.0)
            draw.line((left, gy, right, gy), fill=(224, 229, 236), width=2)
        dark_pts, red_pts = [], []
        for x in range(left, right + 1, 2):
            fx = (x - left) / float(right - left)
            h_val = fx * 1000.0
            b_dark = 1.48 * math.tanh(h_val / 210.0) + 0.00010 * h_val
            b_red = 1.32 * math.tanh(h_val / 245.0) + 0.00009 * h_val
            dark_pts.append((x, bottom - (b_dark / 1.6) * (bottom - top)))
            red_pts.append((x, bottom - (b_red / 1.6) * (bottom - top)))
        draw.line(red_pts, fill=(198, 48, 62), width=6)
        draw.line(dark_pts, fill=(24, 30, 40), width=7)
        draw.rectangle((left, top, right, bottom), outline=(38, 44, 54), width=4)
        return img.resize((960, 640), Image.Resampling.LANCZOS)


def _encode_image_data_url(img):
    """Encode PIL RGB image to a compact PNG data URL for lossless canvas/loupe inspection."""
    buf = io.BytesIO()
    img.save(buf, format="PNG", optimize=False)
    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/png;base64,{b64}"


class DigitizerController:
    """Headless stateful engine shared by the desktop WebView UI, tests, and runtime check."""

    def __init__(self):
        self.preferences = load_preferences()
        self.language = self.preferences.get("language") or detect_default_language()
        self.theme = self.preferences.get("theme", "dark")
        default_mat = "light" if self.theme == "light" else "graphite"
        self.canvas_mat = self.preferences.get("canvas_mat", default_mat)
        self.preview_open = self.preferences.get("preview_open", True)

        self.image = None
        self.image_path = None
        self.image_name = ""
        self.image_data_url = None
        self._image_version = 0
        self._pending_pdf_bytes = None
        self._pending_pdf_name = None
        self._pending_pdf_path = None
        self._pending_pdf_token = 0

        self.roi_pts = []
        self.xmin = "0"
        self.xmax = "1"
        self.ymin = "0"
        self.ymax = "1"
        self.log_x = False
        self.log_y = False

        self.seed_points = []
        self._raw_trace_px = []
        self._trace_guides = []
        self.trace_px = []
        self.trace_dirty = False
        self.dark = True
        self.auto_smooth = True
        self.bound_to_guides = False
        self.tolerance = 55
        self.window = 35

        self.manual_px = []
        self.manual_history = []
        self.prefer_manual = True
        self.correction_method = "smooth"
        self.radius = 60
        self.trim_xmin = ""
        self.trim_xmax = ""
        self._correction_cache = None

        self.npts = 300
        self.preview_count = "6"
        self.active_step = 0  # 0=welcome, 1=cal, 2=trace, 3=refine, 4=export
        self.mode = None  # None | roi | seed | manual | trim | pan
        self.last_edit_kind = None
        self.status_key = "status_init"
        self.status_kwargs = {}

    def t(self, key, **kwargs):
        return tr(self.language, key, **kwargs)

    def _set_status(self, key, **kwargs):
        self.status_key = key
        self.status_kwargs = kwargs

    def _persist_prefs(self):
        self.preferences["language"] = self.language
        self.preferences["theme"] = self.theme
        self.preferences["canvas_mat"] = self.canvas_mat
        self.preferences["preview_open"] = self.preview_open
        save_preferences(self.preferences)

    def _remember_file(self, path):
        if not path:
            return
        recent = [p for p in self.preferences.get("recent_files", []) if p != path]
        recent.insert(0, path)
        self.preferences["recent_files"] = recent[:6]
        self.preferences["last_directory"] = str(Path(path).parent)
        self._persist_prefs()

    # --- Preferences & Global Controls ---

    def set_language(self, lang, persist=True):
        normalized = normalize_language(lang)
        if normalized and normalized != self.language:
            self.language = normalized
            if persist:
                self._persist_prefs()
        return self.get_state()

    def set_theme(self, theme):
        if theme in ("dark", "light") and theme != self.theme:
            self.theme = theme
            if theme == "light" and self.canvas_mat == "graphite":
                self.canvas_mat = "light"
            elif theme == "dark" and self.canvas_mat == "light":
                self.canvas_mat = "graphite"
            self._persist_prefs()
        return self.get_state()

    def set_canvas_mat(self, mat):
        if mat in ("graphite", "mid", "light"):
            self.canvas_mat = mat
            self._persist_prefs()
        return self.get_state()

    def set_preview_open(self, is_open):
        self.preview_open = bool(is_open)
        self._persist_prefs()
        return self.get_state()

    def set_step(self, step):
        step = int(step)
        if step not in (0, 1, 2, 3, 4):
            return self.get_state()
        if self.image is None:
            # Allow inspecting & pre-configuring steps 1..4 before loading a plot;
            # clicking the already-active rail item collapses back to pure welcome (step 0).
            self.active_step = 0 if (step == self.active_step or step == 0) else step
            self.mode = None
            return self.get_state()
        if step == 0:
            self.active_step = 1
            return self.get_state()
        self.active_step = step
        if step == 1:
            if len(self.roi_pts) != 2:
                self.mode = "roi"
            elif self.mode in ("seed", "manual", "trim"):
                self.mode = None
        elif step == 2 and len(self.roi_pts) == 2:
            if not self.trace_px and not self.seed_points:
                self.mode = "seed"
            elif self.mode not in (None, "pan"):
                self.mode = None
        elif step == 4:
            self.mode = None
        elif self.mode not in (None, "pan"):
            self.mode = None
        return self.get_state()

    def set_mode(self, mode):
        if mode not in (None, "roi", "seed", "manual", "trim", "pan"):
            return self.get_state()
        if mode == "roi" and self.image is None:
            return self.get_state(error=self.t("dlg_need_image"))
        if mode in ("seed", "manual", "trim") and len(self.roi_pts) != 2:
            return self.get_state(error=self.t("dlg_need_roi"))
        if mode == "roi":
            self.reset_curve()
            self.active_step = 1
            self.mode = "roi"
            self._set_status("status_roi_start")
        elif mode == "seed":
            self.active_step = 2
            self.mode = "seed"
            self._set_status("status_seed_start")
        elif mode == "manual":
            self.active_step = 3
            self.mode = "manual"
            self._set_status("status_manual_start")
        elif mode == "trim":
            self.active_step = 3
            self.mode = "trim"
            self._set_status("status_trim_start")
        else:
            if self.mode == "roi" and len(self.roi_pts) == 1:
                self.roi_pts = []
            self.mode = mode
        return self.get_state()

    # --- Image / PDF Loading ---

    def accept_image(self, img, path=None, display_name=None):
        rgb = _to_rgb_on_white(img)
        self.image = rgb
        self.image_path = str(path) if path else None
        self.image_name = display_name or (os.path.basename(path) if path else self.t("clipboard_image"))
        self.image_data_url = _encode_image_data_url(rgb)
        self._image_version += 1
        # Invalidate any previously pending PDF page-picker session whenever a new document loads.
        self._pending_pdf_token += 1
        self._pending_pdf_bytes = None
        self._pending_pdf_name = None
        self._pending_pdf_path = None
        self.reset_curve()
        self.active_step = 1
        self.mode = "roi"
        self._set_status("status_opened", filename=self.image_name, w=rgb.width, h=rgb.height)
        if path:
            self._remember_file(str(path))
        return self.get_state(include_image=True)

    def open_file(self, path, page_index=None):
        p = Path(path)
        if not p.is_file():
            # Remove stale missing entry from recent_files only on explicit open failure.
            recent = self.preferences.get("recent_files", [])
            if str(path) in recent:
                self.preferences["recent_files"] = [r for r in recent if r != str(path)]
                self._persist_prefs()
            return self.get_state(error=f"{self.t('dlg_open_err')}: {path}")
        try:
            if p.suffix.lower() == ".pdf":
                pdf_bytes = p.read_bytes()
                total = _pdf_page_count_from_bytes(pdf_bytes)
                if total > 1 and page_index is None:
                    self._pending_pdf_token += 1
                    self._pending_pdf_bytes = pdf_bytes
                    self._pending_pdf_name = p.name
                    self._pending_pdf_path = str(p)
                    return {
                        "ok": True,
                        "needs_page": True,
                        "token": self._pending_pdf_token,
                        "page_count": total,
                        "filename": p.name,
                        "path": str(p),
                    }
                img, _, used = _render_pdf_page_from_bytes(pdf_bytes, 0 if page_index is None else page_index)
                label = f"{p.name} (p.{used + 1})" if total > 1 else p.name
                return self.accept_image(img, path=str(p), display_name=label)
            with Image.open(p) as loaded:
                img = _to_rgb_on_white(loaded)
            return self.accept_image(img, path=str(p), display_name=p.name)
        except Exception as exc:
            self._set_status("status_open_failed")
            return self.get_state(error=f"{self.t('dlg_open_err')}: {exc}")

    def open_bytes(self, filename, b64_data, page_index=None):
        try:
            raw = base64.b64decode(b64_data)
            ext = Path(filename).suffix.lower()
            if ext == ".pdf":
                total = _pdf_page_count_from_bytes(raw)
                if total > 1 and page_index is None:
                    self._pending_pdf_token += 1
                    self._pending_pdf_bytes = raw
                    self._pending_pdf_name = filename
                    self._pending_pdf_path = None
                    return {
                        "ok": True,
                        "needs_page": True,
                        "token": self._pending_pdf_token,
                        "page_count": total,
                        "filename": filename,
                        "path": None,
                    }
                img, _, used = _render_pdf_page_from_bytes(raw, 0 if page_index is None else page_index)
                label = f"{filename} (p.{used + 1})" if total > 1 else filename
                return self.accept_image(img, path=None, display_name=label)
            with Image.open(io.BytesIO(raw)) as loaded:
                img = _to_rgb_on_white(loaded)
            return self.accept_image(img, path=None, display_name=filename)
        except Exception as exc:
            return self.get_state(error=f"{self.t('dlg_open_err')}: {exc}")

    def confirm_pdf_page(self, page_number, token=None):
        if self._pending_pdf_bytes is None:
            return self.get_state(error="No pending PDF.")
        if token is not None and int(token) != self._pending_pdf_token:
            return self.get_state(error="Stale PDF page selection.")
        try:
            idx = max(0, int(page_number) - 1)
            img, total, used = _render_pdf_page_from_bytes(self._pending_pdf_bytes, idx)
            name = self._pending_pdf_name or "document.pdf"
            path = self._pending_pdf_path
            label = f"{name} (p.{used + 1})" if total > 1 else name
            self._pending_pdf_bytes = None
            self._pending_pdf_name = None
            self._pending_pdf_path = None
            return self.accept_image(img, path=path, display_name=label)
        except Exception as exc:
            return self.get_state(error=f"{self.t('dlg_open_err')}: {exc}")

    def cancel_pdf_page(self, token=None):
        if token is None or int(token) == self._pending_pdf_token:
            self._pending_pdf_bytes = None
            self._pending_pdf_name = None
            self._pending_pdf_path = None
            self._set_status("status_pdf_cancelled")
        return self.get_state()

    def close_image(self):
        self.image = None
        self.image_path = None
        self.image_name = ""
        self.image_data_url = None
        self._image_version += 1
        self._pending_pdf_bytes = None
        self._pending_pdf_name = None
        self._pending_pdf_path = None
        # Keep token strictly monotonic across closes so stale prompts can never match future PDFs.
        self._pending_pdf_token += 1
        self.reset_curve()
        self.active_step = 0
        self._set_status("status_init")
        return self.get_state(include_image=True)

    def load_sample_curve(self):
        img = _generate_sample_bh_plot()
        self.accept_image(img, path=None, display_name="Sample_BH_Curve.png")
        self.xmin = "0"
        self.xmax = "1000"
        self.ymin = "0"
        self.ymax = "1.6"
        self.log_x = False
        self.log_y = False
        self._set_status("status_sample_loaded")
        return self.get_state(include_image=True)

    def paste_clipboard(self):
        try:
            clip = ImageGrab.grabclipboard()
        except Exception as exc:
            return self.get_state(error=f"{self.t('dlg_paste_err')}: {exc}")
        if isinstance(clip, Image.Image):
            return self.accept_image(clip, path=None, display_name=self.t("clipboard_image"))
        if isinstance(clip, list) and clip:
            return self.open_file(clip[0])
        return self.get_state(error=self.t("dlg_clipboard_empty"))

    # --- Curve Reset & Calibration ---

    def reset_curve(self):
        self.roi_pts = []
        self.seed_points = []
        self._raw_trace_px = []
        self._trace_guides = []
        self.trace_px = []
        self.trace_dirty = False
        self.manual_px = []
        self.manual_history = []
        self.trim_xmin = ""
        self.trim_xmax = ""
        self._correction_cache = None
        self.mode = None
        self.last_edit_kind = None

    def set_roi(self, points):
        if self.image is None:
            return self.get_state(error=self.t("dlg_need_image"))
        if len(points) == 1:
            x, y = self._clamp_img_pt(points[0][0], points[0][1])
            self.roi_pts = [(x, y)]
            self._set_status("status_roi_1")
            return self.get_state()
        if len(points) == 2:
            x1, y1 = self._clamp_img_pt(points[0][0], points[0][1])
            x2, y2 = self._clamp_img_pt(points[1][0], points[1][1])
            l, r = sorted((x1, x2))
            t, b = sorted((y1, y2))
            if r - l < 4 or b - t < 4:
                return self.get_state(error=self.t("err_invalid_roi"))
            self.roi_pts = [(l, b), (r, t)]
            self.mode = None
            self.active_step = 1
            self._set_status("status_roi_done")
            return self.get_state()
        return self.get_state()

    def _clamp_img_pt(self, x, y):
        w, h = self.image.size
        return max(0, min(w - 1, int(round(x)))), max(0, min(h - 1, int(round(y))))

    def update_axes(self, xmin=None, xmax=None, ymin=None, ymax=None, log_x=None, log_y=None):
        if xmin is not None:
            self.xmin = str(xmin)
        if xmax is not None:
            self.xmax = str(xmax)
        if ymin is not None:
            self.ymin = str(ymin)
        if ymax is not None:
            self.ymax = str(ymax)
        if log_x is not None:
            self.log_x = bool(log_x)
        if log_y is not None:
            self.log_y = bool(log_y)
        return self.get_state()

    def validate_axes(self):
        try:
            xmin = float(self.xmin)
            xmax = float(self.xmax)
            ymin = float(self.ymin)
            ymax = float(self.ymax)
            if not all(math.isfinite(v) for v in (xmin, xmax, ymin, ymax)) or xmax == xmin or ymax == ymin:
                return None, self.t("dlg_axis_invalid")
            if self.log_x and (xmin <= 0 or xmax <= 0):
                return None, self.t("dlg_logx_err")
            if self.log_y and (ymin <= 0 or ymax <= 0):
                return None, self.t("dlg_logy_err")
            # Validate transformed axis spans and endpoint round-trip finiteness
            # (prevents division by zero on adjacent ~1e300 floats and 10**x overflow near 1e308).
            x0, x1 = (math.log10(xmin), math.log10(xmax)) if self.log_x else (xmin, xmax)
            y0, y1 = (math.log10(ymin), math.log10(ymax)) if self.log_y else (ymin, ymax)
            x_span = x1 - x0
            y_span = y1 - y0
            if not (
                math.isfinite(x_span)
                and math.isfinite(y_span)
                and x_span != 0.0
                and y_span != 0.0
            ):
                return None, self.t("dlg_axis_invalid")
            if self.log_x:
                for probe in (x0, x0 + 0.5 * x_span, x1):
                    v = 10.0**probe
                    if not math.isfinite(v) or v <= 0.0:
                        return None, self.t("dlg_axis_invalid")
            if self.log_y:
                for probe in (y0, y0 + 0.5 * y_span, y1):
                    v = 10.0**probe
                    if not math.isfinite(v) or v <= 0.0:
                        return None, self.t("dlg_axis_invalid")
            return (xmin, xmax, ymin, ymax), None
        except (ValueError, OverflowError):
            return None, self.t("dlg_axis_invalid")

    def _in_roi(self, x, y):
        if len(self.roi_pts) != 2:
            return False
        (l, b), (r, t) = self.roi_pts
        return l <= x <= r and t <= y <= b

    # --- Step 02: Guides & Auto Trace ---

    def add_seed(self, x, y):
        if len(self.roi_pts) != 2:
            return self.get_state(error=self.t("dlg_need_roi"))
        px, py = self._clamp_img_pt(x, y)
        if not self._in_roi(px, py):
            return self.get_state(error=self.t("err_guides_outside_roi"))
        # Deduplicate same-X column guide collisions so distinct-X count stays consistent.
        self.seed_points = [pt for pt in self.seed_points if pt[0] != px]
        self.seed_points.append((px, py))
        self.trace_dirty = bool(self.trace_px)
        self.last_edit_kind = "seed"
        self.active_step = 2
        self._set_status("status_seed_added", count=len(self.seed_points))
        return self.get_state()

    def move_seed(self, index, x, y):
        idx = int(index)
        if not (0 <= idx < len(self.seed_points)) or len(self.roi_pts) != 2:
            return self.get_state()
        (l, b), (r, t) = self.roi_pts
        px = max(l, min(r, int(round(x))))
        py = max(t, min(b, int(round(y))))
        if self.seed_points[idx] == (px, py):
            return self.get_state()
        # Keep seed indices stable during drag (never delete another guide when passing its X column).
        self.seed_points[idx] = (px, py)
        self.trace_dirty = bool(self.trace_px)
        self.last_edit_kind = "seed"
        return self.get_state()

    def delete_seed(self, index):
        idx = int(index)
        if 0 <= idx < len(self.seed_points):
            self.seed_points.pop(idx)
            self.trace_dirty = bool(self.trace_px)
            self._set_status("status_seed_undo", count=len(self.seed_points))
        return self.get_state()

    def undo_seed(self):
        if self.seed_points:
            self.seed_points.pop()
            self.trace_dirty = bool(self.trace_px)
            self._set_status("status_seed_undo", count=len(self.seed_points))
        return self.get_state()

    def clear_seeds(self):
        self.seed_points = []
        self.trace_dirty = bool(self.trace_px)
        self._set_status("status_seed_clear")
        return self.get_state()

    def update_trace_params(
        self, dark=None, auto_smooth=None, bound_to_guides=None, tolerance=None, window=None
    ):
        trace_affecting_changed = False
        if dark is not None:
            new_dark = bool(dark)
            if new_dark != self.dark:
                self.dark = new_dark
                trace_affecting_changed = True
        if bound_to_guides is not None:
            new_bound = bool(bound_to_guides)
            if new_bound != self.bound_to_guides:
                self.bound_to_guides = new_bound
                trace_affecting_changed = True
        if tolerance is not None:
            try:
                new_tol = max(5, min(200, int(tolerance)))
                if new_tol != self.tolerance:
                    self.tolerance = new_tol
                    trace_affecting_changed = True
            except (ValueError, TypeError):
                pass
        if window is not None:
            try:
                new_win = max(3, min(300, int(window)))
                if new_win != self.window:
                    self.window = new_win
                    trace_affecting_changed = True
            except (ValueError, TypeError):
                pass
        if trace_affecting_changed and self.trace_px:
            self.trace_dirty = True
        if auto_smooth is not None:
            self.auto_smooth = bool(auto_smooth)
            self.refresh_auto_smoothing()
        return self.get_state()

    def refresh_auto_smoothing(self):
        if not self._raw_trace_px:
            return
        if self.auto_smooth:
            self.trace_px = smooth_trace(self._raw_trace_px, self._trace_guides)
        else:
            self.trace_px = [(x, int(round(y))) for x, y in self._raw_trace_px]
        self._correction_cache = None

    def auto_trace(self):
        if self.image is None or len(self.roi_pts) != 2 or not self.seed_points:
            return self.get_state(error=self.t("dlg_need_trace_inputs"))
        vals, axis_err = self.validate_axes()
        if axis_err:
            return self.get_state(error=axis_err)
        try:
            pts = trace_curve(
                self.image,
                self.roi_pts,
                self.seed_points,
                self.tolerance,
                self.window,
                self.dark,
                bound_to_guides=self.bound_to_guides,
            )
        except TracingError as exc:
            return self.get_state(error=self.t(f"err_{exc.code}"))
        except ValueError as exc:
            return self.get_state(error=str(exc))

        self._raw_trace_px = [(int(x), float(y)) for x, y in pts]
        self._trace_guides = list(self.seed_points)
        self.refresh_auto_smoothing()
        self.trace_dirty = False
        self.mode = None
        self.active_step = 2
        self._set_status("status_trace_done", pts=len(pts), guides=len(self.seed_points))
        return self.get_state()

    # --- Step 03: Refinement Anchors & X-Trimming ---

    def add_manual(self, x, y):
        if len(self.roi_pts) != 2 or self.image is None:
            return self.get_state(error=self.t("dlg_need_roi"))
        fx, fy = float(x), float(y)
        if not (math.isfinite(fx) and math.isfinite(fy)):
            return self.get_state()
        w, h = self.image.size
        px = max(0.0, min(float(w - 1), fx))
        py = max(0.0, min(float(h - 1), fy))
        if not self._in_roi(px, py):
            return self.get_state()
        self.manual_history.append(list(self.manual_px))
        self.manual_px.append((px, py))
        self.last_edit_kind = "manual"
        self.active_step = 3
        self._correction_cache = None
        self._set_status("status_manual_added", count=len(self.manual_px))
        return self.get_state()

    def move_manual(self, index, x, y, record_history=False):
        idx = int(index)
        if not (0 <= idx < len(self.manual_px)) or len(self.roi_pts) != 2:
            return self.get_state()
        fx, fy = float(x), float(y)
        if not (math.isfinite(fx) and math.isfinite(fy)):
            return self.get_state()
        if record_history:
            self.manual_history.append(list(self.manual_px))
        (l, b), (r, t) = self.roi_pts
        px = max(float(l), min(float(r), fx))
        py = max(float(t), min(float(b), fy))
        self.manual_px[idx] = (px, py)
        self.last_edit_kind = "manual"
        self._correction_cache = None
        return self.get_state()

    def delete_manual(self, index):
        idx = int(index)
        if 0 <= idx < len(self.manual_px):
            self.manual_history.append(list(self.manual_px))
            self.manual_px.pop(idx)
            self._correction_cache = None
            self._set_status("status_manual_undo")
        return self.get_state()

    def undo_manual(self):
        if self.manual_history:
            self.manual_px = self.manual_history.pop()
        elif self.manual_px:
            self.manual_px.pop()
        self._correction_cache = None
        self._set_status("status_manual_undo")
        return self.get_state()

    def clear_manual(self):
        if self.manual_px:
            self.manual_history.append(list(self.manual_px))
        self.manual_px = []
        self._correction_cache = None
        self._set_status("status_manual_clear")
        return self.get_state()

    def update_refine_params(
        self, prefer_manual=None, method=None, radius=None, trim_xmin=None, trim_xmax=None
    ):
        if prefer_manual is not None:
            self.prefer_manual = bool(prefer_manual)
            self._correction_cache = None
        if method in ("smooth", "linear"):
            self.correction_method = method
            self._correction_cache = None
        if radius is not None:
            try:
                self.radius = max(5, min(300, int(radius)))
                self._correction_cache = None
            except (ValueError, TypeError):
                pass
        if trim_xmin is not None:
            self.trim_xmin = str(trim_xmin)
        if trim_xmax is not None:
            self.trim_xmax = str(trim_xmax)
        return self.get_state()

    def data_x_to_px(self, x_val):
        if len(self.roi_pts) != 2:
            return None
        vals, err = self.validate_axes()
        if err:
            return None
        xmin, xmax, _, _ = vals
        (l, _), (r, _) = self.roi_pts
        try:
            if self.log_x:
                if x_val <= 0 or not math.isfinite(x_val):
                    return None
                denom = math.log10(xmax) - math.log10(xmin)
                if denom == 0.0 or not math.isfinite(denom):
                    return None
                fx = (math.log10(x_val) - math.log10(xmin)) / denom
            else:
                denom = xmax - xmin
                if denom == 0.0 or not math.isfinite(denom):
                    return None
                fx = (x_val - xmin) / denom
            px = l + fx * (r - l)
            return px if math.isfinite(px) else None
        except (ValueError, OverflowError, ZeroDivisionError):
            return None

    def px_to_data(self, x, y):
        if len(self.roi_pts) != 2:
            return None
        vals, err = self.validate_axes()
        if err:
            return None
        xmin, xmax, ymin, ymax = vals
        (l, b), (r, t) = self.roi_pts
        fx = min(1.0, max(0.0, (x - l) / (r - l)))
        fy = min(1.0, max(0.0, (b - y) / (b - t)))
        try:
            if self.log_x:
                xv = 10.0 ** (math.log10(xmin) + fx * (math.log10(xmax) - math.log10(xmin)))
            else:
                xv = xmin + fx * (xmax - xmin)
            if self.log_y:
                yv = 10.0 ** (math.log10(ymin) + fy * (math.log10(ymax) - math.log10(ymin)))
            else:
                yv = ymin + fy * (ymax - ymin)
            if not (math.isfinite(xv) and math.isfinite(yv)):
                return None
        except (ValueError, OverflowError):
            return None
        return xv, yv

    def validate_trim(self):
        """Parse trim_xmin / trim_xmax into pixel bounds plus any validation error."""
        if len(self.roi_pts) != 2:
            return None, None, None
        raw_lo = self.trim_xmin.strip()
        raw_hi = self.trim_xmax.strip()
        if not raw_lo and not raw_hi:
            return None, None, None
        _, axis_err = self.validate_axes()
        if axis_err:
            return None, None, axis_err
        px_lo = px_hi = None
        if raw_lo:
            try:
                v = float(raw_lo)
                if not math.isfinite(v) or (self.log_x and v <= 0.0):
                    return None, None, self.t("dlg_trim_invalid")
                px_lo = self.data_x_to_px(v)
                if px_lo is None:
                    return None, None, self.t("dlg_trim_invalid")
            except ValueError:
                return None, None, self.t("dlg_trim_invalid")
        if raw_hi:
            try:
                v = float(raw_hi)
                if not math.isfinite(v) or (self.log_x and v <= 0.0):
                    return None, None, self.t("dlg_trim_invalid")
                px_hi = self.data_x_to_px(v)
                if px_hi is None:
                    return None, None, self.t("dlg_trim_invalid")
            except ValueError:
                return None, None, self.t("dlg_trim_invalid")
        if px_lo is not None and px_hi is not None and px_lo > px_hi:
            px_lo, px_hi = px_hi, px_lo
        return px_lo, px_hi, None

    def get_trim_px_bounds(self):
        px_lo, px_hi, _ = self.validate_trim()
        return px_lo, px_hi

    def set_trim_handle_px(self, side, px_x):
        if len(self.roi_pts) != 2:
            return self.get_state()
        untrimmed = self.get_corrected_trace_px(apply_trim=False)
        if not untrimmed:
            return self.get_state()
        full_lo, full_hi = float(untrimmed[0][0]), float(untrimmed[-1][0])
        cur_lo, cur_hi, _ = self.validate_trim()
        left_px = full_lo if cur_lo is None else max(full_lo, min(full_hi, cur_lo))
        right_px = full_hi if cur_hi is None else max(full_lo, min(full_hi, cur_hi))
        (l, b), (r, _) = self.roi_pts
        val_px = max(float(l), min(float(r), float(px_x)))
        if side == "left":
            val_px = min(val_px, right_px - 1.0)
        else:
            val_px = max(val_px, left_px + 1.0)
        phys = self.px_to_data(val_px, b)
        if phys is None:
            return self.get_state()
        # Preserve round-trip pixel accuracy even on high-offset axes (e.g. 1e9..1e9+1).
        formatted = f"{phys[0]:.17g}"
        for spec in (".12g", ".15g", ".17g"):
            cand = format(phys[0], spec)
            rt_px = self.data_x_to_px(float(cand))
            if rt_px is not None and abs(rt_px - val_px) <= 1e-5:
                formatted = cand
                break
        if side == "left":
            self.trim_xmin = formatted
        else:
            self.trim_xmax = formatted
        self._set_status("status_trim_updated")
        return self.get_state()

    def clear_trim(self):
        self.trim_xmin = ""
        self.trim_xmax = ""
        self._set_status("status_trim_reset")
        return self.get_state()

    # --- Corrected Trace & Resampled Export ---

    def get_corrected_trace_px(self, apply_trim=True):
        if not self.manual_px or not self.prefer_manual:
            base = list(self.trace_px)
        else:
            key = (
                tuple(self.trace_px),
                tuple(self.manual_px),
                self.prefer_manual,
                self.radius,
                self.correction_method,
            )
            if self._correction_cache is None or self._correction_cache[0] != key:
                result = correct_trace(
                    self.trace_px, self.manual_px, self.prefer_manual, self.radius, self.correction_method
                )
                if len(self.roi_pts) == 2:
                    (_, b), (_, t) = self.roi_pts
                    result = [(x, min(b, max(t, y))) for x, y in result]
                self._correction_cache = (key, result)
            base = list(self._correction_cache[1])
        if not apply_trim or not base:
            return base
        x_lo, x_hi = self.get_trim_px_bounds()
        if x_lo is None and x_hi is None:
            return base
        return clip_trace_x(base, x_lo, x_hi)

    def has_exportable_curve(self, apply_trim=True):
        if not self.trace_px and not self.manual_px:
            return False
        return len(self.get_corrected_trace_px(apply_trim=apply_trim)) >= 2

    def update_export_params(self, npts=None, preview_count=None):
        if npts is not None:
            try:
                self.npts = max(2, min(10000, int(npts)))
            except (ValueError, TypeError):
                pass
        if preview_count is not None:
            self.preview_count = str(preview_count)
        return self.get_state()

    def get_export_points(self):
        pts = self.get_corrected_trace_px()
        if not pts:
            return []
        vals, err = self.validate_axes()
        if err:
            return []
        xmin, xmax, ymin, ymax = vals
        (l, b), (r, t) = self.roi_pts
        n = int(self.npts)
        if not 2 <= n <= 10000:
            raise ValueError(self.t("dlg_npts_range"))

        inv_dx = 1.0 / (r - l)
        inv_dy = 1.0 / (b - t)
        if self.log_x:
            x0, x_span = math.log10(xmin), math.log10(xmax) - math.log10(xmin)
        else:
            x0, x_span = xmin, xmax - xmin
        if self.log_y:
            y0, y_span = math.log10(ymin), math.log10(ymax) - math.log10(ymin)
        else:
            y0, y_span = ymin, ymax - ymin

        pairs = []
        try:
            for px, py in pts:
                fx = min(1.0, max(0.0, (px - l) * inv_dx))
                fy = min(1.0, max(0.0, (b - py) * inv_dy))
                if self.log_x:
                    xv = xmin if fx <= 0.0 else (xmax if fx >= 1.0 else 10.0 ** (x0 + fx * x_span))
                else:
                    xv = xmin if fx <= 0.0 else (xmax if fx >= 1.0 else x0 + fx * x_span)
                if self.log_y:
                    yv = ymin if fy <= 0.0 else (ymax if fy >= 1.0 else 10.0 ** (y0 + fy * y_span))
                else:
                    yv = ymin if fy <= 0.0 else (ymax if fy >= 1.0 else y0 + fy * y_span)
                if not (math.isfinite(xv) and math.isfinite(yv)):
                    raise ValueError(self.t("preview_range_err"))
                pairs.append((xv, yv))
        except OverflowError as exc:
            raise ValueError(self.t("preview_range_err")) from exc
        if len(pairs) < 2:
            return pairs

        pairs.sort(key=lambda pair: pair[0])
        ux, uy = [], []
        i, total = 0, len(pairs)
        while i < total:
            xv = pairs[i][0]
            j = i + 1
            while j < total and pairs[j][0] == xv:
                j += 1
            ux.append(xv)
            uy.append(pairs[i][1] if j == i + 1 else float(median(p[1] for p in pairs[i:j])))
            i = j
        if len(ux) < 2:
            return list(zip(ux, uy))

        try:
            x_space = [math.log10(v) for v in ux] if self.log_x else ux
            y_space = [math.log10(v) for v in uy] if self.log_y else uy
            start_x, end_x = x_space[0], x_space[-1]
            if end_x == start_x or not (math.isfinite(start_x) and math.isfinite(end_x)):
                return []
            step = (end_x - start_x) / (n - 1)
            gx_space = [start_x + k * step for k in range(n - 1)] + [end_x]
            gy_space = interp1d(gx_space, x_space, y_space)
            if self.log_x:
                gx_data = [ux[0]] + [10.0**v for v in gx_space[1:-1]] + [ux[-1]]
            else:
                gx_data = gx_space
            gy_data = [10.0**v for v in gy_space] if self.log_y else gy_space
        except (ValueError, OverflowError) as exc:
            raise ValueError(self.t("preview_range_err")) from exc
        result = list(zip(gx_data, gy_data))
        if not all(math.isfinite(x) and math.isfinite(y) for x, y in result):
            raise ValueError(self.t("preview_range_err"))
        return result

    def validate_export_table(self):
        """Unified validation + formatting shared by Preview, Export buttons, CSV, TAB, and Copy."""
        if self.trace_dirty:
            return None, None, self.t("dlg_dirty_export")
        if len(self.roi_pts) != 2:
            return None, None, self.t("dlg_need_roi")
        _, axis_err = self.validate_axes()
        if axis_err:
            return None, None, axis_err
        _, _, trim_err = self.validate_trim()
        if trim_err:
            return None, None, trim_err
        try:
            data = self.get_export_points()
            if len(data) < 2:
                return None, None, self.t("dlg_no_points")
            formatted, sig_figs = format_export_rows_with_precision(data)
            self._last_export_sig_figs = sig_figs
            return data, formatted, None
        except (ValueError, OverflowError, ZeroDivisionError) as exc:
            return None, None, str(exc)

    def compute_preview(self):
        if self.trace_dirty:
            return [], 0, self.t("preview_dirty"), None
        if len(self.roi_pts) != 2 or not self.has_exportable_curve(apply_trim=False):
            return [], 0, self.t("preview_waiting"), None
        _, axis_err = self.validate_axes()
        if axis_err:
            return [], 0, self.t("preview_invalid"), None
        _, _, trim_err = self.validate_trim()
        if trim_err:
            return [], 0, trim_err, None
        try:
            data, formatted, exp_err = self.validate_export_table()
            if exp_err or not data or not formatted:
                return [], 0, exp_err or self.t("preview_too_few"), None
            requested = int(self.preview_count.strip())
            if not 2 <= requested <= 1000:
                return [], len(data), self.t("preview_error"), None
            count = min(len(formatted), requested)
            indices = [round(i * (len(formatted) - 1) / (count - 1)) for i in range(count)]
            rows = []
            for idx in indices:
                x_str, y_str = formatted[idx]
                rows.append([idx + 1, x_str, y_str])
            xs = self.t("preview_scale_log" if self.log_x else "preview_scale_lin")
            ys = self.t("preview_scale_log" if self.log_y else "preview_scale_lin")
            hint = self.t(
                "preview_summary",
                xs=xs,
                xmin=self.xmin,
                xmax=self.xmax,
                ys=ys,
                ymin=self.ymin,
                ymax=self.ymax,
                shown=count,
                total=len(data),
            )
            y_min_val = min(p[1] for p in data)
            y_max_val = max(p[1] for p in data)
            y_min_s = f"{y_min_val:.6g}"
            y_max_s = f"{y_max_val:.6g}"
            if y_min_s == y_max_s and y_min_val != y_max_val:
                y_min_s = f"{y_min_val:.15g}"
                y_max_s = f"{y_max_val:.15g}"
            precheck = {
                "x_min": formatted[0][0],
                "x_max": formatted[-1][0],
                "y_min": y_min_s,
                "y_max": y_max_s,
                "count": len(data),
                "sig_figs": getattr(self, "_last_export_sig_figs", 12),
            }
            return rows, len(data), hint, precheck
        except (ValueError, OverflowError, ZeroDivisionError):
            return [], 0, self.t("preview_error"), None

    # --- File Exports ---

    def export_csv_to(self, path):
        data, _, err = self.validate_export_table()
        if err:
            return self.get_state(error=err)
        try:
            out = str(path)
            if not out.lower().endswith(".csv"):
                out += ".csv"
            write_csv(out, data)
            self._set_status("status_csv_done", path=out, count=len(data))
            msg = self.t("status_csv_done", path=os.path.basename(out), count=len(data))
            return self.get_state(toast=msg)
        except (OSError, ValueError) as exc:
            return self.get_state(error=f"{self.t('dlg_csv_err')}: {exc}")

    def export_tab_to(self, path):
        data, _, err = self.validate_export_table()
        if err:
            return self.get_state(error=err)
        try:
            out = str(path)
            if not out.lower().endswith(".tab"):
                out += ".tab"
            write_maxwell_tab(out, data)
            self._set_status("tab_success", path=out, count=len(data))
            return self.get_state(toast=self.t("tab_success", path=os.path.basename(out), count=len(data)))
        except (OSError, ValueError) as exc:
            return self.get_state(error=f"{self.t('tab_error')}: {exc}")

    def validate_png_export(self):
        """Unified validation contract shared by Overlay PNG button, dialog, and file writer."""
        if self.trace_dirty:
            return self.t("dlg_dirty_export")
        if self.image is None:
            return self.t("dlg_need_image")
        if len(self.roi_pts) == 2:
            _, axis_err = self.validate_axes()
            if axis_err:
                return axis_err
        _, _, trim_err = self.validate_trim()
        if trim_err:
            return trim_err
        return None

    def export_png_to(self, path):
        err = self.validate_png_export()
        if err:
            return self.get_state(error=err)
        try:
            out = str(path)
            if not out.lower().endswith(".png"):
                out += ".png"
            img = self.image.copy()
            draw = ImageDraw.Draw(img)
            if len(self.roi_pts) == 2:
                (l, b), (r, t) = self.roi_pts
                draw.rectangle((l, t, r, b), outline=(0, 180, 255), width=3)
            corrected = self.get_corrected_trace_px()
            if len(corrected) >= 2:
                draw.line(corrected, fill=(255, 0, 0), width=max(2, int(self.image.width / 800)))
            for x, y in self.manual_px:
                rr = max(4, int(self.image.width / 500))
                draw.ellipse((x - rr, y - rr, x + rr, y + rr), fill=(255, 200, 0), outline=(0, 0, 0))
            for x, y in self.seed_points:
                rr = max(5, int(self.image.width / 450))
                draw.ellipse((x - rr, y - rr, x + rr, y + rr), outline=(0, 255, 0), width=3)
            buf = io.BytesIO()
            img.save(buf, format="PNG")
            atomic_write_bytes(out, buf.getvalue())
            self._set_status("status_png_done", path=out)
            return self.get_state(toast=self.t("status_png_done", path=os.path.basename(out)))
        except (OSError, ValueError) as exc:
            return self.get_state(error=f"{self.t('dlg_png_err')}: {exc}")

    def copy_export_tsv(self, hwnd=None):
        data, formatted, err = self.validate_export_table()
        if err:
            return self.get_state(error=err)
        try:
            tsv = "\r\n".join(f"{x_str}\t{y_str}" for x_str, y_str in formatted) + "\r\n"
            copied_native = _copy_text_to_clipboard(tsv, hwnd=hwnd)
            msg = self.t("status_copied", count=len(data))
            if copied_native:
                self._set_status("status_copied", count=len(data))
                state = self.get_state(toast=msg)
                state["copied_tsv"] = None
                state["copy_success_msg"] = msg
                return state
            # Defer toast until browser clipboard writeText confirms actual success.
            state = self.get_state()
            state["copied_tsv"] = tsv
            state["copy_success_msg"] = msg
            state["copy_error_msg"] = self.t("dlg_copy_err")
            return state
        except (OSError, ValueError) as exc:
            return self.get_state(error=f"{self.t('dlg_copy_err')}: {exc}")

    def undo_shortcut(self):
        if self.mode == "manual" or (
            self.mode is None and self.last_edit_kind == "manual" and self.manual_px
        ):
            return self.undo_manual()
        if self.mode == "seed" or (self.mode is None and self.last_edit_kind == "seed" and self.seed_points):
            return self.undo_seed()
        return self.get_state()

    # --- Full State Snapshot for Frontend ---

    def get_state(self, include_image=False, error=None, toast=None):
        untrimmed = self.get_corrected_trace_px(apply_trim=False)
        corrected = self.get_corrected_trace_px(apply_trim=True)
        trim_lo_px, trim_hi_px, trim_err = self.validate_trim()
        preview_rows, preview_total, preview_hint, precheck = self.compute_preview()
        calibrated = len(self.roi_pts) == 2
        _, axis_err = self.validate_axes()
        _, _, export_err = self.validate_export_table()
        export_ready = export_err is None
        png_ready = self.validate_png_export() is None
        # Never passively stat/probe saved paths on startup (avoids UNC/SMB network probes).
        recent = [
            {"path": p, "name": os.path.basename(p)}
            for p in self.preferences.get("recent_files", [])
            if isinstance(p, str) and p.strip()
        ][:4]

        payload = {
            "ok": error is None,
            "error": error,
            "toast": toast,
            "version": __version__,
            "language": self.language,
            "theme": self.theme,
            "canvas_mat": self.canvas_mat,
            "preview_open": self.preview_open,
            "active_step": self.active_step,
            "mode": self.mode,
            "status_text": self.t(self.status_key, **self.status_kwargs),
            "image": {
                "loaded": self.image is not None,
                "version": self._image_version,
                "width": self.image.width if self.image else 0,
                "height": self.image.height if self.image else 0,
                "name": self.image_name,
                "path": self.image_path,
                "data_url": self.image_data_url if include_image else None,
            },
            "recent_files": recent,
            "calibration": {
                "roi_pts": [list(p) for p in self.roi_pts],
                "calibrated": calibrated,
                "xmin": self.xmin,
                "xmax": self.xmax,
                "ymin": self.ymin,
                "ymax": self.ymax,
                "log_x": self.log_x,
                "log_y": self.log_y,
                "axis_error": axis_err,
            },
            "trace": {
                "seed_points": [list(p) for p in self.seed_points],
                "trace_dirty": self.trace_dirty,
                "dark": self.dark,
                "auto_smooth": self.auto_smooth,
                "bound_to_guides": self.bound_to_guides,
                "tolerance": self.tolerance,
                "window": self.window,
                "raw_count": len(self.trace_px),
                "raw_trace_px": [[round(x, 2), round(y, 2)] for x, y in self.trace_px],
            },
            "refine": {
                "manual_px": [list(p) for p in self.manual_px],
                "can_undo": bool(self.manual_history or self.manual_px),
                "prefer_manual": self.prefer_manual,
                "method": self.correction_method,
                "radius": self.radius,
                "trim_xmin": self.trim_xmin,
                "trim_xmax": self.trim_xmax,
                "trim_error": trim_err,
                "trim_px_bounds": [trim_lo_px, trim_hi_px],
                "untrimmed_px": [[round(x, 2), round(y, 2)] for x, y in untrimmed],
                "corrected_px": [[round(x, 2), round(y, 2)] for x, y in corrected],
            },
            "export": {
                "npts": self.npts,
                "preview_count": self.preview_count,
                "export_ready": export_ready,
                "png_ready": png_ready,
                "sig_figs": precheck["sig_figs"] if precheck else 12,
                "preview_rows": preview_rows,
                "preview_total": preview_total,
                "preview_hint": preview_hint,
                "precheck": precheck,
            },
            "strings": TRANSLATIONS[self.language],
        }
        return payload


# pywebview parse_file_type requires descriptions matching `^[\w ]+$` (no `&`, `-`, `/`).
OPEN_FILE_TYPES = (
    "Image and PDF files (*.png;*.jpg;*.jpeg;*.bmp;*.tif;*.tiff;*.pdf)",
    "All files (*.*)",
)
CSV_FILE_TYPES = ("CSV files (*.csv)",)
TAB_FILE_TYPES = ("Ansys Maxwell TAB (*.tab)",)
PNG_FILE_TYPES = ("PNG image (*.png)",)
ALL_DIALOG_FILE_TYPES = (OPEN_FILE_TYPES, CSV_FILE_TYPES, TAB_FILE_TYPES, PNG_FILE_TYPES)


def _webview_dialog_type(webview_mod, kind: str):
    """Support both pywebview 6.x (FileDialog.OPEN/SAVE) and 5.x (OPEN_DIALOG/SAVE_DIALOG)."""
    fd = getattr(webview_mod, "FileDialog", None)
    if fd is not None and hasattr(fd, kind):
        return getattr(fd, kind)
    legacy = {"OPEN": "OPEN_DIALOG", "SAVE": "SAVE_DIALOG"}[kind]
    return getattr(webview_mod, legacy)


class DesktopApi:
    """pywebview RPC controller exposing explicit actions plus native OS open/save dialogs."""

    def __init__(self, controller: DigitizerController):
        self._controller = controller
        self._window = None
        self._lock = threading.RLock()

    def _bind_window(self, window):
        self._window = window

    def _window_hwnd(self):
        if sys.platform != "win32" or self._window is None:
            return None
        try:
            native = getattr(self._window, "native", None)
            if native is not None and hasattr(native, "Handle"):
                return int(native.Handle.ToInt64())
        except Exception:
            pass
        try:
            title = getattr(self._window, "title", None)
            if title:
                hwnd = ctypes.windll.user32.FindWindowW(None, str(title))
                return int(hwnd) if hwnd else None
        except Exception:
            return None
        return None

    def _create_js_bridge(self):
        """Return a flat proxy object exposing ONLY whitelisted public RPC callables.

        Prevents pywebview's dot-path dispatcher from reaching ``_controller`` or ``_window``.
        """

        class _JsBridge:
            pass

        bridge = _JsBridge()
        for name in dir(self):
            if name.startswith("_"):
                continue
            attr = getattr(self, name)
            if callable(attr):
                setattr(bridge, name, attr)
        return bridge

    def get_initial_state(self):
        with self._lock:
            return self._controller.get_state(include_image=True)

    def set_language(self, lang):
        with self._lock:
            state = self._controller.set_language(lang)
            title = self._controller.t("app_title", version=__version__)
        if self._window is not None:
            try:
                self._window.set_title(title)
            except Exception:
                pass
        return state

    def set_theme(self, theme):
        with self._lock:
            state = self._controller.set_theme(theme)
            new_theme = self._controller.theme
        if self._window is not None:
            try:
                from .app import apply_win11_titlebar_theme

                apply_win11_titlebar_theme(
                    self._window.title, new_theme, hwnd=self._window_hwnd()
                )
            except Exception:
                pass
        return state

    def set_canvas_mat(self, mat):
        with self._lock:
            return self._controller.set_canvas_mat(mat)

    def load_sample_curve(self):
        with self._lock:
            return self._controller.load_sample_curve()

    def close_image(self):
        with self._lock:
            return self._controller.close_image()

    def copy_export_tsv(self):
        hwnd = self._window_hwnd()
        with self._lock:
            return self._controller.copy_export_tsv(hwnd=hwnd)

    def set_preview_open(self, is_open):
        with self._lock:
            return self._controller.set_preview_open(is_open)

    def set_step(self, step):
        with self._lock:
            return self._controller.set_step(step)

    def set_mode(self, mode):
        with self._lock:
            return self._controller.set_mode(mode)

    def _dialog_dir(self):
        with self._lock:
            last_dir = self._controller.preferences.get("last_directory", "")
        return last_dir if last_dir and os.path.isdir(last_dir) else ""

    def choose_open_file(self):
        import webview

        if self._window is None:
            with self._lock:
                return self._controller.get_state()
        result = self._window.create_file_dialog(
            _webview_dialog_type(webview, "OPEN"),
            directory=self._dialog_dir(),
            allow_multiple=False,
            file_types=OPEN_FILE_TYPES,
        )
        if not result:
            with self._lock:
                return self._controller.get_state()
        path = result[0] if isinstance(result, (list, tuple)) else str(result)
        with self._lock:
            return self._controller.open_file(path)

    def open_recent(self, path):
        with self._lock:
            return self._controller.open_file(path)

    def open_dropped_file(self, filename, b64_data):
        with self._lock:
            return self._controller.open_bytes(filename, b64_data)

    def confirm_pdf_page(self, page_number, token=None):
        with self._lock:
            return self._controller.confirm_pdf_page(page_number, token=token)

    def cancel_pdf_page(self, token=None):
        with self._lock:
            return self._controller.cancel_pdf_page(token=token)

    def paste_clipboard(self):
        with self._lock:
            return self._controller.paste_clipboard()

    def set_roi(self, points):
        with self._lock:
            return self._controller.set_roi(points)

    def update_axes(self, xmin, xmax, ymin, ymax, log_x, log_y):
        with self._lock:
            return self._controller.update_axes(xmin, xmax, ymin, ymax, log_x, log_y)

    def add_seed(self, x, y):
        with self._lock:
            return self._controller.add_seed(x, y)

    def move_seed(self, index, x, y):
        with self._lock:
            return self._controller.move_seed(index, x, y)

    def delete_seed(self, index):
        with self._lock:
            return self._controller.delete_seed(index)

    def undo_seed(self):
        with self._lock:
            return self._controller.undo_seed()

    def clear_seeds(self):
        with self._lock:
            return self._controller.clear_seeds()

    def update_trace_params(self, dark, auto_smooth, bound_to_guides, tolerance, search_window):
        with self._lock:
            return self._controller.update_trace_params(
                dark, auto_smooth, bound_to_guides, tolerance, search_window
            )

    def auto_trace(self):
        with self._lock:
            return self._controller.auto_trace()

    def add_manual(self, x, y):
        with self._lock:
            return self._controller.add_manual(x, y)

    def move_manual(self, index, x, y, record_history=False):
        with self._lock:
            return self._controller.move_manual(index, x, y, record_history=record_history)

    def delete_manual(self, index):
        with self._lock:
            return self._controller.delete_manual(index)

    def undo_manual(self):
        with self._lock:
            return self._controller.undo_manual()

    def clear_manual(self):
        with self._lock:
            return self._controller.clear_manual()

    def update_refine_params(self, prefer_manual, method, radius, trim_xmin, trim_xmax):
        with self._lock:
            return self._controller.update_refine_params(
                prefer_manual, method, radius, trim_xmin, trim_xmax
            )

    def set_trim_handle_px(self, side, px_x):
        with self._lock:
            return self._controller.set_trim_handle_px(side, px_x)

    def clear_trim(self):
        with self._lock:
            return self._controller.clear_trim()

    def update_export_params(self, npts, preview_count):
        with self._lock:
            return self._controller.update_export_params(npts, preview_count)

    def undo_shortcut(self):
        with self._lock:
            return self._controller.undo_shortcut()

    def reset_curve(self):
        with self._lock:
            self._controller.reset_curve()
            self._controller.active_step = 1 if self._controller.image else 0
            self._controller._set_status("status_reset")
            return self._controller.get_state()

    def _default_stem(self):
        if self._controller.image_path:
            return Path(self._controller.image_path).stem
        return "curve_data"

    def _precheck_table_export(self):
        _, _, err = self._controller.validate_export_table()
        return err

    def choose_export_csv(self):
        import webview

        with self._lock:
            err = self._precheck_table_export()
            if err:
                return self._controller.get_state(error=err)
            if self._window is None:
                return self._controller.get_state()
            stem = self._default_stem()
        result = self._window.create_file_dialog(
            _webview_dialog_type(webview, "SAVE"),
            directory=self._dialog_dir(),
            save_filename=f"{stem}_curve.csv",
            file_types=CSV_FILE_TYPES,
        )
        if not result:
            with self._lock:
                return self._controller.get_state()
        path = result[0] if isinstance(result, (list, tuple)) else str(result)
        with self._lock:
            return self._controller.export_csv_to(path)

    def choose_export_tab(self):
        import webview

        with self._lock:
            err = self._precheck_table_export()
            if err:
                return self._controller.get_state(error=err)
            if self._window is None:
                return self._controller.get_state()
            stem = self._default_stem()
        result = self._window.create_file_dialog(
            _webview_dialog_type(webview, "SAVE"),
            directory=self._dialog_dir(),
            save_filename=f"{stem}_curve.tab",
            file_types=TAB_FILE_TYPES,
        )
        if not result:
            with self._lock:
                return self._controller.get_state()
        path = result[0] if isinstance(result, (list, tuple)) else str(result)
        with self._lock:
            return self._controller.export_tab_to(path)

    def choose_export_png(self):
        import webview

        with self._lock:
            err = self._controller.validate_png_export()
            if err:
                return self._controller.get_state(error=err)
            if self._window is None:
                return self._controller.get_state()
            stem = self._default_stem()
        result = self._window.create_file_dialog(
            _webview_dialog_type(webview, "SAVE"),
            directory=self._dialog_dir(),
            save_filename=f"{stem}_overlay.png",
            file_types=PNG_FILE_TYPES,
        )
        if not result:
            with self._lock:
                return self._controller.get_state()
        path = result[0] if isinstance(result, (list, tuple)) else str(result)
        with self._lock:
            return self._controller.export_png_to(path)
