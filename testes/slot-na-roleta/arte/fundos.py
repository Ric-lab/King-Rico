"""Os nove lugares recompostos para a slot redonda (receita e tintas são as da prévia, em compose.py).

ORIGEM=.../art-source/scenes python fundos.py /tmp/pecas pasta-de-saída [lugar ...]
O que muda: com a roda e o King no meio, a paisagem só aparece em duas janelas (esquerda do King e entre ele e o +1.000)
e nos cantos da roda. Monumento maior e à direita, segunda peça maior à esquerda, nuvens nos ombros da roda e bruma no pé dela.
GRUPOS diz quanto cada lado cresceu e para onde foi; o jogo lê os mesmos números para o que se mexe (grupos.mjs).
"""
import json
import os
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, os.environ['ORIGEM'])
import compose as c
from compose import H, W, checker, deco, floor, gleam, harlequin, hill, lay_clouds, lit, lotus, octagons, orb, over, parquet, ramp, rgb, scales, smooth, star8, stars, tiles, xx, yy

# lugar: {d: monumento à direita, e: peça da esquerda}, cada um (escala, x e y de origem, x e y de destino)
GRUPOS = {
    'circus': dict(d=(1.3, 604, 36, 618, 22), e=(1.5, 118, 190, 138, 205)),
    'egypt': dict(d=(1.3, 604, 22, 640, 22), e=(1.36, 40, 176, 44, 214)),
    'paris': dict(d=(1.55, 628, 8, 652, 18), e=(1.45, 150, 238, 172, 290)),
    'new-york': dict(d=(1.3, 634, 8, 655, 12), e=(1.27, 130, 330, 120, 396)),
    'fuji': dict(d=(1.3, 505, 68, 600, 62), e=(1.35, 678, 43, 200, 192)),
    'great-wall': dict(d=(1.06, 452, 10, 486, 56), e=(1.06, 452, 10, 486, 56)),
    'taj-mahal': dict(d=(1.2, 590, 26, 598, 24), e=(1.5, 120, 0, 150, 0)),
    'london': dict(d=(1.22, 663.5, 199.5, 655, 246), e=(1.3, 134, 268, 160, 306)),
    'moscow': dict(d=(1.22, 590, 12, 592, 14), e=(1.6, 128, 200, 156, 206)),
}


def moved(png, part, k):
    """Peça do quadro inteiro (em qualquer resolução) crescida e levada para o lugar novo."""
    s, ax, ay, dx, dy = k
    im = Image.open(png(part)).convert('RGBA')
    a = np.array(im).astype('float32') / 255
    a[..., :3] *= a[..., 3:]
    q = s * W / im.width
    m = np.array([[q, 0, dx - s * ax + (q - 1) / 2], [0, q, dy - s * ay + (q - 1) / 2]], 'float32')
    a = cv2.warpAffine(a, m, (W, H), flags=cv2.INTER_CUBIC if q > .7 else cv2.INTER_AREA).clip(0, 1)
    return (a[..., :3] / np.maximum(a[..., 3:], 1e-4)).clip(0, 1).astype(float), a[..., 3].astype(float)


def nuvens(img, png, right, left, light, shade, light2=None, shade2=None, strength=1.):
    """Um banco no pé do monumento, outro no pé da peça da esquerda, e os dos ombros da roda, que enchem os cantos."""
    light2, shade2 = light2 or light, shade2 or shade
    img = c.bank(img, png, 380, right, 760, light, shade, strength)
    img = c.bank(img, png, -300, left, 760, light2, shade2, strength, True)
    img = c.bank(img, png, 520, right + 118, 640, light, shade, .95 * strength, True)
    return c.bank(img, png, -330, left + 104, 640, light2, shade2, .95 * strength)


def bruma(img, png, light, shade, y=1150):
    """No pé da roda, dos dois lados, a mesma nuvem pousa na beira do piso: o canto deixa de ser céu liso."""
    img = c.bank(img, png, -330, y, 760, light, shade, .9)
    img = c.bank(img, png, 440, y, 760, light, shade, .9, True)
    return over(img, rgb(light), smooth(y + 70, 1322, yy) * .55)


