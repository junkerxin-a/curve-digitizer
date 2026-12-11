"""Build, prune, verify, and archive a lean standalone portable Curve Digitizer bundle."""

import argparse
import ctypes
import hashlib
import importlib.metadata as importlib_metadata
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from curvedigitizer import __version__  # noqa: E402

EXCLUDED_MODULES = (
    "numpy",
    "scipy",
    "matplotlib",
    "tkinter",
    "_tkinter",
    "tcl",
    "tk",
    "unittest",
    "pydoc",
    "doctest",
    "pdb",
    "lib2to3",
    "setuptools",
    "pkg_resources",
    "xmlrpc",
    "ftplib",
    "smtplib",
    "imaplib",
    "poplib",
    "sqlite3",
    "asyncio",
    "multiprocessing",
    "PIL.ImageQt",
    "PIL.ImageTk",
    "PIL.AvifImagePlugin",
    "PIL.WebPImagePlugin",
    "PIL._avif",
    "PIL._webp",
    "PIL._imagingft",
    "PIL._imagingmorph",
    "PIL._imagingmath",
)

# Runtime distributions that may be bundled into the portable executable.
BUNDLED_DISTRIBUTIONS = (
    ("pillow", "MIT-CMU", "https://pillow.readthedocs.io/en/stable/about.html#license"),
    ("pypdfium2", "Apache-2.0 / BSD-3-Clause", "https://github.com/pypdfium2-team/pypdfium2"),
    ("pypdfium2-raw", "Apache-2.0 / BSD-3-Clause", "https://github.com/pypdfium2-team/pypdfium2"),
    ("pywebview", "BSD-3-Clause", "https://github.com/r0x0r/pywebview"),
    ("pythonnet", "MIT", "https://github.com/pythonnet/pythonnet"),
    ("clr-loader", "MIT", "https://github.com/pythonnet/clr-loader"),
    ("bottle", "MIT", "https://bottlepy.org/"),
    ("cffi", "MIT", "https://cffi.readthedocs.io/"),
    ("pycparser", "BSD-3-Clause", "https://github.com/eliben/pycparser"),
    ("proxy-tools", "BSD-3-Clause", "https://github.com/r0x0r/proxy_tools"),
    ("typing-extensions", "PSF-2.0", "https://github.com/python/typing_extensions"),
)


def run(cmd, cwd=ROOT, timeout=None):
    print("+", " ".join(str(part) for part in cmd))
    subprocess.run(cmd, cwd=cwd, check=True, timeout=timeout)


def prune_bundle(bundle_dir: Path) -> int:
    """Remove unused optional codecs and heavy platform-mismatch files before self-test."""
    internal = bundle_dir / "_internal"
    if not internal.is_dir():
        return 0
    removed_bytes = 0

    def remove_path(target: Path):
        nonlocal removed_bytes
        if target.is_dir():
            removed_bytes += sum(p.stat().st_size for p in target.rglob("*") if p.is_file())
            shutil.rmtree(target, ignore_errors=True)
        elif target.is_file():
            removed_bytes += target.stat().st_size
            target.unlink(missing_ok=True)

    patterns = (
        "PIL/_avif*",
        "PIL/_webp*",
        "PIL/_imagingft*",
        "PIL/_imagingmorph*",
        "PIL/_imagingmath*",
        "tcl86t.dll",
        "tk86t.dll",
        "_tcl_data",
        "_tk_data",
    )
    for pattern in patterns:
        for match in internal.glob(pattern):
            remove_path(match)

    # Prune .NET IntelliSense XML doc files (keep all webview/lib/runtimes/* dirs:
    # pywebview's edgechromium.py checks win-arm64, win-x64, and win-x86 at import time).
    if sys.platform == "win32":
        for xml_doc in internal.rglob("*.xml"):
            if "pythonnet" in str(xml_doc).lower() or "webview" in str(xml_doc).lower():
                remove_path(xml_doc)

    return removed_bytes


