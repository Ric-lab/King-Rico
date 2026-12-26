import numpy as np

from clay import Clay, painted

U = lambda y: 1823 - y
AR = ('#c4dcff', '#e9dfe6', .57)
SOL = [((330, -380, 400), '#fffaf0', 2.12), ((-420, -300, 160), '#bfd4ff', .36)]      # sol alto da direita, sombra azulada: é o que deixa a vela branca sem perder a curva
FRENTE = ((0, -600, 60), '#ffe9c4', .85)                                  # um resto de luz de frente, para a pedra não ficar opaca


def cena(path, build, looks, sol=SOL, samples=24):
    """Peça em pixels do quadro, com a câmera na altura dos olhos: tudo de frente, nada visto de cima."""
    reset()
    m = {n: Mesh() for n in looks}
    build(m)
    for n, look in looks.items():
        m[n].v and m[n].make(n, material(n, **look))
    ambient(*AR)
    for at, color, power in sol:
        light('SUN', at, (0, 0, 0), color, power, .04)
    shoot(path, (863, 1823), (431.5, -2900, 911.5), (431.5, 0, 911.5), ortho=863, samples=samples)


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
    """A Ópera de Sydney de frente, para quem olha do cais: três velas brancas que se abrem para a baía e uma para a cidade, no alto da plataforma de granito rosa."""
    X, TOPO, giro = 672, U(392), math.radians(16)
    def lugar(dx, dy, k, vira=0.):
        g = giro + vira
        def f(p):
            x, y = p.x * k, p.y * k
            return Vector((X + dx * cos(giro) - dy * sin(giro) + x * cos(g) - y * sin(g), dx * sin(giro) + dy * cos(giro) + x * sin(g) + y * cos(g), TOPO + p.z * k))
        return f
    def salao(m, f):
        concha(m, f, (-158, 88), (-126, 30, 0), (-70, 30), 108)
        concha(m, f, (-104, 140), (-68, 42, 0), (0, 40), 152)
        concha(m, f, (-40, 206), (2, 56, 0), (84, 52), 204)
        concha(m, f, (124, 120), (94, 36, 0), (42, 60), 126)
    def build(m):
        salao(m, lugar(0, 0, 1.))
        salao(m, lugar(6, 150, .86))
        for nome, x0, y0, y1, d in (('borda', 440, 389, 393, 92), ('granito', 443, 393, 419, 88), ('janela', 470, 401, 408, 89), ('borda', 428, 419, 423, 112), ('cais', 431, 423, 438, 108)):
            m[nome].box(x0, 880, -d, 200, U(y1), U(y0))
    cena(path, build, dict(vela=dict(color='#ffffff', rough=.3), dentro=dict(color='#d8b394', rough=.8), beira=dict(color='#ffffff', rough=.5), nervura=dict(color='#b9cdea', rough=.6), vidro=dict(color='#8c3f1c', rough=.15, glow='#ff8a2a', power=.07), caixilho=dict(color='#ffc870', rough=.4),
                           granito=dict(color='#ffbd9a', rough=.8, mottle=.3, second='#f2a486', scale=.06, glow='#ff8a5c', power=.13), borda=dict(color='#fff4e2', rough=.7, glow='#ffe0b8', power=.12), cais=dict(color='#e39a74', rough=.85, glow='#ff7a4a', power=.07), janela=dict(color='#5a3550', rough=.4)))


