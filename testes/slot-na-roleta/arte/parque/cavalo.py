"""O cavalo do carrossel, em galope: porcelana branca, crina dourada, arreio vermelho com ouro, manta azul e penacho.

Cada um dos 48 rumos é fotografado no lugar dele na volta, dentro do carrossel de verdade: a sombra da lona, a luz quente do teto e a distância já saem certas.

ORIGEM=.../art-source/scenes python cavalo.py pasta densidade amostras [rumos]
"""
import os
import sys

from oficina import *

sys.path.append(os.environ.get('ORIGEM', str(Path(__file__).resolve().parents[4] / 'work/slot-na-roleta/jogo/art-source/scenes')))
from clay import Clay                                                      # a argila que funde as formas é a da receita da prévia

RUMOS, RAIO, TAMANHO, PE = 48, 78, 1.8, 126.6                               # rumos numa volta, raio da volta, medida do cavalo e altura do zero dele, nas medidas do carrossel
QUADRO = (68, 84)                                                          # largura e altura de cada foto, em pontos do quadro
VERNIZ = dict(quina=0, verniz=.9, aspero=.2)
TINTAS = dict(
    corpo=dict(cor='#ffffff', fresta='#c8a0d0', fundo=.45, alcance=3, **VERNIZ),
    crina=dict(cor='#ffb52e', fresta='#b0480c', fundo=.65, alcance=1.6, **VERNIZ),
    vermelho=dict(cor='#e01030', fresta='#5a0428', fundo=.6, alcance=1.6, **VERNIZ),
    azul=dict(cor='#1c50ec', fresta='#120c58', fundo=.6, alcance=1.6, **VERNIZ),
    ouro=dict(OURO, quina=0, alcance=1.5),
    preto=dict(cor='#1c1030', aspero=.12, verniz=1., quina=0),
    rosa=dict(cor='#e88aa0', aspero=.4, quina=0))


def argila(passo, faz):
    c = Clay()
    faz(c)
    v, f, _ = c.mesh(passo)
    return v, f


def molde(passo=.13):
    """As malhas do cavalo, por tinta, olhando para a direita, com o mastro em (0, 0)."""
    B = '#ffffff'
    pernas = [((5.4, 1.75, 9.4), (10.4, 1.9, 9.4), (10.9, 1.95, 4.9)), ((5., -1.75, 9.), (9.2, -1.9, 6.4), (6.5, -1.95, 3.2)),
              ((-6., 1.85, 9.4), (-9.6, 2., 6.1), (-13.6, 2., 3.3)), ((-5.4, -1.85, 9.2), (-6.6, -2., 4.9), (-11., -2., 2.3))]

    def corpo(c):
        c.tube([(-5.6, 0, 11.), (-1.8, 0, 9.9), (2.4, 0, 10.1), (5.4, 0, 11.3)], [3.5, 3.15, 3.25, 3.35], B, 1.6)
        c.ball((-6., 0, 11.2), (3.3, 3.25, 3.55), B, 1.6)
        c.ball((6.1, 0, 11.4), (2.5, 2.9, 3.1), B, 1.3)
        c.tube([(5.6, 0, 12.6), (8., 0, 15.7), (9.2, 0, 19.2)], [3.1, 2.35, 1.75], B, 1.2)                     # pescoço arqueado
        c.tube([(9., 0, 19.8), (11.7, 0, 18.7), (14.4, 0, 16.1)], [2.05, 1.6, 1.12], B, .7)                     # cabeça baixa
        c.ball((10.3, 0, 18.1), (1.9, 1.55, 1.75), B, .7)                                                       # bochecha
        c.ball((14.5, 0, 15.8), (1.15, 1.15, 1.), B, .5)
        for s in (-1, 1):
            c.cone((8.7, s * 1., 21.), (8.7, s * 1.35, 23.9), .72, .16, B, .25)
        for h, k, e in pernas:
            c.cone(h, k, 2.15, 1.2, B, .8)
            c.cone(k, e, 1.18, .74, B, .45)
            c.ball(k, 1.24, B, .3)
            c.ball(e, .95, B, .25)

    def crina(c):
        for k in range(8):                                                                                       # mechas que caem para os dois lados e voam para trás
            t = k / 7
            x, z = 9.4 - 5.4 * t ** 1.25, 21.9 - 8.6 * t
            lado = (-1) ** k
            c.tube([(x, .2 * lado, z), (x - 2., .9 * lado, z - .1), (x - 3.6, 1.35 * lado, z - 1.5), (x - 5., 1.1 * lado, z - 1.6)], [1.05, 1.15, .8, .12], B, .32, n=6)
        c.tube([(9.4, 0, 21.8), (11.2, 0, 22.1), (12.4, 0, 20.9), (12.6, 0, 19.8)], [.9, .95, .6, .1], B, .3, n=6)     # topete
        for d, s in ((0, 0), (.9, .7), (-.9, -.7)):                                                              # cauda em três mechas
            c.tube([(-8.8, 0, 13.2), (-11.6, s * .5, 14.6 + d * .3), (-14., s, 11.4 + d), (-15.6, s * 1.2, 7.4 + d), (-18.2, s * 1.4, 6.6 + d * 1.6)], [1.05, 1.5, 1.45, 1.05, .1], B, .45, n=7)

    def sela(c):
        c.tube([(-3.4, 0, 14.4), (-1.6, 0, 13.3), (.8, 0, 13.1), (2.9, 0, 14.5)], [1.25, 1.9, 1.75, .8], B, .5)
        c.ball((-3.5, 0, 14.5), (.8, 2., 1.1), B, .5)

    def penacho(c):
        for d, z in ((0, 0), (-1.2, -.9), (1.1, -1.)):
            c.tube([(9.6 + d * .2, 0, 22.4), (9.6 + d * .8, 0, 25. + z * .4), (8.3 + d * 1.6, 0, 27.8 + z)], [.5, 1.05, .12], B, .18, n=7)

    def olhos(c):
        for s in (-1, 1):
            c.ball((11.3, s * 1.42, 19.35), (.52, .3, .58), B)

    def narinas(c):
        for s in (-1, 1):
            c.ball((15.1, s * .72, 16.), .26, B)

    def ouro(c):
        for h, k, e in pernas:                                                                                   # cascos e argolas
            d = np.subtract(e, k) / np.linalg.norm(np.subtract(e, k))
            c.cone(tuple(np.add(e, d * .35)), tuple(np.add(e, d * 1.9)), .82, 1.3, B, .1)
            c.cone(tuple(np.add(e, d * -1.4)), tuple(np.add(e, d * -.9)), 1.08, 1.08, B, .1)
        c.ball((9.5, 0, 22.2), .8, B)
        c.ball((3.1, 0, 15.2), .75, B)                                                                            # pomo da sela

    pecas = {}
    for tinta_, faz, p in (('corpo', corpo, passo), ('crina', crina, passo), ('vermelho', sela, passo), ('azul', penacho, passo), ('preto', olhos, passo * .7), ('rosa', narinas, passo * .7), ('ouro', ouro, passo)):
        pecas.setdefault(tinta_, []).append(argila(p, faz))
    return pecas, pernas


