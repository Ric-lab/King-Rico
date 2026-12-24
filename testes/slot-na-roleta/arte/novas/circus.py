FOGO = [((-460, -520, 380), '#ffe8c4', 2.5), ((420, -200, 200), '#ff8fd0', .8)]


def cena(path, m, looks):
    for n, look in looks.items():
        if m[n].v:
            m[n].make(n, material(n, **look))
    ambient('#b3a6ff', '#ffb09a', .6)
    for at, color, power in FOGO:
        light('SUN', at, (0, 0, 0), color, power, .06)
    shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=24)


LISO = dict(gold=GOLD, red=dict(color='#d3142f', rough=.45), cream=dict(color='#fff0d8', rough=.5), blue=dict(color='#2750d8', rough=.4), bulb=dict(color='#fff2c8', rough=.3, glow='#ffd884', power=.8),
            dentro=dict(color='#8a2a12', rough=.8, glow='#ff9a2e', power=.55), luz=dict(color='#ffd88a', rough=.4, glow='#ffc255', power=.9))


def giro(x, y, r, n, turn=.5, frente=.15):
    """Os n gomos de um tambor que aparecem para quem olha: (k, ponto(u, v, para fora))."""
    for k in range(n):
        a = tau * (k + turn) / n
        if sin(a) < frente:
            yield k, (lambda u, v, d, c=cos(a), s=sin(a): (x + (r + d) * c - u * s, y + (r + d) * s + u * c, U(v)))


def sanefa(m, x, y, r, n, v, fundo, cores=('red', 'blue')):
    """Meias-luas com debrum de ouro e uma lâmpada em cada encontro, como no carrossel."""
    w = pi * r / n * 1.03
    half = [(-w, v)] + [(-w * cos(pi * i / 10), v + fundo * .4 + fundo * .6 * sin(pi * i / 10)) for i in range(11)] + [(w, v)]
    for k, P in giro(x, y, r, n, frente=.2):
        m[cores[k % 2]].add([P(u, q, 3) for u, q in half], [tuple(range(len(half)))])
        for a, b in zip(half[1:-1], half[2:-1]):
            m['gold'].beam(P(*a, 3.4), P(*b, 3.4), 1.3, 1.3, 6)
        m['bulb'].ball(P(w, v - 4, 8), 3.6, 14)


def degrau(m, x, y, r, v, alto, enfeite, n):
    """Um andar do estrado: beira de ouro e, na frente, losangos (creme) ou festão com lâmpadas (veludo)."""
    m['gold'].lathe([(r - 8, U(v + 11)), (r + 5, U(v + 9)), (r + 7, U(v + 4)), (r + 4, U(v)), (r - 60, U(v - 1))], x, y, 160)
    m['cream' if enfeite == 'losango' else 'red'].lathe([(r, U(v + alto)), (r, U(v + 6))], x, y, 160)
    meio = v + 6 + (alto - 6) / 2
    for k, P in giro(x, y, r, n, frente=.1):
        w = pi * r / n
        if enfeite == 'losango':
            q = (alto - 6) / 60
            m['red' if k % 2 else 'blue'].add([P(u * q, meio + z * q, 1) for u, z in ((-15, 0), (0, -18), (15, 0), (0, 18))], [(3, 2, 1, 0)])
            m['gold'].ball(P(w, meio, 1), 3.2 * q, 12)
        else:
            pts = [(-w * cos(pi * i / 12), v + 16 + (alto - 46) * sin(pi * i / 12)) for i in range(13)]
            for a, b in zip(pts, pts[1:]):
                m['gold'].beam(P(*a, 2), P(*b, 2), 2.4, 2.4, 8)
            m['gold'].ball(P(w, v + 16, 3), 5, 14)
            m['bulb'].ball(P(0, meio + 20, 3), 4.2, 14)


