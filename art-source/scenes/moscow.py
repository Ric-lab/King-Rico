from clay import *
from kit import *

U = lambda y: 1823 - y
ONION = [(.70, 0), (.80, .05), (.93, .15), (1., .29), (.985, .42), (.90, .56), (.74, .70), (.53, .83), (.33, .95), (.17, 1.07), (.07, 1.2), (.03, 1.34)]


def onion(x, y, z, r, tall, style, colors, count=16, turn=1.):
    """Cúpula em cebola com relevo: gomos torcidos, ziguezague, pontas de diamante ou escamas."""
    n, k = 240, 150
    a, b = (np.array(srgb(c)[:3]) for c in colors[:2])
    c3 = np.array(srgb(colors[2] if len(colors) > 2 else colors[1])[:3])
    h = np.linspace(0, 1.34, k)
    rad = np.interp(h, [q[1] for q in ONION], [q[0] for q in ONION])
    rad = np.convolve(np.pad(rad, 4, 'edge'), np.ones(9) / 9, 'valid')
    H_, A = np.meshgrid(h, np.arange(n) / n * tau, indexing='ij')
    R = rad[:, None].repeat(n, 1)
    s = np.clip(H_ / 1.1, 0, 1)
    if style == 'swirl':                                             # gomos em espiral
        w = (A * count / tau + turn * s * 3.1) % 1
        up, t = .085 * np.sin(pi * w) ** .6, ((A * count / tau + turn * s * 3.1) % 2 < 1).astype(float)
        edge = np.clip(1 - np.minimum(w, 1 - w) * 14, 0, 1)
        tone = a * (1 - t[..., None]) + b * t[..., None]
        tone = tone * (1 - .35 * edge[..., None])
    elif style == 'zigzag':
        w = s * 9 + .62 * np.abs((A * count / tau) % 1 * 2 - 1)
        t = (w % 2 < 1).astype(float)
        up = .05 * np.sin(pi * (w % 1)) ** .6
        tone = a * (1 - t[..., None]) + b * t[..., None]
    elif style == 'diamond':                                         # abacaxi: pirâmides em xadrez
        p, q = (A * count / tau + s * 7) % 1, (A * count / tau - s * 7) % 1
        up = .17 * (1 - np.maximum(np.abs(p - .5), np.abs(q - .5)) * 2)
        t = (np.floor(A * count / tau + s * 7) + np.floor(A * count / tau - s * 7)) % 2
        tone = a * (1 - t[..., None]) + b * t[..., None]
    else:                                                            # gomos retos
        w = (A * count / tau) % 1
        up, t = .07 * np.sin(pi * w) ** .6, ((A * count / tau) % 2 < 1).astype(float)
        tone = a * (1 - t[..., None]) + b * t[..., None]
    fade = np.clip((1.12 - H_) / .2, 0, 1) * np.clip(H_ / .06, .3, 1)
    R = R * (1 + up * fade)
    tone = tone * fade[..., None] + c3 * (1 - np.clip((1.12 - H_) / .12, 0, 1))[..., None] + tone * (np.clip((1.12 - H_) / .12, 0, 1) - fade).clip(0)[..., None]
    v = np.stack([x + r * R * np.cos(A), y + r * R * np.sin(A), z + tall / 1.34 * H_], -1).reshape(-1, 3)
    i, j = np.meshgrid(np.arange(k - 1), np.arange(n), indexing='ij')
    f = np.stack([i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j], -1).reshape(-1, 4)
    painted('cupula', v, f, tone.reshape(-1, 3), rough=.3, coat=.3)


