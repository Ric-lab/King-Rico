from kit import *


def ring_of_arches(m, x, y, r, z0, h, n):
    """Galeria: colunas finas, arcos e cornija."""
    for i in range(n):
        a = tau * i / n
        m['white'].beam((x + r * cos(a), y + r * sin(a), z0), (x + r * cos(a), y + r * sin(a), z0 + h * .56), .2, .18, 8)
        m['white'].box(x + r * cos(a) - .3, x + r * cos(a) + .3, y + r * sin(a) - .3, y + r * sin(a) + .3, z0 + h * .56, z0 + h * .62)
        b = tau / n
        pts = [(x + r * cos(a + b * k / 8), y + r * sin(a + b * k / 8), z0 + h * (.62 + .2 * sin(pi * k / 8))) for k in range(9)]
        for p, q in zip(pts, pts[1:]):
            m['white'].beam(p, q, .2)
    m['white'].lathe([(r - .5, h * .8), (r + .15, h * .8), (r + .15, h * .92), (r + .5, h * .94), (r + .5, h), (r - 1.6, h)], x, y, 72, z=z0)


def monument(path):
    """Torre inclinada e, atrás, a catedral com sua cúpula, em metros."""
    reset()
    m = {k: Mesh() for k in ('white', 'inner', 'red', 'band', 'gold', 'dark')}
    m['white'].lathe([(8.6, -1), (8.6, .6), (7.75, .8), (7.75, 10.2), (8.4, 10.5), (8.4, 11.2), (6, 11.2)], sides=72)
    for i in range(15):                                                # térreo com arcos cegos
        a = tau * i / 15
        m['white'].beam((7.95 * cos(a), 7.95 * sin(a), .8), (7.95 * cos(a), 7.95 * sin(a), 7.2), .34, .3, 8)
        b = tau / 15
        pts = [(7.95 * cos(a + b * k / 10), 7.95 * sin(a + b * k / 10), 7.4 + 1.9 * sin(pi * k / 10)) for k in range(11)]
        for p, q in zip(pts, pts[1:]):
            m['white'].beam(p, q, .28)
    m['inner'].lathe([(6.1, 11), (6.1, 47.6)], sides=48)
    for k in range(6):
        ring_of_arches(m, 0, 0, 7.4, 11.2 + k * 6.1, 6.1, 30)
    z = 11.2 + 6 * 6.1
    m['white'].lathe([(5.9, 0), (5.9, 6.6), (6.4, 6.9), (6.4, 7.8), (4, 7.8)], sides=48, z=z)
    for i in range(12):
        a = tau * i / 12
        m['white'].beam((6 * cos(a), 6 * sin(a), z), (6 * cos(a), 6 * sin(a), z + 6.6), .3, .3, 8)
        m['dark'].beam((5.75 * cos(a + .26), 5.75 * sin(a + .26), z + 1), (5.75 * cos(a + .26), 5.75 * sin(a + .26), z + 4.8), .85, .85, 10)
    m['red'].beam((0, 0, z + 7), (0, 0, z + 14), .14, .14, 6)
    m['red'].box(0, 3.6, -.05, .05, z + 11.6, z + 14)
    lean = 7.5 * pi / 180                                              # um pouco mais que a real, para ler de longe
    for mesh in m.values():
        mesh.v = [(x * cos(lean) + h * sin(lean), y, h * cos(lean) - x * sin(lean)) for x, y, h in mesh.v]
    c = {k: Mesh() for k in m}                                         # catedral
    X, Y = -34, 30
    def nave(x0, x1, y0, y1, h, up):
        c['white'].box(x0, x1, y0, y1, 0, h)
        for k in range(1, int(h / 2.6)):
            c['band'].box(x0 - .06, x1 + .06, y0 - .06, y1 + .06, k * 2.6, k * 2.6 + .7)
        mid = (y0 + y1) / 2
        c['red'].add([(x0 - .6, y0 - .8, h), (x1 + .6, y0 - .8, h), (x1 + .6, y1 + .8, h), (x0 - .6, y1 + .8, h), (x0 - .6, mid, h + up), (x1 + .6, mid, h + up)], [(0, 1, 5, 4), (2, 3, 4, 5), (0, 4, 3), (1, 2, 5)])
        for i in range(int((x1 - x0) / 3.2)):
            x = x0 + 1.6 + i * 3.2
            c['dark'].box(x - .55, x + .55, y0 - .12, y0, h * .5, h * .8)
            c['white'].beam((x + 1.6, y0 - .3, 0), (x + 1.6, y0 - .3, h * .9), .28, .28, 8)
    nave(X - 42, X + 24, Y - 9, Y + 9, 22, 6)
    nave(X - 42, X + 24, Y - 17, Y + 17, 13, 5)
    c['white'].lathe([(8.6, 20), (8.6, 33), (9.2, 33.4), (9.2, 34.4)], X, Y, 12, smooth=False)
    c['red'].lathe([(9 * cos(pi / 2 * k / 12) ** .9 + .01, 34.4 + 13.5 * sin(pi / 2 * k / 12)) for k in range(13)], X, Y, 40)
    c['gold'].lathe([(1.4, 47.4), (1.4, 50), (.4, 51.4), (1, 52.6), (.1, 55)], X, Y, 14)
    for k in m:
        m[k].add(c[k].v, c[k].f)
    t = Mesh()                                                         # ciprestes
    for x, y, h in ((18, 16, 26), (24, 26, 34), (-86, 10, 30), (-92, 20, 38), (-98, 6, 26), (31, 14, 22)):
        t.lathe([(.4, 0), (2.3, 2), (3, h * .25), (2.5, h * .6), (1.2, h * .86), (.05, h)], x, y, 14, lambda a, q: 1 + .16 * sin(7 * a + q * 1.3))
    m['white'].make('marmore', material('marmore', '#fff0d8', .55, mottle=.4, second='#efc9a0', scale=.2))
    m['inner'].make('miolo', material('miolo', '#c78f74', .8))
    m['red'].make('telha', material('telha', '#e2683a', .6))
    m['band'].make('faixa', material('faixa', '#5f9a84', .6))
    m['gold'].make('ouro', material('ouro', '#ffbf3a', .25, .85))
    m['dark'].make('vao', material('vao', '#74445a', .9))
    t.make('cipreste', material('cipreste', '#2f8a4a', .85, mottle=.8, second='#1c5f45', scale=.3))
    ambient('#8fc4ff', '#ffd09a', .6)
    light('SUN', (-190, -240, 170), (0, 0, 30), '#ffe4b0', 2.9, .04)
    shoot(path, (1100, 820), (-34, -300, 10), (-29, 0, 27), lens=88, samples=40)


def frame(path):
    """Colunas toscanas de mármore listrado e limoeiros carregados."""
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