def tronco(x):
    """Meio e raio do tronco em x, para vestir a manta."""
    return np.interp(x, [-5.6, -1.8, 2.4, 5.4], [11., 9.9, 10.1, 11.3]), np.interp(x, [-5.6, -1.8, 2.4, 5.4], [3.5, 3.2, 3.3, 3.4])


def arreio(m):
    """Manta com barra de ouro e medalhão, peitoral, cabeçada, rédeas e o mastro torcido."""
    abre = lambda x, k: 2.28 + .16 * cos((x + .4) * 2.6)                      # a barra da manta é recortada em ondas
    pele = lambda x, a, f: (lambda c: (x, (c[1] + f) * sin(a), c[0] + (c[1] + f) * cos(a)))(tronco(x))
    xs, q = np.linspace(-4.3, 3.5, 40), np.linspace(-1, 1, 49)
    m['azul'].folha([[pele(x, abre(x, 0) * k, .42) for k in q] for x in xs])
    for s in (-1, 1):
        m['ouro'].tubo([pele(x, s * abre(x, 0), .5) for x in xs], .34, 8)
        m['ouro'].tubo([pele(x, s * (abre(x, 0) - .34), .5) for x in xs], .14, 6)
        for k in range(7):                                                    # pingentes
            x = -4. + 1.2 * k
            m['ouro'].bola(pele(x, s * (abre(x, 0) + .16), .5), .36, 10)
        P = lambda r, a, f: pele(-.35 + r * cos(a), s * (1.42 + r * sin(a) / 3.6), f)
        m['ouro'].folha([[P(r, a, f) for a in np.linspace(0, tau, 33)[:-1]] for r, f in ((1.75, .4), (1.7, .72), (1.45, .85), (1.25, .7))], volta=True)
        m['vermelho'].folha([[P(r, a, f) for a in np.linspace(0, tau, 33)[:-1]] for r, f in ((1.28, .6), (1.1, .95), (.6, 1.2), (.02, 1.28))], volta=True)
    for x in (-4.3, 3.5):
        m['ouro'].tubo([pele(x, abre(x, 0) * k, .5) for k in np.linspace(-1, 1, 41)], .32, 8)
    volta = [(3.2 + 5.85 * max(0, cos(a)) ** .75, 3.85 * sin(a), 11.8 - 1.5 * cos(a)) for a in np.linspace(-pi / 2, pi / 2, 41)]      # peitoral
    m['vermelho'].tubo(volta, .55, 10)
    for k in range(4, 41, 4):
        x, y, z = volta[k]
        m['ouro'].bola((x + .42 * cos(pi * (k / 40 - .5)), y + .42 * sin(pi * (k / 40 - .5)), z), .52, 12)
    def anel(c, d, r, tinta_, fio, corte=1.):
        d = np.array(d, float) / np.linalg.norm(d)
        u = np.cross(d, (0, 1, 0))
        m[tinta_].tubo([np.array(c) + r * (np.cos(a) * np.array((0, 1, 0)) + np.sin(a) * u * corte) for a in np.linspace(0, tau, 37)], fio, 8, fecha=False)
    anel((13.3, 0, 17.05), (2.7, 0, -2.6), 1.34, 'vermelho', .27)              # focinheira
    anel((10.2, 0, 19.35), (2.7, 0, -1.2), 1.92, 'vermelho', .27, 1.05)         # testeira
    for s in (-1, 1):
        m['vermelho'].tubo([(10.2, s * 1.86, 19.2), (11.8, s * 1.62, 18.2), (13.3, s * 1.32, 17.05)], .22, 8)
        m['ouro'].bola((10.2, s * 1.98, 19.2), .5, 12)
        m['ouro'].bola((13.3, s * 1.4, 17.05), .42, 12)
        m['ouro'].tubo([(13.3, s * 1.4, 16.9), (9.4, s * 2.6, 14.4), (5.6, s * 2., 14.2), (3.1, s * .5, 15.)], .17, 6)      # rédea
    m['ouro'].gira([(.62, -44), (.62, 60)], 0, 0, 16)
    for fase in (0, pi):
        z = np.arange(-44, 60, .28)
        m['ouro'].tubo([(.55 * cos(b * 1.25 + fase), .55 * sin(b * 1.25 + fase), b) for b in z], .42, 7)