def circus(png, d, e):
    img = ramp([(0, '#2f249a'), (100, '#7a3ad0'), (210, '#e65ab4'), (330, '#ff8f8a'), (460, '#ffb888'), (700, '#ffcf9c'), (1300, '#ffbe92')], yy)
    img = stars(img, 130, 90, 21)
    img = over(img, rgb('#ffd8a0'), np.exp(-(((xx - 618) / 280) ** 2 + ((yy - 220) / 130) ** 2)) * .7)
    img = lay_clouds(img, [(-60, -30, 980, 420, True, .5), (-40, 700, 900, 620, False, .5)], '#ffd8d0', '#c65ac0')
    far, a = moved(png, 'tents', d)
    img = over(img, over(far, rgb('#ff9ab0'), smooth(150, 300, yy) * .45), a * .92 * (1 - smooth(232, 284, yy)))
    for y, r, q in ((112, 190, .3), (176, 80, .35)):
        img = gleam(img, 618, y, r, '#ffd890', q)
    wheel, a = moved(png, 'monument', d)
    img = over(img, wheel, a * (1 - smooth(236, 250, yy)))
    img = c.bank(img, png, -110, 226, 700, '#ffeee0', '#ee90c4', .9, True)
    img = nuvens(img, png, 204, 330, '#fff4e4', '#f59ac0', '#ffeee0', '#ee90c4')
    img = bruma(img, png, '#ffeee0', '#f2a0c4')
    img = png.away(img)                                                 # o balão flutua aqui
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#4a0a4a', '#a8248c', harlequin(), glow='#ffc0e0', shine=.3)


def egypt(png, d, e):
    img = ramp([(0, '#3a2a9e'), (90, '#8a3fc0'), (190, '#ee5f9c'), (300, '#ff9a5c'), (430, '#ffb968'), (700, '#ffc87c'), (1300, '#ffb872')], yy)
    img = stars(img, 110, 60, 11)
    img = orb(img, 497, 196, 48, '#fff3c0', '#ffc24a', 110)
    img = lay_clouds(img, [(-60, -40, 980, 420, True, .55), (-160, 60, 1100, 420, False, .45)], '#ffd0a8', '#d85ab4')
    img = over(img, *moved(png, 'monument', d))
    img = over(img, rgb('#ff9f66'), smooth(190, 300, yy) * .38 * (1 - np.exp(-((xx - 640) / 90) ** 2)))
    img = png.away(img)                                                 # a caravana passa aqui, atrás da crista
    img = hill(img, [(0, 332), (190, 340), (330, 320), (470, 296), (600, 284), (740, 288), (863, 302)], '#ffd489', '#e8843e', 130)
    img = hill(img, [(0, 420), (170, 398), (330, 410), (520, 430), (700, 396), (863, 366)], '#ffc06e', '#dd6f44', 190, 5)
    img = hill(img, [(0, 520), (150, 548), (330, 600), (520, 600), (720, 540), (863, 498)], '#ffc878', '#d8683e', 190, 9)
    img = over(img, ramp([(330, '#ffb968'), (700, '#ffc87c'), (1300, '#ffb872')], yy), smooth(620, 760, yy))
    img = hill(img, [(0, 1196), (180, 1236), (430, 1280), (690, 1232), (863, 1190)], '#ffcf80', '#d8703e', 170, 3)
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#062f45', '#17809a', lotus(), glow='#ffe0a0', shine=.3, vein=.06)


def paris(png, d, e):
    img = ramp([(0, '#4b46cf'), (120, '#9a58d8'), (270, '#ff7fb4'), (450, '#ffae8c'), (720, '#ffd6a0'), (1300, '#ffc48c')], yy)
    img = over(img, rgb('#ffe9a8'), np.exp(-(((xx - 600) / 260) ** 2 + ((yy - 340) / 150) ** 2)) * .8)
    img = lay_clouds(img, [(-60, -30, 980, 420, False, .8), (-160, 260, 1100, 520, True, .7), (-40, 700, 900, 620, False, .6)], '#fff0d8', '#f07ab4')
    img = c.place(img, png('monument'), 406, 652, 424)
    img = c.bank(img, png, 380, 326, 760, '#fff3dc', '#ff8fb8')
    mill, a = moved(png, 'mill', e)
    img = over(img, over(mill, rgb('#ff9fb4'), .24), a)
    img = png.away(img)                                                 # as pás giram aqui
    img = nuvens(img, png, 410, 392, '#fff3dc', '#ff8fb8', '#ffe9d6', '#f58abf')
    img = c.bank(img, png, -200, 390, 760, '#ffe9d6', '#f58abf', 1., True)
    img = bruma(img, png, '#ffe9d6', '#f79abf')
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#5a1038', '#9c2a5c', tiles(.33, turn=45), glow='#ffb8a8')