def _win_file_version(path: Path) -> str:
    """Read Windows PE FileVersion string if available."""
    if sys.platform != "win32":
        return "unknown"
    try:
        version_dll = ctypes.windll.version
        dummy = ctypes.c_uint(0)
        size = version_dll.GetFileVersionInfoSizeW(str(path), ctypes.byref(dummy))
        if not size:
            return "unknown"
        buf = ctypes.create_string_buffer(size)
        if not version_dll.GetFileVersionInfoW(str(path), 0, size, buf):
            return "unknown"
        lp_buf = ctypes.c_void_p()
        u_len = ctypes.c_uint()
        if not version_dll.VerQueryValueW(buf, "\\", ctypes.byref(lp_buf), ctypes.byref(u_len)):
            return "unknown"
        if u_len.value < 52:
            return "unknown"
        # VS_FIXEDFILEINFO: dwFileVersionMS at offset 8, dwFileVersionLS at offset 12
        fixed = (ctypes.c_uint32 * 13).from_address(lp_buf.value)
        ms, ls = fixed[2], fixed[3]
        return f"{ms >> 16}.{ms & 0xFFFF}.{ls >> 16}.{ls & 0xFFFF}"
    except Exception:
        return "unknown"


def _read_dist_license_texts(dist: importlib_metadata.Distribution) -> list[tuple[str, str]]:
    """Collect license/notice files shipped inside an installed distribution."""
    texts: list[tuple[str, str]] = []
    seen: set[str] = set()
    for rel in dist.files or ():
        rel_str = str(rel).replace("\\", "/")
        low = rel_str.lower()
        base = Path(rel_str).name.lower()
        if (
            "licenses/" in low
            or base.startswith(("license", "copying", "notice"))
        ) and not base.endswith((".pyc", ".pyd", ".dll", ".so")):
            if rel_str in seen:
                continue
            seen.add(rel_str)
            try:
                located = Path(dist.locate_file(rel))
                if located.is_file() and located.stat().st_size <= 256 * 1024:
                    try:
                        content = located.read_text(encoding="utf-8").strip()
                    except UnicodeDecodeError:
                        content = located.read_text(encoding="cp1252", errors="replace").strip()
                    if content:
                        texts.append((rel_str, content))
            except Exception:
                continue
    return texts


def _classify_openssl_dlls(ssl_dlls: list[Path]) -> tuple[bool, bool]:
    """Detect whether bundled OpenSSL DLLs are 1.x (OpenSSL/SSLeay) and/or 3.x (Apache-2.0)."""
    has_v1 = False
    has_v3 = False
    for dll in ssl_dlls:
        low = dll.name.lower()
        ver = _win_file_version(dll)
        if "-3" in low or ver.startswith("3."):
            has_v3 = True
        else:
            has_v1 = True
    return has_v1, has_v3


