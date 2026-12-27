"""O carrossel do Parque Real: lona de gomos largos, saia recortada, miolo aceso e um estrado baixo de três degraus lisos. Quem enfeita são os cavalos."""
from oficina import *
from paleta import *

EIXO, PE, ESCALA = 193, 481.3, .92                                         # x do eixo, y do quadro onde ele encosta no chão e pontos do quadro por medida da casa
X, FUNDO, _k = no_chao(EIXO, PE)
S = ESCALA / _k
CHAO = U(472)
CASA = lambda x, y, z: (X + S * x, FUNDO + S * y, CHAO + S * z)
PISO, SAIA, BEIRA, TOPO = 34, 126, 144, 212                               # alturas: o piso dos cavalos, a barra da saia, a beira da lona e o alto dela
R_LONA, R_PISO, R_MIOLO = 131, 120, 27
BRILHO = dict(aspero=.4, verniz=.35, quina=.6, fundo=.55, alcance=8)
TINTAS = dict(
    lona=dict(cor=CREME, fresta='#c08a94', **BRILHO), gomo=dict(cor=ROSA, fresta='#6a2048', **BRILHO),
    creme=dict(cor=CREME, fresta='#b08aa8', **BRILHO), vinho=dict(cor=VINHO, fresta='#38082a', **BRILHO),
    tambor=dict(cor='#54122e', fresta='#2a0826', **BRILHO),
    ouro=dict(OURO, cor=OURO_COR, aspero=.3),
    espelho=dict(cor='#000000', vitral=('#ffd9a0', '#c46a30', .8)),
    forro=dict(cor='#e8d0c4', aspero=.6),
    lampada=dict(cor='#fff2c8', luz='#ffcf80', forca=6., quina=0))
_t = [(0, R_LONA), (.05, 122), (.16, 104), (.34, 76), (.55, 50), (.76, 30), (.92, 19.5), (1., 17)]
GOMOS = 16


