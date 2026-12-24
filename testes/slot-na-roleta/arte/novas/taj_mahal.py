def pavao(path, leque=True):
    """Pavão, a ave da Índia: o corpo azul de um lado e o leque de penas do outro, para o jogo abrir e balançar cada um."""
    from clay import Clay, painted
    reset()
    cx, cz = 130, 60                                                 # o pé do leque
    if leque:
        m = {n: Mesh() for n in ('haste', 'verde', 'claro', 'ouro', 'mar', 'noite')}
        def disco(nome, c, u, v, a, b, y, bico=0.):
            pts = [(c[0] + u[0] * a * cos(t) * (1 + bico * max(0, cos(t)) ** 3) + v[0] * b * sin(t), y, c[1] + u[1] * a * cos(t) * (1 + bico * max(0, cos(t)) ** 3) + v[1] * b * sin(t)) for t in (tau * i / 28 for i in range(28))]
            m[nome].add(pts + [(c[0], y - b * .16, c[1])], [(28, (i + 1) % 28, i) for i in range(28)], True)
        for fila, (r, n, q) in enumerate(((112, 19, 1.), (86, 18, .9), (61, 15, .78))):
            for i in range(n):
                t = pi * (-.03 + 1.06 * (i + (.5 if fila == 1 else 0)) / (n - 1 + (fila == 1))) 
                u, v = (cos(t), sin(t)), (-sin(t), cos(t))
                y = -6 * fila - .8 * (i % 2)
                at = lambda k: (cx + u[0] * k, cz + u[1] * k)
                a, b = at(8), at(r - 6 * q)
                m['haste'].beam((a[0], y + .6, a[1]), (b[0], y + .6, b[1]), 1.5, .8, 6)
                disco('verde' if (i + fila) % 2 else 'claro', at(r * .62), u, v, r * .4, 11.5 * q, y, .1)
                disco('claro' if (i + fila) % 2 else 'verde', at(r - 2), u, v, 15 * q, 12 * q, y - 1.2, .16)
                disco('ouro', at(r - 3), u, v, 10.4 * q, 8.6 * q, y - 3.2)
                disco('mar', at(r - 4), u, v, 7.4 * q, 6.2 * q, y - 4.8)
                disco('noite', at(r - 5.4), u, v, 4.4 * q, 4 * q, y - 6.2)
        for n, mat in dict(haste=dict(color='#ffe08a', rough=.5), verde=dict(color='#12a06a', rough=.35, metal=.2), claro=dict(color='#4fd07e', rough=.35, metal=.15), ouro=dict(color='#ffb52e', rough=.3, metal=.3),
                           mar=dict(color='#18c4d8', rough=.25), noite=dict(color='#2a2f9e', rough=.2)).items():
            m[n].make(n, material(n, **mat))
    else:
        k = Clay()
        AZUL, FUNDO, CEU = '#1f5fe0', '#1a3fae', '#35a0f0'
        P = lambda x, y, z: (cx + x, y, z)
        k.ball(P(0, -26, 43), (21, 19, 24), AZUL, 0)                  # peito
        k.tube([P(1, -30, 52), P(6, -34, 72), P(-3, -35, 92), P(-1, -36, 108)], (14, 9.4, 7, 6.6), AZUL, 8, CEU)
        k.ball(P(-3, -37, 112), (9, 8.4, 8.4), CEU, 3)
        k.cone(P(-9, -40, 111), P(-20, -41, 108), 3.6, .8, '#ffc23a', .6)
        k.ball(P(-7.2, -44.4, 113.4), (3.2, 1.6, 2.6), '#ffffff', .3)
        k.ball(P(-8, -45.8, 113.4), (1.8, 1., 1.8), '#1a1440', .1)
        for i in range(5):                                           # coroa de peninhas
            t = radians(62 + i * 15)
            a, b = P(-1 + 5 * cos(t), -36, 112 + 6 * sin(t)), P(-1 + 22 * cos(t), -36, 112 + 23 * sin(t))
            k.cone(a, b, .9, .7, FUNDO, .3)
            k.ball(b, 2.7, '#ffc23a' if i % 2 else '#2ed0e0', .3)
        for s in (-1, 1):                                            # asas e pés
            k.ball(P(s * 17, -22, 42), (9, 15, 19), '#c98a3a', 1.5)
            for j in range(3):
                k.tube([P(s * (19 + j), -30 + j * 5, 54 - j * 4), P(s * (22 + j), -32 + j * 5, 40 - j * 4), P(s * (17 + j), -30 + j * 5, 25 - j * 3)], (2.2, 3, 1.6), '#ffe0a0' if j % 2 else '#a8642a', .5)
            k.cone(P(s * 7, -26, 24), P(s * 8, -27, 4), 2.3, 1.8, '#ff9d2e', 1)
            for q in (-1, 0, 1):
                k.cone(P(s * 8, -27, 3.4), P(s * 8 + q * 5, -36, 1.8), 1.8, 1.1, '#ff9d2e', .6)
        for i in range(9):                                           # escamas claras do peito
            for j in range(3):
                t = -pi / 2 + (i - 4) * .27 + (j % 2) * .13
                k.ball(P(20.6 * cos(t), -26 + 18.8 * sin(t), 34 + j * 9), (2.6, 1.5, 2.6), CEU, .7)
        painted('pavao', *k.mesh(.75), rough=.25, coat=.45)
    ambient('#8fb0ff', '#ffd0b0', .7)
    light('SUN', (-300, -460, 420), (0, 0, 0), '#fff0d4', 2.5, .06)
    light('SUN', (420, -120, 160), (0, 0, 0), '#9fc0ff', 1.1, .06)
    shoot(path, (572, 424), (130, -600, 95), (130, 0, 95), ortho=260, samples=32)


def pavao_corpo(path):
    pavao(path, False)
