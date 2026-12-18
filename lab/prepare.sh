#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out=lab/Assets/Resources
mkdir -p "$out"
cp lab/Enamel.shader "$out/Enamel.shader"
pack() { convert "$2" -resize "$3>" -strip "$out/$1.png"; }
pack garden assets/scenes/circus-garden-lawn-v2.webp 900
for name in master look blink wink cheer happy sad surprised; do
  pack "$name" assets/king-rico/violet-v3/$name.webp 512
done
for i in 0 6 8 7 11; do
  convert assets/symbols-v7.webp -crop "512x512+$((i*512))+0" +repage -trim +repage -resize 256x256 "$out/t$i.png"
done
convert assets/symbols/treasure-chest-v2.webp -trim +repage -resize 256x256 "$out/t9.png"
pack prize assets/machine/prize-v2.webp 600
# Baloo 2 ExtraBold (800), the weight used by the web preview, as a static TTF for Unity.
python3 -m pip install --quiet fonttools brotli >/dev/null 2>&1 || python3 -m pip install --quiet --user fonttools brotli
python3 - "$out/Baloo.ttf" <<'PY'
import sys
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
font=instantiateVariableFont(TTFont('assets/fonts/baloo2-latin.woff2'),{'wght':800})
font.flavor=None;font.save(sys.argv[1])
PY
cp lab/Plate.shader "$out/Plate.shader"
pack sky assets/circus/sky-horizon-aaa-v1.webp 1040
pack skyline assets/circus/park-horizon-fg-v1.webp 1040
pack coin assets/symbols/sym-coin.webp 128
pack wheel assets/wheel/wheel-symbol-v1.webp 96
for pair in t5:symbols/shield-defense-rainbow-gold-v1 t12:tony/head t13:tucker/head t14:ray/head-v1; do
  convert "assets/${pair#*:}.webp" -trim +repage -resize 256x256 "$out/${pair%:*}.png"
done
