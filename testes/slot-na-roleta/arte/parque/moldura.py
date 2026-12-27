"""A moldura do parque: colunas torcidas em vermelho e creme com cordão de ouro, capitéis em cálice e a cortina de veludo recolhida no alto. Fica na frente de tudo, sem perspectiva, espelhada."""
from oficina import *

CX, TOPO, PE = 10, 330, 1240                                              # eixo da coluna da esquerda e onde o fuste começa e acaba (y do quadro)
BRILHO = dict(aspero=.24, verniz=.8, quina=.5, fundo=.6, alcance=9)
TINTAS = dict(
    vermelho=dict(cor='#d8102e', fresta='#4a0626', **BRILHO), creme=dict(cor='#ffeed4', fresta='#b06a7a', **BRILHO), azul=dict(cor='#1c4adf', fresta='#120c58', **BRILHO),
    ouro=dict(OURO, quina=.6, alcance=8, fundo=.6),
    joia=dict(cor='#ffc93c', metal=.35, aspero=.25, verniz=.6, quina=.4, luz='#ffb020', forca=.12),
    lampada=dict(cor='#fff2c8', luz='#ffd27e', forca=4., quina=0),
    veludo=dict(cor='#b40a26', aspero=.62, veludo=.55, quina=0, fresta='#3a0420', fundo=.75, alcance=22),
    franja=dict(cor='#ffc23c', metal=.55, aspero=.35, quina=0, fresta='#b8560e', fundo=.6, alcance=5, luz='#ff9d1e', forca=.06))


