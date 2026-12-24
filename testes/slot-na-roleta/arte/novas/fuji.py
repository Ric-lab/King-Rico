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


def baleia(path):
    """Baleia simpática virada para o King: dorso azul, barriga clara com sulcos, olho vivo, nadadeira e cauda para cima."""
    DORSO, LUZ, BARRIGA = '#3a78e0', '#5a9cf4', '#f4f0ff'
    def forma(k):
        P = lambda x, y, z=0.: (x, z, -y)
        k.ball(P(50, 58), (43, 30, 33), DORSO, 0)
        k.ball(P(76, 60), (40, 25, 27), DORSO, 14)
        k.tube([P(98, 62), P(122, 60), P(138, 44), P(142, 27)], (20, 13, 7, 4.6), DORSO, 9)
        for s in (-1, 1):                                            # cauda
            k.tube([P(142, 28), P(142 + s * 11, 17, s * -3), P(142 + s * 25, 13, s * -5)], (4.6, 6.4, 1.6), LUZ, 3.5, DORSO, flat=.6)
        k.ball(P(45, 74, -7), (38, 27, 19), BARRIGA, 2)
        k.ball(P(72, 78, -4), (34, 22, 13), BARRIGA, 6)
        for i in range(6):                                           # sulcos da barriga
            k.tube([P(12 + i * 3, 74 + i * 3.4, -26 + i * 1.2), P(44, 78 + i * 3, -34.6 + i * 1.8), P(82, 80 + i * 2.6, -28 + i * 1.6)], (.9, 1.2, .7), '#c3bdf0', .5)
        k.tube([P(9, 64, -18), P(22, 69, -27.5), P(40, 66, -32), P(50, 58, -30.4)], (1.3, 1.7, 1.7, 1.1), '#22408f', .4)      # sorriso
        k.ball(P(54, 50, -27.6), (6.6, 3.4, 7.4), '#ffffff', .4)
        k.ball(P(52.6, 50.6, -30.2), (4.3, 2.2, 5.2), '#1b1c4a', .2)
        k.ball(P(51, 48.4, -32), (1.5, .9, 1.7), '#ffffff', .1)
        k.ball(P(62, 60, -27), (5, 2, 3.4), '#ff9ab8', 1.4)
        k.tube([P(74, 72, -24), P(86, 84, -34), P(98, 88, -36)], (8, 7.4, 2.2), LUZ, 2.4, DORSO, flat=.6)      # nadadeira
        k.ball(P(48, 26, -4), (5, 4, 2.4), '#22408f', 1.2)           # respiro
        for x, y, z, r in ((30, 36, -17, 2.6), (38, 31, -16, 1.8), (82, 42, -17, 2.2), (92, 46, -15, 1.5), (72, 38, -17, 1.4)):
            k.ball(P(x, y, z), r, LUZ, .8)
    foto(path, (0, 0, 172, 112), None, forma, 2.2, rough=.22, coat=.5)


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


def esguicho(path, quadros=20):
    """O sopro da baleia, como um chafariz: jatos finos que sobem, abrem para os lados e caem em gotas (um PNG por quadro)."""
    from pathlib import Path
    for q in range(quadros):
        t = (q + 1) * .115                                           # segundos desde o começo do sopro, que dura 0,95 s
        def forma(k):
            for i, (lado, forca) in enumerate(((-1., .84), (-.6, .95), (-.2, 1.02), (.2, 1.), (.6, .96), (1., .86))):
                onde = lambda v: (58 + lado * (2.5 + 33 * v * (1 + .5 * v)), 3 * (i % 2), -(112 - 232 * forca * v + 158 * v * v))
                fim = 232 * forca / 158                              # tempo de voo até voltar à água
                novo, velho, cheio = max(0., t - .95), min(t, fim), fim * .58
                if velho - novo > .05 and novo < cheio:              # trecho cheio do jato
                    pts = [novo + (min(velho, cheio) - novo) * j / 7 for j in range(8)]
                    k.tube([onde(v) for v in pts], [3.7 - 1.3 * v / fim for v in pts], '#ffffff' if i % 2 else '#c4e8ff', .5, '#8fd2ff' if i % 2 else '#ffffff', n=5)
                for j in range(12):                                  # gotas soltas na descida
                    v = cheio + .05 + j * .085 + .03 * (i % 3)
                    if novo <= v <= velho:
                        x, y, z = onde(v)
                        k.ball((x + (j % 3 - 1) * 2.4, y, z), (2.3 - .1 * j, 2.3 - .1 * j, 3. - .12 * j), '#ffffff' if (i + j) % 2 else '#a8dcff', .1)
            k.ball((58, 0, -114), (7.5, 5, 2.4), '#ffffff', 1.)
        foto(Path(path).with_name(f'{Path(path).stem}-{q:02d}.png'), (0, 0, 116, 116), None, forma, 1.5, 12, rough=.12, coat=.5, passo=.7)
