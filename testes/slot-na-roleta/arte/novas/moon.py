import math

import numpy as np

U = lambda y: 1823 - y
AR = ('#8ea2ff', '#d8ceff', .62)                                         # em cima o azul do céu, embaixo o chão claro da Lua devolvendo luz
SOL = [((-430, -430, 330), '#fff3d8', 2.7), ((420, -260, 150), '#78b2ff', .9)]      # o Sol, da esquerda, e o azul que vem da Terra, da direita


def disco(r, n=36):
    return [(r * cos(tau * i / n), r * sin(tau * i / n)) for i in range(n)]


class Metros:
    """Desenha em metros, com o pé no chão: x a partir do meio da peça, y para o fundo e z para cima; na malha tudo já sai em pontos do quadro."""
    def __init__(self, m, meio, chao, metro, sobe=1.):
        self.m, self.x, self.z, self.k, self.s = m, meio, U(chao), metro, metro * sobe

    def p(self, x, y, z):
        return (self.x + x * self.k, y * self.k, self.z + z * self.s)

    def caixa(self, nome, x0, x1, y0, y1, z0, z1):
        self.m[nome].box(*(self.p(x0, y0, z0)[0], self.p(x1, y0, z0)[0]), y0 * self.k, y1 * self.k, self.z + z0 * self.s, self.z + z1 * self.s)

    def viga(self, nome, a, b, r, r2=None, lados=12):
        self.m[nome].beam(self.p(*a), self.p(*b), r * self.k, None if r2 is None else r2 * self.k, lados)

    def placa(self, nome, pontos, y0, y1):
        self.m[nome].prism([(self.x + x * self.k, self.z + z * self.s) for x, z in pontos], y0 * self.k, y1 * self.k)

    def bola(self, nome, c, r, lados=20, achata=1.):
        self.m[nome].ball(self.p(*c), r * self.k, lados, achata)

    def torno(self, nome, perfil, x, y, z=0., lados=32, **k):
        self.m[nome].lathe([(r * self.k, h * self.s) for r, h in perfil], self.x + x * self.k, y * self.k, lados, z=self.z + z * self.s, **k)

    def anel(self, nome, baixo, cima, z0, z1):
        n = len(baixo)
        self.m[nome].add([self.p(x, y, z0) for x, y in baixo] + [self.p(x, y, z1) for x, y in cima], [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)] + [tuple(range(n, 2 * n)), tuple(reversed(range(n)))])


# O módulo lunar da Apollo, de frente: embaixo o estágio de descida, um octógono embrulhado em folha dourada, com quatro pernas; em cima a cabine prateada, de faces retas,
# com as duas janelas em triângulo, a porta, a varanda e a escada na perna da frente. Uns 7 m de altura e 9,4 de pata a pata.
MODULO = (168, 454, 21.4, 1.14)                                          # meio, chão, pontos por metro e quanto a altura cresce


