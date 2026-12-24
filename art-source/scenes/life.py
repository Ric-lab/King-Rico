"""Peças que se mexem na frente do cenário (assets/scenes/life-*.webp). O movimento mora em prototypes/circus-preview/place-life.mjs.

python3 life.py pasta-das-peças pasta-de-saída [peça ...]
"""
import sys
from math import cos, pi, sin, tau
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

src, out = Path(sys.argv[1]), Path(sys.argv[2])


def save(im, name, size=None, quality=86):
    if size:
        im = im.resize(size, Image.LANCZOS)
    im.save(out / f'life-{name}.webp', quality=quality, method=6)
    print(name, im.size, (out / f'life-{name}.webp').stat().st_size)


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


def sheet(name, piece, count, size, crop=None):
    """Quadros do Blender (peça-00.png, peça-01.png...) lado a lado; crop tira a sobra em volta."""
    out_ = Image.new('RGBA', (size[0] * count, size[1]))
    for k in range(count):
        out_.paste(Image.open(src / f'{piece}-{k:02d}.png').crop(crop).resize(size, Image.LANCZOS), (size[0] * k, 0))
    save(out_, name)


def lights(*places):
    """Recorta cada janela acesa (cena acesa menos cena apagada) e grava a folha de luzes e a tabela que o jogo lê."""
    from scipy import ndimage as nd
    rows = []
    for place in places:
        on, off = (np.array(Image.open(src / f'{place}-{k}.png').convert('RGB')).astype(float) / 255 for k in ('acesa', 'apagada'))
        diff = np.abs(on - off).max(2)
        core = nd.binary_opening(diff > .5)
        if place == 'fuji':                                          # lanternas de papel acendem mais suave que janela
            core[200:380, :200] = diff[200:380, :200] > .28
            core[200:380, 720:] = diff[200:380, 720:] > .28
        if place in ('moscow', 'paris'):                                        # janela alta tem caixilho: junta os vidros
            for part in (np.s_[:, :60], np.s_[:, 803:]):
                core[part] = nd.binary_closing(np.pad(diff[part] > .26, 8), iterations=5)[8:-8, 8:-8]
        label, count = nd.label(core)
        area = nd.sum(core, label, range(1, count + 1))
        for k in np.flatnonzero(area < 26) + 1:
            label[label == k] = 0
        far, (iy, ix) = nd.distance_transform_edt(label == 0, return_indices=True)
        owner = label[iy, ix]
        pieces = []
        for k in np.flatnonzero(area >= 26) + 1:
            ys, xs = np.nonzero(label == k)
            reach = min(48, max(6, .9 * min(np.ptp(ys), np.ptp(xs))))    # até onde vai o clarão dessa luz
            fall = np.clip((reach - far) / (reach * .8), 0, 1) * (owner == k)
            a = np.clip(diff / .4, 0, 1) * fall
            ys, xs = np.nonzero(a > .02)
            box = (slice(ys.min(), ys.max() + 1), slice(xs.min(), xs.max() + 1))
            al = a[box][..., None]
            color = np.clip((on[box] - off[box] * (1 - al)) / np.maximum(al, 1e-3), 0, 1)
            pieces.append((int(xs.min()), int(ys.min()), np.dstack([color, al])))
        pieces.sort(key=lambda q: -q[2].shape[0])
        wide, x, y, tall, spots, seen = 256, 0, 0, 0, [], []
        for px, py, a in pieces:
            h, w = a.shape[:2]
            twin = None                                              # janela igual na mesma coluna usa o mesmo recorte
            for q in seen:
                if abs(q[4] - px) < 2 and abs(q[2] - w) < 3 and abs(q[3] - h) < 3:
                    u, v = min(h, q[3]), min(w, q[2])
                    if np.abs(q[5][:u, :v] - a[:u, :v]).mean() < .06:
                        twin = q
            if twin:
                spots.append((*twin[:4], px, py))
                continue
            seen.append((x if x + w <= wide else 0, y if x + w <= wide else y + tall + 1, w, h, px, a))
            if x + w > wide:
                x, y, tall = 0, y + tall + 1, 0
            spots.append((x, y, w, h, px, py))
            x, tall = x + w + 1, max(tall, h)
        sheet_ = np.zeros((y + tall, wide, 4))
        for sx, sy, w, h, _, a in seen:
            sheet_[sy:sy + h, sx:sx + w] = a
        save(Image.fromarray((sheet_ * 255 + .5).astype('uint8')), f'lights-{place}')
        print(place, len(spots), 'luzes', len(seen), 'recortes')
        rows.append(f" '{place}':{{size:[{wide},{y + tall}],list:{str([list(q) for q in spots]).replace(' ', '')}}}")
    (Path(__file__).parents[2] / 'prototypes/circus-preview/place-lights.mjs').write_text(
        '// Gerado por art-source/scenes/life.py: cada luz é [x e y na folha, largura, altura, x e y no quadro].\nexport const LIGHTS={\n' + ',\n'.join(rows) + '};\n')