def new_york(png, d, e):
    img = ramp([(0, '#1b1d78'), (120, '#4a2fae'), (250, '#a848c0'), (390, '#ff7a94'), (560, '#ffb070'), (1300, '#ff9c6a')], yy)
    img = stars(img, 200)
    img = lay_clouds(img, [(-60, 90, 980, 400, False, .55), (-160, 240, 1100, 420, True, .6)], '#ffc6a8', '#b04fc0')
    city, a = moved(png, 'skyline', e)
    img = over(img, city, a * (1 - smooth(520, 700, yy)))
    img = over(img, rgb('#ff9a80'), smooth(330, 660, yy) * .5)
    img = c.place(img, png('monument'), 430, 655, 442)
    img = nuvens(img, png, 372, 468, '#ffd2a8', '#d9609c', strength=.85)
    img = bruma(img, png, '#ffc69c', '#e0709c')
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#101a52', '#2c4bb0', deco, glow='#ff9ad0', shine=.35)


def fuji(png, d, e):
    img = ramp([(0, '#3aa6ee'), (130, '#86cdf6'), (270, '#ffd6dc'), (410, '#ffc0b0'), (700, '#ffe0c0'), (1300, '#ffd0c0')], yy)
    img = lay_clouds(img, [(-60, -50, 980, 420, True, .9), (-160, 280, 1100, 520, False, .6), (-40, 700, 900, 620, True, .6)], '#fffaf2', '#ffb0c8')
    rock, a = moved(png, 'mountain', d)
    img = over(img, rock, a * (1 - smooth(335, 402, yy)))
    img = nuvens(img, png, 318, 356, '#fffaf4', '#ffb6cc', '#fff2ee', '#f7a9c6')
    img = over(img, *moved(png, 'pagoda', e))
    if png.on:
        img = lit(img, (130, 270, 270, 540), '#ffb84a', 5, .45)
    img = c.bank(img, png, -200, 432, 760, '#fff2ee', '#f7a9c6', 1., True)
    img = bruma(img, png, '#fff2ee', '#f9b4cc')
    for x in (92, 771) if png.on else ():
        img = gleam(img, x, 357, 62, '#ffd07a', .75)
    img = over(img, *c.layer(png, 'frame'))
    for x in (92, 771) if png.on else ():
        img = gleam(img, x, 358, 13, '#fff0a0', .9)
    return floor(img, 1322, '#6e0f1c', '#c4262c', scales(.3), glow='#ffb0a0', vein=0)


def great_wall(png, d, e):
    img = ramp([(0, '#2f8fe6'), (110, '#7cc6f2'), (240, '#ffe9c4'), (400, '#ffdca8'), (1300, '#ffe6bc')], yy)
    img = lay_clouds(img, [(-60, -60, 980, 420, True, 1.), (-160, 240, 1100, 520, True, .5)], '#ffffff', '#ffd3b4')
    far, a = moved(png, 'sierras', (1.15, 431, 100, 431, 100))
    img = over(img, far, a * (1 - smooth(340, 480, yy)))
    img = over(img, rgb('#fff0d2'), smooth(110, 380, yy) * .5)
    img = c.place(img, png('monument'), d[0] * 494, d[3], d[4] + d[0] * 494, ('#fff0d0', 420, 620, .4))
    img = nuvens(img, png, 420, 436, '#fff8ea', '#ffd0a4', '#fff8ea', '#fac79c')
    img = bruma(img, png, '#fff8ea', '#fbd0a4')
    img = over(img, *c.layer(png, 'frame'))
    tall = 452                                                          # a seda acaba onde a roda começa
    flag = c.banner(46, tall)[0]
    for side in (1, -1):
        cloth, x, y = flag[:, ::side], (3 if side > 0 else W - 49), 176
        hang = np.zeros((H, W))
        hang[y:y + tall, x:x + 46] = cloth[..., 3]
        shade = cv2.GaussianBlur(np.roll(hang, (8, 3 * side), (0, 1)), (0, 0), 4) * (np.where(xx < W / 2, xx, W - 1 - xx) < 50)
        img = over(img, rgb('#5a2410'), shade * .5)
        img[y:y + tall, x:x + 46] = over(img[y:y + tall, x:x + 46], cloth[..., :3], cloth[..., 3])
        rod = np.clip(1 - np.abs(yy[:, :1] - y) / 5, 0, 1) ** .5 * np.ones((1, W))
        reach = (xx < 54) if side > 0 else (xx > W - 55)
        img = over(img, np.where((yy < y)[..., None], rgb('#ffe9a0'), rgb('#c8780c')), (rod > .3) * reach)
    return floor(img, 1322, '#0b4a3c', '#1f9070', octagons(), glow='#ffe6a0', vein=.05)


