"""Tests for ANSYS Maxwell B-H TAB interchange and controller export parity."""

import csv
import string
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from _fixtures import ControllerTestCase
from PIL import Image

from curvedigitizer.export import write_maxwell_tab
from curvedigitizer.i18n import TRANSLATIONS, tr


class TabFileTests(unittest.TestCase):
    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmpdir.cleanup)
        self.tmp_path = Path(self._tmpdir.name)

    def test_numeric_ascii_contract_preserves_column_order_and_missing_origin(self):
        target = self.tmp_path / "曲线.tab"
        points = [(1.234567890123e-9, -4.5e8), (1000.25, 0.01234567890123)]
        write_maxwell_tab(target, points)
        raw = target.read_bytes()
        self.assertEqual(raw, b"1.23456789012e-09\t-450000000\r\n1000.25\t0.0123456789012\r\n")
        self.assertFalse(raw.startswith(b"\xef\xbb\xbf"))
        self.assertEqual(len(raw.decode("ascii").splitlines()), len(points))

    def test_invalid_data_does_not_create_or_overwrite_a_file(self):
        target = self.tmp_path / "sentinel.tab"
        target.write_bytes(b"preserve me")
        for points in (
            [],
            [(0, 0)],
            [(0, 0), (1, float("nan"))],
            [(0, 0), (float("inf"), 1)],
            [(0, -float("inf")), (1, 1)],
        ):
            with self.subTest(points=points), self.assertRaises(ValueError):
                write_maxwell_tab(target, points)
            self.assertEqual(target.read_bytes(), b"preserve me")

    def test_tab_messages_have_both_locales_and_matching_placeholders(self):
        for key in (
            "tab_button",
            "tab_menu",
            "tab_help_menu",
            "tab_title",
            "tab_filetype",
            "tab_error",
            "tab_invalid",
            "tab_success",
            "tab_help",
        ):
            english = TRANSLATIONS["en"][key]
            chinese = TRANSLATIONS["zh"][key]
            fields = lambda text: {name for _, name, _, _ in string.Formatter().parse(text) if name}
            self.assertTrue(english and chinese, key)
            self.assertEqual(fields(english), fields(chinese), key)
        self.assertIn("X=H", tr("en", "tab_title"))
        self.assertIn("导出", tr("zh", "tab_title"))


class TabControllerTests(ControllerTestCase):
    def prepare(self):
        self.ctrl.accept_image(Image.new("RGB", (160, 120), "white"))
        self.ctrl.set_roi([(0, 119), (159, 0)])
        self.ctrl.update_axes(xmin="10", xmax="1000", ymin="0", ymax="3.6", log_x=True, log_y=False)
        self.ctrl.update_export_params(npts=7, preview_count="7")
        self.ctrl.trace_px = [(10, 90), (80, 60), (150, 20)]
        self.ctrl.add_manual(70, 55)
        self.ctrl.add_manual(100, 35)

    def test_tab_export_matches_csv_and_preview(self):
        self.prepare()
        tab_path = self.tmp_path / "curve.tab"
        csv_path = self.tmp_path / "curve.csv"
        res_tab = self.ctrl.export_tab_to(tab_path)
        res_csv = self.ctrl.export_csv_to(csv_path)
        self.assertTrue(res_tab["ok"])
        self.assertTrue(res_csv["ok"])

        with csv_path.open(encoding="utf-8-sig", newline="") as stream:
            csv_rows = list(csv.reader(stream))
        tab_rows = [line.split("\t") for line in tab_path.read_text(encoding="ascii").splitlines()]
        self.assertEqual(csv_rows[0], ["x", "y"])
        self.assertEqual(tab_rows, csv_rows[1:])
        self.assertEqual(len(tab_rows), 7)
        self.assertGreater(float(tab_rows[0][0]), 10)
        for idx, x_str, y_str in res_tab["export"]["preview_rows"]:
            self.assertEqual([x_str, y_str], tab_rows[idx - 1])

    def test_blocked_and_dirty_states(self):
        self.assertFalse(self.ctrl.get_state()["export"]["export_ready"])
        blocked = self.ctrl.export_tab_to(self.tmp_path / "blocked.tab")
        self.assertFalse(blocked["ok"])

        self.prepare()
        self.ctrl.trace_dirty = True
        self.assertFalse(self.ctrl.get_state()["export"]["export_ready"])
        dirty_res = self.ctrl.export_tab_to(self.tmp_path / "dirty.tab")
        self.assertFalse(dirty_res["ok"])

    def test_write_errors_return_error_without_overwriting_status(self):
        self.prepare()
        before = self.ctrl.status_key
        with patch("curvedigitizer.backend.write_maxwell_tab", side_effect=PermissionError("read-only")):
            res = self.ctrl.export_tab_to(self.tmp_path / "invalid.tab")
        self.assertFalse(res["ok"])
        self.assertIn("read-only", res["error"])
        self.assertEqual(self.ctrl.status_key, before)

    def test_high_offset_x_range_never_produces_duplicate_x_in_preview_csv_or_tab(self):
        self.ctrl.accept_image(Image.new("RGB", (200, 120), "white"))
        self.ctrl.set_roi([(0, 119), (199, 0)])
        self.ctrl.update_axes(xmin="1e9", xmax="1000000001", ymin="0", ymax="10", log_x=False, log_y=False)
        self.ctrl.update_export_params(npts=300, preview_count="300")
        self.ctrl.trace_px = [(0, 100), (199, 20)]

        tab_path = self.tmp_path / "high_offset.tab"
        csv_path = self.tmp_path / "high_offset.csv"
        res_tab = self.ctrl.export_tab_to(tab_path)
        res_csv = self.ctrl.export_csv_to(csv_path)
        self.assertTrue(res_tab["ok"])
        self.assertTrue(res_csv["ok"])

        tab_rows = [line.split("\t") for line in tab_path.read_text(encoding="ascii").splitlines()]
        with csv_path.open(encoding="utf-8-sig", newline="") as stream:
            csv_rows = list(csv.reader(stream))[1:]
        self.assertEqual(len(tab_rows), 300)
        self.assertEqual(tab_rows, csv_rows)
        xs_str = [r[0] for r in tab_rows]
        xs_val = [float(x) for x in xs_str]
        self.assertEqual(len(set(xs_str)), 300)
        self.assertTrue(all(xs_val[i] < xs_val[i + 1] for i in range(len(xs_val) - 1)))
        for idx, x_str, y_str in res_tab["export"]["preview_rows"]:
            self.assertEqual([x_str, y_str], tab_rows[idx - 1])


if __name__ == "__main__":
    unittest.main(verbosity=2)
