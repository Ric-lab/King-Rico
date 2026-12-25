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
    """A tenda do circo, na mesma família do carrossel: gomos vermelhos e creme, sanefa, lâmpadas e porta aberta."""
    r, pe, beira = 92, 462, 384                                          # raio da parede, pé e altura da sanefa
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


SOBE = 640                                                              # a câmera olha um pouco de cima: o piso aparece e as peças pisam nele
CHAO = 484                                                              # altura do piso, em pontos da peça
TRILHO = [(-60, 345), (0, 262), (62, 196), (118, 236), (176, 318), (232, 300), (292, 232), (350, 270), (430, 380)]      # a montanha-russa: por onde passa o trilho


def trilho(n=96):
    """O trilho em n pontos, macio, passando pelos de TRILHO."""
    from clay import curve
    return [tuple(q[:2]) for q in curve([(*q, 0) for q in TRILHO], n // (len(TRILHO) - 1))]


def cano(m, nome, pts, y, r, n=10):
    """Tubo inteiro que segue os pontos (u, v) num plano só, sem emenda à vista."""
    aneis = []
    for i, (u, v) in enumerate(pts):
        (a, b), (c, d) = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]
        q = sqrt((c - a) ** 2 + (d - b) ** 2)
        nu, nz = (d - b) / q, (c - a) / q                                # para cima do trilho, no plano da tela
        aneis += [(u + r * cos(tau * k / n) * nu, y - r * sin(tau * k / n), U(v) + r * cos(tau * k / n) * nz) for k in range(n)]
    m[nome].add(aneis, [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(len(pts) - 1) for k in range(n)], True)


def montanha(m, y):
    """Montanha-russa de madeira pintada: trilho vermelho com lâmpadas e a treliça de traço reto que desce até o piso."""
    pts = trilho()
    def alto(u):
        a, b = next((a, b) for a, b in zip(pts, pts[1:]) if a[0] <= u <= b[0])
        return a[1] + (b[1] - a[1]) * (u - a[0]) / max(1e-6, b[0] - a[0])
    for d in (-11, 11):
        cano(m, 'red', pts, y + d, 3.6)
        cano(m, 'ripa', [(u, v + 9) for u, v in pts], y + d, 2.3)
    us = list(range(-48, 420, 26))
    for k, u in enumerate(us):
        topo = alto(u)
        for d in (-11, 11):
            m['ripa'].beam((u, y + d, U(topo + 6)), (u, y + d * 1.5, U(CHAO)), 2.3, 2.3, 6)
        m['bulb'].ball((u, y - 15, U(topo - 1)), 4.2, 14)
        if k:
            a, ta = us[k - 1], alto(us[k - 1])
            for v in range(CHAO - 48, 150, -48):                         # travessas e uma diagonal por casa
                if v > max(ta, topo) + 8:
                    m['ripa'].beam((a, y - 12, U(v)), (u, y - 12, U(v)), 1.8, 1.8, 6)
                    m['fina'].beam((a, y - 12, U(v + 48 if k % 2 else v)), (u, y - 12, U(v if k % 2 else v + 48)), 1.4, 1.4, 6)


def aro(m, nome, c, r, fio, n=28):
    p = [(c[0] + r * cos(tau * i / n), c[1], c[2] + r * sin(tau * i / n)) for i in range(n + 1)]
    for a, b in zip(p, p[1:]):
        m[nome].beam(a, b, fio, fio, 8)


def pipoca(m, x, y, s=1.):
    """Carrinho de pipoca: caixa vermelha com frisos de ouro, vitrine cheia de pipoca, toldo listrado e duas rodas."""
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
    n = 8                                                                # toldo: gomos vermelhos e creme com a ponta redonda
    for k in range(n):
        a, b = -42 + 84 * k / n, -42 + 84 * (k + 1) / n
        nome = 'red' if k % 2 else 'cream'
        m[nome].add([P(a, -28, 95), P(b, -28, 95), P(b * .5, 0, 116), P(a * .5, 0, 116)], [(0, 1, 2, 3)])
        m[nome].add([P(b, 28, 95), P(a, 28, 95), P(a * .5, 0, 116), P(b * .5, 0, 116)], [(0, 1, 2, 3)])
        meio, w = (a + b) / 2, (b - a) / 2
        m[nome].add([P(a, -28, 95), *[P(meio - w * cos(pi * i / 10), -28.4, 90 - 6 * sin(pi * i / 10)) for i in range(11)], P(b, -28, 95)], [tuple(range(13))])
        m['bulb'].ball(P(b, -29.5, 94), 2.4 * s, 10) if k < n - 1 else None
    for q in (-42, 42):
        m['red'].add([P(q, -28, 95), P(q, 28, 95), P(q * .5, 0, 116)], [(0, 1, 2) if q > 0 else (2, 1, 0)])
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


PRACA = dict(LISO, ripa=dict(color='#fff0e2', rough=.6), fina=dict(color='#ffd9d2', rough=.6), milho=dict(color='#fff3cf', rough=.7), milho2=dict(color='#ffd267', rough=.7),
             claro=dict(color='#ffd9a4', rough=.75), escuro=dict(color='#f4a877', rough=.75), tapete=dict(color='#c8142e', rough=.8))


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


def praca(path, tudo=True):
    """O lado esquerdo do circo: praça de ladrilho, a tenda com tapete vermelho, a montanha-russa ao fundo e o carrinho de pipoca na frente."""
    reset()
    m = {n: Mesh() for n in PRACA}
    x, y, z0 = 164, 0, U(CHAO)
    lona(m, x, y)
    if tudo:
        q = 42                                                               # ladrilhos em losango
        for i in range(-8, 24):
            for j in range(-75, 1):
                u, v = 164 - 420 + i * 2 * q + j % 2 * q, 300 + j * q
                m['claro' if j % 2 else 'escuro'].add([(u - q, v, z0), (u, v - q, z0), (u + q, v, z0), (u, v + q, z0)], [(0, 1, 2, 3)])
        for k in range(34):                                                  # cerca baixa no fundo da praça
            m['red' if k % 2 else 'cream'].box(-90 + k * 22, -68 + k * 22, 296, 304, z0, z0 + 25)
        m['gold'].box(-90, 660, 294, 306, z0 + 25, z0 + 29)
        montanha(m, 250)
        m['gold'].lathe([(100, z0 + 24), (117, z0 + 22), (119, z0 + 18), (115, z0 + 14)], x, y, 160)
        m['cream'].lathe([(114, z0 - 1), (114, z0 + 16)], x, y, 160)
        for k, P in giro(x, y, 114, 26, frente=-2):
            m['red' if k % 2 else 'blue'].add([(q[0], q[1], z0 + 7.5 + h) for q, h in ((P(-7, 0, 1), 0), (P(0, 0, 1), -6), (P(7, 0, 1), 0), (P(0, 0, 1), 6))], [(3, 2, 1, 0)])
        a = -pi / 2 + .3                                                     # tapete da porta até a roda
        c, s = cos(a), sin(a)
        Q = lambda d, u, h: (x + d * c - u * s, y + d * s + u * c, z0 + h)
        for nome, w, h in (('gold', 34, .8), ('tapete', 28, 1.4)):
            m[nome].add([Q(104, -w, h), Q(104, w, h), Q(1300, w, h), Q(1300, -w, h)], [(3, 2, 1, 0)])
            m[nome].add([Q(100, -w, 24 + h), Q(100, w, 24 + h), Q(120, w, h), Q(120, -w, h)], [(3, 2, 1, 0)])
        for u in (-46, 46):                                                  # postes baixos com lâmpada e cordão de veludo
            onde = [Q(d, u, 0) for d in (150, 262, 374, 486, 598)]
            for q in onde:
                m['gold'].lathe([(8, 0), (8, 3), (3, 6), (2.4, 34), (4, 36), (2, 39)], q[0], q[1], 20, z=q[2])
                m['bulb'].ball((q[0], q[1], q[2] + 43), 5, 16)
            for p, q in zip(onde, onde[1:]):
                fio = [(p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t, z0 + 32 - 13 * sin(pi * t)) for t in (i / 10 for i in range(11))]
                for a1, b1 in zip(fio, fio[1:]):
                    m['red'].beam(a1, b1, 2.4, 2.4, 8)
        pipoca(m, 66, -430, 1.12)
    for n, look in PRACA.items():
        m[n].v and m[n].make(n, material(n, **look))
    ambient('#b3a6ff', '#ffb09a', .6)
    light('SUN', (-460, -520, 520), (0, 0, 0), '#ffe8c4', 2.5, .06)
    light('SUN', (420, -200, 200), (0, 0, 0), '#ff8fd0', .8, .06)
    shoot(path, (863, 1823), (431.5, -3000, 911.5 + SOBE), (431.5, 0, 911.5), ortho=863, samples=24)


def tenda(path):
    """Só a tenda, na mesma câmera da praça: diz o que fica na frente do trem da montanha-russa."""
    praca(path, False)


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
