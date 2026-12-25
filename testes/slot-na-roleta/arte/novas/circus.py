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


def lona(m, x, y):
    """A tenda do circo, herói do lado esquerdo: poucos gomos, largos, em vermelho e creme, para ler de longe; frontão azul com estrela de ouro sobre a porta."""
    r, pe, beira, n = 92, 462, 380, 12                                   # raio da parede, pé, altura da sanefa e gomos
    alto = 152                                                           # do beiral até a cúpula
    porta = -pi / 2 + .2                                                 # a entrada olha para o King
    turned('parede', [(r, U(pe)), (r, U(pe - 30)), (r - 2, U(beira))], x, y, (RED, CREAM), n, .012, twist=0, rough=.55)
    perfil = [(r + 17, 0), (r - 2, 16), (r - 31, 45), (r - 55, 80), (r - 71, 114), (r - 77, 130)]
    turned('telhado', [(q, U(beira - v)) for q, v in perfil], x, y, (RED, CREAM), n, .028, 3., ring=.03, rough=.5)
    turned('cupula', [(13, U(beira - 129)), (18, U(beira - 134)), (17, U(beira - 142)), (9, U(beira - 150)), (1.5, U(beira - alto - 1))], x, y, ('#2a55e0', CREAM), 10, .05, ring=.05)
    m['gold'].lathe([(r + 15, U(beira + 7)), (r + 21, U(beira + 4)), (r + 21, U(beira - 4)), (r + 12, U(beira - 7))], x, y, 96)
    m['gold'].lathe([(15, U(beira - 125)), (21, U(beira - 128)), (21, U(beira - 133)), (15, U(beira - 135))], x, y, 48)
    sanefa(m, x, y, r + 17, n, beira + 5, 26)
    for k in range(n):                                                   # uma linha de lâmpadas em cada costura do telhado
        a = tau * k / n
        if sin(a) < -.1:
            for q, v in ((r - 10, 23), (r - 32, 47), (r - 51, 74), (r - 66, 105)):
                m['bulb'].ball((x + (q + 3) * cos(a), y + (q + 3) * sin(a), U(beira - v)), 3.1, 12)
    c, s = cos(porta), sin(porta)
    P = lambda u, v, d: (x + (r + d) * c - u * s, y + (r + d) * s + u * c, U(v))
    arco = lambda w, h, d: [P(u, v, d) for u, v in [(-w, pe), (w, pe)] + [(w * cos(pi * i / 14), h - w * .9 * sin(pi * i / 14)) for i in range(15)]]
    for nome, w, h, d in (('gold', 36, 438, 6), ('dentro', 30, 439, 7), ('luz', 17, 450, 8)):                          # porta: moldura, dentro escuro e luz no fundo
        m[nome].add(arco(w, h, d), [tuple(range(17))])
    for lado in (-1, 1):                                                 # cortina azul puxada para cada lado
        fio = [(lado * (31 - 20 * (1 - t) ** 1.7 - 2 * t), 412 + (pe - 412) * t) for t in (i / 12 for i in range(13))]
        fora = [(lado * 31, v) for _, v in fio]
        m['blue'].add([P(*q, 10 + 2.5 * sin(i * 1.3)) for i, q in enumerate(fio)] + [P(*q, 11) for q in fora], [(i, i + 1, i + 14, i + 13) if lado < 0 else (i + 13, i + 14, i + 1, i) for i in range(12)], True)
        for a, b in zip(fio, fio[1:]):
            m['gold'].beam(P(*a, 12.4), P(*b, 12.4), 1.6, 1.6, 6)
    chapa = 388                                                          # frontão: meia-lua azul com debrum de ouro, lâmpadas e a estrela
    meia = lambda q, d: [P(q * cos(pi * i / 20), chapa - q * sin(pi * i / 20), d) for i in range(21)]
    for nome, q, d in (('gold', 45, 26), ('blue', 39, 28)):
        m[nome].add([P(-q, chapa + 14, d), P(q, chapa + 14, d)] + meia(q, d), [tuple(range(23))])
    m['gold'].beam(P(-46, chapa + 13, 28), P(46, chapa + 13, 28), 3.4, 3.4, 10)
    for i in range(9):
        m['bulb'].ball(P(42 * cos(pi * i / 8), chapa - 42 * sin(pi * i / 8), 30), 3.6, 14)
    estrela = [P(q * sin(tau * i / 10), chapa - 13 - q * cos(tau * i / 10), 30) for i in range(10) for q in ((19 if i % 2 == 0 else 8.4),)]
    m['estrela'].add([P(0, chapa - 13, 35)] + estrela, [(0, 1 + (i + 1) % 10, 1 + i) for i in range(10)])
    topo = beira - alto
    m['gold'].beam((x, y, U(topo + 2)), (x, y, U(topo - 40)), 2.2, 1.7, 10)
    m['gold'].ball((x, y, U(topo - 42)), 4.4, 14)
    v = [(x + 2 + 46 * t, y - 3 - 5 * sin(t * 5), U(topo - 38 + h * (1 - t * .86) + 11 * t + 3 * sin(t * 6))) for h in (0, 30) for t in (i / 12 for i in range(13))]
    m['flamula'].add(v, [(i, i + 13, i + 14, i + 1) for i in range(12)], True)


