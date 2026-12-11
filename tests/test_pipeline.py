"""End-to-end synthetic pipeline tests: dark B-H, pale color, PDF, smoothing, and exports."""

import base64
import csv
import io
import math
import unittest
from unittest.mock import patch

from _fixtures import ControllerTestCase, make_pale_pink_plot
from PIL import Image


class EndToEndPipelineTests(ControllerTestCase):
    def test_synthetic_bh_trace_smoothing_and_csv_export(self):
        _path, roi, guides, y_for_x = self.open_synthetic_bh()
        self.calibrate_bh(roi)
        for gx, gy in guides:
            self.ctrl.add_seed(gx, gy)
        res = self.ctrl.auto_trace()
        self.assertTrue(res["ok"])

        raw = list(self.ctrl._raw_trace_px)
        smooth = list(self.ctrl.trace_px)
        self.assertGreater(len(smooth), 800)
        self.assertLessEqual(max(abs(y - z) for (_, y), (_, z) in zip(smooth, raw)), 0.75 + 1e-12)
        for gx, gy in guides:
            self.assertEqual(dict(smooth)[gx], gy)

        sample_xs = [x for x, _ in smooth][::20]
        errs = [abs(dict(smooth)[x] - y_for_x(x)) for x in sample_xs]
        self.assertLessEqual(sum(errs) / len(errs), 1.5)
        self.assertLessEqual(max(errs), 4.5)

        self.ctrl.update_trace_params(auto_smooth=False)
        self.assertEqual(self.ctrl.trace_px, [(x, round(y)) for x, y in raw])
        self.ctrl.update_trace_params(auto_smooth=True)
        self.assertEqual(self.ctrl.trace_px, smooth)

        csv_path = self.tmp_path / "bh_out.csv"
        state = self.ctrl.export_csv_to(csv_path)
        self.assertTrue(state["ok"])
        with csv_path.open(encoding="utf-8-sig", newline="") as stream:
            rows = list(csv.reader(stream))
        self.assertEqual(rows[0], ["x", "y"])
        self.assertEqual(len(rows) - 1, 300)
        values = [(float(x), float(y)) for x, y in rows[1:]]
        self.assertTrue(all(math.isfinite(x) and math.isfinite(y) for x, y in values))
        self.assertTrue(all(values[i + 1][0] > values[i][0] for i in range(len(values) - 1)))

        for idx, x_str, y_str in state["export"]["preview_rows"]:
            self.assertEqual([x_str, y_str], rows[idx])

        png_path = self.tmp_path / "bh_overlay.png"
        self.ctrl.add_manual(600, 420)
        png_state = self.ctrl.export_png_to(png_path)
        self.assertTrue(png_state["ok"])
        with Image.open(png_path) as preview:
            self.assertEqual(preview.size, self.ctrl.image.size)
            self.assertEqual(preview.getpixel((600, 420)), (255, 200, 0))

    def test_synthetic_pale_pink_pipeline(self):
        img, roi, guides, y_for_x = make_pale_pink_plot()
        self.ctrl.accept_image(img)
        self.ctrl.set_roi(roi)
        self.ctrl.update_axes(xmin="0.1", xmax="2.0", ymin="1", ymax="100", log_x=True, log_y=True)
        self.ctrl.update_trace_params(dark=False)
        for gx, gy in guides:
            self.ctrl.add_seed(gx, gy)
        self.ctrl.auto_trace()
        points = dict(self.ctrl.trace_px)
        self.assertGreater(len(points), 400)
        max_err = max(abs(y - y_for_x(x)) for x, y in points.items())
        self.assertLessEqual(max_err, 2.5)

    def test_pdf_open_multipage_with_non_ascii_path(self):
        img1 = Image.new("RGB", (400, 300), "white")
        img2 = Image.new("RGB", (400, 300), (240, 245, 250))
        pdf_path = self.tmp_path / "曲线手册_multipage.pdf"
        img1.save(pdf_path, "PDF", resolution=72.0, save_all=True, append_images=[img2])

        prompt = self.ctrl.open_file(str(pdf_path))
        self.assertTrue(prompt["needs_page"])
        self.assertEqual(prompt["page_count"], 2)

        loaded = self.ctrl.confirm_pdf_page(2)
        self.assertTrue(loaded["ok"])
        self.assertIsNotNone(self.ctrl.image)
        self.assertGreater(self.ctrl.image.width, 800)
        pixel = self.ctrl.image.getpixel((200, 150))
        for actual, expected in zip(pixel, (240, 245, 250)):
            self.assertLessEqual(abs(actual - expected), 3)

    def test_drag_and_drop_bytes_loads_png(self):
        img = Image.new("RGB", (240, 180), (245, 248, 250))
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("ascii")
        res = self.ctrl.open_bytes("dropped_plot.png", b64)
        self.assertTrue(res["ok"])
        self.assertEqual(res["image"]["width"], 240)
        self.assertEqual(res["image"]["name"], "dropped_plot.png")

    def test_overlay_png_filename_with_dot_saves_cleanly(self):
        _path, roi, _guides, _fn = self.open_synthetic_bh()
        self.calibrate_bh(roi)
        self.ctrl.trace_px = [(200, 700), (800, 400)]
        dotted = self.tmp_path / "core_loss_2.5kHz"
        res = self.ctrl.export_png_to(dotted)
        self.assertTrue(res["ok"])
        expected_path = self.tmp_path / "core_loss_2.5kHz.png"
        self.assertTrue(expected_path.is_file())
        with Image.open(expected_path) as saved:
            self.assertEqual(saved.format, "PNG")

    def test_csv_and_preview_oserror_handled_gracefully(self):
        _path, roi, _guides, _fn = self.open_synthetic_bh()
        self.calibrate_bh(roi)
        self.ctrl.trace_px = [(200, 700), (800, 400)]
        before_status = self.ctrl.status_key

        with patch("curvedigitizer.backend.write_csv", side_effect=PermissionError("locked")):
            res_csv = self.ctrl.export_csv_to(self.tmp_path / "locked.csv")
        self.assertFalse(res_csv["ok"])
        self.assertEqual(self.ctrl.status_key, before_status)

        with patch.object(Image.Image, "save", side_effect=PermissionError("locked")):
            res_png = self.ctrl.export_png_to(self.tmp_path / "locked.png")
        self.assertFalse(res_png["ok"])
        self.assertEqual(self.ctrl.status_key, before_status)


if __name__ == "__main__":
    unittest.main(verbosity=2)
