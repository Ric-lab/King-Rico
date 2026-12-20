#!/usr/bin/env bash
# Art tool, not part of the build: redraws lab/Assets/Art and the font from the repository art
# (assets/) and the web preview CSS. Run it only when source art changes, then run
# RicoBuilder.All (updates Data/RicoArt.asset), the Unity probe, and commit with the .meta files.
# Needs ImageMagick, librsvg, woff2, libcairo2 and Python 3.
set -euo pipefail
cd "$(dirname "$0")/../.."
out=lab/Assets/Art
mkdir -p "$out"
pack() { convert "$2" -resize "$3>" -strip "$out/$1.png"; }
pack garden assets/scenes/circus-garden-lawn-v2.webp 900
for name in master look blink wink cheer happy sad surprised cheerRise cheerFall land pilotSide; do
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
# Villain portraits (villain-dice.js zoom and the felt emblem).
pack tony_head assets/tony/head.webp 768
pack tucker_head assets/tucker/head.webp 768
pack ray_head assets/ray/head-v1.webp 768
convert assets/symbols/shield-defense-rainbow-gold-v1.webp -trim +repage -resize 96x96 "$out/t5.png"
# Python tools: fontTools for the font, Pillow/NumPy/CairoSVG for lab/Tools/bake.py.
deps="fonttools brotli pillow numpy cairosvg"
python3 -m pip install --quiet $deps >/dev/null 2>&1 || python3 -m pip install --quiet --user $deps >/dev/null 2>&1 || python3 -m pip install --quiet --break-system-packages $deps
# Baloo 2 ExtraBold (800), the weight used by the web preview, as a static TTF for Unity.
python3 - lab/Assets/Fonts/Baloo.ttf <<'PY'
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
font=instantiateVariableFont(TTFont('assets/fonts/baloo2-latin.woff2'),{'wght':800})
font.flavor=None;font.save(sys.argv[1])
# Baloo 2 Regular (400) for the menu paragraphs (font-weight 400 on the web).
font=instantiateVariableFont(TTFont('assets/fonts/baloo2-latin.woff2'),{'wght':400})
font.flavor=None;font.save(sys.argv[1].replace('Baloo.ttf','BalooRegular.ttf'))
PY
# Menu icons the web takes from the system font: DejaVu Sans Bold (fonts-dejavu), cut to five glyphs.
pyftsubset /usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf --text="♪♫≈◇✕" --name-IDs='*' --output-file=lab/Assets/Fonts/DejaVuSans-Bold.ttf
# Interface art (keys, reels, HUD) from the repository SVG/webp and the preview CSS.
python3 lab/Tools/bake.py "$out"
# The repository art Unity shows unchanged (only .webp becomes .png, same pixels): lab/Assets/Originals.
python3 lab/Tools/originals.py
# Villain dice: die faces, felt and the wooden contact sounds.
python3 lab/Tools/bake_dice.py lab/Assets
