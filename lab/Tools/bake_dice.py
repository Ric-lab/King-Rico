# Villain dice art for Unity, redrawn from the web code (part of Tools/bake-art.sh):
#  - Assets/Dice/{tony,tucker,ray}{0..5}.png: the die faces of games/villain-dice/scene.js (512 canvas,
#    red #c91e2e, the "0" ring and the pips as the villain's mark of marks.js), saved at 256 px;
#  - Assets/Dice/felt.png and felt_bump.png: the felt fibres (assets/materials/felt-fibers-v2.webp),
#    color map and height map (Unity turns the second into the normal map: bumpScale .055);
#  - Assets/Audio/dice0..8.wav: the nine 150 ms cuts of assets/sfx/dice-wood.wav (CC0, Wuzzy).
# The portraits (Art/*_head.png) are packed by bake-art.sh.
import io, math, os, sys, wave
import cairosvg
from PIL import Image, ImageFilter

root = sys.argv[1] if len(sys.argv) > 1 else 'lab/Assets'
dice = os.path.join(root, 'Dice'); audio = os.path.join(root, 'Audio')
os.makedirs(dice, exist_ok=True); os.makedirs(audio, exist_ok=True)

# marks.js paths in a 80 x 80 box around (0, 0), canvas y down.
TONY_PAD = 'M-21 11 C-18 -9 -5 -8 0 -14 C7 -8 18 -9 24 12 C31 32 9 29 1 24 C-9 28 -30 31 -21 11 Z'
TONY_TOES = [(-28, -11, -.45), (-11, -29, -.18), (11, -29, .18), (29, -10, .45)]
RAY = 'M0 -37 C12 -28 26 -24 34 -26 L31 2 C28 22 11 33 0 41 C-11 33 -28 22 -31 2 L-34 -26 C-26 -24 -12 -28 0 -37 Z'
CREAM = '#fff2df'


def mark(kind, cx, cy, size):
    """SVG of one mark: (shadowed fill, plain overlay)."""
    k = size / 40
    g = f'<g transform="translate({cx} {cy}) scale({k})">'
    if kind == 'ray':
        return g + f'<path d="{RAY}" fill="{CREAM}"/></g>', ''
    if kind == 'tucker':
        spokes = ''.join(f'<line x1="0" y1="0" x2="{math.cos(i*math.pi/4)*33:.3f}" y2="{math.sin(i*math.pi/4)*33:.3f}"/>' for i in range(8))
        over = g + f'<g stroke="#b81e2c" stroke-width="4">{spokes}</g><circle r="10" fill="{CREAM}"/></g>'
        return g + f'<circle r="38" fill="{CREAM}"/></g>', over
    toes = ''.join(f'<ellipse cx="{x}" cy="{y}" rx="10" ry="14" transform="rotate({a*180/math.pi:.3f} {x} {y})" fill="{CREAM}"/>' for x, y, a in TONY_TOES)
    return g + f'<path d="{TONY_PAD}" fill="{CREAM}"/>{toes}</g>', ''


def png(svg, w=512, h=512):
    data = cairosvg.svg2png(bytestring=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{svg}</svg>'.encode())
    return Image.open(io.BytesIO(data)).convert('RGBA')


DOTS = [[], [(0, 0)], [(-1, -1), (1, 1)], [(-1, -1), (0, 0), (1, 1)], [(-1, -1), (1, -1), (-1, 1), (1, 1)], [(-1, -1), (1, -1), (0, 0), (-1, 1), (1, 1)]]
for kind in ('tony', 'tucker', 'ray'):
    for n in range(6):
        face = Image.new('RGBA', (512, 512), '#c91e2e')
        if n == 0:
            face.alpha_composite(png('<ellipse cx="256" cy="256" rx="65" ry="85" fill="none" stroke="#fff7e8" stroke-width="22"/>'))
        shaded, plain = '', ''
        for x, y in DOTS[n]:
            a, b = mark(kind, 256 + x * 111, 256 + y * 111, 39); shaded += a; plain += b
        if shaded:
            fill = png(shaded)
            # Canvas shadow: #62101a, blur 2 (sigma 1), offset (0, 2) in canvas pixels, under the fill.
            alpha = fill.getchannel('A').filter(ImageFilter.GaussianBlur(1))
            shadow = Image.new('RGBA', (512, 512), '#62101a')
            shadow.putalpha(alpha.transform(alpha.size, Image.AFFINE, (1, 0, 0, 0, 1, -2)))
            face.alpha_composite(shadow); face.alpha_composite(fill)
        if plain:
            face.alpha_composite(png(plain))
        face.convert('RGB').resize((256, 256), Image.LANCZOS).save(os.path.join(dice, f'{kind}{n}.png'))

felt = Image.open('assets/materials/felt-fibers-v2.webp').convert('RGB').resize((512, 512), Image.LANCZOS)
felt.save(os.path.join(dice, 'felt.png'))
felt.convert('L').save(os.path.join(dice, 'felt_bump.png'))

with wave.open('assets/sfx/dice-wood.wav') as w:
    rate, width, channels = w.getframerate(), w.getsampwidth(), w.getnchannels()
    frames = w.readframes(w.getnframes())
cut = int(rate * .15) * width * channels
for i in range(9):
    with wave.open(os.path.join(audio, f'dice{i}.wav'), 'wb') as o:
        o.setnchannels(channels); o.setsampwidth(width); o.setframerate(rate)
        o.writeframes(frames[i * cut:(i + 1) * cut])
print('dice art', dice, audio)
