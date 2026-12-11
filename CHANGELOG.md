# Changelog

All notable changes to Curve Digitizer will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.1] - 2026-12-11

### Fixed
- **Windows Browser-Downloaded Portable Launch (Mark of the Web)**: Bundled `CurveDigitizer.exe.config` (`<loadFromRemoteSources enabled="true" />`) alongside `CurveDigitizer.exe` so `.NET` loads `Python.Runtime.dll` and `Microsoft.Web.WebView2.*.dll` cleanly even when Windows attaches `Zone.Identifier` to extracted ZIP contents.
- **Honest Renderer Startup Diagnostics**: Include the actual exception details when Windows WebView backend initialization raises an unexpected error instead of masking it behind a generic missing-WebView2 prompt.
- **Zero-Warning Release Workflow**: Switched GitHub Release asset publishing to GitHub's native `gh release create` CLI, eliminating the Node.js 20 deprecation warning from `softprops/action-gh-release@v2`.

## [1.0.0] - 2026-12-11

### Added
- **Offline `pywebview` Dual-Theme Workbench**: Modern HTML5 Canvas + vanilla JS/CSS desktop UI with Apple Graphite Dark and Silver Porcelain Light themes, live Windows DWM titlebar sync, 3-tone canvas mat contrast, HiDPI 4× crosshair loupe, and unlocked 4-step workflow navigation.
- **Instant Bilingual UI (English / 简体中文)**: Auto-detects system locale and switches live in place without losing loaded images, calibration, or traces, including synchronized `lang` and ARIA labels.
- **Pure-Python + Pillow C Core (Zero NumPy, Zero Tkinter, Zero AGPL)**: Permissive MIT-compatible dependency stack (`Pillow`, `pypdfium2`, `pywebview>=6.0`) with lazy startup and vector-rendered built-in B-H sample plot.
- **Optional Step 03 Refine & Trim**:
  - Residual/delta-blended PCHIP local correction preserving existing curve features under zero-displacement anchors and keeping distant anchor clusters strictly local.
  - Oscilloscope-style draggable Start/End X trim cursors and numeric X range bounds, plus direct Step 02 → Step 04 export bypass.
- **Consistent Export Suite**: Unified validation and adaptive monotonic-X formatting shared across the customizable live preview drawer (`2–1000` points), UTF-8 BOM CSV, strict ASCII CRLF ANSYS Maxwell `.tab`, source-resolution Overlay PNG, and clipboard TSV copy — all using atomic temp-file replacement.
- **Portable Packaging & Compliance**: PyInstaller Windows x64 portable ZIP builder (`scripts/build_portable.py`) with automated `THIRD_PARTY_NOTICES.txt` manifest generation, LAB TIFF (`ImageCms`) support, `--check-runtime` self-test (requiring Edge WebView2 on Windows), and SHA-256 checksums.
- **Automated Quality & Security Hardening**:
  - Joint off-grid tangent recovery when a single guide lands on a horizontal gridline intersection, plus minimum real-pixel support checks preventing false traces on blank areas.
  - Strict finite log10 axis/domain validation, `tRNS` transparency compositing onto white, document-versioned async image/PDF/drop guards, whitelisted JS bridge proxy, and verified tag-matched GitHub Actions Release workflow.
