LUZ_DA_LUA = [((260, -300, 190), '#fff3dc', 2.5, .04), ((-320, -80, 90), '#8f9cff', .9, .05)]      # a lua fica à direita, atrás do Taj


def lua():
    ambient('#b4bdff', '#ffd0b4', .62)
    for at, cor, forca, macio in LUZ_DA_LUA:
        light('SUN', at, (0, 0, 0), cor, forca, macio)


U = lambda y: 1823 - y
AGUA = 412                                                              # a linha da água, em pontos do quadro
TERRENO = 50                                                            # altura da escadaria


def gange(path):
    """A margem do Ganges, do outro lado do rio (dono, 25/12): a escadaria de pedra que entra na água, os templos de torre curva com ponta de ouro, os palácios de arcos acesos, os guarda-sóis de palha e as lamparinas nos degraus."""
    reset()
    m = {n: Mesh() for n in LOOKS}
    z0 = U(AGUA)
    alto = z0 + TERRENO

    def ogiva(w, h, n=8):
        """Arco de ponta: (u, z) de um pé ao outro."""
        lado = [(w * cos(pi / 2 * i / n) ** .85, h - w * 1.25 + w * 1.25 * sin(pi / 2 * i / n) ** 1.1) for i in range(n)]
        return [(w, 0)] + lado + [(0, h)] + [(-a, b) for a, b in reversed(lado)] + [(-w, 0)]

    def arco(x, y, z, w, h, luz='luz'):
        for nome, k, d in (('creme', 1., 0), (luz, .7, -.6)):
            m[nome].add([(x + u, y + d, z + q) for u, q in reversed(ogiva(w * k, h * (.3 + .7 * k) if nome == 'creme' else h * .84))], [tuple(range(19))])

    def torre(x, y, z, r, h, nome='coral', faixa='creme', bandeira=0):
        """Shikhara: a torre curva dos templos, de planta quadrada, com frisos, a pedra redonda no alto e a ponta de ouro."""
        quadra = lambda a, _: (abs(cos(a)) ** 7 + abs(sin(a)) ** 7) ** (-1 / 7) * (1 + .035 * cos(a * 20))
        raio = lambda t: r * (1 - .7 * t ** 1.75)
        perfil = [(raio(i / 30), h * i / 30) for i in range(31)]
        m[nome].lathe(perfil + [(.01, h)], x, y, 96, quadra, z=z)
        for i in range(1, 8):
            t = i / 8
            q = raio(t)
            m[faixa].lathe([(q, -1.1), (q * 1.05 + .5, -.7), (q * 1.05 + .5, .7), (q, 1.1)], x, y, 96, quadra, z=z + h * t)
        q = raio(1.)
        m['creme'].lathe([(q * .8, 0), (q * .8, 2), (q * 1.35, 3.4), (q * 1.45, 5), (q * 1.35, 6.6), (q * .7, 8)], x, y, 48, lambda a, _: 1 + .06 * abs(cos(a * 8)), z=z + h)
        k = q / 7
        m['ouro'].lathe([(4 * k, 0), (5.4 * k, 1.5 * k), (5 * k, 4 * k), (2 * k, 6 * k), (1.4 * k, 8 * k), (2.8 * k, 10 * k), (1.2 * k, 12.4 * k), (.05, 20 * k)], x, y, 24, z=z + h + 7)
        if bandeira:
            topo = z + h + 7 + 14 * k
            m['ouro'].beam((x, y, topo), (x, y, topo + 24), .8, .6, 8)
            v = [(x + 1 + bandeira * u, y - 1 - 1.5 * sin(u * 5), topo + 23 - q + (6 * u if q else 0) - (6 * u if not q else 0) + sin(u * 5)) for q in (0, 12) for u in (i / 8 for i in range(9))]
            m['laranja'].add(v, [(i, i + 1, i + 10, i + 9) for i in range(8)], True)

    def templo(x, y, r, h, nome, faixa, bandeira=0):
        """Base com porta acesa, varanda na frente e quatro torrinhas encostadas na torre grande."""
        base = r * 1.1
        m[nome].box(x - base, x + base, y - r, y + r, alto, alto + r * 1.15)
        m[faixa].box(x - base - 2, x + base + 2, y - r - 2, y + r + 2, alto + r * 1.15, alto + r * 1.15 + 3)
        torre(x, y, alto + r * 1.15 + 3, r * .9, h, nome, faixa, bandeira)
        for s in (-1, 1):
            torre(x + s * r * .8, y - r * .82, alto + r * 1.15 + 3, r * .3, h * .36, nome, faixa)
        w = r * .62
        m[nome].box(x - w, x + w, y - r * 1.55, y - r * .9, alto, alto + r * 1.05)
        m[faixa].box(x - w - 2, x + w + 2, y - r * 1.55 - 2, y - r * .9, alto + r * 1.05, alto + r * 1.05 + 2.6)
        arco(x, y - r * 1.55 - .4, alto, w * .72, r * .94)

    def cupula(x, y, z, r):
        m['marmore'].lathe([(r * .82, 0), (r * .82, r * .35)], x, y, 40, z=z)
        m['marmore'].lathe([(q * r, h * r * 1.1) for q, h in ONION], x, y, 72, z=z + r * .3)
        m['ouro'].lathe([(r * .3, 0), (r * .34, r * .08), (r * .1, r * .25), (r * .2, r * .45), (r * .06, r * .65), (.03, r * 1.05)], x, y, 16, z=z + r * .3 + r * 1.1 * 1.22)

    def palacio(x0, x1, y, h, nome, andares, vaos, domos):
        m[nome].box(x0, x1, y, y + 60, alto, alto + h - 1)
        m['creme'].box(x0 - 2, x1 + 2, y - 2.4, y + 62, alto + h - 3, alto + h)
        passo = (x1 - x0) / vaos
        for a in range(andares):
            z = alto + h * a / andares
            if a:
                m['creme'].box(x0 - 1, x1 + 1, y - 4, y, z - 1.4, z + 1.2)
            for k in range(vaos):
                arco(x0 + passo * (k + .5), y - .5, z + 1.6, passo * .33, h / andares * .76, 'luz' if (k * 3 + a) % 5 else 'vao')
        for k in range(vaos * 2):
            u = x0 + (x1 - x0) * (k + .5) / (vaos * 2)
            m[nome].box(u - passo * .15, u + passo * .15, y - 1, y + 2, alto + h, alto + h + 4.4, .6)
        for x, r in domos:
            cupula(x, y + 12, alto + h, r)

    # escadaria: degraus claros e escuros, com a beira gasta pela água embaixo
    n = 9
    for k in range(-2, n):
        z = z0 + TERRENO * k / n
        m['degrau2' if k < 1 else 'degrau'].box(-130, 560, k * 10, 420, z, z + TERRENO / n - 1.1)
        m['beira'].box(-130, 560, k * 10 - .8, 420, z + TERRENO / n - 1.1, z + TERRENO / n)
    # palácios e templos no alto dela
    palacio(28, 104, 112, 62, 'pedra', 2, 4, ((48, 12), (86, 12)))
    palacio(212, 330, 118, 74, 'rosa', 2, 5, ((236, 12), (272, 17), (308, 12)))
    templo(158, 128, 32, 118, 'coral', 'creme', 26)
    templo(112, 210, 22, 118, 'ocre', 'creme')
    templo(214, 214, 22, 104, 'ocre', 'creme')
    templo(344, 140, 28, 100, 'coral', 'creme')
    for x, y, r, h in ((60, 380, 17, 120), (258, 380, 18, 126), (300, 390, 14, 92), (22, 390, 14, 96)):      # os de trás, na bruma da noite
        m['longe'].box(x - r, x + r, y - 10, y + 10, alto, alto + 30)
        torre(x, y, alto + 30, r * .9, h - 20, 'longe', 'longe')
    # plataformas que avançam para a água, com guarda-sol de palha
    for x, w, gomo in ((92, 23, 'laranja'), (246, 25, 'amarela')):
        m['degrau'].lathe([(w, -12), (w, TERRENO * .4)], x, 6, 8, None, False, z0)
        m['beira'].lathe([(w, 0), (w + 1.6, .6), (w + 1.6, 3), (.01, 3)], x, 6, 8, None, False, z0 + TERRENO * .4)
        z = z0 + TERRENO * .4 + 3
        m['ouro'].beam((x, 6, z), (x, 6, z + 33), 1.2, 1.2, 8)
        for k in range(12):
            a, b = tau * k / 12, tau * (k + 1) / 12
            R = 24
            quina = lambda q, r, h: (x + r * cos(q), 6 + r * sin(q), z + h)
            meio = (a + b) / 2
            m[gomo if k % 2 else 'palha'].add([quina(a, .1, 35), quina(a, R * .55, 30.5), quina(a, R, 23), quina(meio, R * 1.03, 21.5), quina(b, R, 23), quina(b, R * .55, 30.5)], [(0, 1, 5), (1, 2, 3, 4, 5)])
        m['ouro'].ball((x, 6, z + 36), 2, 12)
    pontos = []                                                          # lamparinas em três degraus
    for k, salto in ((1, 15), (4, 17), (8, 14)):
        x = -8 + k * 3
        while x < 420:
            if all(abs(x - c) > w + 3 for c, w in ((92, 23), (246, 25))) or k > 4:
                q = (x, k * 10 + 3, z0 + TERRENO * (k + 1) / n)
                m['barro'].lathe([(.6, 0), (1.9, .5), (2.3, 1.7), (.1, 1.4)], q[0], q[1], 12, z=q[2])
                m['chama'].lathe([(.1, 0), (1.15, 1.2), (.8, 2.6), (.04, 4.6)], q[0], q[1], 10, z=q[2] + 1.6)
                pontos.append((q[0], q[1], q[2] + 3.6))
            x += salto
    g = math.atan(SOBE / 3000)
    tela = [(round(x, 1), round(911.5 - (z - 911.5) * cos(g) - y * sin(g), 1)) for x, y, z in pontos]
    path.with_suffix('.json').write_text(__import__('json').dumps(tela))
    for nome, look in LOOKS.items():
        m[nome].v and m[nome].make(nome, material(nome, **look))
    ambient('#8f97f0', '#ffb890', .62)
    light('SUN', (300, -420, 260), (0, 0, 0), '#fff0d8', 2.1, .05)       # a lua, do lado do Taj
    light('SUN', (-300, -200, 60), (0, 0, 0), '#ff9a5a', .9, .1)         # as luzes da margem
    shoot(path, (863, 1823), (431.5, -3000, 911.5 + SOBE), (431.5, 0, 911.5), ortho=863, samples=24)