def curva_s(a, b, n=9):
    """Moldura em S entre dois pontos do perfil."""
    return [(a[0] + (b[0] - a[0]) * (.5 - .5 * cos(pi * k / n)), a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]


class Moldura:
    def __init__(self):
        self.m = Pecas()

    def anel(self, nome, y, perfil, n=96, x=CX):
        """perfil em (raio, y para baixo a partir de y)."""
        self.m[nome].gira([(r, U(y + b)) for r, b in reversed(perfil)], x, 0, n)

    def cornija(self, nome, x, f, perfil):
        """Moldura reta que dá a volta na quina: perfil é (para fora, y do quadro)."""
        self.m[nome].folha([[(-60, -f - o, U(y)), (x + o, -f - o, U(y)), (x + o, 60, U(y))] for o, y in perfil])

    def corda(self, pontos, raio, volta=5.2, n=9, nome='ouro'):
        """Cordão torcido: dois fios que se enrolam."""
        p = np.asarray(pontos, float)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
        q = np.arange(0, s[-1], raio * .55)
        c = np.stack([np.interp(q, s, p[:, k]) for k in range(3)], 1)
        d = np.gradient(c, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        u = np.cross(d, (0, .3, 1.))
        u /= np.linalg.norm(u, axis=1, keepdims=True) + 1e-9
        w = np.cross(d, u)
        for fase in (0, pi):
            a = q / (raio * volta) * tau + fase
            self.m[nome].tubo(c + raio * .46 * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w), raio * .62, n)

    def fuste(self):
        m, passo = self.m, 74
        ys = np.linspace(PE, TOPO, 760)
        for j, cor in enumerate(('vermelho', 'creme')):
            g = []
            for y in ys:
                base = pi * j - pi * (PE - y) / passo
                g.append([(CX + r * cos(base + pi * q), r * sin(base + pi * q), U(y)) for q, r in ((q, 33.6 + 5.4 * sin(pi * q) ** .62) for q in np.linspace(0, 1, 15))])
            m[cor].folha(g)
            self.corda([(CX + 35.6 * cos(pi * j - pi * (PE - y) / passo), 35.6 * sin(pi * j - pi * (PE - y) / passo), U(y)) for y in np.linspace(PE, TOPO, 900)], 3.1)

    def cinta(self, y):
        """Anel com lâmpadas: duas molduras de ouro e uma faixa azul."""
        toro = lambda r, b, g: [(r - 5, b - g)] + [(r + g * sin(pi * k / 8), b - g * cos(pi * k / 8)) for k in range(9)] + [(r - 5, b + g)]
        self.anel('azul', y, [(45.4, 5), (46.8, 9), (47.2, 13), (46.8, 17), (45.4, 21)])
        self.anel('ouro', y, toro(43.4, 3.2, 3.6))
        self.anel('ouro', y, toro(43.4, 22.8, 3.6))
        self.anel('ouro', y, toro(40.2, -1.8, 2.))
        self.anel('ouro', y, toro(40.2, 27.8, 2.))
        for q in range(9):
            a = -pi / 2 + (q - 4) * .33
            x, d = CX + 47.6 * cos(a), 47.6 * sin(a)
            self.m['ouro'].tubo([(x + 4.9 * cos(t) * cos(a + pi / 2), d + 4.9 * cos(t) * sin(a + pi / 2), U(y + 13) + 4.9 * sin(t)) for t in np.linspace(0, tau, 25)], .9, 8, fecha=False)
            self.m['lampada'].bola((x, d, U(y + 13)), 3.9, 24)

    def capitel(self):
        m = self.m
        self.anel('azul', 0, [(63, 262), (61, 270), (55, 283), (48.5, 297), (43, 312), (40.5, 326), (39.6, 334)])
        self.anel('ouro', 0, [(40, 322), (43.4, 323.4), (46, 327), (46.6, 330.4), (45.4, 334), (42.4, 336.4), (38, 337)])
        self.anel('ouro', 0, [(55, 250), (64, 252), (67.4, 255), (68.4, 258.6), (67, 262.4), (63, 265), (56, 266)])
        raio = lambda y: np.interp(y, [262, 270, 283, 297, 312, 326, 334], [63, 61, 55, 48.5, 43, 40.5, 39.6])
        for a0, y0, alto, larga, sai, fora in ((.5, 324, 56, .2, 1., 4.), (0, 327, 41, .235, 2.6, 6.)):      # cálice de pétalas lisas e bojudas: as de trás aparecem entre as da frente
            for k in range(12):
                a = -pi / 2 + tau * (k + a0) / 12
                if sin(a) > .45:
                    continue
                g = []
                for t in np.sin(np.linspace(0, pi / 2, 30)):
                    w = larga * (.86 + .14 * min(1, t / .5)) * (1 - max(0, (t - .5) / .5) ** 2.2) ** .5
                    y = y0 - alto * t
                    r = lambda q: raio(y) + sai + fora * t ** 2.4 + 3.4 * max(0, 1 - q * q) ** .5 * (1 - .35 * t)
                    g.append([(r(q) * cos(a + w * q) + CX, r(q) * sin(a + w * q), U(y)) for q in np.sin(np.linspace(-pi / 2, pi / 2, 19))])
                m['ouro'].folha(g)
        self.cornija('creme', 72, 62, [(0, 247), (0, 226)])
        self.cornija('ouro', 72, 62, [(-1, 214.4), (6.2, 214.4), (6.2, 216.8), *curva_s((5.2, 217.4), (1.6, 223)), (1.6, 224.2), (.9, 224.6), (.9, 226.4), (-1, 226.6)])
        self.cornija('ouro', 72, 62, [(-1, 246.4), (1.2, 246.6), (2.2, 247.6), (2.6, 249), (2.2, 250.4), (1, 251.2), (-8, 251.4)])
        for x in (-14, 6.5, 27, 47.5, 64.5):
            m['ouro'].tubo([(x + 7 * cos(t), -62.6, U(236.6) + 7 * sin(t)) for t in np.linspace(0, tau, 33)], 1.1, 8, fecha=False)
            m['lampada'].bola((x, -62.8, U(236.6)), 5.5, 28)

    def pedestal(self):
        m = self.m
        self.anel('ouro', 0, [(37, 1226), (42, 1227), (45.6, 1230), (46.6, 1233.6), (45.4, 1237), (43, 1239), (46, 1241), (49, 1245)])
        self.cornija('vermelho', 60, 56, [(0, 1326), (0, 1250)])
        self.cornija('ouro', 60, 56, [(-30, 1242.4), (5.6, 1242.4), (6.4, 1243.4), (6.4, 1245.6), *curva_s((5.4, 1246.2), (1.6, 1251)), (1.6, 1252.4), (0, 1253)])
        self.cornija('ouro', 60, 56, [(0, 1300.6), (1.2, 1301), *curva_s((1.4, 1302.4), (5.4, 1307.4)), (6.4, 1308), (6.8, 1309.4), (6.8, 1326)])
        P = plano(27, -56, U(1277))
        fora = [(-15, 0), (0, -19), (15, 0), (0, 19)]
        m['ouro'].folha([[P(u * q, v * q, d) for u, v in fora] for q, d in ((1.24, 0), (1.24, 1.8), (1.1, 2.8), (.97, 1.6))], volta=True)
        m['azul'].soma([P(0, 0, 6.)] + [P(u * .55, v * .55, 5.2) for u, v in fora] + [P(u, v, 1.6) for u, v in fora], [(0, 1 + i, 1 + (i + 1) % 4) for i in range(4)] + [(1 + i, 5 + i, 5 + (i + 1) % 4, 1 + (i + 1) % 4) for i in range(4)])

    def cortina(self):
        """O pano desce da borda de cima em pregas que se apertam na presilha; barra de ouro torcida e franja fio a fio."""
        m = self.m
        nu, nv = 260, 110
        us, vs = np.linspace(0, 1, nu), np.linspace(0, 1, nv)
        presilha = np.array([17., 187.])
        def dentro(v):                                                    # a beira de dentro: cai da borda e corre para a presilha
            t = v
            return np.array([178 * (1 - t) ** 1.42 + (presilha[0] + 13) * (1 - (1 - t) ** 1.42) - 6 * sin(pi * t), -24 + (presilha[1] + 26) * t ** .92 + 9 * sin(pi * t)])
        fora = lambda v: np.array([-46 + (presilha[0] - 10 + 46) * v ** 2.6, -24 + (presilha[1] + 22) * v])
        dobras = 5.
        def fundo(u, v):
            """Pregas largas e redondas, cada uma um pouco diferente, com um vinco menor no meio."""
            f = u * dobras + .16 * sin(u * 9.1) + .1 * sin(v * 3 + u * 4)
            c = .5 - .5 * cos(tau * f)
            grande = c ** .72
            fino = .5 - .5 * cos(tau * (f * 2 + .22))
            aperta = 1 - .52 * v ** 2.2
            return (24 * grande + 4.2 * fino * grande) * aperta * (.5 + .5 * min(1, v * 4 + .35))
        g, beira = [], []
        for v in vs:
            a, b, linha = fora(v), dentro(v), []
            for u in us:
                q = u + .012 * sin(tau * u * dobras) * (1 - v)
                x, y = a + (b - a) * q
                y += 20 * sin(pi * v) * (1 - v) * sin(pi * u) * .8
                linha.append((x, -(74 + fundo(u, v)), U(y)))
            g.append(linha)
            beira.append(linha[-1])
        m['veludo'].folha(g)
        beira = np.array(beira) + (0, -3, 0)
        self.corda(beira, 3.6)
        s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(beira, axis=0), axis=1))])
        sorte = np.random.default_rng(4)
        for q in np.arange(1, s[-1] - 2, 1.75):                           # franja
            p = np.array([np.interp(q, s, beira[:, k]) for k in range(3)])
            comp = 11.5 + sorte.normal(0, .5)
            sai = np.array([1.2 + sorte.normal(0, .35), sorte.normal(0, .5), 0])
            m['franja'].tubo([p + (0, 0, -1), p + sai * .45 + (0, 0, -comp * .5), p + sai * .7 + (0, 0, -comp)], (.8, .95, .7), 6)
        # presilha: três voltas de cordão, um botão de ouro com joia e a borla
        for k in range(3):
            y = 178 + k * 7.4
            self.corda([(-40 + 74 * t, -(100 + 15 * sin(pi * min(1, t * 1.02))), U(y + 5 * sin(pi * t))) for t in np.linspace(0, 1, 60)], 4.4)
        x, d, y = 22, -124, 189
        m['ouro'].bola((x, d, U(y)), 10.6, 40)
        for k in range(14):
            a = tau * k / 14
            m['ouro'].bola((x + 10.6 * cos(a), d - 2.2, U(y) + 10.6 * sin(a)), 2.3, 14)
        m['vermelho'].bola((x, d - 8, U(y)), 5.4, 28)
        self.corda([(x, d + 2, U(198)), (x + .6, d, U(205)), (x, d, U(212))], 2.4)
        m['ouro'].gira([(1.6, 4.6), (4.8, 3.4), (6.4, .8), (6.2, -1.6), (4.6, -3.6), (5.4, -4.6), (6.6, -6), (6.2, -7.6), (4.4, -8.6)][::-1], x, d, 36, U(216))
        for anel, r1, n in ((0, 9.6, 34), (1, 7., 26)):
            for k in range(n):
                a = tau * (k + .5 * anel) / n
                if sin(a) < .3:
                    fio = [(x + (4.6 + (r1 - 4.6) * t ** .7) * cos(a), d + (4.6 + (r1 - 4.6) * t ** .7) * sin(a), U(223.5 + 27 * t)) for t in np.linspace(0, 1, 7)]
                    m['franja'].tubo(fio, np.linspace(.95, 1.15, 7), 7)

    def monta(self):
        self.fuste()
        for y in (560, 790, 1020):
            self.cinta(y)
        self.capitel()
        self.pedestal()
        self.cortina()