def modulo(path):
    def build(m):
        q = Metros(m, *MODULO)
        oito = lambda a, c: [(-c, -a), (c, -a), (a, -c), (a, c), (c, a), (-c, a), (-a, c), (-a, -c)]
        q.anel('ouro', oito(2.12, 1.12), oito(2.12, 1.12), 1.15, 3.1)
        q.anel('escuro', oito(2.2, 1.16), oito(2.2, 1.16), 2.98, 3.2)
        q.anel('escuro', oito(2.17, 1.14), oito(2.17, 1.14), 1.05, 1.2)
        for x0, x1 in ((-1.06, -.06), (.06, 1.06)):                      # painéis da frente, em dois tons de folha
            q.caixa('ouro', x0, x1, -2.2, -2.1, 1.3, 2.05)
            q.caixa('ouro', x0, x1, -2.2, -2.1, 2.13, 2.9)
        for s in (-1, 1):                                                # e os dos lados, cor de cobre
            for z0, z1, nome in ((1.3, 2.05, 'escuro'), (2.13, 2.9, 'cobre')):
                a, b = (s * 1.22, -2.1), (s * 2.06, -1.22)
                d = (s * .06, -.06)
                v = [q.p(x + d[0], y + d[1], z) for z in (z0, z1) for x, y in (a, b)]
                v += [q.p(x, y, z) for z in (z0, z1) for x, y in (a, b)]
                m[nome].add(v, [(0, 1, 3, 2) if s > 0 else (2, 3, 1, 0)])
        q.torno('escuro', [(.8, .4), (.72, .66), (.5, .98), (.32, 1.14)], 0, 0)      # a boca do motor
        # A cabine
        q.caixa('escuro', -1.9, 1.9, -1.85, 1.7, 3.2, 3.42)
        for s in (-1, 1):                                                # os tanques dos lados
            q.placa('prata', [(s * x, z) for x, z in ((1.2, 3.55), (2.2, 3.8), (2.42, 4.45), (2.2, 5.1), (1.3, 5.45))][::s], -.9, 1.5)
            q.placa('escuro', [(s * x, z) for x, z in ((1.75, 4.02), (2.12, 4.08), (2.24, 4.45), (2.1, 4.85), (1.75, 4.92))][::s], -1., -.8)
        face = [(-1.2, 3.42), (1.2, 3.42), (1.86, 4.0), (1.86, 4.98), (1.14, 5.78), (-1.14, 5.78), (-1.86, 4.98), (-1.86, 4.0)]
        q.placa('prata', face, -2.05, 1.6)
        q.placa('claro', [(x * .93, 4.6 + (z - 4.6) * .93) for x, z in face], -2.14, -2.)
        for s in (-1, 1):
            q.placa('escuro', [(s * x, z) for x, z in ((.6, 3.56), (1.12, 3.56), (1.68, 4.05), (1.68, 4.3), (.6, 4.02))][::s], -2.2, -2.1)
            q.placa('moldura', [(s * x, z) for x, z in ((.3, 4.1), (1.74, 5.06), (1.62, 5.2), (.3, 5.2))][::s], -2.22, -2.1)       # as janelas em triângulo
            q.placa('vidro', [(s * x, z) for x, z in ((.42, 4.34), (1.48, 5.06), (.42, 5.06))][::s], -2.27, -2.2)
        q.caixa('moldura', -.47, .47, -2.26, -2.1, 3.46, 4.3)            # a porta
        q.caixa('claro', -.37, .37, -2.32, -2.2, 3.54, 4.2)
        q.torno('escuro', [(.62, 0), (.62, .3), (.5, .36), (.02, .38)], 0, -.6, 5.78)      # a escotilha do alto
        # Antenas: o radar no meio, o prato da direita e as hastes
        q.viga('prata', (0, -1.7, 5.7), (0, -1.7, 6.35), .09)
        q.placa('ouro', [(x, 6.52 + z) for x, z in disco(.4)], -2., -1.86)
        q.placa('cobre', [(x, 6.52 + z) for x, z in disco(.16)], -2.1, -1.98)
        q.viga('prata', (1.3, -.6, 5.5), (2.05, -.6, 6.2), .07)
        q.placa('claro', [(2.1 + x, 6.42 + z) for x, z in disco(.42)], -.95, -.8)
        q.placa('escuro', [(2.1 + x, 6.42 + z) for x, z in disco(.13)], -1.05, -.94)
        q.viga('prata', (-1.35, -.4, 5.5), (-1.75, -.4, 6.95), .045)
        q.bola('ouro', (-1.75, -.4, 6.98), .1)
        for s in (-1, 1):                                                # os jatos de manobra, quatro bocas de cada lado
            x = s * 2.72
            q.viga('prata', (s * 1.8, -1.2, 4.25), (x, -1.4, 4.45), .06)
            q.viga('prata', (s * 1.8, -1.2, 4.75), (x, -1.4, 4.5), .06)
            q.caixa('claro', x - .17, x + .17, -1.6, -1.2, 4.3, 4.64)
            q.torno('escuro', [(.07, 0), (.19, .32)], x, -1.4, 4.64, 16)
            q.torno('escuro', [(.19, -.32), (.07, 0)], x, -1.4, 4.3, 16)
            q.viga('escuro', (x + s * .15, -1.4, 4.47), (x + s * .45, -1.4, 4.47), .07, .19)
        # As pernas: duas abertas para os lados e a da frente, com a escada
        for s in (-1, 1):
            pe = (s * 4.32, -.2, .3)
            q.viga('ouro', (s * 2.1, -.2, 3.0), (s * 3.25, -.2, 1.62), .17)
            q.viga('prata', (s * 3.25, -.2, 1.62), pe, .1)
            for y in (-1.1, .8):
                q.viga('prata', (s * 2.05, y, 1.3), (s * 3.55, -.2, 1.24), .062)
            q.viga('prata', (s * 2.1, -.9, 2.55), (s * 2.95, -.2, 1.98), .055)
            q.torno('ouro', [(.02, 0), (.42, 0), (.6, .2), (.56, .26), (.16, .24), (.1, .4), (.02, .42)], s * 4.32, -.2)
        q.viga('ouro', (0, -2.4, 3.0), (0, -4.3, .3), .1)
        q.torno('ouro', [(.02, 0), (.42, 0), (.6, .2), (.56, .26), (.16, .24), (.02, .3)], 0, -4.4)
        for s in (-1, 1):
            q.viga('claro', (s * .34, -2.7, 3.22), (s * .34, -4.2, .86), .055)
            q.viga('claro', (s * .62, -3.1, 3.26), (s * .62, -3.1, 3.86), .05)      # o corrimão da varanda
        for k in range(8):
            t = (k + .5) / 8
            q.viga('claro', (-.34, -4.2 + 1.5 * t, .86 + 2.36 * t), (.34, -4.2 + 1.5 * t, .86 + 2.36 * t), .045)
        q.caixa('claro', -.72, .72, -3.25, -2.1, 3.16, 3.3)
    flat(path, build, dict(ouro=dict(color='#ffc93c', rough=.32, metal=.4, glow='#ff9a1a', power=.2, mottle=.5, second='#f08a14', scale=.16, bump=.5), cobre=dict(color='#ff8a34', rough=.4, metal=.35, glow='#f06a10', power=.16, mottle=.4, second='#b8481a', scale=.16, bump=.45),
                           escuro=dict(color='#3b3c6c', rough=.5), prata=dict(color='#aeb4dc', rough=.4, metal=.3), claro=dict(color='#eef0ff', rough=.5), moldura=dict(color='#7177b4', rough=.4),
                           vidro=dict(color='#16245e', rough=.12, glow='#ffb84a', power=.0)), AR, SOL, 32)