SOBE = 440
LOOKS = dict(pedra=dict(color='#f2a271', rough=.8, mottle=.25, second='#d9804f', scale=.05), rosa=dict(color='#ef8a74', rough=.8, mottle=.25, second='#d2685a', scale=.05), coral=dict(color='#e4573c', rough=.7, mottle=.3, second='#bf3f30', scale=.08),
             ocre=dict(color='#ffc46a', rough=.65, mottle=.25, second='#ec9d45', scale=.08), creme=dict(color='#ffe9cf', rough=.6), marmore=dict(color='#fffaf2', rough=.4), ouro=GOLD, longe=dict(color='#8d7fd6', rough=.9),
             luz=dict(color='#ffb452', rough=.5, glow='#ff9a26', power=.5), vao=dict(color='#7a3a5a', rough=.9), degrau=dict(color='#eab08c', rough=.85, mottle=.3, second='#d49272', scale=.04), degrau2=dict(color='#b67a78', rough=.7),
             beira=dict(color='#ffdcbc', rough=.7), laranja=dict(color='#ff8a1c', rough=.65), amarela=dict(color='#ffc62e', rough=.65), palha=dict(color='#fff0cf', rough=.7), barro=dict(color='#b8502e', rough=.8), chama=dict(color='#fff0b0', glow='#ffc040', power=3.))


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


from clay import curve


def cipreste(path):
    """Cipreste podado em cone, dos que acompanham o espelho d'água do Taj."""
    reset()
    m = {n: Mesh() for n in ('verde', 'vaso', 'terra')}
    perfil = curve([(.01, 0, 0), (1.05, .05, 0), (1.32, .5, 0), (1.26, 1.3, 0), (1., 2.7, 0), (.66, 4.2, 0), (.3, 5.6, 0), (.02, 6.6, 0)], 6)
    m['verde'].lathe([(max(.01, q[0]), q[1]) for q in perfil], 0, 0, 64, lambda a, h: 1 + .05 * sin(a * 7 + h * 2.2) + .035 * sin(a * 13 - h * 3.1), z=.35)
    m['terra'].beam((0, 0, 0), (0, 0, .5), .3, .3, 12)
    for n, look in dict(verde=dict(color='#2f9a5a', rough=.8, mottle=.7, second='#17694a', scale=1.4, bump=.5), terra=dict(color='#8a5a3a', rough=.8)).items():
        m[n].make(n, material(n, **look))
    lua()
    shoot(path, (200, 420), (0, -60, 3.6), (0, 0, 3.5), ortho=3.6, samples=32)
