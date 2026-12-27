"""O carrossel do Parque Real. As medidas são as do carrossel da prévia (eixo em x = 604 e y do quadro dele), para os cavalos do jogo andarem no mesmo lugar."""
from oficina import *

GRUPO = (.92, 604, 36, 193, 232)                                          # escala, origem e destino no quadro: os mesmos de GRUPOS['circus']['e']
BASE = 307                                                                # y da casa onde ele encosta no chão
X, FUNDO, _k = no_chao(GRUPO[3], GRUPO[4] + GRUPO[0] * (BASE - GRUPO[2]))
S = GRUPO[0] / _k
CHAO = U(472)
CASA = lambda x, y, z: (X + S * x, FUNDO + S * y, CHAO + S * z)
A = lambda y: BASE - y                                                    # altura a partir do y da casa
BRILHO = dict(aspero=.28, verniz=.7, quina=.4, fundo=.55, alcance=6)
TINTAS = dict(
    lona_v=dict(cor='#cc0e2e', fresta='#7a0a3a', **BRILHO), lona_c=dict(cor='#fff6e6', fresta='#c89a9a', **BRILHO),
    vermelho=dict(cor='#ba0a24', fresta='#6a0830', **BRILHO), creme=dict(cor='#fff5e4', fresta='#c89a9a', **BRILHO), azul=dict(cor='#1f56ea', fresta='#1a1470', **BRILHO),
    cupula=dict(cor='#2a62f2', fresta='#1a1470', **BRILHO),
    ouro=OURO,
    joia=dict(cor='#ffc93c', metal=.35, aspero=.25, verniz=.6, quina=.3, luz='#ffb020', forca=.12),
    perola=dict(cor='#fff8ee', aspero=.2, verniz=1.),
    espelho=dict(cor='#000000', vitral=('#fff2c0', '#ff9a3a', 1.15)),
    miolo=dict(cor='#8a1a4a', aspero=.4, verniz=.4, fresta='#3a0830', fundo=.5),
    forro=dict(cor='#ffd9a8', aspero=.6),
    lampada=dict(cor='#fff2c8', luz='#ffd486', forca=5., quina=0),
    veludo=dict(cor='#a80a22', aspero=.5, veludo=.4, verniz=.15, quina=.4, fresta='#5a0428', fundo=.6, alcance=7))
_t = [(0, 112), (.05, 104), (.16, 90), (.34, 66), (.55, 44), (.76, 27), (.92, 18.5), (1., 16.5)]


