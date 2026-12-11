"""Unit tests for pure pixel tracing, smoothing, pale ink, and local correction."""

import math
import unittest

from PIL import Image, ImageDraw

from curvedigitizer.algorithms import (
    TracingError,
    clip_trace_x,
    correct_trace,
    pchip,
    smooth_trace,
    trace_curve,
)


class TracingAlgorithmTests(unittest.TestCase):
    def _crossing_image(self):
        im = Image.new("RGB", (201, 201), "white")
        draw = ImageDraw.Draw(im)
        draw.line((0, 50, 200, 150), fill="black", width=3)
        draw.line((0, 150, 200, 50), fill="black", width=3)
        return im

    def test_multiple_guides_keep_branch_at_crossing(self):
        points = dict(
            trace_curve(self._crossing_image(), [(0, 200), (200, 0)], [(10, 55), (190, 145)], window=12)
        )
        self.assertEqual(points[10], 55)
        self.assertEqual(points[190], 145)
        self.assertGreater(len(points), 190)
        for x in range(20, 181):
            self.assertLessEqual(abs(points[x] - (50 + x * 0.5)), 2)

    def test_single_seed_slope_through_crossing(self):
        points = dict(trace_curve(self._crossing_image(), [(0, 200), (200, 0)], [(10, 55)], window=12))
        self.assertLess(abs(points[180] - 140), 2)

    def test_color_distance_no_overflow(self):
        im = Image.new("RGB", (101, 101), "white")
        ImageDraw.Draw(im).line((5, 50, 95, 50), fill=(200, 0, 0), width=3)
        points = trace_curve(im, [(0, 100), (100, 0)], [(20, 50), (80, 50)], dark=False)
        self.assertTrue(all(abs(y - 50) < 2 for _x, y in points))

    def test_short_gap_bridge_but_long_gap_stops(self):
        im = Image.new("RGB", (151, 101), "white")
        draw = ImageDraw.Draw(im)
        draw.line((5, 50, 45, 50), fill="black", width=3)
        draw.line((50, 50, 80, 50), fill="black", width=3)
        draw.line((110, 50, 145, 50), fill="black", width=3)
        points = dict(trace_curve(im, [(0, 100), (150, 0)], [(20, 50)]))
        self.assertIn(70, points)
        self.assertLess(max(points), 110)

    def test_pale_hues_on_paper_reject_background_and_stop_at_long_gap(self):
        for color in [(239, 213, 229), (211, 230, 245), (236, 223, 198), (214, 236, 218)]:
            with self.subTest(color=color):
                image = Image.new("RGB", (181, 111), "white")
                draw = ImageDraw.Draw(image)
                draw.line((10, 80, 80, 59), fill=color, width=3)
                draw.line((115, 48, 165, 33), fill=color, width=3)
                points = dict(trace_curve(image, [(0, 110), (180, 0)], [(30, 74)], dark=False))
                self.assertGreaterEqual(max(points), 75)
                self.assertLess(max(points), 100)
                self.assertGreaterEqual(min(points), 8)
                self.assertLess(max(abs(y - (83 - 0.3 * x)) for x, y in points.items()), 2)

    def test_pale_stroke_on_colored_grid_with_brightness_variation(self):
        image = Image.new("RGB", (241, 151), (250, 251, 245))
        draw = ImageDraw.Draw(image)
        for x in range(0, 241, 6):
            draw.line((x, 0, x, 150), fill=(196, 210, 135))
        for y in range(0, 151, 6):
            draw.line((0, y, 240, y), fill=(196, 210, 135))
        for x in range(15, 226):
            y = round(130 - 0.4 * x)
            level = (x // 35) % 3 * 7
            draw.line((x, y - 1, x, y + 1), fill=(232 + level, 201 + level, 217 + level))
        for x in (72, 120, 168):
            draw.line((x, 0, x, 150), fill=(196, 210, 135))
        draw.line((10, 20, 230, 100), fill=(40, 140, 210), width=2)
        points = dict(trace_curve(image, [(0, 150), (240, 0)], [(35, 116), (205, 48)], dark=False))
        self.assertTrue(all(x in points for x in range(18, 223)))
        self.assertLess(max(abs(y - (130 - 0.4 * x)) for x, y in points.items()), 2)

    def test_invalid_roi_or_guide_rejected(self):
        with self.assertRaises(ValueError):
            trace_curve(self._crossing_image(), [(0, 0), (0, 0)], [(10, 55)])
        with self.assertRaises(ValueError):
            trace_curve(self._crossing_image(), [(0, 200), (200, 0)], [(500, 55)])

    def test_bound_to_guides_prevents_extrapolation_past_outer_guides(self):
        im = Image.new("RGB", (201, 101), "white")
        ImageDraw.Draw(im).line((5, 50, 195, 50), fill="black", width=3)
        points = dict(
            trace_curve(im, [(0, 100), (200, 0)], [(40, 50), (160, 50)], bound_to_guides=True)
        )
        self.assertEqual(min(points), 40)
        self.assertEqual(max(points), 160)

    def test_open_extrapolation_does_not_jump_onto_horizontal_gridline_after_curve_ends(self):
        """Regression test for curves starting inside ROI near a dark horizontal gridline."""
        im = Image.new("RGB", (221, 141), "white")
        draw = ImageDraw.Draw(im)
        # Plot border and dark horizontal gridline at y=60.
        draw.rectangle((10, 10, 210, 130), outline=(40, 40, 40), width=2)
        draw.line((10, 60, 210, 60), fill=(70, 70, 70), width=1)
        # Rising curve starting at x=45, y=105 (does NOT reach left border x=10).
        draw.line((45, 105, 195, 30), fill=(30, 30, 30), width=3)
        points = dict(trace_curve(im, [(10, 130), (210, 10)], [(95, 80), (155, 50)], dark=True))
        # Must stop near true curve start x=45, NOT climb up onto gridline y=60 at x=10.
        self.assertGreaterEqual(min(points), 38)
        self.assertNotIn(10, points)

    def test_single_guide_on_grid_intersection_inherits_clean_side_tangent(self):
        im = Image.new("RGB", (220, 140), "white")
        draw = ImageDraw.Draw(im)
        draw.rectangle((10, 10, 210, 130), outline=(40, 40, 40), width=2)
        draw.line((10, 80, 210, 80), fill=(70, 70, 70), width=1)
        # Sloped curve from (45, 110) to (195, 20) crosses y=80 exactly at x=95.
        draw.line((45, 110, 195, 20), fill=(30, 30, 30), width=3)
        points = dict(trace_curve(im, [(10, 130), (210, 10)], [(95, 80)], dark=True))
        self.assertGreaterEqual(min(points), 38)
        self.assertNotIn(10, points)
        self.assertIn(65, points)
        self.assertLessEqual(abs(points[65] - 98.0), 3.0)

    def test_outer_guide_on_grid_intersection_inherits_interior_tangent(self):
        im = Image.new("RGB", (220, 140), "white")
        draw = ImageDraw.Draw(im)
        draw.rectangle((10, 10, 210, 130), outline=(40, 40, 40), width=2)
        draw.line((10, 80, 210, 80), fill=(70, 70, 70), width=1)
        draw.line((45, 110, 195, 20), fill=(30, 30, 30), width=3)
        points = dict(trace_curve(im, [(10, 130), (210, 10)], [(95, 80), (165, 38)], dark=True))
        self.assertGreaterEqual(min(points), 38)
        self.assertNotIn(10, points)
        self.assertIn(65, points)
        self.assertLessEqual(abs(points[65] - 98.0), 3.0)

    def test_clip_trace_x_interpolates_exact_boundaries(self):
        pts = [(10, 100.0), (20, 80.0), (30, 60.0)]
        clipped = clip_trace_x(pts, 15.0, 25.0)
        self.assertEqual(clipped[0], (15.0, 90.0))
        self.assertEqual(clipped[-1], (25.0, 70.0))
        self.assertEqual(len(clipped), 3)

    def test_clip_trace_x_rejects_disjoint_interval_and_preserves_narrow_bounds(self):
        pts = [(10.0, 100.0), (20.0, 80.0), (30.0, 60.0)]
        self.assertEqual(clip_trace_x(pts, 30.0005, 40.0), [])
        self.assertEqual(clip_trace_x(pts, 0.0, 9.9995), [])
        ultra_narrow = clip_trace_x(pts, 10.0, 10.0000000000005)
        self.assertEqual(len(ultra_narrow), 2)
        self.assertEqual(ultra_narrow[0][0], 10.0)
        self.assertEqual(ultra_narrow[1][0], 10.0000000000005)
        narrow = clip_trace_x([(1e6, 10.0), (1e6 + 1.0, 20.0)], 1e6 + 0.1, 1e6 + 0.2)
        self.assertEqual(len(narrow), 2)
        self.assertAlmostEqual(narrow[0][0], 1e6 + 0.1, places=6)
        self.assertAlmostEqual(narrow[1][0], 1e6 + 0.2, places=6)

    def test_blank_white_image_with_two_guides_raises_tracing_error(self):
        blank = Image.new("RGB", (200, 120), "white")
        with self.assertRaises(TracingError):
            trace_curve(blank, [(0, 119), (199, 0)], [(80, 60), (88, 60)], dark=True)

    def test_color_mode_click_on_white_background_raises_tracing_error(self):
        blank = Image.new("RGB", (200, 120), "white")
        with self.assertRaises(TracingError):
            trace_curve(blank, [(0, 119), (199, 0)], [(80, 60)], dark=False)

    def test_single_guide_on_shallow_curve_horizontal_grid_intersection_recovers_both_sides(self):
        """Regression test: slope -0.2 black line crossing 1px/2px/3px dark gray horizontal grids."""
        for grid_w in (1, 2, 3):
            with self.subTest(grid_width=grid_w):
                im = Image.new("RGB", (240, 160), "white")
                draw = ImageDraw.Draw(im)
                draw.rectangle((10, 10, 230, 150), outline=(40, 40, 40), width=2)
                for gy in (45, 80, 115):
                    draw.line((10, gy, 230, gy), fill=(45, 45, 45), width=grid_w)
                # Shallow line with slope -0.2 crossing y=80 at x=120: y = 80 - 0.2 * (x - 120).
                draw.line((30, 98, 210, 62), fill=(15, 15, 15), width=3)
                points = dict(trace_curve(im, [(10, 150), (230, 10)], [(120, 80)], dark=True))
                self.assertIn(60, points)
                self.assertIn(180, points)
                self.assertLessEqual(abs(points[60] - 92.0), 2.5)
                self.assertLessEqual(abs(points[180] - 68.0), 2.5)


class SmoothingAndCorrectionTests(unittest.TestCase):
    def test_staircase_reduction_with_subpixel_displacement_bound(self):
        xs = list(range(201))
        raw = [round(80 - 0.23 * x) for x in xs]
        points = list(zip(xs, raw))
        result = smooth_trace(points, [(100, raw[100])])
        res_x = [p[0] for p in result]
        res_y = [p[1] for p in result]
        self.assertEqual(res_x, xs)
        raw_d2 = [abs(raw[i + 2] - 2 * raw[i + 1] + raw[i]) for i in range(len(raw) - 2)]
        res_d2 = [abs(res_y[i + 2] - 2 * res_y[i + 1] + res_y[i]) for i in range(len(res_y) - 2)]
        self.assertLess(sum(res_d2) / len(res_d2), 0.2 * sum(raw_d2) / len(raw_d2))
        self.assertLessEqual(max(abs(a - b) for a, b in zip(res_y, raw)), 0.75 + 1e-12)
        self.assertTrue(all(res_y[i + 1] - res_y[i] <= 1e-12 for i in range(len(res_y) - 1)))
        self.assertEqual(res_y[0], raw[0])
        self.assertEqual(res_y[100], raw[100])
        self.assertEqual(res_y[-1], raw[-1])

    def test_linear_data_gaps_and_large_features_are_not_extrapolated(self):
        straight = [(x, 7 + 0.23 * x) for x in range(50)]
        for (ax, ay), (bx, by) in zip(smooth_trace(straight), straight):
            self.assertEqual(ax, bx)
            self.assertAlmostEqual(ay, by, places=12)
        points = [(x, float(x)) for x in range(10)] + [(x, 100.0) for x in range(30, 45)]
        for (ax, ay), (bx, by) in zip(smooth_trace(points), points):
            self.assertEqual(ax, bx)
            self.assertAlmostEqual(ay, by, places=12)
        y = [0.0] * 20 + [20.0] + [0.0] * 20
        result = [p[1] for p in smooth_trace(list(enumerate(y)))]
        self.assertGreaterEqual(result[20], 19.25)
        self.assertTrue(all(0.0 <= v <= 20.0 for v in result))
        self.assertLessEqual(max(abs(a - b) for a, b in zip(result, y)), 0.75 + 1e-12)

    def test_single_anchor_is_local_and_smooth(self):
        raw = [(x, 100) for x in range(201)]
        result = dict(correct_trace(raw, [(100, 60)], radius=40))
        self.assertEqual(result[100], 60)
        self.assertEqual(result[50], 100)
        self.assertEqual(result[150], 100)
        self.assertTrue(all(60 <= y <= 100 for y in result.values()))
        self.assertLess(max(abs(result[x + 1] - result[x]) for x in range(200)), 3)

    def test_far_apart_anchors_preserve_intermediate_auto_trace(self):
        """Regression test: distant local corrections must not wipe out middle trace."""
        raw = [(x, 200.0 - 80.0 * math.sin(math.pi * x / 500.0)) for x in range(501)]
        anchors = [(60, 140.0), (440, 150.0)]
        corrected = dict(correct_trace(raw, anchors, radius=40, method="smooth"))
        self.assertEqual(corrected[60], 140.0)
        self.assertEqual(corrected[440], 150.0)
        raw_map = dict(raw)
        for x in range(120, 381):
            self.assertAlmostEqual(corrected[x], raw_map[x], places=10)

    def test_pchip_hits_anchors_without_overshoot(self):
        x = [0, 20, 50, 100]
        y = [0, 10, 11, 80]
        q = list(range(101))
        yy = pchip(x, y, q)
        for actual, expected in zip(pchip(x, y, x), y):
            self.assertAlmostEqual(actual, expected, places=12)
        self.assertTrue(all(yy[i + 1] >= yy[i] - 1e-12 for i in range(len(yy) - 1)))
        self.assertGreaterEqual(min(yy), 0)
        self.assertLessEqual(max(yy), 80)

    def test_duplicate_anchor_and_disabled_correction(self):
        raw = [(x, 100) for x in range(201)]
        self.assertEqual(dict(correct_trace(raw, [(100, 70), (100, 60)]))[100], 60)
        self.assertEqual(correct_trace(raw, [(100, 60)], False), raw)

    def test_zero_displacement_anchor_preserves_existing_feature_in_both_modes(self):
        """Regression test: residual blending must not flatten nearby real features."""
        raw = [
            (x, 100.0 - 6.25 * math.exp(-((x - 110.0) / 5.0) ** 2))
            for x in range(50, 171)
        ]
        raw_map = dict(raw)
        for method in ("smooth", "linear"):
            with self.subTest(method=method):
                corrected = dict(correct_trace(raw, [(90.0, raw_map[90])], radius=40, method=method))
                for x, y in raw:
                    self.assertAlmostEqual(corrected[x], y, places=9)

    def test_pchip_handles_empty_and_rejects_duplicate_x(self):
        self.assertEqual(pchip([], [], [0.0, 1.0]), [])
        self.assertEqual(pchip([0.0, 1.0], [1.0, 2.0], []), [])
        with self.assertRaises(ValueError):
            pchip([1.0, 1.0, 2.0], [0.0, 1.0, 2.0], [1.5])


if __name__ == "__main__":
    unittest.main(verbosity=2)