TRAJE = dict(branco=dict(color='#f6f7ff', rough=.7), cinza=dict(color='#9aa0d0', rough=.6), visor=dict(color='#ffb52e', rough=.12, metal=.6, glow='#ff8a12', power=.25), vermelho=dict(color='#f0384a', rough=.6))


def capacete(q, x, y, z, r, olha):
    """Capacete redondo com o visor dourado virado para olha = (x, y)."""
    q.bola('branco', (x, y, z), r, 24)
    q.bola('visor', (x + olha[0] * r * .42, y + olha[1] * r * .42, z), r * .8, 24, .82)


# O jipe da Apollo 15, de lado, indo para a direita: 3,1 m de comprimento, para-lamas cor de laranja, a antena de guarda-chuva virada para o céu e um astronauta na direção. O outro ficou junto da bandeira: na Lua desciam dois.
JIPE = (-2.15, 2.05, 0., 2.9)                                            # o recorte, em metros
RODA = .43


def jipe(path):
    reset()
    m = {n: Mesh() for n in ('claro', 'escuro', 'ouro', 'laranja', *TRAJE)}
    q = Metros(m, 0, 1823, 1)
    q.caixa('claro', -1.55, 1.6, -.85, .85, .56, .7)
    q.caixa('escuro', -1.45, 1.5, -.8, .8, .44, .56)
    for x in (-1.15, 1.15):                                              # para-lamas em arco
        arco = [(x + r * cos(a), RODA + r * sin(a)) for r, volta in ((.62, 1), (.52, -1)) for a in [pi * (.06 + .88 * k / 14) for k in range(15)][::volta]]
        q.placa('laranja', arco, -1.12, -.7)
    q.caixa('ouro', 1.05, 1.78, -.6, .6, .7, 1.02)                       # as baterias, embrulhadas em folha dourada
    q.viga('claro', (1.42, -.1, 1.), (1.42, -.1, 2.26), .045)
    q.torno('ouro', [(.03, 0), (.3, .05), (.56, .19), (.68, .32), (.66, .34), (.54, .23), (.28, .1), (.02, .06)], 1.42, -.1, 2.22, 32)      # a antena
    q.viga('claro', (1.42, -.1, 2.24), (1.42, -.1, 2.74), .025)
    q.bola('ouro', (1.42, -.1, 2.76), .06, 12)
    q.viga('claro', (1.78, -.4, .95), (1.86, -.4, 1.42), .035)            # a câmera de TV
    q.caixa('ouro', 1.72, 2.02, -.5, -.3, 1.4, 1.58)
    q.caixa('claro', -1.75, -1.0, -.7, .7, .7, 1.12)                     # a caixa de amostras e as ferramentas
    q.caixa('laranja', -1.66, -1.1, -.75, -.7, .82, .98)
    for x, z in ((-1.62, 1.95), (-1.42, 1.72)):
        q.viga('claro', (x, -.5, 1.1), (x - .08, -.5, z), .03)
    q.viga('claro', (.52, -.1, .7), (.44, -.1, 1.22), .05)                # o painel
    q.caixa('escuro', .32, .6, -.45, .25, 1.18, 1.3)
    q.caixa('laranja', -.5, .16, -.72, .72, .84, .94)                     # o banco
    q.placa('laranja', [(-.5, .9), (-.4, .9), (-.58, 1.52), (-.68, 1.52)], .12, .72)
    for y, dx in ((-.42, -.02),):                                        # quem dirige
        q.caixa('branco', dx - .74, dx - .42, y - .26, y + .26, .98, 1.72)     # a mochila
        q.viga('branco', (dx - .26, y, .98), (dx - .3, y, 1.5), .25, .23, 18)
        q.bola('branco', (dx - .3, y, 1.5), .24, 18)
        for d in (-.13, .13):
            q.viga('branco', (dx - .2, y + d, 1.04), (dx + .26, y + d, 1.08), .13, .12, 14)
            q.bola('branco', (dx + .26, y + d, 1.08), .125, 14)
            q.viga('branco', (dx + .26, y + d, 1.08), (dx + .42, y + d, .8), .115, .1, 14)
            q.viga('cinza', (dx + .38, y + d, .8), (dx + .6, y + d, .78), .09, .08, 12)
        q.viga('branco', (dx - .28, y - .26, 1.46), (dx - .02, y - .3, 1.24), .1, .09, 14)
        q.viga('branco', (dx - .02, y - .3, 1.24), (dx + .3, y - .2, 1.3), .09, .08, 14)
        q.bola('cinza', (dx + .32, y - .2, 1.31), .1, 14)
        q.viga('vermelho', (dx - .17, y - .275, 1.365), (dx - .12, y - .285, 1.325), .108, .106, 16)
        capacete(q, dx - .24, y, 1.92, .29, (.95, -.3))
    for n, mat in dict(claro=dict(color='#e4e7fb', rough=.45, metal=.15), escuro=dict(color='#4a4d86', rough=.6), ouro=dict(color='#ffbf30', rough=.35, metal=.4, glow='#ff8a12', power=.15), laranja=dict(color='#ff8a2c', rough=.5), **TRAJE).items():
        m[n].v and m[n].make(n, material(n, **mat))
    ambient(*AR)
    for at, color, power in SOL:
        light('SUN', at, (0, 0, 0), color, power, .06)
    x0, x1, z0, z1 = JIPE
    c = ((x0 + x1) / 2, (z0 + z1) / 2)
    shoot(path, (round((x1 - x0) * 100), round((z1 - z0) * 100)), (c[0], -90, c[1]), (c[0], 0, c[1]), ortho=x1 - x0, samples=32)