def ponte(path):
    """A Harbour Bridge de lado e de frente para nós: o arco de aço em dois banzos com a treliça no meio, o tabuleiro pendurado nele e os pilares de pedra nas pontas."""
    X0, X1, MAR, TAB, BAIXO, CIMA, PILAR, n = 128, 668, 400, 362, 168, 130, 222, 12
    arco = lambda pe, topo: lambda t: U(pe) + (pe - topo) * (1 - (2 * t - 1) ** 2)
    baixo, cima = arco(MAR - 6, BAIXO), arco(TAB - 38, CIMA)
    x = lambda t: X0 + (X1 - X0) * t
    def viga(m, nome, h, esp, y0, y1, k=72):
        """Viga chapada que acompanha a curva h, sem emenda: a face da frente, o topo e o fundo."""
        v = []
        for i in range(k + 1):
            t = i / k
            d = Vector((x(t + .004) - x(t - .004), 0, h(t + .004) - h(t - .004))).normalized()
            for y in (y0, y1):
                for e in (esp / 2, -esp / 2):
                    v.append((x(t) - d.z * e, y, h(t) + d.x * e))
        f = []
        for i in range(k):
            a, b = i * 4, i * 4 + 4
            f += [(a, a + 1, b + 1, b), (a, b, b + 2, a + 2), (a + 1, a + 3, b + 3, b + 1)]
        m[nome].add(v, f)
    def build(m):
        for y, tom, e in ((16, 'fundo', 1.), (-14, 'aco', 1.12)):
            for i in range(n + 1):
                a, b = i / n, (i + 1) / n
                m[tom].box(x(a) - 2.5 * e, x(a) + 2.5 * e, y + 1, y + 5, baixo(a), cima(a))
                if i < n:
                    p, q = (a, b) if i < n / 2 else (b, a)
                    m[tom].beam((x(p), y + 4, cima(p)), (x(q), y + 4, baixo(q)), 2.3 * e, 2.3 * e, 4)
                if 0 < i < n and baixo(a) > U(TAB):
                    m['fio'].box(x(a) - 1.4, x(a) + 1.4, y + 1, y + 3, U(TAB), baixo(a))
            for h, r in ((baixo, 8.6), (cima, 10.4)):
                viga(m, tom, h, r * e, y - 3, y + 8)
        for h, r in ((baixo, 8.6), (cima, 10.4)):                         # o fio de luz em cima da viga da frente
            viga(m, 'luz', lambda t, h=h, r=r: h(t) + r * .56 * 1.12, 2.2, -18.2, -12)
        m['tab'].box(-20, 900, -22, 24, U(TAB + 8), U(TAB))
        m['claro'].box(-20, 900, -23, -21, U(TAB), U(TAB - 3))
        c0 = X0 - 27                                                     # o pilar do outro lado fica atrás da Ópera
        for y0, w, a, b, q, nome in ((-34, 21, MAR, PILAR + 16, .86, 'pedra'), (-36, 22, PILAR + 16, PILAR + 10, 1., 'claro'), (-32, 16.5, PILAR + 10, PILAR, .94, 'pedra')):
            m[nome].box(c0 - w, c0 + w, y0, y0 + 30, U(a), U(b), q)
        m['pedra'].box(c0 - 27, c0 + 27, -40, 30, U(MAR + 2), U(TAB + 12), .96)
        m['claro'].box(c0 - 28, c0 + 28, -41, 30, U(TAB + 12), U(TAB + 8))
        topo, larg = U(PILAR + 44), 5.6                               # a janela alta, de arco
        for nome, g, y in (('claro', 2.4, -34.6), ('vao', 0, -35.4)):
            m[nome].prism([(c0 - larg - g, U(TAB - 20) - g), (c0 + larg + g, U(TAB - 20) - g)] + [(c0 + (larg + g) * cos(pi * k / 12), topo + (larg + g) * sin(pi * k / 12)) for k in range(13)], y, y + 4)
    cena(path, build, dict(aco=dict(color='#2c438f', rough=.5), fundo=dict(color='#22336f', rough=.6), luz=dict(color='#ffd27c', rough=.5), fio=dict(color='#2c438f', rough=.6), tab=dict(color='#22336f', rough=.6), claro=dict(color='#ffe9bd', rough=.7),
                           pedra=dict(color='#ffc67c', rough=.85, second='#f7b566', brick=(22, 11), joint='#d8954e'), vao=dict(color='#7a4550', rough=.8)), SOL + [FRENTE])


PELO, CREME, ESCURO, ROSA = '#ad5a34', '#fff0d6', '#4a2618', '#ffb8a6'


