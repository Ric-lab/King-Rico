import json
from pathlib import Path

from clay import *
from kit import *

U = lambda y: 1823 - y
CX, CY, ROOF, DECK = 604, 400, 112, 102                              # eixo do carrossel, raio do telhado e do estrado
RED, CREAM, GILT = '#e8203a', '#fff0d4', '#ffc638'


def turned(name, profile, x, y, colors, gores=16, puff=.03, sag=0., twist=0., n=320, ring=.0, rough=.35):
    """Sólido de revolução pintado em gomos: profile é (raio, altura) de baixo para cima."""
    a, b, g = (np.array(srgb(c)[:3]) for c in (*colors, GILT))
    prof = np.array([p for p in curve([(r, z, 0) for r, z in profile], 90)])[:, :2]
    k = len(prof)
    A = np.arange(n) / n * tau
    w = (A[None] * gores / tau + twist * np.linspace(0, 1, k)[:, None]) % 2
    part = w % 1
    r = prof[:, :1] * (1 + puff * np.sin(pi * part) ** .7)
    z = prof[:, 1:2] - sag * np.sin(pi * part) * np.sin(pi * np.linspace(0, 1, k))[:, None]
    tone = np.where((w < 1)[..., None], a, b)
    if ring:
        tone = np.where((np.minimum(part, 1 - part) < ring)[..., None], g, tone)
    v = np.stack([x + r * np.cos(A)[None], y + r * np.sin(A)[None], z + 0 * A[None]], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing='ij')
    f = np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], -1).reshape(-1, 4)
    painted(name, v, f, tone.reshape(-1, 3), rough=rough, coat=.2)


def crown(m, x, y, z, s):
    """Coroa do King: aro, cinco pontas com pérola, veludo e safira."""
    m['gold'].lathe([(8 * s, z), (8.8 * s, z + .6 * s), (8.8 * s, z + 3.4 * s), (8 * s, z + 4 * s)], x, y, 40)
    m['velvet'].ball((x, y, z + 4 * s), 7.2 * s, 24)
    for k in range(8):
        a = tau * (k + .5) / 8
        c, q = cos(a), sin(a)
        base = [(x + 8.2 * s * cos(a + d), y + 8.2 * s * sin(a + d), z + 3 * s) for d in (-.36, .36)]
        tip = (x + 11 * s * c, y + 11 * s * q, z + 13 * s)
        inner = (x + 7 * s * c, y + 7 * s * q, z + 5 * s)
        m['gold'].add([base[0], base[1], tip, inner], [(0, 1, 2), (1, 3, 2), (3, 0, 2)])
        m['gold'].ball(tip, 1.7 * s, 12)
    m['gem'].ball((x, y - 8.9 * s, z + 2.2 * s), 1.6 * s, 14)


