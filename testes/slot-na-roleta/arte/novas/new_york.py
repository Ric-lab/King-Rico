def monument(path):
    """Estátua da Liberdade redesenhada em argila: rosto, cabelo, túnica com dobras, manto em diagonal, coroa de sete pontas, tábua e tocha."""
    import numpy as np
    from clay import Clay, painted
    reset()
    stone, dark, gold = (Mesh() for _ in range(3))
    for w, a, b, t in ((21, -6, -1, 1), (16.5, -1, 3.4, .97), (11.4, 3.4, 6, .96), (9.6, 6, 20, .88), (11, 20, 21.8, 1), (11.8, 21.8, 23, 1), (9.2, 23, 27, .94), (9.6, 27, 28.6, 1)):
        stone.box(-w, w, -w, w, a, b, t)
    for s in range(4):                                             # colunas e vão escuro em cada face do pedestal
        for k in (-3, -1, 1, 3):
            p, q = (k * 1.9, -9.1), (k * 1.86, -8.9)
            for _ in range(s):
                p, q = (-p[1], p[0]), (-q[1], q[0])
            stone.beam((*p, 9), (*q, 18), .85, .78, 12)
    dark.box(-7.2, 7.2, -9.05, 9.05, 9.4, 17.8, .94)
    dark.box(-9.05, 9.05, -7.2, 7.2, 9.4, 17.8, .94)
    for k in range(-4, 5):                                         # escudos dourados na cornija
        gold.ball((k * 2.3, -11.8, 22.4), .62, 14)
    z0 = 28.6
    k = Clay()
    A, B, C = '#74d6b8', '#58bda2', '#8fe6ca'                         # cobre velho: corpo, dobra funda e aresta de luz
    P = lambda x, y, z: (x, y, z0 + z)
    k.cone(P(0, .3, 1.5), P(0, .2, 15), 6.6, 5.5, B, 0, flat=.86)
    k.cone(P(0, .2, 14), P(0, .1, 24.5), 5.4, 4.5, B, 1.5, flat=.84)
    k.ball(P(0, -.4, 25.2), (4.9, 3.7, 3.4), A, 1.6)
    for s in (-1, 1):
        k.ball(P(s * 4.1, 0, 27), (2.3, 2.3, 2), A, 1.4)
    for i in range(15):                                              # dobras da túnica, da cintura ao chão
        a = pi * (1.04 + .92 * i / 14)
        r = lambda q, h: ((q + .12 * sin(i * 2.4 + h)) * cos(a) * 1.02, q * .87 * sin(a) + .2, z0 + h)
        fat = .62 + .22 * (i % 3 == 0)
        k.tube([r(5.1, 17.5), r(5.7, 12), r(6.35, 6), r(6.9, .6)], (.34, .5, fat, fat * 1.25), A, .42, C if i % 2 else A)
    for i in range(6):                                               # manto em diagonal: abre do ombro da tábua até o quadril do outro lado
        q = i / 5
        k.tube([P(2.2 + 2.2 * q, -2.5 + .7 * q, 28.3 - .7 * q), P(-.6 + 3. * q, -4.35 - .1 * q, 25.6 - 2.4 * q), P(-3.4 + 2. * q, -4.1 - .55 * q, 22.8 - 4.6 * q), P(-5.1 + .5 * q, -1.9 - .5 * q, 20.8 - 6.2 * q)],
               (.32, .52, .62, .5), C if i % 2 else A, .22, A)
    for i in range(5):                                               # pano que cai do braço da tábua
        k.tube([P(5.6 + .35 * i, -2.4 + i * .7, 20.6), P(6.1 + .3 * i, -2.2 + i * .8, 15), P(6 + .34 * i, -1.9 + i * .8, 8.6 - .7 * i)], (.62, .8, .55), A, .5, B)
    # braço da tocha com a manga aberta
    k.cone(P(-4.5, 0, 26.6), P(-6.1, -.4, 32.4), 2.5, 2.2, A, 1.1)
    for i in range(6):
        b = tau * i / 6
        k.tube([P(-4.3 + 1.7 * cos(b), 1.7 * sin(b) - .1, 25.6), P(-5.4 + 2.1 * cos(b), 2 * sin(b) - .3, 29.6), P(-6.2 + 2.25 * cos(b), 2.1 * sin(b) - .4, 33)], (.5, .45, .38), A, .5, C)
    k.cone(P(-6, -.4, 31), P(-7.1, -.8, 40.6), 1.62, 1.02, A, .3)
    k.ball(P(-7.2, -.9, 41.9), (1.25, 1.2, 1.35), A, .5)
    for i in range(4):
        k.tube([P(-8.3, -1, 41.2 + i * .52), P(-7.3, -2.3, 41.3 + i * .52), P(-6.2, -1.3, 41.4 + i * .52)], (.3, .36, .3), C, .12)
    k.cone(P(-7.2, -.9, 38.6), P(-7.2, -.9, 45.4), .55, .85, B, .15)
    # braço da tábua
    k.cone(P(4.4, -.2, 26.4), P(6.5, -1.4, 20.4), 2.1, 1.7, A, 1.)
    k.cone(P(6.5, -1.4, 20.4), P(4.7, -5, 20.6), 1.5, .95, A, .6)
    k.ball(P(4.4, -5.5, 20.7), (1.25, .9, .8), C, .3)
    # pescoço, rosto e cabelo
    k.cone(P(0, .1, 27.4), P(0, -.1, 32), 1.75, 1.5, A, .9)
    k.ball(P(0, -.35, 35), (2.35, 2.55, 2.75), A, .6)
    k.ball(P(0, -1.05, 33.2), (1.55, 1.6, 1.35), A, 1.)
    for s in (-1, 1):
        k.ball(P(s * .92, -3.06, 35.02), (.6, .48, .32), A, .4, cut=True)
        k.ball(P(s * .92, -2.42, 34.98), (.5, .3, .26), C, .06)
        k.tube([P(s * .32, -2.92, 35.5), P(s * .95, -2.88, 35.72), P(s * 1.6, -2.4, 35.46)], (.17, .2, .12), C, .16)
        k.ball(P(s * 1.15, -2.1, 34), (.7, .6, .62), A, .6)
        for i, (u, v) in enumerate(((0, 0), (.5, .35), (.95, .9))):   # cachos em ondas
            k.tube([P(s * .25, -2.55 + v, 37.2 - u * .2), P(s * (1.75 + .2 * i), -1.95 + v, 36.4), P(s * (2.45 + .16 * i), -1.2 + v, 34.9), P(s * (2.3 + .2 * i), -.7 + v, 33.2), P(s * (2.05 + .3 * i), -.2 + v, 31.6)], (.4, .56, .6, .55, .3), B, .22, C)
    k.tube([P(0, -2.85, 35.5), P(0, -3.2, 34.7), P(0, -3.42, 34.2)], (.2, .26, .36), C, .22)
    k.tube([P(-.62, -2.78, 33.28), P(0, -3.02, 33.36), P(.62, -2.78, 33.28)], (.1, .2, .1), C, .1)
    k.tube([P(-.5, -2.76, 32.98), P(0, -2.98, 32.94), P(.5, -2.76, 32.98)], (.1, .2, .1), C, .1)
    k.ball(P(0, -2.45, 32.35), (.6, .5, .45), A, .4)
    painted('cobre', *k.mesh(.17), rough=.42, coat=.15)
    crown, book = Mesh(), Mesh()
    crown.lathe([(2.6, 36.5), (2.95, 36.7), (3.1, 37.2), (3.3, 38.9), (3.45, 39.2), (3.2, 39.4), (2.7, 39)], y=-.1, sides=64, z=z0)
    crown.lathe([(2.7, 38.8), (2.1, 40), (.01, 40.6)], y=-.1, sides=40, z=z0)
    for i in range(15):                                              # janelinhas acesas da coroa
        a = -pi / 2 + (i - 7) * .2
        gold.box(3.18 * cos(a) - .2, 3.18 * cos(a) + .2, 3.18 * sin(a) - .3, 3.18 * sin(a), z0 + 37.55, z0 + 38.5)
    for i in range(7):
        t = (i - 3) * .42
        d = Vector((sin(t), 0, cos(t)))
        c = Vector((0, -.1, z0 + 37.4))
        crown.beam(c + d * 3., c + d * 8.6, .62, .1, 8)
    c, t = Vector((5.2, -5.6, z0 + 24.4)), -.2                        # tábua com friso
    ux, uz, uy = Vector((cos(t), 0, -sin(t))), Vector((sin(t), .24, cos(t))).normalized(), Vector((0, 1, -.24)).normalized()
    def slab(m, w, h, d0, d1):
        m.add([c + ux * a * w + uz * b * h + uy * d for d in (d0, d1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)])
    slab(book, 2.75, 4.3, -.5, .5)
    slab(crown, 2.2, 3.7, -.62, -.4)
    for h in (1.6, .5, -.6, -1.7):
        book.beam(c + ux * -1.4 + uz * h - uy * .66, c + ux * 1.4 + uz * h - uy * .66, .17, .17, 6)
    gold.lathe([(.7, 44.4), (1.5, 45.2), (2.9, 46.2), (3.05, 46.5), (3.05, 47.5), (2.75, 47.6), (1.6, 47.7)], -7.2, -.9, 32, z=z0)
    fogo = Clay()
    for x, y, pts, r in ((0, 0, ((0, 48.4), (.5, 51), (-.5, 53.6), (.3, 57.4)), (2.1, 2., 1.2, .08)), (-1.2, -.6, ((0, 48.2), (-.9, 50.4), (-.5, 53)), (1.3, 1., .08)), (1.3, -.5, ((0, 48.2), (.9, 50), (.7, 52.4)), (1.2, .9, .08))):
        fogo.tube([P(-7.2 + x + u, -.9 + y, z) for u, z in pts], r, '#ff9a24', .5, '#ffe98a')
    painted('chama', *fogo.mesh(.16), rough=.5, coat=0, glow=1.25)
    stone.make('pedra', material('pedra', '#e8b98a', .75, mottle=.4, second='#bd8268', scale=.25))
    dark.make('vao', material('vao', '#7a4656', .9))
    crown.make('coroa', material('coroa', '#8ce4c8', .42))
    book.make('tabua', material('tabua', '#5cc0a6', .45))
    gold.make('ouro', material('ouro', '#ffc84a', .25, .8, '#ffb52f', .5))
    ambient('#8478f4', '#ffa080', .55)
    light('SUN', (-220, -260, 190), (0, 0, 40), '#ffe2b4', 3.1, .04)
    light('SUN', (260, 40, 90), (0, 0, 40), '#ff7fc0', 2., .05)
    light('POINT', (-9.5, -8, z0 + 51), (0, 0, 0), '#ffb84a', 1500, 1)
    shoot(path, (620, 1240), (-30, -420, 34), (0, 0, 40.4), lens=136, samples=40)