def ergue(lados=(0, 1)):
    f = Moldura()
    f.monta()
    for nome, malha in f.m.items():
        ob = malha.poe('mo_' + nome, tinta('mo_' + nome, **TINTAS[nome]))
        if 0 not in lados:
            ob.location, ob.scale = (W, 0, 0), (-1, 1, 1)
        elif 1 in lados:
            par = ob.copy()
            par.location, par.scale = (W, 0, 0), (-1, 1, 1)
            bpy.context.collection.objects.link(par)
    return f


def luz():
    """A luz vem do meio do quadro, igual dos dois lados; o fundo é escuro para a cena brilhar entre as colunas."""
    ambiente([(-1, '#8a3a6a'), (-.1, '#c0607e'), (.15, '#b07ad0'), (1, '#6a5ae0')],
             [(-1, '#6a2414'), (-.78, '#f0a848'), (-.55, '#ffcf78'), (-.3, '#a8481c'), (-.06, '#e08a30'), (.05, '#ffe6b0'),      # a claridade de baixo é o piso: sem ela o ouro que olha para baixo fica marrom
              (.22, '#f0b0a0'), (.55, '#8a5cd0'), (1, '#2c2080')], .5, .9)
    for x in (-1, 1):
        sol((.34 * x, -.72, .62), '#fff0de', 2.1, 5)
        sol((.62 * x, -.66, .3), '#fff4e4', 4.2, 20, so_reflexo=True)          # o risco de brilho do verniz desce a coluna inteira
        sol((.2 * x, -.7, .7), '#fff4e4', 1.6, 26, so_reflexo=True)
