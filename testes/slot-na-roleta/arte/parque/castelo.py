"""O castelo do Parque Real: conto de fadas com desenho próprio (o da Disney é marca registrada: nada das torres, do relógio nem do arco de luz dele).

Formas grandes e lisas. O detalhe é só sugerido: umas pedras aqui, umas telhas ali, e poucas janelas acesas.
Medidas da casa: x a partir do eixo, y para o fundo e z a partir do chão. CASA leva para a cena.
"""
from oficina import *
from paleta import *
from scipy.interpolate import PchipInterpolator

EIXO, PE, S = 666, 472, .97
CASA = lambda x, y, z: (EIXO + S * x, S * y, U(PE) + S * z)
TINTAS = dict(
    pedra=dict(cor=MURO, aspero=.7, quina=1., fresta=SOMBRA, fundo=.65, alcance=16),
    longe=dict(cor=MURO_LONGE, aspero=.75, quina=1., fresta=SOMBRA, fundo=.55, alcance=16),
    guarnicao=dict(cor=GUARNICAO, aspero=.5, verniz=.1, quina=.8, fresta=SOMBRA, fundo=.55, alcance=9),
    telha=dict(cor=TELHA, aspero=.42, verniz=.3, quina=.45, fresta=TELHA_FUNDO, fundo=.5, alcance=7),
    ouro=dict(OURO, cor=OURO_COR, aspero=.3),
    estrela=dict(OURO, cor='#ffd890', aspero=.3, luz='#ffb040', forca=.28),
    vidro=dict(cor='#000000', vitral=(LUZ, LUZ_BEIRA, 1.5)),
    porta=dict(cor='#000000', vitral=(LUZ, LUZ_BEIRA, 2.)),
    bandeira=dict(cor='#000000', aspero=1., quina=0))
_t = [(0, 1.), (.05, .90), (.12, .79), (.22, .665), (.36, .515), (.52, .365), (.7, .222), (.86, .104), (1., .02)]
CHAPEU = PchipInterpolator(*zip(*_t))                                    # beira aberta e ponta fina, como chapéu de bruxa


