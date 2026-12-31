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


# As cúpulas giram no próprio eixo como exaustor eólico (dono, 25/12), na ordem em que a catedral as monta: nome, parte da volta em que o desenho se repete, para que lado e em quantos quadros.
GIRO = (('ouro', 1 / 6, 1, 10), ('vermelha', 1 / 7, 1, 22), ('azul', 1 / 7, -1, 22), ('verde', 1 / 10, 1, 12), ('laranja', 1 / 9, -1, 14), ('turquesa', 1 / 10, 1, 14), ('rosa', 1 / 11, -1, 12))


def giro(path):
    """A catedral apagada, quadro a quadro, só na faixa das cúpulas: a torre, a luz e a câmera ficam paradas."""
    import json
    from pathlib import Path
    from mathutils import Matrix
    global foto
    def filma(alvo, size, *a, **k):
        r = bpy.context.scene.render
        r.use_border, r.use_persistent_data = True, True
        r.border_min_x, r.border_max_x, r.border_min_y, r.border_max_y = 72 / 1160, 1088 / 1160, 1 - 716 / 1000, 1 - 52 / 1000
        for q in range(max(n for *_, n in GIRO)):
            for (x, y, ob), (_, parte, lado, n) in zip(CUPULAS, GIRO):
                ob.matrix_world = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(lado * tau * parte * (q % n) / n, 4, 'Z') @ Matrix.Translation((-x, -y, 0))
            onde = str(Path(path).with_name(f'{Path(path).stem}-{q:02d}.png'))
            if q == 0:
                shoot(onde, size, *a, **k)
            else:
                r.filepath = onde
                bpy.ops.render.render(write_still=True)
    foto = filma
    monument(path, False)
    foto = shoot
    Path(path).with_suffix('.json').write_text(json.dumps(GIRO))