def taj_mahal(png, d, e):
    img = ramp([(0, '#122a86'), (130, '#2457b4'), (270, '#4f8fd0'), (400, '#ffc9a8'), (560, '#ffdcb4'), (1300, '#ffd2a6')], yy)
    img = stars(img, 280)
    img = orb(img, 598, 122, 116, '#fff0c4', '#8fb8ff', 100, .07)
    img = lay_clouds(img, [(-60, 60, 980, 420, True, .55), (-40, 700, 900, 620, False, .5)], '#ffe3d6', '#7f8fdc')
    img = c.place(img, png('monument'), 240, 598, 264, ('#ffe6e0', 215, 262, .4))
    if png.on:
        img = lit(img, (500, 150, 700, 264), '#ffb84a', 6, .5)
    img = nuvens(img, png, 160, 330, '#fff0e2', '#b79ad8', '#ffeade', '#ae98dc')
    img = bruma(img, png, '#ffeade', '#d8aed0')
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#07404a', '#1b9c98', star8(), glow='#ffe0b0', shine=.3, vein=.05)


def london(png, d, e):
    img = ramp([(0, '#1f6fd8'), (140, '#5aa9f0'), (290, '#b5dcf6'), (430, '#ffe6b8'), (700, '#ffe9c8'), (1300, '#ffe0b4')], yy)
    img = lay_clouds(img, [(-60, -60, 980, 420, False, 1.), (-160, 240, 1100, 520, True, .8), (-40, 700, 900, 620, False, .6)], '#ffffff', '#c9d2f4')
    img = png.away(img)                                                 # a roda gira aqui, atrás das pernas
    legs, a = moved(png, 'eye', e)
    img = over(img, over(legs, rgb('#5f86d6'), .4), a)
    s, ax, ay, dx, dy = d
    whole = c.place(img, png('monument'), 420 * s, dx + s * (472 - ax), dy + s * (430 - ay), ('#ffe8c0', 420, 500, .35))
    k = smooth(330, 420, xx)[..., None]                                 # a ala esquerda do Parlamento sai: ali fica a roda-gigante
    img = img * (1 - k) + whole * k
    img = nuvens(img, png, 372, 372, '#ffffff', '#bcd0f2', '#fffaf0', '#c4cdf0')
    img = bruma(img, png, '#fffaf0', '#ccd4f0')
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#1c2a5e', '#c9cbe6', checker(), glow='#fff0d0', shine=.25, vein=.05)


def moscow(png, d, e):
    img = ramp([(0, '#17348c'), (110, '#3c62d4'), (230, '#9b92f0'), (350, '#ffb6d2'), (480, '#ffd6cc'), (720, '#ffe6d6'), (1300, '#ffd9cc')], yy)
    img = stars(img, 150, 80, 7)
    img = over(img, rgb('#ffe0e8'), np.exp(-(((xx - 612) / 250) ** 2 + ((yy - 200) / 150) ** 2)) * .6)
    img = lay_clouds(img, [(-60, -40, 980, 420, True, .55), (-160, 260, 1100, 520, False, .6), (-40, 700, 900, 620, True, .6)], '#ffffff', '#c9a6e8')
    church, a = moved(png, 'monument', d)
    img = over(img, church, a * (1 - smooth(290, 326, yy)))
    if png.on:
        img = lit(img, (440, 110, 790, 330), '#ffb84a', 5, .45)
    img = c.bank(img, png, 360, 226, 760, '#ffffff', '#c3c4f4')
    img = png.away(img)                                                 # os sinos balançam aqui, dentro dos arcos
    tower, a = moved(png, 'belfry', e)
    img = over(img, over(tower, rgb('#b9b4f2'), .2), a * (1 - smooth(384, 440, yy)))
    img = c.bank(img, png, -200, 326, 760, '#ffffff', '#cfc0f0', 1., True)
    img = nuvens(img, png, 310, 366, '#ffffff', '#c3c4f4', '#ffffff', '#cfc0f0')
    img = bruma(img, png, '#ffffff', '#d4c4ee')
    img = over(img, *c.layer(png, 'frame'))
    return floor(img, 1322, '#4c1a10', '#c8742a', parquet(), glow='#fff0c0', shine=.3, vein=.05)


