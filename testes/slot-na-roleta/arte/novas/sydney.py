from clay import Clay, painted

U = lambda y: 1823 - y
AR = ('#a9dcff', '#ffdcb0', .62)
SOL = [((-380, -460, 420), '#fff4dc', 2.5), ((420, -200, 180), '#ffcfa0', .7)]


def cena(path, build, looks, sobe=470, samples=24):
    """Peça em pixels do quadro com a câmera um pouco no alto."""
    reset()
    m = {n: Mesh() for n in looks}
    build(m)
    for n, look in looks.items():
        m[n].v and m[n].make(n, material(n, **look))
    ambient(*AR)
    for at, color, power in SOL:
        light('SUN', at, (0, 0, 0), color, power, .04)
    shoot(path, (863, 1823), (431.5, -2900, 911.5 + sobe), (431.5, 0, 911.5), ortho=863, samples=samples)


def concha(m, onde, pico, pe, volta, raio):
    """Uma vela da Ópera: dois gomos de esfera que se encontram na crista. pico (x, z), pe (x, meia largura, z) e volta (x, z) são o bico, o apoio e a nuca."""
    P, B = Vector((pico[0], 0, pico[1])), Vector((volta[0], 0, volta[1]))
    n = 20
    beira = {}
    for s in (-1, 1):
        F = Vector((pe[0], s * pe[1], pe[2]))
        a, b = P - F, B - F                                              # centro da esfera que passa pelos três pontos, do lado de dentro
        nn = a.cross(b)
        meio = F + (nn.cross(a) * b.length_squared + b.cross(nn) * a.length_squared) / (2 * nn.length_squared)
        lado = nn.normalized()
        if lado.y * s < 0:
            lado = -lado
        C = meio - lado * sqrt(max(1., raio * raio - (meio - F).length_squared))
        def ponto(i, j, r=raio):                                         # i vai do pé para a crista, j corre a crista do bico até a nuca
            u = i / n
            v = F * (1 - u) + (P * (1 - j / n) + B * (j / n)) * u
            q = C + (v - C).normalized() * r
            if i == n:
                q.y = 0
            return onde(q)
        for nome, r in (('vela', raio), ('dentro', raio - 2.4)):
            g = [ponto(i, j, r) for i in range(n + 1) for j in range(n + 1)]
            faces = [(i * (n + 1) + j, i * (n + 1) + j + 1, (i + 1) * (n + 1) + j + 1, (i + 1) * (n + 1) + j) for i in range(n) for j in range(n)]
            if (s > 0) == (nome == 'vela'):
                faces = [f[::-1] for f in faces]
            m[nome].add(g, faces, True)
        fora, dentro = ([ponto(i, 0, r) for i in range(n + 1)] for r in (raio, raio - 2.4))
        beira[s] = dentro
        for i in range(n):                                               # a espessura da casca na boca
            m['beira'].add([fora[i], fora[i + 1], dentro[i + 1], dentro[i]], [(0, 1, 2, 3), (3, 2, 1, 0)])
        for j in range(0, n + 1, 4):                                     # nervuras que abrem em leque do apoio até a crista
            for i in range(2, n):
                m['nervura'].beam(ponto(i, j, raio + .1), ponto(i + 1, j, raio + .1), .55, .55, 5)
    recua = 3.
    vidro = {s: [Vector(p) for p in beira[s]] for s in beira}
    puxa = (onde(Vector((volta[0], 0, 0))) - onde(Vector((pico[0], 0, 0)))).normalized() * recua
    for i in range(n):                                                   # a parede de vidro que fecha a boca
        a, b, c1, d = vidro[-1][i] + puxa, vidro[1][i] + puxa, vidro[1][i + 1] + puxa, vidro[-1][i + 1] + puxa
        m['vidro'].add([a, b, c1, d], [(0, 1, 2, 3), (3, 2, 1, 0)])
    for q in (.2, .4, .6, .8):
        linha = [(vidro[-1][i] * (1 - q) + vidro[1][i] * q) + puxa * .7 for i in range(n)]
        for a, b in zip(linha, linha[1:]):
            m['caixilho'].beam(a, b, .6, .6, 5)
    for i in range(3, n, 4):
        m['caixilho'].beam(vidro[-1][i] + puxa * .7, vidro[1][i] + puxa * .7, .6, .6, 5)


