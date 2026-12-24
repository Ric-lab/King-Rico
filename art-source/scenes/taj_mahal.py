from kit import *


def arch(w, h, spring=.52, n=14, x=0., z=0.):
    """Contorno de arco ogival (anti-horário), com base em z."""
    side = [(w * (1 - (k / n) ** 1.9) if k else w, h * spring + h * (1 - spring) * sin(pi / 2 * k / n) ** 1.15) for k in range(n + 1)]
    return [(x - w, z), (x + w, z)] + [(x + a, z + b) for a, b in side] + [(x - a, z + b) for a, b in side[-2::-1]]


ONION = [(.80, 0), (.90, .08), (.985, .2), (1, .34), (.965, .5), (.86, .68), (.68, .85), (.46, 1.0), (.26, 1.12), (.12, 1.22), (.05, 1.32)]


def monument(path):
    """Taj Mahal em metros: cúpula, pavilhões, portais e quatro minaretes."""
    reset()
    white, shade, inlay, gold = Mesh(), Mesh(), Mesh(), Mesh()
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
    red, leaf, hedge, pool = (Mesh() for _ in range(4))                # terraço de arenito, espelho d'água e ciprestes
    red.box(-62, 62, -58, 54, -15, -7)
    red.box(-64, 64, -60, 56, -8.2, -6.8)
    for i in range(25):
        red.box(-61.5 + i * 5, -59 + i * 5, -58.6, -58, -14, -9)
    hedge.box(-70, 70, -120, 60, -17, -15)
    pool.box(-5, 5, -118, -60, -15.2, -14.6)
    for s in (-1, 1):
        white.box(*sorted((s * 5, s * 7)), -118, -60, -15.2, -14.2)
        for k in range(6):
            leaf.lathe([(.4, 0), (2.4, 1.6), (3., 4.5), (2.3, 10), (1.1, 14.5), (.05, 17)], s * 11.5, -64 - k * 10, 14, z=-15)
        for x, y in ((56, -50), (60, -30), (57, 40), (68, -66), (76, -52)):
            leaf.lathe([(.5, 0), (3.4, 2.2), (4.1, 6), (3.1, 13), (1.5, 19), (.05, 22)], s * x, y, 14, z=-15 if x > 62 else -7)
    red.make('arenito', material('arenito', '#e8765a', .75, mottle=.4, second='#c9523f', scale=.15))
    hedge.make('gramado', material('gramado', '#6fbf4a', .9, mottle=.5, second='#3f9a50', scale=.08))
    leaf.make('cipreste', material('cipreste', '#2f9460', .85, mottle=.5, second='#1f7450', scale=.3))
    pool.make('agua', material('agua', '#5fd0e8', .12, .1, '#46b8e0', .2))
    white.make('marmore', material('marmore', '#fffaf4', .5, mottle=.3, second='#f8dfd4', scale=.12))
    shade.make('nicho', material('nicho', '#c98aa6', .8))
    inlay.make('embutido', material('embutido', '#e0935a', .5))
    gold.make('ouro', material('ouro', '#ffbf3a', .25, .85, '#ffa51f', .15))
    ambient('#d9d2ff', '#ffdcc8', .74)
    light('SUN', (-260, -240, 150), (0, 0, 30), '#fff0d6', 2.7, .04)
    light('SUN', (260, -60, 90), (0, 0, 30), '#ff8fb6', .9, .05)
    shoot(path, (1200, 900), (-30, -330, 58), (0, 0, 22), lens=84, samples=40)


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