def canguru(c, quadril, inclina, pe, planta, rabo, cabeca=0., braco=0., orelha=0., filhote=None, cara=1.32, olha=0., pisca=False, alcance=6.):
    """Canguru virado para a direita, em unidades de 1/72 da altura. quadril (x, z); inclina e planta em graus; pe (x, z) é a ponta do dedo; cara é o tamanho da cabeça, grande para se ler de longe."""
    hx, hz = quadril
    q = math.radians(inclina)
    eixo = lambda s, n=0.: (hx + s * sin(q) + n * cos(q), hz + s * cos(q) - n * sin(q))      # sobe pelas costas s, e n para a frente do peito
    P = lambda p, y=0.: (p[0], y, p[1])
    c.ball(P(eixo(3, -1)), (9.6, 8.6, 10), PELO, 2)
    c.cone(P(eixo(5)), P(eixo(23, 1)), 8.6, 5.8, PELO, 5, flat=.9)
    c.cone(P(eixo(5, 5.4)), P(eixo(22, 4.4)), 6.2, 4., CREME, 2.4, flat=.86)      # peito e barriga claros
    cab = eixo(33 + cabeca * .5, 4.4 + cabeca)
    c.cone(P(eixo(20, .5)), P(cab), 4.9, 4.2, PELO, 3)
    c.cone(P(eixo(21, 4.4)), P((cab[0] + 1.6, cab[1] - 3)), 3.2, 2.2, CREME, 1.6)
    rosto(c, cab, cara, orelha, olha, pisca)
    for s in (-1, 1):
        omb, g = eixo(20, 4.4), math.radians(30 + braco)                  # bracinhos dobrados
        cot = (omb[0] + 6.4 * sin(g), omb[1] - 6.4 * cos(g))
        mao = (cot[0] + alcance * cos(g * .4), cot[1] - alcance * sin(g * .4) + 1)
        c.cone(P(omb, s * 5.4), P(cot, s * 6.2), 2.6, 2., PELO, 1)
        c.cone(P(cot, s * 6.2), P(mao, s * 4.8), 2., 1.7, PELO, .8, ESCURO)
        t = math.radians(planta)                                          # pé comprido, canela e coxa: o joelho aponta para a frente
        cal = (pe[0] - 16 * cos(t), pe[1] + 16 * sin(t))
        dx, dz = cal[0] - hx - 1, cal[1] - hz
        d = min(29.5, max(6, math.hypot(dx, dz)))
        coxa, canela = 14.5, 16.
        k = math.acos(max(-1, min(1, (coxa ** 2 + d * d - canela ** 2) / (2 * coxa * d))))
        r = math.atan2(dz, dx) + k
        jo = (hx + 1 + coxa * cos(r), hz + coxa * sin(r))
        y = s * 7.
        c.cone(P((hx + 1, hz + 1), y * .8), P(jo, y), 7.8, 4.4, PELO, 3)
        c.cone(P(jo, y), P(cal, y), 4.1, 2.1, PELO, 1.4)
        c.cone(P(cal, y), P((pe[0] - 2, pe[1] + .6), y), 2.8, 2.4, PELO, 1, ESCURO)
    a = math.radians(rabo)                                                # rabo grosso
    pontos, x, z, g = [eixo(1, -5)], *eixo(1, -5), math.radians(200)
    for i in range(4):
        x, z = x + 11.4 * cos(g), max(2.8, z + 11.4 * sin(g))
        pontos.append((x, z))
        g += a / 3
    c.tube([P(p) for p in pontos], [6.2, 5., 3.9, 3., 2.], PELO, 3, ESCURO)
    if filhote is not None:                                               # o filhote na bolsa: a cabeça sempre de fora
        bx, bz = eixo(1.5, 11.5)
        c.ball(P((bx - 1.8, bz)), (6.8, 7., 7.6), CREME, 2.4)
        c.cone(P((bx + .2, bz + 2)), P((bx + 1.4, bz + 8 + filhote)), 3.8, 3.6, PELO, .8)
        rosto(c, (bx + 1.6, bz + 9.4 + filhote), .86)