def roda(path):
    """A roda de tela de arame do jipe: pneu escuro, para se ver no chão claro, e raios largos, que mostram o giro. Fica solta, para girar."""
    reset()
    m = {n: Mesh() for n in ('pneu', 'claro', 'escuro')}
    anel = lambda a, b, n, y0, y1: [m[n].prism([(r * cos(t), r * sin(t)) for r, t in ((a, u), (b, u), (b, v), (a, v))], y0, y1) for u, v in ((tau * k / 40, tau * (k + 1) / 40) for k in range(40))]
    anel(.29, .43, 'pneu', -.12, .12)
    m['escuro'].prism(disco(.3), -.04, .1)
    m['claro'].prism(disco(.12, 20), -.13, 0)
    for k in range(4):
        a = tau * k / 4
        m['claro'].beam((.05 * cos(a), -.08, .05 * sin(a)), (.3 * cos(a), -.08, .3 * sin(a)), .05, .05, 8)
    for n, mat in dict(pneu=dict(color='#3d3f78', rough=.6), claro=dict(color='#f4f5ff', rough=.4), escuro=dict(color='#7f84c2', rough=.7)).items():
        m[n].make(n, material(n, **mat))
    ambient('#c8ccff', '#d8ceff', 1.)                                    # luz igual em volta: girando, a sombra não pode girar junto
    light('SUN', (0, -400, 60), (0, 0, 0), '#fff3d8', 1.2, .3)
    shoot(path, (112, 112), (0, -90, 0), (0, 0, 0), ortho=.9, samples=32)


