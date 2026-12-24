def pinheiro(path):
    """O pinheiro de Ano-Novo da Praça Vermelha: cinco saias de galhos com neve em cima, bolas, luzinhas e estrela de ouro."""
    from pathlib import Path
    import json
    reset()
    m = {n: Mesh() for n in ('verde', 'fundo', 'neve', 'ouro', 'vermelha', 'azul', 'tronco', 'luz')}
    n, dobras = 176, 11
    andares = [(1.95, .55, 2.35), (1.62, 1.55, 2.15), (1.28, 2.5, 1.95), (.93, 3.4, 1.7), (.58, 4.2, 1.5)]          # raio, altura da barra e tamanho de cada saia
    luzes = []
    for k, (r, z, h) in enumerate(andares):
        gira = k * .29
        onda = lambda a, q=1.: 1 + .1 * q * cos((a + gira) * dobras)                            # pontas de galho em volta da barra
        def saia(nome, de, ate, folga, barra):
            rows = []
            for i in range(9):
                t = de + (ate - de) * i / 8
                raio = r * (1 - t) ** .86 + .03
                for j in range(n):
                    a = tau * j / n
                    q = raio * onda(a, 1 - t) + folga
                    rows.append((q * cos(a), q * sin(a), z + h * t - .16 * (1 - t) ** 3 * (1 + cos((a + gira) * dobras)) + folga * .9 + (barra(a) if i == 0 else 0)))
            m[nome].add(rows, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(8) for j in range(n)], True)
        saia('verde', 0, 1, 0, lambda a: 0)
        m['fundo'].add([(r * onda(tau * j / n) * .98 * cos(tau * j / n), r * onda(tau * j / n) * .98 * sin(tau * j / n), z - .02 - .16 * (1 + cos((tau * j / n + gira) * dobras))) for j in range(n)] + [(0, 0, z + .5)], [(n, (j + 1) % n, j) for j in range(n)])
        saia('neve', (.15, .16, .17, .19, .42)[k], .97, .05, lambda a, s=k: -.1 - .07 * wave(a, 31 + s, 2, 7))
        for j in range(dobras):                                                                 # uma bola em cada ponta
            a = tau * j / dobras - gira
            c, s = cos(a), sin(a)
            if s < .35:
                q = r * 1.1
                m[('vermelha', 'ouro', 'azul')[(j + k) % 3]].ball((q * c, q * s, z - .42), .17, 20)
            b = a + pi / dobras
            c, s = cos(b), sin(b)
            if s < .1:
                t = .075
                q = r * (1 - t) ** .86 * (1 - .1 * (1 - t)) + .1
                p = (q * c, q * s, z + h * t)
                m['luz'].ball(p, .095, 14)
                luzes.append((p[0], p[2], (j + k) % 3))
    m['tronco'].beam((0, 0, -.3), (0, 0, .8), .3, .26, 16)
    topo = 6.05
    pts = [(q * sin(pi * i / 5), topo + q * cos(pi * i / 5)) for i, q in ((i, .5 if i % 2 == 0 else .22) for i in range(10))]
    for d in (-.17, .17):
        m['ouro'].add([(a, 0, b) for a, b in pts] + [(0, d, topo)], [(10, (i + 1) % 10, i) if d < 0 else (10, i, (i + 1) % 10) for i in range(10)])
    for nome, look in dict(verde=dict(color='#1f8a5c', rough=.6, mottle=.5, second='#0f6a58', scale=2.4), fundo=dict(color='#0d5648', rough=.8), neve=dict(color='#ffffff', rough=.6), ouro=GOLD, vermelha=dict(color='#e8202e', rough=.18),
                           azul=dict(color='#2f62e6', rough=.18), tronco=dict(color='#6a4030', rough=.8), luz=dict(color='#fff2c8', rough=.3, glow='#ffd884', power=.9)).items():
        m[nome].make(nome, material(nome, **look))
    ambient('#b9c4ff', '#ffc6d0', .75)
    light('SUN', (-420, -460, 420), (0, 0, 0), '#fff0dc', 2.3, .08)
    light('SUN', (420, -200, 160), (0, 0, 0), '#ff9fc8', .7, .08)
    wide, alto, meio = 4.9, 7.2, 3.1
    Path(path).with_suffix('.json').write_text(json.dumps([(round(.5 + x / wide, 4), round(.5 - (z - meio) / alto, 4), k) for x, z, k in luzes]))      # lugar de cada luz no recorte (0 a 1)
    shoot(path, (735, 1080), (0, -60, meio), (0, 0, meio), ortho=wide, samples=32)
