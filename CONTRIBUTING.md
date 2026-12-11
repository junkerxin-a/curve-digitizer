# Contributing to Curve Digitizer

Thank you for your interest in contributing! This project prioritizes **numerical honesty, low dependencies, offline reliability, and clean engineering UX**.

## Development Setup

1. Ensure you have Python 3.10+ (and Node.js if editing `src/curvedigitizer/web/app.js`).
2. On Linux, install a supported `pywebview` backend (GTK/WebKitGTK recommended; see [pywebview installation](https://pywebview.flowrl.com/guide/installation.html)). Windows 10/11 (Edge WebView2) and macOS (WebKit) work out of the box.
3. Create a virtual environment and install in editable mode with dev tools:

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate  |  macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
```

## Running Tests & Linting

```bash
pytest -v
ruff check src tests scripts
node --check src/curvedigitizer/web/app.js
```

## Engineering Guidelines

- **Keep `curvedigitizer.algorithms` GUI-free and NumPy-free**: All tracing, smoothing, and interpolation logic must remain pure Python + Pillow functions testable without launching a desktop window.
- **Keep the web UI 100% offline**: Never reference external CDNs, remote fonts, or external scripts in `src/curvedigitizer/web/`.
- **Preserve strict RPC & state integrity**: All methods exposed to `pywebview` must go through the whitelisted `DesktopApi._create_js_bridge()` proxy, and export/preview pipelines must share one validation/formatting source of truth.
- **No copyrighted third-party datasheets in PRs**: Add tests using deterministic synthetic benchmark plots in `tests/` so ground truth is exact and license-clean.
- **Respect license compatibility**: This project is MIT-licensed. Do not introduce GPL/AGPL runtime dependencies.
- **Keep exports honest**: Never silently alter units, swap axes, duplicate X coordinates, or invent points (such as `(0, 0)`) without explicit user opt-in.

## Submitting a Pull Request

1. Fork the repository and create a feature/fix branch from `main`.
2. Add or update unit/regression tests covering your change.
3. Verify `pytest -v`, `ruff check src tests scripts`, and `node --check src/curvedigitizer/web/app.js` pass cleanly.
4. Open a pull request describing the motivation, edge cases considered, and verification results.
