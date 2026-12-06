#!/usr/bin/env python3
"""
Rasterize Fusion-style SVGs into 16/24/32/48/64px light & dark PNGs
and pack them into a KiCad 10 images.tar.gz archive.
"""
import argparse
import io
import os
import sys
import tarfile
from pathlib import Path

from PyQt5.QtCore import Qt, QByteArray, QRectF
from PyQt5.QtGui import QGuiApplication, QImage, QPainter, QColor, QFont
from PyQt5.QtSvg import QSvgRenderer

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
import generate_svgs  # noqa: E402

SVG_DIR = ROOT / "svg" / "sch"
DIST_DIR = ROOT / "dist"
SIZES = [16, 24, 32, 48, 64]

KICAD_RES_DIR = Path(r"C:\Users\miken\AppData\Local\Programs\KiCad\10.0\share\kicad\resources")
BASE_ARCHIVE_CANDIDATES = [
    KICAD_RES_DIR / "images.tar.gz.before-talon",
    KICAD_RES_DIR / "images.tar.gz.before-fusion",
    KICAD_RES_DIR / "images.tar.gz",
]


def render_svg_to_png_bytes(svg_bytes: bytes, size: int) -> bytes:
    renderer = QSvgRenderer(QByteArray(svg_bytes))
    if not renderer.isValid():
        raise ValueError("Invalid SVG content")
    img = QImage(size, size, QImage.Format_ARGB32)
    img.fill(Qt.transparent)
    painter = QPainter(img)
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.setRenderHint(QPainter.SmoothPixmapTransform, True)
    renderer.render(painter, QRectF(0, 0, size, size))
    painter.end()

    from PyQt5.QtCore import QBuffer, QIODevice
    buf = QBuffer()
    buf.open(QIODevice.WriteOnly)
    img.save(buf, "PNG")
    return bytes(buf.data())


def build_preview_sheet(dark_svgs: dict, out_path: Path):
    """Create a dark-background contact sheet of all generated icons."""
    cols = 10
    names = sorted(dark_svgs.keys())
    rows = (len(names) + cols - 1) // cols
    cell_w, cell_h = 110, 96
    img = QImage(cols * cell_w + 20, rows * cell_h + 20, QImage.Format_ARGB32)
    img.fill(QColor("#2F3640"))  # Fusion dark toolbar color
    painter = QPainter(img)
    painter.setRenderHint(QPainter.Antialiasing, True)
    painter.setFont(QFont("Segoe UI", 8))

    for idx, name in enumerate(names):
        r, c = divmod(idx, cols)
        x = 10 + c * cell_w
        y = 10 + r * cell_h
        renderer = QSvgRenderer(QByteArray(dark_svgs[name]))
        renderer.render(painter, QRectF(x + (cell_w - 48) / 2, y + 8, 48, 48))
        painter.setPen(QColor("#CBD5E1"))
        label = name if len(name) <= 14 else name[:13] + "…"
        painter.drawText(QRectF(x + 2, y + 62, cell_w - 4, 28), Qt.AlignHCenter | Qt.AlignTop, label)

    painter.end()
    img.save(str(out_path), "PNG")
    print(f"Saved preview sheet: {out_path}")


def main():
    parser = argparse.ArgumentParser(description="Build Fusion-style KiCad images.tar.gz")
    parser.add_argument("--base-archive", type=Path, default=None, help="Path to base images.tar.gz")
    parser.add_argument("--output", type=Path, default=None, help="Output images.tar.gz path")
    parser.add_argument("--no-preview", action="store_true", help="Skip generating icon_preview.png")
    args = parser.parse_args()

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    app = QGuiApplication(sys.argv[:1])

    generate_svgs.generate_all()
    DIST_DIR.mkdir(parents=True, exist_ok=True)

    base_archive = args.base_archive or next((p for p in BASE_ARCHIVE_CANDIDATES if p.exists()), None)
    if not base_archive or not base_archive.exists():
        raise FileNotFoundError(f"Could not locate base images.tar.gz (checked {base_archive})")
    print(f"Using base archive: {base_archive}")

    # Pre-render all canonical SVGs
    replacements = {}
    dark_svgs = {}
    for canonical, aliases in generate_svgs.ICON_ALIASES.items():
        dark_svg = (SVG_DIR / "dark" / f"{canonical}.svg").read_bytes()
        light_svg = (SVG_DIR / "light" / f"{canonical}.svg").read_bytes()
        dark_svgs[canonical] = dark_svg
        for size in SIZES:
            dark_png = render_svg_to_png_bytes(dark_svg, size)
            light_png = render_svg_to_png_bytes(light_svg, size)
            for alias in aliases:
                replacements[f"./{alias}_{size}.png"] = light_png
                replacements[f"./{alias}_dark_{size}.png"] = dark_png

    if not args.no_preview:
        build_preview_sheet(dark_svgs, DIST_DIR / "icon_preview.png")

    out_archive = args.output or (DIST_DIR / "images.tar.gz")
    out_archive.parent.mkdir(parents=True, exist_ok=True)
    replaced_count = 0
    seen = set()

    with tarfile.open(base_archive, "r:gz") as src, tarfile.open(out_archive, "w:gz") as dst:
        for member in src.getmembers():
            norm_name = member.name if member.name.startswith("./") else "./" + member.name
            if member.isfile() and norm_name in replacements:
                data = replacements[norm_name]
                info = tarfile.TarInfo(name=member.name)
                info.size = len(data)
                info.mode = member.mode
                info.mtime = member.mtime
                dst.addfile(info, io.BytesIO(data))
                seen.add(norm_name)
                replaced_count += 1
            else:
                if member.isfile():
                    f = src.extractfile(member)
                    dst.addfile(member, f)
                else:
                    dst.addfile(member)

        # Add any new icon names that were not in the base archive
        added_count = 0
        for name, data in replacements.items():
            if name not in seen:
                info = tarfile.TarInfo(name=name)
                info.size = len(data)
                info.mode = 0o644
                dst.addfile(info, io.BytesIO(data))
                added_count += 1

    print(f"Built {out_archive}: replaced {replaced_count} PNGs, added {added_count} PNGs")
    app.quit()


if __name__ == "__main__":
    main()