# O astronauta que pula batendo continência para a bandeira, como na Apollo 16: de frente, pequeno.
ASTRO = (-1.02, .82, 0., 2.3)


def astronauta(path):
    reset()
    m = {n: Mesh() for n in TRAJE}
    q = Metros(m, 0, 1823, 1)
    q.caixa('branco', -.42, .42, .12, .56, .86, 1.72)
    q.viga('branco', (0, 0, .78), (0, 0, 1.3), .3, .34, 22)
    q.bola('branco', (0, 0, 1.3), .34, 22)
    q.caixa('cinza', -.2, .2, -.42, -.28, 1.0, 1.24)
    q.caixa('vermelho', -.13, -.02, -.45, -.4, 1.12, 1.19)
    for s in (-1, 1):
        q.viga('branco', (s * .16, 0, .8), (s * .21, -.05, .46), .185, .165, 18)
        q.bola('branco', (s * .21, -.05, .46), .168, 18)
        q.viga('branco', (s * .21, -.05, .46), (s * .22, .02, .16), .16, .15, 18)
        q.viga('cinza', (s * .22, .02, .1), (s * .24, -.18, .09), .135, .125, 16)
        q.viga('vermelho', (s * .195, -.03, .56), (s * .185, -.02, .63), .185, .19, 20)
    # Braço direito (à esquerda de quem olha) na testa; o outro solto, um pouco aberto
    q.viga('branco', (-.33, -.02, 1.42), (-.74, -.1, 1.42), .135, .12, 16)
    q.bola('branco', (-.74, -.1, 1.42), .122, 16)
    q.viga('branco', (-.74, -.1, 1.42), (-.44, -.3, 1.8), .12, .1, 16)
    q.bola('cinza', (-.4, -.32, 1.85), .115, 16)
    q.viga('vermelho', (-.5, -.05, 1.42), (-.57, -.065, 1.42), .137, .134, 20)
    q.viga('branco', (.33, -.02, 1.42), (.58, -.08, 1.08), .135, .12, 16)
    q.bola('branco', (.58, -.08, 1.08), .122, 16)
    q.viga('branco', (.58, -.08, 1.08), (.62, -.2, .8), .12, .1, 16)
    q.bola('cinza', (.62, -.22, .72), .115, 16)
    q.viga('vermelho', (.43, -.045, 1.285), (.47, -.053, 1.23), .137, .134, 20)
    capacete(q, 0, -.02, 1.86, .36, (-.12, -.95))
    for n, mat in TRAJE.items():
        m[n].make(n, material(n, **mat))
    ambient(*AR)
    for at, color, power in SOL:
        light('SUN', at, (0, 0, 0), color, power, .06)
    x0, x1, z0, z1 = ASTRO
    c = ((x0 + x1) / 2, (z0 + z1) / 2)
    shoot(path, (round((x1 - x0) * 110), round((z1 - z0) * 110)), (c[0], -90, c[1]), (c[0], 0, c[1]), ortho=x1 - x0, samples=32)


