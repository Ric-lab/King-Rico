from mathutils import Matrix

LONGE = 327, 1000, 262, 133, 104                                         # a segunda pirâmide: eixo, distância, pé, altura e meia largura
VIRA = 24                                                               # graus que a Esfinge vira para o lado do King
QUADRO = -78, 78, -20, 90                                                # recorte da foto dela (x0, x1, z0, z1), com o 0 embaixo das patas
PELE, OLHO, RISCO, CILIO, LABIO = '#f7c98c', '#ffe8bc', '#8a4e2c', '#b97a48', '#e2a070'      # o rosto é todo em tons da pele: nada de preto nem branco


def traco(p, pts, meio):
    """Quanto cada ponto (x, z) está dentro de um risco suave de meia grossura meio."""
    q, longe = np.array(curve([(*k, 0) for k in pts], 8))[:, :2], np.full(len(p), 1e9)
    for a, b in zip(q, q[1:]):
        d = b - a
        t = np.clip((p - a) @ d / max(d @ d, 1e-9), 0, 1)
        longe = np.minimum(longe, np.linalg.norm(p - a - t[:, None] * d, axis=1))
    return np.clip((meio - longe) / .3 + .5, 0, 1)


def esfinge(path):
    """A Esfinge da prévia, com o toucado de ouro e azul, a serpente e o colar verdes. Muda o rosto: olhos calmos e sobrancelha leve, em tons da pele."""
    from clay import Clay, painted
    reset()
    passo, gira = float(os.environ.get('PASSO', .3)), Matrix.Rotation(radians(VIRA), 4, 'Z')
    tudo = Clay()
    sphinx(tudo, 0, 0, 1823, 1.)
    corpo, c = Clay(), Clay()
    corpo.parts, c.parts = tudo.parts[:18], tudo.parts[18:]              # corpo e patas primeiro; do colar para cima a malha é mais fina
    v, f, tom = corpo.mesh(passo * 2)
    painted('corpo', v, f, tom, rough=.5, coat=.1, move=gira)
    for q in (-1, 1):
        c.ball((q * 5.7, -32.6, 61.3), (4.9, 4.2, 3), PELE, 1.3, cut=True)
        c.ball((q * 5.7, -26.5, 61.1), (4.2, 2.6, 2.7), OLHO, .2)
        c.tube([(q * 1.9, -28.6, 60.9), (q * 5.7, -29.6, 63.8), (q * 10, -26.2, 61)], [.45, .75, .5], PELE, .3)
        c.tube([(q * 2.8, -29, 67.4), (q * 6.6, -28.2, 68.4), (q * 11, -24.4, 66.4)], [.5, .8, .5], PELE, 1)
    c.tube([(-5, -27.8, 52.4), (-1.6, -30, 51.7), (0, -30.1, 51.3), (1.6, -30, 51.7), (5, -27.8, 52.4)], [.35, .85, .8, .85, .35], LABIO, .5)
    c.tube([(-3.8, -28.4, 50.9), (0, -29.9, 49.6), (3.8, -28.4, 50.9)], [.45, 1.05, .45], LABIO, .5)
    v, f, tom = c.mesh(passo)
    cor = {k: np.array(srgb(k)[:3]) for k in (GILT, LAPIS, RISCO, CILIO)}
    pinta = lambda tom, k, a: tom * (1 - a[:, None]) + cor[k] * a[:, None]
    x, z = np.abs(v[:, 0]), v[:, 2]
    ouro = (np.abs(tom - cor[GILT]).sum(1) < .02) & (z > 21) & (z < 83) & (v[:, 1] < 12)
    faixa = (z + .28 * np.minimum(x, 15) + .5 * np.maximum(x - 15, 0)) / 4.7 % 1      # as listras da prévia, sem o degrau entre o capuz e as abas
    tom = pinta(tom, LAPIS, np.clip((np.abs(faixa - .5) - .22) / .08, 0, 1) * ouro)
    p, rosto = np.stack([x, z], 1), (v[:, 1] < -22) & (z > 45) & (z < 72) & (x < 13.4)
    risco = lambda pts, meio, forca: traco(p, pts, meio) * rosto * forca
    dentro = np.clip(-np.maximum(np.hypot(x - 5.7, z - 57.4) - 6, np.hypot(x - 5.7, z - 64.8) - 6) / .3 + .5, 0, 1) * rosto
    tom = pinta(tom, RISCO, np.clip((2.1 - np.hypot(x - 5.6, z - 61.2)) / .3 + .5, 0, 1) * dentro * .9)
    for k, pts, meio, forca in ((RISCO, [(1.5, 60.8), (3.4, 62.6), (5.8, 63.5), (8.4, 62.6), (10.2, 61), (12, 60.6)], .6, .95), (CILIO, [(2.4, 60.2), (5.8, 58.8), (9.6, 60.3)], .3, .8),
                                (CILIO, [(2.8, 67.7), (6.6, 68.7), (11, 66.8)], .5, .8), (RISCO, [(0, 50.5), (2.4, 50.9), (5.4, 52.7)], .32, .7)):
        tom = pinta(tom, k, risco(pts, meio, forca))
    painted('cabeca', v, f, tom, rough=.5, coat=.1, move=gira)
    base, friso = Mesh(), Mesh()
    base.box(-41.3, 41.3, -85, 60, -76, 0)
    base.box(-44, 44, -89, 60, -5.4, 0)
    friso.box(-44.4, 44.4, -90, 60, -3.7, -2)
    base.make('base', material('base', '#ffcf8e', .8, second='#eeb06a', brick=(10.7, 5.3), joint='#c98648'), gira)
    friso.make('friso', material('friso', '#ffd447', .25, .6, '#ffb01f', .55), gira)
    ambient('#8f86f0', '#ff9a70', .5)
    light('SUN', (-520, -420, 300), (0, 0, 0), '#ffdca0', 3.1, .04)
    light('SUN', (420, -260, 200), (0, 0, 0), '#ff7fb4', .9, .06)
    x0, x1, z0, z1 = QUADRO
    k, alvo = 4 * float(os.environ.get('HI', 1.5)), ((x0 + x1) / 2, 0, (z0 + z1) / 2)
    shoot(path, (round((x1 - x0) * k), round((z1 - z0) * k)), (alvo[0], -900, alvo[2]), alvo, ortho=x1 - x0, samples=40)
