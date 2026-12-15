#!/usr/bin/env python3
"""Make a QR code for one Santa Cam ornament.

Each ornament gets its own QR code. The code opens the Santa Cam page with an
ornament tag, for example:

  https://ironman288-spec.github.io/santa-cam/?o=ken

Every scan of that ornament then shares one rotation counter, so the A/B/C
videos take turns no matter which phone scans it.

Outputs (in --out-dir, default: the current folder):
  qr-<tag>.png              print-ready PNG
  qr-<tag>.svg              vector, sharp at any size
  qr-<tag>-print-sheet.pdf  with --sheet: letter-size sheet at six exact sizes

Usage:
  python3 generate-qr.py ken
  python3 generate-qr.py grandma --sheet
  python3 generate-qr.py aunt-sue --sheet --out-dir ~/santa-cam-qr
  python3 generate-qr.py ken --color "#A8232F" --base-url https://example.com/santa-cam/

Install first:  pip install -r requirements.txt
"""
from __future__ import annotations

import argparse
import io
import re
import sys
from pathlib import Path
from urllib.parse import quote, urlsplit, urlunsplit

import segno

DEFAULT_BASE_URL = "https://ironman288-spec.github.io/santa-cam/"
DEFAULT_COLOR = "#A8232F"  # deep crimson, matched to the original ornament print
# Same rule the page and the rotation Worker use for ornament tags.
TAG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,31}$")
COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")
# High error correction helps if the print is a little scratched or cropped,
# but the three corner finder squares must still be fully visible.
ERROR = "h"
# Quiet zone of 4 modules is the QR spec minimum; keep it for reliable scans.
BORDER = 4
# scale=20 gives a crisp print-ready PNG (these URLs land around 900px).
SCALE = 20
LIGHT = "#ffffff"

SHEET_SIZES = [0.75, 1.0, 1.25, 1.5, 2.0, 2.5]  # inches, including quiet zone
DPI = 300


def ornament_url(base_url: str, tag: str) -> str:
    parts = urlsplit(base_url)
    if parts.scheme not in ("http", "https") or not parts.netloc:
        raise ValueError(f"base URL must be a full http(s) URL, got {base_url!r}")
    query = parts.query
    # Drop any existing o= so the tag is never doubled.
    kept = [kv for kv in query.split("&") if kv and not kv.startswith("o=")]
    kept.append("o=" + quote(tag, safe=""))
    return urlunsplit((parts.scheme, parts.netloc, parts.path or "/", "&".join(kept), ""))