def generate_third_party_notices(bundle_dir: Path, release_version: str) -> Path:
    """Generate THIRD_PARTY_NOTICES.txt reflecting actual bundled packages and native DLLs."""
    lines: list[str] = [
        f"Curve Digitizer {release_version} — Third-Party Software Notices & Manifest",
        "=" * 76,
        "",
        "Curve Digitizer itself is licensed under the MIT License (see LICENSE).",
        "This portable distribution bundles the following third-party Python packages",
        "and native runtime components.",
        "",
        "1. BUNDLED PYTHON PACKAGES",
        "-" * 76,
    ]

    found_dists: list[tuple[str, importlib_metadata.Distribution, str, str]] = []
    for dist_name, expected_license, url in BUNDLED_DISTRIBUTIONS:
        try:
            dist = importlib_metadata.distribution(dist_name)
        except importlib_metadata.PackageNotFoundError:
            continue
        meta_lic = (
            dist.metadata.get("License-Expression")
            or dist.metadata.get("License")
            or expected_license
        )
        # Keep the summary line single-line even if Metadata License contains full text.
        lic_summary = expected_license if "\n" in meta_lic or len(meta_lic) > 80 else meta_lic
        lines.append(f"- {dist.metadata['Name']} {dist.version} | License: {lic_summary} | {url}")
        found_dists.append((dist.metadata["Name"], dist, expected_license, url))

    internal = bundle_dir / "_internal"
    wv2_dlls = sorted(
        p for p in internal.rglob("*WebView2*.dll") if p.is_file()
    ) if internal.is_dir() else []

    if wv2_dlls:
        lines.extend(
            [
                "",
                "2. BUNDLED MICROSOFT EDGE WEBVIEW2 SDK COMPONENTS",
                "-" * 76,
                "This distribution includes redistributable Microsoft Edge WebView2 SDK",
                "loader/interop assemblies collected via pywebview:",
            ]
        )
        for dll in wv2_dlls:
            rel = dll.relative_to(bundle_dir).as_posix()
            ver = _win_file_version(dll)
            lines.append(f"- {rel} (FileVersion: {ver})")
        lines.extend(
            [
                "",
                "Microsoft Edge WebView2 SDK License Terms (Microsoft.Web.WebView2):",
                "Copyright (C) Microsoft Corporation. All rights reserved.",
                "",
                "Redistribution and use in source and binary forms, with or without",
                "modification, are permitted provided that the following conditions are met:",
                "  * Redistributions of source code must retain the above copyright notice,",
                "    this list of conditions and the following disclaimer.",
                "  * Redistributions in binary form must reproduce the above copyright notice,",
                "    this list of conditions and the following disclaimer in the documentation",
                "    and/or other materials provided with the distribution.",
                "  * The name of Microsoft Corporation, or the names of its contributors may",
                "    not be used to endorse or promote products derived from this software",
                "    without specific prior written permission.",
                "",
                'THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"',
                "AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE",
                "IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE",
                "ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT OWNER OR CONTRIBUTORS BE",
                "LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR",
                "CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF",
                "SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS",
                "INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN",
                "CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)",
                "ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE",
                "POSSIBILITY OF SUCH DAMAGE.",
                "",
                "Reference:",
                "https://www.nuget.org/packages/Microsoft.Web.WebView2",
                "https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/distribution",
            ]
        )

    ssl_dlls = sorted(
        p
        for p in internal.rglob("*.dll")
        if p.is_file() and p.name.lower().startswith(("libssl", "libcrypto"))
    ) if internal.is_dir() else []

    if ssl_dlls:
        has_ssl_v1, has_ssl_v3 = _classify_openssl_dlls(ssl_dlls)
        lines.extend(
            [
                "",
                "2B. BUNDLED OPENSSL SHARED LIBRARIES (VIA PYTHON RUNTIME)",
                "-" * 76,
            ]
        )
        for dll in ssl_dlls:
            rel = dll.relative_to(bundle_dir).as_posix()
            ver = _win_file_version(dll)
            lines.append(f"- {rel} (FileVersion: {ver})")
        if has_ssl_v3:
            lines.extend(
                [
                    "",
                    "OpenSSL 3.x Notice:",
                    "Licensed under the Apache License, Version 2.0.",
                    "See https://www.openssl.org/source/apache-license-2.0.txt",
                ]
            )
        if has_ssl_v1:
            lines.extend(
                [
                    "",
                    "This product includes software developed by the OpenSSL Project for use in",
                    "the OpenSSL Toolkit (http://www.openssl.org/).",
                    "This product includes cryptographic software written by Eric Young",
                    "(eay@cryptsoft.com). This product includes software written by Tim Hudson",
                    "(tjh@cryptsoft.com).",
                ]
            )

    lines.extend(
        [
            "",
            "3. PYTHON RUNTIME & PYINSTALLER BOOTLOADER",
            "-" * 76,
            f"- Python {platform.python_version()} | PSF License Agreement",
            "  https://docs.python.org/3/license.html",
            "- PyInstaller Bootloader | GPL-2.0 with Bootloader Exception (permits MIT distribution)",
            "  https://www.pyinstaller.org/en/stable/license.html",
            "",
            "4. COLLECTED LICENSE TEXTS",
            "-" * 76,
        ]
    )

    py_license = Path(sys.base_prefix) / "LICENSE.txt"
    if py_license.is_file():
        lines.append(
            f"\n### Python {platform.python_version()} & Bundled Runtime Libraries "
            "(PSF / OpenSSL / SSLeay / libffi)"
        )
        lines.append(py_license.read_text(encoding="utf-8", errors="replace").strip())
    elif ssl_dlls:
        lines.append(
            "\n### OpenSSL License & Original SSLeay License\n"
            "Redistribution and use in source and binary forms, with or without modification,\n"
            "are permitted provided that the OpenSSL License and Original SSLeay License\n"
            "conditions are met. See https://www.openssl.org/source/license.html\n"
        )

    for name, dist, expected_license, url in found_dists:
        lines.append(f"\n### {name} {dist.version} ({expected_license}) — {url}")
        license_files = _read_dist_license_texts(dist)
        if license_files:
            for rel_str, text in license_files:
                lines.append(f"\n[{rel_str}]\n{text}")
        else:
            meta_lic = (dist.metadata.get("License") or "").strip()
            if meta_lic:
                lines.append(meta_lic)
            else:
                lines.append(f"Licensed under {expected_license}. See {url}.")

    # Ensure Pillow MIT-CMU notice is explicitly present even on minimal wheels.
    full_text = "\n".join(lines) + "\n"
    if "MIT-CMU" not in full_text:
        full_text += (
            "\n### Pillow (MIT-CMU)\n"
            "The Python Imaging Library (PIL) / Pillow is licensed under the MIT-CMU license.\n"
            "See https://pillow.readthedocs.io/en/stable/about.html#license\n"
        )

    notices_path = bundle_dir / "THIRD_PARTY_NOTICES.txt"
    notices_path.write_text(full_text, encoding="utf-8")
    return notices_path


