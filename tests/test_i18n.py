"""Tests for full EN/ZH localization, live switching, persistence, and web UI assets."""

import os
import string
import unittest
from unittest.mock import patch

from _fixtures import ControllerTestCase

from curvedigitizer.app import web_entry_path
from curvedigitizer.i18n import SUPPORTED_LANGUAGES, TRANSLATIONS, detect_default_language
from curvedigitizer.preferences import load_preferences


class LocalizationUnitTests(unittest.TestCase):
    def test_all_translation_keys_and_placeholders_match_across_locales(self):
        en_keys = set(TRANSLATIONS["en"])
        zh_keys = set(TRANSLATIONS["zh"])
        self.assertEqual(en_keys, zh_keys)
        fields = lambda text: {name for _, name, _, _ in string.Formatter().parse(text) if name}
        for key in sorted(en_keys):
            for lang in SUPPORTED_LANGUAGES:
                self.assertTrue(TRANSLATIONS[lang][key], f"Empty translation for {lang}.{key}")
            self.assertEqual(
                fields(TRANSLATIONS["en"][key]),
                fields(TRANSLATIONS["zh"][key]),
                f"Placeholder mismatch for key {key}",
            )

    def test_env_override_controls_default_language(self):
        with patch.dict(os.environ, {"CURVE_DIGITIZER_LANG": "en"}):
            self.assertEqual(detect_default_language(), "en")
        with patch.dict(os.environ, {"CURVE_DIGITIZER_LANG": "zh_CN"}):
            self.assertEqual(detect_default_language(), "zh")

    def test_offline_web_assets_exist_with_no_external_cdns(self):
        entry = web_entry_path()
        for name in ("index.html", "style.css", "app.js"):
            asset = entry.parent / name
            self.assertTrue(asset.is_file(), f"Missing asset {name}")
            content = asset.read_text(encoding="utf-8")
            self.assertNotIn("https://", content, f"Offline UI asset {name} must not reference external CDN")


class LocalizationControllerTests(ControllerTestCase):
    def test_live_language_switch_preserves_state_and_export(self):
        _path, roi, guides, _fn = self.open_synthetic_bh()
        self.calibrate_bh(roi)
        for gx, gy in guides:
            self.ctrl.add_seed(gx, gy)
        self.ctrl.auto_trace()
        self.ctrl.add_manual(400, 520)
        self.ctrl.add_manual(650, 460)
        self.ctrl.update_refine_params(method="linear")
        before_export = self.ctrl.get_export_points()

        state_en = self.ctrl.set_language("en")
        self.assertEqual(state_en["language"], "en")
        self.assertEqual(self.ctrl.correction_method, "linear")
        self.assertEqual(self.ctrl.get_export_points(), before_export)
        self.assertEqual(load_preferences().get("language"), "en")
        self.assertIn("yellow anchor(s)", state_en["status_text"])

        state_zh = self.ctrl.set_language("zh")
        self.assertEqual(state_zh["language"], "zh")
        self.assertEqual(self.ctrl.get_export_points(), before_export)
        self.assertEqual(load_preferences().get("language"), "zh")
        self.assertIn("黄色校正锚点", state_zh["status_text"])

    def test_english_tracing_error_has_no_chinese_leak(self):
        from PIL import Image

        self.ctrl.set_language("en")
        self.ctrl.accept_image(Image.new("RGB", (200, 200), "white"))
        self.ctrl.set_roi([(10, 190), (190, 10)])
        self.ctrl.add_seed(30, 100)
        self.ctrl.add_seed(170, 100)
        res = self.ctrl.auto_trace()
        self.assertFalse(res["ok"])
        self.assertIn("No continuous curve found", res["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
