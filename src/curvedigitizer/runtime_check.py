"""Packaged headless runtime self-test, invoked via ``--check-runtime REPORT``."""

import json
import math
import sys
from pathlib import Path


def check_runtime(controller, report_path):
    """Verify web assets, GUI backend, PDF/LAB TIFF, tracing, residual correction, and export."""
    import pypdfium2 as pdfium
    import webview
    from PIL import Image, ImageDraw

    from .algorithms import correct_trace
    from .app import web_entry_path
    from .backend import ALL_DIALOG_FILE_TYPES, DesktopApi
    from .export import format_export_rows, write_maxwell_tab

    # 0. Bundled offline web UI assets, file dialog filters, and pywebview backend check.
    entry = web_entry_path()
    for asset in ("index.html", "style.css", "app.js"):
        assert (entry.parent / asset).is_file(), f"Missing bundled web asset: {asset}"

    from webview.util import parse_file_type

    for filter_group in ALL_DIALOG_FILE_TYPES:
        for file_filter in filter_group:
            parse_file_type(file_filter)

    # Verify DesktopApi and its JS bridge expose ONLY whitelisted RPC callables.
    api_probe = DesktopApi(controller)
    leaked = [
        name for name in dir(api_probe) if not name.startswith("_") and not callable(getattr(api_probe, name))
    ]
    assert not leaked, f"DesktopApi leaked non-callable attributes to pywebview: {leaked}"
    bridge = api_probe._create_js_bridge()
    assert not hasattr(bridge, "_controller") and not hasattr(bridge, "_window"), (
        "JS bridge must not expose private _controller/_window references"
    )

    # Verify Pillow ImageGrab clipboard symbol is available in frozen runtime.
    from PIL import ImageGrab

    assert callable(ImageGrab.grabclipboard)

    renderer = "skipped"
    if sys.platform == "win32":
        from webview.guilib import initialize as init_webview_guilib

        backend = init_webview_guilib()
        renderer = getattr(backend, "renderer", "unknown")
        # MSHTML cannot parse modern ES6 workbench scripts; require Edge WebView2 (or CEF).
        assert renderer in ("edgechromium", "cef"), f"Unsupported Windows renderer: {renderer}"

    # 1. Dark-line tracing, smoothing, toggle reversibility, residual correction, and TAB export.
    image = Image.new("RGB", (160, 120), "white")
    ImageDraw.Draw(image).line((10, 80, 150, 40), fill="black", width=3)
    controller.accept_image(image)
    controller.set_roi([(0, 119), (159, 0)])
    controller.add_seed(80, 60)
    res = controller.auto_trace()
    assert res["ok"] and len(controller.trace_px) > 100, "Packaged tracing failed"
    original = list(controller._raw_trace_px)
    smooth = list(controller.trace_px)
    assert max(abs(y - z) for (_, y), (_, z) in zip(smooth, original)) <= 0.75 + 1e-12
    assert dict(smooth)[80] == 60, "Smoothing moved a guide point"

    controller.update_trace_params(auto_smooth=False)
    assert controller.trace_px == [(x, round(y)) for x, y in original], "Raw trace cannot be restored"

    controller.update_trace_params(auto_smooth=True)
    assert controller.trace_px == smooth, "Toggling smoothing accumulated drift"

    # Zero-displacement residual correction identity check.
    feature_trace = [(x, 50.0 - (6.0 if x == 50 else 0.0)) for x in range(20, 81)]
    zero_corr = correct_trace(feature_trace, [(40.0, 50.0)], method="smooth", radius=25)
    assert math.isclose(dict(zero_corr)[50], 44.0, abs_tol=1e-9), "Zero-displacement anchor flattened feature"

    # High-offset monotonic X export formatting check.
    high_x_pts = [(1e9 + i / 299.0, float(i)) for i in range(300)]
    fmt_rows = format_export_rows(high_x_pts)
    assert len({r[0] for r in fmt_rows}) == 300, "Formatted X values collapsed under high offset"

    controller.add_manual(70, 62)
    controller.add_manual(100, 54)
    data = controller.get_export_points()
    assert len(data) == 300 and all(math.isfinite(x) and math.isfinite(y) for x, y in data)

    tab_path = Path(report_path).with_suffix(".tab")
    write_maxwell_tab(tab_path, data)
    raw = tab_path.read_bytes()
    assert not raw.startswith(b"\xef\xbb\xbf") and raw.count(b"\r\n") == 300
    rows = [line.split("\t") for line in raw.decode("ascii").splitlines()]
    assert all(len(row) == 2 for row in rows), "TAB must contain two columns"
    for (ax, ay), (bx, by) in zip([(float(r[0]), float(r[1])) for r in rows], data):
        assert math.isclose(ax, bx, rel_tol=1e-10, abs_tol=1e-10)
        assert math.isclose(ay, by, rel_tol=1e-10, abs_tol=1e-10)

    # 2. PDF rendering check using pypdfium2 with a non-ASCII filename via binary stream.
    pdf_path = Path(report_path).parent / "曲线自检_runtime.pdf"
    image.save(pdf_path, "PDF", resolution=72.0)
    with pdf_path.open("rb") as pdf_stream:
        pdf = pdfium.PdfDocument(pdf_stream)
        try:
            page = pdf[0]
            try:
                pil_page = page.render(scale=1.0).to_pil()
                pdf_size = [pil_page.width, pil_page.height]
            finally:
                page.close()
        finally:
            pdf.close()
    assert pdf_size == [160, 120], f"Unexpected rendered PDF size: {pdf_size}"

    # 3. LAB TIFF opening check (ensures Pillow ImageCms / LittleCMS stays bundled).
    lab_path = Path(report_path).parent / "lab_check.tiff"
    Image.new("LAB", (40, 30), (180, 128, 128)).save(lab_path, "TIFF")
    lab_res = controller.open_file(str(lab_path))
    assert lab_res.get("ok") and controller.image is not None and controller.image.mode == "RGB", (
        f"LAB TIFF open failed: {lab_res}"
    )

    # 4. Synthetic pale-pink stroke on tinted green grid check (copyright-free).
    pale_img = Image.new("RGB", (241, 151), (250, 251, 245))
    draw = ImageDraw.Draw(pale_img)
    for gx in range(0, 241, 6):
        draw.line((gx, 0, gx, 150), fill=(196, 210, 135))
    for gy in range(0, 151, 6):
        draw.line((0, gy, 240, gy), fill=(196, 210, 135))
    for gx in range(15, 226):
        gy = round(130 - 0.4 * gx)
        draw.line((gx, gy - 1, gx, gy + 1), fill=(236, 205, 221))
    controller.accept_image(pale_img)
    controller.set_roi([(0, 150), (240, 0)])
    controller.update_trace_params(dark=False)
    controller.add_seed(35, 116)
    controller.add_seed(205, 48)
    controller.auto_trace()
    points = dict(controller.trace_px)
    max_err = max(abs(y - (130 - 0.4 * x)) for x, y in points.items())
    assert max_err <= 2.0, f"Pale-color trace error too large: {max_err}"

    report = {
        "passed": True,
        "ui_engine": f"pywebview-{getattr(webview, '__version__', 'installed')}",
        "renderer": renderer,
        "trace_points": len(smooth),
        "export_points": len(data),
        "pdf_render": pdf_size,
        "lab_tiff": True,
        "pypdfium2": getattr(pdfium, "__version__", "installed"),
        "tab_export_points": len(rows),
        "tab_column_order": ["H", "B"],
        "auto_smoothing": {
            "max_shift_source_px": 0.75,
            "guide_exact": True,
            "legacy_toggle_exact": True,
        },
        "pale_color": {
            "passed": True,
            "trace_points": len(points),
            "max_error_px": round(float(max_err), 4),
        },
    }
    Path(report_path).write_text(json.dumps(report, indent=2), encoding="utf-8")
