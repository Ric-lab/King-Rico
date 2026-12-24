from kit import *


def oval(a, k=1.):
    """Ponto da elipse do anfiteatro; k encolhe para dentro."""
    return 94 * k * cos(a), 78 * k * sin(a)


def monument(path):
    """Coliseu em metros: parede externa de quatro andares, quebrada de um lado, e o anel de dentro."""
    reset()
    m = {k: Mesh() for k in ('wall', 'trim', 'dark', 'floor', 'grass')}
    bays = 64
    def arcade(k, lo, hi, z0, h, thick, arch=True, col=True):
        """Um andar: vãos de lo a hi, na elipse de tamanho k."""
        b = tau / bays
        for i in range(lo, hi):
            a0 = i * b
            pt = lambda u, q, z: (*oval(a0 + u * b, q), z)
            q1 = k - thick
            if arch:
                us = [.24 + .52 * j / 10 for j in range(11)]
                top = [z0 + h * (.46 + .28 * sin(pi * j / 10) ** .8) for j in range(11)]
                m['wall'].add([pt(0, k, z0), pt(.24, k, z0), pt(.24, k, z0 + h), pt(0, k, z0 + h)], [(0, 1, 2, 3)])
                m['wall'].add([pt(.76, k, z0), pt(1, k, z0), pt(1, k, z0 + h), pt(.76, k, z0 + h)], [(0, 1, 2, 3)])
                for j in range(10):
                    m['wall'].add([pt(us[j], k, top[j]), pt(us[j + 1], k, top[j + 1]), pt(us[j + 1], k, z0 + h), pt(us[j], k, z0 + h)], [(0, 1, 2, 3)])
                    m['wall'].add([pt(us[j], k, top[j]), pt(us[j], q1, top[j]), pt(us[j + 1], q1, top[j + 1]), pt(us[j + 1], k, top[j + 1])], [(0, 1, 2, 3)])
                for u in (.24, .76):
                    m['wall'].add([pt(u, k, z0), pt(u, q1, z0), pt(u, q1, top[0]), pt(u, k, top[0])], [(0, 1, 2, 3), (3, 2, 1, 0)])
                m['dark'].add([pt(0, q1, z0), pt(1, q1, z0), pt(1, q1, z0 + h), pt(0, q1, z0 + h)], [(0, 1, 2, 3)])
            else:                                                     # ático: parede cheia com janelinha
                m['wall'].add([pt(0, k, z0), pt(1, k, z0), pt(1, k, z0 + h), pt(0, k, z0 + h)], [(0, 1, 2, 3)])
                if i % 2:
                    m['dark'].add([pt(.36, k + .003, z0 + h * .4), pt(.64, k + .003, z0 + h * .4), pt(.64, k + .003, z0 + h * .66), pt(.36, k + .003, z0 + h * .66)], [(0, 1, 2, 3)])
            m['wall'].add([pt(0, k, z0 + h), pt(1, k, z0 + h), pt(1, k - thick, z0 + h), pt(0, k - thick, z0 + h)], [(0, 1, 2, 3)])
            m['wall'].add([pt(0, k - thick, z0), pt(1, k - thick, z0), pt(1, k - thick, z0 + h), pt(0, k - thick, z0 + h)], [(3, 2, 1, 0)])
            if col:
                m['trim'].beam(pt(0, k + .006, z0), pt(0, k + .006, z0 + h * .9), 1.05, .95, 10)
            for z, r in ((z0 + h * .93, .02), (z0 + h, .012)):
                m['trim'].add([pt(0, k, z - 1), pt(1, k, z - 1), pt(1, k + r, z), pt(0, k + r, z), pt(0, k + r, z + .7), pt(1, k + r, z + .7), pt(1, k - .01, z + .7), pt(0, k - .01, z + .7)],
                               [(0, 1, 2, 3), (3, 2, 5, 4), (4, 5, 6, 7)])
    # a parede alta vai do fundo até a frente, pela esquerda; na direita ficou só o anel de dentro
    lo, hi = 22, 55                                                   # em 64 avos de volta, a partir da direita
    for k, (z0, h) in enumerate(((0, 12.6), (12.6, 12.4), (25, 12.2))):
        cut = (6, 3, 1)[k]                                            # a quebra desce em degraus
        arcade(1., lo - cut // 2, hi + cut, z0, h, .05)
    arcade(1., lo, hi, 37.2, 12.6, .035, False)
    arcade(.9, 0, bays, 0, 12.6, .05)
    arcade(.9, 0, bays, 12.6, 12, .05)
    arcade(.9, 6, bays - 2, 24.6, 6, .03, False, False)
    for j in range(12):                                               # arquibancada descendo para a arena
        k0, k1, z = .85 - j * .035, .85 - (j + 1) * .035, 23 - j * 1.75
        n = 96
        ring = lambda k, z: [(*oval(tau * i / n, k), z) for i in range(n)]
        m['floor'].add(ring(k0, z) + ring(k1, z) + ring(k1, z - 1.75), [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [(n + i, n + (i + 1) % n, 2 * n + (i + 1) % n, 2 * n + i) for i in range(n)])
    m['floor'].add([(*oval(tau * i / 64, .44), 2) for i in range(64)], [tuple(range(64))])
    m['grass'].add([(*oval(tau * i / 64, 1.5), -.2) for i in range(64)] + [(*oval(tau * i / 64, 1.56), -9) for i in range(64)],
                   [tuple(range(64))] + [(64 + i, 64 + (i + 1) % 64, (i + 1) % 64, i) for i in range(64)])
    m['wall'].make('travertino', material('travertino', '#ffd596', .8, mottle=.6, second='#e29a58', scale=.09))
    m['trim'].make('cornija', material('cornija', '#fff0cf', .7))
    m['dark'].make('vao', material('vao', '#8a3a24', .9, glow='#ff7a1e', power=.12))
    m['floor'].make('degrau', material('degrau', '#e8b98a', .9, mottle=.5, second='#c98a5f', scale=.12))
    m['grass'].make('grama', material('grama', '#7fc04a', .9, mottle=.7, second='#4b9a45', scale=.05))
    ambient('#a8d4ff', '#ffd8a4', .6)
    light('SUN', (-210, -260, 200), (0, 0, 20), '#ffe9bc', 2.9, .04)
    shoot(path, (1300, 760), (0, -560, 168), (0, 0, 17), lens=84, samples=40)


LOOK = dict(sky=('#b8dcff', '#ffdcae', .6), suns=[((-420, -330, 420), '#fff0cc', 2.4)])
U = lambda y: 1823 - y


def hills(path):
    """Colinas ao fundo, com um aqueduto à esquerda."""
    def build(m):
        sierra(m['far'], -60, 923, 900, 150, U(420), lambda x: 246 + 26 * sin(x / 95 + 2) + 14 * sin(x / 41), 14, 6)
        sierra(m['hill'], -60, 923, 500, 150, U(420), lambda x: 206 + 16 * sin(x / 120 + .6) + 12 * sin(x / 47 + 1), 10, 4)
        for i in range(9):                                            # aqueduto em arcos
            x = 34 + i * 30
            m['wall'].box(x - 4, x + 4, 250, 262, U(420), U(236))
            m['wall'].box(x - 5.5, x + 5.5, 248, 264, U(240), U(236))
            pts = [(x + 4 + 22 * k / 8, U(236 - 11 * sin(pi * k / 8))) for k in range(9)]
            for (xa, za), (xb, zb) in zip(pts, pts[1:]):
                m['wall'].add([(xa, 250, za), (xb, 250, zb), (xb, 250, U(212)), (xa, 250, U(212)), (xa, 262, za), (xb, 262, zb)], [(0, 1, 2, 3), (0, 4, 5, 1)])
        m['wall'].box(20, 288, 246, 266, U(212), U(206))
    flat(path, build, dict(far=dict(color='#a9d6b8', rough=.95), hill=dict(color='#8fc65a', rough=.95, mottle=.6, second='#d8c65e', scale=.012),
                           wall=dict(color='#f6cf98', rough=.8, mottle=.4, second='#e0a870', scale=.05)), **LOOK)


def pines(path):
    """Primeiro plano: gramado e pinheiros mansos de Roma."""
    rnd = random.Random(4)
    def build(m):
        sierra(m['grass'], -60, 923, 120, 160, U(480), lambda x: 218 - 40 * math.exp(-((x - 180) / 150) ** 2) + 4 * sin(x / 60), 7, 2)
        for x, top, r, y, foot in ((86, 206, 46, 20, 330), (158, 232, 36, 10, 330), (28, 252, 34, 0, 330), (722, 196, 34, 20, 290), (770, 176, 44, 30, 290), (672, 226, 20, 10, 280)):
            z = U(top)
            m['bark'].beam((x + r * .16, y, U(foot)), (x, y, z - r * .3), r * .1, r * .07, 10)
            for a in range(5):
                q = tau * a / 5 + .4
                m['bark'].beam((x, y, z - r * .5), (x + r * .6 * cos(q), y + r * .5 * sin(q), z - r * .1), r * .05, r * .035, 6)
            for k in range(60):
                q, d = rnd.random() * tau, sqrt(rnd.random())
                m['leaf' if k % 3 else 'fresh'].ball((x + r * d * cos(q), y + r * .8 * d * sin(q), z + r * .34 * (1 - d * d) + rnd.uniform(-.04, .04) * r), r * rnd.uniform(.2, .32), 12, .66)
    flat(path, build, dict(grass=dict(color='#7fc04a', rough=.95, mottle=.6, second='#55a648', scale=.02), bark=dict(color='#a5643f', rough=.8), leaf=dict(color='#2f9150', rough=.8), fresh=dict(color='#62bb4a', rough=.8)), **LOOK)


def frame(path):
    """Colunas romanas de mármore listrado e limoeiros carregados."""
    reset()
    f = Frame('white', 'band', 'gold', 'leaf', 'fresh', 'lemon', 'core', 'terra', 'bark')
    flute = lambda a, h: 1 - .05 * abs(sin(9 * a)) ** 3
    f.lathe('white', 24, 0, [(24.5, 236), (26, 600), (27, 1228)], 96, True, flute)
    for y in range(330, 1200, 124):
        f.lathe('band', 24, 0, [(26, y), (28.4, y + 1), (28.4, y + 21), (26, y + 22)], 48)
    f.lathe('gold', 24, 0, [(25, 226), (29, 230), (29, 238), (25, 242)], 48)          # capitel de folhas
    f.lathe('white', 24, 0, [(37, 168), (31, 180), (25, 230)], 48)
    for row, (y, n, h) in enumerate(((226, 8, 30), (204, 8, 28))):
        for k in range(n):
            a = tau * (k + row * .5) / n
            dx, dz = cos(a), sin(a)
            for t in range(6):
                q = t / 5
                r0, r1 = 26 + 5 * q + 9 * q ** 3, 26 + 5 * (q + .2) + 9 * min(1, q + .2) ** 3
                f.beam('white', (24 + dx * r0, y - h * q, dz * r0), (24 + dx * r1, y - h * min(1, q + .2) + (4 if t == 5 else 0), dz * r1), 6.4 - 4 * q, 5.6 - 4 * q, 8)
    f.box('white', -40, 66, 150, 170, -42, 42)
    f.box('gold', -40, 69, 146, 152, -45, 45)
    f.lathe('white', 24, 0, [(28, 1222), (38, 1234), (32, 1246), (42, 1262), (42, 1276)], 48)
    f.box('terra', -40, 76, 1274, 1342, -60, 50)
    f.box('white', -40, 79, 1270, 1280, -60, 53)
    f.foliage(CORNER, [('leaf', 5), ('fresh', 4)], 'core', leaf=9.5, each=105)
    rnd = random.Random(12)
    for x, y, r, z in CORNER[:14]:
        for _ in range(2 if r > 22 else 1):
            a = rnd.uniform(.2, 2.6)
            for s in ((0, 1) if x <= 105 else (0,)):
                px = x + r * .75 * cos(a)
                m = f.m['lemon']
                m.ball((px if s == 0 else 863 - px, -z - r * .85, 1823 - y - 4 + r * .5 * sin(a) - 8), 8.2, 18, 1.2)
    f.shoot(path, dict(white=dict(color='#fdeed8', rough=.5, mottle=.35, second='#e8c4a0', scale=.03), band=dict(color='#3f8f74', rough=.45), gold=GOLD, leaf=dict(color='#1f8a48', rough=.45),
                       fresh=dict(color='#66c044', rough=.45), lemon=dict(color='#ffd21f', rough=.4, glow='#ffb800', power=.12), core=dict(color='#14523c', rough=.9),
                       terra=dict(color='#dc7a4a', rough=.8, mottle=.5, second='#b8553a', scale=.03), bark=dict(color='#6a4a38')),
            sky=('#a5d0ff', '#ffd2a0', .58), sun=('#ffe9c4', 1.5))