SOBE = 640                                                              # a câmera olha um pouco de cima: o piso aparece e as peças pisam nele
CHAO = 484                                                              # altura do piso, em pontos da peça

def aro(m, nome, c, r, fio, n=28):
    p = [(c[0] + r * cos(tau * i / n), c[1], c[2] + r * sin(tau * i / n)) for i in range(n + 1)]
    for a, b in zip(p, p[1:]):
        m[nome].beam(a, b, fio, fio, 8)


def carrocinha(m, x, y, s=1.):
    """Carrinho de pipoca: caixa vermelha com frisos de ouro, vitrine cheia de pipoca, toldo azul e creme, para não se confundir com a tenda, e duas rodas."""
    z0 = U(CHAO)
    P = lambda u, d, h: (x + u * s, y + d * s, z0 + h * s)
    def caixa(nome, a, b, d0, d1, h0, h1, topo=1.):
        m[nome].box(x + a * s, x + b * s, y + d0 * s, y + d1 * s, z0 + h0 * s, z0 + h1 * s, topo)
    caixa('red', -34, 34, -20, 20, 17, 54)
    for h in (17, 52):
        caixa('gold', -36, 36, -22, 22, h, h + 4)
    for u in (-17, 17):                                                  # losangos na frente, como no carrossel
        m['cream'].add([P(u - 10, -20.6, 36.5), P(u, -20.6, 24), P(u + 10, -20.6, 36.5), P(u, -20.6, 49)], [(0, 1, 2, 3)])
    caixa('luz', -29, 29, -13, 17, 56, 90)                               # vitrine acesa
    sorte = random.Random(4)
    for k in range(150):
        u, h = sorte.uniform(-28, 28), sorte.uniform(57, 74)
        h = min(h, 77 - (u / 28) ** 2 * 11)
        m['milho' if k % 4 else 'milho2'].ball(P(u, sorte.uniform(-17, -13), h), sorte.uniform(3.2, 4.6) * s, 10)
    for u in (-31, 31):
        for d in (-18, 18):
            m['gold'].beam(P(u, d, 54), P(u, d, 94), 2 * s, 2 * s, 8)
    n = 7                                                                # toldo: gomos com a ponta redonda
    for k in range(n):
        a, b = -42 + 84 * k / n, -42 + 84 * (k + 1) / n
        nome = 'cream' if k % 2 else 'blue'
        m[nome].add([P(a, -28, 95), P(b, -28, 95), P(b * .5, 0, 116), P(a * .5, 0, 116)], [(0, 1, 2, 3)])
        m[nome].add([P(b, 28, 95), P(a, 28, 95), P(a * .5, 0, 116), P(b * .5, 0, 116)], [(0, 1, 2, 3)])
        meio, w = (a + b) / 2, (b - a) / 2
        m[nome].add([P(a, -28, 95), *[P(meio - w * cos(pi * i / 10), -28.4, 90 - 6 * sin(pi * i / 10)) for i in range(11)], P(b, -28, 95)], [tuple(range(13))])
        m['bulb'].ball(P(b, -29.5, 94), 2.4 * s, 10) if k < n - 1 else None
    for q in (-42, 42):
        m['blue'].add([P(q, -28, 95), P(q, 28, 95), P(q * .5, 0, 116)], [(0, 1, 2) if q > 0 else (2, 1, 0)])
    m['gold'].beam(P(-21, 0, 116), P(21, 0, 116), 2.6 * s, 2.6 * s, 10)
    m['gold'].ball(P(0, 0, 121), 5 * s, 16)
    for u in (-20, 20):                                                  # rodas
        c = P(u, -25, 15)
        aro(m, 'gold', c, 14 * s, 2.3 * s)
        for i in range(8):
            a = tau * i / 8
            m['cream'].beam(c, (c[0] + 13 * s * cos(a), c[1], c[2] + 13 * s * sin(a)), 1.2 * s, 1.2 * s, 6)
        m['red'].ball((c[0], c[1] - 1.5 * s, c[2]), 4 * s, 14)
    m['gold'].beam(P(34, 0, 46), P(50, 0, 52), 2 * s, 2 * s, 8)
    m['red'].beam(P(50, -14, 52), P(50, 14, 52), 2.8 * s, 2.8 * s, 10)


CORES = dict(LISO, milho=dict(color='#fff3cf', rough=.7), milho2=dict(color='#ffd267', rough=.7), estrela=dict(color='#ffd23e', rough=.35, glow='#ffb52e', power=.25), flamula=dict(color='#ffc62e', rough=.5),
             tapete=dict(color='#c8142e', rough=.8))


