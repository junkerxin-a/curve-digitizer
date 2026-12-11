"""Numeric data exporters for CSV and ANSYS Maxwell B-H TAB datasets."""

import csv
import io
import math
import os
import tempfile
from pathlib import Path


def _validate_rows(points):
    rows = [(float(x), float(y)) for x, y in points]
    if len(rows) < 2:
        raise ValueError("At least two curve points are required.")
    if not all(math.isfinite(value) for row in rows for value in row):
        raise ValueError("Curve coordinates must be finite numbers.")
    return rows


def format_export_rows_with_precision(points):
    """Format validated (x, y) rows and return ``(formatted_rows, sig_figs)``.

    Starts at 12 significant digits (the default engineering precision) and escalates
    to 15 or 17 significant digits when narrow high-offset X spans (e.g. 1e9..1e9+1)
    would otherwise collide after decimal rounding. Raises ValueError if float64
    cannot represent strictly distinct X values.
    """
    rows = _validate_rows(points)
    for digits in (12, 15, 17):
        fmt = f".{digits}g"
        formatted = [(format(x, fmt), format(y, fmt)) for x, y in rows]
        xs_text = [pair[0] for pair in formatted]
        if len(set(xs_text)) != len(xs_text):
            continue
        xs_parsed = [float(s) for s in xs_text]
        strictly_inc = all(a < b for a, b in zip(xs_parsed, xs_parsed[1:]))
        strictly_dec = all(a > b for a, b in zip(xs_parsed, xs_parsed[1:]))
        if strictly_inc or strictly_dec:
            return formatted, digits
    raise ValueError(
        "X range and output points cannot be represented as strictly distinct X values."
    )


def format_export_rows(points):
    """Format validated (x, y) rows with guaranteed distinct, strictly monotonic X strings."""
    formatted, _ = format_export_rows_with_precision(points)
    return formatted


def atomic_write_bytes(path, payload: bytes):
    """Atomically write bytes via a unique temp file in the destination directory."""
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(target.parent), prefix=f".{target.name}.", suffix=".tmp"
    )
    tmp_path = Path(tmp_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(tmp_path, target)
    except BaseException:
        tmp_path.unlink(missing_ok=True)
        raise


def write_csv(path, points, headers=("x", "y")):
    """Atomically write calibrated (x, y) pairs to UTF-8-BOM CSV matching preview precision."""
    formatted = format_export_rows(points)
    buf = io.StringIO()
    writer = csv.writer(buf, lineterminator="\r\n")
    writer.writerow(list(headers))
    for x_str, y_str in formatted:
        writer.writerow([x_str, y_str])
    atomic_write_bytes(path, buf.getvalue().encode("utf-8-sig"))


def write_maxwell_tab(path, points):
    """Atomically write calibrated X=H, Y=B without changing units or adding an origin."""
    formatted = format_export_rows(points)
    # Match CSV/preview precision; ASCII avoids a BOM and locale-specific decimals.
    text = "".join(f"{h_str}\t{b_str}\r\n" for h_str, b_str in formatted)
    atomic_write_bytes(path, text.encode("ascii"))
