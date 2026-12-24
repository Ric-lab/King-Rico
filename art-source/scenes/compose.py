"""Junta as peças do Blender com céu, nuvens e piso, e grava o cenário pronto.

Uso: python3 compose.py cidade pasta-das-peças destino.webp
As nuvens são as pintadas em clouds.webp (céu do primeiro cenário do Egito), recortadas pela cor e tingidas com a luz de cada lugar.
"""
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

W, H = 863, 1823
rgb = lambda h: np.array([int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], float) / 255
yy, xx = np.mgrid[0:H, 0:W].astype(float)
smooth = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))


def ramp(stops, v):
    keys = [k for k, _ in stops]
    cols = np.array([rgb(c) for _, c in stops])
    return np.stack([np.interp(v, keys, cols[:, i]) for i in range(3)], -1)


def over(img, color, alpha):
    a = np.clip(alpha, 0, 1)[..., None]
    return img * (1 - a) + color * a


def noise(shape, cell, seed, octaves=5):
    r, out, amp = np.random.default_rng(seed), np.zeros(shape), 1.
    for _ in range(octaves):
        g = r.random((max(2, int(shape[0] / cell) + 2), max(2, int(shape[1] / cell) + 2))).astype('float32')
        out += amp * cv2.resize(g, (shape[1], shape[0]), interpolation=cv2.INTER_CUBIC)
        cell, amp = max(1.5, cell / 2), amp / 2
    return (out - out.min()) / np.ptp(out)


def clouds():
    """Matéria e luz das nuvens pintadas."""
    e = np.array(Image.open(Path(__file__).with_name('clouds.webp')).convert('RGB')).astype(float) / 255
    warm = e[..., 0] - np.median(e[..., 0], 1, keepdims=True)          # o céu é turquesa: o vermelho só sobe na nuvem
    return np.clip(warm / .42, 0, 1) ** .8, np.clip(e.mean(2), 0, 1)


def lay_clouds(img, sets, light, shade):
    a, lum = clouds()
    for x, y, w, h, flip, strength in sets:
        m, l = (cv2.resize(k[:, ::-1] if flip else k, (w, h), interpolation=cv2.INTER_CUBIC) for k in (a, lum))
        fade = np.minimum(1, np.minimum(np.arange(h), np.arange(h)[::-1]) / 40)[:, None] * np.minimum(1, np.minimum(np.arange(w), np.arange(w)[::-1]) / 40)[None]
        X0, Y0, X1, Y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
        s = (slice(Y0 - y, Y1 - y), slice(X0 - x, X1 - x))
        tone = np.clip((l[s] - .45) / .4, 0, 1)[..., None]
        img[Y0:Y1, X0:X1] = over(img[Y0:Y1, X0:X1], rgb(shade) * (1 - tone) + rgb(light) * tone, m[s] * fade[s] * strength)
    return img


def place(img, png, height, x, bottom, haze=None):
    """Cola um render recortado pela altura; haze = (cor, y inicial, y final) dissolve o pé na bruma."""
    im = Image.open(png)
    im = im.crop(im.getbbox())
    im = im.resize((round(im.width * height / im.height), round(height)), Image.LANCZOS)
    layer = Image.new('RGBA', (W, H))
    layer.alpha_composite(im, (max(0, round(x - im.width / 2)), round(bottom - height)), (max(0, -round(x - im.width / 2)), 0))
    a = np.array(layer).astype(float) / 255
    color, alpha = a[..., :3], a[..., 3]
    if haze:
        color = over(color, rgb(haze[0]), smooth(haze[1], haze[2], yy) * haze[3])
        alpha = alpha * (1 - smooth(haze[2] - 10, haze[2] + 60, yy))
    return over(img, color, alpha)