def carrinho(path):
    """Os três carros da montanha-russa, vistos de lado: o da frente com bico."""
    reset()
    m = {n: Mesh() for n in LISO}
    for k, nome in enumerate(('red', 'gold', 'blue')):
        x = 38 * k + 19
        frente = 15 if k else 18
        casco = [(x - 15, 4), (x + frente - 5, 4), (x + frente, 8), (x + frente - (2 if k else 5), 15), (x + 6, 16), (x + 3, 12), (x - 9, 12), (x - 11, 21), (x - 15, 21)]
        m[nome].prism(casco, -9, 9)
        m['cream'].box(x - 14, x + frente - 3, -9.6, 9.6, 8, 10.4)
        m['red' if nome != 'red' else 'blue'].box(x - 10, x - 6, -7, 7, 12, 19)      # banco
        for u in (-9, 9):
            m['gold'].beam((x + u, -11, 3.4), (x + u, 11, 3.4), 3.4, 3.4, 16)
        m['gold'].beam((x + 5, -8, 15), (x + 1, -8, 20), 1.1, 1.1, 8)
        m['bulb'].ball((x + frente - 1, -4, 11), 2.4, 12)
    for n, look in LISO.items():
        if m[n].v:
            m[n].make(n, material(n, **look))
    ambient('#b3a6ff', '#ffb09a', .7)
    light('SUN', (-460, -520, 520), (0, 0, 0), '#ffe8c4', 2.6, .06)
    shoot(path, (456, 120), (57, -300, 15 + 62), (57, 0, 15), ortho=114, samples=32)


def de_cima(path, faz):
    """Peça vista um pouco de cima, na luz do circo: o pé redondo aparece e ela assenta no chão da praça."""
    reset()
    m = {n: Mesh() for n in CORES}
    faz(m)
    for n, look in CORES.items():
        m[n].v and m[n].make(n, material(n, **look))
    ambient('#b3a6ff', '#ffb09a', .6)
    light('SUN', (-460, -520, 520), (0, 0, 0), '#ffe8c4', 2.6, .06)
    light('SUN', (420, -200, 200), (0, 0, 0), '#ff8fd0', .8, .06)
    shoot(path, (863, 1823), (431.5, -3000, 911.5 + SOBE), (431.5, 0, 911.5), ortho=863, samples=24)


def tenda(path):
    """A tenda no estrado redondo dela, com um tapete curto da porta até a praça."""
    def faz(m):
        x, y, z0 = 164, 0, U(CHAO)
        lona(m, x, y)
        m['gold'].lathe([(100, z0 + 24), (119, z0 + 22), (121, z0 + 18), (117, z0 + 14)], x, y, 160)
        m['blue'].lathe([(116, z0 - 1), (116, z0 + 16)], x, y, 160)
        for k, P in giro(x, y, 116, 22, frente=-.05):
            m['bulb'].ball((*P(0, 0, 1)[:2], z0 + 7.5), 3.2, 12)
        a = -pi / 2 + .2
        c, s = cos(a), sin(a)
        Q = lambda d, u, h: (x + d * c - u * s, y + d * s + u * c, z0 + h)
        for nome, w, h in (('gold', 34, .8), ('tapete', 28, 1.6)):
            m[nome].add([Q(136, -w, h), Q(136, w, h), Q(196, w, h), Q(196, -w, h)], [(3, 2, 1, 0)])
            m[nome].add([Q(94, -w, 24.4 + h), Q(94, w, 24.4 + h), Q(120, w, 24.4 + h), Q(120, -w, 24.4 + h)], [(3, 2, 1, 0)])
            m[nome].add([Q(120, -w, 24.4 + h), Q(120, w, 24.4 + h), Q(137, w, h), Q(137, -w, h)], [(3, 2, 1, 0)])
    de_cima(path, faz)


def pipoca(path):
    """O carrinho de pipoca, sozinho, na frente de tudo."""
    de_cima(path, lambda m: carrocinha(m, 431.5, 0, 3.))


def palco(path):
    """O estrado do carrossel: dois degraus redondos e uma beira de ouro, de pé na mesma praça da tenda (dono, 25/12: a parede listrada até a roda não deixava ver o chão)."""
    reset()
    m = {n: Mesh() for n in LISO}
    x, y = 650, 400
    degrau(m, x, y, 196, 312, 60, 'losango', 26)
    degrau(m, x, y, 232, 366, 78, 'festao', 24)
    m['gold'].lathe([(248, U(466)), (268, U(464)), (271, U(458)), (268, U(452)), (252, U(447)), (212, U(440))], x, y, 160)
    m['blue'].lathe([(262, U(478)), (262, U(464))], x, y, 160)
    for k, P in giro(x, y, 262, 44, frente=.05):
        m['bulb'].ball(P(0, 471, 1), 3.4, 12)
    for malha in m.values():                                             # quanto mais baixo que o horizonte, mais o olho vê o degrau de cima: a beira da frente desce
        malha.v = [(a, b, c - .00066 * max(0., 1823 - c - 318) * (y - b)) for a, b, c in malha.v]
    cena(path, m, LISO)