def monument(path, on=True):
    """Catedral de São Basílio de frente: torre em tenda no meio e oito cúpulas, cada uma de um jeito."""
    domes = []
    def build(m):
        def arcs(name, x, y, r, z, w, count, half=True, deep=2., thick=1.6):
            """Coroa de arquinhos (kokoshnik) em volta de um tambor."""
            for k in range(count):
                a = tau * (k + .5) / count
                if sin(a) > .35:
                    continue
                c, s = cos(a), sin(a)
                pts = [(w * cos(pi * i / 14), w * 1.12 * sin(pi * i / 14)) for i in range(15)]
                for q, zz, nm in ((1., 0., name), (.62, .8, 'red')):
                    ring = [(x + (r + deep * (.6 + zz * .5)) * c - u * q * s, y + (r + deep * (.6 + zz * .5)) * s + u * q * c, z + v * q) for u, v in pts]
                    m[nm].add(ring, [tuple(range(15))])
        def drum(x, y, r, foot, top, windows=8, trim='white', body='red'):
            """Tambor de tijolo com frisos brancos, janelas em arco e coroa de arquinhos."""
            z0, z1 = U(foot), U(top)
            m[body].lathe([(r, z0), (r, z1)], x, y, 48)
            for h, g in ((0, 1.09), (.16, 1.05), (.80, 1.06), (.93, 1.12)):
                h0 = z0 + (z1 - z0) * h
                m[trim].lathe([(r, h0), (r * g, h0 + .8), (r * g, h0 + 2.6), (r, h0 + 3.4)], x, y, 48)
            tall = (z1 - z0) * .5
            for k in range(windows):
                a = tau * (k + .5) / windows - pi / 2 - tau / windows / 2 * (windows % 2 == 0)
                c, s = cos(a), sin(a)
                if s > .3:
                    continue
                w = r * .21
                shape = [(-w, 0), (w, 0)] + [(w * cos(pi * i / 8), tall * .74 + w * sin(pi * i / 8)) for i in range(9)]
                for q, d, nm in ((1.5, .5, trim), (1., 1.1, 'lit')):
                    m[nm].add([(x + (r + d) * c - u * q * s, y + (r + d) * s + u * q * c, z0 + (z1 - z0) * .23 + (v if q == 1 else v * 1.1 - .8)) for u, v in shape], [tuple(range(len(shape)))])
            arcs(trim, x, y, r, z1 - 1, r * .24, 14)
        def cross(x, y, z, s):
            m['gold'].ball((x, y, z + 1.2 * s), 1.7 * s, 12)
            m['gold'].beam((x, y, z), (x, y, z + 11 * s), .6 * s, .5 * s, 8)
            m['gold'].beam((x - 2.9 * s, y, z + 7 * s), (x + 2.9 * s, y, z + 7 * s), .5 * s, .5 * s, 8)
            m['gold'].beam((x - 1.5 * s, y, z + 9.2 * s), (x + 1.5 * s, y, z + 9.2 * s), .45 * s, .45 * s, 8)
        cx, cy = 590, 300
        m['red'].box(cx - 116, cx + 116, cy - 70, cy + 90, U(330), U(196))            # corpo com galeria de arcos
        m['white'].box(cx - 119, cx + 119, cy - 73, cy + 90, U(198), U(193))
        m['white'].box(cx - 118, cx + 118, cy - 72, cy + 90, U(226), U(222))
        for k in range(11):
            x = cx - 105 + 21 * k
            for q, d, nm in ((1.28, 71.5, 'white'), (1., 72.4, 'lit' if k % 2 else 'deep')):
                w, z = 7.4 * q, U(221)
                pts = [(x - w, z), (x + w, z)] + [(x + w * cos(pi * i / 12), z + 12 + w * sin(pi * i / 12)) for i in range(13)]
                m[nm].add([(u, cy - d, v) for u, v in pts], [tuple(range(len(pts)))])
        # torre do meio, em tenda oitavada
        drum(cx, cy + 10, 31, 200, 128, 8)
        m['white'].lathe([(33, U(128)), (36, U(126)), (36, U(122)), (31, U(120))], cx, cy + 10, 8, smooth=False)
        arcs('white', cx, cy + 10, 30, U(123), 8.6, 12, deep=3)
        arcs('white', cx, cy + 10, 25, U(113), 7.4, 12, deep=3)
        m['tent'].lathe([(26, U(118)), (22, U(104)), (8.4, U(52)), (7.6, U(50))], cx, cy + 10, 8, smooth=False)
        for k in range(8):                                           # nervuras de ouro da tenda
            a = tau * k / 8
            m['gold'].beam((cx + 26 * cos(a), cy + 10 + 26 * sin(a), U(118)), (cx + 8 * cos(a), cy + 10 + 8 * sin(a), U(50)), 1.1, .8, 8)
            for q, t in ((.25, .9), (.55, .8)):
                b = a + tau / 16
                rr = (26 - 18 * q) * cos(tau / 16) + .8
                z = U(118) + 68 * q
                m['lit'].ball((cx + rr * cos(b), cy + 10 + rr * sin(b), z), 2.1 * t, 10)
        m['white'].lathe([(8, U(52)), (9.4, U(51)), (9.4, U(48)), (7, U(47)), (7, U(40)), (8.4, U(39)), (6, U(37))], cx, cy + 10, 24)
        domes.append((cx, cy + 10, U(38), 9.6, 19, 'plain', ('#ffc92e', '#ffb01a', '#ffd84a'), 12))
        cross(cx, cy + 10, U(20), .75)
        # quatro cúpulas grandes nos eixos e quatro menores nas diagonais
        for x, y, r, foot, top, size, style, cores, count, turn in (
                (cx - 84, cy + 20, 17.5, 200, 124, 23.5, 'swirl', ('#e3262e', '#fff3dc', '#ffc92e'), 14, 1),
                (cx + 84, cy + 20, 17.5, 200, 124, 23.5, 'swirl', ('#1668d8', '#f4f8ff', '#ffc92e'), 14, -1),
                (cx - 47, cy + 34, 14, 190, 104, 18.5, 'zigzag', ('#12a06c', '#ffd23f', '#ffc92e'), 10, 1),
                (cx + 47, cy + 34, 14, 190, 104, 18.5, 'diamond', ('#e84a2a', '#ffb42a', '#ffc92e'), 9, 1),
                (cx - 38, cy - 46, 16, 216, 156, 21.5, 'diamond', ('#1aa8a0', '#ffd23f', '#ffc92e'), 10, 1),
                (cx + 38, cy - 46, 16, 216, 156, 21.5, 'zigzag', ('#d8246c', '#ffe4c0', '#ffc92e'), 11, 1)):
            drum(x, y, r, foot, top)
            m['white'].lathe([(r * .86, U(top)), (r * .92, U(top) + 1.5), (r * .74, U(top) + 5)], x, y, 32)
            domes.append((x, y, U(top) + 4, size, size * 2.05, style, cores, count, turn))
            cross(x, y, U(top) + 3 + size * 1.92, .82 * size / 23)
        for s in (-1, 1):                                            # escadarias cobertas nas pontas
            x = cx + s * 106
            m['red'].box(x - 15, x + 15, cy - 88, cy - 40, U(330), U(190))
            m['white'].box(x - 17, x + 17, cy - 90, cy - 40, U(192), U(187))
            m['tent'].lathe([(22, U(188)), (3, U(150)), (.4, U(146))], x, cy - 66, 4, smooth=False)
            m['gold'].ball((x, cy - 66, U(145)), 2.4, 12)
            m['lit'].add([(x + u, cy - 88.6, U(222) + v) for u, v in [(-7, 0), (7, 0)] + [(7 * cos(pi * i / 12), 15 + 7 * sin(pi * i / 12)) for i in range(13)]], [tuple(range(15))])
    reset()
    looks = dict(red=dict(color='#d5533a', rough=.7, second='#b8402f', brick=(9, 4.2), joint='#e9a888'), white=dict(color='#fff8ee', rough=.5), gold=GOLD, tent=dict(color='#c8402e', rough=.5), deep=dict(color='#8a2a3a', rough=.8),
                 lit=dict(color='#5a2c08', rough=.6, glow='#ffc24e', power=1.15) if on else dict(color='#4a2a5c', rough=.35))
    m = {n: Mesh() for n in looks}
    build(m)
    for n, look in looks.items():
        if m[n].v:
            m[n].make(n, material(n, **look))
    for d in domes:
        onion(*d)
    ambient('#a9b4ff', '#ffc0d8', .6)
    light('SUN', (-420, -520, 420), (0, 0, 0), '#ffe6c4', 2.5, .06)
    light('SUN', (420, -160, 200), (0, 0, 0), '#ff9ac8', .9, .06)
    shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=32)


