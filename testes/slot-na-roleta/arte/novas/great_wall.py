import json

import numpy as np

# O que enfeita as torres da Muralha (pedido do dono, 25/12): nós chineses no lugar das janelas, lanternas acesas e leões guardiões nas casinhas e o panda.
# Tudo em metros, como a muralha: 1 m dá 5,5 pontos do quadro na torre da direita e 6 na da esquerda.
SEDA, DOURADO = '#ea1224', '#ffbe2e'


def fio(m, pontos, r, lados=8):
    """Cordão liso que passa pelos pontos."""
    for a, b in zip(pontos, pontos[1:]):
        m.beam(a, b, r, r, lados)


def franja(seda, ouro, x, y, z, r, alto):
    """Franja de seda pendurada numa cabeça dourada."""
    ouro.lathe([(.01, .5 * r), (r * .8, .4 * r), (r * .9, -.5 * r), (r * .7, -.7 * r)], x, y, 20, z=z)
    seda.lathe([(r * .62, -.6 * r), (r * .8, -alto * .3), (r * .98, -alto * .75), (r * 1.06, -alto), (.01, -alto)], x, y, 40, shape=lambda a, h: 1 + .1 * cos(9 * a), z=z)


def no_chines(seda, ouro, x, y, z, l, cauda):
    """Nó chinês na parede: prego dourado, cordão, losango de três fios trançados com um laço em cada ponta, conta e franja. z é o prego e l a largura."""
    p = l / 7.4                                                          # distância entre os fios do trançado
    r, alto, q = p * .37, p * .3, sqrt(.5)
    P = lambda a, b, d=0.: (x + a * p, y - d, z + (b - 4.7) * p)
    for i in (-1, 0, 1):
        for lado in (1, -1):                                             # os fios de um lado passam ora por cima, ora por baixo dos do outro
            t = [-1.55 + 3.1 * k / 24 for k in range(25)]
            fio(seda, [P(lado * q * (v - lado * i), q * (v + lado * i), lado * alto * cos(pi * (v - i))) for v in t], r)
    def laco(gira, pontos):
        c, s = cos(radians(gira)), sin(radians(gira))
        fio(seda, [P(a * c - b * s, a * s + b * c) for a, b, _ in curve([(*k, 0) for k in pontos], 9)], r)
    for gira, longe, gordo in ((0, 3.33, .82), (180, 3.33, .82), (90, 2.9, .62), (270, 2.7, .55)):
        laco(gira, [(1.77, .36), (2.45, gordo), (longe, 0), (2.45, -gordo), (1.77, -.36)])
    for gira in (45, 135, 225, 315):
        laco(gira, [(1.5, 0), (2.0, .42), (2.5, 0), (2.0, -.42), (1.5, 0)])
    fio(seda, [P(0, 2.8), P(0, 4.7)], r)
    ouro.ball(P(0, 4.75, .1), p * .62, 18)
    ouro.ball(P(0, -3.25), p * .72, 18)
    franja(seda, ouro, x, y, z - 8.75 * p, p * .82, cauda * p)


def lanterna(papel, seda, ouro, x, y, z, r):
    """Lanterna redonda de papel, com gomos, tampas douradas e franja. Devolve o meio dela."""
    fio(ouro, [(x, y, z), (x, y, z - .35 * r)], r * .07)
    c = z - 1.32 * r
    papel.lathe([(r * sin(pi * k / 20), .8 * r * -cos(pi * k / 20)) for k in range(2, 19)], x, y, 80, shape=lambda a, h: 1 - .09 * abs(cos(5 * a)) ** 6, z=c)
    for s in (-1, 1):
        ouro.lathe([(.01, s * .97 * r), (r * .43, s * .97 * r), (r * .47, s * .8 * r), (r * .4, s * .7 * r)], x, y, 32, z=c)
    franja(seda, ouro, x, y, c - 1.12 * r, r * .24, r * .85)
    return x, y, c