def bank(img, png, x, y, w, light, shade, strength=1., flip=False):
    """Banco de nuvens do Blender, tingido entre sombra e luz; o pé se desfaz na bruma."""
    im = Image.open(png('bank')).convert('RGBA')
    im = im.transpose(Image.FLIP_LEFT_RIGHT) if flip else im
    h = round(w * im.height / im.width)
    a = np.array(im.resize((w, h), Image.LANCZOS)).astype(float) / 255
    X0, Y0, X1, Y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    s = (slice(Y0 - y, Y1 - y), slice(X0 - x, X1 - x))
    tone = smooth(.18, .95, a[..., 0])[s][..., None]
    fade = (1 - smooth(.45, .95, np.arange(h) / h))[:, None]
    alpha = cv2.GaussianBlur(a[..., 3], (0, 0), 1.6) * np.minimum(1, np.minimum(np.arange(w), np.arange(w)[::-1]) / (w * .16))[None]
    img[Y0:Y1, X0:X1] = over(img[Y0:Y1, X0:X1], rgb(shade) * (1 - tone) + rgb(light) * tone, (alpha * fade)[s] * strength)
    return img


SQUASH = 2.87                                              # achata o piso até os anéis baterem com os do Egito


def floor(img, top, base, light, pattern, gold=('#7a3d06', '#f0a024', '#fff0a8'), glow='#ffffff', shine=.3, mirror=.45, vein=.12):
    """Piso em perspectiva com os anéis de ouro do picadeiro. pattern(u, v) devolve (junta, tom) no plano do piso."""
    S, horizon = 2, 760
    y, x = np.mgrid[top * S:H * S, 0:W * S].astype(float) / S
    v = 1000 / (y - horizon)
    u, v = (x - W / 2) / W * v, (v - 1.2425) * SQUASH      # centro dos anéis em 0,0
    seam, tone = pattern(u, v)
    n = noise(x.shape, 260, 5, 7)
    streak = np.exp(-((noise(x.shape, 420, 9, 7) - .52) / .006) ** 2)
    lit = np.exp(-(((x - W / 2) / 330) ** 2 + ((y - 1560) / 200) ** 2))
    col = rgb(base) * (1 - tone[..., None]) + rgb(light) * tone[..., None]
    col = col * (.8 + .4 * n[..., None]) + (streak * vein)[..., None] * rgb(light)
    col = col * (.72 + .5 * lit[..., None]) + rgb(glow) * (shine * .5 * lit ** 2)[..., None]
    col = over(col, rgb(base) * .35, seam * .7)
    k = (mirror * (1 - np.clip((y - top) / 330, 0, 1)) ** 1.4)[..., None]   # reflexo do que está em pé na borda
    rows = np.clip(top - 1 - (np.arange((H - top) * S) / S * 1.6).astype(int), 0, H)
    flip = cv2.GaussianBlur(cv2.resize(img[rows].astype('float32'), (W * S, (H - top) * S)), (0, 0), sigmaX=10, sigmaY=26)
    col = col * (1 - k) + flip * k
    r = np.hypot(u, v)
    px = np.hypot(np.gradient(r, axis=0), np.gradient(r, axis=1)) + 1e-9
    for radius, half in ((.655, .0175), (.90, .009), (1.12, .008), (1.36, .008)):
        d = (r - radius) / half
        edge = np.clip((1 - np.abs(d)) * half / px + .5, 0, 1)
        col = over(col, rgb(base) * .2, np.exp(-((d - .6) / 1.7) ** 2) * .5)
        ang = np.arctan2(v, u)
        bright = np.clip(.42 + .3 * np.cos((d - .25) * 2.4) + .45 * np.abs(np.sin(ang)) ** 6 - .12 * np.cos(ang * 2), 0, 1)
        col = over(col, ramp([(0, gold[0]), (.5, gold[1]), (1, gold[2])], bright), edge)
    flat = cv2.resize(np.clip(col, 0, 1).astype('float32'), (W, H - top), interpolation=cv2.INTER_AREA)
    img[top:] = flat
    img[top - 5:top + 5] = cv2.GaussianBlur(img[top - 30:top + 30], (0, 0), sigmaX=.1, sigmaY=2)[25:35]
    return img