def tenda(path):
    """A lona do circo, à esquerda do King, na mesma família do carrossel: gomos vermelhos e creme, sanefa, lâmpadas, porta aberta e estrado."""
    reset()
    m = {n: Mesh() for n in LISO}
    x, y, r, pe, beira = 164, 300, 92, 462, 384                          # eixo, raio da parede, pé e altura da sanefa
    porta = -pi / 2 + .3                                                 # a entrada olha para o King
    turned('parede', [(r, U(pe)), (r, U(pe - 30)), (r - 2, U(beira))], x, y, (RED, CREAM), 20, .015, twist=0, rough=.55)
    turned('telhado', [(r + 15, U(beira)), (r - 4, U(beira - 17)), (r - 36, U(beira - 46)), (r - 60, U(beira - 80)), (r - 74, U(beira - 112)), (r - 79, U(beira - 128))], x, y, (RED, CREAM), 20, .03, 3., ring=.035, rough=.5)
    turned('cupula', [(11, U(beira - 128)), (14.5, U(beira - 133)), (13.5, U(beira - 140)), (7, U(beira - 147)), (1.5, U(beira - 150))], x, y, ('#2a55e0', CREAM), 10, .05, ring=.05)
    m['gold'].lathe([(r + 13, U(beira + 6)), (r + 18, U(beira + 3)), (r + 18, U(beira - 3)), (r + 11, U(beira - 6))], x, y, 96)
    m['gold'].lathe([(13, U(beira - 126)), (17, U(beira - 128)), (17, U(beira - 131)), (13, U(beira - 133))], x, y, 48)
    sanefa(m, x, y, r + 15, 20, beira + 4, 20)
    for k in range(20):                                                  # lâmpadas nas costuras do telhado
        a = tau * k / 20
        if sin(a) < -.1:
            for q, v in ((r - 10, beira - 21), (r - 33, beira - 45), (r - 53, beira - 74)):
                m['bulb'].ball((x + (q + 3) * cos(a), y + (q + 3) * sin(a), U(v)), 2.8, 12)
    c, s = cos(porta), sin(porta)
    P = lambda u, v, d: (x + (r + d) * c - u * s, y + (r + d) * s + u * c, U(v))
    arco = lambda w, h, d: [P(u, v, d) for u, v in [(-w, pe), (w, pe)] + [(w * cos(pi * i / 14), h - w * .9 * sin(pi * i / 14)) for i in range(15)]]
    for nome, w, h, d in (('gold', 34, 424, 6), ('dentro', 29, 426, 7), ('luz', 15, 440, 8)):                          # porta: moldura, dentro escuro e luz no fundo
        m[nome].add(arco(w, h, d), [tuple(range(17))])
    for lado in (-1, 1):                                                 # cortina azul puxada para cada lado
        fio = [(lado * (31 - 20 * (1 - t) ** 1.7 - 2 * t), 398 + (pe - 398) * t) for t in (i / 12 for i in range(13))]
        fora = [(lado * 31, v) for _, v in fio]
        m['blue'].add([P(*q, 10 + 2.5 * sin(i * 1.3)) for i, q in enumerate(fio)] + [P(*q, 11) for q in fora], [(i, i + 1, i + 14, i + 13) if lado < 0 else (i + 13, i + 14, i + 1, i) for i in range(12)], True)
        for a, b in zip(fio, fio[1:]):
            m['gold'].beam(P(*a, 12.4), P(*b, 12.4), 1.5, 1.5, 6)
        m['gold'].beam(P(lado * 34, pe, 9), P(lado * 34, 420, 9), 2.4, 2.4, 10)
        m['gold'].ball(P(lado * 34, 416, 9), 4.4, 14)
    topo = beira - 150
    m['gold'].beam((x, y, U(topo + 2)), (x, y, U(topo - 44)), 1.8, 1.4, 10)
    m['gold'].ball((x, y, U(topo - 46)), 3.6, 14)
    v = [(x + 2 + 40 * t, y - 3 - 5 * sin(t * 5), U(topo - 42 + h * (1 - t * .86) + 10 * t + 3 * sin(t * 6))) for h in (0, 26) for t in (i / 12 for i in range(13))]
    m['red'].add(v, [(i, i + 13, i + 14, i + 1) for i in range(12)], True)
    degrau(m, x, y, 112, pe, 40, 'losango', 18)
    degrau(m, x, y, 140, pe + 36, 66, 'festao', 18)
    m['gold'].lathe([(156, U(pe + 113)), (171, U(pe + 111)), (173, U(pe + 106)), (170, U(pe + 102)), (100, U(pe + 101))], x, y, 160)
    turned('saia', [(168, U(960)), (168, U(760)), (168, U(pe + 108))], x, y, (RED, CREAM), 30, .02, rough=.5)
    cena(path, m, LISO)


def palco(path):
    """O estrado do carrossel: três degraus redondos que descem até a roda, no lugar do gramado."""
    reset()
    m = {n: Mesh() for n in LISO}
    x, y = 650, 400
    degrau(m, x, y, 196, 312, 60, 'losango', 26)
    degrau(m, x, y, 232, 366, 78, 'festao', 24)
    m['gold'].lathe([(264, U(451)), (277, U(449)), (279, U(444)), (276, U(440)), (212, U(439))], x, y, 160)
    turned('saia', [(268, U(960)), (268, U(700)), (268, U(446))], x, y, (RED, CREAM), 44, .02, rough=.5)
    cena(path, m, LISO)