BANDEIRA = (-.12, 1.86, 0., 2.75)


def bandeira(path):
    """A bandeira do King Rico fincada no chão, presa por cima numa vareta, como a da Apollo: sem ar, ela não balança."""
    reset()
    m = {n: Mesh() for n in ('mastro', 'pano', 'ouro')}
    m['mastro'].beam((0, 0, 0), (0, 0, 2.62), .045, .045, 12)
    m['mastro'].beam((0, 0, 2.55), (1.74, 0, 2.55), .03, .03, 10)
    m['ouro'].ball((0, 0, 2.66), .08, 14)
    n, k = 40, 10
    P = lambda i, j: (.04 + 1.68 * i / n, .1 * sin(i * .62) * (.4 + .6 * j / k), 2.54 - 1.12 * j / k - .02 * sin(i * .62 + 1) * j / k)
    m['pano'].add([P(i, j) for j in range(k + 1) for i in range(n + 1)], [(j * (n + 1) + i, (j + 1) * (n + 1) + i, (j + 1) * (n + 1) + i + 1, j * (n + 1) + i + 1) for j in range(k) for i in range(n)], True)
    cx, cz = .9, 1.66
    m['ouro'].prism([(cx + x, cz + z) for x, z in ((-.42, 0), (.42, 0), (.5, .56), (.25, .3), (0, .66), (-.25, .3), (-.5, .56))], -.26, -.16)
    for x, z in ((-.5, .6), (0, .71), (.5, .6)):
        m['ouro'].ball((cx + x, -.21, cz + z), .085, 14)
    for nome, mat in dict(mastro=dict(color='#eef0ff', rough=.4), pano=dict(color='#8a35e8', rough=.7), ouro=dict(color='#ffc53a', rough=.4, glow='#ff9a1a', power=.2)).items():
        m[nome].make(nome, material(nome, **mat))
    ambient(*AR)
    for at, color, power in SOL:
        light('SUN', at, (0, 0, 0), color, power, .06)
    x0, x1, z0, z1 = BANDEIRA
    c = ((x0 + x1) / 2, (z0 + z1) / 2)
    shoot(path, (round((x1 - x0) * 100), round((z1 - z0) * 100)), (c[0], -90, c[1]), (c[0], 0, c[1]), ortho=x1 - x0, samples=32)


# As colunas são o foguete Saturno V, que levou a Apollo: cilindro branco com os quadros pretos de cada estágio, anéis de metal e, no pé, a aleta e a boca do motor.
EIXO, RAIO = 7, 48.5