def aceso(nome, beira, meio, forca):
    """Papel iluminado por dentro: claro no meio, onde está a chama, e cheio de cor na beira."""
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    t, p = m.node_tree, m.node_tree.nodes['Principled BSDF']
    olho, faixa, mistura = (t.nodes.new('ShaderNode' + k) for k in ('LayerWeight', 'MapRange', 'Mix'))
    mistura.data_type = 'RGBA'
    mistura.inputs[6].default_value, mistura.inputs[7].default_value = srgb(meio), srgb(beira)
    faixa.inputs['From Min'].default_value, faixa.inputs['From Max'].default_value = 0., .42
    t.links.new(olho.outputs['Facing'], faixa.inputs[0])
    t.links.new(faixa.outputs[0], mistura.inputs[0])
    t.links.new(mistura.outputs[2], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = forca
    p.inputs['Base Color'].default_value, p.inputs['Roughness'].default_value = srgb(beira), .5
    return m


# Os caminhos chegam nas torres por portas (pedido do dono, 25/12): (meio, parede e chão, largura, altura), em metros.
PORTAS = (((-45.7, 489.6, 111.), 5., 6.2), ((52., 531.8, 126.2), 5.4, 7.4), ((24.4, 553.5, 142.4), 3.8, 6.))
# Da porta dos monges o caminho só desce: contorna a quina da torre do panda e entra no caminho grande logo abaixo da porta dela, sem volta
# (a volta em U que havia aqui não fazia sentido para o dono, 25/12). BOCA é o trecho em que o parapeito do caminho grande se abre para ele entrar.
VALE = ((24.4, 555, 142.4), (24.7, 550, 141.4), (26., 541, 137.3), (29.6, 529.6, 131.4), (35.8, 520.8, 126.2), (43.4, 514, 121.6), (50.5, 509.3, 118.7), (54, 507, 117.9))
BOCA, BEIRA = (505.2, 512.8), 51.                                        # de y a y, e o x em que os parapeitos do caminho que chega acabam


def porta(madeira, ouro, pedra, meio, l, h):
    """Porta vermelha de duas folhas, com pregos e argolas dourados, funda num arco de pedra clara."""
    x, y, z = meio
    def arco(m, alto, n=16):                                              # contorno anti-horário, visto de frente
        return [(x - m, z), (x + m, z)] + [(x + m * cos(pi * k / n), z + alto - m + m * sin(pi * k / n)) for k in range(n + 1)]
    fora, dentro = arco(l / 2 + .5, h + .5), arco(l / 2, h)
    n = len(fora)
    pedra.add([(a, y - f, b) for f in (.75, -1) for c in (fora, dentro) for a, b in c],
              [f for k in range(1, n) for j in [(k + 1) % n] for f in ((k, j, n + j, n + k), (2 * n + k, 2 * n + j, j, k), (n + k, n + j, 3 * n + j, 3 * n + k))])
    for s in (-1, 1):
        folha = [(x + max(.07, s * (a - x)) * s, b) for a, b in dentro]
        madeira.prism(folha, y - .12, y + 1)
        for u in (.4, .8):
            for v in (.12, .3, .66):
                ouro.ball((x + s * u * l / 2, y - .12, z + v * h), .23, 12)
        fio(ouro, [(x + s * (.62 + .34 * sin(tau * k / 12)), y - .3, z + .47 * h + .34 * cos(tau * k / 12)) for k in range(13)], .1, 6)


def caminho(pedra, laje, pontos, meia=3.5, grosso=.7, muro=1.2, ameia=2., passo=3.3, beira=1e9):
    """Caminho da muralha com o meio do chão nos pontos: piso claro entre dois parapeitos com ameias, sobre a parede que desce.
    Passando de x = beira ele já está dentro do outro caminho: segue só o chão."""
    p = np.array(curve(pontos, 12))
    d = np.gradient(p[:, :2], axis=0)
    lado = np.stack([-d[:, 1], d[:, 0]], 1) / np.linalg.norm(d, axis=1)[:, None]
    anda = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
    def em(s, w, z):
        c, n = (np.array([np.interp(s, anda, k) for k in q.T]) for q in (p, lado))
        return c[0] + n[0] * w, c[1] + n[1] * w, c[2] + z
    def fita(m, perfil, ate=1e9):                                        # varre o perfil (lado, altura) ao longo do caminho
        fatias = [s for s in anda if em(s, perfil[0][0], 0)[0] < ate]
        m.add([em(s, w, z) for s in fatias for w, z in perfil], [(k * 2, k * 2 + 1, k * 2 + 3, k * 2 + 2) for k in range(len(fatias) - 1)])
    fita(laje, ((meia - grosso, .04), (grosso - meia, .04)))
    for s in (-1, 1):
        fora, dentro = s * meia, s * (meia - grosso)
        fita(pedra, ((fora, -FUNDO), (fora, 0))[::s], beira + 2)         # a parede entra um pouco na do outro caminho: sem fresta na quina
        for a, b in (((fora, 0), (fora, muro)), ((fora, muro), (dentro, muro)), ((dentro, muro), (dentro, 0))):
            fita(pedra, (a, b)[::s], beira)
        for t in np.arange(.4, anda[-1] - passo * .56, passo):
            apertada = np.linalg.norm(np.subtract(em(t, dentro, 0), em(t + passo * .56, dentro, 0))) < passo * .4      # por dentro da curva elas se amontoavam
            if apertada or em(t + passo * .56, fora, 0)[0] > beira:
                continue
            pedra.add([em(q, w, z) for z in (muro, muro + ameia) for q, w in ((t, fora), (t + passo * .56, fora), (t + passo * .56, dentro), (t, dentro))],
                      [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7), (4, 5, 6, 7)])


