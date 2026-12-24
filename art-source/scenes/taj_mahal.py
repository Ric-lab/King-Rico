from kit import *


def arch(w, h, spring=.52, n=14, x=0., z=0.):
    """Contorno de arco ogival (anti-horário), com base em z."""
    side = [(w * (1 - (k / n) ** 1.9) if k else w, h * spring + h * (1 - spring) * sin(pi / 2 * k / n) ** 1.15) for k in range(n + 1)]
    return [(x - w, z), (x + w, z)] + [(x + a, z + b) for a, b in side] + [(x - a, z + b) for a, b in side[-2::-1]]


ONION = [(.80, 0), (.90, .08), (.985, .2), (1, .34), (.965, .5), (.86, .68), (.68, .85), (.46, 1.0), (.26, 1.12), (.12, 1.22), (.05, 1.32)]


def palace(white, shade, inlay, gold, lit):
    """Taj Mahal em metros: cúpula, pavilhões, portais e quatro minaretes."""
    white.box(-48, 48, -48, 48, -7, 0)
    white.box(-49, 49, -49, 49, -1, .4)
    c = 27                                                            # corpo com cantos cortados
    k = 18
    outline = [(-k, -c), (k, -c), (c, -k), (c, k), (k, c), (-k, c), (-c, k), (-c, -k)]
    white.add([(x, y, z) for z in (0, 23) for x, y in outline], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [tuple(range(8, 16))])
    white.add([(x * 1.02, y * 1.02, z) for z in (22.6, 24.4) for x, y in outline], [(i, (i + 1) % 8, 8 + (i + 1) % 8, 8 + i) for i in range(8)] + [tuple(range(8, 16))])
    def niche(x, y0, w, h, z=.6, turn=0, on=False):
        """Portal: moldura branca, faixa bordada e nicho escuro em arco."""
        parts = [Mesh() for _ in range(3)]
        parts[0].box(x - w * 1.34, x + w * 1.34, y0 - .7, y0 + 1, z - .6, z + h * 1.2)
        parts[2].prism([(x - w * 1.22, z), (x + w * 1.22, z), (x + w * 1.22, z + h * 1.13), (x - w * 1.22, z + h * 1.13)], y0 - .95, y0 - .6)
        parts[0].prism([(x - w * 1.12, z), (x + w * 1.12, z), (x + w * 1.12, z + h * 1.07), (x - w * 1.12, z + h * 1.07)], y0 - 1.1, y0 - .6)
        parts[1].prism(arch(w * .93, h, x=x, z=z), y0 - 1.25, y0 - .6)
        a = turn
        for src, dst in zip(parts, (white, lit if on else shade, inlay)):
            dst.add([(p[0] * cos(a) - p[1] * sin(a), p[0] * sin(a) + p[1] * cos(a), p[2]) for p in src.v], src.f)
    for t in (0, pi / 2, -pi / 2):
        white.box(*((-10.5, 10.5, -c - 1.6, -c + 2, 0, 29) if t == 0 else (c - 2, c + 1.6, -10.5, 10.5, 0, 29) if t > 0 else (-c - 1.6, -c + 2, -10.5, 10.5, 0, 29)))
        niche(0, -c - 1.7, 7.2, 21, turn=t)
        for s in (-1, 1):
            for z in (.6, 12):
                niche(s * 14.6, -c - .1, 2.6, 8.4, z, t, z > 1 or s > 0)
    for t in (pi / 4, -pi / 4, 3 * pi / 4, -3 * pi / 4):
        for z in (.6, 12):
            niche(0, -(c + k) / sqrt(2) - .1, 3.2, 8.4, z, t, z < 1 or t < 0)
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


def monument(path):
    """O palácio de frente, sob a lua: mármore claro com sombra lilás."""
    reset()
    white, shade, inlay, gold, lit = (Mesh() for _ in range(5))
    palace(white, shade, inlay, gold, lit)
    lit.prism(arch(2.7, 9.5, x=0, z=.6), -30.4, -29.9)                # porta acesa dentro do portal
    lit.make('acesa', material('acesa', '#5a2c08', .6, glow='#ffb03a', power=.95))
    white.make('marmore', material('marmore', '#fffaf2', .5, mottle=.25, second='#f4e2ea', scale=.12))
    shade.make('nicho', material('nicho', '#7f6fb8', .8))
    inlay.make('embutido', material('embutido', '#ffb45e', .5, glow='#ff9a3c', power=.25))
    gold.make('ouro', material('ouro', '#ffbf3a', .25, .85, '#ffa51f', .15))
    ambient('#b4bdff', '#ffd0b4', .62)
    light('SUN', (-260, -300, 170), (0, 0, 30), '#fff3dc', 2.5, .04)
    light('SUN', (320, -80, 90), (0, 0, 30), '#8f9cff', .9, .05)
    shoot(path, (1200, 900), (0, -430, 15), (0, 0, 33), lens=116, samples=32)