CAIS = ('#8478f4', '#ff9f88', .62), [((-300, -400, 260), '#ffd2a4', 2.2), ((400, -200, 160), '#ff7fc0', .9)]


def veleiro(path):
    """Barquinho a vela do rio Hudson."""
    g = lambda y: 1823 - y
    def build(m):
        def vela(name, pts, y=0, barriga=5):
            (ax, ay), (bx, by), (cx, cy) = pts
            n = 10
            v = [(ax + (bx - ax) * i / n + (cx - bx) * i / n * j / n, y - barriga * sin(pi * i / n) * (1 - j / n * .5), g(ay + (by - ay) * i / n + (cy - by) * i / n * j / n)) for i in range(n + 1) for j in range(n + 1)]
            m[name].add(v, [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)], True)
        rows = []
        for q, (h, w) in enumerate(((66, 1.), (72, .96), (79, .84), (84, .6))):      # casco
            rows.append([(39 + 36 * w * cos(a) * (1.1 if cos(a) > 0 else .92), 11 * w * sin(a), g(h - (5 * max(0, cos(a)) ** 3 if q == 0 else 0))) for a in (tau * i / 40 for i in range(40))])
        m['hull'].add([p for r in rows for p in r], [(k * 40 + i, k * 40 + (i + 1) % 40, (k + 1) * 40 + (i + 1) % 40, (k + 1) * 40 + i) for k in range(3) for i in range(40)], True)
        m['trim'].add(rows[0], [tuple(range(40))])
        for a, b in zip(rows[0], rows[0][1:] + rows[0][:1]):
            m['trim'].beam(a, b, 1.5, 1.5, 6)
        m['mast'].beam((37, 0, g(66)), (37, 0, g(4)), 1.5, 1., 10)
        m['mast'].beam((37, 0, g(58)), (8, -2, g(57)), 1.1, .9, 8)
        vela('sail', ((36, 7), (8, 55), (35.4, 55)))
        vela('jib', ((39, 13), (70, 60), (40, 58)), 0, 4)
        m['flag'].add([(37, 0, g(3)), (49, -1, g(6)), (37, 0, g(10))], [(0, 2, 1)])
        m['lamp'].ball((66, -4, g(62)), 2.1, 12)
    moving(path, build, dict(hull=dict(color='#e23a3a', rough=.35), trim=dict(color='#fff0d6', rough=.5), mast=dict(color='#b9713c', rough=.6), sail=dict(color='#fff6e6', rough=.7), jib=dict(color='#ffcf6a', rough=.7),
                             flag=dict(color='#ff4f6a', rough=.6), lamp=dict(color='#fff0b0', glow='#ffd060', power=1.6)), (-2, -2, 82, 88), *CAIS, scale=2.6)


