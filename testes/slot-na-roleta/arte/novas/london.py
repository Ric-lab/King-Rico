U = lambda y: 1823 - y
ACO, BRANCO = dict(color='#2f86e0', rough=.4), dict(color='#ffffff', rough=.45)


def frame(path):
    """A Tower Bridge vista de dentro: as duas torres de pedra dos lados, a passarela azul e branca no alto e o guarda-corpo embaixo."""
    reset()
    f = Frame('stone', 'rib', 'gold', 'glass', 'slate', 'blue', 'white', 'red', 'navy')
    f.box('stone', -40, 36, -20, 1330, -60, 0)                           # corpo da torre
    for x in (3, 34):
        f.box('rib', x - 3, x + 3, -20, 1270, -4, 6)
    def lanceta(x, y0, y1, w, z=2):
        f.poly('rib', [(x - w - 3, y1 + 3), (x - w - 3, y0 + w * 1.5), (x - w * .7, y0 + w * .4), (x, y0 - 5), (x + w * .7, y0 + w * .4), (x + w + 3, y0 + w * 1.5), (x + w + 3, y1 + 3)], z - 4, z)
        f.poly('glass', [(x - w, y1), (x - w, y0 + w * 1.7), (x - w * .6, y0 + w * .7), (x, y0), (x + w * .6, y0 + w * .7), (x + w, y0 + w * 1.7), (x + w, y1)], z, z + 2)
        f.beam('rib', (x, y0 + 3, z + 3), (x, y1, z + 3), 1.1)
        for k in range(1, int((y1 - y0) / 34) + 1):
            f.beam('rib', (x - w, y0 + k * 34 + 8, z + 3), (x + w, y0 + k * 34 + 8, z + 3), 1)
    for y0, y1 in ((84, 178), (206, 300), (330, 446), (700, 860), (900, 1060), (1100, 1236)):
        lanceta(18, y0, y1, 9)
    tx, tz = 48, 6                                                       # torreão do canto, de oito faces, com telhado de ardósia
    f.lathe('stone', tx, tz, [(15, 318), (15, 1262)], 8, False)
    for y, r in ((318, 19), (330, 16.5), (468, 17.5), (676, 17.5), (880, 17.5), (1082, 17.5), (1256, 18.5)):
        f.lathe('rib', tx, tz, [(r - 3, y - 5), (r, y - 3), (r, y + 6), (r - 3, y + 8)], 8, False)
    for k in range(8):                                                   # ameias do torreão
        a = tau * (k + .5) / 8
        f.box('rib', tx + 16 * cos(a) - 3.4, tx + 16 * cos(a) + 3.4, 302, 314, tz + 16 * sin(a) - 3.4, tz + 16 * sin(a) + 3.4)
    f.lathe('slate', tx, tz, [(.6, 204), (5, 236), (10, 272), (14.5, 306)], 8, False)
    for y, r in ((240, 6.8), (274, 11.4)):
        f.lathe('gold', tx, tz, [(r - 1.6, y - 2), (r + .8, y), (r - 1.2, y + 3)], 8, False)
    f.lathe('gold', tx, tz, [(.3, 184), (1.4, 192), (4.2, 197), (1.6, 202), (3, 207), (1, 212)], 14)
    for y0, y1 in ((344, 452), (700, 856), (904, 1062), (1106, 1236)):   # janelinhas do torreão
        f.poly('glass', [(tx - 4, y1), (tx - 4, y0 + 9), (tx, y0), (tx + 4, y0 + 9), (tx + 4, y1)], tz + 14, tz + 16.4)
    for y in (190, 316, 468, 676, 880, 1082, 1256):
        f.box('rib', -40, 37, y - 5, y + 7, -60, 9)
    f.box('stone', -40, 68, 1268, 1342, -60, 28)
    f.box('rib', -40, 72, 1262, 1276, -60, 32)
    # passarela: duas vigas azuis, treliça branca e brasões
    f.sides = (0,)
    W = f.W
    for y, h in ((-6, 9), (50, 8)):
        f.m['blue'].box(-10, W + 10, -52, -34, 1823 - y - h, 1823 - y)
        f.m['white'].box(-10, W + 10, -53.4, -52, 1823 - y - h * .62, 1823 - y - h * .38)
    n = 18
    for k in range(n):
        x0, x1 = 40 + (W - 80) * k / n, 40 + (W - 80) * (k + 1) / n
        for a, b in (((x0, 4), (x1, 50)), ((x0, 50), (x1, 4))):
            f.beam('white', (*a, 42), (*b, 42), 2.1, 2.1, 8)
        f.beam('blue', (x0, 2, 44), (x0, 52, 44), 3, 3, 8)
        f.m['gold'].ball(((x0 + x1) / 2, -45, 1823 - 27), 3.6, 12)
    f.beam('blue', (W - 40, 2, 44), (W - 40, 52, 44), 3, 3, 8)
    # guarda-corpo do tabuleiro
    for y, h in ((1206, 12), (1306, 14)):
        f.m['blue'].box(50, W - 50, -26, -10, 1823 - y - h, 1823 - y)
        f.m['white'].box(50, W - 50, -27.4, -26, 1823 - y - h * .64, 1823 - y - h * .36)
    n = 9
    for k in range(n + 1):
        x = 62 + (W - 124) * k / n
        f.m['blue'].box(x - 6, x + 6, -30, -8, 1823 - 1322, 1823 - 1196)
        f.m['gold'].ball((x, -19, 1823 - 1188), 8.5, 18)
        if k == n:
            break
        x1 = 62 + (W - 124) * (k + 1) / n
        for q in range(3):                                               # arquinhos góticos
            u0, u1 = x + 6 + (x1 - x - 12) * q / 3, x + 6 + (x1 - x - 12) * (q + 1) / 3
            c, w = (u0 + u1) / 2, (u1 - u0) / 2
            for s in (-1, 1):
                pts = [(c + s * w, 1306), (c + s * w, 1262), (c + s * w * .8, 1242), (c + s * w * .4, 1226), (c, 1217)]
                for a, b in zip(pts, pts[1:]):
                    f.beam('white', (*a, 20), (*b, 20), 2.5, 2.5, 8)
            f.m['red'].ball((c, -20, 1823 - 1250), 5.4, 14)
    f.sides = (0, 1)
    # estandarte com a cruz britânica
    y0, y1, mid = 484, 660, 566
    f.beam('gold', (-20, y0 - 2, 30), (62, y0 - 2, 30), 3, 3, 10)
    f.lathe('gold', 62, 30, [(.2, y0 - 8), (5, y0 - 5), (5, y0 + 1), (.2, y0 + 4)], 12)
    f.poly('navy', [(-14, y1), (-14, y0), (57, y0), (57, y1), (21.5, y1 - 20)], 24, 27)
    for s in (-1, 1):
        f.poly('white', [(-14, mid - s * 76 - 11), (57, mid + s * 76 - 11), (57, mid + s * 76 + 11), (-14, mid - s * 76 + 11)], 27, 28)
        f.poly('red', [(-14, mid - s * 76 - 4), (57, mid + s * 76 - 4), (57, mid + s * 76 + 4), (-14, mid - s * 76 + 4)], 28, 28.8)
    f.poly('white', [(9, y1 - 14), (9, y0 + 1), (34, y0 + 1), (34, y1 - 14), (21.5, y1 - 20)], 28.8, 29.6)
    f.box('white', -14, 57, mid - 14, mid + 14, 29, 29.8)
    f.box('red', 14.5, 28.5, y0 + 1, y1 - 19, 30, 31)
    f.box('red', -14, 57, mid - 8, mid + 8, 31.2, 32)
    f.shoot(path, dict(stone=dict(color='#ecdcc0', rough=.75, mottle=.5, second='#cdb394', scale=.03), rib=dict(color='#fff3da', rough=.6), gold=GOLD, glass=dict(color='#3f6fc4', rough=.2, glow='#3a68c0', power=.25),
                       slate=dict(color='#4a5f9e', rough=.45, mottle=.4, second='#35467a', scale=.08), blue=ACO, white=BRANCO, navy=dict(color='#1c35a8', rough=.55), red=dict(color='#e01f38', rough=.5)),
            sky=('#b4d2ff', '#ffd9ae', .6), sun=('#ffeecb', 1.45))


