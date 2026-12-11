"""Pure pixel tracing, bounded smoothing, and shape-preserving correction.

This module has no GUI or NumPy dependency; it uses Pillow's C imaging engine
for fast 2D pre-filtering and standard-library Python math for 1D curve ops.
"""

import math
from bisect import bisect_right
from statistics import median


class TracingError(ValueError):
    """Structured tracing error with a locale-independent error code."""

    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def unique_points(points):
    """Deduplicate by integer pixel column; last edit wins on collisions."""
    return sorted({int(round(x)): float(y) for x, y in points}.items())


def interp1d(query, xp, fp):
    """Piecewise linear interpolation matching ``numpy.interp`` for sorted ``xp``."""
    n = len(xp)
    if n == 0:
        return []
    if n == 1:
        return [float(fp[0])] * len(query)
    x0, xn = xp[0], xp[-1]
    y0, yn = float(fp[0]), float(fp[-1])
    out = []
    for q in query:
        qf = float(q)
        if qf <= x0:
            out.append(y0)
        elif qf >= xn:
            out.append(yn)
        else:
            idx = bisect_right(xp, qf) - 1
            if idx >= n - 1:
                idx = n - 2
            dx = xp[idx + 1] - xp[idx]
            t = (qf - xp[idx]) / dx if dx else 0.0
            out.append(fp[idx] + t * (fp[idx + 1] - fp[idx]))
    return out


def pchip(x, y, query):
    """Monotone piecewise cubic Hermite interpolation (no SciPy/NumPy dependency)."""
    xs = [float(v) for v in x]
    ys = [float(v) for v in y]
    qs = [float(v) for v in query]
    n = len(xs)
    if n != len(ys):
        raise ValueError("pchip requires x and y to have the same length")
    if n == 0:
        return []
    if n == 1:
        return [ys[0]] * len(qs)
    h = [xs[k + 1] - xs[k] for k in range(n - 1)]
    if any(dk <= 0.0 or not math.isfinite(dk) for dk in h):
        raise ValueError("pchip requires strictly increasing finite x values")
    delta = [(ys[k + 1] - ys[k]) / h[k] for k in range(n - 1)]
    slopes = [0.0] * n
    if n == 2:
        slopes[0] = slopes[1] = delta[0]
    else:
        for k in range(1, n - 1):
            if delta[k - 1] * delta[k] > 0:
                w1 = 2.0 * h[k] + h[k - 1]
                w2 = h[k] + 2.0 * h[k - 1]
                slopes[k] = (w1 + w2) / (w1 / delta[k - 1] + w2 / delta[k])
        for idx, d0, d1, h0, h1 in (
            (0, delta[0], delta[1], h[0], h[1]),
            (-1, delta[-1], delta[-2], h[-1], h[-2]),
        ):
            m = ((2.0 * h0 + h1) * d0 - h0 * d1) / (h0 + h1)
            if m * d0 <= 0:
                m = 0.0
            elif d0 * d1 < 0 and abs(m) > abs(3.0 * d0):
                m = 3.0 * d0
            slopes[idx] = m

    out = []
    last_seg = n - 2
    for q in qs:
        i = bisect_right(xs, q) - 1
        if i < 0:
            i = 0
        elif i > last_seg:
            i = last_seg
        hi = h[i]
        t = (q - xs[i]) / hi
        if t < 0.0:
            t = 0.0
        elif t > 1.0:
            t = 1.0
        t2 = t * t
        t3 = t2 * t
        val = (
            (2.0 * t3 - 3.0 * t2 + 1.0) * ys[i]
            + (t3 - 2.0 * t2 + t) * hi * slopes[i]
            + (-2.0 * t3 + 3.0 * t2) * ys[i + 1]
            + (t3 - t2) * hi * slopes[i + 1]
        )
        out.append(val)
    return out