def opera(path):
    """A Ópera de Sydney em pixels do quadro: dois salões de velas brancas, o restaurante pequeno, a plataforma de granito e o cais."""
    X, MAR, giro, E = 716, U(462), math.radians(33), 1.32
    def lugar(dx, dy, k, vira=0.):
        g = giro + vira
        def f(p):
            x, y = p.x * k * E, p.y * k * E
            u, v = x * cos(g) - y * sin(g), x * sin(g) + y * cos(g)
            a, b = (dx * cos(giro) - dy * sin(giro)) * E, (dx * sin(giro) + dy * cos(giro)) * E
            return Vector((X + a + u, b + v, MAR + (34 + p.z * k) * E))
        return f
    def salao(m, f, menor=False):
        concha(m, f, (-128, 82), (-98, 27, 0), (-48, 24), 92)
        concha(m, f, (-84, 126), (-50, 39, 0), (10, 34), 132)
        concha(m, f, (-34, 176), (6, 52, 0), (76, 40), 178)
        concha(m, f, (124, 92), (98, 31, 0), (52, 46), 104)
    def build(m):
        piso = lugar(0, 0, 1)
        def laje(nome, x0, x1, y0, y1, z0, z1):
            v = [piso(Vector((x, y, z - 34))) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
            m[nome].add(v, [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])
        laje('cais', -196, 190, -112, 230, -30, 8)
        laje('borda', -198, 192, -114, 232, 8, 10.5)
        laje('granito', -164, 170, -82, 220, 8, 26)
        laje('janela', -158, 164, -82.6, 214, 14, 20)
        laje('borda', -167, 173, -85, 222, 26, 29)
        laje('granito', -146, 152, -66, 212, 28, 34)
        for k in range(5):                                               # a escadaria do lado da cidade
            laje('granito', 150 + k * 6, 158 + k * 6, -70, 150, 8, 34 - k * 5)
        salao(m, lugar(0, 0, 1.))
        salao(m, lugar(26, 128, .84, -.09))
        f = lugar(128, -46, .4, .1)
        concha(m, f, (-84, 126), (-50, 39, 0), (10, 34), 132)
        concha(m, f, (56, 104), (30, 36, 0), (-14, 40), 118)
    cena(path, build, dict(vela=dict(color='#fffaf0', rough=.3), dentro=dict(color='#e3c7a4', rough=.8), beira=dict(color='#fff1da', rough=.5), nervura=dict(color='#efe2cc', rough=.6), vidro=dict(color='#ffb45e', rough=.15, glow='#ff9a3a', power=.25), caixilho=dict(color='#7a4a36', rough=.6),
                           granito=dict(color='#e9b896', rough=.8, mottle=.3, second='#d39a7a', scale=.06), borda=dict(color='#ffe6cc', rough=.7), cais=dict(color='#d7a582', rough=.85, mottle=.4, second='#b98262', scale=.04), janela=dict(color='#5a3a4a', rough=.3)))


def ponte(path):
    """A Harbour Bridge ao longe: o arco de aço, o tabuleiro pendurado nele e as torres de granito."""
    X0, X1, MAR = 92, 432, U(408)
    vao, n = X1 - X0, 16
    baixo = lambda t: 14 + 104 * (1 - (2 * t - 1) ** 2)
    cima = lambda t: 44 + 92 * (1 - (2 * t - 1) ** 2)
    TAB = 50
    def build(m):
        for y in (-13, 13):
            P = lambda t, h: (X0 + vao * t, y, MAR + h(t) if callable(h) else MAR + h)
            for i in range(n):
                a, b = i / n, (i + 1) / n
                m['aco'].beam(P(a, baixo), P(b, baixo), 2.1, 2.1, 6)
                m['aco'].beam(P(a, cima), P(b, cima), 2.1, 2.1, 6)
                m['fino'].beam(P(a, cima) if i < n / 2 else P(b, cima), P(b, baixo) if i < n / 2 else P(a, baixo), 1.1, 1.1, 5)
                if i:
                    m['fino'].beam(P(a, baixo), P(a, cima), 1.1, 1.1, 5)
                    if baixo(a) > TAB:
                        m['fino'].beam(P(a, baixo), P(a, TAB), .8, .8, 5)
        for i in range(1, n):                                            # travas entre os dois arcos
            t = i / n
            for h in (baixo, cima):
                m['fino'].beam((X0 + vao * t, -13, MAR + h(t)), (X0 + vao * t, 13, MAR + h(t)), 1, 1, 5)
        m['tab'].box(20, X1 + 200, -17, 17, MAR + TAB - 4, MAR + TAB)
        m['aco'].box(20, X1 + 200, -17.6, -16.6, MAR + TAB, MAR + TAB + 3.4)
        for x in (X0 - 12, X1 + 12):
            for y in (-24, 24):
                m['pedra'].box(x - 13, x + 13, y - 9, y + 9, MAR, MAR + 84, .84)
                m['pedra'].box(x - 13, x + 13, y - 9, y + 9, MAR + 84, MAR + 90, .94)
                m['pedra'].box(x - 9, x + 9, y - 6, y + 6, MAR + 90, MAR + 97, .8)
            m['pedra'].box(x - 17, x + 17, -34, 34, MAR - 6, MAR + 26, .94)
        for x in (34, 58):
            m['pedra'].box(x - 5, x + 5, -12, 12, MAR, MAR + TAB - 4)
    cena(path, build, dict(aco=dict(color='#7d8fbd', rough=.45, metal=.1), fino=dict(color='#8fa0cb', rough=.5), tab=dict(color='#6a78a8', rough=.6), pedra=dict(color='#f0d2a6', rough=.85, mottle=.3, second='#d9b184', scale=.08)), 300)


def cidade(path):
    """Os prédios do centro atrás da Ópera, com a torre de Sydney de copa dourada."""
    rnd = random.Random(8)
    def build(m):
        for x, w, h in ((570, 26, 96), (600, 24, 128), (628, 30, 92), (706, 30, 142), (728, 22, 108), (770, 30, 158), (804, 30, 126), (838, 34, 150)):
            y = rnd.uniform(0, 30)
            m['predio' if rnd.random() < .5 else 'predio2'].box(x, x + w, y, y + 24, U(470), U(446) + h)
            for i in range(max(2, w // 8)):
                m['vidro'].box(x + 3 + i * 8, x + 7.4 + i * 8, y - .6, y, U(446) + 10, U(446) + h - 6)
        x, z = 758, U(446)
        m['torre'].beam((x, 0, z), (x, 0, z + 206), 3.2, 2.6, 12)
        m['copa'].lathe([(3, 184), (12, 196), (12.4, 196.5), (12.4, 201), (11, 201.5), (11, 206), (13, 206.5), (13, 211), (9, 212), (9, 217), (5, 218), (3, 224), (.1, 224.5)], x, 0, 28, None, False, z)
        m['torre'].beam((x, 0, z + 222), (x, 0, z + 250), 1.4, .5, 8)
    cena(path, build, dict(predio=dict(color='#a9c0e6', rough=.6), predio2=dict(color='#c3cdea', rough=.6), vidro=dict(color='#86a6dc', rough=.3), torre=dict(color='#dfe4f2', rough=.6), copa=dict(color='#ffc94a', rough=.35)), 0)


def terra(path):
    """O que cresce na ponta de terra vermelha: capim dourado, pedras e um eucalipto novo."""
    rnd = random.Random(3)
    def build(m):
        for x, y, r in ((80, 470, 9), (226, 452, 7), (182, 494, 9), (72, 566, 13), (94, 574, 8)):
            m['pedra'].ball((x, 0, U(y) + r * .25), r, 9, .62)
            m['pedra2'].ball((x + r * .9, -3, U(y) + r * .1), r * .55, 8, .6)
        for x, y, h in ((92, 462, 15), (140, 452, 12), (170, 470, 16), (208, 466, 14), (246, 448, 12), (76, 520, 20), (160, 512, 20), (90, 556, 20), (138, 540, 18), (268, 446, 11), (190, 476, 13)):
            for k in range(15):
                a = rnd.uniform(-.95, .95)
                p = Vector((x + rnd.uniform(-3, 3), rnd.uniform(-2, 2) - 4, U(y)))
                for i in range(4):
                    q = p + Vector((sin(a * (1 + i * .35)), 0, cos(a * (1 + i * .35)))) * h * .27
                    m['capim' if k % 3 else 'verde'].beam(p, q, .95 - i * .2, .75 - i * .2, 5)
                    p = q
    cena(path, build, dict(pedra=dict(color='#c97a4c', rough=.95), pedra2=dict(color='#a85c3a', rough=.95), capim=dict(color='#f7cf6a', rough=.8), verde=dict(color='#a9c25a', rough=.8)), 0)


PELO, CREME, ESCURO = '#a85f3c', '#ffe9c8', '#5f3424'


def canguru(c, quadril, inclina, pe, planta, rabo, cabeca=0., braco=0., orelha=0., filhote=None):
    """Canguru de perfil, virado para a direita, em unidades de 1/72 da altura. quadril (x, z); inclina e planta em graus; pe (x, z) é a ponta do dedo."""
    hx, hz = quadril
    q = math.radians(inclina)
    eixo = lambda s, n=0.: (hx + s * sin(q) + n * cos(q), hz + s * cos(q) - n * sin(q))      # sobe pelas costas s, e n para a frente do peito
    P = lambda p, y=0.: (p[0], y, p[1])
    c.ball(P(eixo(3, -1)), (9.4, 8.2, 10), PELO, 2)
    c.cone(P(eixo(5)), P(eixo(23, 1)), 8.6, 5.6, PELO, 5, flat=.86)
    c.cone(P(eixo(7, 4.6)), P(eixo(21, 3.6)), 5.6, 3.6, CREME, 2.4, flat=.8)
    pesc, cab = eixo(26, 1.5), eixo(33 + cabeca * .5, 5 + cabeca)
    c.cone(P(eixo(20, .5)), P(cab), 4.4, 3.5, PELO, 3)
    c.ball(P(cab), (5, 4.4, 4.7), PELO, 2)                                # cabeça, focinho, nariz e olho
    fx, fz = cab[0] + 6.6, cab[1] - 1.9
    c.cone(P((cab[0] + 1, cab[1] - .6)), P((fx, fz)), 3.9, 2.5, PELO, 2)
    c.cone(P((cab[0] + 3, cab[1] - 2.6)), P((fx - .2, fz - 1)), 2.4, 1.9, CREME, .8)
    c.ball(P((fx + 1.9, fz + .7)), (1.3, 1.5, 1.1), ESCURO, .4)
    for s in (-1, 1):
        c.ball(P((cab[0] + 2.3, cab[1] + 1.2), s * 3.7), (1.15, .8, 1.35), '#4a2a1c', .2)
        a = math.radians(-14 + orelha * (1 if s < 0 else .2))
        b0 = (cab[0] - 1.4, cab[1] + 3)
        b1 = (b0[0] + 11.5 * sin(a), b0[1] + 11.5 * cos(a))
        meio = ((b0[0] + b1[0]) / 2, (b0[1] + b1[1]) / 2)
        c.ball(P(meio, s * 2.9), (2.6, 1.5, 6.6), PELO, .8, turn=[(cos(a), 0, -sin(a)), (0, 1, 0), (sin(a), 0, cos(a))])
        c.ball(P((meio[0] + .5, meio[1]), s * 2.9 - 1.1), (1.5, .9, 4.6), '#f0a88a', .3, turn=[(cos(a), 0, -sin(a)), (0, 1, 0), (sin(a), 0, cos(a))])
        omb, g = eixo(20, 4.4), math.radians(30 + braco)                  # bracinhos dobrados
        cot = (omb[0] + 6.4 * sin(g), omb[1] - 6.4 * cos(g))
        mao = (cot[0] + 6 * cos(g * .4), cot[1] - 6 * sin(g * .4) + 1)
        c.cone(P(omb, s * 5), P(cot, s * 5.6), 2.3, 1.7, PELO, 1)
        c.cone(P(cot, s * 5.6), P(mao, s * 4.6), 1.7, 1.25, PELO, .8, ESCURO)
        t = math.radians(planta)                                          # pé comprido, canela e coxa: o joelho aponta para a frente
        cal = (pe[0] - 16 * cos(t), pe[1] + 16 * sin(t))
        dx, dz = cal[0] - hx - 1, cal[1] - hz
        d = min(29.5, max(6, math.hypot(dx, dz)))
        coxa, canela = 14.5, 16.
        k = math.acos(max(-1, min(1, (coxa ** 2 + d * d - canela ** 2) / (2 * coxa * d))))
        r = math.atan2(dz, dx) + k
        jo = (hx + 1 + coxa * cos(r), hz + coxa * sin(r))
        y = s * 6.4
        c.cone(P((hx + 1, hz + 1), y * .8), P(jo, y), 7.6, 4.2, PELO, 3)
        c.cone(P(jo, y), P(cal, y), 3.9, 1.9, PELO, 1.4)
        c.cone(P(cal, y), P((pe[0] - 2, pe[1] + .6), y), 2.7, 2.1, PELO, 1, ESCURO)
    a = math.radians(rabo)                                                # rabo grosso
    pontos, x, z, g = [eixo(1, -5)], *eixo(1, -5), math.radians(200)
    for i in range(4):
        x, z = x + 11.4 * cos(g), max(2.6, z + 11.4 * sin(g))
        pontos.append((x, z))
        g += a / 3
    c.tube([P(p) for p in pontos], [6.2, 4.8, 3.6, 2.7, 1.7], PELO, 3, ESCURO)
    if filhote is not None:                                               # o filhote na bolsa: a cabeça sempre de fora
        bx, bz = eixo(2, 11.5)
        c.ball(P((bx - 2.4, bz)), (6.6, 6.4, 7.4), CREME, 2.4)
        z = bz + 6 + filhote
        c.cone(P((bx + .6, bz + 2)), P((bx + 2, z)), 3.6, 3.3, PELO, .8)
        c.ball(P((bx + 2.6, z + 1.4)), (4.3, 3.9, 4), PELO, .8)
        c.cone(P((bx + 4, z + .8)), P((bx + 8.4, z - .4)), 2.9, 1.9, PELO, .8)
        c.ball(P((bx + 9.8, z)), 1.1, ESCURO, .2)
        for s in (-1, 1):
            c.ball(P((bx + 4.6, z + 2.4), s * 3.2), (1., .8, 1.2), '#4a2a1c', .1)
            c.ball(P((bx + .8, z + 7.4), s * 2.4), (1.9, 1.2, 4.3), PELO, .4)


def fotos(path, poses, box, nome):
    """Fotografa cada pose no recorte box (x0, x1, z0, z1), com o chão em z = 0."""
    x0, x1, z0, z1 = box
    k = 2.6
    for i, pose in enumerate(poses):
        if os.environ.get('QUADROS') and i not in range(*map(int, os.environ['QUADROS'].split(':'))):
            continue
        reset()
        c = Clay()
        canguru(c, **pose)
        painted('canguru', *c.mesh(float(os.environ.get('PASSO', .5))), rough=.75, coat=.05)
        ambient('#cfe6ff', '#ffcf9a', .75)
        light('SUN', (-60, -110, 120), (0, 0, 0), '#fff0d2', 2.4, .1)
        light('SUN', (90, -60, 40), (0, 0, 0), '#ffc890', .7, .1)
        meio = ((x0 + x1) / 2, (z0 + z1) / 2)
        shoot(path.with_name(f'{nome}-{i:02d}.png'), (round((x1 - x0) * k), round((z1 - z0) * k)), (meio[0], -300, meio[1]), (meio[0], 0, meio[1]), ortho=x1 - x0, samples=20)


APOIO, QUADROS = .36, 18                                                 # parte do pulo com o pé no chão


def pulo(t):
    """Pose no instante t (0 a 1) do pulo: aterrissa, dobra, empurra e voa. A ponta do pé recua no chão no mesmo passo em que o corpo avança."""
    passo = lambda a, b, u: a + (b - a) * (.5 - .5 * cos(pi * max(0, min(1, u))))
    if t < APOIO:
        u = t / APOIO
        return dict(quadril=(0, 22 - 5 * sin(pi * u) + 5 * u), inclina=50 - 8 * sin(pi * u), pe=(15 - 30 * u, 1.8), planta=passo(6, 74, (u - .3) / .7), rabo=passo(-18, -34, u), braco=passo(0, 16, u))
    u = (t - APOIO) / (1 - APOIO)
    alto = 27 - 5 * u + 15 * 4 * u * (1 - u)
    vai = passo(0, 1, (u - .12) / .8)
    return dict(quadril=(0, alto), inclina=50 + 5 * sin(pi * u), pe=(-15 - 9 * sin(pi * min(1, u * 2.2)) * (1 - vai) + 30 * vai, passo(1.8, alto - 13, u / .3) if u < .3 else passo(alto - 13, 1.8, (u - .62) / .38)),
                planta=74 + 24 * sin(pi * min(1, u * 1.8)) * (u < .56) - 68 * vai, rabo=passo(-34, 22, u * 2) if u < .5 else passo(22, -18, u * 2 - 1), braco=passo(16, 0, u))


def pulando(path):
    fotos(path, [pulo(k / QUADROS) for k in range(QUADROS)], (-58, 50, -2, 74), 'sydney-pulo')


def parado(path):
    """A mãe em pé com o filhote na bolsa: ele espia para fora, ela mexe a orelha."""
    base = dict(quadril=(0, 21), inclina=16, pe=(17, 1.8), planta=2, rabo=40, cabeca=1., braco=-34)
    poses = [dict(base, filhote=f, orelha=o) for f, o in ((0, 0), (1.6, 0), (3.2, 0), (4.6, 0), (0, -16), (0, -30), (4.6, -16), (4.6, -30))]
    fotos(path, poses, (-52, 34, -2, 76), 'sydney-mae')


def placa(path):
    """A placa amarela de canguru na pista: o bicho preto entra na composição."""
    def build(m):
        x, y = 232, U(396)
        m['poste'].box(x - 1.6, x + 1.6, 2, 5, U(447), y + 6)
        for nome, r, y0 in (('beira', 25, 0), ('amarelo', 22.6, -1.2)):
            m[nome].prism([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], y0, y0 + 2)
    flat(path, build, dict(poste=dict(color='#9aa6b8', rough=.5), beira=dict(color='#2a2430', rough=.6), amarelo=dict(color='#ffc81e', rough=.45)), AR, SOL)


def balsa(path):
    """A balsa verde e creme que cruza a baía."""
    g = U
    def build(m):
        def casco(nome, y0, y1, w0, w1, d):
            rows = [[(60 + w * (abs(cos(a)) ** .55) * (1 if cos(a) > 0 else -1), d * (abs(sin(a)) ** .8) * (1 if sin(a) > 0 else -1), g(h)) for a in (tau * i / 48 for i in range(48))] for h, w in ((y0, w0), (y1, w1))]
            m[nome].add(rows[0] + rows[1], [(i, (i + 1) % 48, 48 + (i + 1) % 48, 48 + i) for i in range(48)] + [tuple(range(48))], True)
        casco('casco', 46, 58, 58, 53, 13)
        casco('ouro', 43.4, 46, 58.6, 58.6, 13.4)
        casco('casco', 38, 43.4, 57, 58, 13)
        for w, y0, y1 in ((50, 25, 38), (40, 13, 25)):
            m['creme'].box(60 - w, 60 + w, -10, 10, g(y1), g(y0))
            m['casco'].box(60 - w - 2, 60 + w + 2, -11.4, 11.4, g(y0 + .4), g(y0 - 2))
            n = round(w / 5.2)
            for k in range(n):
                x = 60 - w + (k + .5) * 2 * w / n
                m['janela'].box(x - 3, x + 3, -10.5, -9.9, g(y1 - 4.2), g(y0 + 3.2))
        for x in (40, 80):
            m['creme'].box(x - 7, x + 7, -7, 7, g(11), g(4.6))
            m['janela'].box(x - 5.4, x + 5.4, -7.5, -7, g(9.6), g(6.4))
        m['chamine'].beam((60, 0, g(11)), (60, 0, g(-3)), 4.6, 4.2, 18)
        m['escuro'].beam((60, 0, g(-.6)), (60, 0, g(-3.4)), 4.4, 4.4, 18)
    moving(path, build, dict(casco=dict(color='#137a56', rough=.4), creme=dict(color='#ffeec8', rough=.55), ouro=dict(color='#ffc23c', rough=.4), janela=dict(color='#3f7fb4', rough=.2), chamine=dict(color='#ffcf4a', rough=.45), escuro=dict(color='#22303c', rough=.6)), (-2, -6, 122, 62), AR, SOL, scale=2.4)


def frame(path):
    """Colunas de arenito de Sydney com painéis de velas brancas, e no alto folhas de eucalipto com flor de acácia."""
    reset()
    f = Frame('arenito', 'claro', 'junta', 'ouro', 'mar', 'vela', 'folha', 'folha2', 'acacia', 'miolo', 'galho')
    f.box('junta', -40, 44, 178, 1270, -40, 14)
    paineis = (300, 636, 972)
    for a, b in zip((200, *(p + 124 for p in paineis)), (*(p - 6 for p in paineis), 1258)):      # fiadas de pedra entre um painel e outro
        n = round((b - a) / 42)
        for k in range(n):
            y0, y1 = a + (b - a) * k / n + 1.3, a + (b - a) * (k + 1) / n - 1.3
            if k % 2:
                f.box('arenito', -40, 47, y0, y1, -40, 20, .97)
            else:
                f.box('claro', -40, 20, y0, y1, -40, 20, .97)
                f.box('arenito', 22, 47, y0, y1, -40, 20, .97)
    for p in paineis:                                                    # painel de esmalte: três velas em leque sobre o azul do mar
        a, b = p - 6, p + 124
        f.box('claro', -40, 50, a, a + 8, -40, 25)
        f.box('claro', -40, 50, b - 8, b, -40, 25)
        f.box('mar', -40, 47, a + 8, b - 8, -40, 16)
        for d in (a + 8, b - 11):
            f.box('ouro', -40, 48, d, d + 3, -40, 21)
        base = b - 20
        for x0, l, h, z in ((22, 26, 74, 17), (8, 27, 58, 20), (-6, 28, 42, 23)):
            crista = [(x0 + l * (1 - (1 - t) ** 2), base - h * (1 - t) ** .0 * (1 - (1 - t)) ** .0 * (1 - t ** 1.7)) for t in (i / 16 for i in range(17))]
            boca = [(x0 + 7 * sin(pi * t) * .8, base - h * (1 - t)) for t in (i / 10 for i in range(11))]
            f.poly('vela', crista + boca[::-1][1:-1], 14, z)
        f.box('ouro', -40, 44, base, base + 3.4, 12, 22)
    f.box('claro', -40, 54, 184, 200, -40, 28)                           # capitel e base
    f.box('arenito', -40, 60, 172, 185, -40, 33)
    f.box('claro', -40, 66, 162, 173, -40, 38)
    f.box('claro', -40, 54, 1258, 1272, -40, 28)
    f.box('arenito', -40, 60, 1272, 1326, -40, 34)
    f.box('claro', -40, 66, 1326, 1342, -40, 40)
    f.poly('miolo', [(-60, -40), (196, -40), (176, -6), (128, 20), (88, 60), (58, 104), (40, 150), (12, 188), (-60, 214)], 4, 10)
    rnd = random.Random(6)
    galhos = [((-10, 150), (70, 96), (118, 30)), ((-10, 90), (60, 40), (150, 6)), ((-10, 30), (90, -4), (190, -14)), ((-10, 196), (30, 150), (62, 120))]
    for g in galhos:
        for (xa, ya), (xb, yb) in zip(g, g[1:]):
            f.beam('galho', (xa, ya, 26), (xb, yb, 26), 2.6, 1.8, 8)
        for i in range(34):                                              # folhas compridas que pendem do galho
            t = rnd.random() * (len(g) - 1)
            j = min(int(t), len(g) - 2)
            u = t - j
            x, y = g[j][0] + (g[j + 1][0] - g[j][0]) * u, g[j][1] + (g[j + 1][1] - g[j][1]) * u
            a = rnd.uniform(-.75, .75) + .25
            c, l, w, z = 0, rnd.uniform(36, 54), rnd.uniform(4.6, 6.4), rnd.uniform(18, 48)
            eixo = [(x + l * s * sin(a + .5 * s), y + l * s * cos(a + .5 * s)) for s in (i / 9 for i in range(10))]
            lado = []
            for i, (px, py) in enumerate(eixo):
                s = i / 9
                q = eixo[min(9, i + 1)]
                r = eixo[max(0, i - 1)]
                n = math.hypot(q[0] - r[0], q[1] - r[1])
                nx, ny = -(q[1] - r[1]) / n, (q[0] - r[0]) / n
                m = w * sin(pi * min(1, s * .92 + .08)) ** .7
                lado.append(((px + nx * m, py + ny * m, z), (px, py, z + 2.4), (px - nx * m, py - ny * m, z)))
            f.put('folha' if rnd.random() < .55 else 'folha2', [p for l3 in lado for p in l3], [(i * 3 + d, i * 3 + d + 1, i * 3 + d + 4, i * 3 + d + 3) for i in range(9) for d in (0, 1)] + [(i * 3 + d + 3, i * 3 + d + 4, i * 3 + d + 1, i * 3 + d) for i in range(9) for d in (0, 1)])
    for cx, cy, n in ((24, 116, 9), (70, 62, 9), (112, 22, 8), (36, 44, 8), (150, 4, 6), (22, 164, 7), (96, 92, 5)):      # cachos de acácia: bolinhas amarelas
        for i in range(n):
            a, d = i * 2.4, 5.4 * sqrt(i)
            f.ball('acacia', cx + d * cos(a), cy + d * sin(a), 52 + rnd.uniform(-3, 4), rnd.uniform(4.8, 6.6), 12)
    f.shoot(path, dict(arenito=dict(color='#eeb56c', rough=.85, mottle=.4, second='#d8924e', scale=.05), claro=dict(color='#ffdfa6', rough=.8, mottle=.3, second='#f0bf80', scale=.05), junta=dict(color='#a8643a', rough=.9), ouro=dict(color='#ffc23c', rough=.4), mar=dict(color='#0f86a8', rough=.35),
                       vela=dict(color='#fffaf0', rough=.4), folha=dict(color='#5fae84', rough=.5), folha2=dict(color='#9ad6a4', rough=.5), acacia=dict(color='#ffd21f', rough=.7), miolo=dict(color='#2c6e58', rough=.9), galho=dict(color='#b98a68', rough=.8)),
            sky=('#b9e2ff', '#ffd8a8', .62), sun=('#fff0d2', 1.5))
