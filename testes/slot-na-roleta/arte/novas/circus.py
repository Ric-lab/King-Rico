FOGO = [((-460, -520, 380), '#ffe8c4', 2.5), ((420, -200, 200), '#ff8fd0', .8)]


def cena(path, m, looks):
    for n, look in looks.items():
        if m[n].v:
            m[n].make(n, material(n, **look))
    ambient('#b3a6ff', '#ffb09a', .6)
    for at, color, power in FOGO:
        light('SUN', at, (0, 0, 0), color, power, .06)
    shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=24)


LISO = dict(gold=GOLD, red=dict(color='#d3142f', rough=.45), cream=dict(color='#fff0d8', rough=.5), blue=dict(color='#2750d8', rough=.4), bulb=dict(color='#fff2c8', rough=.3, glow='#ffd884', power=.8))


def tenda(path, cores=('#ffb21f', '#fff3d8'), aba=RED):
    """A lona grande do circo, à esquerda do King: gomos listrados, sanefa em meia-lua, lâmpadas e bandeira."""
    reset()
    m = {n: Mesh() for n in LISO}
    x, y, r = 178, 300, 128
    turned('parede', [(r - 8, U(760)), (r - 8, U(640)), (r - 8, U(446))], x, y, cores, 28, .02, rough=.6)
    turned('telhado', [(r + 4, U(446)), (r - 22, U(421)), (r - 62, U(380)), (r - 96, U(336)), (r - 113, U(300)), (r - 119, U(284))], x, y, cores, 28, .025, 3., ring=.03, rough=.5)
    m['gold'].lathe([(r + 2, U(452)), (r + 7, U(449)), (r + 7, U(443)), (r, U(440))], x, y, 96)
    n = 28
    for k in range(n):
        a = tau * (k + .5) / n
        c, s = cos(a), sin(a)
        if s > .2:
            continue
        P = lambda u, v, d: (x + (r + d) * c - u * s, y + (r + d) * s + u * c, U(v))
        w = pi * r / n * 1.03
        half = [(-w, 450)] + [(-w * cos(pi * i / 10), 458 + 13 * sin(pi * i / 10)) for i in range(11)] + [(w, 450)]
        m['red' if k % 2 else 'blue'].add([P(u, v, 3) for u, v in half], [tuple(range(len(half)))])
        for (u, v), (p, q) in zip(half[1:-1], half[2:-1]):
            m['gold'].beam(P(u, v, 3.4), P(p, q, 3.4), 1.4, 1.4, 6)
        m['bulb'].ball(P(w, 446, 9), 3.4, 14)
    m['gold'].beam((x, y, U(290)), (x, y, U(232)), 2.2, 1.6, 10)
    m['gold'].ball((x, y, U(230)), 4, 16)
    v = [(x + 2 + 46 * t, y - 3 - 5 * sin(t * 5), U(236 + h * (1 - t * .86) + 11 * t + 3 * sin(t * 6))) for h in (0, 30) for t in (i / 12 for i in range(13))]
    m['red'].add(v, [(i, i + 13, i + 14, i + 1) for i in range(12)], True)
    cena(path, m, LISO)


def palco(path):
    """O estrado do carrossel: três degraus redondos que descem até a roda, no lugar do gramado."""
    reset()
    m = {n: Mesh() for n in LISO}
    x, y = 650, 400
    def lip(r, v):
        m['gold'].lathe([(r - 8, U(v + 11)), (r + 5, U(v + 9)), (r + 7, U(v + 4)), (r + 4, U(v)), (r - 60, U(v - 1))], x, y, 160)
    def ring(r, n, turn=.5):
        for k in range(n):
            a = tau * (k + turn) / n
            if sin(a) < .1:
                yield k, (lambda u, v, d, c=cos(a), s=sin(a): (x + (r + d) * c - u * s, y + (r + d) * s + u * c, U(v)))
    r = 196                                                          # primeiro degrau: creme com losangos
    lip(r, 312)
    m['cream'].lathe([(r, U(372)), (r, U(318))], x, y, 160)
    for k, P in ring(r, 26):
        m['red' if k % 2 else 'blue'].add([P(u, v, 1) for u, v in ((-15, 344), (0, 326), (15, 344), (0, 362))], [(3, 2, 1, 0)])
        m['gold'].ball(P(23.7, 344, 1), 3.2, 12)
    r = 232                                                          # segundo: veludo com festão de ouro e lâmpadas
    lip(r, 366)
    m['red'].lathe([(r, U(444)), (r, U(372))], x, y, 160)
    for k, P in ring(r, 24):
        w = pi * r / 24
        pts = [(-w * cos(pi * i / 12), 382 + 26 * sin(pi * i / 12)) for i in range(13)]
        for a, b in zip(pts, pts[1:]):
            m['gold'].beam(P(*a, 2), P(*b, 2), 2.4, 2.4, 8)
        m['gold'].ball(P(w, 382, 3), 5, 14)
        m['bulb'].ball(P(0, 426, 3), 4.2, 14)
    lip(272, 440)
    turned('saia', [(268, U(760)), (268, U(600)), (268, U(446))], x, y, (RED, CREAM), 44, .02, rough=.5)
    cena(path, m, LISO)


def mureta(path):
    """A mureta do picadeiro, nos cantos de baixo: veludo, estrelas e debrum de ouro."""
    def build(m):
        m['red'].box(-20, 883, 40, 60, U(1330), U(1232))
        for v, h in ((1222, 14), (1310, 10)):
            m['gold'].beam((-20, 34, U(v + h / 2)), (883, 34, U(v + h / 2)), h / 2, h / 2, 16)
        for k in range(12):
            cx = 431.5 + (k - 5.5) * 76
            star = [(cx + r * sin(tau * i / 10), 1272 - r * cos(tau * i / 10)) for i, r in ((i, 9.5 if i % 2 else 24) for i in range(10))]
            m['gold'].add([(a, 36, U(b)) for a, b in star] + [(cx, 28, U(1272))], [(10, (i + 1) % 10, i) for i in range(10)])
            m['bulb'].ball((cx + 38, 32, U(1272)), 5, 14)
    flat(path, build, dict(gold=GOLD, red=LISO['red'], bulb=LISO['bulb']), ('#b3a6ff', '#ffb09a', .6), FOGO)