def carousel():
    """Cavalos em 48 rumos, as peças que passam na frente deles e as lâmpadas em três levas."""
    import json
    w, h = 72, 90
    sheet_ = Image.new('RGBA', (w * 48, h))
    for k in range(48):
        im = Image.open(src / f'circus-horse-{k:02d}.png').crop((0, 22, 176, 242)).resize((w, h), Image.LANCZOS)
        a = np.array(im).astype(float)
        back = max(0, -cos(tau * k / 48))                            # do outro lado do carrossel, na sombra
        a[..., :3] = a[..., :3] * (1 - .3 * back) + np.array([150, 60, 130]) * .3 * back
        sheet_.paste(Image.fromarray(a.astype('uint8')), (w * k, 0))
    save(sheet_, 'horse', quality=80)
    scene_ = np.array(Image.open(src / 'circus.webp').convert('RGB'))
    alpha = np.array(Image.open(src / 'circus-monument.png'))[..., 3]
    cover = np.zeros((96, 240, 4), 'uint8')
    for (x0, y0, x1, y1), (u, v) in (((484, 108, 724, 123), (0, 0)), ((570, 110, 638, 186), (0, 18))):     # sanefa e miolo
        cover[v:v + y1 - y0, u:u + x1 - x0] = np.dstack([scene_[y0:y1, x0:x1], alpha[y0:y1, x0:x1]])
    save(Image.fromarray(cover), 'carousel', quality=92)
    x0, y0, w, h = 480, 36, 248, 178
    glow = np.zeros((h, w * 3, 4))
    y, x = np.mgrid[:h, :w]
    for bx, by, phase, q in json.loads((src / 'circus-bulbs.json').read_text()):
        d = np.hypot(x + .5 + x0 - bx, y + .5 + y0 - by)
        halo, core = np.exp(-(d / (q * 2.1)) ** 2) * .75, np.clip(q + 1 - d, 0, 1)
        a = np.maximum(halo, core)
        color = np.array([255, 190, 60]) + (np.array([255, 253, 228]) - np.array([255, 190, 60])) * core[..., None]
        spot = glow[:, w * phase:w * (phase + 1)]
        more = a > spot[..., 3]
        spot[..., :3][more] = color[more]
        spot[..., 3] = np.maximum(spot[..., 3], a)
    glow[..., 3] *= 255
    save(Image.fromarray(glow.astype('uint8')), 'bulbs')


def flame(frames=12, w=56, h=88, s=4):
    """Labareda de archote em três camadas, com a ponta que dança e uma fagulha; fecha o ciclo sem emenda."""
    sheet_ = Image.new('RGBA', (w * frames, h))
    y, x = np.mgrid[:h * s, :w * s].astype(float) / s
    for k in range(frames):
        t = tau * k / frames
        img = np.zeros((h * s, w * s, 4))
        up = np.clip((h - 8 - y) / (h - 16), -.2, 1.2)               # 0 no pé, 1 na ponta
        for size, tall, color, soft in ((1., 1., (255, 96, 20), 1.6), (.74, .8, (255, 168, 28), 1.4), (.5, .56, (255, 226, 96), 1.4), (.28, .34, (255, 252, 222), 1.8)):
            reach = tall * (.9 + .08 * sin(t + size * 5) + .05 * sin(2 * t + size))
            q = np.clip(up / reach, 0, 1)
            sway = (5.2 * np.sin(t - q * 3.4 + size) + 2.2 * np.sin(2 * t - q * 6)) * q ** 1.3
            wide = 17.5 * size * (np.sin(np.pi * np.clip(q * .86 + .14, 0, 1)) ** .8) * (1 - q ** 3) * (1 + .1 * np.sin(q * 9 - 2 * t))
            a = np.clip((wide - np.abs(x - w / 2 - sway)) / soft + .5, 0, 1) * (up > -.04) * (up < reach)
            img[..., :3] = img[..., :3] * (1 - a[..., None]) + np.array(color) * a[..., None]
            img[..., 3] = np.maximum(img[..., 3], a)
        q = (k / frames) % 1                                         # fagulha que se solta
        d = np.hypot(x - w / 2 - 9 * sin(q * 5 + 1), y - (34 - 32 * q))
        a = np.clip((2.3 * (1 - q) - d) + .5, 0, 1) * (q > .12)
        img[..., :3] = img[..., :3] * (1 - a[..., None]) + np.array([255, 190, 70]) * a[..., None]
        img[..., 3] = np.maximum(img[..., 3], a) * 255
        sheet_.paste(Image.fromarray(img.astype('uint8')).resize((w, h), Image.LANCZOS), (w * k, 0))
    save(sheet_, 'flame')