def finish(img, path, punch=1.08):
    """Acabamento pintado: alisa o ruído do render, guarda as bordas e aviva a cor."""
    a = (np.clip(img, 0, 1) * 255).astype('uint8')[..., ::-1].copy()
    soft = cv2.edgePreservingFilter(a, flags=1, sigma_s=5, sigma_r=.16)
    a = cv2.addWeighted(a, .35, soft, .65, 0).astype(float)
    a = np.clip(a + (a - cv2.GaussianBlur(a, (0, 0), 1.1)) * .55, 0, 255)[..., ::-1] / 255
    g = a.mean(2, keepdims=True)
    a = np.clip(g + (a - g) * punch, 0, 1)
    Image.fromarray((a * 255 + .5).astype('uint8')).save(path, quality=86, method=6)


def tiles(size, line=.004, seed=2, spread=.6, turn=0.):
    """Placas quadradas; turn gira o desenho (em graus)."""
    def f(u, v):
        t = np.radians(turn)
        a, b = (u * np.cos(t) + v * np.sin(t)) / size, (v * np.cos(t) - u * np.sin(t)) / size
        i, j = np.floor(a), np.floor(b)
        d = np.minimum(np.minimum(a - i, i + 1 - a), np.minimum(b - j, j + 1 - b)) * size
        px = np.maximum(np.hypot(np.gradient(u, axis=1), 0), 1e-6)
        r = np.random.default_rng(seed).random((64, 64))
        return np.clip((line - d) / px + .5, 0, 1), (1 - spread) / 2 + spread * r[i.astype(int) % 64, j.astype(int) % 64]
    return f


def paris(png):
    img = ramp([(0, '#4b46cf'), (90, '#9a58d8'), (190, '#ff7fb4'), (330, '#ffae8c'), (620, '#ffd6a0'), (1300, '#ffc48c')], yy)
    img = over(img, rgb('#ffe9a8'), np.exp(-(((xx - 560) / 240) ** 2 + ((yy - 225) / 110) ** 2)) * .8)
    img = lay_clouds(img, [(-60, -40, 980, 420, False, .8), (-160, 210, 1100, 520, True, .7), (-40, 700, 900, 620, False, .6)], '#fff0d8', '#f07ab4')
    img = place(img, png('monument'), 262, 628, 270)
    img = bank(img, png, 300, 184, 720, '#fff3dc', '#ff8fb8')
    img = bank(img, png, -230, 210, 720, '#ffe9d6', '#f58abf', .95, True)
    img = over(img, *layer(png, 'frame'))
    return floor(img, 1322, '#5a1038', '#9c2a5c', tiles(.33, turn=45), glow='#ffb8a8')


def stars(img, bottom, count=130, seed=4):
    rnd = np.random.default_rng(seed)
    for x, y, r in zip(rnd.uniform(0, W, count), rnd.uniform(0, 1, count) ** 1.3 * bottom, rnd.uniform(.5, 1.5, count)):
        img = over(img, rgb('#fff4d8'), np.exp(-((xx - x) ** 2 + (yy - y) ** 2) / r ** 2) * .9) if r > 1.1 else img
        img[int(y), int(x)] = img[int(y), int(x)] * .3 + rgb('#fff4d8') * .7
    return img


def deco(u, v):
    """Leque art déco: raios e arcos a partir do centro."""
    r, a = np.hypot(u, v), np.arctan2(v, u)
    k = a / (2 * np.pi) * 32
    i = np.floor(k)
    px = np.maximum(np.gradient(u, axis=1), 1e-6)
    d = np.minimum(k - i, i + 1 - k) / 32 * 2 * np.pi * r
    return np.clip((.004 - d) / px + .5, 0, 1), np.where(i % 2 == 0, .3, .75)


def scales(size=.19):
    """Seigaiha: escamas de onda em arcos sobrepostos."""
    def f(u, v):
        best, seam = np.zeros_like(u), np.zeros_like(u)
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        done = np.zeros(u.shape, bool)
        row0 = np.floor(v / (size / 2))
        for k in range(-1, 4):                             # a fileira da frente cobre a de trás
            row = row0 - 2 + k
            off = np.where(row % 2 == 0, 0, .5)
            cu = (np.floor(u / size + off) - off + .5) * size
            r = np.hypot(u - cu, v - row * size / 2) / (size / 2)
            hit = (r <= 1) & ~done
            q = r * 3
            d = np.abs(q - np.round(q)) * size / 6
            seam = np.where(hit, np.clip((.004 - d) / px + .5, 0, 1) * .55, seam)
            best = np.where(hit, .35 + .3 * (1 - r), best)
            done |= hit
        return seam, best
    return f