def monument(path):
    """Carrossel real de frente: telhado listrado, coroa, espelhos e lâmpadas; os cavalos entram no jogo, girando."""
    reset()
    m = {n: Mesh() for n in ('gold', 'velvet', 'gem', 'cream', 'mirror', 'panel', 'blue')}
    turned('telhado', [(ROOF, U(94)), (92, U(84)), (62, U(68)), (36, U(50)), (21, U(38)), (17, U(33))], CX, CY, (RED, CREAM), 24, .025, 2.2, ring=.035)
    turned('cupula', [(14, U(33)), (17.5, U(29)), (17, U(24)), (11, U(18.5)), (5, U(16))], CX, CY, ('#2a55e0', CREAM), 12, .05, ring=.05)
    m['gold'].lathe([(18, U(35)), (20, U(34)), (20, U(31.6)), (17, U(30.6))], CX, CY, 48)
    crown(m, CX, CY, U(17.5), .92)
    # sanefa: painéis creme e azuis com molduras de ouro
    r = ROOF + 1.5
    m['gold'].lathe([(r - 4, U(96)), (r + 2, U(95.4)), (r + 2, U(92)), (r - 6, U(90.6))], CX, CY, 96)
    m['cream'].lathe([(r - 1, U(112)), (r - 1, U(95))], CX, CY, 96)
    for k in range(24):
        a = tau * (k + .5) / 24
        if sin(a) > .2:
            continue
        c, s = cos(a), sin(a)
        P = lambda u, v, d: (CX + (r + d) * c - u * s, CY + (r + d) * s + u * c, U(v))
        m['blue' if k % 2 else 'velvet'].add([P(u, v, .4) for u, v in ((-11, 97.4), (11, 97.4), (11, 110), (-11, 110))], [(0, 1, 2, 3)])
        m['gold'].add([P(u, v, 1.2) for u, v in ((-4.6, 103.7), (0, 98.8), (4.6, 103.7), (0, 108.6))], [(0, 1, 2, 3)])
        for u in (-14.2, 14.2):
            m['gold'].beam(P(u, 97, .8), P(u, 111, .8), .8, .8, 8)
        half = [(-14.6, 112)] + [(-14.6 * cos(pi * i / 10), 112 + 9 * sin(pi * i / 10)) for i in range(11)] + [(14.6, 112)]     # recortes em meia-lua
        m['velvet' if k % 2 else 'cream'].add([P(u, v, -1.4) for u, v in half], [tuple(range(len(half)))])
        for (u, v), (p, q) in zip(half[1:-1], half[2:-1]):
            m['gold'].beam(P(u, v, -1.2), P(p, q, -1.2), .9, .9, 6)
    m['gold'].lathe([(r - 3, U(114)), (r + 1.6, U(113.4)), (r + 1.6, U(110.6)), (r - 3, U(110))], CX, CY, 96)
    # miolo: espelhos com luz quente e colunas de ouro
    m['panel'].lathe([(30, U(186)), (30, U(110))], CX, CY, 12, smooth=False)
    for k in range(12):
        a = tau * (k + .5) / 12
        c, s = cos(a), sin(a)
        if s > .3:
            continue
        P = lambda u, v, d: (CX + (29 + d) * c - u * s, CY + (29 + d) * s + u * c, U(v))
        shape = [(-4.6, 172), (4.6, 172)] + [(4.6 * cos(pi * i / 10), 134 - 7 * sin(pi * i / 10)) for i in range(11)]
        m['gold'].add([P(u * 1.3, 153 + (v - 153) * 1.07, .6) for u, v in shape], [tuple(range(len(shape)))])
        m['mirror'].add([P(u, v, 1.4) for u, v in shape], [tuple(range(len(shape)))])
        b = tau * k / 12
        m['gold'].beam((CX + 30.4 * cos(b), CY + 30.4 * sin(b), U(186)), (CX + 30.4 * cos(b), CY + 30.4 * sin(b), U(110)), 1.4, 1.4, 10)
    # estrado
    d = DECK
    m['gold'].lathe([(d - 6, U(189)), (d + 1, U(188)), (d + 1, U(185)), (0, U(184.4))], CX, CY, 96)
    m['velvet'].lathe([(d - 1, U(204)), (d - 1, U(188))], CX, CY, 96)
    m['gold'].lathe([(d + 2, U(207)), (d + 6, U(206)), (d + 6, U(203)), (d - 2, U(202))], CX, CY, 96)
    m['cream'].lathe([(d + 5, U(330)), (d + 5, U(206))], CX, CY, 96)
    for k in range(30):
        a = tau * (k + .5) / 30
        c, s = cos(a), sin(a)
        if s > .2:
            continue
        P = lambda u, v: (CX + d * c - u * s, CY + d * s + u * c, U(v))
        m['gold'].add([P(-7, 196), P(0, 190.6), P(7, 196), P(0, 201.4)], [(0, 1, 2, 3)])
    # lâmpadas: o jogo acende uma de cada três por vez (life.py lê esta lista)
    bulbs = []
    for k in range(48):
        a = tau * (k + .5) / 48
        for rr, y in ((r + 3.4, 93.8), (r + 3, 112), (d + 7, 204.6)):
            if sin(a) < -.12:
                bulbs.append((CX + rr * cos(a), y, k % 3, 2.5))
    for k in range(24):                                              # costuras do telhado
        a = tau * k / 24
        if sin(a) < -.1:
            for j, (rr, y) in enumerate(((93, 82.6), (70, 71.6), (49, 58.6), (31, 45.4))):
                bulbs.append((CX + rr * 1.01 * cos(a), y, (j + k // 1) % 3, 2.))
    m2 = Mesh()
    for x, y, _, q in bulbs:
        dx = x - CX
        m2.ball((x, CY - sqrt(max(0, 120 ** 2 - dx * dx)) - 6, U(y)), q, 14)
    m2.make('lampada', material('lampada', '#fff2c8', .3, glow='#ffd884', power=.55))
    bpy.data.objects['lampada'].visible_shadow = False
    Path(path).with_name('circus-bulbs.json').write_text(json.dumps(bulbs))
    for n, look in dict(gold=GOLD, velvet=dict(color='#d3142f', rough=.45), gem=dict(color='#2a78ff', rough=.1), cream=dict(color='#fff0d8', rough=.5), panel=dict(color='#7a1f86', rough=.5),
                        mirror=dict(color='#ffd27a', rough=.2, glow='#ffc25a', power=.7), blue=dict(color='#2750d8', rough=.4)).items():
        m[n].make(n, material(n, **look))
    ambient('#b3a6ff', '#ffb09a', .6)
    light('SUN', (-460, -520, 380), (0, 0, 0), '#ffe8c4', 2.5, .06)
    light('SUN', (420, -200, 200), (0, 0, 0), '#ff8fd0', .8, .06)
    shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=32)


def tents(path):
    """Ao longe, as lonas do circo na bruma: gomos em dois tons, bandeira e luz na entrada."""
    reset()
    m = {n: Mesh() for n in ('gold', 'flag')}
    for x, foot, w, h, tones in ((474, 236, 74, 92, ('#c2409c', '#f09ac0')), (742, 236, 84, 108, ('#7a3fc0', '#c99af0')), (372, 240, 60, 66, ('#8a48c8', '#d8a4ea')), (838, 238, 60, 74, ('#d0508e', '#f6a8b8'))):
        z = lambda q: U(foot) + h * q
        turned('lona', [(w, z(.0)), (w, z(.38)), (w * 1.05, z(.42)), (w * .62, z(.60)), (w * .3, z(.78)), (w * .07, z(.95)), (w * .03, z(1.))], x, 900, tones, 20, .03, 1.5, rough=.7)
        for k in range(20):
            a = tau * (k + .5) / 20
            if sin(a) < 0:
                m['gold'].ball((x + w * 1.07 * cos(a), 900 + w * 1.07 * sin(a), z(.41)), 1.9, 10)
        m['gold'].beam((x, 900, z(.98)), (x, 900, z(1.2)), .8, .6, 8)
        m['flag'].add([(x, 899, z(1.2)), (x + 13, 899, z(1.155)), (x, 899, z(1.1))], [(0, 1, 2)])
    m['gold'].make('gold', material('gold', '#fff0b8', .4, glow='#ffd070', power=.9))
    m['flag'].make('flag', material('flag', '#ffc638', .5))
    ambient('#b99cff', '#ff9ac0', .7)
    light('SUN', (-460, -520, 380), (0, 0, 0), '#ffdcc4', 2., .1)
    shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=24)


def balloon(path):
    """Balão real, longe: gomos azuis e creme, saia vermelha e cesto (vira assets/scenes/life-balloon.webp)."""
    def build(m):
        x, z = 128, lambda y: U(y)
        turned('envelope', [(9, z(302)), (15, z(294)), (31, z(274)), (43, z(250)), (44, z(232)), (36, z(212)), (19, z(200)), (1, z(196.5))], x, 0, ('#2f62e6', CREAM), 12, .07, ring=.05)
        turned('saia', [(8.6, z(309)), (9.4, z(302)), (15.8, z(294.5))], x, 0, (RED, GILT), 12, .05)
        for k in range(12):                                          # festão na barriga do balão
            a = tau * k / 12
            for i in range(9):
                p = [(x + 45.5 * cos(a + tau / 12 * q), 45.5 * sin(a + tau / 12 * q), z(243 + 7 * sin(pi * q))) for q in (i / 9, (i + 1) / 9)]
                m['gold'].beam(*p, 1.5, 1.5, 8)
            m['gold'].ball((x + 46 * cos(a), 46 * sin(a), z(243)), 2.4, 12)
        for k in range(6):
            a = tau * (k + .5) / 6
            m['gold'].beam((x + 8 * cos(a), 8 * sin(a), z(309)), (x + 7 * cos(a), 7 * sin(a), z(321)), .6, .6, 6)
        m['wicker'].lathe([(5.4, z(334)), (6.6, z(332)), (7.6, z(321))], x, 0, 20)
        m['gold'].lathe([(7.4, z(322)), (8.6, z(321)), (8.6, z(319.4)), (7, z(319))], x, 0, 24)
        m['gold'].ball((x, 0, z(195)), 2.6, 14)
    moving(path, build, dict(gold=GOLD, wicker=dict(color='#a8622c', rough=.8)), (76, 188, 180, 340), ('#c8b4ff', '#ffb0a8', .7), [((-420, -460, 300), '#ffe6cc', 2.2)])


HEADINGS = 48


def horse(path):
    """Cavalo de carrossel em galope, visto de 48 rumos (uma volta inteira); o rumo 0 olha para a direita."""
    white, mane, red, blue, gold, hoof = '#fffaf2', '#ffb43a', '#e8203a', '#2750d8', GILT, '#5a3a6a'
    c = Clay()
    P = lambda x, y, z: (x, y, z)
    c.tube([P(-5.4, 0, 10.6), P(-1.5, 0, 9.8), P(2.6, 0, 10.2), P(5.2, 0, 11.4)], [3.5, 3.3, 3.4, 3.4], white, 1.6)       # tronco
    c.ball(P(-5.8, 0, 10.8), (3.4, 3.3, 3.6), white, 1.6)
    c.tube([P(5.4, 0, 12.4), P(8.2, 0, 15.6), P(9.4, 0, 19)], [3.2, 2.5, 2.], white, 1.2)                             # pescoço
    c.tube([P(9.2, 0, 19.6), P(11.8, 0, 18.4), P(14.2, 0, 16.2)], [2.2, 1.8, 1.35], white, .8)                          # cabeça baixa, focinho
    for s in (-1, 1):
        c.cone(P(8.6, s * 1.1, 20.8), P(8.4, s * 1.5, 23.4), .75, .22, white, .25)
        c.ball(P(11., s * 1.62, 19.2), .52, '#2a1a3a', .05)
        c.ball(P(14.7, s * .8, 16.2), .28, '#c98a9a', .05)
    for k in range(7):                                                                                                 # crina em mechas
        t = k / 6
        a = (9.6 - 5.6 * t ** 1.3 - .6, 0, 21.6 - 8.4 * t)
        c.tube([a, (a[0] - 2., .5 * (-1) ** k, a[2] - .3), (a[0] - 3.4, .9 * (-1) ** k, a[2] - 2.2)], [1.25, 1.05, .35], mane, .5, n=5)
    c.tube([P(9.8, 0, 21.4), P(11.6, 0, 21.4), P(12.2, 0, 20)], [1., .8, .3], mane, .4, n=5)
    c.tube([P(-8.6, 0, 13), P(-12, 0, 13.8), P(-14, 0, 10.4), P(-15.6, 0, 6.8), P(-17.4, 0, 6)], [1.3, 1.9, 2., 1.5, .4], mane, .8)    # cauda
    legs = [((5.6, 1.8, 9.2), (10.2, 1.9, 8.6), (10.4, 1.9, 4.6)), ((5.2, -1.8, 9.), (9., -1.9, 6.2), (6.2, -1.9, 3.4)),
            ((-6, 1.9, 9), (-9.8, 2., 6.), (-13.2, 2., 3.2)), ((-5.4, -1.9, 9), (-7., -2., 4.8), (-11., -2., 2.4))]
    for h, k, e in legs:
        c.tube([h, k, e], [2.1, 1.25, .95], white, .7, n=8)
        d = np.subtract(e, k) / np.linalg.norm(np.subtract(e, k))
        c.cone(tuple(np.add(e, d * -.3)), tuple(np.add(e, d * 1.4)), 1.05, 1.4, hoof, .1)
        c.cone(tuple(np.add(e, d * -1.2)), tuple(np.add(e, d * -.4)), 1.2, 1.2, gold, .1)
    c.tube([P(-2.8, 0, 13.4), P(0, 0, 12.6), P(3, 0, 13.6)], [1.7, 2.3, 1.5], red, .4)                                    # sela, manta e peitoral
    for s in (-1, 1):
        c.ball(P(-.2, s * 2.7, 10.6), (3.6, 1.1, 3.4), blue, .3)
        c.ball(P(-.2, s * 3.5, 10.6), (1.7, .5, 1.7), gold, .2)
        for k in range(6):
            c.ball(P(-3.2 + 1.2 * k, s * 3.3, 7.7 + .16 * (k - 2.5) ** 2), .55, gold, .1)
    for k in range(9):
        a = pi * k / 8
        c.ball(P(5.8 + 1.9 * sin(a), 3.5 * cos(a), 12.4 - 1.5 * sin(a)), .7, red if k % 2 else gold, .15)
    for a, b in ((P(10.4, 0, 17.4), 1.95), (P(13, 0, 15.6), 1.5)):
        for k in range(10):
            q = tau * k / 10
            c.ball((a[0] + .4 * b * cos(q), b * sin(q) * .98, a[2] + 1.3 + b * .85 * cos(q)), .34, red, .15)
    c.tube([P(9.4, 0, 21.8), P(9.2, 0, 25), P(7.6, 0, 27)], [.8, 1.25, .5], blue, .3, n=6)                               # penacho
    v, f, tone = c.mesh(.24)
    def build(m, k):
        a = -tau * k / HEADINGS
        ca, sa = cos(a), sin(a)
        w = np.stack([v[:, 0] * ca - v[:, 1] * sa, v[:, 0] * sa + v[:, 1] * ca, v[:, 2]], 1)
        painted('cavalo', w, f, tone, rough=.28, coat=.4)
        m['pole'].lathe([(.62, -40), (.62, 60)], 0, 0, 16)
        for z in range(-40, 60, 3):
            m['pole'].lathe([(.6, z), (.95, z + .8), (.6, z + 1.6)], 0, 0, 16)
    strip(path, build, list(range(HEADINGS)), dict(pole=GOLD), (176, 264), 40, (0, -80, 13), (0, 0, 13), ('#cdbcff', '#ffc0a0', .62), [((-46, -52, 38), '#fff0d4', 2.4)], 16)


def frame(path):
    """Mastros torcidos em vermelho e creme com fio de ouro, capitéis com lâmpadas e veludo recolhido no alto."""
    reset()
    f = Frame('gold', 'velvet', 'bulb', 'cream', 'blue')
    a, b, g = (np.array(srgb(c)[:3]) for c in ('#e01b38', '#fff0d6', GILT))
    n, k, top, foot, cx = 150, 900, 330, 1240, 10
    y = np.linspace(foot, top, k)
    A = np.arange(n) / n * tau
    w = (A[None] / tau * 2 + (foot - y)[:, None] / 74) % 2                                    # duas fitas subindo em espiral
    part = w % 1
    r = 34 + 5.2 * np.sin(pi * part) ** .6
    seam = np.minimum(part, 1 - part) < .055
    tone = np.where(seam[..., None], g, np.where((w < 1)[..., None], a, b))
    r = np.where(seam, 36.5, r)
    v = np.stack([cx + r * np.cos(A)[None], r * np.sin(A)[None], (f.H - y)[:, None] + 0 * A[None]], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing='ij')
    f.clay(v, np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], -1).reshape(-1, 4), tone.reshape(-1, 3), rough=.3, coat=.35)
    def ring(y, r=41, h=10):
        f.lathe('gold', cx, 0, [(r - 4, y), (r + 2, y + 1.5), (r + 3.5, y + h / 2), (r + 2, y + h - 1.5), (r - 4, y + h)], 64)
    f.lathe('blue', cx, 0, [(62, 262), (60, 270), (48, 296), (41, 318), (40, 332)], 64)                    # capitel
    f.lathe('gold', cx, 0, [(56, 250), (66, 253), (67, 258), (66, 263), (56, 266)], 64)
    ring(326, 42, 12)
    for q in range(16):                                                                       # folhas de acanto no capitel
        t = -pi / 2 + (q - 7.5) * tau / 16
        rows = []
        for i in range(9):
            u = i / 8
            yy_ = 326 - 58 * u
            rr = np.interp(yy_, [262, 270, 296, 318, 332], [62, 60, 48, 41, 40]) + 1.4 + 7 * u ** 4
            wide = .155 * sin(pi * min(1, .25 + u * .75)) ** .7
            rows += [(cx + rr * cos(t + wide * s), yy_, -rr * sin(t + wide * s) + (1.6 if s == 0 else 0)) for s in (-1, 0, 1)]
        f.put('gold', rows, [(i * 3 + e, i * 3 + e + 1, i * 3 + e + 4, i * 3 + e + 3) for i in range(8) for e in range(2)])
    f.box('cream', -40, 72, 224, 250, -60, 60)
    f.box('gold', -40, 77, 216, 224, -60, 65)
    f.box('gold', -40, 75, 247, 251, -60, 63)
    for x in (4, 26, 48, 66):
        f.ball('bulb', x, 236, 64, 6., 20)
    for yy_ in (560, 790, 1020):                                                              # anéis com lâmpadas
        ring(yy_, 43, 26)
        f.lathe('blue', cx, 0, [(46.5, yy_ + 6), (47.4, yy_ + 13), (46.5, yy_ + 20)], 64)
        for q in range(7):
            t = -pi / 2 + (q - 3) * .36
            f.ball('bulb', cx + 48 * cos(t), yy_ + 13, -48 * sin(t), 4.6, 18)
    ring(1232, 44, 12)
    f.box('velvet', -40, 60, 1244, 1340, -60, 56)
    f.box('gold', -40, 64, 1244, 1252, -60, 60)
    f.box('gold', -40, 66, 1306, 1314, -60, 62)
    f.poly('gold', [(24, 1258), (42, 1279), (24, 1300), (6, 1279)], 55, 59)
    f.poly('blue', [(24, 1265), (36, 1279), (24, 1293), (12, 1279)], 58, 61)
    # veludo: cortina recolhida no canto, presa por cordão, com franja de ouro
    N, M = 90, 60
    def cloth(points, fold, depth, z, seed):
        """Pano entre duas curvas (de dentro e de fora), com pregas que nascem na presilha."""
        rows = []
        for j in range(M + 1):
            t = j / M
            for i in range(N + 1):
                q = i / N
                (x0, y0), (x1, y1) = points(q, 0), points(q, 1)
                sag = 26 * sin(pi * q) * t
                x, y_ = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + sag
                u = t * fold + seed
                rows.append((x, y_, z + depth * (.35 + .65 * sin(pi * min(1, q * 1.05))) * abs(sin(u * pi)) ** .55))
        f.put('velvet', rows, [(j * (N + 1) + i, j * (N + 1) + i + 1, (j + 1) * (N + 1) + i + 1, (j + 1) * (N + 1) + i) for j in range(M) for i in range(N)])
        edge = [rows[M * (N + 1) + i] for i in range(N + 1)]
        for p, q in zip(edge, edge[1:]):
            f.beam('gold', p, q, 2.4, 2.4, 8)
        for i in range(0, N + 1, 1):
            p = edge[i]
            f.beam('gold', p, (p[0], p[1] + 9, p[2]), 1., 1.4, 6)
    # do presilho (52,196) o pano sobe em leque até a borda de cima
    cloth(lambda q, t: ((-24 + (250 - 0) * (1 - q) ** 1.25 * t * .92 + 26 * (1 - q) * (1 - t) - 0, -26 + (212 if t == 0 else 196) * q ** (.95 if t else 1.) + (0 if t == 0 else 0))), 7, 15, 74, 0)
    for s in (0,):
        for q in range(3):
            f.beam('gold', (-30, 172 + q * 6, 92), (22 + q * 2, 176 + q * 6, 94), 3.4, 3.4, 10)
        f.ball('gold', 20, 186, 100, 9.5, 24)
        f.lathe('gold', 20, 100, [(3, 194), (8, 200), (8.6, 206), (6.4, 210)], 24)
        for q in range(14):
            t = tau * q / 14
            f.beam('gold', (20 + 6 * cos(t), 208, 100 + 6 * sin(t)), (20 + 10 * cos(t), 240, 100 + 10 * sin(t)), 1.8, 1.5, 6)
    f.shoot(path, dict(gold=GOLD, velvet=dict(color='#cf1230', rough=.55, mottle=.15, second='#9c0c2c', scale=.06), bulb=dict(color='#fff2c8', rough=.3, glow='#ffd070', power=1.),
                       cream=dict(color='#fff0d8', rough=.5), blue=dict(color='#2346c8', rough=.35)),
            sky=('#b9a6ff', '#ffab92', .58), sun=('#ffe6c4', 1.5))
