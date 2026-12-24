from kit import *


def arch(w, h, spring=.52, n=14, x=0., z=0.):
    """Contorno de arco ogival (anti-horário), com base em z."""
    side = [(w * (1 - (k / n) ** 1.9) if k else w, h * spring + h * (1 - spring) * sin(pi / 2 * k / n) ** 1.15) for k in range(n + 1)]
    return [(x - w, z), (x + w, z)] + [(x + a, z + b) for a, b in side] + [(x - a, z + b) for a, b in side[-2::-1]]


ONION = [(.80, 0), (.90, .08), (.985, .2), (1, .34), (.965, .5), (.86, .68), (.68, .85), (.46, 1.0), (.26, 1.12), (.12, 1.22), (.05, 1.32)]


def palace(white, shade, inlay, gold):
    """Taj Mahal em metros: cúpula, pavilhões, portais e quatro minaretes."""
    white.box(-48, 48, -48, 48, -7, 0)
    white.box(-49, 49, -49, 49, -1, .4)
    c = 27                                                            # corpo com cantos cortados
    k = 18
    outline = [(-k, -c), (k, -c), (c, -k), (c, k), (k, c), (-k, c), (-c, k), (-c, -k)]
    white.add([(x, y, z) for z in (0, 23) for x, y in outline], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [tuple(range(8, 16))])
    white.add([(x * 1.02, y * 1.02, z) for z in (22.6, 24.4) for x, y in outline], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [tuple(range(8, 16))])
    def niche(x, y0, w, h, z=.6, turn=0):
        """Portal: moldura branca, faixa bordada e nicho escuro em arco."""
        parts = [Mesh() for _ in range(3)]
        parts[0].box(x - w * 1.34, x + w * 1.34, y0 - .7, y0 + 1, z - .6, z + h * 1.2)
        parts[2].prism([(x - w * 1.22, z), (x + w * 1.22, z), (x + w * 1.22, z + h * 1.13), (x - w * 1.22, z + h * 1.13)], y0 - .95, y0 - .6)
        parts[0].prism([(x - w * 1.12, z), (x + w * 1.12, z), (x + w * 1.12, z + h * 1.07), (x - w * 1.12, z + h * 1.07)], y0 - 1.1, y0 - .6)
        parts[1].prism(arch(w * .93, h, x=x, z=z), y0 - 1.25, y0 - .6)
        a = turn
        for src, dst in zip(parts, (white, shade, inlay)):
            dst.add([(p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2]) for p in src.v], src.f)
    for t in (0, pi / 2, -pi / 2):
        white.box(*((-10.5, 10.5, -c - 1.6, -c + 2, 0, 29) if t == 0 else (c - 2, c + 1.6, -10.5, 10.5, 0, 29) if t > 0 else (-c - 1.6, -c + 2, -10.5, 10.5, 0, 29)))
        niche(0, -c - 1.7, 7.2, 21, turn=t)
        for s in (-1, 1):
            for z in (.6, 12):
                niche(s * 14.6, -c - .1, 2.6, 8.4, z, t)
    for t in (pi / 4, -pi / 4, 3 * pi / 4, -3 * pi / 4):
        for z in (.6, 12):
            niche(0, -(c + k) / sqrt(2) - .1, 3.2, 8.4, z, t)
    for sx in (-1, 1):                                                # pináculos nos cantos dos portais
        for sy in (-1, 1):
            for a, b in ((10.5, c + 1.2), (c + 1.2, 10.5), (k, c), (c, k)):
                white.beam((sx * a, sy * b, 0), (sx * a, sy * b, 30), .62, .5, 10)
                gold.lathe([(.05, 0), (.7, .8), (.3, 1.8), (.02, 3)], sx * a, sy * b, 10, z=30)
    white.lathe([(13.2, 23), (13.2, 33), (13.9, 33.6), (13.9, 34.6), (13, 35)], sides=72)
    inlay.lathe([(13.35, 30), (13.35, 32)], sides=72)
    white.lathe([(r * 16.6, 35 + h * 20.5) for r, h in ONION], sides=80)
    gold.lathe([(3.4, 59.6), (2.6, 60.6), (1, 61.6), (.5, 63), (1.5, 64.2), (.5, 65.4), (.9, 66.6), (.1, 71)], sides=20)
    def pavilion(x, y, z, s):
        for i in range(8):
            a = tau * (i + .5) / 8
            white.beam((x + 3.7 * s * cos(a), y + 3.7 * s * sin(a), z), (x + 3.7 * s * cos(a), y + 3.7 * s * sin(a), z + 5.6 * s), .42 * s, .42 * s, 8)
        white.lathe([(4.4 * s, 0), (4.4 * s, .7 * s)], x, y, 24, z=z)
        white.lathe([(5.2 * s, 5.4 * s), (4.6 * s, 6.2 * s), (4 * s, 6.4 * s)], x, y, 24, z=z)
        white.lathe([(r * 4.4 * s, 6.3 * s + h * 5 * s) for r, h in ONION], x, y, 28, z=z)
        gold.lathe([(.6 * s, 0), (.2 * s, 1 * s), (.4 * s, 1.7 * s), (.02, 3 * s)], x, y, 10, z=z + 12.6 * s)
    for sx in (-1, 1):
        for sy in (-1, 1):
            pavilion(sx * 17.2, sy * 17.2, 24.2, 1.05)
            x, y = sx * 44, sy * 44
            white.lathe([(3.3, 0), (2.7, 36)], x, y, 28)
            for z in (11, 22, 34):
                white.lathe([(2.8, z - 1), (4.1, z), (4.1, z + .9), (2.7, z + 1)], x, y, 28)
            pavilion(x, y, 35, .66)