def hazed(piece, name, size, haze, k, crop=None, count=None, quality=88):
    """Peça ao longe: clareia para a cor do ar do lugar. Com count, junta os quadros numa folha."""
    files = [src / f'{piece}-{q:02d}.png' for q in range(count)] if count else [src / f'{piece}.png']
    out_ = Image.new('RGBA', (size[0] * len(files), size[1]))
    for q, file in enumerate(files):
        a = np.array(Image.open(file).convert('RGBA').crop(crop).resize(size, Image.LANCZOS)).astype(float)
        a[..., :3] = a[..., :3] * (1 - k) + np.array(haze) * k
        out_.paste(Image.fromarray((a + .5).astype('uint8')), (size[0] * q, 0))
    save(out_, name, quality=quality)


COVER = {'london': ('cover-london', (40, 174, 228, 350)), 'egypt': ('cover-egypt-v2', (40, 176, 240, 290)), 'moscow': ('cover-moscow', (76, 234, 180, 302))}


def covers():
    """O que passa na frente da peça que se mexe (nuvem, duna, moldura, arco): recorte da própria cena, com transparência."""
    for city, (name, box) in COVER.items():
        rgb_ = Image.open(src / f'{city}.webp').convert('RGB').crop(box)
        rgb_.putalpha(Image.open(src / f'{city}-seen.png').crop(box).point(lambda v: 255 - v))
        save(rgb_, name, quality=92)


def snow(w=432, h=456):
    """Azulejo de neve que emenda nos quatro lados."""
    rnd = np.random.default_rng(6)
    y, x = np.mgrid[:h, :w]
    a = np.zeros((h, w))
    for _ in range(26):
        cx, cy, r = rnd.uniform(0, w), rnd.uniform(0, h), rnd.uniform(2.2, 5)
        d = np.hypot((x - cx + w / 2) % w - w / 2, (y - cy + h / 2) % h - h / 2)
        a = np.maximum(a, np.clip((r - d) / (r * .5), 0, 1) * rnd.uniform(.7, 1))
    save(Image.fromarray(np.dstack([np.full((h, w, 3), 255), a * 255]).astype('uint8')), 'snow')


if __name__ == '__main__':
    jobs = dict(lantern=lambda: (lambda im: save(im.crop(im.getbbox()), 'lantern', (54, 76)))(Image.open(src / 'taj-mahal-lantern.png')), smoke=smoke, carousel=carousel, flame=flame, snow=snow,
                monk=lambda: hazed('great-wall-monk', 'monk-v3', (96, 115), (190, 214, 240), .16, (18, 12, 204, 236), 19), lights=lambda: lights('new-york', 'fuji', 'taj-mahal', 'moscow', 'paris'),
                balloon=lambda: hazed('circus-balloon', 'balloon', (156, 228), (240, 150, 190), .26), caravan=lambda: hazed('egypt-camel', 'caravan', (108, 112), (196, 88, 84), .3, count=32, quality=80),
                mill=lambda: hazed('paris-sails', 'mill', (168, 168), (255, 159, 180), .3), bell=lambda: hazed('moscow-bell', 'bell', (52, 72), (185, 180, 242), .24),
                eye=lambda: hazed('london-wheel', 'eye', (276, 276), (95, 134, 214), .55), covers=covers)
    for name in sys.argv[3:] or jobs:                                # sem nome, refaz tudo
        jobs[name]()
