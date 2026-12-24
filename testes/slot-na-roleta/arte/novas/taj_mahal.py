def quiosque(path):
    """Chhatri, o quiosque de arenito dos palácios da Índia: degraus, colunas, arcos rendados, beiral, cúpula de mármore e guirlandas de cravo-de-defunto."""
    reset()
    m = {n: Mesh() for n in ('pedra', 'clara', 'marmore', 'ouro', 'laranja', 'amarela', 'luz', 'dentro')}
    R, chao, alto = 5.2, 2., 6.6                                          # raio das colunas, altura do piso e das colunas
    vira = pi / 8
    def octo(nome, perfil):
        m[nome].lathe(perfil, 0, 0, 8, lambda a, h: 1., False)
    for r, z0, z1 in ((8.6, 0, .66), (7.8, .66, 1.32), (7., 1.32, chao)):   # degraus
        octo('pedra', [(.01, z0), (r, z0), (r, z1 - .16)])
        octo('clara', [(r, z1 - .2), (r + .16, z1 - .16), (r + .16, z1), (.01, z1)])
    quina = [(R * cos(tau * k / 8), R * sin(tau * k / 8)) for k in range(8)]
    for x, y in quina:
        m['pedra'].lathe([(.82, 0), (.82, .5), (.52, .9), (.47, 1.3), (.42, alto - 1.6), (.52, alto - 1.2), (.82, alto - .5), (.82, alto)], x, y, 16, z=chao)
        for z in (1.1, 3., alto - 1.4):
            m['clara'].lathe([(.48, z - .14), (.62, z), (.48, z + .14)], x, y, 16, z=chao)
    topo = chao + alto
    for k in range(8):                                                   # painel com arco de lóbulos entre uma coluna e outra
        (ax, ay), (bx, by) = quina[k], quina[(k + 1) % 8]
        dx, dy = bx - ax, by - ay
        larga = sqrt(dx * dx + dy * dy)
        nx, ny = dy / larga, -dx / larga
        P = lambda u, z, d=0.: (ax + dx * u / larga + nx * d, ay + dy * u / larga + ny * d, z)
        n = 45
        vao = []
        for i in range(n + 1):
            t = i / n
            a = pi * t
            r = 1 - .1 * abs(sin(a * 5)) ** .7
            vao.append((larga / 2 - (larga / 2 - .55) * cos(a) * (.9 + .1 * r), topo - 2.5 + 2.1 * sin(a) ** .8 * r))
        borda = [(larga * i / n, topo + .5) for i in range(n + 1)]
        for (p, q), (u, v) in zip(zip(vao, vao[1:]), zip(borda, borda[1:])):
            for d in (.22, -.22):
                m['pedra'].add([P(*p, d), P(*q, d), P(*v, d), P(*u, d)], [(0, 1, 2, 3) if d > 0 else (3, 2, 1, 0)])
            m['clara'].beam(P(*p, .26), P(*q, .26), .13, .13, 6)
        # guirlanda de flores laranja e amarelas de uma coluna à outra, com um pingente no meio
        fio = [(larga * t, topo - .5 - 1.5 * sin(pi * t)) for t in (i / 15 for i in range(16))] + [(larga / 2, topo - 2.2 - .52 * i) for i in range(1, 4)]
        for i, q in enumerate(fio):
            m['amarela' if i % 3 == 0 else 'laranja'].ball(P(*q, .75), .34, 12)
    octo('pedra', [(R + .3, topo + .3), (R + .9, topo + .5), (R + .9, topo + 1.2), (.01, topo + 1.2)])
    octo('clara', [(R + 3.2, topo + .72), (R + 3.3, topo + .95), (R + .8, topo + 2.1), (.01, topo + 2.1)])      # beiral largo
    octo('pedra', [(R + 3.05, topo + .7), (R + .6, topo + 1.9)])
    octo('marmore', [(R + .25, topo + 2.), (R + .25, topo + 3.4), (.01, topo + 3.4)])
    for k in range(24):                                                  # losangos embutidos no tambor
        a = tau * (k + .5) / 24
        q = (R + .25) * cos(pi / 8) / cos(((a) % (tau / 8)) - pi / 8) + .06
        c, s = cos(a), sin(a)
        m['pedra'].add([(q * c - u * s, q * s + u * c, topo + 2.7 + z) for u, z in ((-.34, 0), (0, -.44), (.34, 0), (0, .44))], [(0, 1, 2, 3)])
    base = topo + 3.4
    gomos = lambda a, h: 1 + .02 * abs(cos(a * 12)) ** .5
    m['marmore'].lathe([(r * 5.3, h * 6.1) for r, h in ONION], 0, 0, 144, gomos, z=base)
    m['ouro'].lathe([(5., .0), (5.3, .16), (5., .34)], 0, 0, 72, z=base - .1)
    cume = base + 6.1 * 1.24
    m['ouro'].lathe([(1.55, -.6), (1.7, -.35), (1.2, 0), (.5, .3), (.3, .7), (.85, 1.25), (.3, 1.8), (.22, 2.1), (.55, 2.5), (.2, 2.9), (.03, 4.3)], 0, 0, 24, z=cume)
    for x, y in quina:                                                   # pináculos nas quinas do beiral
        m['ouro'].lathe([(.42, 0), (.16, .5), (.3, .9), (.02, 1.7)], x * 1.12, y * 1.12, 12, z=topo + 2.)
    m['dentro'].lathe([(R - .4, chao + .02), (.01, chao + .03)], 0, 0, 24)
    m['ouro'].beam((0, 0, topo + .6), (0, 0, topo - 1.8), .08, .08, 8)   # lampião de ouro aceso no meio
    m['ouro'].lathe([(.2, 1.5), (.95, 1.1), (1.05, .9), (.9, .8)], 0, 0, 16, z=topo - 3.6)
    m['luz'].lathe([(.02, -.75), (.55, -.5), (.86, .1), (.8, .8)], 0, 0, 16, z=topo - 3.6)
    m['ouro'].lathe([(.02, -1.5), (.2, -1.1), (.42, -.75), (.5, -.55)], 0, 0, 12, z=topo - 3.6)
    looks = dict(pedra=dict(color='#ea6a4c', rough=.7, mottle=.35, second='#c84a38', scale=.6), clara=dict(color='#ffe2c0', rough=.6), marmore=dict(color='#fffaf2', rough=.4), ouro=GOLD,
                 laranja=dict(color='#ff8a1c', rough=.7), amarela=dict(color='#ffd02e', rough=.7), luz=dict(color='#fff2b8', glow='#ffd060', power=2.2), dentro=dict(color='#ffcf9a', rough=.6))
    gira = __import__('mathutils').Matrix.Rotation(vira, 4, 'Z')
    for n, look in looks.items():
        m[n].make(n, material(n, **look), gira)
    ambient('#b4bdff', '#ffd0b4', .62)
    light('SUN', (260, -300, 190), (0, 0, 0), '#fff3dc', 2.5, .04)       # a lua fica à direita, atrás do Taj: a luz vem de lá
    light('SUN', (-320, -80, 90), (0, 0, 0), '#8f9cff', .9, .05)
    light('POINT', (0, 0, topo - 3.4), (0, 0, 0), '#ffb04a', 900, .8)
    shoot(path, (720, 960), (0, -200, 13), (0, 0, 12.4), lens=252, samples=40)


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
    ambient('#b4bdff', '#ffd0b4', .62)
    light('SUN', (260, -300, 190), (0, 0, 0), '#fff3dc', 2.6, .04)
    shoot(path, (200, 420), (0, -60, 3.6), (0, 0, 3.5), ortho=3.6, samples=32)