def dome_house(red, white, dark, gold, x, y, z, s, turn=0.):
    """Portão de arenito com nichos e três cúpulas brancas, como as construções vermelhas dos lados do Taj."""
    put = lambda m, src: m.add([(x + (p[0] * cos(turn) - p[1] * sin(turn)) * s, y + (p[0] * sin(turn) + p[1] * cos(turn)) * s, z + p[2] * s) for p in src.v], src.f, True if src is domes else False)
    body, trim, hole, domes, tips = (Mesh() for _ in range(5))
    body.box(-19, 19, -8, 8, 0, 15)
    body.box(-7.6, 7.6, -9.6, 8, 0, 20)
    trim.box(-19.6, 19.6, -8.6, 8.6, 14.4, 15.8)
    trim.box(-8.2, 8.2, -10.2, 8.6, 19.4, 20.8)
    for cx, w, h, y0 in ((0, 4.9, 15.5, -9.6), (-13.2, 3.2, 10.4, -8), (13.2, 3.2, 10.4, -8)):
        trim.prism([(cx - w * 1.24, .4), (cx + w * 1.24, .4), (cx + w * 1.24, h * 1.13), (cx - w * 1.24, h * 1.13)], y0 - .35, y0)
        body.prism([(cx - w * 1.12, .4), (cx + w * 1.12, .4), (cx + w * 1.12, h * 1.07), (cx - w * 1.12, h * 1.07)], y0 - .6, y0)
        hole.prism(arch(w * .9, h, x=cx, z=.4), y0 - .8, y0)
    for cx, cz, r in ((0, 20.8, 5.4), (-13, 15.8, 4.1), (13, 15.8, 4.1)):
        domes.lathe([(r * .8, 0), (r * .8, r * .35), (r * .92, r * .38)] + [(q * r, r * .38 + h * r * 1.2) for q, h in ONION], cx, 0, 32, z=cz)
        tips.lathe([(r * .16, 0), (r * .05, r * .25), (r * .1, r * .42), (.02, r * .75)], cx, 0, 10, z=cz + r * 1.9)
    for m, src in ((red, body), (white, trim), (dark, hole), (white, domes), (gold, tips)):
        put(m, src)


