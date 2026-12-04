#!/usr/bin/env bash
# Rasterize the SVG icon sources into the white PNGs the watch face tints at runtime.
set -euo pipefail
cd "$(dirname "$0")/.."
for f in icons/*.svg; do
  rsvg-convert -w 48 -h 48 "$f" -o "res/drawable-nodpi/ic_$(basename "$f" .svg).png"
done
