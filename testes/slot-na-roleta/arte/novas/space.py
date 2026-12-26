import numpy as np

AR = ('#7d6bff', '#ffb0e8', .6)                                          # em cima o azul do espaço, embaixo o rosa da nebulosa
SOL = [((-430, -430, 330), '#fff0d0', 2.7), ((420, -300, 60), '#ff9ae0', .8)]      # o Sol, da esquerda, e o brilho rosa da nebulosa, da direita
liso = lambda pontos, n=8: catmull(pontos, n)
disco = lambda r, n=40, cx=0, cz=0: [(cx + r * cos(tau * i / n), cz + r * sin(tau * i / n)) for i in range(n)]


def catmull(p, n):
    """Curva lisa que passa por todos os pontos."""
    q = [p[0], *p, p[-1]]
    s = [tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(*q[i:i + 4])) for i in range(len(p) - 1) for t in [k / n for k in range(n)]]
    return s + [p[-1]]


def retrato(path, m, tintas, janela, pontos, amostras=40):
    """Peça solta, de frente e sem perspectiva. janela: x0, x1, z0, z1; pontos: quantos por medida."""
    for nome, tinta in tintas.items():
        m[nome].make(nome, material(nome, **tinta))
    ambient(*AR)
    for at, color, power in SOL:
        light('SUN', at, (0, 0, 0), color, power, .06)
    x0, x1, z0, z1 = janela
    c = ((x0 + x1) / 2, (z0 + z1) / 2)
    shoot(path, (round((x1 - x0) * pontos), round((z1 - z0) * pontos)), (c[0], -200, c[1]), (c[0], 0, c[1]), ortho=x1 - x0, samples=amostras)


# O foguete do King Rico, de frente: corpo branco bojudo, nariz e aletas vermelhos, janela redonda de vidro azul e a coroa. Fica em pé nas próprias aletas; 10 de altura.
FOGUETE = (-3.7, 3.7, -.1, 10.3)


def foguete(path):
    reset()
    m = {n: Mesh() for n in ('branco', 'vermelho', 'ouro', 'vidro', 'escuro', 'brilho')}
    corpo = liso([(1.02, 1.5), (1.2, 2.0), (1.42, 2.8), (1.58, 3.7), (1.66, 4.7), (1.62, 5.6), (1.5, 6.5), (1.32, 7.25)])
    raio = lambda z: float(np.interp(z, [h for _, h in corpo], [r for r, _ in corpo]))
    m['branco'].lathe([(.02, 1.5)] + corpo + [(1.28, 7.36), (.02, 7.4)], 0, 0, 72, smooth=True)
    m['vermelho'].lathe(liso([(1.27, 7.4), (1.13, 7.9), (.95, 8.4), (.73, 8.9), (.47, 9.35), (.2, 9.68), (.02, 9.78)]), 0, 0, 72, smooth=True)
    m['ouro'].lathe([(1.2, 7.22), (1.42, 7.27), (1.42, 7.5), (1.2, 7.55)], 0, 0, 72)
    m['ouro'].ball((0, 0, 9.86), .2, 24)
    m['vermelho'].lathe([(raio(2.12) + .01, 2.12), (raio(2.2) + .05, 2.2), (raio(2.7) + .05, 2.7), (raio(2.78) + .01, 2.78)], 0, 0, 72, smooth=True)
    m['ouro'].lathe([(.9, 1.38), (1.12, 1.4), (1.14, 1.62), (.9, 1.66)], 0, 0, 72)
    m['escuro'].lathe([(.86, .72), (.8, .95), (.62, 1.25), (.55, 1.42), (.02, 1.42)], 0, 0, 60, smooth=True)      # a boca do motor
    m['ouro'].lathe([(.83, .66), (.95, .68), (.95, .82), (.83, .84)], 0, 0, 60)
    for s in (-1, 1):                                                    # as duas aletas abertas para os lados, com a beira dourada
        fora = liso([(1.38, 4.35), (2.1, 3.7), (2.75, 2.85), (3.2, 1.8), (3.42, .7), (3.42, 0)]) + liso([(2.78, 0), (2.62, .7), (2.25, 1.35), (1.7, 1.85), (.95, 2.1)])
        m['vermelho'].prism([(s * x, z) for x, z in fora][::-s], -.2, .2)
        m['ouro'].prism([(s * x, z) for x, z in ((3.52, .42), (3.52, -.02), (2.72, -.02), (2.7, .42))][::s], -.27, .27)
    m['vermelho'].prism([(-.19, 3.38), (0, 3.82), (.19, 3.38), (.24, .5), (.24, 0), (-.24, 0), (-.24, .5)][::-1], -2.9, -1.2)      # a da frente, vista de topo
    m['ouro'].box(-.31, .31, -2.96, -1.2, -.02, .42)
    y, j = -raio(5.88) - .02, 5.88                                       # a janela fica alta para a coroa caber inteira entre ela e a aleta
    m['ouro'].prism(disco(.86, 48, 0, j), y - .16, 0)
    m['escuro'].prism(disco(.68, 48, 0, j), y - .2, y)
    m['vidro'].prism(disco(.62, 48, 0, j), y - .24, y)
    m['brilho'].prism([(-.4 + .34 * cos(a) * .55, j + .23 + .34 * sin(a)) for a in [tau * i / 24 for i in range(24)]], y - .27, y)
    m['brilho'].prism(disco(.08, 20, .26, j - .25), y - .27, y)
    m['ouro'].prism([(x * .9, 3.97 + z * .9) for x, z in ((-.5, 0), (.5, 0), (.62, .68), (.29, .36), (0, .8), (-.29, .36), (-.62, .68))], -raio(4.2) - .16, -1)      # a coroa, no modelo da moeda: três pontas, de frente
    for x, z in ((-.62, .73), (0, .86), (.62, .73)):
        m['ouro'].ball((x * .9, -raio(4.2) - .08, 3.97 + z * .9), .105, 16)
    retrato(path, m, dict(branco=dict(color='#fbf8ff', rough=.3), vermelho=dict(color='#ff2743', rough=.32), ouro=dict(color='#ffc02e', rough=.32, metal=.25, glow='#ff9a1a', power=.18),
                          vidro=dict(color='#1f9bff', rough=.12, glow='#1f8bff', power=.35), escuro=dict(color='#3b2f78', rough=.4), brilho=dict(color='#ffffff', rough=.4, glow='#ffffff', power=.8)), FOGUETE, 64)