def horizon(path):
    """A Londres de longe, só em silhueta clara: a cúpula de São Paulo, o Gherkin e o Shard."""
    def build(m):
        rnd = random.Random(4)
        x = 30
        while x < 850:
            w = rnd.uniform(24, 46)
            m['far'].box(x, x + w, 60, 80, 1200, U(rnd.uniform(418, 446)))
            x += w * .96
        c = 96                                                           # São Paulo
        m['near'].box(c - 34, c + 34, 20, 50, 1200, U(424))
        m['near'].lathe([(19, U(424)), (19, U(398)), (21, U(396)), (20, U(388)), (15, U(374)), (6, U(365)), (4, U(364)), (4, U(352)), (.4, U(338))], c, 34, 32)
        for q in (-27, 27):
            m['near'].lathe([(6, U(424)), (6, U(398)), (.4, U(384))], c + q, 26, 12)
        m['near'].lathe([(14, U(470)), (19, U(430)), (20, U(404)), (17, U(376)), (10, U(354)), (.4, U(342))], 232, 34, 32)      # Gherkin
        m['near'].box(752, 806, 20, 50, 1200, U(286), .06)               # Shard
        m['near'].box(560, 610, 24, 50, 1200, U(414))
    flat(path, build, dict(far=dict(color='#9cc0ee', rough=.9), near=dict(color='#7fa6e2', rough=.8)), ('#d6e6ff', '#ffe6c4', .75), [((-400, -420, 330), '#fff0d0', 1.5)], 24)