def ergue(casa):
    """Põe o cavalo na cena, preso a um eixo vazio: casa(x, y, z) leva as medidas do carrossel para a cena. Devolve a função que o leva para o rumo k."""
    m = Pecas()
    pecas, _ = molde()
    for nome, partes in pecas.items():
        for v, f in partes:
            m[nome].soma(v, [tuple(int(i) for i in t) for t in f])
    arreio(m)
    eixo = bpy.data.objects.new('cavalo', None)
    bpy.context.collection.objects.link(eixo)
    obras = []
    for nome, malha in m.items():
        ob = malha.poe('cav_' + nome, tinta('cav_' + nome, **TINTAS[nome]), 180.)
        ob.parent = eixo
        obras.append(ob)
    s = TAMANHO * (casa(1, 0, 0)[0] - casa(0, 0, 0)[0])
    eixo.scale = (s, s, s)

    def rumo(k):
        a = -tau * k / RUMOS
        eixo.location, eixo.rotation_euler = casa(RAIO * sin(a), -RAIO * cos(a), PE), (0, 0, a)
        bpy.context.view_layer.update()
        return projeta(*casa(RAIO * sin(a), -RAIO * cos(a), PE + 13 * TAMANHO))
    return rumo, obras


def fotografa(pasta, q, amostras, rumos=range(RUMOS)):
    import carrossel
    import luz
    import praca
    limpa()
    praca.ergue()
    carrossel.ergue()
    outros = [o for o in bpy.data.objects if o.type == 'MESH']
    luz.fim_de_tarde()
    rumo, _ = ergue(carrossel.CASA)
    for o in outros:                                                       # só o cavalo sai na foto; o resto continua fazendo sombra e reflexo nele
        o.visible_camera = False
    for luz_ in bpy.data.lights:                                           # a lâmpada do teto fica perto demais do cavalo: mais branca e mais fraca para ele
        if luz_.type == 'POINT':
            luz_.energy, luz_.color = luz_.energy * .3, lin('#ffe9cc')
    bpy.context.scene.render.use_persistent_data = True
    w, h = QUADRO
    for k in rumos:
        x, y = rumo(k)
        foto(f'{pasta}/cavalo-{k:02d}', (x - w / 2, y - h / 2, x + w / 2, y + h / 2), q, amostras)


if __name__ == '__main__':
    fotografa(sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), [int(v) for v in sys.argv[4:]] or range(RUMOS))