def monument_off(path):
    monument(path, False)


BELLS = (92, 128, 164)                                               # onde cada sino pende, no quadro


def belfry(path):
    """Campanário de parede (zvonnitsa), longe, no alto da esquerda: três arcos abertos com um sino em cada."""
    def build(m):
        left, right, top, sill, foot = 71, 185, 238, 300, 400
        def comb(half, spring, crown_):
            out = [(left, U(sill)), (left, U(top)), (right, U(top)), (right, U(sill))]
            for x in reversed(BELLS):
                out += [(x + half, U(sill))] + [(x + half * cos(pi * i / 16), U(spring - crown_ * sin(pi * i / 16))) for i in range(17)] + [(x - half, U(sill))]
            return out[::-1]
        m['white'].prism(comb(13, 264, 13), -8, 10)
        m['white'].box(left, right, -8, 10, U(foot), U(sill))
        m['trim'].box(left - 3, right + 3, -12, 10, U(sill + 5), U(sill))
        m['trim'].box(left - 4, right + 4, -13, 12, U(top), U(top - 5))
        m['snow'].box(left - 5, right + 5, -14, 13, U(top - 5), U(top - 8.4), .97)
        m['snow'].box(left - 4, right + 4, -13, 10, U(sill), U(sill - 1.8))
        for x in BELLS:
            for r, name, y in ((16.4, 'trim', -10), (14.6, 'red', -11)):
                pts = [(x + r * cos(pi * i / 24), U(264 - r * sin(pi * i / 24))) for i in range(25)]
                for a, b in zip(pts, pts[1:]):
                    m[name].beam((a[0], y, a[1]), (b[0], y, b[1]), 1.5, 1.5, 8)
            m['wood'].beam((x - 13, 2, U(255)), (x + 13, 2, U(255)), 1.5, 1.5, 8)
        for x in (left + 4, 110, 146, right - 4):                    # colunas com anéis
            m['trim'].lathe([(3.6, U(sill)), (3.6, U(264))], x, -9, 16)
            for y in (296, 281, 266):
                m['red'].lathe([(3.4, U(y + 2)), (4.8, U(y)), (3.4, U(y - 2))], x, -9, 16)
        for k in range(5):
            x = 82 + 23 * k
            m['green'].box(x - 7, x + 7, -10, -7.6, U(330), U(312))
        for x, r, drum in ((BELLS[0], 9.4, 7), (BELLS[2], 9.4, 7), (BELLS[1], 13.4, 11)):       # cúpulas douradas
            m['white'].lathe([(r * .72, U(top - 5)), (r * .72, U(top - 5 - drum))], x, 0, 24)
            m['trim'].lathe([(r * .7, U(top - 3 - drum)), (r * .9, U(top - 4 - drum)), (r * .7, U(top - 6 - drum))], x, 0, 24)
            onion(x, 0, U(top - 5 - drum), r, r * 2.1, 'plain', ('#ffc22e', '#ff9f1a', '#ffd866'), 12)
            m['gold'].ball((x, 0, U(top - 5 - drum - r * 2.15)), r * .13 + .5, 10)
    flat(path, build, dict(white=dict(color='#fff2ea', rough=.75), trim=dict(color='#ffffff', rough=.7), snow=dict(color='#ffffff', rough=.9, glow='#dfe6ff', power=.15), red=dict(color='#d8303c', rough=.5),
                           green=dict(color='#1f9a78', rough=.5), wood=dict(color='#7a4a34', rough=.8), gold=GOLD),
         ('#c4d0ff', '#ffd0da', .68), [((-420, -420, 300), '#fff0dc', 1.9)], 24)


