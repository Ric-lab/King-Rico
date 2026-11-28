"""Read-only sampling of the canonical PNG; writes palette.json, never edits art.

Run from any cwd: python docs/personagens/king-rico/sample-palette.py
Requires Pillow. Coordinates and sampling method are versioned below.
"""
import hashlib
import json
import statistics
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SOURCE = ROOT / 'assets/king-rico/model-sheet/approved-front-v1.png'
SAMPLES = {
    'skin_mid_belly': (0.39, 0.67),
    'skin_light_forehead': (0.52, 0.215),
    'skin_shadow_lower_belly': (0.47, 0.78),
    'belly_clover': (0.50, 0.58),
}

def sample():
    im = Image.open(SOURCE).convert('RGBA')
    colors = {}
    for name, (nx, ny) in SAMPLES.items():
        x, y = round(nx * im.width), round(ny * im.height)
        pixels = [im.getpixel((px, py)) for py in range(y-5, y+6) for px in range(x-5, x+6)]
        assert all(p[3] >= 245 for p in pixels), name
        rgb = [int(statistics.median(p[c] for p in pixels)) for c in range(3)]
        colors[name] = {
            'normalizedCenter': [nx, ny], 'pixelCenter': [x, y],
            'rgb': rgb, 'hex': '#' + ''.join(f'{v:02X}' for v in rgb)
        }
    return {
        'source': str(SOURCE.relative_to(ROOT)),
        'sha256': hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        'size': list(im.size), 'colorSpace': 'sRGB',
        'method': 'Median per channel in near-opaque (alpha >=245) 11x11 patch; center=round(normalized*size)',
        'colorReference': 'assets/king-rico/model-sheet/approved-color-comparison.png',
        'referenceSide': 'RIGHT — TOQUE MAIS QUENTE; previously chosen by owner',
        'materialNote': 'Samples are rendered colors, not recovered albedo. Match a render under fixed lighting before approving a 3D material.',
        'colors': colors
    }

if __name__ == '__main__':
    target = HERE / 'palette.json'
    target.write_text(json.dumps(sample(), ensure_ascii=False, indent=2) + '\n')
    print(target)