def octagons(size=.36):
    """Octógonos com quadradinhos, como nos pátios chineses."""
    def f(u, v):
        a, b = (u / size) % 1 - .5, (v / size) % 1 - .5
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        d = np.maximum(np.maximum(np.abs(a), np.abs(b)), (np.abs(a) + np.abs(b)) / 1.414)
        corner = d > .5
        dist = np.abs(d - .5) * size
        inner = np.abs(d - .34) * size
        return np.clip((.005 - np.minimum(dist, inner + .002)) / px + .5, 0, 1), np.where(corner, .95, np.where(d < .34, .25, .5))
    return f


def new_york(png):
    img = ramp([(0, '#1b1d78'), (90, '#4a2fae'), (180, '#a848c0'), (270, '#ff7a94'), (380, '#ffb070'), (1300, '#ff9c6a')], yy)
    img = stars(img, 150)
    img = lay_clouds(img, [(-60, 60, 980, 400, False, .55), (-160, 170, 1100, 420, True, .6)], '#ffc6a8', '#b04fc0')
    city, a = layer(png, 'skyline')
    img = over(img, city, a * (1 - smooth(380, 500, yy)))
    img = over(img, rgb('#ff9a80'), smooth(240, 460, yy) * .55)
    img = place(img, png('monument'), 330, 634, 338)
    img = bank(img, png, 330, 262, 720, '#ffd2a8', '#d9609c', .8)
    img = over(img, *layer(png, 'frame'))
    return floor(img, 1322, '#101a52', '#2c4bb0', deco, glow='#ff9ad0', shine=.35)


def fuji(png):
    img = ramp([(0, '#3aa6ee'), (100, '#86cdf6'), (200, '#ffd6dc'), (300, '#ffc0b0'), (600, '#ffe0c0'), (1300, '#ffd0c0')], yy)
    img = lay_clouds(img, [(-60, -60, 980, 420, True, .9), (-160, 240, 1100, 520, False, .6), (-40, 700, 900, 620, True, .6)], '#fffaf2', '#ffb0c8')
    img = over(img, *layer(png, 'monument'))
    img = lit(img, (640, 110, 716, 300), '#ffb84a', 5, .55)
    img = bank(img, png, 180, 214, 760, '#fffaf4', '#ffb6cc')
    img = bank(img, png, -260, 226, 760, '#fff2ee', '#f7a9c6', .95, True)
    for x in (92, 771):                                                # clarão das lanternas
        img = gleam(img, x, 293, 62, '#ffd07a', .75)
    img = over(img, *layer(png, 'frame'))
    for x in (92, 771):
        img = gleam(img, x, 294, 13, '#fff0a0', .9)
    return floor(img, 1322, '#6e0f1c', '#c4262c', scales(.3), glow='#ffb0a0', vein=0)


def great_wall(png):
    img = ramp([(0, '#2f8fe6'), (90, '#7cc6f2'), (190, '#ffe9c4'), (320, '#ffdca8'), (1300, '#ffe6bc')], yy)
    img = lay_clouds(img, [(-60, -70, 980, 420, True, 1.), (-160, 240, 1100, 520, True, .5)], '#ffffff', '#ffd3b4')
    far, a = layer(png, 'sierras')
    img = over(img, far, a * (1 - smooth(300, 420, yy)))
    img = over(img, rgb('#fff0d2'), smooth(90, 330, yy) * .55)
    img = place(img, png('monument'), 494, 452, 504, ('#fff0d0', 300, 425, .5))
    img = bank(img, png, 190, 300, 760, '#fff8ea', '#ffd0a4')
    img = bank(img, png, -260, 312, 760, '#fff8ea', '#fac79c', 1., True)
    img = over(img, *layer(png, 'frame'))
    return floor(img, 1322, '#0b4a3c', '#1f9070', octagons(), glow='#ffe6a0', vein=.05)


