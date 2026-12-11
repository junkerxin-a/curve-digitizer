"""Tests for workflow state machine, trimming, preview, preferences, and zero-NumPy runtime."""

import csv
import inspect
import math
import os
import re
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

from _fixtures import ControllerTestCase
from PIL import Image, ImageDraw

from curvedigitizer.backend import ALL_DIALOG_FILE_TYPES, DesktopApi
from curvedigitizer.preferences import load_preferences, save_preferences, settings_path


class WorkflowAndInteractionTests(ControllerTestCase):
    def prepare(self):
        _path, roi, guides, _fn = self.open_synthetic_bh()
        self.calibrate_bh(roi)
        return roi, guides

    def test_guides_persist_drag_and_delete(self):
        self.prepare()
        for x, y in [(300, 600), (600, 450), (900, 350)]:
            self.ctrl.add_seed(x, y)
        self.assertEqual(len(self.ctrl.seed_points), 3)
        self.ctrl.move_seed(1, 605, 445)
        self.assertIn((605, 445), self.ctrl.seed_points)
        self.ctrl.delete_seed(1)
        self.assertEqual(len(self.ctrl.seed_points), 2)
        self.ctrl.clear_seeds()
        self.assertEqual(self.ctrl.seed_points, [])

    def test_manual_correction_drag_undo_and_preview_sync(self):
        self.prepare()
        self.ctrl.trace_px = [(x, 500) for x in range(200, 1001)]
        before_preview = self.ctrl.get_state()["export"]["preview_rows"]
        self.ctrl.add_manual(680, 450)
        after_preview = self.ctrl.get_state()["export"]["preview_rows"]
        self.assertNotEqual(before_preview, after_preview)
        self.assertEqual(dict(self.ctrl.get_corrected_trace_px())[680], 450)

        self.ctrl.move_manual(0, 690, 430, record_history=True)
        self.assertEqual(dict(self.ctrl.get_corrected_trace_px())[690], 430)
        self.ctrl.undo_manual()
        self.assertEqual(self.ctrl.manual_px, [(680, 450)])
        self.ctrl.clear_manual()
        self.assertEqual(self.ctrl.get_corrected_trace_px(), self.ctrl.trace_px)
        self.ctrl.undo_manual()
        self.assertEqual(self.ctrl.manual_px, [(680, 450)])

    def test_manual_only_dashed_curve_workflow(self):
        self.prepare()
        anchors = [(200, 720), (350, 620), (550, 480), (800, 320), (1000, 220)]
        for x, y in anchors:
            self.ctrl.add_manual(x, y)
        self.assertEqual(self.ctrl.trace_px, [])
        data = self.ctrl.get_export_points()
        self.assertEqual(len(data), 300)
        self.assertTrue(all(math.isfinite(x) and math.isfinite(y) for x, y in data))
        target = self.tmp_path / "dashed_manual.csv"
        state = self.ctrl.export_csv_to(target)
        with target.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.reader(stream))[1:]
        for idx, x_str, y_str in state["export"]["preview_rows"]:
            self.assertEqual([x_str, y_str], rows[idx - 1])

    def test_step_navigation_preserves_curve(self):
        self.prepare()
        self.ctrl.trace_px = [(200, 700), (800, 400)]
        self.ctrl.add_manual(400, 550)
        self.ctrl.add_seed(800, 400)
        before = (
            list(self.ctrl.roi_pts),
            list(self.ctrl.trace_px),
            list(self.ctrl.manual_px),
            list(self.ctrl.seed_points),
        )
        self.ctrl.set_step(3)
        self.ctrl.set_step(1)
        self.assertEqual(self.ctrl.active_step, 1)
        self.assertEqual(
            before,
            (self.ctrl.roi_pts, self.ctrl.trace_px, self.ctrl.manual_px, self.ctrl.seed_points),
        )

    def test_clipboard_and_failed_open_isolation(self):
        sample_img = Image.new("RGB", (200, 100), "white")
        with patch("curvedigitizer.backend.ImageGrab.grabclipboard", return_value=sample_img):
            res = self.ctrl.paste_clipboard()
        self.assertTrue(res["ok"])
        self.assertEqual(self.ctrl.image.size, (200, 100))
        self.assertIsNone(self.ctrl.image_path)
        self.assertEqual(self.ctrl.mode, "roi")

        old = self.ctrl.image
        self.ctrl.trace_px = [(200, 700), (800, 400)]
        fail = self.ctrl.open_file(str(self.tmp_path / "missing.png"))
        self.assertFalse(fail["ok"])
        self.assertIs(self.ctrl.image, old)
        self.assertEqual(len(self.ctrl.trace_px), 2)

    def test_portable_preferences_and_canvas_mat_persistence(self):
        override = Path(os.environ["CURVE_DIGITIZER_SETTINGS"])
        folder = override.parent
        (folder / "portable.flag").write_text("portable", encoding="utf-8")
        with (
            patch("curvedigitizer.preferences.sys.frozen", True, create=True),
            patch("curvedigitizer.preferences.sys.executable", str(folder / "CurveDigitizer.exe")),
        ):
            self.assertEqual(settings_path().resolve(), override.resolve())
            with patch.dict(os.environ, {"CURVE_DIGITIZER_SETTINGS": ""}):
                self.assertEqual(
                    settings_path().resolve(), (folder / "data" / "preferences.json").resolve()
                )
                save_preferences(
                    {"recent_files": ["sample.png"], "canvas_mat": "mid", "preview_open": False}
                )
                loaded = load_preferences()
                self.assertEqual(loaded["recent_files"], ["sample.png"])
                self.assertEqual(loaded["canvas_mat"], "mid")
                self.assertFalse(loaded["preview_open"])

        self.ctrl.set_canvas_mat("light")
        self.ctrl.set_preview_open(False)
        reloaded = load_preferences()
        self.assertEqual(reloaded["canvas_mat"], "light")
        self.assertFalse(reloaded["preview_open"])

        override.write_text("{invalid json", encoding="utf-8")
        self.assertEqual(load_preferences(), {})

    def test_single_point_or_disabled_manual_blocks_export(self):
        self.prepare()
        self.ctrl.trace_px = [(200, 700)]
        self.assertFalse(self.ctrl.get_state()["export"]["export_ready"])
        res = self.ctrl.export_csv_to(self.tmp_path / "one_pt.csv")
        self.assertFalse(res["ok"])

        self.ctrl.trace_px = []
        self.ctrl.add_manual(200, 700)
        self.ctrl.add_manual(400, 500)
        self.ctrl.update_refine_params(prefer_manual=False)
        self.assertFalse(self.ctrl.get_state()["export"]["export_ready"])

    def test_undo_shortcut_in_browse_respects_last_edit_kind(self):
        self.prepare()
        self.ctrl.add_seed(300, 600)
        self.ctrl.add_seed(600, 450)
        self.ctrl.trace_px = [(x, 500) for x in range(200, 900)]
        self.ctrl.add_manual(500, 450)
        self.ctrl.set_mode(None)
        self.ctrl.undo_shortcut()
        self.assertEqual(self.ctrl.manual_px, [])
        self.assertEqual(len(self.ctrl.seed_points), 2)
        self.assertFalse(self.ctrl.trace_dirty)

    def test_custom_preview_count_and_invalid_input(self):
        self.prepare()
        self.ctrl.trace_px = [(x, 500) for x in range(200, 1001)]
        self.ctrl.update_export_params(npts=300, preview_count="25")
        rows = self.ctrl.get_state()["export"]["preview_rows"]
        self.assertEqual(len(rows), 25)
        self.assertEqual(rows[0][0], 1)
        self.assertEqual(rows[-1][0], 300)

        self.ctrl.update_export_params(preview_count="500")
        self.assertEqual(len(self.ctrl.get_state()["export"]["preview_rows"]), 300)

        self.ctrl.update_export_params(preview_count="")
        self.assertEqual(self.ctrl.get_state()["export"]["preview_rows"], [])

        self.ctrl.update_export_params(preview_count="12")
        self.assertEqual(len(self.ctrl.get_state()["export"]["preview_rows"]), 12)

    def test_trim_ends_numeric_and_interactive_handles(self):
        self.prepare()
        self.ctrl.update_axes(xmin="5", xmax="65", ymin="4", ymax="6.6", log_x=False, log_y=False)
        self.ctrl.trace_px = [(x, 500) for x in range(120, 1101)]
        self.assertAlmostEqual(self.ctrl.get_export_points()[0][0], 5.0, places=6)

        self.ctrl.update_refine_params(trim_xmin="6", trim_xmax="50")
        exported = self.ctrl.get_export_points()
        self.assertAlmostEqual(exported[0][0], 6.0, places=5)
        self.assertAlmostEqual(exported[-1][0], 50.0, places=5)
        rows = self.ctrl.get_state()["export"]["preview_rows"]
        self.assertAlmostEqual(float(rows[0][1]), 6.0, places=5)
        self.assertAlmostEqual(float(rows[-1][1]), 50.0, places=5)

        self.ctrl.set_mode("trim")
        self.ctrl.set_trim_handle_px("left", 320)
        self.assertGreater(float(self.ctrl.trim_xmin), 15.0)
        self.assertAlmostEqual(self.ctrl.get_export_points()[0][0], float(self.ctrl.trim_xmin), places=3)

        self.ctrl.clear_trim()
        self.assertEqual(self.ctrl.trim_xmin, "")
        self.assertEqual(self.ctrl.trim_xmax, "")
        self.assertAlmostEqual(self.ctrl.get_export_points()[0][0], 5.0, places=6)
        self.assertAlmostEqual(self.ctrl.get_export_points()[-1][0], 65.0, places=6)

    def test_rgba_transparent_image_composites_onto_white(self):
        rgba = Image.new("RGBA", (80, 60), (0, 0, 0, 0))
        ImageDraw.Draw(rgba).line((5, 50, 75, 10), fill=(0, 0, 0, 255), width=3)
        self.ctrl.accept_image(rgba)
        self.assertEqual(self.ctrl.image.mode, "RGB")
        # Transparent background must become white (255, 255, 255), not black (0, 0, 0).
        self.assertEqual(self.ctrl.image.getpixel((0, 0)), (255, 255, 255))
        self.assertEqual(self.ctrl.image.getpixel((40, 30)), (0, 0, 0))

    def test_exiting_partial_roi_clears_single_corner(self):
        self.prepare()
        self.ctrl.set_mode("roi")
        self.ctrl.set_roi([(100, 700)])
        self.assertEqual(len(self.ctrl.roi_pts), 1)
        self.ctrl.set_mode(None)
        self.assertEqual(self.ctrl.roi_pts, [])

    def test_multipage_pdf_page_picker_roundtrip(self):
        p1 = Image.new("RGB", (120, 90), "white")
        p2 = Image.new("RGB", (120, 90), (240, 245, 255))
        pdf_path = self.tmp_path / "两页曲线图.pdf"
        p1.save(pdf_path, "PDF", save_all=True, append_images=[p2], resolution=72.0)

        first = self.ctrl.open_file(str(pdf_path))
        self.assertTrue(first.get("needs_page"))
        self.assertEqual(first["page_count"], 2)

        loaded = self.ctrl.confirm_pdf_page(2)
        self.assertTrue(loaded["ok"])
        self.assertTrue(loaded["image"]["loaded"])
        self.assertIn("(p.2)", loaded["image"]["name"])

    def test_desktop_api_filters_surface_and_prechecks(self):
        import webview.util as wv_util

        for group in ALL_DIALOG_FILE_TYPES:
            for flt in group:
                desc, exts = wv_util.parse_file_type(flt)
                self.assertTrue(desc)
                self.assertTrue(exts)
                # Frozen Pillow excludes WebP; never advertise *.webp in Open dialog.
                self.assertNotIn("webp", exts.lower())

        api = DesktopApi(self.ctrl)
        leaked = [n for n in dir(api) if not n.startswith("_") and not callable(getattr(api, n))]
        self.assertEqual(leaked, [], f"Non-callable attributes leaked to pywebview: {leaked}")

        # Contract test: no public DesktopApi method may use parameter names that shadow JS globals
        # inside pywebview's generated `new Function(params, 'window.pywebview._checkValue(...)')`.
        forbidden_js_params = {
            "window",
            "document",
            "Math",
            "Promise",
            "Array",
            "Object",
            "arguments",
            "promise",
            "__id",
            "resolve",
            "reject",
            "eval",
        }
        for name in dir(api):
            if name.startswith("_"):
                continue
            sig = inspect.signature(getattr(api, name))
            bad = set(sig.parameters) & forbidden_js_params
            self.assertEqual(bad, set(), f"DesktopApi.{name} has JS-shadowing param(s): {bad}")

        # Contract test: every api("method_name", ...) call in web/app.js must exist on DesktopApi.
        js_src = (
            Path(__file__).resolve().parents[1] / "src" / "curvedigitizer" / "web" / "app.js"
        ).read_text(encoding="utf-8")
        called_methods = set(re.findall(r'\bapi\(\s*"([a-zA-Z0-9_]+)"', js_src))
        self.assertGreater(len(called_methods), 15)
        for name in sorted(called_methods):
            self.assertTrue(
                hasattr(api, name) and callable(getattr(api, name)),
                f"web/app.js calls api({name!r}) which does not exist on DesktopApi",
            )
            self.assertIsNotNone(inspect.signature(getattr(api, name)))

        # Pre-export check must reject BEFORE opening native OS save dialog.
        fake_win = MagicMock()
        api._bind_window(fake_win)
        res = api.choose_export_csv()
        self.assertFalse(res["ok"])
        fake_win.create_file_dialog.assert_not_called()

        # Whitelisted JS bridge proxy must expose ONLY public RPC callables (no _controller/_window).
        bridge = api._create_js_bridge()
        self.assertFalse(hasattr(bridge, "_controller"))
        self.assertFalse(hasattr(bridge, "_window"))
        for name in sorted(called_methods):
            self.assertTrue(callable(getattr(bridge, name)))

        # Language switch must update native OS window title.
        api.set_language("en")
        fake_win.set_title.assert_called_once()
        self.assertIn("Curve Digitizer", fake_win.set_title.call_args[0][0])

    def test_theme_unlocked_nav_sample_curve_close_and_clipboard_copy(self):
        # Empty state allows inspecting steps 1..4 and toggling back to 0.
        self.assertEqual(self.ctrl.active_step, 0)
        self.ctrl.set_step(2)
        self.assertEqual(self.ctrl.active_step, 2)
        self.ctrl.set_step(4)
        self.assertEqual(self.ctrl.active_step, 4)
        self.ctrl.set_step(4)
        self.assertEqual(self.ctrl.active_step, 0)

        # Theme persistence & smart canvas mat pairing.
        self.ctrl.set_theme("light")
        self.assertEqual(self.ctrl.theme, "light")
        self.assertEqual(self.ctrl.canvas_mat, "light")
        self.assertEqual(load_preferences().get("theme"), "light")
        self.ctrl.set_theme("dark")
        self.assertEqual(self.ctrl.theme, "dark")
        self.assertEqual(self.ctrl.canvas_mat, "graphite")

        # Built-in sample B-H curve loads cleanly with preset axis ranges and can be closed.
        loaded = self.ctrl.load_sample_curve()
        self.assertTrue(loaded["ok"] and loaded["image"]["loaded"])
        self.assertEqual(loaded["calibration"]["xmax"], "1000")
        self.assertEqual(loaded["calibration"]["ymax"], "1.6")
        self.assertIsNone(loaded["calibration"]["axis_error"])

        # Inline axis error surfaces immediately in state when invalid.
        bad_axes = self.ctrl.update_axes(xmin="0", xmax="0")
        self.assertIsNotNone(bad_axes["calibration"]["axis_error"])
        self.ctrl.update_axes(xmin="0", xmax="1000")

        # Trace & copy TSV to clipboard (mocked OS clipboard write for deterministic CI).
        self.ctrl.set_roi([(144, 676), (1120, 96)])
        self.ctrl.add_seed(632, 130)
        traced = self.ctrl.auto_trace()
        self.assertTrue(traced["ok"] and len(self.ctrl.trace_px) > 500)
        with patch("curvedigitizer.backend._copy_text_to_clipboard", return_value=True) as mock_cp:
            copied = self.ctrl.copy_export_tsv()
            self.assertTrue(copied["ok"])
            mock_cp.assert_called_once()
            tsv_arg = mock_cp.call_args[0][0]
            self.assertEqual(len(tsv_arg.strip().splitlines()), 300)

        closed = self.ctrl.close_image()
        self.assertFalse(closed["image"]["loaded"])
        self.assertEqual(closed["active_step"], 0)

    def test_extreme_log_axes_do_not_crash_trim_or_export(self):
        self.prepare()
        self.ctrl.trace_px = [(x, 500) for x in range(200, 1001)]
        # Adjacent floats near 1e300 that share identical log10 value must be rejected cleanly.
        xmin_str = repr(1e300)
        xmax_str = repr(math.nextafter(1e300, math.inf))
        st = self.ctrl.update_axes(xmin=xmin_str, xmax=xmax_str, log_x=True)
        self.assertIsNotNone(st["calibration"]["axis_error"])
        self.assertFalse(st["export"]["export_ready"])
        trim_st = self.ctrl.update_refine_params(trim_xmin=xmin_str)
        self.assertFalse(trim_st["export"]["export_ready"])

        # Extreme 1e308 log range that would overflow 10**x must be rejected cleanly (including PNG).
        st_ovf = self.ctrl.update_axes(xmin="1e308", xmax="1.7976931348623157e308", log_x=True)
        self.assertIsNotNone(st_ovf["calibration"]["axis_error"])
        self.assertFalse(st_ovf["export"]["export_ready"])
        self.assertFalse(st_ovf["export"]["png_ready"])
        png_res = self.ctrl.export_png_to(self.tmp_path / "blocked_ovf.png")
        self.assertFalse(png_res["ok"])
        self.assertFalse((self.tmp_path / "blocked_ovf.png").exists())

    def test_trace_param_changes_mark_existing_trace_dirty_and_auto_smooth_stays_live(self):
        self.prepare()
        self.ctrl.add_seed(300, 600)
        self.ctrl.add_seed(800, 400)
        self.ctrl.trace_px = [(x, 500) for x in range(200, 1001)]
        self.ctrl._raw_trace_px = list(self.ctrl.trace_px)
        self.ctrl.trace_dirty = False

        # Toggling auto_smooth must NOT mark dirty.
        st_sm = self.ctrl.update_trace_params(auto_smooth=False)
        self.assertFalse(st_sm["trace"]["trace_dirty"])

        # Toggling bound_to_guides must mark existing trace dirty and block export.
        st_bnd = self.ctrl.update_trace_params(bound_to_guides=True)
        self.assertTrue(st_bnd["trace"]["trace_dirty"])
        self.assertFalse(st_bnd["export"]["export_ready"])

    def test_invalid_trim_values_surface_error_and_block_export(self):
        self.prepare()
        self.ctrl.trace_px = [(x, 500) for x in range(200, 1001)]
        st_bad = self.ctrl.update_refine_params(trim_xmin="not_a_number")
        self.assertIsNotNone(st_bad["refine"]["trim_error"])
        self.assertFalse(st_bad["export"]["export_ready"])

        self.ctrl.update_axes(xmin="1", xmax="1000", log_x=True)
        st_neg = self.ctrl.update_refine_params(trim_xmin="-5")
        self.assertIsNotNone(st_neg["refine"]["trim_error"])
        self.assertFalse(st_neg["export"]["export_ready"])

        # Finite trim bounds that remove all exportable points must explain why (not show waiting).
        self.ctrl.update_axes(xmin="0", xmax="10", log_x=False)
        self.ctrl.trace_px = [(x, 500) for x in range(120, 611)]
        for lang in ("en", "zh"):
            self.ctrl.set_language(lang)
            waiting = self.ctrl.t("preview_waiting")
            for lo, hi in (("20", ""), ("3", "3")):
                with self.subTest(lang=lang, lo=lo, hi=hi):
                    st_empty = self.ctrl.update_refine_params(trim_xmin=lo, trim_xmax=hi)
                    self.assertFalse(st_empty["export"]["export_ready"])
                    self.assertEqual(st_empty["export"]["preview_rows"], [])
                    self.assertNotEqual(st_empty["export"]["preview_hint"], waiting)

    def test_rgb_trns_png_and_lab_tiff_open_cleanly(self):
        # RGB PNG with tRNS color-key transparency must composite onto white, not black.
        trns_png = self.tmp_path / "trns_rgb.png"
        rgb = Image.new("RGB", (60, 40), (0, 0, 0))
        ImageDraw.Draw(rgb).line((5, 20, 55, 20), fill=(200, 10, 10), width=3)
        rgb.save(trns_png, "PNG", transparency=(0, 0, 0))
        res_png = self.ctrl.open_file(str(trns_png))
        self.assertTrue(res_png["ok"])
        self.assertEqual(self.ctrl.image.getpixel((0, 0)), (255, 255, 255))
        self.assertEqual(self.ctrl.image.getpixel((30, 20)), (200, 10, 10))

        # LAB TIFF must convert to RGB cleanly.
        lab_tif = self.tmp_path / "sample_lab.tiff"
        Image.new("LAB", (40, 30), (180, 128, 128)).save(lab_tif, "TIFF")
        res_lab = self.ctrl.open_file(str(lab_tif))
        self.assertTrue(res_lab["ok"])
        self.assertEqual(self.ctrl.image.mode, "RGB")

    def test_pdf_page_token_binding_and_cancel_cleanup(self):
        p1 = Image.new("RGB", (100, 80), "white")
        p2 = Image.new("RGB", (100, 80), (245, 245, 255))
        pdf_path = self.tmp_path / "token_test.pdf"
        p1.save(pdf_path, "PDF", save_all=True, append_images=[p2], resolution=72.0)

        first = self.ctrl.open_file(str(pdf_path))
        tok = first["token"]
        # Mismatched token must be rejected without loading.
        stale = self.ctrl.confirm_pdf_page(1, token=tok + 99)
        self.assertFalse(stale["ok"])
        # Cancel cleans up pending state.
        self.ctrl.cancel_pdf_page(tok)
        self.assertIsNone(self.ctrl._pending_pdf_bytes)

    def test_get_state_does_not_probe_recent_files_on_disk(self):
        self.ctrl.preferences["recent_files"] = ["//unreachable-share/folder/curve.png"]
        with patch("curvedigitizer.backend.os.path.isfile") as mock_isfile:
            st = self.ctrl.get_state()
            mock_isfile.assert_not_called()
        self.assertEqual(
            [entry["path"] for entry in st["recent_files"]],
            ["//unreachable-share/folder/curve.png"],
        )

    def test_subpixel_zero_displacement_anchor_via_controller_preserves_curve_and_preview(self):
        self.ctrl.accept_image(Image.new("RGB", (240, 160), "white"))
        self.ctrl.set_roi([(10, 150), (230, 10)])
        self.ctrl.update_axes(xmin="0", xmax="220", ymin="0", ymax="140")
        raw = [
            (x, 100.0 - 6.25 * math.exp(-((x - 110.0) / 5.0) ** 2))
            for x in range(50, 171)
        ]
        self.ctrl.trace_px = list(raw)
        before_preview = self.ctrl.get_state()["export"]["preview_rows"]
        for method in ("smooth", "linear"):
            with self.subTest(method=method):
                self.ctrl.clear_manual()
                self.ctrl.update_refine_params(method=method, radius=40)
                self.ctrl.add_manual(110.0, 93.75)
                after = self.ctrl.get_corrected_trace_px()
                for (ax, ay), (bx, by) in zip(after, raw):
                    self.assertEqual(ax, bx)
                    self.assertAlmostEqual(ay, by, places=9)
                self.assertEqual(self.ctrl.get_state()["export"]["preview_rows"], before_preview)

    def test_move_seed_crossing_another_seed_keeps_indices_stable(self):
        self.prepare()
        self.ctrl.add_seed(300, 600)
        self.ctrl.add_seed(500, 500)
        self.ctrl.add_seed(800, 400)
        # Drag middle seed (index 1) onto index 0's X column, then drag onward to 450.
        self.ctrl.move_seed(1, 300, 520)
        self.ctrl.move_seed(1, 450, 480)
        self.assertEqual(len(self.ctrl.seed_points), 3)
        self.assertEqual(self.ctrl.seed_points[0], (300, 600))
        self.assertEqual(self.ctrl.seed_points[1], (450, 480))
        self.assertEqual(self.ctrl.seed_points[2], (800, 400))

    def test_high_offset_trim_handle_drag_and_precheck_preserve_subpixel_offset(self):
        self.ctrl.accept_image(Image.new("RGB", (260, 120), "white"))
        self.ctrl.set_roi([(10, 110), (230, 10)])
        self.ctrl.update_axes(xmin="1e9", xmax="1000000001", ymin="0", ymax="10")
        self.ctrl.trace_px = [(x, 60.0) for x in range(10, 231)]
        st = self.ctrl.set_trim_handle_px("left", 10.75)
        lo_px, _ = st["refine"]["trim_px_bounds"]
        self.assertIsNotNone(lo_px)
        self.assertAlmostEqual(lo_px, 10.75, places=3)
        pc = st["export"]["precheck"]
        self.assertNotEqual(pc["x_min"], pc["x_max"])
        self.assertEqual(pc["sig_figs"], 15)
        self.assertEqual(st["export"]["sig_figs"], 15)

    def test_build_portable_supports_openssl3_and_excludes_no_distutils(self):
        import importlib.util

        bp_path = Path(__file__).resolve().parents[1] / "scripts" / "build_portable.py"
        spec = importlib.util.spec_from_file_location("build_portable_mod", bp_path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)

        # Must not exclude 'distutils' (breaks PyInstaller 6.x on Python 3.12+).
        self.assertNotIn("distutils", mod.EXCLUDED_MODULES)

        # Simulate an OpenSSL 3.x portable folder (Python 3.12+) and verify notices + package_zip pass.
        fake_bundle = self.tmp_path / "fake_openssl3_bundle"
        internal = fake_bundle / "_internal"
        internal.mkdir(parents=True)
        (fake_bundle / "LICENSE").write_text("MIT License\n", encoding="utf-8")
        (fake_bundle / "CurveDigitizer.exe").write_bytes(b"stub")
        cfg_path = mod.write_dotnet_remote_load_config(fake_bundle)
        self.assertIn('loadFromRemoteSources enabled="true"', cfg_path.read_text(encoding="utf-8"))
        (internal / "libssl-3.dll").write_bytes(b"stub")
        (internal / "libcrypto-3.dll").write_bytes(b"stub")
        wv2 = internal / "webview" / "lib"
        wv2.mkdir(parents=True)
        (wv2 / "Microsoft.Web.WebView2.Core.dll").write_bytes(b"stub")

        mod.generate_third_party_notices(fake_bundle, "v1.0.2")
        out_zip = self.tmp_path / "openssl3_test.zip"
        summary = mod.package_zip(fake_bundle, out_zip)
        self.assertTrue(out_zip.is_file() and summary["files"] >= 5)

        # Missing, malformed, or disabled .exe.config must be rejected before issuing checksum.
        for bad_label, bad_content in (
            ("missing", None),
            ("malformed", "<configuration><runtime>"),
            (
                "disabled",
                '<?xml version="1.0"?><configuration><runtime>'
                '<loadFromRemoteSources enabled="false"/></runtime></configuration>',
            ),
        ):
            with self.subTest(config_case=bad_label):
                if bad_content is None:
                    cfg_path.unlink(missing_ok=True)
                else:
                    cfg_path.write_text(bad_content, encoding="utf-8")
                bad_zip = self.tmp_path / f"bad_cfg_{bad_label}.zip"
                with self.assertRaises(RuntimeError):
                    mod.package_zip(fake_bundle, bad_zip)
                self.assertFalse(bad_zip.with_suffix(".zip.sha256").exists())
        mod.write_dotnet_remote_load_config(fake_bundle)

        icon_path = mod._generate_app_icon(self.tmp_path / "app.ico")
        self.assertTrue(icon_path.is_file() and icon_path.stat().st_size > 1024)
        with Image.open(icon_path) as ico:
            self.assertEqual(ico.format, "ICO")

    def test_16bit_grayscale_trns_png_preserves_opaque_black_pixels(self):
        import struct

        img16 = Image.frombytes("I;16", (4, 1), struct.pack("<HHHH", 0, 256, 32768, 65535))
        img16_path = self.tmp_path / "gray16_trns.png"
        img16.save(img16_path, "PNG", transparency=256)
        res = self.ctrl.open_file(str(img16_path))
        self.assertTrue(res["ok"])
        self.assertEqual(self.ctrl.image.getpixel((0, 0)), (0, 0, 0))
        self.assertEqual(self.ctrl.image.getpixel((1, 0)), (255, 255, 255))
        self.assertEqual(self.ctrl.image.getpixel((3, 0)), (255, 255, 255))

    def test_pdf_token_invalidated_on_png_open_and_never_reused_after_close(self):
        p1 = Image.new("RGB", (100, 80), "white")
        p2 = Image.new("RGB", (100, 80), (245, 245, 255))
        pdf_path = self.tmp_path / "token_lifecycle.pdf"
        p1.save(pdf_path, "PDF", save_all=True, append_images=[p2], resolution=72.0)
        png_path = self.tmp_path / "override.png"
        p1.save(png_path, "PNG")

        first = self.ctrl.open_file(str(pdf_path))
        tok1 = first["token"]
        # Opening a PNG invalidates the pending PDF.
        self.ctrl.open_file(str(png_path))
        self.assertFalse(self.ctrl.confirm_pdf_page(2, token=tok1)["ok"])

        # Closing and opening a new PDF must allocate a strictly higher token.
        self.ctrl.close_image()
        second = self.ctrl.open_file(str(pdf_path))
        self.assertGreater(second["token"], tok1)
        self.assertFalse(self.ctrl.confirm_pdf_page(2, token=tok1)["ok"])

    def test_local_url_guard_supports_cjk_spaces_and_renderer_error_exits_cleanly(self):
        from curvedigitizer.app import _check_windows_renderer, _is_allowed_local_url

        entry = Path(self.tmp_path / "中文 目录 (test)" / "index.html")
        uri = entry.as_uri()
        self.assertTrue(_is_allowed_local_url(uri, entry))
        # Unescaped .NET-style URI with Chinese chars and %20 spaces must also match.
        raw_dotnet_uri = f"file:///{entry.as_posix().lstrip('/').replace(' ', '%20')}"
        self.assertTrue(_is_allowed_local_url(raw_dotnet_uri, entry))
        self.assertFalse(_is_allowed_local_url("https://example.com/", entry))
        self.assertFalse(_is_allowed_local_url((entry.parent / "other.html").as_uri(), entry))

        import importlib

        wv_guilib = importlib.import_module("webview.guilib")
        with (
            patch("curvedigitizer.app.sys.platform", "win32"),
            patch.object(wv_guilib, "initialize", side_effect=RuntimeError("webview2 init failed")),
            patch("curvedigitizer.app._show_fatal_notice") as mock_notice,
        ):
            with self.assertRaises(SystemExit) as cm:
                _check_windows_renderer(self.ctrl)
            self.assertEqual(cm.exception.code, 2)
            mock_notice.assert_called_once()


class StartupTests(unittest.TestCase):
    def test_controller_does_not_import_tkinter_or_numpy(self):
        code = (
            "import sys; "
            "from curvedigitizer.backend import DigitizerController; "
            "c = DigitizerController(); "
            "bad = [m for m in ('numpy', 'tkinter', 'pypdfium2') if m in sys.modules]; "
            "assert not bad, bad"
        )
        env = dict(os.environ)
        env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1] / "src")
        proc = subprocess.run([sys.executable, "-c", code], env=env, capture_output=True, text=True)
        self.assertEqual(proc.returncode, 0, proc.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
