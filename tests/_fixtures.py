"""Shared synthetic engineering plot fixtures and headless controller test base class.

All benchmark images are generated programmatically from exact mathematical
curves so the open-source repository ships zero third-party copyrighted assets
while providing exact ground-truth error assertions.
"""

import math
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from PIL import Image, ImageDraw

from curvedigitizer.backend import DesktopApi, DigitizerController


def make_bh_plot(width=1200, height=900):
    """Generate a synthetic dark B-H curve on a grid with a crossing curve.

    ROI: left=120, bottom=800, right=1100, top=120.
    Axes: X in [10, 100000] (Log10), Y in [0, 3.6] (Linear).
    """
    roi = [(120, 800), (1100, 120)]
    (l, b), (r, t) = roi
    img = Image.new("RGB", (width, height), (255, 255, 255))
    draw = ImageDraw.Draw(img)

    for frac in (0.0, 0.25, 0.5, 0.75, 1.0):
        gx = round(l + frac * (r - l))
        draw.line((gx, t, gx, b), fill=(210, 210, 210), width=1)
    for frac in (0.0, 0.2, 0.4, 0.6, 0.8, 1.0):
        gy = round(b - frac * (b - t))
        draw.line((l, gy, r, gy), fill=(210, 210, 210), width=1)
    draw.rectangle((l, t, r, b), outline=(40, 40, 40), width=2)

    def y_for_x(px):
        fx = (px - l) / (r - l)
        y_phys = 2.2 * (1.0 - math.exp(-3.5 * fx)) + 0.3 * fx
        return b - (y_phys / 3.6) * (b - t)

    def crossing_y(px):
        fx = (px - l) / (r - l)
        y_phys = 0.4 + 2.8 * math.exp(-((fx - 0.35) ** 2) / 0.04)
        return b - (y_phys / 3.6) * (b - t)

    xs = range(l + 20, r - 20, 2)
    draw.line([(x, crossing_y(x)) for x in xs], fill=(80, 80, 80), width=2)
    draw.line([(x, y_for_x(x)) for x in xs], fill=(20, 20, 20), width=4)

    guides = [(260, round(y_for_x(260))), (560, round(y_for_x(560))), (880, round(y_for_x(880)))]
    return img, roi, guides, y_for_x


def make_pale_pink_plot(width=520, height=340):
    """Generate a synthetic pale-pink curve on a tinted green grid."""
    roi = [(40, 300), (480, 40)]
    (l, b), (r, t) = roi
    img = Image.new("RGB", (width, height), (250, 251, 245))
    draw = ImageDraw.Draw(img)

    for gx in range(l, r + 1, 14):
        draw.line((gx, t, gx, b), fill=(196, 210, 135), width=1)
    for gy in range(t, b + 1, 14):
        draw.line((l, gy, r, gy), fill=(196, 210, 135), width=1)
    draw.rectangle((l, t, r, b), outline=(140, 160, 110), width=2)

    def y_for_x(px):
        fx = (px - l) / (r - l)
        return b - (0.12 + 0.72 * (fx**0.85)) * (b - t)

    pts = [(x, y_for_x(x)) for x in range(l + 10, r - 10)]
    draw.line(pts, fill=(236, 205, 221), width=4)
    guides = [(l + 60, round(y_for_x(l + 60))), (r - 60, round(y_for_x(r - 60)))]
    return img, roi, guides, y_for_x


class ControllerTestCase(unittest.TestCase):
    """Isolated headless DigitizerController test case with temp preferences."""

    def setUp(self):
        self._tmpdir = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmpdir.cleanup)
        self.tmp_path = Path(self._tmpdir.name)
        self._env_patch = patch.dict(
            os.environ,
            {
                "CURVE_DIGITIZER_SETTINGS": str(self.tmp_path / "preferences.json"),
                "CURVE_DIGITIZER_LANG": "zh",
            },
        )
        self._env_patch.start()
        self.addCleanup(self._env_patch.stop)
        self.ctrl = DigitizerController()
        self.api = DesktopApi(self.ctrl)

    def open_synthetic_bh(self):
        img, roi, guides, y_for_x = make_bh_plot()
        img_path = self.tmp_path / "synthetic_bh.png"
        img.save(img_path)
        self.ctrl.open_file(str(img_path))
        return img_path, roi, guides, y_for_x

    def calibrate_bh(self, roi):
        self.ctrl.set_roi(roi)
        self.ctrl.update_axes(xmin="10", xmax="100000", ymin="0", ymax="3.6", log_x=True, log_y=False)