def land(path):
    """O palácio inteiro no fim do jardim, com espelho d'água, alamedas, portão vermelho e o rio atrás."""
    reset()
    view = Land((-68, -335, 34), 790, 100)
    white, shade, inlay, gold, red, dark, leaf, deep, lawn, water, path_, bloom, trunk, frond, far, river = (Mesh() for _ in range(16))
    palace(white, shade, inlay, gold)
    red.box(-74, 74, -66, 60, -15, -7)
    white.box(-75, 75, -67, 61, -8, -6.8)
    for i in range(29):
        dark.prism(arch(1.9, 5, x=-70 + i * 5, z=-14), -66.5, -65.8)
    flat_ = lambda m, x0, x1, y0, y1, z: m.box(x0, x1, y0, y1, z - .5, z)
    flat_(lawn, -900, 900, -330, 90, -15)
    flat_(river, -1500, 1500, 90, 420, -15.2)
    flat_(path_, -17, 17, -330, -66, -14.7)
    flat_(water, -6, 6, -322, -72, -14.2)
    for s in (-1, 1):
        flat_(white, *sorted((s * 6, s * 8)), -323, -71, -13.8)
        flat_(path_, *sorted((s * 74, s * 84)), -330, -66, -14.7)
    for y in (-130, -205, -270):
        flat_(path_, -420, 420, y - 4, y + 4, -14.6)
    flat_(white, -8, 8, -73, -71, -13.8)
    rnd = random.Random(5)
    def cypress(x, y, h):
        leaf.lathe([(.03 * h, 0), (.15 * h, .1 * h), (.185 * h, .28 * h), (.14 * h, .58 * h), (.07 * h, .84 * h), (.003, h)], x, y, 14, z=-15)
    for s in (-1, 1):
        for k in range(15):
            cypress(s * 13, -76 - k * 15.5, 11)
            for q in (0, 1):
                bloom.ball((s * (20.5 + q * 2.4), -80 - k * 15.5 + q * 5, -14.2), 1.5, 8)
        for k in range(9):
            cypress(s * 80, -74 - k * 23, 15)
    for _ in range(150):                                              # arvoredo redondo dos lados
        x, y = rnd.choice((-1, 1)) * rnd.uniform(94, 330), rnd.uniform(-190, 60)
        if abs(x + 128) < 34 and y < -110:
            continue
        r = rnd.uniform(5, 9)
        for _ in range(4):
            deep.ball((x + rnd.uniform(-1, 1) * r * .7, y + rnd.uniform(-1, 1) * r * .7, -15 + r * rnd.uniform(.8, 1.5)), r * rnd.uniform(.6, .85), 10)
    dome_house(red, white, dark, gold, view.x(136, 134), view.y(134), -15, .8, -.2)
    dome_house(red, white, dark, gold, 158, -10, -15, 1.5, .1)
    dome_house(red, white, dark, gold, -158, -10, -15, 1.5, -.1)
    for px, d, h, s in ((72, 168, 25, 3), (212, 150, 22, 5), (800, 150, 26, 4), (770, 118, 22, 8), (840, 104, 22, 2)):
        palm(trunk, frond, view.x(px, d), view.y(d), -15, h, s, wide=.95)
    n = 90                                                            # margem do outro lado do rio e serras baixas
    far.add([(-1500 + 3000 * i / n, 420 + 700 * j, -15 + j * (34 + 26 * noise.noise(Vector((i / 7, 3, 1))) + 12 * noise.noise(Vector((i / 2.4, 8, 1))))) for j in (0, 1) for i in range(n + 1)],
            [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)], True)
    for name, m, mat in (('marmore', white, dict(color='#fffdf8', rough=.42, mottle=.22, second='#f6e2dc', scale=.12)), ('nicho', shade, dict(color='#b884b4', rough=.8)),
                         ('embutido', inlay, dict(color='#e39a4e', rough=.5)), ('ouro', gold, dict(color='#ffc02e', rough=.25, metal=.8, glow='#ffa51f', power=.2)),
                         ('arenito', red, dict(color='#e2543c', rough=.75, mottle=.4, second='#c23c30', scale=.15)), ('vao', dark, dict(color='#7c2430', rough=.9)),
                         ('cipreste', leaf, dict(color='#1f8f56', rough=.85, mottle=.5, second='#14693f', scale=.3)), ('copa', deep, dict(color='#3da648', rough=.9, mottle=.7, second='#1f7d46', scale=.12)),
                         ('gramado', lawn, dict(color='#7ccc3e', rough=.95, mottle=.6, second='#4fae3c', scale=.03)), ('agua', water, dict(color='#39b6ea', rough=.06, metal=.35)),
                         ('caminho', path_, dict(color='#f3b98a', rough=.9)), ('flor', bloom, dict(color='#ff3f86', rough=.6)), ('tronco', trunk, dict(color='#b07a48', rough=.9)),
                         ('palma', frond, dict(color='#3fae3a', rough=.7, mottle=.6, second='#1f8a3e', scale=.2)), ('margem', far, dict(color='#8fc4c8', rough=1.)), ('rio', river, dict(color='#4fb6e2', rough=.25))):
        m.make(name, material(name, **mat))
    ambient('#a9d4ff', '#ffe2c4', .66)
    light('SUN', (-260, -250, 190), (0, 0, 20), '#fff0d2', 3., .03)
    view.shoot(path, 36)