def package_zip(folder: Path, archive: Path) -> dict:
    notices = folder / "THIRD_PARTY_NOTICES.txt"
    if not notices.is_file() or notices.stat().st_size < 200:
        raise RuntimeError("Missing or empty THIRD_PARTY_NOTICES.txt in portable bundle")

    notice_txt = notices.read_text(encoding="utf-8")
    for required_clause in (
        "MIT-CMU",
        "Redistribution and use in source and binary forms",
        "THIS SOFTWARE IS PROVIDED",
    ):
        if required_clause not in notice_txt:
            raise RuntimeError(f"THIRD_PARTY_NOTICES.txt missing required clause: {required_clause}")

    # Guarantee zero build-machine preference artifacts leak into the portable ZIP.
    leaked_prefs = [p for p in folder.rglob("preferences.json") if p.is_file()]
    if leaked_prefs:
        raise RuntimeError(f"Build-machine preferences leaked into portable bundle: {leaked_prefs}")

    internal = folder / "_internal"
    ssl_dlls = sorted(
        p
        for p in internal.rglob("*.dll")
        if p.is_file() and p.name.lower().startswith(("libssl", "libcrypto"))
    ) if internal.is_dir() else []
    if ssl_dlls:
        has_ssl_v1, has_ssl_v3 = _classify_openssl_dlls(ssl_dlls)
        if has_ssl_v1:
            for ssl_clause in ("OpenSSL License", "Original SSLeay License"):
                if ssl_clause not in notice_txt:
                    raise RuntimeError(
                        f"THIRD_PARTY_NOTICES.txt missing required OpenSSL 1.x text: {ssl_clause}"
                    )
        if has_ssl_v3:
            for ssl_clause in ("OpenSSL", "Apache License"):
                if ssl_clause not in notice_txt:
                    raise RuntimeError(
                        f"THIRD_PARTY_NOTICES.txt missing required OpenSSL 3.x text: {ssl_clause}"
                    )

    files = sorted(p for p in folder.rglob("*") if p.is_file())
    with ZipFile(archive, "w", compression=ZIP_DEFLATED, compresslevel=9) as out:
        for path in files:
            out.write(path, Path("CurveDigitizer") / path.relative_to(folder))
    with ZipFile(archive) as check:
        bad = check.testzip()
        if bad:
            raise RuntimeError(f"ZIP integrity check failed on {bad}")
        names = set(check.namelist())
        for req in ("CurveDigitizer/LICENSE", "CurveDigitizer/THIRD_PARTY_NOTICES.txt"):
            if req not in names:
                raise RuntimeError(f"ZIP missing required compliance file: {req}")
        if req_cfg := (
            "CurveDigitizer/CurveDigitizer.exe.config" if (folder / "CurveDigitizer.exe").is_file() else None
        ):
            if req_cfg not in names:
                raise RuntimeError(f"ZIP missing required .NET remote-load config: {req_cfg}")
            try:
                cfg_root = ET.fromstring(check.read(req_cfg).decode("utf-8"))
            except Exception as exc:
                raise RuntimeError(f"ZIP contains invalid XML in {req_cfg}: {exc}") from exc
            remote_el = cfg_root.find("./runtime/loadFromRemoteSources")
            if (
                cfg_root.tag != "configuration"
                or remote_el is None
                or str(remote_el.attrib.get("enabled", "")).strip().lower() != "true"
            ):
                raise RuntimeError(
                    f"ZIP {req_cfg} must enable configuration/runtime/loadFromRemoteSources"
                )
        if any(name.endswith("preferences.json") for name in names):
            raise RuntimeError("ZIP must not contain build-machine preferences.json")
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    archive.with_suffix(".zip.sha256").write_text(f"{digest}  {archive.name}\n", encoding="utf-8")
    return {
        "archive": str(archive),
        "files": len(files),
        "zip_bytes": archive.stat().st_size,
        "zip_mb": round(archive.stat().st_size / (1024 * 1024), 2),
        "unpacked_bytes": sum(p.stat().st_size for p in files),
        "unpacked_mb": round(sum(p.stat().st_size for p in files) / (1024 * 1024), 2),
        "sha256": digest,
    }