# A Estação Espacial Internacional ao longe, de frente: a viga de ponta a ponta, os oito painéis solares cor de cobre, os radiadores brancos e os módulos no meio. Em metros.
ESTACAO = (-58, 58, -39, 39)


def estacao(path):
    reset()
    m = {n: Mesh() for n in ('viga', 'escuro', 'cobre', 'risco', 'branco', 'modulo', 'ouro', 'luz')}
    m['viga'].box(-53, 53, -1.2, 1.2, -1.7, 1.7)
    for k in range(-8, 9):
        m['escuro'].box(k * 6 - .45, k * 6 + .45, -1.5, 0, -1.2, 1.2)
    for meio in (-47.5, -31.5, 31.5, 47.5):
        for s in (-1, 1):
            z0, z1 = 3.6, 37
            m['viga'].box(meio - .55, meio + .55, -.6, .6, min(s * 1.5, s * z1), max(s * 1.5, s * z1))
            m['viga'].box(meio - 6.3, meio + 6.3, -.8, .8, min(s * 2.6, s * z0), max(s * 2.6, s * z0))
            for lado in (-1, 1):
                x0, x1 = sorted((meio + lado * 1., meio + lado * 6.3))
                m['cobre'].box(x0, x1, -.3, .3, min(s * z0, s * z1), max(s * z0, s * z1))
                for k in range(1, 6):
                    z = s * (z0 + (z1 - z0) * k / 6)
                    m['risco'].box(x0, x1, -.5, .3, z - .32, z + .32)
    for s in (-1, 1):                                                    # os radiadores
        for k in range(3):
            x = s * (12.5 + 4.1 * k)
            m['branco'].box(x - 1.75, x + 1.75, -.9, -.4, -23, -2.6)
        m['viga'].box(min(s * 10.4, s * 23), max(s * 10.4, s * 23), -1.1, -.4, -3.4, -2.2)
    m['modulo'].beam((-14, -5, -5.4), (12.5, -5, -5.4), 3.1, 3.1, 32)
    for x in (-14, -5.2, 5, 12.5):
        m['viga'].beam((x - .5, -5, -5.4), (x + .5, -5, -5.4), 3.35, 3.35, 32)
    m['modulo'].beam((-9.4, -5, -2.6), (-9.4, -5, 3.6), 2.1, 2.1, 28)
    m['ouro'].beam((-9.4, -5, 3.4), (-9.4, -5, 4.2), 2.25, 2.25, 28)
    m['modulo'].prism(disco(4.1, 40, 0, -5.4), -14, -5)
    m['ouro'].prism(disco(3.4, 40, 0, -5.4), -14.6, -13)
    m['escuro'].prism(disco(2.6, 40, 0, -5.4), -15, -13)
    m['luz'].prism(disco(1.7, 32, 0, -5.4), -15.4, -13)
    m['modulo'].beam((0, -5, -8), (0, -5, -14.4), 2.5, 2.5, 28)
    m['modulo'].beam((0, -5, -14.4), (0, -5, -17), 2.5, 1.2, 28)
    retrato(path, m, dict(viga=dict(color='#cdd3f5', rough=.4), escuro=dict(color='#4a4390', rough=.5), cobre=dict(color='#ff9422', rough=.35, glow='#ff7a10', power=.22), risco=dict(color='#b04a10', rough=.5),
                          branco=dict(color='#ffffff', rough=.4), modulo=dict(color='#f3f4ff', rough=.35), ouro=dict(color='#ffc02e', rough=.35), luz=dict(color='#49d8ff', rough=.2, glow='#35c8ff', power=.9)), ESTACAO, 5)