def caminhos(pedra, laje, vermelho, dourado):
    muro = Mesh()
    caminho(muro, laje, VALE, meia=3.8, beira=BEIRA)
    tijolo = material('tijolo do caminho', '#f0cf9c', .8, second='#d9ae78', brick=(4.4, 1.9), joint='#a9794f')
    next(n for n in tijolo.node_tree.nodes if n.type == 'MATH').operation = 'SUBTRACT'      # a fiada corre por x - y: por x + y ela esticava nesta parede, que vai na diagonal
    muro.make('muro do caminho', tijolo)
    for p in PORTAS:
        porta(vermelho, dourado, laje, *p)


LEAO = dict(corpo='#ffc53a', juba='#c4431b', fundo='#7a1626', olho='#2a1420', fita='#e3142a', bola='#e3142a')      # juba cobre: separa a cabeça do telhado dourado


def leao(passo=1.):
    """Leão guardião sentado, 100 de altura, de frente (-y): juba em caracóis, focinho largo, fita com guizo e a pata em cima da bola."""
    k, t = Clay(), LEAO
    for s in (-1, 1):
        k.ball((s * 19, 10, 19), (14, 21, 19), t['corpo'], 3)            # coxas
        k.ball((s * 23, -13, 6), (9, 13, 6.5), t['corpo'], 2)
    k.cone((0, 9, 24), (0, -5, 54), 22, 19, t['corpo'], 4)
    for s, alto in ((-1, 0), (1, 17)):                                   # patas da frente; a da direita fica em cima da bola
        k.cone((s * 13, -10, 48), (s * 14, -24, 12 + alto), 9.5, 8.5, t['corpo'], 3)
        k.ball((s * 14, -30, 7.5 + alto), (10, 11.5, 7.5), t['corpo'], 2)
        for d in (-5.5, 0, 5.5):
            k.ball((s * 14 + d, -39.5 + abs(d) * .3, 5.5 + alto), (3.4, 3.6, 4.2), t['corpo'], 1)
    k.ball((14.5, -31, 10), 11.5, t['bola'], .2)
    for a in range(16):                                                  # fita em volta do peito, com o guizo
        g = tau * a / 16
        k.ball((21 * cos(g), -7 + 17 * sin(g), 47 + 1.5 * sin(g)), 4.6, t['fita'], 1)
    k.ball((0, -28, 42), 6.4, t['corpo'], .4)
    for anel, (raio, y, z, r, n) in enumerate(((26, -7, 71, 8.4, 13), (30, 4, 68, 8.8, 13), (22, 13, 72, 11, 9))):
        for a in range(n):
            g = tau * (a + .5 * anel) / n
            k.ball((raio * cos(g), y, z + raio * .94 * sin(g)), r, t['juba'], .8)
    k.ball((0, -12, 72), (22, 19, 20), t['corpo'], .6)                   # cara
    for s in (-1, 1):
        k.ball((s * 8.5, -31, 65.5), (9.5, 8, 7.5), t['corpo'], 1.5)
        a = radians(16 * s)
        k.ball((s * 10, -27.5, 82.8), (8.8, 6, 4.4), t['juba'], .8, turn=np.array([[cos(a), 0, sin(a)], [0, 1, 0], [-sin(a), 0, cos(a)]]))
        k.ball((s * 9, -29.4, 76), (5.6, 3.6, 5), '#fff8e6', .2)
        k.ball((s * 8.2, -32, 75.8), (3.9, 2.4, 4.2), t['olho'], .1)
        k.ball((s * 21, -12, 89), (6.5, 4.5, 7), t['corpo'], .8)
    k.ball((0, -36, 71), (6.4, 4.6, 4.6), t['juba'], .8)
    k.ball((0, -31, 57.4), (11, 6.5, 4.4), t['fundo'], .3)               # boca aberta
    k.ball((0, -28.5, 52.4), (10.5, 8, 4.2), t['corpo'], .8)
    k.tube([(0, 27, 16), (0, 37, 34), (0, 33, 52), (0, 39, 64)], (6, 8, 9, 3), t['juba'], 1.5)
    return k.mesh(passo)