def star8(size=.42):
    """Estrela de oito pontas e cruz, como nos pisos mogóis."""
    def f(u, v):
        a, b = np.abs((u / size) % 1 - .5), np.abs((v / size) % 1 - .5)
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        star = np.minimum(np.maximum(a, b), (a + b) / 1.4142)
        d = np.abs(star - .335) * size
        core = np.abs(star - .15) * size
        return np.clip((.0035 - np.minimum(d, core + .001)) / px + .5, 0, 1), np.where(star < .15, .12, np.where(star < .335, .95, .5))
    return f


def checker(size=.3):
    def f(u, v):
        a, b = (u + v) / 1.4142 / size, (v - u) / 1.4142 / size
        i, j = np.floor(a), np.floor(b)
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        d = np.minimum(np.minimum(a - i, i + 1 - a), np.minimum(b - j, j + 1 - b)) * size
        return np.clip((.003 - d) / px + .5, 0, 1) * .6, np.where((i + j) % 2 == 0, .15, .85)
    return f


def london(png):
    img = ramp([(0, '#1f6fd8'), (110, '#5aa9f0'), (210, '#b5dcf6'), (310, '#ffe6b8'), (600, '#ffe9c8'), (1300, '#ffe0b4')], yy)
    img = lay_clouds(img, [(-60, -70, 980, 420, False, 1.), (-160, 200, 1100, 520, True, .8), (-40, 700, 900, 620, False, .6)], '#ffffff', '#c9d2f4')
    wheel, a = layer(png, 'eye')
    img = over(img, over(wheel, rgb('#5f86d6'), .55), a * (1 - smooth(300, 345, yy)))   # ao longe, no azul do céu
    img = place(img, png('monument'), 420, 472, 430, ('#ffe8c0', 310, 360, .4))
    img = bank(img, png, 160, 236, 780, '#ffffff', '#bcd0f2')
    img = bank(img, png, -270, 262, 740, '#fffaf0', '#c4cdf0', .95, True)
    img = over(img, *layer(png, 'frame'))
    return floor(img, 1322, '#1c2a5e', '#c9cbe6', checker(), glow='#fff0d0', shine=.25, vein=.05)


def orb(img, x, y, r, core, halo, spread, mottle=0.):
    """Sol ou lua: disco nítido com halo largo e, na lua, manchas leves."""
    d = np.hypot(xx - x, yy - y)
    img = over(img, rgb(halo), np.exp(-((d - r).clip(0) / spread) ** 1.3) * .75)
    n = noise((H, W), 70, 12, 4)[..., None]
    return over(img, rgb(core) * (1 - mottle * smooth(.45, .75, n)), np.clip(r - d + .5, 0, 1))


def hill(img, points, light, shade, depth, seed=1):
    """Duna ou colina chapada: linha de crista suave, luz em cima e sombra embaixo."""
    px, py = zip(*points)
    line = cv2.GaussianBlur(np.interp(np.arange(W), px, py).astype('float32')[None], (0, 0), 30, borderType=cv2.BORDER_REPLICATE)[0]
    t = (yy - line[None]) / depth
    n = noise((H, W), 120, seed, 3)
    color = ramp([(0, light), (1, shade)], np.clip(t + (n - .5) * .5, 0, 1))
    return over(img, color, np.clip(yy - line[None] + .5, 0, 1))


def taj_mahal(png):
    img = ramp([(0, '#122a86'), (90, '#2457b4'), (180, '#4f8fd0'), (270, '#ffc9a8'), (420, '#ffdcb4'), (1300, '#ffd2a6')], yy)
    img = stars(img, 190)
    img = orb(img, 590, 104, 98, '#fff0c4', '#8fb8ff', 80, .07)
    img = lay_clouds(img, [(-60, 40, 980, 420, True, .55), (-40, 700, 900, 620, False, .5)], '#ffe3d6', '#7f8fdc')
    img = place(img, png('monument'), 200, 590, 226, ('#ffe6e0', 180, 220, .5))
    img = lit(img, (520, 140, 660, 226), '#ffb84a', 5, .5)
    img = bank(img, png, 400, 138, 760, '#fff0e2', '#b79ad8', 1., True)
    img = bank(img, png, 40, 148, 760, '#ffeade', '#ae98dc', .95)
    img = over(img, *layer(png, 'frame'))
    return floor(img, 1322, '#07404a', '#1b9c98', star8(), glow='#ffe0b0', shine=.3, vein=.05)