def write_dotnet_remote_load_config(bundle_dir: Path) -> Path:
    """Write CurveDigitizer.exe.config so .NET loads bundled DLLs from Mark-of-the-Web ZIPs."""
    cfg_path = bundle_dir / "CurveDigitizer.exe.config"
    cfg_path.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        "<configuration>\n"
        "  <runtime>\n"
        '    <loadFromRemoteSources enabled="true" />\n'
        "  </runtime>\n"
        "</configuration>\n",
        encoding="utf-8",
    )
    return cfg_path


def _generate_app_icon(out_path: Path) -> Path:
    """Render a crisp multi-resolution Windows .ico brand emblem via Pillow (zero external assets)."""
    from PIL import Image, ImageDraw

    size = 512
    img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Apple Graphite rounded badge with subtle teal-tinted rim
    pad = 24
    draw.rounded_rectangle(
        (pad, pad, size - pad, size - pad),
        radius=116,
        fill=(31, 36, 45, 255),
        outline=(54, 64, 80, 255),
        width=10,
    )

    # Subtle inner coordinate grid axes
    ax_l, ax_r, ax_t, ax_b = 104, 412, 108, 396
    draw.line((ax_l, ax_t, ax_l, ax_b), fill=(72, 84, 102, 210), width=10)
    draw.line((ax_l, ax_b, ax_r, ax_b), fill=(72, 84, 102, 210), width=10)

    # Smooth B-H saturation cubic Bezier curve from lower-left to upper-right
    p0, p1, p2, p3 = (112.0, 386.0), (164.0, 210.0), (242.0, 146.0), (402.0, 132.0)
    pts = []
    steps = 120
    for i in range(steps + 1):
        t = i / float(steps)
        mt = 1.0 - t
        x = (mt**3) * p0[0] + 3 * (mt**2) * t * p1[0] + 3 * mt * (t**2) * p2[0] + (t**3) * p3[0]
        y = (mt**3) * p0[1] + 3 * (mt**2) * t * p1[1] + 3 * mt * (t**2) * p2[1] + (t**3) * p3[1]
        pts.append((x, y))

    # Soft outer glow + crisp primary teal curve
    draw.line(pts, fill=(22, 184, 168, 95), width=42, joint="curve")
    draw.line(pts, fill=(38, 212, 194, 255), width=26, joint="curve")
    for ex, ey in (pts[0], pts[-1]):
        r_cap = 13
        draw.ellipse((ex - r_cap, ey - r_cap, ex + r_cap, ey + r_cap), fill=(38, 212, 194, 255))

    # Crisp green guide anchor right on the curve knee
    kx, ky = pts[42]
    r_outer, r_inner = 34, 22
    draw.ellipse((kx - r_outer, ky - r_outer, kx + r_outer, ky + r_outer), fill=(15, 23, 42, 255))
    draw.ellipse((kx - r_inner, ky - r_inner, kx + r_inner, ky + r_inner), fill=(52, 211, 153, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(
        out_path,
        format="ICO",
        sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)],
    )
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Build portable Curve Digitizer release bundle.")
    parser.add_argument("--version", default=f"v{__version__}", help="Release tag (e.g. v1.0.0)")
    parser.add_argument("--dist-dir", type=Path, default=ROOT / "dist", help="Output directory")
    parser.add_argument("--skip-runtime-check", action="store_true", help="Skip --check-runtime self-test")
    args = parser.parse_args()

    dist_dir = args.dist_dir.resolve()
    dist_dir.mkdir(parents=True, exist_ok=True)
    entry_script = ROOT / "src" / "curvedigitizer" / "__main__.py"
    web_dir = ROOT / "src" / "curvedigitizer" / "web"
    data_sep = ";" if sys.platform == "win32" else ":"

    exclude_args = []
    for mod in EXCLUDED_MODULES:
        exclude_args.extend(["--exclude-module", mod])

    with tempfile.TemporaryDirectory() as build_tmp:
        build_tmp_path = Path(build_tmp)
        icon_args = []
        if sys.platform == "win32":
            icon_path = _generate_app_icon(build_tmp_path / "CurveDigitizer.ico")
            icon_args = ["--icon", str(icon_path)]
        run(
            [
                sys.executable,
                "-m",
                "PyInstaller",
                "--noconfirm",
                "--clean",
                "--onedir",
                "--windowed",
                "--name",
                "CurveDigitizer",
                *icon_args,
                "--distpath",
                str(dist_dir),
                "--workpath",
                str(build_tmp_path / "work"),
                "--specpath",
                str(build_tmp_path / "spec"),
                "--paths",
                str(ROOT / "src"),
                "--add-data",
                f"{web_dir}{data_sep}curvedigitizer/web",
                "--collect-all",
                "pypdfium2",
                "--collect-all",
                "pypdfium2_raw",
                "--collect-all",
                "webview",
                "--collect-all",
                "clr_loader",
                "--collect-all",
                "pythonnet",
                *exclude_args,
                str(entry_script),
            ]
        )

    bundle_dir = dist_dir / "CurveDigitizer"
    pruned_bytes = prune_bundle(bundle_dir)
    print(f"Pruned {pruned_bytes / (1024 * 1024):.2f} MB of unused runtime files.")

    (bundle_dir / "portable.flag").write_text(
        "Store preferences beside the executable.\n", encoding="ascii"
    )
    if sys.platform == "win32":
        write_dotnet_remote_load_config(bundle_dir)
    for doc in ("README.md", "README_ZH.md", "LICENSE"):
        src = ROOT / doc
        if src.is_file():
            shutil.copy2(src, bundle_dir / doc)

    notices_path = generate_third_party_notices(bundle_dir, args.version)
    print(f"Generated {notices_path.name} ({notices_path.stat().st_size} bytes)")

    exe_name = "CurveDigitizer.exe" if sys.platform == "win32" else "CurveDigitizer"
    exe_path = bundle_dir / exe_name
    if not exe_path.is_file():
        raise SystemExit(f"Expected executable not found: {exe_path}")

    if not args.skip_runtime_check:
        with tempfile.TemporaryDirectory() as tmp:
            report_path = Path(tmp) / "runtime_report.json"
            check_env = dict(os.environ)
            check_env["CURVE_DIGITIZER_SETTINGS"] = str(Path(tmp) / "runtime_prefs.json")
            proc = subprocess.run(
                [str(exe_path), "--check-runtime", str(report_path)],
                cwd=ROOT,
                env=check_env,
                timeout=120,
            )
            if proc.returncode != 0:
                detail = report_path.read_text(encoding="utf-8") if report_path.is_file() else "<no report>"
                raise SystemExit(f"Runtime check exited {proc.returncode}: {detail}")
            report = json.loads(report_path.read_text(encoding="utf-8"))
            if not report.get("passed"):
                raise SystemExit(f"Runtime check failed: {report}")
            print("Runtime self-test passed:", json.dumps(report, indent=2))
        # Ensure clean-room bundle contains no generated runtime data folder.
        shutil.rmtree(bundle_dir / "data", ignore_errors=True)

    os_tag = {"win32": "Windows", "darwin": "macOS"}.get(sys.platform, "Linux")
    arch = platform.machine().lower()
    if arch in ("amd64", "x86_64"):
        arch = "x64"
    archive = dist_dir / f"CurveDigitizer-{args.version}-{os_tag}-{arch}-Portable.zip"
    summary = package_zip(bundle_dir, archive)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