def lantern(path):
    """Lanterna de papel que sobe no céu (assets/scenes/life-lantern.webp)."""
    reset()
    paper, rim, flame = Mesh(), Mesh(), Mesh()
    paper.lathe([(5.4, 0), (6.6, 4), (7.6, 10), (7.6, 14), (6, 18), (3, 20), (.2, 20.6)], sides=8, smooth=False)
    rim.lathe([(5.2, -.9), (5.9, -.9), (5.9, .5), (5.2, .5)], sides=8, smooth=False)
    flame.ball((0, 0, .5), 2.6, 16)
    paper.make('papel', material('papel', '#ff9a3a', .6, glow='#ff8420', power=1.05))
    rim.make('aro', material('aro', '#b8441a', .6))
    flame.make('chama', material('chama', '#fff2b0', .5, glow='#fff0a0', power=3))
    ambient('#fff0d8', '#ffb060', .5)
    light('SUN', (-40, -60, -20), (0, 0, 8), '#ffe08a', 1.6, .05)
    shoot(path, (160, 200), (0, -200, 6), (0, 0, 9.6), ortho=20, samples=32)


def frame(path):
    """Colunas de arenito vermelho com nichos rendados acesos, e cravos-de-defunto nos cantos."""
    reset()
    f = Frame('stone', 'white', 'gold', 'lit', 'core', 'leaf', 'bloom', 'sunny')
    f.box('stone', -40, 50, 150, 1330, -60, 0)
    f.box('white', 46, 54, 150, 1262, -60, 9)
    cx, w, tall, step = 22, 17, 122, 173
    for y in range(214, 1200, step):
        def niche(name, grow, z0, z1):
            f.poly(name, [(cx + x, y + tall - z) for x, z in arch(w + grow, tall + grow * 2, .62, z=-grow)][::-1], z0, z1)
        niche('white', 6, -4, 5)
        niche('lit', 0, 4, 7)
        for k in range(-1, 6):                                       # renda de pedra na frente da luz
            for q in (-1, 1):
                y0 = y + 36 + k * 17
                a, b = max(y0, y + 34), min(y0 + 34, y + tall)
                if b - a > 6:
                    at = lambda v: cx + q * (-17 + (v - y0))
                    f.beam('stone', (at(a), a, 9), (at(b), b, 9), 1.5, 1.5, 6)
        f.box('white', -40, 47, y + tall + 14, y + tall + 18, -20, 4)
        f.box('white', -40, 47, y + tall + 33, y + tall + 37, -20, 4)
        for k in range(-1, 2):
            f.poly('gold', [(cx + k * 21 - 10, y + tall + 25.5), (cx + k * 21, y + tall + 20), (cx + k * 21 + 10, y + tall + 25.5), (cx + k * 21, y + tall + 31)], -4, 4)
    f.box('white', -40, 64, 150, 164, -60, 16)
    f.box('stone', -40, 58, 164, 188, -60, 10)
    f.box('white', -40, 58, 188, 194, -60, 13)
    f.box('white', -40, 60, 1262, 1272, -60, 16)
    f.box('stone', -40, 66, 1272, 1342, -60, 22)
    f.box('gold', -40, 68, 1284, 1289, -60, 25)
    f.foliage(CORNER, [('bloom', 5), ('sunny', 4), ('leaf', 2)], 'core', leaf=9.5, petal=True)
    f.shoot(path, dict(stone=dict(color='#cf5a3a', rough=.75, mottle=.5, second='#a83c30', scale=.03), white=dict(color='#ffe9d2', rough=.6), gold=GOLD, lit=dict(color='#ffc25a', rough=.4, glow='#ffab3a', power=1.),
                       core=dict(color='#a63c10', rough=.9), leaf=dict(color='#2f9a58', rough=.55), bloom=dict(color='#ff8a1c', rough=.55), sunny=dict(color='#ffc42e', rough=.55)),
            sky=('#9fa8f0', '#ff9f78', .55), sun=('#ffe2b4', 1.45))
