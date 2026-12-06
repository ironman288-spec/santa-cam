#!/usr/bin/env python3
"""Make a high-contrast QR code for the Santa Cam ornament window.

Print the square (including the white quiet zone) so it sits fully inside the
ornament's round window, about 1.5 inches across. Leave a little margin so the
three corner squares stay visible if the window is circular.

Usage:
  python3 generate-qr.py [URL] [output_prefix]
"""
from __future__ import annotations

import sys
from pathlib import Path

import segno

DEFAULT_URL = "https://ironman288-spec.github.io/santa-cam/"
# High error correction helps if the print is a little scratched or cropped,
# but the three corner finder squares must still be fully visible.
ERROR = "h"
# Quiet zone of 4 modules is the QR spec minimum; keep it for reliable scans.
BORDER = 4
# scale=20 gives a crisp print-ready PNG (version 3-4 URLs land around 800px).
SCALE = 20
DARK = "#A8232F"  # deep crimson, matched to the original ornament print
LIGHT = "#ffffff"


def main() -> None:
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL
    prefix = Path(sys.argv[2] if len(sys.argv) > 2 else "qr-santa-cam")
    if prefix.suffix.lower() in {".png", ".svg"}:
        prefix = prefix.with_suffix("")

    qr = segno.make(url, error=ERROR)
    png_path = prefix.with_suffix(".png")
    svg_path = prefix.with_suffix(".svg")
    qr.save(str(png_path), scale=SCALE, border=BORDER, dark=DARK, light=LIGHT)
    qr.save(str(svg_path), scale=10, border=BORDER, dark=DARK, light=LIGHT)
    print(f"URL:     {url}")
    print(f"Version: {qr.version}  ECC: {ERROR.upper()}  modules: {qr.symbol_size(border=BORDER)}")
    print(f"PNG:     {png_path.resolve()}")
    print(f"SVG:     {svg_path.resolve()}")


if __name__ == "__main__":
    main()
