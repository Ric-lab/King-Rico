LUZ_DA_LUA = [((260, -300, 190), '#fff3dc', 2.5, .04), ((-320, -80, 90), '#8f9cff', .9, .05)]      # a lua fica à direita, atrás do Taj


def lua():
    ambient('#b4bdff', '#ffd0b4', .62)
    for at, cor, forca, macio in LUZ_DA_LUA:
        light('SUN', at, (0, 0, 0), cor, forca, macio)


U = lambda y: 1823 - y
AGUA, TOPO = 502, 464                                                   # a linha da água e o alto do muro da margem, em pontos do quadro
MEIO = (94, 769)                                                        # os dois prédios vermelhos, um de cada lado
LOOKS = dict(coral=dict(color='#e4573c', rough=.7, mottle=.3, second='#bf3f30', scale=.08), pedra=dict(color='#d9583f', rough=.8, mottle=.35, second='#b8432f', scale=.06), creme=dict(color='#ffe9cf', rough=.6),
             marmore=dict(color='#fffaf2', rough=.4), ouro=GOLD, luz=dict(color='#ffb452', rough=.5, glow='#ff9a26', power=.5), vao=dict(color='#8a2c38', rough=.9), barro=dict(color='#8f3b26', rough=.8), chama=dict(color='#fff0b0', glow='#ffc040', power=3.))


def ogiva(w, h, n=8):
    """Arco de ponta: (u, z) de um pé ao outro."""
    lado = [(w * cos(pi / 2 * i / n) ** .85, h - w * 1.25 + w * 1.25 * sin(pi / 2 * i / n) ** 1.1) for i in range(n)]
    return [(w, 0)] + lado + [(0, h)] + [(-a, b) for a, b in reversed(lado)] + [(-w, 0)]


def arco(m, x, y, z, w, h, *camadas):
    """Um arco dentro do outro: (cor, quanto da largura, quanto da altura)."""
    for k, (nome, a, b) in enumerate(camadas):
        m[nome].add([(x + u, y - .5 * k, z + q) for u, q in reversed(ogiva(w * a, h * b))], [tuple(range(19))])


def de_frente(path, m):
    """Mesma câmera e mesma luz para tudo o que fica na margem: de frente, com a lua à direita."""
    for nome, look in LOOKS.items():
        if nome in m and m[nome].v:
            m[nome].make(nome, material(nome, **look))
    lua()
    shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=24)


def irmas(path):
    """A mesquita e a casa de hóspedes, os dois prédios iguais de arenito vermelho que ladeiam o Taj: três cúpulas de mármore, o portal alto no meio e quatro arcos."""
    reset()
    m = {n: Mesh() for n in LOOKS}
    z = U(TOPO + 4)
    def cupula(x, y, z, r):
        m['marmore'].lathe([(r * .82, 0), (r * .82, r * .4)], x, y, 48, z=z)
        m['ouro'].lathe([(r * .84, r * .3), (r * .9, r * .36), (r * .84, r * .42)], x, y, 48, z=z)
        m['marmore'].lathe([(q * r, h * r * 1.1) for q, h in ONION], x, y, 72, z=z + r * .36)
        m['ouro'].lathe([(r * .3, 0), (r * .34, r * .08), (r * .1, r * .25), (r * .2, r * .45), (r * .06, r * .65), (.03, r * 1.05)], x, y, 16, z=z + r * .36 + r * 1.1 * 1.22)
    for x in MEIO:
        m['coral'].box(x - 88, x + 88, 60, 130, z, z + 74)
        m['creme'].box(x - 90, x + 90, 57, 132, z + 70, z + 74)
        for k in range(22):                                              # ameias
            u = x - 84 + 8 * k
            m['coral'].box(u - 2.4, u + 2.4, 58, 62, z + 74, z + 79, .8)
        m['coral'].box(x - 30, x + 30, 48, 100, z, z + 100)               # portal
        m['creme'].box(x - 32, x + 32, 46, 100, z + 97, z + 101)
        for s in (-1, 1):
            m['creme'].box(x + s * 28.5 - 1.5, x + s * 28.5 + 1.5, 46.6, 50, z, z + 98)
            m['coral'].lathe([(3, 0), (3, 108)], x + s * 31, 52, 16, z=z)
            m['ouro'].ball((x + s * 31, 52, z + 111), 3.4, 16)
            for u in (46, 72):
                arco(m, x + s * u, 59, z, 10.5, 58, ('creme', 1, 1), ('vao', .8, .93), ('luz', .46, .5))
            m['coral'].lathe([(6, 0), (6, 84)], x + s * 88, 58, 20, z=z)   # torrinha da ponta
            for h in (30, 74, 84):
                m['creme'].lathe([(6, h - 1.4), (7.6, h), (6, h + 1.4)], x + s * 88, 58, 20, z=z)
            cupula(x + s * 88, 58, z + 85, 7)
        arco(m, x, 47, z, 21, 88, ('creme', 1, 1), ('vao', .86, .95), ('luz', .42, .46))
        cupula(x, 96, z + 86, 31)
        for s in (-1, 1):
            cupula(x + s * 56, 96, z + 74, 21)
    de_frente(path, m)