def wheel(path):
    """A London Eye mais viva: aros azuis e cabines vermelhas, para aparecer bem contra o céu."""
    def build(m):
        cx, cz, R, y = EYE[0], 1823 - EYE[1], EYE[2], 200
        at = lambda r, a, d=0: (cx + r * cos(a), y + d, cz + r * sin(a))
        for r, d, w in ((R, -6, 1.7), (R, 6, 1.5), (R - 7.5, 0, 1.4)):
            for i in range(96):
                m['blue'].beam(at(r, tau * i / 96, d), at(r, tau * (i + 1) / 96, d), w, w, 6)
        for i in range(48):
            a, b = tau * i / 48, tau * (i + 1) / 48
            m['blue'].beam(at(R - 7, a), at(R, (a + b) / 2, -6), .7, .7, 5)
            m['blue'].beam(at(R - 7, b), at(R, (a + b) / 2, -6), .7, .7, 5)
        for i in range(24):
            m['pale'].beam(at(3, tau * i / 24), at(R - 7, tau * i / 24), .62, .62, 5)
        for i in range(24):
            m['red' if i % 2 else 'white'].ball(at(R + 6, tau * i / 24, -9), 4.7, 18)
        m['blue'].beam((cx, y - 14, cz), (cx, y + 14, cz), 6, 6, 24)
        m['gold'].beam((cx, y - 16, cz), (cx, y - 14, cz), 3.6, 3.6, 20)
    x, y, r = EYE
    moving(path, build, dict(blue=dict(color='#2a5cc8', rough=.4), pale=dict(color='#5f8ee4', rough=.5), red=dict(color='#f0283e', rough=.25), white=dict(color='#ffffff', rough=.25), gold=GOLD),
           (x - 92, y - 92, x + 92, y + 92), *SKY, scale=2.6)


def eye(path):
    """As pernas da London Eye."""
    def build(m):
        cx, cz = EYE[0], 1823 - EYE[1]
        for s in (-1, 1):
            m['blue'].beam((cx, 184, cz), (cx + s * 46, 160, 1823 - 440), 2.9, 3.6, 14)
    flat(path, build, dict(blue=dict(color='#2a5cc8', rough=.4)), *SKY, 24)


def bus(path):
    """O ônibus vermelho de dois andares, de lado (vira roda-bus.webp)."""
    def build(m):
        g = lambda y: 1823 - y
        def solid(name, x0, x1, y0, y1, r, z0, z1):
            pts = [(cx + r * cos(a), cy + r * sin(a)) for cx, cy, a0 in ((x1 - r, g(y1) + r, -pi / 2), (x1 - r, g(y0) - r, 0), (x0 + r, g(y0) - r, pi / 2), (x0 + r, g(y1) + r, pi)) for a in (a0 + pi / 2 * i / 6 for i in range(7))]
            m[name].prism(pts, z0, z1)
        solid('red', 0, 100, 0, 46, 6, 0, 22)
        solid('dark', 2, 98, 40, 49, 2, 2, 20)
        m['cream'].box(-.4, 100.4, -.6, 0, g(25.4), g(22.6))
        for y0, y1, xs in ((6, 19, range(6)), (28, 40, range(5))):
            for k in xs:
                a = 4 + k * 15.6
                solid('glass', a, a + 13, y0, y1, 2.2, -.8, 0)
        solid('glass', 82, 97, 28, 46, 2, -.8, 0)       # porta
        m['red'].box(89, 90, -1.2, -.6, g(46), g(28))
        for x in (20, 74):
            m['dark'].beam((x, -1.4, g(47.5)), (x, 6, g(47.5)), 8.2, 8.2, 28)
            m['cream'].beam((x, -2, g(47.5)), (x, 0, g(47.5)), 3.8, 3.8, 20)
        m['lamp'].ball((99, 1, g(43)), 2.2, 12)
        for x, w in ((8, 22), (38, 30)):                                 # anúncio do lado
            m['gold'].box(x, x + w, -.7, 0, g(24.9), g(23.1))
    moving(path, build, dict(red=dict(color='#e3172c', rough=.3), dark=dict(color='#2a2140', rough=.5), cream=dict(color='#fff0d0', rough=.5), glass=dict(color='#9fd0f6', rough=.15, glow='#a8d8ff', power=.25), gold=GOLD,
                             lamp=dict(color='#fff0b0', glow='#ffd860', power=1.4)), (-4, -4, 104, 60), ('#cfe0ff', '#ffe0b8', .75), [((-400, -420, 330), '#fff0d0', 2.1)], scale=2.6)
