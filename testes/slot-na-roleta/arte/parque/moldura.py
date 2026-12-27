"""A moldura do parque: duas colunas lisas com um anel de ouro em cima e outro embaixo, e a cortina de veludo vinho recolhida no alto. Mais escura que a cena, para o parque brilhar no meio. Sem perspectiva, espelhada."""
from oficina import *
from paleta import *

CX, TOPO, PE = 8, 262, 1246                                               # eixo da coluna da esquerda e onde o fuste começa e acaba (y do quadro)
TINTAS = dict(
    coluna=dict(cor='#46246e', fresta='#170a38', aspero=.34, verniz=.5, quina=.8, fundo=.7, alcance=14),
    ouro=dict(OURO, cor=OURO_COR, quina=.7, alcance=9, aspero=.3),
    veludo=dict(cor=VINHO, aspero=.7, veludo=.4, quina=0, fresta='#1c0418', fundo=.8, alcance=30))


def curva_s(a, b, n=9):
    return [(a[0] + (b[0] - a[0]) * (.5 - .5 * cos(pi * k / n)), a[1] + (b[1] - a[1]) * k / n) for k in range(n + 1)]


class Moldura:
    def __init__(self):
        self.m = Pecas()

    def anel(self, nome, perfil, n=96, x=CX):
        """perfil em (raio, y do quadro)."""
        self.m[nome].gira([(r, U(y)) for r, y in reversed(perfil)], x, 0, n)

    def cornija(self, nome, x, f, perfil):
        """Moldura reta que dá a volta na quina: perfil é (para fora, y do quadro)."""
        self.m[nome].folha([[(-60, -f - o, U(y)), (x + o, -f - o, U(y)), (x + o, 60, U(y))] for o, y in perfil])

    def toro(self, r, y, g):
        return [(r - 5, y - g)] + [(r + g * sin(pi * k / 10), y - g * cos(pi * k / 10)) for k in range(11)] + [(r - 5, y + g)]

    def coluna(self):                                                      # o fuste sobe por trás da cortina até sair do quadro: não há ponta para aparecer
        self.anel('coluna', [(35, -40)] + [(35 + 2.4 * t ** 1.5, 150 + (PE - 146) * t) for t in np.linspace(0, 1, 30)])
        for y, r in ((262, 35.2), (1226, 37)):                                # um anel duplo em cima e outro embaixo
            self.anel('ouro', self.toro(r + .6, y, 5.))
            self.anel('ouro', self.toro(r - .4, y + 9.4, 2.2))
        self.cornija('coluna', 48, 46, [(0, 1324), (0, 1260)])
        self.cornija('ouro', 48, 46, [(-30, 1247), (1.6, 1247), (3.4, 1248.6), (3.4, 1251), *curva_s((2.8, 1252), (.4, 1257)), (-1, 1257.4)])
        self.cornija('coluna', 48, 46, [(0, 1308), *curva_s((.4, 1310), (4, 1314)), (4.4, 1315), (4.4, 1326)])

    def cortina(self):
        """O pano desce da borda de cima em pregas largas e se recolhe num anel de ouro; um filete na beira, sem franja nem borla."""
        m = self.m
        nu, nv = 240, 100
        us, vs = np.linspace(0, 1, nu), np.linspace(0, 1, nv)
        presilha = np.array([14., 178.])
        dentro = lambda v: np.array([172 * (1 - v) ** 1.5 + (presilha[0] + 13) * (1 - (1 - v) ** 1.5) - 5 * sin(pi * v), -24 + (presilha[1] + 24) * v ** .92 + 8 * sin(pi * v)])
        fora = lambda v: np.array([-46 + (presilha[0] - 10 + 46) * v ** 2.6, -24 + (presilha[1] + 22) * v])
        dobras = 3.6
        def fundo(u, v):
            f = u * dobras + .14 * sin(u * 7.3) + .08 * sin(v * 3 + u * 4) + .12
            c = .5 - .5 * cos(tau * f)
            return 30 * c ** .85 * (1 - .5 * v ** 2.2) * (.5 + .5 * min(1, v * 4 + .35))
        g, beira = [], []
        for v in vs:
            a, b, linha = fora(v), dentro(v), []
            for u in us:
                q = u + .012 * sin(tau * u * dobras) * (1 - v)
                x, y = a + (b - a) * q
                y += 18 * sin(pi * v) * (1 - v) * sin(pi * u) * .8
                linha.append((x, -(70 + fundo(u, v)), U(y)))
            g.append(linha)
            beira.append(linha[-1])
        m['veludo'].folha(g)
        m['ouro'].tubo(np.array(beira) + (0, -2, 0), 1.7, 12)
        m['ouro'].tubo([(-46 + 78 * t, -(98 + 14 * sin(pi * min(1, t * 1.02))), U(181 + 4 * sin(pi * t))) for t in np.linspace(0, 1, 40)], 5.4, 20)

    def monta(self):
        self.coluna()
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
    """A luz vem do meio do quadro, igual dos dois lados."""
    ambiente([(-1, '#4a2a6a'), (-.1, '#8a6aa8'), (.15, '#8f7cc8'), (1, '#4a48a8')],
             [(-1, '#3a1c30'), (-.5, '#c88a4a'), (-.25, '#7a4038'), (-.06, '#c08a54'), (.06, '#ffe6c0'), (.2, '#e0b0b8'), (.5, '#8068c8'), (1, '#2c2878')], .42, .8)
    for x in (-1, 1):
        sol((.80 * x, -.42, .32), '#ffc8a0', 1.5, 10)                        # o clarão do parque pega a beira de dentro
        sol((.30 * x, -.72, .62), '#e9dcff', .7, 20)
        sol((.66 * x, -.62, .25), '#fff0dc', 1.6, 26, so_reflexo=True)
