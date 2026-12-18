#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
out=lab/Assets/Resources
mkdir -p "$out"
pack() { convert "$2" -resize "$3>" -strip "$out/$1.png"; }
pack garden assets/scenes/circus-garden-lawn-v2.webp 900
for name in master look blink wink cheer sad; do
  pack "$name" assets/king-rico/violet-v3/$name.webp 512
done
for i in 0 6 8 7; do
  convert assets/symbols-v7.webp -crop "512x512+$((i*512))+0" +repage -trim +repage -resize 256x256 "$out/t$i.png"
done
convert assets/symbols/treasure-chest-v2.webp -trim +repage -resize 256x256 "$out/t9.png"
pack prize assets/machine/prize-v2.webp 600
for key in spin-base-aaa-v1 spin-king-side-purple-v2 spin-king-cap-purple-v1 spin-cap-gloss-aaa-v1 bet-key-{left,right}-{base,side,cap}-v4;do
  rsvg-convert -z 2 -o "$out/$key.png" "assets/machine/$key.svg"
done
woff2_decompress assets/fonts/rammettoone-latin.woff2
for digit in {0..9} + - .; do
 convert -background none -fill white -font assets/fonts/rammettoone-latin.ttf -pointsize 72 "label:$digit" "$out/d$digit.png"
done
rm assets/fonts/rammettoone-latin.ttf