def muro(path):
    """O muro de arenito da margem, de coluna a coluna, com uma fileira de arcos cegos, a beira de mármore e uma lamparina acesa em cada arco."""
    reset()
    m = {n: Mesh() for n in LOOKS}
    z0, z1 = U(AGUA) - 6, U(TOPO)
    m['pedra'].box(-20, 883, 0, 30, z0, z1)
    m['creme'].box(-20, 883, -3, 30, z1 - 5, z1)
    m['creme'].box(-20, 883, -2, 30, z0, z0 + 9)
    for k in range(32):
        x = 54 + 24 * k
        arco(m, x, -.6, z0 + 10, 9.6, 26, ('creme', 1, 1), ('vao', .8, .91))
        m['ouro'].lathe([(.8, 0), (3, .8), (3.6, 2.8), (.1, 2.2)], x, -5, 16, z=z0 + 10)
        m['chama'].lathe([(.1, 0), (2.5, 2.6), (1.9, 5.4), (.04, 10.5)], x, -5, 14, z=z0 + 12.4)
    de_frente(path, m)


def barco(path):
    """O barco de madeira pintada do Ganges, com toldo listrado e um lampião aceso na proa."""
    reset()
    m = {n: Mesh() for n in ('tabua', 'vermelho', 'ouro', 'creme', 'madeira', 'luz')}
    n = 40
    def casco(nome, a, b, folga):
        """Faixa do casco entre as alturas a e b (0 = quilha, 1 = borda): proa e popa sobem em curva."""
        v = []
        for i in range(n + 1):
            t = i / n * 2 - 1
            for lado in (-1, 1):
                for q in (a, b):
                    sobe = 13 * abs(t) ** 3.2 + (5 * t ** 5 if t > 0 else 0)
                    larga = 11 * (1 - abs(t) ** 2.6) * (.45 + .55 * q) + .5 + folga
                    v.append((t * (43 + 7 * q), lado * larga, sobe * (.35 + .65 * q) + 12 * q))
        f = []
        for i in range(n):
            k, j = i * 4, (i + 1) * 4
            f += [(k, j, j + 1, k + 1), (k + 2, k + 3, j + 3, j + 2)]
        m[nome].add(v, f, True)
    casco('tabua', 0, .62, 0), casco('creme', .62, .74, .2), casco('vermelho', .74, 1, .3)
    v, f = [], []
    for i in range(n + 1):                                               # o fundo do barco
        t = i / n * 2 - 1
        for lado in (-1, 1):
            v.append((t * 48, lado * (11 * (1 - abs(t) ** 2.6)), 13 * abs(t) ** 3.2 * .8 + 8 + (4 * t ** 5 if t > 0 else 0)))
    m['madeira'].add(v, [(i * 2, i * 2 + 2, i * 2 + 3, i * 2 + 1) for i in range(n)])
    for x in (-20, 16):                                                  # toldo
        for y in (-8, 8):
            m['ouro'].beam((x, y, 9), (x, y, 28), .9, .9, 8)
    for k in range(9):
        a, b = -24 + 44 * k / 9, -24 + 44 * (k + 1) / 9
        curva = [(-11 * cos(pi * i / 12), 27 + 8 * sin(pi * i / 12)) for i in range(13)]
        m['vermelho' if k % 2 else 'creme'].add([(u, y, z) for u in (a, b) for y, z in curva], [(i, i + 13, i + 14, i + 1) for i in range(12)], True)
        m['ouro' if k % 2 else 'vermelho'].ball(((a + b) / 2, -11.4, 26.4), 1.5, 10)
    m['ouro'].beam((40, 0, 15), (40, 0, 33), .8, .8, 8)
    m['luz'].ball((40, 0, 29), 3.4, 16)
    m['ouro'].lathe([(3, 0), (2.4, 1.4), (.1, 3.4)], 40, 0, 16, z=31.6)
    looks = dict(tabua=dict(color='#a85a2c', rough=.7), vermelho=dict(color='#e0322e', rough=.55), ouro=GOLD, creme=dict(color='#fff0d8', rough=.6), madeira=dict(color='#a8643a', rough=.8), luz=dict(color='#fff0b0', glow='#ffc040', power=3.))
    for nome, look in looks.items():
        m[nome].make(nome, material(nome, **look))
    ambient('#8f97f0', '#ffb890', .7)
    light('SUN', (300, -420, 260), (0, 0, 0), '#fff0d8', 2.3, .05)
    shoot(path, (448, 192), (0, -300, 18 + 44), (0, 0, 18), ortho=112, samples=40)
