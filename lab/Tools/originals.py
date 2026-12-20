"""Copies repository art into lab/Assets/Originals unchanged, at the same relative path.

Unity cannot import .webp, so a .webp becomes a .png of exactly the same pixels: same size, nothing
cropped, resized, masked or painted. Every other file (.svg, .png) is copied byte for byte. Whatever the
page does to these files (masks, blur, gradients, text) Unity does at run time. Each conversion is
checked pixel by pixel against the source.

Run from the repository root: python3 lab/Tools/originals.py  (needs Pillow and NumPy)."""
import os
import shutil
import sys

import numpy as np
from PIL import Image

OUT = 'lab/Assets/Originals'
FILES = [
    # Big win flight (ui/park/bigwin-flight.css): the plane, its masks, the sky, the clouds, the lawn, the stars.
    'assets/circus/bonus-plane.webp',
    'assets/circus/flight-scenery-atlas.webp',
    'assets/circus/flight-cloud-bank.webp',
    'assets/scenes/circus-garden-lawn-v2.webp',
    'ui/park/flight-stars.svg',
    'ui/park/plane-body-mask.svg',
    'ui/park/plane-propeller-mask.svg',
]


def main():
    for src in FILES:
        base, ext = os.path.splitext(src)
        dst = os.path.join(OUT, base + ('.png' if ext == '.webp' else ext))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        if ext != '.webp':
            shutil.copyfile(src, dst)
            continue
        im = Image.open(src)
        im.load()
        im.save(dst, optimize=True)
        same = np.array_equal(np.asarray(Image.open(src)), np.asarray(Image.open(dst)))
        if not same:
            sys.exit(f'{dst}: pixels differ from {src}')
        print(f'{src} -> {dst} {im.size[0]}x{im.size[1]} {im.mode}')


if __name__ == '__main__':
    main()
