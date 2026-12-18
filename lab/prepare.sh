#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out=lab/Assets/Resources
mkdir -p "$out"
pack() { convert "$2" -resize "$3>" -strip "$out/$1.png"; }
pack garden assets/scenes/circus-garden-lawn-v2.webp 900
for name in master look blink wink cheer happy sad surprised; do
  pack "$name" assets/king-rico/violet-v3/$name.webp 512
done
pack sky assets/circus/sky-horizon-aaa-v1.webp 1040
pack skyline assets/circus/park-horizon-fg-v1.webp 1040
pack coin assets/symbols/sym-coin.webp 128
pack wheel assets/wheel/wheel-symbol-v1.webp 96
pack plane assets/circus/bonus-plane.webp 256
pack ufo assets/circus/sky-ufo-v1.webp 256
pack rocket assets/circus/sky-rocket-v1.webp 256
pack shrub assets/circus/cameo-shrub.webp 256
convert assets/symbols/shield-defense-rainbow-gold-v1.webp -trim +repage -resize 96x96 "$out/t5.png"
cp lab/Plate.shader "$out/Plate.shader"
cp lab/Sprite.shader "$out/Sprite.shader"
# Python tools: fontTools for the font, Pillow/NumPy/CairoSVG for lab/bake.py.
deps="fonttools brotli pillow numpy cairosvg"
python3 -m pip install --quiet $deps >/dev/null 2>&1 || python3 -m pip install --quiet --user $deps >/dev/null 2>&1 || python3 -m pip install --quiet --break-system-packages $deps
# Baloo 2 ExtraBold (800), the weight used by the web preview, as a static TTF for Unity.
python3 - "$out/Baloo.ttf" <<'PY'
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
font=instantiateVariableFont(TTFont('assets/fonts/baloo2-latin.woff2'),{'wght':800})
font.flavor=None;font.save(sys.argv[1])
PY
# Interface art (keys, reels, HUD) from the repository SVG/webp and the preview CSS.
python3 lab/bake.py "$out"