def lotus(size=.4):
    """Triângulos encaixados, como nas faixas pintadas dos templos."""
    def f(u, v):
        a, b = u / size, v / size
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        row = np.floor(b)
        p, q = np.abs((a + row * .5) % 1 - .5) * 2, b - row        # 0 no meio do triângulo, 1 na divisa
        up = q < 1 - p
        d = np.minimum(np.abs(q - (1 - p)) * .447, np.minimum(q, 1 - q)) * size
        return np.clip((.0045 - d) / px + .5, 0, 1), np.where(up, .62, .2)
    return f


def gleam(img, x, y, r, color, power):
    """Halo de luz somado à cena, como em volta de uma lanterna acesa."""
    return over(img, rgb(color), np.exp(-(np.hypot(xx - x, yy - y) / r) ** 1.6) * power)


def lit(img, box, color, spread, power):
    """Halo em volta das janelas acesas (tudo que é amarelo vivo dentro da caixa x0, y0, x1, y1)."""
    x0, y0, x1, y1 = box
    a = img[y0:y1, x0:x1]
    m = np.zeros((H, W), 'float32')
    m[y0:y1, x0:x1] = (a[..., 0] > .88) & (a[..., 1] > .55) & (a[..., 1] < .9) & (a[..., 2] < .5)
    halo = np.clip(cv2.GaussianBlur(m, (0, 0), spread) * 1.6 + cv2.GaussianBlur(m, (0, 0), spread * 2.6), 0, 1)
    return over(img, rgb(color), halo * power * (1 - m))


def ripples(img, top, light, seed=2):
    """Marolas: riscos claros deitados, finos ao longe e largos perto."""
    n = np.zeros((H, W))
    for size, y0, y1, hard in ((26, top, top + 90, .6), (46, top + 40, top + 260, .62), (80, top + 180, H, .64)):
        big = noise((H * 5, W), size, seed + size, 3)
        big = cv2.resize(big.astype('float32'), (W, H), interpolation=cv2.INTER_AREA)
        n = np.maximum(n, smooth(hard, hard + .1, big) * smooth(y0 - 20, y0 + 30, yy) * (1 - smooth(y1, y1 + 60, yy)))
    return over(img, rgb(light), n * smooth(top, top + 12, yy) * .55)


def egypt(png):
    img = ramp([(0, '#0f8fae'), (60, '#2bb3b8'), (125, '#f6d27a'), (190, '#ffbe5c'), (330, '#ffc878'), (1300, '#ffd08a')], yy)
    img = orb(img, 531, 118, 46, '#fff6cf', '#ffd45e', 60)
    img = lay_clouds(img, [(-60, -90, 980, 420, True, .7)], '#ffe9b8', '#ff9d6a')
    img = over(img, *layer(png, 'monument'))
    img = over(img, rgb('#ffcf7a'), smooth(120, 214, yy) * .5)
    img = hill(img, [(0, 236), (200, 238), (400, 212), (560, 184), (740, 178), (863, 190)], '#ffd98c', '#e79a4a', 120)
    palms, pa = layer(png, 'oasis')
    img = over(img, palms, pa)
    img = hill(img, [(0, 352), (150, 362), (430, 330), (863, 318)], '#ffdf9a', '#f0ae62', 90, 5)
    img = hill(img, [(0, 384), (170, 392), (430, 366), (863, 356)], '#b4d85a', '#3f9e4c', 26, 8)
    shore = np.interp(np.arange(W), (0, 170, 430, 863), (403, 411, 386, 376)) + 2.2 * np.sin(np.arange(W) / 17.)      # o Nilo começa aqui
    water = ramp([(376, '#ffe3a0'), (400, '#9fe0c0'), (450, '#35bdb8'), (620, '#1b98ac'), (1322, '#117a96')], yy)
    water = ripples(water, 392, '#d8fff0')
    img = over(img, water, np.clip(yy - shore[None] + .5, 0, 1))
    img = over(img, rgb('#fff2c0'), np.exp(-((yy - shore[None] - 1.5) / 1.6) ** 2) * .8)
    reeds, ra = layer(png, 'margin')
    for turn in (1, -1):
        img = over(img, reeds[:, ::turn], ra[:, ::turn])
    quay = ramp([(1284, '#fff0c8'), (1296, '#f0cf96'), (1322, '#c99a5c')], yy)                 # cais de pedra
    img = over(img, quay, smooth(1283, 1285, yy))
    img = over(img, rgb('#ffc23a'), smooth(1286, 1287, yy) * (1 - smooth(1291, 1292, yy)))
    img = over(img, *layer(png, 'frame'))
    return floor(img, 1322, '#062f45', '#17809a', lotus(), glow='#ffe0a0', shine=.3, vein=.06)