def bell(path):
    """Um sino de bronze, pendurado pelo alto do recorte (vira assets/scenes/life-bell.webp)."""
    def build(m):
        x = BELLS[1]
        m['gold'].lathe([(9.6, U(284)), (10.4, U(283)), (9.2, U(280)), (7.4, U(274)), (6.4, U(266)), (5.4, U(262)), (2.4, U(260)), (.1, U(259.6))], x, 0, 40)
        for y in (280.6, 265):
            r = 9.7 if y > 270 else 6.6
            m['dark'].lathe([(r - .6, U(y + 1)), (r + .5, U(y)), (r - .6, U(y - 1))], x, 0, 40)
        m['dark'].beam((x, 0, U(254)), (x, 0, U(261)), 1.5, 1.7, 10)
        m['dark'].ball((x, 0, U(285.4)), 2.5, 14)
    x = BELLS[1]
    moving(path, build, dict(gold=GOLD, dark=dict(color='#a8641c', rough=.4, metal=.6)), (x - 13, 254, x + 13, 290), ('#c4d0ff', '#ffd0da', .8), [((-420, -420, 300), '#fff0dc', 2.2)], 4)


def frame(path, on=True):
    """Torres de tijolo do Kremlin com janelas em arco e neve nas cornijas; galhos de pinheiro nevados nos cantos."""
    reset()
    f = Frame('brick', 'white', 'gold', 'lit', 'bar', 'fir', 'fir2', 'bark', 'berry')
    f.box('brick', -40, 50, 190, 1330, -60, 0)
    snow = []                                                        # (x0, x1, y, altura, frente)
    def ledge(y, reach, h=9, depth=10):
        f.box('white', -40, reach, y, y + h, -60, depth)
        f.box('white', -40, reach - 4, y + h, y + h + 5, -60, depth - 4)
        snow.append((-40, reach, y, 7, depth))
    arc = lambda cx, w, top, foot, g=0.: [(cx - w - g, foot + g), (cx - w - g, top + w)] + [(cx - (w + g) * cos(pi * i / 14), top + w - (w + g) * sin(pi * i / 14)) for i in range(1, 14)] + [(cx + w + g, top + w), (cx + w + g, foot + g)]
    for k in range(5):
        y = 236 + 205 * k
        if k:
            ledge(y - 22, 60)
        f.poly('white', arc(22, 17, y + 16, y + 142, 7), -4, 6)
        f.poly('lit', arc(22, 17, y + 16, y + 142), 4, 7.5)
        f.box('bar', 20.4, 23.6, y + 16, y + 142, 6, 10)
        for q in (50, 80, 110):
            f.box('bar', 5, 39, y + q, y + q + 3, 6, 10)
        f.box('white', -4, 48, y + 144, y + 151, -4, 14)
        snow.append((-4, 48, y + 144, 5, 14))
        f.poly('white', [(22, y - 8), (30, y), (22, y + 8), (14, y)], -4, 5)
        f.poly('gold', [(22, y - 4.5), (26.5, y), (22, y + 4.5), (17.5, y)], 4, 8)
    for k, x in enumerate((56, 64, 72)):                              # parapeito com ameias em rabo de andorinha
        f.box('white', -40, x, 214 - k * 9, 223 - k * 9, -60, 6 + k * 7)
    f.box('brick', -40, 74, 176, 197, -60, 24)
    f.box('white', -40, 77, 170, 177, -60, 28)
    for x in (-6, 44):
        f.poly('brick', [(x, 172), (x, 128), (x + 13, 143), (x + 26, 128), (x + 26, 172)], -6, 24)
        for a, b in (((x - 1.5, 126), (x + 13, 142)), ((x + 27.5, 126), (x + 13, 142))):
            f.beam('white', (*a, 10), (*b, 10), 3.2, 3.2, 8)
    ledge(1250, 64, 12, 20)
    f.box('brick', -40, 66, 1267, 1342, -60, 22)
    f.box('gold', -40, 69, 1288, 1293, -60, 26)
    c = Clay()                                                       # neve fofa em cima de tudo que é plano
    rnd = random.Random(4)
    for x0, x1, y, h, z in snow:
        x = max(x0, -12)
        while x < x1 - 3:
            r = h * rnd.uniform(.8, 1.15)
            c.ball((x, -z + 5, f.H - y + r * .1), (r * 1.7, 9, r * .8), '#ffffff', 5)
            x += r * 1.35
    f.clay(*c.mesh(1.2), rough=.6, coat=0.)
    c = Clay()
    rnd = random.Random(9)
    def bough(a, b, droop, size, z, right):
        """Galho: agulhas dos dois lados e neve por cima."""
        n = 26
        pts = [Vector((a[0] + (b[0] - a[0]) * t, 0, a[1] + (b[1] - a[1]) * t + droop * t * t)) for t in (i / n for i in range(n + 1))]
        for i, (p, q) in enumerate(zip(pts, pts[1:])):
            f.beam('bark', (p.x, p.z, z), (q.x, q.z, z), 2.6 * (1 - i / n) + .8, None, 6)
            d = (q - p).normalized()
            w = Vector((-d.z, 0, d.x))
            for s in (-1, 1):
                for _ in range(5):
                    o = p + (q - p) * rnd.random()
                    long = size * (1 - .55 * i / n) * rnd.uniform(.8, 1.15)
                    tip = o + d * long * rnd.uniform(.55, .95) + w * s * long * rnd.uniform(.5, .85) + Vector((0, 0, long * .1))
                    f.beam('fir' if rnd.random() < .6 else 'fir2', (o.x, o.z, z + rnd.uniform(-4, 5)), (tip.x, tip.z, z + rnd.uniform(-5, 7)), 1.5, .4, 5)
            if i % 2 == 0 and i < n - 1:
                r = 6.2 * (1 - .5 * i / n) * rnd.uniform(.8, 1.2)
                c.ball((p.x, -z - 4, f.H - p.z + 3), (r * 1.25, r, r * .62), '#ffffff', 3.5)
    for a, b, droop, size, z in (((-20, 62), (150, 26), 42, 24, 40), ((-20, 20), (196, -10), 40, 24, 52), ((-20, 100), (92, 88), 46, 22, 46), ((-20, -10), (120, 40), 44, 24, 60), ((-10, 40), (70, 120), 34, 21, 64)):
        bough(a, b, droop, size, z, True)
    f.clay(*c.mesh(1.2), rough=.6, coat=0.)
    for x, y in ((66, 60), (78, 66), (70, 73), (128, 44), (139, 50), (30, 112), (41, 118), (32, 124)):
        f.ball('berry', x, y, 74, 5.6, 16)
    f.shoot(path, dict(brick=dict(color='#cf5040', rough=.75, second='#b23c34', brick=(27, 12), joint='#e6a08c'), white=dict(color='#fff6ec', rough=.55), gold=GOLD, bar=dict(color='#fff6ec', rough=.5),
                       lit=dict(color='#ffc25a', rough=.4, glow='#ffab3a', power=1.) if on else dict(color='#53407e', rough=.2, glow='#5a48a0', power=.12),
                       fir=dict(color='#1f8a5c', rough=.55), fir2=dict(color='#0f6a58', rough=.55), bark=dict(color='#6a4030', rough=.8), berry=dict(color='#e8202e', rough=.2)),
            sky=('#b4beff', '#ffbcd4', .6), sun=('#fff0e0', 1.45))


def frame_off(path):
    frame(path, False)