class Castelo:
    def __init__(self, semente=5):
        self.m, self.mastros, self.janelas, self.sorte = Pecas(), [], [], np.random.default_rng(semente)

    def telhado(self, cx, cy, z, R, h, fiada=8.5, ponteira=1.):
        """Cone liso em fiadas largas, uma por cima da outra, com um filete de ouro na beira e a ponteira."""
        n = max(5, round(h / fiada))
        perfil = [(R * .55, -2.4), (R - .8, -2.4), (R + .1, -1.6)]
        for i in range(n):
            a, b = i / n, (i + 1) / n
            sobra = 1.15 * (1 - .6 * a)
            perfil += [(max(.4, R * CHAPEU(t) + sobra * (1 - .85 * q)), h * t) for t, q in ((a + .004, 0), (a + (b - a) * .35, .3), (a + (b - a) * .7, .65), (b, 1))]
        self.m['telha'].gira(perfil, cx, cy, 96, z, (1, 1, 1))
        topo = z + h - 1
        o, e = self.m['ouro'], ponteira
        o.gira([(R - 1.4, -3.6), (R + .3, -3.3), (R + 1., -2.6), (R + .3, -1.8), (R - 1.4, -1.6)], cx, cy, 96, z)
        o.gira([(.6, topo - 5), (1.7 * e, topo - 1), (1.1 * e, topo + .6)], cx, cy, 24)
        o.bola((cx, cy, topo + 2.8 * e), 2.7 * e, 24)
        o.gira([(1.2 * e, topo + 4.8 * e), (.7 * e, topo + 6.6 * e), (.16, topo + 17 * e)], cx, cy, 16)

    def janela(self, P, w, h, peitoril=True, borda=2.2, nome='vidro'):
        """Vão aceso com uma guarnição lisa e o peitoril."""
        m = self.m
        vidro(m[nome], P, w, h, .3)
        varre(m['guarnicao'], P, arco(w, h), [(-.1, .2), (-.1, 1.5), (.5, 2.1), (borda - .5, 2.1), (borda, 1.5), (borda, -.6)])
        if peitoril:
            bloco(m['guarnicao'], P, -w - borda - .8, w + borda + .8, -2.6, 0, -.5, 3., 6)
        self.janelas.append((CASA(*P(0, h * .55, 2.)), w * S))

    def pedras(self, nome, P, u, v, n, lado=(9.6, 5.)):
        """Um remendo de pedra à vista: blocos vizinhos em volta de (u, v), que sugerem a parede inteira sem riscar a parede inteira."""
        L, A = lado
        postos, borda = [], [(0, 0)]
        while len(postos) < n:
            i, j = borda.pop(int(self.sorte.integers(len(borda))))
            if (i, j) in postos:
                continue
            postos.append((i, j))
            d = j % 2
            borda += [(i - 1, j), (i + 1, j)] * 2 + [(i - 1 + d, j + 1), (i + d, j + 1), (i - 1 + d, j - 1), (i + d, j - 1)]
        for i, j in postos:
            a, b, t = u + (i + .5 * (j % 2)) * L, v + j * A, self.sorte.uniform(.95, 1.05)
            bloco(self.m[nome], P, a - L * .47, a + L * .47, b - A * .44, b + A * .44, -.6, .8, 3, .04, (t, t, t))

    def torre(self, cx, cy, r, z, h, pedra='pedra', vaos=(), pe=0., arcos=0, pedras=(), ponteira=1.):
        """Torre redonda: rodapé, corpo liso, a galeria que abre em curva e o telhado."""
        m = self.m
        g = r * 1.2 + .8
        base = [(r + 3., -3), (r + 3., 5.6), (r + 1.4, 8.4), (r + .4, 9.4)] if not pe else [(r + .3, pe)]
        cova = [(r + (g - r) * (1 - cos(pi / 2 * q)), z - 26 + 10 * q) for q in np.linspace(0, 1, 9)]
        m[pedra].gira(base + [(r, z - 28)] + cova + [(g, z - 3)], cx, cy, 96)
        m['guarnicao'].gira([(g - .6, z - 17.4), (g + .9, z - 17.), (g + 1.4, z - 16), (g + .9, z - 15), (g - .6, z - 14.6)], cx, cy, 96)
        for k in range(arcos):
            a = -pi / 2 + (k - (arcos - 1) / 2) * 2 * pi / (arcos * 2.1)
            P = cilindro(cx, cy, g, a, z - 13.6)
            vidro(m['vidro'], P, 2.7, 5.2, .25, 10)
            varre(m['guarnicao'], P, arco(2.7, 5.2, 10), [(0, .1), (0, .9), (1., 1.), (1.1, -.4)])
        for ang, alt, w, alto in vaos:
            self.janela(cilindro(cx, cy, r, -pi / 2 + ang, alt), w, alto)
        for ang, alt, n in pedras:
            self.pedras(pedra, cilindro(cx, cy, r, -pi / 2 + ang, 0), 0, alt, n)
        self.telhado(cx, cy, z, r * 1.5, h, ponteira=ponteira)

    def ameias(self, x0, x1, y, fundo, z, n, pedra='pedra', alto=8.):
        passo = (x1 - x0) / (n - .4)
        for i in range(n):
            a = x0 + i * passo
            self.m[pedra].caixa(a, a + passo * .6, y, y + fundo, z - .5, z + alto)
            self.m['guarnicao'].caixa(a - .5, a + passo * .6 + .5, y - .5, y + fundo + .5, z + alto, z + alto + 2., .8)

    def monta(self):
        m, T = self.m, self.torre
        # Lá atrás: a torre grande e as duas que sobem com ela
        T(-4, 74, 27, 312, 134, 'longe', [(0, 252, 5.6, 15)], 150, 5, ponteira=1.25)
        T(-56, 62, 16.5, 252, 88, 'longe', [(0, 212, 3.8, 11)], 120)
        T(50, 64, 18, 270, 90, 'longe', [(0, 226, 4.2, 12)], 120)
        # O palácio: três janelas altas, cornija lisa e o telhado de quatro águas
        m['pedra'].caixa(-84, 88, -8, 60, 0, 184)
        m['guarnicao'].caixa(-88, 92, -12.6, 62, 180, 185)
        m['ouro'].caixa(-88.8, 92.8, -13.6, 62, 185, 187)
        A, B, C, D = (np.array(p, float) for p in ((-88, -13, 187), (92, -13, 187), (56, 22, 240), (-52, 22, 240)))
        normal = np.cross(B - A, D - A)
        normal /= np.linalg.norm(normal)
        m['telha'].soma([A - normal, B - normal, C - normal, D - normal, (-88, 60, 187), (92, 60, 187), (56, 60, 240), (-52, 60, 240)], [(0, 1, 2, 3), (1, 5, 6, 2), (0, 3, 7, 4), (3, 2, 6, 7)])
        n = 7
        for i in range(n):                                                 # as fiadas do telhado
            t0, t1 = i / n, min(1., (i + 1.12) / n)
            g = []
            for t, alto in ((t0, .1), (t0, 1.5), (t0 + (t1 - t0) * .3, 1.35), (t1, .1)):
                a, b = A + (D - A) * t, B + (C - B) * t
                g.append([a + (b - a) * q + normal * alto for q in np.linspace(0, 1, 12)])
            m['telha'].folha(g)
        for a, b in ((A, D), (B, C)):
            m['telha'].tubo([a + normal, b + normal], 1.7, 14)
        m['ouro'].tubo([D + (-1, 0, 0), C + (1, 0, 0)], 1.5, 12)
        for cx in (-46, 2, 50):
            self.janela(plano(cx, -8, 118), 8.4, 32, borda=2.8)
        cx, Q = 2, plano(2, -16, 0)                                       # uma mansarda só, no meio
        m['pedra'].caixa(cx - 11.5, cx + 11.5, -16, 26, 186, 208)
        m['pedra'].soma([Q(-11.5, 208, 0), Q(11.5, 208, 0), Q(0, 224, 0)], [(0, 1, 2)])
        for q in (-1, 1):
            a, b, c, d = (np.array(p, float) for p in (Q(q * 15, 203.4, 2.8), Q(0, 226.6, 2.8), (cx, 26, 226.6), (cx + q * 15, 26, 203.4)))
            m['telha'].soma([a, b, c, d], [(0, 1, 2, 3)])
            m['guarnicao'].tubo([Q(q * 15.2, 203, 3.), Q(0, 226.8, 3.)], 1.3, 10)
        m['ouro'].bola((cx, -19, 229), 2.3, 18)
        self.janela(plano(cx, -16, 191), 5., 10.5, borda=2.)
        T(-90, 0, 20, 204, 88, vaos=[(0, 150, 5., 14)], pedras=[(-.5, 118, 5)])
        T(96, 0, 21.5, 188, 86, vaos=[(0, 134, 5.4, 14)], pedras=[(.45, 104, 5)])
        # O muro da frente, a casa do portão e as duas torres das pontas
        for x0, x1 in ((-150, -38), (38, 158)):
            m['pedra'].caixa(x0, x1, -60, -6, 0, 78)                       # maciço até o palácio: um vão atrás dele guardava a luz do poente e manchava as torres
            m['guarnicao'].caixa(x0, x1, -63.5, -40, 75.5, 79.5)
            m['pedra'].caixa(x0, x1, -63, -40, -3, 8)
        self.ameias(-117, -46, -62, 11, 79.5, 5)
        self.ameias(47, 124, -62, 11, 79.5, 5)
        self.pedras('pedra', plano(-84, -60, 0), 0, 30, 6)
        self.pedras('pedra', plano(98, -60, 0), 0, 44, 7)
        self.portal()
        T(-138, -58, 20, 116, 72, vaos=[(0, 52, 5., 13)], pedras=[])
        T(146, -58, 21, 116, 74, vaos=[(0, 52, 5.2, 14)], pedras=[(-.3, 26, 4)])
        m['guarnicao'].caixa(-164, 174, -84, -40, -4, -.5)
        for cx in (-138, 146):                                             # bandeira preta de estúdio, que ninguém vê: corta a luz do poente que batia nas costas da torre da ponta e manchava a de trás
            m['bandeira'].caixa(cx - 24, cx + 24, -36, -34, 79, 190)

    def portal(self):
        """A casa do portão: um vão fundo com a luz vindo de dentro, arco liso e a estrela de ouro."""
        m, y, w, h, topo, L, n = self.m, -78, 23, 48, 116, 42, 18
        P = plano(0, y, 0)
        caminho = arco(w, h, n)
        fora = [((-L if u <= 0 else L), v) if b == 0 else ((L * a / max(abs(a), abs(b) * L / (topo - h))), min(topo, h + L * b / max(abs(a), abs(b) * L / (topo - h)))) for u, v, a, b in caminho]
        pts, faces = [], []
        for (u, v, a, b), (x, z) in zip(caminho, fora):
            pts += [P(u, v, 0), P(x, z, 0)]
        faces += [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(caminho) - 1)]
        base = len(pts)
        pts += [P(-L, topo, 0), P(L, topo, 0)]
        esq = max(i for i in range(len(fora)) if fora[i][0] <= -L + .01)
        dir_ = min(i for i in range(len(fora)) if fora[i][0] >= L - .01)
        faces += [(2 * esq + 1, 2 * esq + 3, base), (2 * dir_ + 1, base + 1, 2 * dir_ - 1)]
        m['pedra'].soma(pts, faces)
        for lado in (-L, L):
            m['pedra'].soma([(lado, y, -3), (lado, -40, -3), (lado, -40, topo), (lado, y, topo)], [(0, 1, 2, 3)])
        varre(m['pedra'], P, caminho, [(0, 0), (0, -26)])
        vidro(m['porta'], P, w, h, -26, 18)
        varre(m['guarnicao'], P, caminho, [(.2, -3), (.2, 1.8), (1., 2.8), (5.4, 2.8), (6.4, 1.8), (6.4, -1)])
        varre(m['ouro'], P, caminho, [(-.5, -4), (-.5, 1.), (0, 1.9), (.8, 2.2), (1.4, 1.6)])
        m['guarnicao'].caixa(-L - 2.4, L + 2.4, y - 4, -40, topo - 4, topo)
        self.ameias(-L - 1, L + 1, y - 3, 12, topo, 5, alto=8.6)
        r, Q = 8.6, plano(0, y - .4, 93.5)
        pontas = [((r if i % 2 == 0 else r * .46) * sin(tau * i / 10), (r if i % 2 == 0 else r * .46) * cos(tau * i / 10)) for i in range(10)]
        m['estrela'].soma([Q(0, 0, 2.6)] + [Q(a, b, .9) for a, b in pontas] + [Q(a, b, -.6) for a, b in pontas], [(0, 1 + (i + 1) % 10, 1 + i) for i in range(10)] + [(1 + i, 1 + (i + 1) % 10, 11 + (i + 1) % 10, 11 + i) for i in range(10)])