def harlequin(size=.34):
    """Losangos de arlequim, com um botão de ouro velho em cada encontro."""
    def f(u, v):
        a, b = u / size, v / size * .72
        p, q = a + b, a - b
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        d = np.minimum(np.abs(p - np.round(p)), np.abs(q - np.round(q))) * size * .7
        dot = np.hypot(p - np.round(p), q - np.round(q)) * size
        odd = (np.floor(p) + np.floor(q)) % 2 == 0
        return np.clip((.0035 - d) / px + .5, 0, 1), np.where(dot < .03, 1.2, np.where(odd, .85, .22))
    return f


def circus(png):
    """Dentro da lona: gomos em dois tons vizinhos descendo de um ponto só, do anil à luz quente do picadeiro."""
    ax, ay, n = 614, -420, 40
    r, a = np.hypot(xx - ax, yy - ay), np.arctan2(xx - ax, yy - ay)
    img = ramp([(400, '#2a1a86'), (500, '#5a2cb4'), (590, '#a63cb4'), (670, '#ff6f96'), (760, '#ffb070'), (1000, '#ff9c74')], r)
    k = a / (2 * np.pi) * n
    part = k - np.floor(k)
    img = over(img, rgb('#ffc4f0'), np.where(np.floor(k) % 2 == 0, .24, 0) * smooth(0, .02, np.minimum(part, 1 - part)))
    img = over(img, rgb('#1a0f5c'), (np.abs(part - .5) * 2) ** 3 * .3)                 # barriga de cada gomo
    for x0, x1, w in ((330, 470, 46), (900, 560, 60)):                                  # canhões de luz
        t = (yy + 60) / 420
        cone = np.exp(-(((xx - (x0 + (x1 - x0) * t)) / (10 + w * t)) ** 2) * 1.6)
        img = over(img, rgb('#fff0d0'), cone * (1 - smooth(230, 420, yy)) * .2)
    seam = np.abs(k - np.round(k)) / n * 2 * np.pi * r
    img = over(img, rgb('#ffd98a'), np.exp(-(seam / 1.1) ** 2) * .55)
    for i in range(-14, 15):                                                            # lâmpadas nas costuras
        if i % 2:
            continue
        for d in range(430, 1100, 30):
            x, y = ax + d * np.sin(i / n * 2 * np.pi), ay + d * np.cos(i / n * 2 * np.pi)
            if -20 < x < W + 20 and -20 < y < 300:
                img = gleam(img, x, y, 9, '#ffc860', .6)
                img = over(img, rgb('#fff6d0'), np.clip(3.1 - np.hypot(xx - x, yy - y) + .5, 0, 1))
    img = gleam(img, 614, 190, 190, '#ffd890', .55)
    stage, sa = layer(png, 'monument')
    room = smooth(.86, .95, stage[..., 0]) * smooth(.66, .72, stage[..., 1]) * (1 - smooth(.42, .5, stage[..., 2])) * (np.abs(xx - 614) < 78)     # luz do palco, mais forte no meio
    d = np.hypot((xx - 614) / 74, (yy - 178) / 120)
    img = over(img, over(stage, ramp([(0, '#fffbe0'), (.45, '#ffe07a'), (1, '#ff9a34')], np.clip(d, 0, 1)), room), sa)
    img = gleam(img, 614, 168, 70, '#fff6d0', .3)
    back = ramp([(0, '#ff9a78'), (.35, '#c8489c'), (1, '#5a1f8c')], ((yy - 398) % 302) / 302)      # penumbra dos camarotes
    line = 300 + 9 * np.abs(np.sin(xx / 863 * np.pi * 12))                              # barra da lona em ondas
    img = over(img, back, smooth(-1, 1, yy - line))
    img = over(img, rgb('#ffb040'), np.exp(-((yy - line) / 4.) ** 2))
    img = over(img, rgb('#fff0b0'), np.exp(-((yy - line + 1) / 1.4) ** 2) * .8)
    img = over(img, *layer(png, 'gallery'))
    img = over(img, *layer(png, 'frame'))
    return floor(img, 1322, '#4a0a30', '#b81f48', harlequin(), glow='#ffc890', shine=.3, vein=0)