def frame(path):
    """Colunas de mármore com flores embutidas e arco rendado nos cantos."""
    reset()
    f = Frame('white', 'gold', 'red', 'green', 'blue', 'inner')
    f.lathe('white', 24, 0, [(26, 170), (27, 700), (28, 1230)], 8, False)
    for y in range(300, 1200, 100):                                    # ramos de flor em pedra colorida
        f.beam('green', (24, y + 34, 27), (24, y - 8, 27), 1.5)
        for s in (-1, 1):
            f.poly('green', [(24, y + 22), (24 + s * 13, y + 6), (24 + s * 12, y + 14), (24, y + 28)] if s > 0 else [(24, y + 28), (12, y + 14), (11, y + 6), (24, y + 22)], 25, 28)
        for k in range(8):
            a = tau * k / 8
            f.poly('red' if y % 200 else 'blue', [(24 + 11 * cos(a - .32), y - 14 + 11 * sin(a - .32)), (24 + 13.5 * cos(a), y - 14 + 13.5 * sin(a)), (24 + 11 * cos(a + .32), y - 14 + 11 * sin(a + .32)), (24, y - 14)], 25, 29)
        f.lathe('gold', 24, 27, [(.2, y - 18), (4, y - 16), (4, y - 12), (.2, y - 10)], 12)
        f.box('gold', -40, 50, y + 46, y + 50, -20, 28.5)
    for y, r in ((180, 32), (216, 30), (1206, 33)):
        f.lathe('gold', 24, 0, [(27, y), (r, y + 3), (r, y + 9), (27, y + 12)], 8, False)
    f.lathe('white', 24, 0, [(44, 132), (44, 150), (36, 158), (30, 180)], 8, False)
    f.lathe('white', 24, 0, [(30, 1226), (44, 1246), (46, 1268), (38, 1280)], 8, False)
    f.box('white', -40, 74, 1278, 1342, -60, 50)
    f.box('gold', -40, 76, 1276, 1283, -60, 53)
    f.box('gold', -40, 76, 1312, 1316, -60, 53)
    # arco de lóbulos: da coluna sobe até perto do centro do quadro
    def lobes(shift, cut):
        pts = []
        n = 7
        for k in range(n):
            for i in range(9):
                t = (k + i / 9) / n
                bx, by = 64 + 226 * t ** 1.7, 176 - 178 * sin(pi / 2 * t) ** .9
                bump = 11 * sin(pi * i / 9)
                pts.append((bx - bump * .75 + shift, by - bump * .65 + shift * .8))
        return [(-40, -40), (300 - cut, -40)] + pts[::-1] + [(-40, 178)]
    f.poly('gold', lobes(5, 0), -10, 16)
    f.poly('white', lobes(0, 6), -12, 22)
    for x, y, r in ((44, 56, 30), (112, 20, 17), (20, 128, 13)):          # rosetas
        for k in range(12):
            a = tau * k / 12
            f.poly('red' if k % 2 else 'green', [(x + r * .82 * cos(a - .22), y + r * .82 * sin(a - .22)), (x + r * cos(a), y + r * sin(a)), (x + r * .82 * cos(a + .22), y + r * .82 * sin(a + .22)), (x + r * .3 * cos(a), y + r * .3 * sin(a))], 20, 24.5)
        f.lathe('gold', x, 22, [(.2, y - r * .3), (r * .3, y - r * .12), (r * .3, y + r * .12), (.2, y + r * .3)], 20)
    f.shoot(path, dict(white=dict(color='#fffaf2', rough=.45, mottle=.4, second='#f3dcd6', scale=.02), gold=GOLD, red=dict(color='#d8254a', rough=.35), green=dict(color='#139a6a', rough=.4),
                       blue=dict(color='#2a62d8', rough=.35), inner=dict(color='#c98aa6')), sky=('#d6d0ff', '#ffdccc', .66), sun=('#fff0d8', 1.45))