def rosto(c, cab, k, orelha=0., olha=0., pisca=False):
    """A cabeça, do focinho às orelhas, em volta do ponto cab (x, z): k é o tamanho; olha vira o rosto (em graus) para quem está de frente."""
    a = math.radians(olha)
    def P(x, z, y=0.):
        return (cab[0] + k * (x * cos(a) + y * sin(a)), k * (y * cos(a) - x * sin(a)), cab[1] + k * z)
    c.ball(P(0, 0), k * 4.7, PELO, 2 * k)
    c.cone(P(1, -.6), P(8.3, -1.9), 3.9 * k, 2.7 * k, PELO, 1.6 * k)
    c.cone(P(3, -2.7), P(8.6, -2.8), 2.5 * k, 2.2 * k, CREME, .8 * k)
    c.ball(P(10.5, -1.), (1.3 * k, 1.5 * k, 1.15 * k), '#2a1a1c', .3 * k)
    for s in (-1, 1):
        if pisca:
            c.ball(P(3., .8, s * 4.1), (1.9 * k, 1.5 * k, .5 * k), '#3a1c14', .1)
        else:                                                             # olho preto com um brilho
            c.ball(P(2.9, 1.2, s * 3.6), 1.8 * k, '#1c1216', .1)
            c.ball(P(3.7, 2.2, s * 4.75), .5 * k, '#ffffff', .02)
        b, fora = math.radians(-12 + orelha * (1 if s < 0 else .2)), math.radians(30) * s
        d = Vector((sin(b), sin(fora), cos(b) * cos(fora))).normalized()      # a orelha é uma folha com ponta, rosa por dentro e aberta para o lado: comprida e em pé vira coelho, redonda vira rato
        lado = Vector((cos(b), 0, -sin(b)))
        fundo = lado.cross(d).normalized()
        eixos = [[v.x * cos(a) + v.y * sin(a), v.y * cos(a) - v.x * sin(a), v.z] for v in (lado, fundo, d)]
        base = Vector((-1.4, s * 2.6, 3.))
        for cor, raios, dx, dy, sobe in ((PELO, (2.9, 2., 6.), 0, 0, 4.8), (PELO, (1.8, 1.4, 3.5), 0, 0, 8.5), (ROSA, (1.75, 1.35, 4.2), .7, -1.05, 5.2)):
            v = base + Vector((dx, dy, 0)) + d * sobe
            c.ball(P(v.x, v.z, v.y), [r * k for r in raios], cor, .7 * k if cor == PELO else .15, turn=eixos)


def fotos(path, poses, box, nome, giro=0.):
    """Fotografa cada pose no recorte box (x0, x1, z0, z1), com o chão em z = 0."""
    x0, x1, z0, z1 = box
    k = 2.6
    for i, pose in enumerate(poses):
        if os.environ.get('QUADROS') and i not in range(*map(int, os.environ['QUADROS'].split(':'))):
            continue
        reset()
        c = Clay()
        canguru(c, **pose)
        v, f, tom = c.mesh(float(os.environ.get('PASSO', .5)))
        a = math.radians(giro)                                            # vira um pouco de frente, para mostrar as duas orelhas
        v = np.stack([v[:, 0] * cos(a) + v[:, 1] * sin(a), v[:, 1] * cos(a) - v[:, 0] * sin(a), v[:, 2]], 1)
        painted('canguru', v, f, tom, rough=.7, coat=.08)
        ambient('#d6e6ff', '#ffd9b0', .78)
        light('SUN', (70, -110, 120), (0, 0, 0), '#fff3dc', 2.3, .1)
        light('SUN', (-90, -60, 40), (0, 0, 0), '#cfe0ff', .5, .1)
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


CAIXA = (-50, 46, -2, 78)                                                # o recorte dos quadros do pulo


def pulando(path):
    fotos(path, [dict(pulo(k / QUADROS), orelha=-28) for k in range(QUADROS)], CAIXA, 'sydney-pulo', 18)      # no pulo a orelha vai para trás


# A mãe, sentada de três quartos: o filhote sobe na bolsa, ela mexe a orelha, vira o rosto para quem joga e pisca.
MAE = [dict(filhote=f, orelha=o, olha=v, pisca=p) for f, o, v, p in ((0, 0, 0, 0), (2.2, 0, 0, 0), (4.6, 0, 0, 0), (4.6, -16, 0, 0), (4.6, -30, 0, 0), (0, -16, 0, 0), (0, -30, 0, 0), (4.6, 0, 14, 0), (4.6, 0, 28, 0), (4.6, 0, 28, 1), (0, 0, 0, 1))]


def parado(path):
    base = dict(quadril=(0, 21), inclina=9, pe=(17, 1.8), planta=2, rabo=42, cabeca=1., braco=-30, alcance=4.4)
    fotos(path, [dict(base, **q) for q in MAE], (-50, 34, -2, 84), 'sydney-mae', 46)


def vulto(path):
    """O canguru da placa: só a silhueta conta."""
    fotos(path, [dict(quadril=(0, 30), inclina=30, pe=(-6, 2), planta=48, rabo=24, braco=6, cara=1.05)], (-58, 50, -2, 84), 'sydney-vulto')


