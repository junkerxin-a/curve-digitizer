# Changelog

All notable changes to Curve Digitizer will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.2] - 2026-12-11

### Fixed
- **Crisp Windows Dark-Mode Typography & HiDPI Clarity**: Prioritized native Latin UI fonts (`Segoe UI Variable Text`, `Segoe UI`) ahead of CJK fallbacks (`Microsoft YaHei UI`, `PingFang SC`), replaced all fractional pixel font sizes (`10.5px`/`11.5px`) with integer sizes, synchronized `color-scheme: dark / light` on `<html>`, and enabled Windows Per-Monitor V2 DPI awareness (`SetProcessDpiAwarenessContext(-4)`).
- **Full-Surface Layout, Accessibility & Release Hardening**:
  - Upgraded the left navigation rail and all micro-labels to a `≥ 11px` floor (`11px / 600–700` on rail items) for clearer legibility in dark and light themes.
  - Repositioned the floating 4× precision crosshair loupe to bottom-right with matching bottom-right pointer/trim-handle dodge logic so it never obscures the top HUD, `End ▶` handle, or active editing point.
  - Pinned `Workflow Overview` at the bottom of the inspector with scrollable step content and responsive HUD overflow handling so compact/HiDPI viewports (including `1280×760` logical CSS px at 150% DPI) remain fully reachable.
  - Distinguished untrimmed curves from curves trimmed down to `< 2` points in Data Preview so empty-table hints always explain the active validation reason.
  - Added visible focus rings for switches and Windows `forced-colors` high-contrast mode while replacing default browser outlines on standard themes, fixed English singular/plural labels (`1 guide` / `1 anchor`), and synced canvas trim pill typography.
  - Enforced archived `.exe.config` XML validation (`loadFromRemoteSources enabled="true"`) in `build_portable.py` and exact asset checksum + tag-provenance + idempotent release publishing in `release.yml`.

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