# As colunas da última parada são de ouro liso, com um tubo de luz azul embutido na frente e anéis brancos de estação espacial; no pé, um módulo com a escotilha acesa.
EIXO = 15


def frame(path):
    reset()
    f = Frame('ouro', 'gold', 'branco', 'escuro', 'luz')
    f.lathe('ouro', EIXO, 0, [(38, -60), (38, 1190)], 96)
    f.box('escuro', 20, 41, -60, 1190, 0, 37.2)
    f.lathe('luz', 30.5, 36, [(5.6, -60), (5.6, 1190)], 32)
    for y in range(64, 1190, 188):
        f.lathe('branco', EIXO, 0, [(37, y - 17), (43.5, y - 15), (43.5, y + 15), (37, y + 17)], 96, smooth=False)
        for z in (y - 9, y + 9):
            f.lathe('escuro', EIXO, 0, [(43.2, z - 1.4), (44, z - 1), (44, z + 1), (43.2, z + 1.4)], 96, smooth=False)
    f.lathe('branco', 14, -12, [(40, 1186), (47, 1194), (47, 1312), (47, 1322)], 72, smooth=False)      # o módulo do pé
    f.box('branco', -40, 58, 1186, 1200, -40, 44)
    for y in (1192, 1300):
        f.lathe('gold', 14, -12, [(46.6, y), (49.6, y + 1), (49.6, y + 8), (46.6, y + 9)], 72, smooth=False)
    f.lathe('escuro', 14, -12, [(47.3, 1218), (47.7, 1218.6), (47.7, 1221), (47.3, 1221.6)], 72)
    f.lathe('escuro', 14, -12, [(47.3, 1276), (47.7, 1276.6), (47.7, 1279), (47.3, 1279.6)], 72)
    f.poly('gold', [(28 + 16 * cos(tau * i / 40), 1248 + 16 * sin(tau * i / 40)) for i in range(40)], 14, 39)
    f.poly('luz', [(28 + 11.5 * cos(tau * i / 40), 1248 + 11.5 * sin(tau * i / 40)) for i in range(40)], 14, 41)
    f.box('branco', -60, 66, 1312, 1342, -70, 40)
    f.box('gold', -60, 67.5, 1310, 1314.5, -70, 42)
    f.shoot(path, dict(ouro=dict(color='#ffb938', rough=.3, metal=.55, glow='#ff8a10', power=.03), gold=GOLD, branco=dict(color='#f5f4ff', rough=.4), escuro=dict(color='#34207e', rough=.5),
                       luz=dict(color='#7ff0ff', rough=.2, glow='#3cd6ff', power=1.1)),
            sky=('#a99aff', '#ffc2ea', .55), sun=('#fff0dc', 2.2))