def placa(path):
    """A placa amarela de canguru na pista: o bicho preto entra na composição. Pé do poste em (60, 130)."""
    def build(m):
        x, y = 60, U(40)
        m['poste'].box(x - 2.2, x + 2.2, 2, 6, U(130), y + 6)
        for nome, r, y0 in (('beira', 34, 0), ('amarelo', 32, -1.2), ('beira', 29.4, -1.8), ('amarelo', 28, -2.6)):
            m[nome].prism([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], y0, y0 + 2)
    moving(path, build, dict(poste=dict(color='#c9d3e2', rough=.4, metal=.3), beira=dict(color='#2a2430', rough=.6), amarelo=dict(color='#ffcd12', rough=.4, glow='#ffb400', power=.3)), (18, 0, 102, 134), AR, SOL, 3)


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
    moving(path, build, dict(casco=dict(color='#137a56', rough=.4), creme=dict(color='#ffeec8', rough=.55), ouro=dict(color='#ffc23c', rough=.4), janela=dict(color='#3f7fb4', rough=.2), chamine=dict(color='#ffcf4a', rough=.45), escuro=dict(color='#22303c', rough=.6)), (-2, -6, 122, 62), AR, SOL + [FRENTE], scale=2.4)


def frame(path):
    """Colunas de ferro da Harbour Bridge, com a treliça em X e rebites de ouro, sobre base de arenito; no alto, folhas de eucalipto com flor de acácia."""
    reset()
    f = Frame('arenito', 'claro', 'ferro', 'fundo', 'barra', 'ouro', 'folha', 'folha2', 'acacia', 'miolo', 'galho')
    f.box('fundo', -40, 42, 190, 1262, -40, 4)
    f.box('ferro', 35, 47, 190, 1262, -40, 22)
    f.box('ferro', -40, 4, 190, 1262, -40, 22)
    lo, hi, passo = 4, 35, 46
    y0, y1 = 200, 1258
    chapas = [y0 + (y1 - y0) * k / 4 for k in range(5)]
    for a, b in zip(chapas, chapas[1:]):
        n = round((b - a - 34) / passo)
        ya, yb = a + 17, b - 17
        for k in range(n):
            u, v = ya + (yb - ya) * k / n, ya + (yb - ya) * (k + 1) / n
            f.beam('barra', (lo, u, 10), (hi, v, 10), 3.1, 3.1, 4)
            f.beam('barra', (hi, u, 13), (lo, v, 13), 3.1, 3.1, 4)
            f.ball('ouro', (lo + hi) / 2, (u + v) / 2, 17, 3.3, 14)
            f.ball('ouro', 41, (u + v) / 2, 22, 2.7, 14)
            f.ball('ouro', 41, u, 22, 2.7, 14)
    for a in chapas[1:-1]:
        f.box('ferro', -40, 49, a - 17, a + 17, -40, 26)
        for x in (12, 26, 40):
            for d in (-8, 8):
                f.ball('ouro', x, a + d, 26, 2.9, 14)
    f.box('claro', -40, 54, 184, 200, -40, 28)                           # capitel e base
    f.box('arenito', -40, 60, 172, 185, -40, 33)
    f.box('claro', -40, 66, 162, 173, -40, 38)
    f.box('claro', -40, 54, 1258, 1272, -40, 28)
    f.box('arenito', -40, 60, 1272, 1326, -40, 34)
    f.box('claro', -40, 66, 1326, 1342, -40, 40)
    f.poly('miolo', [(-60, -40), (196, -40), (176, -6), (128, 20), (88, 60), (58, 104), (40, 150), (12, 188), (-60, 214)], 4, 10)
    rnd = random.Random(6)
    galhos = [((-16, -36), (80, -44), (196, -48)), ((-24, 14), (40, -18), (120, -40)), ((-10, 150), (70, 96), (118, 30)), ((-10, 90), (60, 40), (150, 6)), ((-10, 30), (90, -4), (190, -14)), ((-10, 196), (30, 150), (62, 120))]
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
    f.shoot(path, dict(arenito=dict(color='#eeb56c', rough=.85, mottle=.4, second='#d8924e', scale=.05), claro=dict(color='#ffdfa6', rough=.8, mottle=.3, second='#f0bf80', scale=.05), ouro=dict(color='#ffc93c', rough=.35), ferro=dict(color='#3f5fae', rough=.5), barra=dict(color='#5b7fd0', rough=.5), fundo=dict(color='#1c2c66', rough=.8),
                       folha=dict(color='#5fae84', rough=.5), folha2=dict(color='#9ad6a4', rough=.5), acacia=dict(color='#ffd21f', rough=.7), miolo=dict(color='#2c6e58', rough=.9), galho=dict(color='#b98a68', rough=.8)),
            sky=('#b9e2ff', '#ffd8a8', .62), sun=('#fff0d2', 1.5))