def frame(path):
    reset()
    f = Frame('branco', 'preto', 'gold', 'vermelho', 'prata', 'escuro')
    def raio(y):
        return float(np.interp(y, [128, 176], [38, RAIO]))
    f.lathe('branco', EIXO, -10, [(raio(y), y) for y in (-30, 60, 128, 140, 152, 164, 176, 400, 700, 1000, 1262)], 72)
    def quadro(nome, a0, a1, y0, y1, fora=.7, n=10):
        """Chapa curva encostada no cilindro, de um ângulo a outro (0 é a frente, 90 a beira de dentro da tela)."""
        v = [(EIXO + (raio(y) + fora) * sin(radians(a0 + (a1 - a0) * i / n)), y, -10 + (raio(y) + fora) * cos(radians(a0 + (a1 - a0) * i / n))) for y in (y0, y1) for i in range(n + 1)]
        f.put(nome, v, [(i, i + 1, n + 2 + i, n + 1 + i) for i in range(n)])
    def aro(nome, y, alto, fora):
        f.lathe(nome, EIXO, -10, [(raio(y) - 1, y), (raio(y) + fora, y + .6), (raio(y) + fora, y + alto - .6), (raio(y) - 1, y + alto)], 72, smooth=False)
    def canelado(y0, y1):
        for k in range(17):
            a = radians(-14 + 104 * k / 16)
            r = raio(y0) + .4
            f.beam('prata', (EIXO + r * sin(a), y0, -10 + r * cos(a)), (EIXO + r * sin(a), y1, -10 + r * cos(a)), 1.5, 1.5, 8)
    quadro('preto', 8, 46, 18, 86)
    for y in (60, 124):
        aro('prata', y, 4, 1.4)
    aro('gold', 176, 6, 3)
    for k, y in enumerate((214, 474, 734, 994)):                         # cada estágio: o xadrez, o trecho canelado e o anel
        quadro('preto', -12, 26, y, y + 46)
        quadro('preto', 26, 62, y + 46, y + 92)
        quadro('preto', 62, 90, y, y + 46)
        aro('prata', y - 4, 4, 1.4)
        aro('prata', y + 92, 4, 1.4)
        canelado(y + 98, y + 134)
        aro('prata', y + 134, 4, 1.4)
        quadro('vermelho', -12, 90, y + 172, y + 182, .5)
        aro('gold', y + 216, 6, 3)
    aro('prata', 1240, 5, 1.8)
    aro('gold', 1246, 6, 3.4)
    f.poly('branco', [(52, 1150), (57, 1150), (82, 1236), (82, 1262), (52, 1262)], -14, -6)      # a aleta
    f.poly('vermelho', [(70, 1194), (82, 1236), (82, 1262), (70, 1262)], -15, -5)
    f.lathe('escuro', EIXO, -10, [(24, 1252), (27, 1264), (36, 1286), (44, 1306), (47, 1318), (44, 1318)], 60)      # a boca do motor
    for y, r in ((1272, 30.6), (1290, 38.4), (1306, 44.8)):
        f.lathe('prata', EIXO, -10, [(r - 1, y), (r + .8, y + .6), (r + 1.6, y + 3), (r - .4, y + 3.6)], 60, smooth=False)
    f.box('prata', -60, 74, 1312, 1342, -70, 40)
    f.box('gold', -60, 75.5, 1310, 1314.5, -70, 42)
    f.shoot(path, dict(branco=dict(color='#f3f5ff', rough=.45), preto=dict(color='#2a2c5c', rough=.5), gold=GOLD, vermelho=dict(color='#f0384a', rough=.45), prata=dict(color='#b9bfe6', rough=.35, metal=.2), escuro=dict(color='#5a5d98', rough=.35, metal=.3)),
            sky=('#b9c4ff', '#cfc6ff', .5), sun=('#fff6e4', 2.15))
