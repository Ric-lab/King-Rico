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
woff2_decompress assets/fonts/rammettoone-latin.woff2
for digit in {0..9} + - . , slash; do
 glyph=$digit; if [[ $digit == . ]];then digit=dot;fi; if [[ $digit == , ]];then digit=comma;fi; if [[ $digit == slash ]];then glyph=/;fi
 convert -background none -fill white -font assets/fonts/rammettoone-latin.ttf -pointsize 72 "label:$glyph" "$out/d$digit.png"
done
rm assets/fonts/rammettoone-latin.ttf
for pair in t5:symbols/shield-defense-rainbow-gold-v1 t12:tony/head t13:tucker/head t14:ray/head-v1; do
  convert "assets/${pair#*:}.webp" -trim +repage -resize 256x256 "$out/${pair%:*}.png"
done