def enfeites(torres, path):
    """Enfeita as torres (x, y, z, meia largura, altura) e guarda o meio de cada lanterna em pontos do quadro, para a luz que respira no jogo."""
    seda, ouro, papel = Mesh(), Mesh(), Mesh()
    quadro = lambda x, y, z: (round(431.5 + x * FOCO / y, 1), round(CEU - (z - ALTO) * FOCO / y, 1))
    v, f, cor = leao(float(os.environ.get('PASSO', 1.)))
    acesas = []
    for x, y, z, w, h in torres:
        for k in (-1, 0, 1):
            no_chines(seda, ouro, x + k * w * .56, y - w * .945 - .9, z + h - (4.9 if h > 30 else 1.1), w * .44, 5.2 if h > 30 else 3.4)
        for u, alto in ((-1.12, 13.9), (-.4, 10.9), (.4, 10.9), (1.12, 13.9)):      # uma em cada ponta do telhado e duas na frente da casinha
            c = lanterna(papel, seda, ouro, x + u * w, y - w * 1.13, z + h + alto, w * .17)
            acesas.append(quadro(*c))
            light('POINT', (c[0], c[1] + w * .2, c[2]), (0, 0, 0), '#ff8a3a', 300, .6)
        for s in (-1, 1):
            m, a = w * .0053, radians(-24 * s)                           # os dois olham um pouco para o meio da casinha
            p = v * [-s, 1, 1] * m
            p = np.stack([p[:, 0] * cos(a) - p[:, 1] * sin(a), p[:, 0] * sin(a) + p[:, 1] * cos(a), p[:, 2]], 1) + [x + s * w * .88, y - w * .84, z + h + 1.6]
            painted('leao', p, f[:, ::-1] if s > 0 else f, cor, rough=.3, coat=.4)
    seda.make('seda', material('seda', SEDA, .34, glow=SEDA, power=.1))
    ouro.make('ouro', material('ouro', DOURADO, .28, .45))
    papel.make('papel', aceso('papel', '#d80a0a', '#ff7a1c', .8))
    path.with_suffix('.json').write_text(json.dumps(dict(lanternas=acesas)))


# O panda: 100 de altura até o alto da cabeça, sentado de frente. Cada passo é (sobe, boca, mastiga, pisca): sobe leva o bambu do colo (0) à boca (1).
PASSOS = [(0, 0, 0, 0), (0, 0, 1, 0), (0, 0, 2, 0), (0, 0, 3, 0), (0, 0, 4, 0), (.16, 0, 0, 0), (.42, .2, 0, 0), (.7, .6, 0, 0), (.9, 1, 0, 0), (1, 1, 0, 0), (1, .25, 1, 0), (1, .6, 3, 0), (0, 0, 0, 1)]
RECORTE = (-42, 78, -5, 111)                                             # x0, x1, z0, z1 do que se fotografa