class Carrossel:
    def __init__(self):
        self.m, self.lampadas = Pecas(), []

    def lampada(self, x, y, z, r, leva=0):
        self.m['lampada'].bola((x, y, z), r, 16)
        self.lampadas.append((CASA(x, y - r, z), leva))

    def anel(self, nome, r, z, perfil, n=128):
        self.m[nome].gira([(r + a, b) for a, b in perfil], 0, 0, n, z)

    def lona(self, n=GOMOS):
        """Gomos largos que cedem entre as costuras, sem cordão nem lâmpada."""
        from scipy.interpolate import PchipInterpolator
        raio = PchipInterpolator(*zip(*_t))
        ts, us, alto = np.linspace(0, 1, 44), np.linspace(0, 1, 13), TOPO - BEIRA
        for k in range(n):
            g = []
            for t in ts:
                linha = []
                for u in us:
                    cede = sin(pi * u) * sin(pi * min(1, t * 1.05 + .02)) ** .8
                    a, r = -pi / 2 + tau * (k + u - .5) / n, raio(t) * (1 - .014 * cede)
                    linha.append((r * cos(a), r * sin(a), BEIRA + alto * t - 3.4 * cede * (1 - t * .5)))
                g.append(linha)
            self.m['lona' if k % 2 else 'gomo'].folha(g)

    def topo(self):
        """Um arremate só: anel, cúpula lisa e a bola de ouro."""
        m, z = self.m, TOPO
        self.anel('ouro', 17, z, [(-2, -1.6), (1.6, -1.4), (2.8, 0), (1.6, 1.4), (-1, 1.9)])
        m['creme'].gira([(15, 1), (17.4, 4.6), (17., 9), (13.6, 13), (8.4, 16.2), (4, 18.4), (2.6, 20)], 0, 0, 64, z)
        m['ouro'].gira([(2.4, 19), (3.6, 20.4), (2.2, 22)], 0, 0, 32, z)
        m['ouro'].bola((0, 0, z + 26), 4.6, 32)
        m['ouro'].gira([(1.8, 29.6), (.9, 32), (.2, 43)], 0, 0, 16, z)

    def saia(self, n=GOMOS):
        """A barra da lona: uma faixa lisa entre dois filetes, com recortes em meia-lua que seguem os gomos."""
        m, r = self.m, R_LONA - 3
        self.anel('ouro', r, BEIRA, [(-10, 3.4), (1, 3.2), (3.4, 2.2), (4.2, .6), (3.4, -.9), (1., -1.8), (-1, -2)])
        self.anel('creme', r, SAIA, [(-1, -1), (0, -1), (0, 17), (-1, 17)])
        self.anel('forro', 0, BEIRA - 4, [(R_MIOLO, 0), (r - 2, 0)])
        meia = pi * r / n
        for k in range(n):
            a = -pi / 2 + tau * k / n
            if sin(a) > .4:
                continue
            P = cilindro(0, 0, r, a, SAIA)
            us = np.linspace(-1, 1, 21)
            fundo = [-15 * sqrt(max(0, 1 - q * q)) - 1 for q in us]
            m['lona' if k % 2 else 'gomo'].folha([[P(meia * q, f * t, .3 + 1.2 * sin(pi * t) * (1 - q * q)) for q, f in zip(us, fundo)] for t in np.linspace(0, 1, 9)])
            m['ouro'].tubo([P(meia * q, f, .6) for q, f in zip(us, fundo)], .95, 8)
        self.anel('ouro', r, SAIA, [(-2, -1.8), (1., -1.5), (1.8, -.2), (1., 1.1), (-1, 1.4)])
        for k in range(2 * n):
            a = -pi / 2 + tau * (k + .5) / (2 * n)
            if sin(a) < -.05:
                self.lampada((r + 1.) * cos(a), (r + 1.) * sin(a), SAIA + 8.4, 2.3, k % 2)

    def miolo(self):
        """O tambor do meio, vinho escuro, para o cavalo branco se destacar, com um espelho morno em cada face."""
        m, n = self.m, 8
        ap = R_MIOLO * cos(pi / n)
        q = [(R_MIOLO * cos(-pi / 2 + tau * (k + .5) / n), R_MIOLO * sin(-pi / 2 + tau * (k + .5) / n)) for k in range(n)]
        m['tambor'].soma([(x, y, z) for z in (PISO, BEIRA) for x, y in q], [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)])
        self.anel('ouro', R_MIOLO + 1, PISO, [(-2, 0), (3., .4), (3.4, 2), (2., 4), (.4, 5)], 96)
        self.anel('ouro', R_MIOLO, SAIA - 12, [(0, -3), (2.2, -2), (3.4, 0), (2.2, 2), (0, 3)], 96)
        for k in range(n):
            a = -pi / 2 + tau * k / n
            if sin(a) > .3:
                continue
            c, s = cos(a), sin(a)
            Q = lambda u, v, d, c=c, s=s: ((ap + d) * c - u * s, (ap + d) * s + u * c, PISO + 9 + v)
            vidro(m['espelho'], Q, 5.6, 54, .5)
            varre(m['ouro'], Q, arco(5.6, 54), [(-.2, .3), (-.2, 1.3), (.5, 1.9), (1.5, 1.6), (1.9, .2)])

    def estrado(self):
        """Três degraus baixos e lisos, cada um com um filete."""
        m = self.m
        self.anel('forro', 0, PISO, [(20, 0), (R_PISO - 1, 0)])
        for r, z0, z1, cor in ((R_PISO, 21, PISO, 'vinho'), (133, 9.5, 21, 'creme'), (146, -3, 9.5, 'creme')):
            self.anel(cor, r, 0, [(-1, z0 - 1), (0, z0 - 1), (0, z1 - 2)])
            self.anel('ouro', r, z1, [(-14 if r > R_PISO else -3, .2), (.4, .2), (1.9, -.5), (2.3, -1.7), (1.5, -2.9), (-1, -3.2)])
            self.anel(cor, 0, z1, [(R_PISO - 20, .3), (r - 2.6, .3)])

    def monta(self):
        for parte in ('lona', 'topo', 'saia', 'miolo', 'estrado'):
            getattr(self, parte)()


def ergue():
    c = Carrossel()
    c.monta()
    for nome, malha in c.m.items():
        ob = malha.poe('car_' + nome, tinta('car_' + nome, **TINTAS[nome]))
        ob.location, ob.scale = CASA(0, 0, 0), (S, S, S)
    for a in (-.9, 0., .9):                                               # a luz quente debaixo da lona
        luz = bpy.data.lights.new('teto', 'POINT')
        luz.color, luz.energy, luz.shadow_soft_size = lin('#fff4ea'), 1.7e5, 10
        ob = bpy.data.objects.new('teto', luz)
        ob.location = CASA(66 * sin(a), -66 * cos(a), SAIA - 14)
        bpy.context.collection.objects.link(ob)
    # um refletor de frente para a lona, que olha para cima e ficava no escuro
    foco((X - 60, FUNDO - 420, U(120)), CASA(0, -40, SAIA + 30), '#ffe6cc', 8.5e6, 40, 60, 1.)
    return c