def balsa(path):
    """A balsa laranja de Staten Island, com as janelas acesas."""
    g = lambda y: 1823 - y
    def build(m):
        def casco(name, y0, y1, w0, w1, d):
            rows = [[(60 + w * (abs(cos(a)) ** .55) * (1 if cos(a) > 0 else -1), d * (abs(sin(a)) ** .8) * (1 if sin(a) > 0 else -1), g(h)) for a in (tau * i / 48 for i in range(48))] for h, w in ((y0, w0), (y1, w1))]
            m[name].add(rows[0] + rows[1], [(i, (i + 1) % 48, 48 + (i + 1) % 48, 48 + i) for i in range(48)] + [tuple(range(48))], True)
        casco('hull', 44, 58, 58, 52, 13)
        casco('white', 41.6, 44, 58.6, 58.6, 13.4)
        for w, y0, y1 in ((50, 27, 42), (43, 14, 27)):
            m['body'].box(60 - w, 60 + w, -10, 10, g(y1), g(y0))
            m['white'].box(60 - w - 2, 60 + w + 2, -11.4, 11.4, g(y0 + .4), g(y0 - 1.8))
            n = round(w / 5.2)
            for k in range(n):
                x = 60 - w + (k + .5) * 2 * w / n
                m['lamp'].box(x - 3, x + 3, -10.5, -9.9, g(y1 - 4.6), g(y0 + 3.4))
        m['white'].box(48, 72, -7, 7, g(12.4), g(5))
        m['lamp'].box(50, 70, -7.5, -7, g(10.6), g(7))
        for x in (34, 86):
            m['body'].beam((x, 0, g(12.4)), (x, 0, g(1)), 4.2, 3.8, 18)
            m['dark'].beam((x, 0, g(3.4)), (x, 0, g(-.4)), 4.1, 4.1, 18)
    moving(path, build, dict(hull=dict(color='#f0701c', rough=.4), body=dict(color='#ff9030', rough=.45), white=dict(color='#fff2dc', rough=.5), dark=dict(color='#3a2a5c', rough=.6), lamp=dict(color='#ffe9a8', glow='#ffc850', power=1.5)),
           (-2, -4, 122, 62), *CAIS, scale=2.4)