def smooth_trace(points, anchors=(), radius=4, max_shift=0.75):
    """Reduce pixel quantization within a bounded distance of the detected stroke.

    Positive triangular weights avoid ringing. Linear end extensions retain a
    straight line. Each contiguous segment and guide-to-guide interval is handled
    separately; endpoints and guide anchors remain exact and missing columns are
    never filled. The bound is in source-image Y pixels, before axis conversion.
    """
    base = unique_points(points)
    if max_shift < 0:
        raise ValueError("The smoothing displacement bound must be nonnegative")
    if len(base) < 5 or max_shift == 0:
        return base
    for x_val, y_val in base:
        if not (math.isfinite(x_val) and math.isfinite(y_val)):
            raise ValueError("Trace coordinates must be finite")
    xx = [p[0] for p in base]
    yy = [p[1] for p in base]
    result = list(yy)
    guide_x = {x for x, _ in unique_points(anchors)}
    boundaries = [0]
    for i in range(len(xx) - 1):
        if xx[i + 1] - xx[i] > 1:
            boundaries.append(i + 1)
    boundaries.append(len(base))

    for lo, stop in zip(boundaries, boundaries[1:]):
        pins = sorted({lo, stop - 1, *[i for i in range(lo, stop) if xx[i] in guide_x]})
        for first, last in zip(pins, pins[1:]):
            values = yy[first : last + 1]
            m = len(values)
            if m < 5:
                continue
            r = min(max(1, int(radius)), (m - 1) // 2)
            raw_weights = [float(r + 1 - abs(off)) for off in range(-r, r + 1)]
            w_sum = sum(raw_weights)
            weights = [w / w_sum for w in raw_weights]
            left_slope = (values[r] - values[0]) / r
            right_slope = (values[-1] - values[-1 - r]) / r
            extended = (
                [values[0] + left_slope * k for k in range(-r, 0)]
                + values
                + [values[-1] + right_slope * k for k in range(1, r + 1)]
            )
            vmin = min(values)
            vmax = max(values)
            k_len = 2 * r + 1
            filtered = [0.0] * m
            filtered[0] = values[0]
            filtered[-1] = values[-1]
            for i in range(1, m - 1):
                acc = 0.0
                for j in range(k_len):
                    acc += extended[i + j] * weights[j]
                v = values[i]
                lo_bound = v - max_shift
                hi_bound = v + max_shift
                if acc < lo_bound:
                    acc = lo_bound
                elif acc > hi_bound:
                    acc = hi_bound
                if acc < vmin:
                    acc = vmin
                elif acc > vmax:
                    acc = vmax
                filtered[i] = acc
            result[first : last + 1] = filtered
    return [(int(x), float(y)) for x, y in zip(xx, result)]


def correct_trace(trace, anchors, enabled=True, radius=60, method="smooth"):
    """Blend manual correction anchors into an automatic trace (or build from anchors).

    When an automatic trace exists, anchors separated by more than ``2 * radius``
    columns are treated as independent local correction clusters so fixing two
    distant spots never wipes out the genuine traced curve in between.
    """
    base = unique_points(trace)
    marks = unique_points(anchors)
    if not enabled or not marks:
        return base
    if not base:
        if len(marks) == 1:
            return marks
        xx = list(range(marks[0][0], marks[-1][0] + 1))
        mx = [p[0] for p in marks]
        my = [p[1] for p in marks]
        yy = pchip(mx, my, xx) if method == "smooth" else interp1d(xx, mx, my)
        return list(zip(xx, yy))

    bx = [p[0] for p in base]
    by = [p[1] for p in base]
    radius = max(2, int(radius))

    # Split far-apart anchors into independent clusters so distant edits stay local.
    clusters = [[marks[0]]]
    for point in marks[1:]:
        if point[0] - clusters[-1][-1][0] > 2 * radius:
            clusters.append([point])
        else:
            clusters[-1].append(point)

    replaced_spans = []
    replacements = []
    for cluster in clusters:
        lo = min(cluster[0][0], max(int(bx[0]), cluster[0][0] - radius))
        hi = max(cluster[-1][0], min(int(bx[-1]), cluster[-1][0] + radius))
        # Blend interpolated correction residuals Δ(x) onto the existing trace so
        # zero-displacement anchors preserve every original feature verbatim.
        delta_controls = []
        if lo < cluster[0][0]:
            delta_controls.append((lo, 0.0))
            if lo + 1 < cluster[0][0]:
                delta_controls.append((lo + 1, 0.0))
        for ax, ay in cluster:
            base_y = float(interp1d([ax], bx, by)[0])
            delta_controls.append((ax, float(ay) - base_y))
        if hi > cluster[-1][0]:
            if hi - 1 > cluster[-1][0]:
                delta_controls.append((hi - 1, 0.0))
            delta_controls.append((hi, 0.0))
        ctrl = unique_points(delta_controls)
        cx = [p[0] for p in ctrl]
        cdy = [p[1] for p in ctrl]
        xx = list(range(lo, hi + 1))
        base_yy = interp1d(xx, bx, by)
        delta_yy = pchip(cx, cdy, xx) if method == "smooth" else interp1d(xx, cx, cdy)
        yy = [b_v + d_v for b_v, d_v in zip(base_yy, delta_yy)]
        replaced_spans.append((lo, hi))
        replacements.extend(zip(xx, yy))

    def in_any_span(x_val):
        return any(lo <= x_val <= hi for lo, hi in replaced_spans)

    kept = [(x, y) for x, y in base if not in_any_span(x)]
    return sorted(kept + replacements)


def _histogram_median(counts, total):
    """Return exact median of 0..255 channel histogram counts in O(256)."""
    half_lo = (total - 1) // 2
    half_hi = total // 2
    acc = 0
    v_lo = v_hi = None
    for val, cnt in enumerate(counts):
        acc += cnt
        if v_lo is None and acc > half_lo:
            v_lo = val
        if acc > half_hi:
            v_hi = val
            break
    return 0.5 * (v_lo + v_hi)


def _extract_columns_and_grids(mask_bytes, w, h, verify_fn=None):
    """Build per-column vertical runs, hit lookup, and grid-line flags via C bytes.find."""
    columns = []
    col_hits = []
    row_counts = [0] * h
    col_grid = [False] * w
    # Transpose (w, h) mask via slicing or pre-transposed bytes for contiguous column scans.
    col_threshold = 0.75 * h
    row_threshold = 0.55 * w

    for x in range(w):
        col_slice = mask_bytes[x * h : (x + 1) * h]
        runs = []
        hit_set = set()
        pos = col_slice.find(b"\xff")
        col_count = 0
        while pos != -1:
            end = col_slice.find(b"\x00", pos)
            if end == -1:
                end = h
            if verify_fn is None:
                runs.append((pos, end - 1))
                col_count += end - pos
                for y in range(pos, end):
                    row_counts[y] += 1
                    hit_set.add(y)
            else:
                run_start = -1
                for y in range(pos, end):
                    if verify_fn(x, y):
                        if run_start == -1:
                            run_start = y
                        col_count += 1
                        row_counts[y] += 1
                        hit_set.add(y)
                    elif run_start != -1:
                        runs.append((run_start, y - 1))
                        run_start = -1
                if run_start != -1:
                    runs.append((run_start, end - 1))
            pos = col_slice.find(b"\xff", end)
        columns.append(runs)
        col_hits.append(hit_set)
        if col_count > col_threshold:
            col_grid[x] = True

    row_grid = [cnt > row_threshold for cnt in row_counts]
    return columns, col_hits, row_grid, col_grid


def _build_mask_and_appearance(crop_img, colors, tolerance, dark):
    """Compute column runs, hit lookup, grid flags, and lazy appearance scorer using Pillow C."""
    from PIL import Image, ImageChops

    w, h = crop_img.size
    crop_bytes = crop_img.tobytes()
    tr = float(median([c[0] for c in colors]))
    tg = float(median([c[1] for c in colors]))
    tb = float(median([c[2] for c in colors]))
    t_mean = (tr + tg + tb) / 3.0
    tol = max(1.0, float(tolerance))

    if dark:
        med_gray = float(median([(c[0] + c[1] + c[2]) / 3.0 for c in colors]))
        threshold = min(180.0, max(30.0, med_gray + float(tolerance) * 0.8))
        thresh3 = threshold * 3.0 + 1e-6
        gray_img = crop_img.convert("L", (1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0, 0.0))
        t_hi = min(255, int(math.ceil(threshold)) + 1)
        prefilter = gray_img.point([255 if v <= t_hi else 0 for v in range(256)])
        mask_t = prefilter.transpose(Image.Transpose.TRANSPOSE).tobytes()

        def verify_dark(x, y):
            idx = (y * w + x) * 3
            return (crop_bytes[idx] + crop_bytes[idx + 1] + crop_bytes[idx + 2]) <= thresh3

        columns, col_hits, row_grid, col_grid = _extract_columns_and_grids(mask_t, w, h, verify_dark)

        def appearance_fn(y, x):
            idx = (y * w + x) * 3
            g = (crop_bytes[idx] + crop_bytes[idx + 1] + crop_bytes[idx + 2]) / 3.0
            return abs(g - t_mean) / 100.0

        return columns, col_hits, row_grid, col_grid, appearance_fn

    # Color / pale-ink mode: luminance-independent chroma with background-grid projection.
    ink_r, ink_g, ink_b = tr - t_mean, tg - t_mean, tb - t_mean
    ink_norm = math.sqrt(ink_r * ink_r + ink_g * ink_g + ink_b * ink_b)

    hist = crop_img.histogram()
    total_px = w * h
    raw_bg_r = _histogram_median(hist[0:256], total_px)
    raw_bg_g = _histogram_median(hist[256:512], total_px)
    raw_bg_b = _histogram_median(hist[512:768], total_px)
    bg_mean = (raw_bg_r + raw_bg_g + raw_bg_b) / 3.0
    bg_r = raw_bg_r - bg_mean
    bg_g = raw_bg_g - bg_mean
    bg_b = raw_bg_b - bg_mean
    bg_norm = math.sqrt(bg_r * bg_r + bg_g * bg_g + bg_b * bg_b)
    if bg_norm > 4.0:
        bg_r /= bg_norm
        bg_g /= bg_norm
        bg_b /= bg_norm

    dir_r, dir_g, dir_b = ink_r, ink_g, ink_b
    if bg_norm > 4.0:
        dot_ib = ink_r * bg_r + ink_g * bg_g + ink_b * bg_b
        res_r = ink_r - dot_ib * bg_r
        res_g = ink_g - dot_ib * bg_g
        res_b = ink_b - dot_ib * bg_b
        res_norm = math.sqrt(res_r * res_r + res_g * res_g + res_b * res_b)
        if res_norm > max(3.0, ink_norm * 0.25):
            dir_r, dir_g, dir_b = res_r, res_g, res_b

    strength = math.sqrt(dir_r * dir_r + dir_g * dir_g + dir_b * dir_b)
    tol2 = tol * tol

    if strength < 4.0:
        # Reject clicks on blank page background in color mode instead of matching the whole sheet.
        bg_dist = math.sqrt(
            (tr - raw_bg_r) ** 2 + (tg - raw_bg_g) ** 2 + (tb - raw_bg_b) ** 2
        )
        if bg_dist < max(16.0, tol * 0.35):
            raise TracingError(
                "no_continuous_path",
                "Guide points match the page background instead of a curve stroke.",
            )
        # Preserve ordinary RGB distance behavior for non-background achromatic selections.
        r_ch, g_ch, b_ch = crop_img.split()
        pad = int(math.ceil(tol)) + 1
        rm = r_ch.point([255 if abs(v - tr) <= pad else 0 for v in range(256)])
        gm = g_ch.point([255 if abs(v - tg) <= pad else 0 for v in range(256)])
        bm = b_ch.point([255 if abs(v - tb) <= pad else 0 for v in range(256)])
        prefilter = ImageChops.darker(ImageChops.darker(rm, gm), bm)
        mask_t = prefilter.transpose(Image.Transpose.TRANSPOSE).tobytes()

        def verify_rgb(x, y):
            idx = (y * w + x) * 3
            dr = crop_bytes[idx] - tr
            dg = crop_bytes[idx + 1] - tg
            db = crop_bytes[idx + 2] - tb
            return (dr * dr + dg * dg + db * db) <= tol2

        columns, col_hits, row_grid, col_grid = _extract_columns_and_grids(mask_t, w, h, verify_rgb)

        def appearance_rgb(y, x):
            idx = (y * w + x) * 3
            dr = crop_bytes[idx] - tr
            dg = crop_bytes[idx + 1] - tg
            db = crop_bytes[idx + 2] - tb
            return math.sqrt(dr * dr + dg * dg + db * db) / tol

        return columns, col_hits, row_grid, col_grid, appearance_rgb

    dir_r /= strength
    dir_g /= strength
    dir_b /= strength
    ink_signal = ink_r * dir_r + ink_g * dir_g + ink_b * dir_b
    min_signal = max(2.0, ink_signal * 0.4)
    bright_tol = tol * 1.5
    d_mean = (dir_r + dir_g + dir_b) / 3.0
    w0, w1, w2 = dir_r - d_mean, dir_g - d_mean, dir_b - d_mean

    # Fast Pillow C pre-filtering on brightness band and positive chroma signal.
    gray_img = crop_img.convert("L", (1.0 / 3.0, 1.0 / 3.0, 1.0 / 3.0, 0.0))
    lo_b = int(math.floor(t_mean - bright_tol)) - 1
    hi_b = int(math.ceil(t_mean + bright_tol)) + 1
    bright_mask = gray_img.point([255 if lo_b <= v <= hi_b else 0 for v in range(256)])

    sig_img = crop_img.convert("L", (0.5 * w0, 0.5 * w1, 0.5 * w2, 128.0))
    sig_lo = int(math.floor(128.0 + 0.5 * min_signal)) - 1
    sig_mask = sig_img.point([255 if v >= sig_lo else 0 for v in range(256)])
    prefilter = ImageChops.darker(bright_mask, sig_mask)
    mask_t = prefilter.transpose(Image.Transpose.TRANSPOSE).tobytes()

    def verify_chroma(x, y):
        idx = (y * w + x) * 3
        r_v = crop_bytes[idx]
        g_v = crop_bytes[idx + 1]
        b_v = crop_bytes[idx + 2]
        m_v = (r_v + g_v + b_v) / 3.0
        if abs(m_v - t_mean) > bright_tol:
            return False
        cr, cg, cb = r_v - m_v, g_v - m_v, b_v - m_v
        sig = cr * dir_r + cg * dir_g + cb * dir_b
        if sig < min_signal:
            return False
        dr, dg, db = cr - ink_r, cg - ink_g, cb - ink_b
        return (dr * dr + dg * dg + db * db) <= tol2

    columns, col_hits, row_grid, col_grid = _extract_columns_and_grids(mask_t, w, h, verify_chroma)
    sig_denom = max(8.0, ink_signal)

    def appearance_chroma(y, x):
        idx = (y * w + x) * 3
        r_v = crop_bytes[idx]
        g_v = crop_bytes[idx + 1]
        b_v = crop_bytes[idx + 2]
        m_v = (r_v + g_v + b_v) / 3.0
        cr, cg, cb = r_v - m_v, g_v - m_v, b_v - m_v
        sig = cr * dir_r + cg * dir_g + cb * dir_b
        dr, dg, db = cr - ink_r, cg - ink_g, cb - ink_b
        cdist = math.sqrt(dr * dr + dg * dg + db * db)
        return cdist / tol + abs(sig - ink_signal) / sig_denom * 0.25

    return columns, col_hits, row_grid, col_grid, appearance_chroma


def clip_trace_x(points, x_lo=None, x_hi=None):
    """Clip a sorted (x, y) trace to [x_lo, x_hi] with exact boundary interpolation."""
    if not points or (x_lo is None and x_hi is None):
        return list(points)
    pts = sorted((float(x), float(y)) for x, y in points)
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    raw_lo = xs[0] if x_lo is None else float(x_lo)
    raw_hi = xs[-1] if x_hi is None else float(x_hi)
    if raw_lo > raw_hi or raw_lo > xs[-1] or raw_hi < xs[0]:
        return []
    lo = max(raw_lo, xs[0])
    hi = min(raw_hi, xs[-1])
    if lo == hi:
        return [(lo, interp1d([lo], xs, ys)[0])]
    clipped = [(x, y) for x, y in pts if lo < x < hi]
    y_lo = interp1d([lo], xs, ys)[0]
    y_hi = interp1d([hi], xs, ys)[0]
    return [(lo, y_lo), *clipped, (hi, y_hi)]


def trace_curve(image, roi, seeds, tolerance=55, window=35, dark=True, bound_to_guides=False):
    """Trace through every guide, then optionally extend from the two outer guides.

    A bounded beam retains competing continuations at crossings. Scores combine
    recent slope prediction, slope change, intensity, and soft grid penalties.
    Between guides, a weak spatial prior and an exact end constraint apply.
    """
    if image.mode != "RGB":
        image = image.convert("RGB")
    img_w, img_h = image.size
    (l, b), (r, t) = roi
    l, r, t, b = map(int, (l, r, t, b))
    if not (0 <= l < r < img_w and 0 <= t < b < img_h):
        raise TracingError("invalid_roi", "Plot area must have positive width and height inside the image.")
    guides = unique_points(seeds)
    if not guides or any(not (l <= x <= r and t <= y <= b) for x, y in guides):
        raise TracingError("guides_outside_roi", "Guide points must lie inside the calibrated plot area.")

    crop_img = image.crop((l, t, r + 1, b + 1))
    h = b - t + 1
    colors = [image.getpixel((int(x), int(round(y))))[:3] for x, y in guides]
    columns, col_hits, row_grid, col_grid, appearance_fn = _build_mask_and_appearance(
        crop_img, colors, tolerance, dark
    )
    win = max(3, min(300, int(window)))

    def walk(start, stop_x, end=None, init_slopes=(), escape_grid_cols=0):
        sx, sy = start
        direction = 1 if stop_x > sx else -1
        escape_slope = (
            (sum(init_slopes) / len(init_slopes)) if (escape_grid_cols > 0 and init_slopes) else 0.0
        )
        # (cost, y, recent_slopes, misses, linked_path)
        start_hit = min(h - 1, max(0, int(round(sy)))) in col_hits[sx]
        states = [(0.0, float(sy), tuple(init_slopes)[-9:], 0, (sx, float(sy), None, start_hit))]
        last = states
        for x in range(sx + direction, stop_x + direction, direction):
            next_states = []
            col_runs = columns[x]
            hits_x = col_hits[x]
            is_col_grid = 0.8 if col_grid[x] else 0.0
            in_escape = escape_grid_cols > 0 and abs(x - sx) <= escape_grid_cols and abs(escape_slope) > 0.08
            escape_expected_y = sy + escape_slope * (x - sx) if in_escape else 0.0
            for cost, prev, slopes, misses, path in states:
                slope = sum(slopes) / len(slopes) if slopes else 0.0
                pred = prev + slope * direction
                if end is not None and not slopes:
                    pred = prev + (end[1] - sy) / (stop_x - sx) * direction
                candidates = []
                if end is not None and x == stop_x:
                    candidates = [float(end[1])]
                else:
                    pred_lo = pred - win
                    pred_hi = pred + win
                    for a, z in col_runs:
                        if z < pred_lo or a > pred_hi:
                            continue
                        if z - a < 8:
                            yy = 0.5 * (a + z)
                        elif pred < a:
                            yy = float(a)
                        elif pred > z:
                            yy = float(z)
                        else:
                            yy = pred
                        candidates.append(yy)
                        # When escaping a horizontal gridline intersection, a thick gridline
                        # temporarily merges with the emerging curve into one run [a, z].
                        # Offer the predicted point / off-grid sub-run center so the beam detaches cleanly.
                        if in_escape and z - a < 16:
                            if a <= pred <= z:
                                candidates.append(pred)
                            off_ys = [ry for ry in range(a, z + 1) if not row_grid[ry]]
                            if off_ys and len(off_ys) < (z - a + 1):
                                candidates.append(0.5 * (off_ys[0] + off_ys[-1]))
                if len(slopes) >= 5 and end is None:
                    # A search window is not permission to jump onto distant text
                    # at a curve endpoint. Retain local direction through a gap.
                    continuity = min(win, max(3.0, abs(slope) * 0.65))
                    candidates = [y for y in candidates if abs(y - pred) <= continuity]
                if len(candidates) > 8:
                    candidates.sort(key=lambda y: abs(y - pred))
                    candidates = candidates[:8]
                if not candidates and misses < 8 and 0.0 <= pred < h:
                    candidates = [pred]
                for y in candidates:
                    if abs(y - prev) > win or not 0.0 <= y < h:
                        continue
                    iy = min(h - 1, int(round(y)))
                    ds = (y - prev) * direction
                    # Hard-prune zombie branches trying to ride the horizontal gridline
                    # away from the known off-grid escape trajectory.
                    if in_escape and end is None and row_grid[iy] and abs(y - escape_expected_y) > 1.8:
                        continue
                    hit = iy in hits_x
                    if hit and end is None:
                        # Prevent open extrapolation from jumping onto horizontal gridlines
                        # or plot borders after a sloped curve terminates.
                        if (
                            row_grid[iy]
                            and in_escape
                            and abs(y - escape_expected_y) > 1.2
                            and abs(ds) <= 0.15
                        ):
                            hit = False
                        elif (
                            row_grid[iy]
                            and len(slopes) >= 3
                            and (
                                abs(ds - slope) > 0.6
                                or (abs(ds) <= 0.2 and abs(slope) > 0.12)
                                or (misses > 0 and abs(slope) > 0.12)
                            )
                        ):
                            hit = False
                        elif col_grid[x] and x in (0, r - l) and misses > 0:
                            hit = False
                    new_misses = 0 if hit else misses + 1
                    if new_misses > 8:
                        continue
                    score = abs(y - pred) * 0.65 + abs(ds - slope) * 0.8
                    score += appearance_fn(iy, x) * 0.5 + (0.0 if hit else 4.0)
                    score += (0.8 if row_grid[iy] else 0.0) + is_col_grid
                    if end is not None:
                        remaining = abs(stop_x - x)
                        if remaining and abs(end[1] - y) > win * remaining:
                            continue
                        fraction = (x - sx) / (stop_x - sx)
                        guide_y = sy + fraction * (end[1] - sy)
                        score += 0.025 * abs(y - guide_y)
                    next_slopes = (slopes + (ds,))[-9:] if hit else slopes
                    next_states.append(
                        (cost + score, y, next_slopes, new_misses, (x, y, path, hit))
                    )
            if not next_states:
                if end is not None:
                    raise TracingError(
                        "no_continuous_path",
                        "No continuous curve found between guides. Add points near bends/crossings "
                        "or adjust tolerance and search window.",
                    )
                break
            next_states.sort(key=lambda state: state[0])
            states, seen = [], set()
            for state in next_states:
                st_slopes = state[2]
                mean_s = sum(st_slopes) / len(st_slopes) if st_slopes else 0.0
                key = (round(state[1]), round(mean_s * 2.0), state[3])
                if key not in seen:
                    states.append(state)
                    seen.add(key)
                if len(states) == 12:
                    break
            last = states
        best = min(last, key=lambda state: state[0])
        node = best[4]
        if end is None:
            while node is not None and not node[3]:
                node = node[2]
        result = []
        hit_flags = []
        while node is not None:
            result.append((node[0] + l, node[1] + t))
            hit_flags.append(bool(node[3]))
            node = node[2]
        if end is not None:
            span_cols = abs(stop_x - sx)
            # Exclude start and forced end guide when checking real pixel evidence.
            interior_hits = sum(hit_flags[1:-1])
            interior_len = max(0, len(hit_flags) - 2)
            if span_cols >= 2:
                min_hits = max(1, math.ceil(interior_len * 0.25)) if interior_len >= 4 else 1
                if interior_hits < min_hits:
                    raise TracingError(
                        "no_continuous_path",
                        "No continuous curve pixels found between guide points.",
                    )
            elif not any(hit_flags):
                raise TracingError(
                    "no_continuous_path",
                    "No curve pixels found at the selected guide points.",
                )
        return result

    def segment_tangent(pts, at_left):
        ordered = unique_points(pts)
        if len(ordered) < 4:
            return None
        sample = ordered[:10] if at_left else ordered[-10:]
        diffs = [
            (sample[i + 1][1] - sample[i][1]) / (sample[i + 1][0] - sample[i][0])
            for i in range(len(sample) - 1)
            if sample[i + 1][0] > sample[i][0]
        ]
        return float(median(diffs)) if len(diffs) >= 3 else None

    def grid_trap_ratio(pts, anchor_x, sample_cols=40):
        ordered = [p for p in unique_points(pts) if abs(p[0] - anchor_x) >= 1.0]
        if len(ordered) < 4:
            return 0.0
        ordered.sort(key=lambda p: abs(p[0] - anchor_x))
        sample = ordered[:sample_cols]
        hits = sum(1 for _, py in sample if row_grid[max(0, min(h - 1, int(round(py - t))))])
        return hits / len(sample)

    def fit_offgrid_joint_tangent(gx_local, gy_local):
        """Fit a joint slope from nearby non-grid pixels on both sides of a grid crossing."""
        w_crop = r - l + 1
        col_cands = []
        for dx in range(-48, 49):
            if abs(dx) < 3:
                continue
            cx = gx_local + dx
            if not (0 <= cx < w_crop):
                continue
            max_dy = min(float(win), max(16.0, abs(dx) * 1.8))
            ys_off = []
            for a, z in columns[cx]:
                if z - a >= 14:
                    continue
                cy = 0.5 * (a + z)
                iy = min(h - 1, max(0, int(round(cy))))
                if not row_grid[iy]:
                    if abs(cy - gy_local) <= max_dy:
                        ys_off.append(cy)
                else:
                    # Extract emerging off-grid sub-runs when a curve is still touching a thick gridline.
                    sub_start = None
                    for ry in range(a, z + 2):
                        is_off = ry <= z and not row_grid[ry]
                        if is_off and sub_start is None:
                            sub_start = ry
                        elif not is_off and sub_start is not None:
                            scy = 0.5 * (sub_start + (ry - 1))
                            if abs(scy - gy_local) <= max_dy:
                                ys_off.append(scy)
                            sub_start = None
            if ys_off:
                col_cands.append((dx, ys_off))
        if len(col_cands) < 4:
            return None
        slope_proposals = []
        for dx, ys_off in col_cands:
            for cy in ys_off:
                s = (cy - gy_local) / float(dx)
                if 0.08 < abs(s) <= 4.0:
                    slope_proposals.append(s)
        if not slope_proposals:
            return None
        best_count = 0
        best_inliers = []
        for cand_s in slope_proposals:
            inlier_slopes = []
            left_ok = right_ok = False
            for dx, ys_off in col_cands:
                pred_y = gy_local + cand_s * dx
                closest = min(ys_off, key=lambda cy: abs(cy - pred_y))
                if abs(closest - pred_y) <= 2.4:
                    inlier_slopes.append((closest - gy_local) / float(dx))
                    if dx < 0:
                        left_ok = True
                    else:
                        right_ok = True
            score_cnt = len(inlier_slopes) + (3 if (left_ok and right_ok) else 0)
            if score_cnt > best_count and len(inlier_slopes) >= 4:
                best_count = score_cnt
                best_inliers = inlier_slopes
        if len(best_inliers) < 4:
            return None
        return float(median(best_inliers))

    local = [(x - l, y - t) for x, y in guides]
    restrict = bound_to_guides and len(local) >= 2
    if len(local) >= 2:
        interior = [walk(first, second[0], second) for first, second in zip(local, local[1:])]
        if restrict or local[0][0] <= 0:
            points = [guides[0]]
        else:
            left_tangent = segment_tangent(interior[0], at_left=True)
            init_left = (left_tangent,) * 3 if left_tangent is not None else ()
            points = walk(local[0], 0, init_slopes=init_left)
        for seg in interior:
            points.extend(seg)
        if restrict or local[-1][0] >= r - l:
            points.append(guides[-1])
        else:
            right_tangent = segment_tangent(interior[-1], at_left=False)
            init_right = (right_tangent,) * 3 if right_tangent is not None else ()
            points.extend(walk(local[-1], r - l, init_slopes=init_right))
    else:
        left_pts = [guides[0]] if local[0][0] <= 0 else walk(local[0], 0)
        right_pts = [guides[0]] if local[0][0] >= r - l else walk(local[0], r - l)
        gx = guides[0][0]
        left_trap = grid_trap_ratio(left_pts, gx)
        right_trap = grid_trap_ratio(right_pts, gx)
        if left_trap > 0.5 or right_trap > 0.5:
            joint_slope = fit_offgrid_joint_tangent(int(local[0][0]), float(local[0][1]))
            if left_trap > 0.5 and right_trap > 0.5 and joint_slope is not None:
                esc_cols = min(30, max(12, int(round(4.5 / max(0.1, abs(joint_slope))))))
                init_joint = (joint_slope,) * 4
                if local[0][0] > 0:
                    left_pts = walk(local[0], 0, init_slopes=init_joint, escape_grid_cols=esc_cols)
                if local[0][0] < r - l:
                    right_pts = walk(local[0], r - l, init_slopes=init_joint, escape_grid_cols=esc_cols)
            elif left_trap > 0.5 and local[0][0] > 0:
                rt = segment_tangent(right_pts, at_left=True) if right_trap < 0.35 else None
                use_slope = rt if (rt is not None and abs(rt) > 0.10) else joint_slope
                if use_slope is not None and abs(use_slope) > 0.08:
                    esc_cols = min(30, max(12, int(round(4.5 / max(0.1, abs(use_slope))))))
                    left_pts = walk(local[0], 0, init_slopes=(use_slope,) * 4, escape_grid_cols=esc_cols)
            elif right_trap > 0.5 and local[0][0] < r - l:
                lt = segment_tangent(left_pts, at_left=False) if left_trap < 0.35 else None
                use_slope = lt if (lt is not None and abs(lt) > 0.10) else joint_slope
                if use_slope is not None and abs(use_slope) > 0.08:
                    esc_cols = min(30, max(12, int(round(4.5 / max(0.1, abs(use_slope))))))
                    right_pts = walk(local[0], r - l, init_slopes=(use_slope,) * 4, escape_grid_cols=esc_cols)

        points = left_pts + right_pts
        # Reject single-guide traces with no real curve support (e.g. blank paper or pure gridline).
        dedup_single = unique_points(points)
        real_hits = 0
        offgrid_hits = 0
        for px, py in dedup_single:
            cx = int(px - l)
            cy = min(h - 1, max(0, int(round(py - t))))
            if 0 <= cx < len(col_hits) and cy in col_hits[cx]:
                real_hits += 1
                if not row_grid[cy]:
                    offgrid_hits += 1
        # Count distinct horizontal grid bands (a genuine flat curve alone forms only 1 band).
        grid_bands = sum(
            1 for idx in range(h) if row_grid[idx] and (idx == 0 or not row_grid[idx - 1])
        )
        has_grid_context = grid_bands >= 2 or any(col_grid)
        if real_hits < 2 or (
            has_grid_context
            and grid_trap_ratio(dedup_single, gx) > 0.85
            and offgrid_hits < 3
            and len(dedup_single) >= 6
        ):
            raise TracingError(
                "no_continuous_path",
                "No curve pixels found around the guide point (or guide lies solely on a gridline).",
            )
    # Clicked guides are hard constraints, including subpixel stroke-center cases.
    points.extend(guides)
    return unique_points(points)