def chakana(size=.42):
    """Cruz andina em degraus, uma por laje."""
    def f(u, v):
        a, b = u / size % 1 - .5, v / size % 1 - .5
        px = np.maximum(np.gradient(u, axis=1), 1e-6)
        p, q = np.abs(a), np.abs(b)
        def steps(k):                                      # distância com sinal até o contorno em degraus
            return np.minimum.reduce([np.maximum(p - .39 * k, q - .13 * k), np.maximum(p - .26 * k, q - .26 * k), np.maximum(p - .13 * k, q - .39 * k)])
        cross, core = steps(1), np.hypot(a, b) - .075
        d = np.minimum(np.minimum(np.abs(cross), np.abs(core)), .5 - np.maximum(p, q)) * size
        return np.clip((.0035 - d) / px + .5, 0, 1), np.where(core < 0, .15, np.where(cross < 0, .92, .34))
    return f


def machu_picchu(png):
    img = ramp([(0, '#2f62e0'), (80, '#6fa4f6'), (160, '#c8d4fa'), (240, '#ffe0b4'), (420, '#ffe6b4'), (1300, '#ffdca8')], yy)
    img = over(img, rgb('#fff0b4'), np.exp(-(((xx - 640) / 250) ** 2 + ((yy - 90) / 130) ** 2)) * .85)
    a = np.arctan2(yy - 96, xx - 640)                                                   # raios do sol atrás do pico
    ray = smooth(-.2, .5, np.sin(a * 11 + .6)) * smooth(40, 120, np.hypot(xx - 640, yy - 96)) * (1 - smooth(180, 460, np.hypot(xx - 640, yy - 96)))
    img = over(img, rgb('#fff4c8'), ray * .34)
    img = lay_clouds(img, [(-60, -60, 980, 420, False, .8)], '#ffffff', '#ffc8b0')
    img = over(img, *layer(png, 'peaks'))
    img = over(img, rgb('#e4dcff'), smooth(120, 260, yy) * .5)
    img = bank(img, png, 330, 108, 560, '#ffffff', '#d8c8f0', .85)
    img = over(img, *layer(png, 'citadel'))
    img = over(img, rgb('#ffe6b4'), smooth(300, 420, yy) * .7)
    img = bank(img, png, 200, 262, 760, '#fff8ea', '#ffcba0')
    img = bank(img, png, -300, 352, 760, '#fff8ea', '#ffc99c', 1., True)
    img = over(img, *layer(png, 'frame'))
    for y in (380, 610, 840, 1070):                                    # brilho do sol de ouro em cada nicho
        for x in (26, W - 26):
            img = gleam(img, x, y, 30, '#ffd070', .4)
    return floor(img, 1322, '#6e2a12', '#d8803a', chakana(), glow='#ffe6b0', shine=.28, vein=0)


def layer(png, part):
    a = np.array(Image.open(png(part)).convert('RGBA')).astype(float) / 255
    return a[..., :3], a[..., 3]


if __name__ == '__main__':
    city, folder, out = sys.argv[1], Path(sys.argv[2]), sys.argv[3]
    finish(globals()[city.replace('-', '_')](lambda part: folder / ('bank-cloud.png' if part == 'bank' else f'{city}-{part}.png')), out)