# Só estes trechos da cena passam na frente do que se mexe (nuvem, duna, moldura): viram recorte com transparência.
def coberta(city):
    box = {'london': (40, 174, 228, 362), 'egypt': (40, 176, 240, 290), 'moscow': (76, 234, 180, 302)}[city]
    s, ax, ay, dx, dy = GRUPOS[city]['e']
    return [round(v) for v in (dx + s * (box[0] - ax), dy + s * (box[1] - ay), dx + s * (box[2] - ax), dy + s * (box[3] - ay))]


def scene(city, folder, on, probe=None):
    def part(name):
        if name == 'bank':
            return folder / 'bank-cloud.png'
        off = folder / f'{city}-{name}_off.png'
        return off if not on and off.exists() else folder / f'{city}-{name}.png'
    part.on = on
    part.away = lambda img, seen=1.: img if probe is None else np.ones_like(img) * probe
    g = GRUPOS[city]
    return globals()[city.replace('-', '_')](part, g['d'], g['e'])


def luzes(folder, out):
    """Janelas que acendem: a mesma conta de life.py, com os nomes e os lugares daqui."""
    code = (Path(os.environ['ORIGEM']) / 'life.py').read_text()
    for old, new in (("f'life-{name}.webp'", "f'roda-{name}.webp'"), ("core[200:380, :200] = diff[200:380, :200]", "core[260:450, :125] = diff[260:450, :125]"),
                     ("core[200:380, 720:] = diff[200:380, 720:]", "core[260:450, 738:] = diff[260:450, 738:]"),
                     ("(Path(__file__).parents[2] / 'prototypes/circus-preview/place-lights.mjs')", "(out / 'luzes.mjs')")):
        assert old in code, old
        code = code.replace(old, new)
    sys.argv = ['life.py', str(folder), str(out)]
    space = {'__name__': 'life', '__file__': __file__}
    exec(compile(code, 'life.py', 'exec'), space)
    space['lights']('new-york', 'fuji', 'taj-mahal', 'moscow', 'paris')


if __name__ == '__main__':
    folder, out = Path(sys.argv[1]), Path(sys.argv[2])
    if sys.argv[3:] == ['luzes']:
        sys.exit(luzes(folder, out))
    for city in sys.argv[3:] or GRUPOS:
        c.finish(scene(city, folder, False), out / f'roda-{city}.webp')
        c.finish(scene(city, folder, False), folder / f'{city}.webp') if city in ('circus', 'london', 'egypt', 'moscow') else None
        if city in ('london', 'egypt', 'moscow'):
            seen = (scene(city, folder, False, 1.) - scene(city, folder, False, 0.)).mean(2).clip(0, 1)
            box = coberta(city)
            im = Image.open(folder / f'{city}.webp').convert('RGB').crop(box)
            im.putalpha(Image.fromarray((255 - seen * 255 + .5).astype('uint8')).crop(box))
            im.save(out / f'roda-cover-{city}.webp', quality=90, method=6)
        if any(folder.glob(f'{city}-*_off.png')):
            for on in (True, False):
                c.finish(scene(city, folder, on), folder / f"{city}-{'acesa' if on else 'apagada'}.png")
        print(city, (out / f'roda-{city}.webp').stat().st_size, flush=True)
    medidas = {k: {**v, **({'cobre': coberta(k)} if k in ('london', 'egypt', 'moscow') else {})} for k, v in GRUPOS.items()}
    (out / 'grupos.mjs').write_text('// Gerado por fundos.py: d é o lado do monumento, e é o lado esquerdo (escala, origem x e y, destino x e y no quadro).\nexport const GRUPOS=' + json.dumps(medidas) + ';\n')
