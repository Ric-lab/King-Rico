AGUA = ('#bfe0ff', '#ffd8dc', .75), [((-420, -430, 420), '#fff2dc', 2.3), ((420, -160, 200), '#ff9ac0', .7)]


def frame(path, on=True):
    """As colunas de torii e a cerejeira, agora sem lanterna nenhuma."""
    global lantern, light
    old = lantern, light
    lantern = lambda *a: None
    light = lambda kind, *a, **k: None if kind == 'POINT' else old[1](kind, *a, **k)
    _frame(path, on)
    lantern, light = old


def foto(path, box, looks, forma, scale=2.4, samples=24, **pele):
    """Bicho de argila, em pixels do quadro (y para baixo), fotografado no recorte box."""
    from clay import Clay, painted
    reset()
    k = Clay()
    forma(k)
    painted('bicho', *k.mesh(pele.pop('passo', .55)), **pele)
    ambient(*AGUA[0])
    for at, color, power in AGUA[1]:
        light('SUN', at, (0, 0, 0), color, power, .06)
    x0, y0, x1, y1 = box
    c = ((x0 + x1) / 2, 0, -(y0 + y1) / 2)
    shoot(path, (round((x1 - x0) * scale), round((y1 - y0) * scale)), (c[0], -900, c[2]), c, ortho=x1 - x0, samples=samples)


def carpa(path):
    """Carpa koi laranja e branca, em arco, no meio do pulo."""
    def forma(k):
        P = lambda x, y, z=0.: (x, z, -y)
        L, B, N = '#ff7a1e', '#fff6ec', '#ffb43a'
        k.tube([P(10, 30), P(24, 19), P(42, 16), P(58, 24), P(66, 34)], (6, 10.6, 10, 5.4, 2.4), B, 0)
        k.tube([P(12, 26, -2), P(24, 13.6, -2), P(42, 10.6, -2), P(57, 21, -1)], (4.6, 7.2, 6.6, 3.4), L, 1.2)
        k.tube([P(65, 33), P(75, 33, -1), P(84, 27, -3)], (2.6, 4.8, 1.2), L, 1.6, N, flat=.45)
        k.tube([P(65, 33), P(71, 43, 1), P(74, 53, 3)], (2.6, 4.8, 1.2), L, 1.6, N, flat=.45)
        k.tube([P(28, 8), P(38, 1), P(48, 6)], (2, 4.4, 1.4), N, 1.6, L, flat=.4)
        k.tube([P(26, 25, -8), P(30, 34, -13), P(37, 40, -15)], (2.4, 4, 1.2), N, 1.2, L, flat=.5)
        k.ball(P(15.6, 23, -8.4), (3, 1.6, 3), '#ffffff', .2)
        k.ball(P(15, 23.2, -9.8), (1.8, 1, 1.9), '#1b1c3a', .1)
        for s in (0, 5):
            k.tube([P(7, 32 + s * .3, -3), P(4, 37 + s * .5, -5), P(6 + s, 41, -6)], (.9, .7, .4), N, .3)
    foto(path, (-2, -6, 90, 58), None, forma, 2.4, rough=.2, coat=.6, passo=.4)