def panda_de_argila(sobe, boca, mastiga, pisca, passo=1.):
    """Urso panda sentado, com um bambu na pata. O bambu nunca sai da mão: vai do colo até a boca e volta."""
    k, branco, preto = Clay(), '#fffaf2', '#2b2631'
    k.ball((0, 0, 28), (28, 24, 27), branco)
    k.ball((0, 3, 50), (24.5, 18, 12), preto, 2)
    for s in (-1, 1):
        k.cone((s * 14, -8, 13), (s * 25, -32, 12), 11.5, 10.5, preto, 2)
        k.ball((s * 27, -39, 12.5), (10, 6, 11), preto, 1)
        k.ball((s * 27, -44.2, 10), (5, 1.8, 4), '#c9a3b4', .3)
        for d in (-5.4, 0, 5.4):
            k.ball((s * 27 + d, -44, 17.6 - abs(d) * .25), (1.9, 1.4, 1.9), '#c9a3b4', .2)
    gira = radians(5 * sobe + (0, -2.5, 0, 2.5, 0)[mastiga])             # a cabeça pende para o lado do bambu e balança ao mastigar
    desce = (0, 1.6, 2.6, 1.6, 0)[mastiga] + 1.5 * sobe
    def C(x, y, z):
        z -= 58
        return x * cos(gira) + z * sin(gira), y - 3 * sobe, 58 + z * cos(gira) - x * sin(gira) - desce
    k.ball(C(0, -4, 76), (29, 24, 23), branco, .5)
    for s in (-1, 1):
        k.ball(C(s * (14 + (1.6 if mastiga in (1, 2) and s < 0 or mastiga in (3, 4) and s > 0 else 0)), -15, 67), (13, 11.5, 10.5), branco, 5)
        k.ball(C(s * 21.5, 0, 95.5), (10, 6.5, 9.6), preto, .6)
        a = radians(-32 * s)
        k.ball(C(s * 12.4, -23.6, 76.5), (7.6, 4.8, 9.6), preto, .3, turn=np.array([[cos(a), 0, -sin(a)], [0, 1, 0], [sin(a), 0, cos(a)]]))
        if pisca:
            k.tube([C(s * 7.4, -28.4, 78), C(s * 11, -29, 76.4), C(s * 14.6, -28, 77.4)], (.8, 1, .8), '#efe6ee', .1, n=4)
        else:
            k.ball(C(s * 10.6 - .8, -28.2, 80), (1.9, 1.2, 2.1), '#ffffff', .1)
    k.ball(C(0, -25.5, 66.5), (11.5, 8, 8), branco, 2)
    k.ball(C(0, -33.4, 71), (5, 2.8, 3.4), preto, .4)
    if boca > .1:
        k.ball(C(0, -31.6, 61.8 - boca), (4.6, 4, 1.4 + 3 * boca), '#8e2338', .3)
    else:
        k.tube([C(-5, -32.6, 64.8), C(0, -34, 62.8), C(5, -32.6, 64.8)], (.9, 1, .9), preto, .2, n=5)
    t = sobe * sobe * (3 - 2 * sobe)
    treme = (0, .8, 0, -.8, 0)[mastiga] * sobe
    a, b = (Vector(p).lerp(Vector(q), t) for p, q in (((-7, -42, 37), (-3, -38.5, 60.5)), ((47, -36, 25), (49, -31, 47 + 3 * treme))))
    if mastiga and sobe == 1:
        a, b = a + Vector((-2.4, 0, .6)), b + Vector((-2.4, 0, 0))
    k.cone(a, b, 3.9, 3.5, '#69b935', 0)
    for q in (.2, .5, .8):
        n = a.lerp(b, q)
        k.ball(n, 4.7, '#b4e35c', .5)
    rumo = (b - a).normalized()
    for giro, longe, cor in ((58, 21, '#4fb541'), (18, 24, '#2f9a3b'), (-24, 23, '#5cc24a'), (-66, 19, '#2f9a3b')):
        g = radians(giro) + treme * .12
        d = Vector((rumo.x * cos(g) - rumo.z * sin(g), 0, rumo.x * sin(g) + rumo.z * cos(g)))
        k.tube([b - rumo * 2, b + d * longe * .5 + Vector((0, -2, 0)), b + d * longe], (1.4, 5, .7), cor, .4, flat=.45, n=6)
    mao = a.lerp(b, .47)
    k.tube([(22, -3, 49), Vector((33, -20, 30)).lerp(Vector((34, -20, 42)), t), mao + Vector((0, 1, -3))], (10, 9.4, 8.6), preto, 1.5, n=8)
    k.ball(mao + Vector((-.6, -2.5, -2)), (8.6, 7.4, 7.6), preto, 1.5)
    k.tube([(-22, -3, 49), (-31, -18, 33), (-17, -28, 27)], (10, 9.4, 8.6), preto, 1.5, n=8)
    return k.mesh(passo)


def panda(path):
    """Um PNG por passo: a mesma luz da muralha, visto de frente."""
    x0, x1, z0, z1 = RECORTE
    quais = os.environ.get('SO')
    for n, p in enumerate(PASSOS):
        if quais and str(n) not in quais.split(','):
            continue
        reset()
        painted('panda', *panda_de_argila(*p, passo=float(os.environ.get('PASSO', .8))), rough=.55, coat=.1)
        ambient('#a8dcff', '#ffe6cc', .75)
        light('SUN', (-240, -210, 190), (0, 0, 0), '#fff0d2', 2.9, .06)
        meio = ((x0 + x1) / 2, 0, (z0 + z1) / 2)
        shoot(path.with_name(f'{path.stem}-{n:02d}.png'), ((x1 - x0) * 4, (z1 - z0) * 4), (meio[0], -900, meio[2]), meio, ortho=x1 - x0, samples=20)