def acende(forca=1.25):
    """Refletores no pé dos muros e a luz do portão, que se derrama na praça."""
    p = lambda x, y, z: CASA(x, y, z)
    for x, q in ((-88, .8), (-14, .35), (18, .35), (92, .8), (148, .5)):
        foco(p(x, -128, 2), p(x, -50, 84), '#ffc68c', 1.5e5 * q * forca, 8, 100, .9)
    for x, z in ((-32, 190), (36, 190)):
        f = foco(p(x, 20, z + 46), p(-4, 74, 292), '#ffd0b0', .9e5 * forca, 7, 105, .9)
        grupo = bpy.data.collections.new('torre_grande')                     # só as torres de trás: de raspão, ele queimaria a cumeeira
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.name.startswith('longe'):
                grupo.objects.link(o)
        f.light_linking.receiver_collection = grupo
    foco(p(0, -60, 36), p(0, -170, -20), '#ffbe62', 1.7e5 * forca, 10, 125, .7)


def ergue():
    c = Castelo()
    c.monta()
    for nome, malha in c.m.items():
        ob = malha.poe(nome, tinta(nome, **TINTAS[nome]))
        ob.location, ob.scale = CASA(0, 0, 0), (S, S, S)
        if nome == 'bandeira':
            ob.visible_camera = ob.visible_glossy = ob.visible_shadow = False
    acende()
    return c