def kremlin(path):
    """O Kremlin de verdade, ao longe, atrás da catedral: a muralha de ameias em rabo de andorinha de coluna a coluna, a torre Spasskaya com o relógio à direita e outra, mais baixa, à esquerda. Tons de fim de tarde, para não disputar com a catedral."""
    reset()
    looks = dict(tijolo=dict(color='#8c4c93', rough=.85, second='#7c4189', brick=(9, 4.2), joint='#a56aae'), claro=dict(color='#dcc6f2', rough=.7), verde=dict(color='#3f74b4', rough=.6), ouro=dict(color='#ffc65a', rough=.4, glow='#ff9a1a', power=.12),
                 escuro=dict(color='#2a2258', rough=.6), neve=dict(color='#ffffff', rough=.9, glow='#dfe6ff', power=.12), luz=dict(color='#ffb452', rough=.5, glow='#ffb03a', power=.8), rubi=dict(color='#ff2440', rough=.3, glow='#ff1a38', power=.75))
    m = {n: Mesh() for n in looks}
    arco = lambda w, h: [(-w, 0), (w, 0)] + [(w * cos(pi * i / 12), h - w + w * sin(pi * i / 12)) for i in range(13)]
    def chapa(nome, x, y, z, pontos):
        m[nome].add([(x + u, y, z + v) for u, v in pontos], [tuple(range(len(pontos)))])
    alto = U(404)                                                        # muralha
    m['tijolo'].box(-20, 883, 240, 262, U(500), alto)
    m['claro'].box(-20, 883, 237, 262, alto - 9, alto - 6)
    for k in range(45):
        x = -14 + 20 * k
        m['tijolo'].prism([(x - 6.5, alto), (x + 6.5, alto), (x + 6.5, alto + 17), (x + 4, alto + 17), (x, alto + 10), (x - 4, alto + 17), (x - 6.5, alto + 17)], 242, 254)
    m['neve'].box(-20, 883, 238, 262, alto - .6, alto + 1.8)
    def torre(x, pe, k, relogio):
        y, Z = 200, lambda h: U(pe) + h * k
        def bloco(nome, w, h0, h1, topo=1.):
            m[nome].box(x - w * k, x + w * k, y - w * k, y + w * k, Z(h0), Z(h1), topo)
        def pinaculo(u, w, h, tam):
            for s in (-1, 1):
                m['claro'].lathe([(2.6 * k, 0), (2.6 * k, tam * .5 * k), (3.6 * k, tam * .55 * k), (.1, tam * k)], x + s * u * k, y - w * k, 12, z=Z(h))
        bloco('tijolo', 38, -20, 128, .96)
        for h in (84, 104, 125):
            bloco('claro', 38.6, h, h + 3.4)
        for s in (-1, 1):
            m['tijolo'].box(x + s * 34 * k - 4 * k, x + s * 34 * k + 4 * k, y - 41 * k, y - 30 * k, Z(-20), Z(126))
            chapa('luz', x + s * 14 * k, y - 39 * k, Z(50), arco(4.4 * k, 20 * k))
        for i in range(9):                                               # renda de pedra branca no alto da base
            chapa('claro', x + (i - 4) * 8.6 * k, y - 38 * k, Z(128), arco(3.9 * k, 11 * k))
        pinaculo(36, 36, 128, 34)
        bloco('tijolo', 27, 128, 190)
        for s in (-1, 1):
            m['claro'].box(x + s * 25 * k - 2.4 * k, x + s * 25 * k + 2.4 * k, y - 29 * k, y - 20 * k, Z(128), Z(190))
        bloco('claro', 30, 188, 193)
        bloco('neve', 30, 193, 194.6)
        pinaculo(27, 27, 193, 24)
        f = y - 30 * k
        if relogio:
            for nome, r, d in (('ouro', 20, 0), ('escuro', 17.6, -.6)):
                chapa(nome, x, f + d, Z(161), [(r * k * cos(tau * i / 40), r * k * sin(tau * i / 40)) for i in range(40)])
            for i in range(12):
                a = tau * i / 12
                m['ouro'].beam((x + 12.4 * k * cos(a), f - 1, Z(161) + 12.4 * k * sin(a)), (x + 15.8 * k * cos(a), f - 1, Z(161) + 15.8 * k * sin(a)), 1.15 * k, 1.15 * k, 6)
            # os ponteiros são do jogo: eles andam (relogio, em vida.mjs)
        else:
            for s in (-1, 1):
                chapa('claro', x + s * 10 * k, f, Z(142), arco(7 * k, 36 * k))
                chapa('luz', x + s * 10 * k, f - .6, Z(144), arco(4.8 * k, 31 * k))
        oito = lambda nome, perfil: m[nome].lathe([(r * k, h * k) for r, h in perfil], x, y, 8, lambda a, h: 1., False, z=Z(0))
        oito('tijolo', [(19, 193), (19, 226)])
        for i in range(8):
            a = tau * (i + .5) / 8
            if sin(a) < 0:
                c, s, r = cos(a), sin(a), 19 * cos(pi / 8) * k + .5
                for nome, w, h, d in (('claro', 5.8, 27, 0), ('luz', 3.8, 23, .6)):
                    pts = arco(w * k, h * k)
                    m[nome].add([(x + (r + d) * c - u * s, y + (r + d) * s + u * c, Z(196) + v) for u, v in pts], [tuple(range(len(pts)))])
        oito('claro', [(19, 224), (22.6, 226), (22.6, 230), (19, 231)])
        oito('verde', [(21, 230), (14.6, 250), (4, 286), (3.4, 288)])
        for i in range(8):
            a = tau * i / 8
            m['ouro'].beam((x + 21 * k * cos(a), y + 21 * k * sin(a), Z(230)), (x + 4 * k * cos(a), y + 4 * k * sin(a), Z(286)), .8 * k, .6 * k, 6)
        m['ouro'].lathe([(4 * k, 0), (5 * k, 2 * k), (2 * k, 5 * k), (1.6 * k, 12 * k)], x, y, 16, z=Z(286))
        for nome, r, d in (('ouro', 17, 0), ('rubi', 13.6, -1.4)):        # a estrela de rubi
            m[nome].prism([(x + q * k * cos(pi / 2 + pi * i / 5), Z(308) + q * k * sin(pi / 2 + pi * i / 5)) for i in range(10) for q in (r if i % 2 == 0 else r * .42,)], y - 2 + d, y + 1)
    torre(761, 478, .9, True)
    torre(101, 478, .82, False)
    for nome, look in looks.items():
        m[nome].v and m[nome].make(nome, material(nome, **look))
    ambient('#b0b4ff', '#ffc0d8', .7)
    light('SUN', (-420, -520, 420), (0, 0, 0), '#ffe6d4', 1.9, .06)
    light('SUN', (420, -160, 200), (0, 0, 0), '#ff9ac8', .8, .06)
    shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=32)