def make_sheet(qr: "segno.QRCode", color: str, tag: str, url: str, path: Path) -> None:
    from PIL import Image, ImageDraw, ImageFont

    page_w, page_h = int(8.5 * DPI), int(11 * DPI)
    page = Image.new("RGB", (page_w, page_h), "white")
    draw = ImageDraw.Draw(page)

    def font(size: int, bold: bool = False):
        names = ["DejaVuSans-Bold.ttf", "DejaVuSans.ttf"] if bold else ["DejaVuSans.ttf"]
        for name in names:
            for candidate in (name, f"/usr/share/fonts/truetype/dejavu/{name}"):
                try:
                    return ImageFont.truetype(candidate, size)
                except OSError:
                    pass
        return ImageFont.load_default()

    title_font = font(40, bold=True)
    label_font = font(38)
    small_font = font(30)

    def centered(text: str, y: int, f, fill) -> None:
        w = draw.textlength(text, font=f)
        draw.text(((page_w - w) / 2, y), text, font=f, fill=fill)

    centered("Print at 100% / Actual size (turn OFF 'Fit to page'). Cut out the size that fits.",
             int(0.32 * DPI), title_font, "#111111")

    buf = io.BytesIO()
    qr.save(buf, kind="png", scale=40, border=BORDER, dark=color, light=LIGHT)
    buf.seek(0)
    code = Image.open(buf).convert("RGB")

    frame = "#c8c8c8"
    margin = int(0.7 * DPI)
    gap = int(0.55 * DPI)
    label_h = int(0.28 * DPI)

    def draw_code(size_in: float, x: int, y: int) -> None:
        px = int(round(size_in * DPI))
        # Nearest-neighbour keeps the module edges crisp.
        img = code.resize((px, px), Image.NEAREST)
        page.paste(img, (x, y))
        draw.rectangle([x - 1, y - 1, x + px, y + px], outline=frame, width=2)
        label = f'{size_in:g}" wide'
        w = draw.textlength(label, font=label_font)
        draw.text((x + (px - w) / 2, y + px + int(0.06 * DPI)), label, font=label_font, fill="#222222")

    # Row 1: 0.75", 1", 1.25", 1.5" -- spread across the page.
    row1 = SHEET_SIZES[:4]
    y = int(0.75 * DPI)
    widths = [int(round(s * DPI)) for s in row1]
    spacing = (page_w - 2 * margin - sum(widths)) / (len(row1) - 1)
    x = float(margin)
    for s, w in zip(row1, widths):
        draw_code(s, int(round(x)), y)
        x += w + spacing

    # Row 2: 2", 2.5"
    row2 = SHEET_SIZES[4:]
    y2 = y + max(widths) + label_h + int(0.45 * DPI)
    widths2 = [int(round(s * DPI)) for s in row2]
    spacing2 = (page_w - 2 * margin - sum(widths2)) / (len(row2) + 1)
    x = margin + spacing2
    for s, w in zip(row2, widths2):
        draw_code(s, int(round(x)), y2)
        x += w + spacing2

    footer_y = y2 + max(widths2) + label_h + int(0.5 * DPI)
    centered(f'Ornament "{tag}"', footer_y, label_font, "#222222")
    centered(url, footer_y + int(0.22 * DPI), small_font, "#555555")

    page.save(str(path), "PDF", resolution=DPI, title=f"Santa Cam QR sheet - {tag}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(
        description="Make a crimson QR code (PNG + SVG, optional print sheet) for one Santa Cam ornament.")
    ap.add_argument("tag", help="ornament tag: lowercase letters, digits and dashes, e.g. ken, grandma, aunt-sue")
    ap.add_argument("--base-url", default=DEFAULT_BASE_URL, help=f"page URL (default: {DEFAULT_BASE_URL})")
    ap.add_argument("--color", default=DEFAULT_COLOR, help=f"QR color as #RRGGBB (default: {DEFAULT_COLOR})")
    ap.add_argument("--out-dir", default=".", help="folder for the output files (default: current folder)")
    ap.add_argument("--sheet", action="store_true", help="also make a letter-size print sheet at six exact sizes")
    args = ap.parse_args(argv)

    tag = args.tag.strip().lower()
    if not TAG_RE.match(tag):
        ap.error("tag must be 1-32 characters: lowercase letters, digits and dashes, starting with a letter or digit")
    if not COLOR_RE.match(args.color):
        ap.error("--color must look like #A8232F")
    try:
        url = ornament_url(args.base_url, tag)
    except ValueError as err:
        ap.error(str(err))

    out = Path(args.out_dir).expanduser()
    out.mkdir(parents=True, exist_ok=True)
    qr = segno.make(url, error=ERROR)
    png_path = out / f"qr-{tag}.png"
    svg_path = out / f"qr-{tag}.svg"
    qr.save(str(png_path), scale=SCALE, border=BORDER, dark=args.color, light=LIGHT)
    qr.save(str(svg_path), scale=10, border=BORDER, dark=args.color, light=LIGHT)

    print(f"Tag:     {tag}")
    print(f"URL:     {url}")
    print(f"Version: {qr.version}  ECC: {ERROR.upper()}  modules: {qr.symbol_size(border=BORDER)}")
    print(f"PNG:     {png_path.resolve()}")
    print(f"SVG:     {svg_path.resolve()}")
    if args.sheet:
        sheet_path = out / f"qr-{tag}-print-sheet.pdf"
        make_sheet(qr, args.color, tag, url, sheet_path)
        print(f"Sheet:   {sheet_path.resolve()}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
