# Curve Digitizer

[![License: MIT](https://img.shields.io/badge/License-MIT-087d73.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-blue.svg)](pyproject.toml)

**English** | [简体中文](README_ZH.md)

**Curve Digitizer** is a lightweight, offline desktop workbench for extracting numerical data from plotted curves in images and PDF datasheets—built with electrical, magnetics, and power-electronics engineers in mind.

No cloud uploads, no account sign-in, no NumPy/SciPy bloat. Open a screenshot or PDF datasheet, calibrate linear or log10 axes, trace dark or pale colored curves (even across tinted grids), refine locally with residual shape-preserving PCHIP anchors or dual-cursor X trimming, and export directly to **CSV**, **ANSYS Maxwell `.tab`**, or **Overlay PNG**.

![Curve Digitizer End-to-End Workflow Demo](docs/assets/demo-workflow.gif)

| Apple Graphite Dark (English · 4× Precision Loupe) | Silver Porcelain Light (简体中文 · Dual-Cursor X Trim) |
| :---: | :---: |
| ![Curve Digitizer Dark Theme Workbench](docs/assets/workbench-dark.png) | ![Curve Digitizer Light Theme Chinese Workbench](docs/assets/workbench-light-zh.png) |

---

## Key Features

- **Offline-First & Zero NumPy Bloat**: Pure Python + Pillow C primitives + `pypdfium2` (Apache-2.0 / BSD-3-Clause) + native OS WebView (`pywebview>=6.0`). NDA and proprietary datasheets stay strictly on your local machine.
- **Dual-Theme Precision Workbench (Dark / Light) & Instant EN / 简体中文 Switch**: Apple Graphite Dark and Silver Porcelain Light themes with Windows DWM titlebar sync, 3-tone canvas mat contrast (`Dark` / `Neutral` / `Light`), HiDPI 4× precision crosshair loupe, and live English / Chinese toggling without losing your current work.
- **Image & Multi-Page PDF Input**: Open PNG, JPG, BMP, TIFF (including LAB TIFF), and multi-page PDF files via dialog, drag-and-drop, or clipboard paste (`Ctrl+V` / `Cmd+V`), plus a built-in vector-rendered B-H sample plot.
- **Linear & Log10 Calibration**: Supports any combination of linear and log10 X/Y axes with exact log-space resampling (eliminating Jensen convexity bias on log-log plots) and live physical `(X, Y)` cursor readout.
- **Guided Beam-Search Auto-Tracing**:
  - **Dark / Gray mode** for black/gray B-H and datasheet plots, with gridline intersection tangent recovery.
  - **Color / Pale-ink mode** using luminance-independent chroma projection to separate faint colored traces (e.g., pale pink core-loss curves) from tinted grid paper.
  - Optional outer-guide bounding and multi-guide path constraints across crossings and short gaps.
- **Reversible Bounded Sub-Pixel Smoothing**: Suppresses pixel staircase quantization within a strict `≤ 0.75 px` bound while keeping every guide point exact and allowing lossless on/off toggling.
- **Optional Local Residual Correction & Dual-Cursor X Trim (Step 03)**:
  - Place or drag yellow PCHIP anchors using residual/delta blending so zero-displacement anchors preserve existing curve features and distant anchor clusters stay strictly local.
  - Oscilloscope-style draggable Start/End X trim cursors and numeric X range inputs.
  - Skip Step 03 entirely and jump straight from Step 02 to Export whenever the auto-trace is already clean.
- **Consistent Export & Live Preview**:
  - Collapsible live preview drawer (customizable `2–1000` points with adaptive monotonic-X precision) sharing the exact same validation and formatting pipeline as all exporters.
  - **CSV** (`x,y`, UTF-8 with BOM for Excel)
  - **ANSYS Maxwell B-H `.tab`** (pure two-column ASCII `H\tB`, CRLF, no BOM, no header, no silent unit conversion or fake origin insertion)
  - **Overlay PNG** (source resolution with ROI, trace, and anchors rendered) & **Copy TSV** to clipboard.

---

## Quick Start

### Option 1: Prebuilt Windows Portable Package (Recommended on Windows)

Download the latest `CurveDigitizer-v1.0.2-Windows-x64-Portable.zip` from GitHub Releases, extract the full folder, and run `CurveDigitizer.exe` (no Python installation required; uses Microsoft Edge WebView2).

> **Note**: Windows 11 includes the Edge WebView2 Runtime out of the box, and Windows 10 systems updated after April 2021 typically have it preinstalled. Because open-source releases are unsigned, Windows Defender SmartScreen may display a prompt on first launch—verify the `.sha256` checksum and choose **More info → Run anyway**. If a stripped or older Windows host lacks WebView2, Curve Digitizer displays an actionable prompt to install Microsoft's Evergreen WebView2 Runtime instead of falling back to legacy MSHTML.

### Option 2: Install from Source (Windows / macOS / Linux)

Requires Python 3.10+ and a native `pywebview` browser engine:
- **Windows**: Microsoft Edge WebView2 Runtime (built-in on Windows 11; typically preinstalled on Windows 10 updated after April 2021, otherwise install the Evergreen WebView2 Runtime)
- **macOS**: Built-in WebKit (included with macOS)
- **Linux**: GTK + WebKitGTK (`python3-gi`, `gir1.2-webkit2-4.1` or `4.0`) or Qt WebEngine (note: if using PyQt instead of PySide/GTK, review PyQt's GPLv3/commercial license terms). See [pywebview installation docs](https://pywebview.flowrl.com/guide/installation.html).

```bash
git clone https://github.com/junkerxin-a/curve-digitizer.git
cd curve-digitizer

python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -e .

# Launch
curve-digitizer
# or
python -m curvedigitizer
```

---

## Workflow Overview

1. **Open Image / PDF**: Click **Open File…** (`Ctrl+O`), **Paste** (`Ctrl+V`), drag-and-drop a file onto the canvas, or load the built-in B-H sample plot.
2. **01 Calibrate Axes**: Click the bottom-left and top-right corners of the plot area, enter physical `X/Y` bounds, and toggle `Log10` axes if needed.
3. **02 Trace Curve**: Place one or more green guide points along the target curve (add extra guides before/after crossings) and click **Auto Trace**. Proceed straight to **04 Export** or open **03 Refine (Optional)**.
4. **03 Refine & Trim (Optional)**: Add or drag yellow correction anchors for local residual PCHIP shaping, or trim start/end X ranges with canvas cursors or numeric bounds. For sparse dashed curves, skip auto-tracing and place yellow anchors directly on visible dashes.
5. **04 Export Data**: Review the live preview table and export **CSV**, **Maxwell TAB**, **Overlay PNG**, or **Copy TSV**.

### Keyboard Shortcuts

| Shortcut | Action |
| :--- | :--- |
| `Ctrl+O` / `Cmd+O` | Open image or PDF |
| `Ctrl+V` / `Cmd+V` | Paste image from clipboard |
| `Ctrl+E` / `Cmd+E` | Export CSV |
| `Ctrl+0` / `Cmd+0` | Fit image to window |
| `Ctrl+Z` / `Cmd+Z` | Undo last guide or correction edit |
| `Mouse Wheel` | Zoom at cursor |
| `Right / Middle Drag` | Pan canvas |
| `Delete` / `BackSpace` | Delete selected point |
| `Esc` | Exit current picking/panning mode or close modal |

---

## Offline & Privacy Notes

- **Zero application network traffic**: Curve Digitizer loads its UI strictly from local `file://` assets bundled with the app, makes zero HTTP/API requests, loads no remote fonts or CDNs, and collects no telemetry.
- **OS WebView & local preferences**: On Windows, the UI renders inside the system Edge WebView2 runtime. User preferences (theme, language, and recent file paths) are stored locally in `data/preferences.json` beside `CurveDigitizer.exe` in portable mode (when `portable.flag` is present), or in your user config directory when installed from source. Remove `data/preferences.json` before sharing a previously used portable folder if you do not want to share local file paths.

---

## ANSYS Maxwell `.tab` Export Contract

The Maxwell `.tab` exporter follows strict engineering honesty rules:
- Two tab-separated numeric columns (`H\tB`), ASCII encoding, CRLF line endings, no header, and no UTF-8 BOM.
- Strictly monotonic, distinct serialized `X` values guaranteed identical to the live preview table and CSV output.
- **No silent unit conversion**, **no axis swapping**, and **no automatic `(0, 0)` origin insertion**—match the plot's units when importing in Maxwell (`Material > Relative Permeability: Nonlinear > B-H Curve > Import Dataset`).

---

## Architecture

```text
curve-digitizer/
├── pyproject.toml                 # PEP 621 package metadata, dependencies, tool config
├── src/curvedigitizer/
│   ├── algorithms.py              # Pure Python + Pillow C tracer, residual PCHIP, bounded smoother
│   ├── app.py                     # Desktop entry point, WebView2 renderer guard, DWM theme sync
│   ├── backend.py                 # DigitizerController state machine & whitelisted DesktopApi bridge
│   ├── export.py                  # Atomic CSV & ANSYS Maxwell TAB writers + monotonic-X formatter
│   ├── i18n.py                    # Complete EN/ZH UI localization strings
│   ├── preferences.py             # Atomic cross-platform / portable settings storage
│   ├── runtime_check.py           # Packaged executable self-test (--check-runtime)
│   └── web/
│       ├── index.html             # Offline workbench markup (zero external assets)
│       ├── style.css              # Dual-theme (Dark/Light) Apple Graphite / Porcelain styling
│       └── app.js                 # HiDPI canvas, 4x loupe, RPC queue, trim & point interactions
├── tests/                         # Copyright-free synthetic ground-truth benchmark & regression suite
├── scripts/
│   └── build_portable.py          # PyInstaller portable ZIP builder, THIRD_PARTY_NOTICES & SHA-256
└── .github/workflows/             # Cross-platform CI & verified Windows tagged Release builds
```

---

## Development & Testing

All automated tests run on deterministic, programmatically generated engineering curves with exact mathematical ground truth (zero copyrighted third-party datasheets in the repository):

```bash
pip install -e ".[dev]"
pytest -v
ruff check src tests scripts
node --check src/curvedigitizer/web/app.js
```

To build and self-test a Windows portable standalone package locally:

```bash
python scripts/build_portable.py
```

The portable ZIP bundles `LICENSE` and an auto-generated `THIRD_PARTY_NOTICES.txt` covering all packaged Python libraries and native runtime components.

---

## Roadmap

- [ ] 3-point affine / 4-point homography calibration for tilted scans and photos
- [ ] Draggable ROI calibration corners & sub-pixel corner nudging
- [ ] Multi-curve management on the same plot & `.cdproj` project save/load
- [x] Full English / Chinese UI language toggle & Dark / Light dual-theme workbench
- [ ] Direct vector path extraction from vector PDFs
- [ ] Parametric path tracing for closed hysteresis (B-H) loops

---

## License

Released under the [MIT License](LICENSE). Third-party runtime components (including `Pillow`, `pypdfium2`, `pywebview`, and bundled Windows WebView2 SDK loader DLLs in portable releases) are documented in `THIRD_PARTY_NOTICES.txt` inside portable builds.
