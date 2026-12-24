"""Peças que se mexem na frente do cenário (assets/scenes/life-*.webp). O movimento mora em prototypes/circus-preview/place-life.mjs.

python3 life.py pasta-das-peças pasta-de-saída
"""
import sys
from math import cos, pi, sin, tau
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

src, out = Path(sys.argv[1]), Path(sys.argv[2])


def save(im, name, size=None):
    if size:
        im = im.resize(size, Image.LANCZOS)
    im.save(out / f'life-{name}.webp', quality=88, method=6)
    print(name, im.size, (out / f'life-{name}.webp').stat().st_size)


def camels(frames=8, w=64, h=48, s=8):
    """Camelo de perfil andando para a esquerda, em quadros lado a lado."""
    sheet = Image.new('RGBA', (w * frames, h))
    body, far, cloth, trim = (126, 66, 30, 255), (98, 50, 26, 255), (214, 44, 48, 255), (255, 196, 60, 255)
    for k in range(frames):
        big = np.zeros((h * s, w * s, 4), 'uint8')
        p = lambda x, y: (round(x * s), round(y * s))
        line = lambda pts, t, c: [cv2.line(big, p(*a), p(*b), c, round(t * s), cv2.LINE_AA) for a, b in zip(pts, pts[1:])]
        oval = lambda x, y, rx, ry, a, c: cv2.ellipse(big, p(x, y), p(rx, ry), a, 0, 360, c, -1, cv2.LINE_AA)
        t = tau * k / frames
        dip = .5 * sin(2 * t)
        for x, phase, c in ((25, pi, far), (41, .5 * pi, far), (23, 0, body), (43, 1.5 * pi, body)):
            q = t + phase                                            # passo: pé no chão vai para trás, no ar volta dobrado
            foot, lift = 5 * cos(q), max(0, -sin(q)) * 3.4
            line([(x, 27 + dip), (x + foot * .45 - lift * .5, 36), (x + foot, 45.6 - lift)], 2.5, c)
            oval(x + foot - .6, 45.6 - lift, 1.9, 1.1, 0, c)
        oval(33, 24 + dip, 13, 6.4, 0, body)
        oval(34, 17 + dip, 6.2, 6, 0, body)
        nod = .8 * sin(2 * t + .6)
        line([(22, 24 + dip), (15.5, 25 + dip), (12, 19 + dip), (11, 11 + nod)], 4.4, body)
        oval(8.4, 10.4 + nod, 4.4, 2.5, -8, body)
        line([(12, 8.6 + nod), (12.6, 6.6 + nod)], 1.3, body)
        line([(45, 22 + dip), (48, 28 + dip)], 1.4, body)
        cv2.fillPoly(big, [np.array([p(28, 17 + dip), p(31, 11.6 + dip), p(37, 11.6 + dip), p(40, 17 + dip), p(41, 25 + dip), p(27, 25 + dip)])], cloth, cv2.LINE_AA)
        line([(27.4, 25 + dip), (40.6, 25 + dip)], 1.4, trim)
        sheet.paste(Image.fromarray(big).resize((w, h), Image.LANCZOS), (w * k, 0))
    save(sheet, 'camel')


def smoke(size=120):
    """Novelo de fumaça: dois gomos do banco de nuvens com a borda desfeita."""
    im = Image.open(src / 'bank-cloud.png').convert('RGBA')
    im = im.crop(im.getbbox())
    a = np.array(im.crop((round(im.width * .5), 0, round(im.width * .5) + round(im.height * .52), round(im.height * .52))).resize((size, size), Image.LANCZOS)).astype(float)
    lum = (a[..., :3].mean(2, keepdims=True) / 255).clip(.35, 1)
    a[..., :3] = np.array([222, 170, 196]) + (np.array([255, 246, 240]) - np.array([222, 170, 196])) * (lum - .35) / .5
    y, x = np.mgrid[:size, :size]
    d = np.hypot(x - size / 2, y - size * .52) / (size / 2)
    a[..., 3] *= np.clip((1 - d) / .45, 0, 1) ** 1.2
    save(Image.fromarray(a.clip(0, 255).astype('uint8')), 'smoke')


def sheet(name, piece, count, size):
    """Quadros do Blender (peça-00.png, peça-01.png...) lado a lado."""
    out_ = Image.new('RGBA', (size[0] * count, size[1]))
    for k in range(count):
        out_.paste(Image.open(src / f'{piece}-{k:02d}.png').resize(size, Image.LANCZOS), (size[0] * k, 0))
    save(out_, name)


im = Image.open(src / 'taj-mahal-lantern.png')
save(im.crop(im.getbbox()), 'lantern', (54, 76))
camels()
smoke()
sheet('trapeze', 'circus-trapeze', 7, (152, 152))
sheet('monk', 'great-wall-monk', 19, (121, 110))
sheet('llama', 'machu-picchu-llama', 12, (128, 128))