class Carrossel:
    def __init__(self):
        self.m, self.lampadas = Pecas(), []

    def lampada(self, x, y, z, r, leva):
        self.m['lampada'].bola((x, y, z), r, 16)
        self.lampadas.append((CASA(x, y - r, z), leva))

    def anel(self, nome, r, z, perfil, n=128):
        self.m[nome].gira([(r + a, b) for a, b in perfil], 0, 0, n, z)

    def lona(self, n=24):
        """Telhado de lona: gomos que cedem entre as costuras, com cordão de ouro em cada uma."""
        from scipy.interpolate import PchipInterpolator
        raio = PchipInterpolator(*zip(*_t))
        ts, us, z0, alto = np.linspace(0, 1, 40), np.linspace(0, 1, 11), A(94), 61
        for k in range(n):
            g = []
            for t in ts:
                linha = []
                for u in us:
                    cede = sin(pi * u) * sin(pi * min(1, t * 1.05 + .02)) ** .8
                    a, r = -pi / 2 + tau * (k + u - .5) / n, raio(t) * (1 - .012 * cede)
                    linha.append((r * cos(a), r * sin(a), z0 + alto * t - 2.6 * cede * (1 - t * .5)))
                g.append(linha)
            self.m['lona_c' if k % 2 else 'lona_v'].folha(g)
            a = -pi / 2 + tau * (k + .5) / n
            if sin(a) < .35:
                self.m['ouro'].tubo([((raio(t) + .5) * cos(a), (raio(t) + .5) * sin(a), z0 + alto * t + .5) for t in np.linspace(0, 1, 26)], np.linspace(1.15, .7, 26), 8)
                for j, t in enumerate((.17, .37, .58, .79)):
                    if sin(a) < -.08:
                        self.lampada((raio(t) + 1.8) * cos(a), (raio(t) + 1.8) * sin(a), z0 + alto * t + 1.4, 1.9 - .25 * j, (j + k) % 3)

    def topo(self):
        """Tambor, cúpula azul com gomos de ouro e a coroa: quatro pontas, três à vista de quem está na frente."""
        m, z = self.m, A(33)
        self.anel('ouro', 17, z, [(-2, -1.5), (1.6, -1.2), (2.6, 0), (1.6, 1.3), (-1, 1.8)])
        for k in range(12):
            a0 = tau * k / 12
            g = [[(r * (1 + .05 * sin(pi * u)) * cos(a0 + tau / 12 * u), r * (1 + .05 * sin(pi * u)) * sin(a0 + tau / 12 * u), z + h) for u in np.linspace(0, 1, 9)] for r, h in ((14.5, 1), (17.6, 4.4), (17.4, 8.4), (14, 12), (9.6, 14.6), (5.5, 16.4), (4.2, 17.4))]
            m['cupula' if k % 2 else 'creme'].folha(g)
            m['ouro'].tubo([(r * cos(a0) * 1.01, r * sin(a0) * 1.01, z + h) for r, h in ((14.5, 1), (17.6, 4.4), (17.4, 8.4), (14, 12), (9.6, 14.6), (5.5, 16.4))], .55, 6)
        z += 17
        m['ouro'].gira([(4, 0), (6.4, .3), (7.6, 1.2), (7.9, 2.4), (7.9, 5.2), (7.2, 6)], 0, 0, 48, z)
        m['veludo'].bola((0, 0, z + 6), 6.6, 28, .82)
        for k in range(4):
            a = -pi / 2 + tau * k / 4
            meia = tau / 8 * .92
            fora = lambda t, h: (( 7.9 + h * .28) * cos(a + t), (7.9 + h * .28) * sin(a + t), z + 4.6 + h)
            pts = [fora(meia * q, 7.4 * (1 - abs(q)) ** 1.35) for q in np.linspace(-1, 1, 15)] + [fora(meia * q, -.6) for q in np.linspace(1, -1, 15)]
            dentro = [(x * .86, y * .86, h) for x, y, h in pts]
            n = len(pts)
            m['ouro'].soma(pts + dentro, [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])
            m['ouro'].bola(fora(0, 8.8), 1.9, 18)
            m['joia'].bola(((8.4) * cos(a), 8.4 * sin(a), z + 3.4), 1.25, 14)
        m['ouro'].bola((0, 0, z + 12.6), 2.1, 18)

    def sanefa(self, n=24):
        """A saia do telhado: cornija, painéis com losango de ouro e recortes em meia-lua com franja."""
        m, r = self.m, 113.5
        self.anel('ouro', r, A(95), [(-9, 4.6), (-1, 4.4), (2.2, 3.4), (3.4, 1.8), (3., .2), (1.4, -.8), (-1, -1.2)])
        self.anel('creme', r, A(112), [(-1.2, -1), (-1.2, 17)])
        self.anel('forro', 0, A(97), [(28, 0), (r - 2, 0)])
        for k in range(n):
            a = -pi / 2 + tau * k / n
            if sin(a) > .35:
                continue
            P = cilindro(0, 0, r - 1.2, a, A(112))
            cor = ('azul', 'vermelho')[k % 2]
            m[cor].folha([[P(u, v, d) for u in np.linspace(-11.2, 11.2, 9)] for v, d in ((1.8, .1), (1.8, .7), (2.3, 1.1), (14.1, 1.1), (14.6, .7), (14.6, .1))])
            for v in (1.3, 15.1):
                m['ouro'].tubo([P(u, v, .7) for u in np.linspace(-11.8, 11.8, 9)], .55, 8)
            for u in (-11.8, 11.8):
                m['ouro'].tubo([P(u, 1.3, .7), P(u, 15.1, .7)], .55, 8)
            m['joia'].soma([P(0, 8.2, 2.9), P(-5.2, 8.2, 1.1), P(0, 2.9, 1.1), P(5.2, 8.2, 1.1), P(0, 13.5, 1.1)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)])
            Q = cilindro(0, 0, r - 1.2, a + pi / n, A(112))               # colunelo entre dois painéis
            bloco(m['ouro'], Q, -1.5, 1.5, -.5, 17, -.4, 1.8, 2)
            m['joia'].bola(Q(0, 8.2, 2.2), 1.3, 14)
            meia = pi * (r - 1.2) / n
            for lado in (a,):                                            # meia-lua com barra de ouro e pingente
                R = cilindro(0, 0, r - 1.6, lado, A(112))
                us = np.linspace(-1, 1, 15)
                fundo = [-9.4 * sqrt(max(0, 1 - q * q)) - .6 for q in us]
                m['creme' if cor == 'vermelho' else 'vermelho'].folha([[R(meia * q, f * t, .2 + .9 * sin(pi * t) * (1 - q * q)) for q, f in zip(us, fundo)] for t in np.linspace(0, 1, 7)])
                m['ouro'].tubo([R(meia * q, f, .5) for q, f in zip(us, fundo)], .85, 8)
                m['ouro'].gira([(.2, -14.6), (1.35, -13.2), (1.5, -12), (.6, -10.6), (.4, -9)], *R(0, 0, .6)[:2], 12, A(112))
        self.anel('ouro', r, A(112), [(-2, -1.6), (.9, -1.3), (1.6, -.2), (.9, .9), (-1, 1.2)])
        for k in range(48):
            a = -pi / 2 + tau * (k + .5) / 48
            if sin(a) < -.05:
                self.lampada((r + 3.9) * cos(a), (r + 3.9) * sin(a), A(93.2), 2., k % 3)
                self.lampada((r + 2.4) * cos(a), (r + 2.4) * sin(a), A(112.2), 1.75, (k + 1) % 3)

    def miolo(self):
        """Tambor de espelhos com luz quente, colunas de ouro e cornijas."""
        m = self.m
        q = [(28 * cos(-pi / 2 + tau * (k + .5) / 12), 28 * sin(-pi / 2 + tau * (k + .5) / 12)) for k in range(12)]
        m['miolo'].soma([(x, y, z) for z in (A(188), A(96)) for x, y in q], [(k, (k + 1) % 12, 12 + (k + 1) % 12, 12 + k) for k in range(12)])
        self.anel('ouro', 29, A(186), [(-2, 0), (3.2, .3), (3.8, 1.6), (2.6, 3.2), (.6, 4.2)], 96)
        self.anel('ouro', 29, A(124), [(0, -4), (2.2, -2.6), (4.2, -.8), (4.6, .8), (3.6, 2.2), (0, 3)], 96)
        for k in range(12):
            a = -pi / 2 + tau * k / 12
            if sin(a) > .3:
                continue
            c, s, ap = cos(a), sin(a), 28 * cos(pi / 12)
            P = lambda u, v, d, c=c, s=s: ((ap + d) * c - u * s, (ap + d) * s + u * c, v)
            Q = lambda u, v, d, P=P: P(u, A(181) + v, d)
            vidro(m['espelho'], Q, 4.5, 45, .5)
            varre(m['ouro'], Q, arco(4.5, 45), [(-.2, .3), (-.2, 1.3), (.5, 1.9), (1.3, 1.6), (1.6, .2)])
            b = a + pi / 12
            x, y = 28.6 * cos(b), 28.6 * sin(b)
            m['ouro'].gira([(2.2, 0), (2.2, 1.6), (1.35, 3), (1.25, 28), (1.35, 53), (2.3, 55), (2.3, 57)], x, y, 16, A(184))

    def estrado(self):
        """O piso dos cavalos e os andares do estrado, como um pódio de coroação."""
        m = self.m
        self.anel('forro', 0, A(184.4), [(20, 0), (100, 0)])
        self.anel('ouro', 102, A(188), [(-6, 4), (-.5, 4.2), (1.6, 3.4), (2.2, 1.8), (1.4, .3), (-.6, -.3)])
        self.anel('vermelho', 101, A(204), [(0, -1), (0, 17)])
        for k in range(30):
            a = -pi / 2 + tau * k / 30
            if sin(a) < .2:
                P = cilindro(0, 0, 101, a, A(196))
                m['joia'].soma([P(0, 0, 2.), P(-7, 0, .2), P(0, -4.9, .2), P(7, 0, .2), P(0, 4.9, .2)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 1)])
                m['ouro'].bola(cilindro(0, 0, 101, a + pi / 30, A(196))(0, 0, .4), 1.5, 14)
        self.anel('ouro', 104, A(206), [(-4, 3.2), (1, 3), (3.4, 2.2), (4.6, .4), (3.6, -1.4), (1, -2.4), (-4, -2.6)])
        self.anel('ouro', 0, A(207.4), [(100, 0), (117, 0)])
        # primeiro andar: losangos de esmalte no creme
        r = 118.8
        self.anel('ouro', r, A(209), [(-6, 1.6), (0, 1.5), (2.4, .4), (2.9, -1.4), (1.6, -3), (-.6, -3.6)])
        self.anel('creme', r, A(243), [(-.6, -1), (-.6, 32)])
        n, meio = 26, A(227.2)
        for k in range(n):
            a = -pi / 2 + tau * k / n
            if sin(a) < .15:
                P = cilindro(0, 0, r - .6, a, meio)
                fora = [(-8.6, 0), (0, -11.6), (8.6, 0), (0, 11.6)]
                m['ouro'].folha([[P(u * q, v * q, d) for u, v in fora] for q, d in ((1.2, .1), (1.2, 1.), (1.08, 1.6), (.98, 1.2))], volta=True)
                m['vermelho' if k % 2 else 'azul'].soma([P(0, 0, 3.4)] + [P(u * .55, v * .55, 3.) for u, v in fora] + [P(u, v, 1.) for u, v in fora], [(0, 1 + i, 1 + (i + 1) % 4) for i in range(4)] + [(1 + i, 5 + i, 5 + (i + 1) % 4, 1 + (i + 1) % 4) for i in range(4)])
                m['ouro'].bola(cilindro(0, 0, r - .6, a + pi / n, meio)(0, 0, .8), 2.3, 16)
        # segundo andar: festões de cordão de ouro no veludo
        r = 140.6
        self.anel('ouro', 0, A(241.4), [(117, 0), (r, 0)])
        self.anel('ouro', r, A(243), [(-6, 1.8), (0, 1.7), (2.8, .5), (3.4, -1.6), (2, -3.6), (-.6, -4.4)])
        self.anel('veludo', r, A(286), [(-.8, -1), (-.8, 41)])
        n = 24
        for k in range(n):
            a = -pi / 2 + tau * k / n
            if sin(a) < .15:
                P, w = cilindro(0, 0, r - .8, a, 0), pi * (r - .8) / n
                t = np.linspace(0, pi, 15)
                for volta in (0, pi):                                      # dois fios torcidos
                    m['ouro'].tubo([P(-w * cos(q) , A(252) - 17 * sin(q) + .9 * cos(q * 9 + volta), 2.1 + .9 * sin(q * 9 + volta)) for q in np.linspace(0, pi, 60)], 1.1, 7)
                Q = cilindro(0, 0, r - .8, a + pi / n, A(252))
                m['joia'].bola(Q(0, 0, 2.6), 3.2, 20)
                x, y, _ = Q(0, 0, 2.4)
                m['ouro'].gira([(.4, -13), (2.6, -12.6), (2.2, -6.4), (1.2, -5), (1.6, -3.8), (.8, -2.6)], x, y, 14, A(252))
                self.lampada(*P(0, A(277.5), 1.6), 2., k % 3)
        # o rodapé, com a faixa azul de lâmpadas
        r = 150
        self.anel('ouro', 0, A(284.5), [(138, 0), (r, 0)])
        self.anel('ouro', r, A(290), [(-6, 5.6), (0, 5.4), (4.6, 3.8), (6.4, 1), (5.6, -2), (3.4, -3.6), (2, -4)])
        self.anel('azul', r, A(303), [(3, -1), (3, 10)])
        self.anel('ouro', r, A(305), [(2, 3.4), (5, 3.2), (8.4, 2), (9.4, .2), (8.6, -2.2), (0, -2.4)])
        for k in range(44):
            a = -pi / 2 + tau * (k + .5) / 44
            if sin(a) < .1:
                self.lampada((r + 4.6) * cos(a), (r + 4.6) * sin(a), A(297.6), 1.9, k % 3)

    def monta(self):
        self.lona()
        self.topo()
        self.sanefa()
        self.miolo()
        self.estrado()


def ergue():
    c = Carrossel()
    c.monta()
    c.obras = {}
    for nome, malha in c.m.items():
        ob = malha.poe('car_' + nome, tinta('car_' + nome, **TINTAS[nome]))
        ob.location, ob.scale = CASA(0, 0, 0), (S, S, S)
        c.obras[nome] = ob
    for a in (-.9, 0., .9):                                               # a luz quente de baixo da lona
        x, y = 62 * sin(a), -62 * cos(a)
        luz = bpy.data.lights.new('teto', 'POINT')
        luz.color, luz.energy, luz.shadow_soft_size = lin('#ffcf8a'), 6e4, 9
        ob = bpy.data.objects.new('teto', luz)
        ob.location = CASA(x, y, A(120))
        bpy.context.collection.objects.link(ob)
    return c
