import json

U = lambda y: 1823 - y
AR = ('#3d3fb0', '#a8468c', .55)                                         # o céu da noite em cima e o clarão da cidade embaixo
LUZ = [((-260, -430, 330), '#9fb0ff', 1.1), ((120, -420, -300), '#ffb45a', 1.5)]      # o luar, de cima, e os refletores, do chão para cima
OURO = dict(color='#ffd152', rough=.3, metal=.6, glow='#ffa726', power=.34)
LAMPADA = dict(color='#fff3c4', glow='#ffcf5a', power=1.25)


def lava(tinta, z0, z1, alto, luz, forca, resto=0.):
    """Refletor no pé da parede: ela fica clara e quente embaixo e vai para o tom da noite em cima. Com resto, o que já brilha segue aceso até o alto, mudando de cor."""
    t = tinta.node_tree
    p = t.nodes['Principled BSDF']
    at, sep, sobe, cor, tom, brilho = (t.nodes.new('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'MapRange', 'Mix', 'Mix', 'MapRange'))
    for faixa, de, ate in ((sobe, 0., 1.), (brilho, forca, resto)):
        for nome, v in (('From Min', z0), ('From Max', z1), ('To Min', de), ('To Max', ate)):
            faixa.inputs[nome].default_value = v
        t.links.new(sep.outputs['Z'], faixa.inputs[0])
    for mistura, a, b in ((cor, p.inputs['Base Color'].default_value[:], srgb(alto)), (tom, srgb(luz), srgb(alto if resto else luz))):
        mistura.data_type = 'RGBA'
        mistura.inputs[6].default_value, mistura.inputs[7].default_value = a, b
        t.links.new(sobe.outputs[0], mistura.inputs[0])
    for a, b in ((at.outputs['Object'], sep.inputs[0]), (cor.outputs[2], p.inputs['Base Color']), (tom.outputs[2], p.inputs['Emission Color']), (brilho.outputs[0], p.inputs['Emission Strength'])):
        t.links.new(a, b)


def noturna(path, build, materials, suns=LUZ, sky=AR, samples=24):
    """Como flat, com as paredes lavadas por refletor: 'banho' é (pé, alto, cor lá em cima, luz, força)."""
    reset()
    m = {n: Mesh() for n in materials}
    build(m)
    for n, mat in materials.items():
        if m[n].v:
            jeito = {k: v for k, v in mat.items() if k != 'banho'}
            tinta = material(n, **jeito)
            if 'banho' in mat:
                lava(tinta, *mat['banho'])
            m[n].make(n, tinta)
    ambient(*sky)
    for at, color, power in suns:
        light('SUN', at, (0, 0, 0), color, power, .06)
    shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=samples)


def ogiva(w, nasce, c=.55, n=14):
    """Arco pontudo: contorno do pé esquerdo ao pé direito, em volta de x = 0."""
    R, t = w * (1 + c), math.acos(c / (1 + c))
    lado = [(-w * -c - R * cos(t * i / n), nasce + R * sin(t * i / n)) for i in range(n + 1)]
    return [(-w, 0.)] + lado + [(-x, z) for x, z in lado[-2::-1]] + [(w, 0.)]


def atlantis(path):
    """O hotel do arco, da Palm Jumeirah: duas torres iguais ligadas no alto por uma ponte, o arco pontudo aberto no meio, com o céu atrás, e as alas descendo em degraus. Grava o lugar das lâmpadas."""
    X, B = 172, U(466)                                                   # o meio e o chão, em pontos do quadro
    fio = []
    def cordao(m, pts, y, passo=8.6, r=1.7):
        """Lâmpadas espaçadas ao longo de uma linha."""
        falta, linha = 0., []
        for (xa, za), (xb, zb) in zip(pts, pts[1:]):
            d = math.hypot(xb - xa, zb - za)
            while falta <= d:
                linha.append((xa + (xb - xa) * falta / d, za + (zb - za) * falta / d))
                falta += passo
            falta -= d
        for x, z in linha:
            m['lampada'].ball((X + x, y, B + z), r, 10)
            fio.append((round(X + x, 1), round(U(B + z), 1)))
    def build(m):
        def bloco(nome, x0, x1, y0, y1, z0, z1, topo=1.):
            m[nome].box(X + min(x0, x1), X + max(x0, x1), y0, y1, B + z0, B + z1, topo)
        def fresta(cx, z0, z1, w, y, andar=13.):
            """Fileira de janelas de alto a baixo, acesa, com ponta em arco e moldura de ouro."""
            alto = z1 - z0 - w * 1.45
            arco = ogiva(w, alto, .55, 6)
            m['vidro'].prism([(X + cx + x, B + z0 + q) for x, q in arco][::-1], y - .8, y + 1)
            for (xa, za), (xb, zb) in zip(arco, arco[1:]):
                m['ouro'].beam((X + cx + xa, y - 1.4, B + z0 + za), (X + cx + xb, y - 1.4, B + z0 + zb), .95, .95, 6)
            z = andar
            while z < alto + 1:
                m['laje'].box(X + cx - w, X + cx + w, y - 1.5, y, B + z0 + z - 1., B + z0 + z + 1.)
                z += andar
        def cornija(x0, x1, y, z, luzes=True, h=5.):
            x0, x1 = min(x0, x1), max(x0, x1)
            bloco('ouro', x0 - 1.5, x1 + 1.5, y - 3, y + 30, z, z + h * .55)
            bloco('ouro', x0 - 3, x1 + 3, y - 4.6, y + 30, z + h * .55, z + h)
            if luzes:
                cordao(m, [(x0 + 1, z + h * .5), (x1 - 1, z + h * .5)], y - 5)
        def agulha(cx, y, z, h, r=2.2):
            """Ponta de ouro que nasce de uma bolinha."""
            m['ouro'].ball((X + cx, y, B + z + r * .8), r * 1.25, 12)
            m['ouro'].beam((X + cx, y, B + z + r), (X + cx, y, B + z + h), r * .75, .15, 8)
        def cupula(cx, y, z, r):
            """Cúpula de ponta, em gomos, com colar de ouro."""
            m['ouro'].lathe([(r * 1.02, 0), (r * 1.14, r * .08), (r * 1.14, r * .2), (r * .98, r * .26)], X + cx, y, 32, z=B + z)
            perfil = [(.96, .24), (1.02, .5), (1., .8), (.9, 1.1), (.7, 1.42), (.44, 1.72), (.2, 1.98), (.06, 2.16), (.01, 2.2)]
            m['turquesa'].lathe([(r * a, r * b) for a, b in perfil], X + cx, y, 48, lambda a, h: 1 + .05 * abs(sin(5 * a)), z=B + z)
            agulha(cx, y, z + r * 2.05, r * 1.15, r * .15)
        def corpo(nome, x0, x1, y, alto, xs, w, z0=13., pe=8.):
            """Um degrau do prédio: parede, base mais larga, pilastras nas pontas e as fileiras de janelas."""
            x0, x1 = min(x0, x1), max(x0, x1)
            bloco(nome, x0, x1, y, 34, 0, alto)
            bloco(nome, x0 - 1.4, x1 + 1.4, y - 2.4, 34, 0, pe)
            for x in (x0, x1 - 3.4):
                bloco(nome, x, x + 3.4, y - 2.2, y, 0, alto)
            for x in xs:
                fresta(x, z0, alto - 9, w, y)
        w, nasce, Y = 30, 100, -22
        for s in (-1, 1):
            corpo('torre', s * 36, s * 80, Y, 186, [s * (58 + d) for d in (-12.5, 0, 12.5)], 4.3)
            cornija(s * 36, s * 80, Y, 186)
            bloco('alto', s * 42, s * 74, Y + 5, 26, 191, 205)
            for d in (-9, 0, 9):
                arco = ogiva(2.6, 5.4, .55, 5)
                m['vidro'].prism([(X + s * 58 + d + x, B + 194 + q) for x, q in arco][::-1], Y + 4, Y + 6)
            bloco('ouro', s * 41, s * 75, Y + 3.4, 28, 204, 207)
            cupula(s * 58, 2, 207, 14.5)
            for x in (38.5, 77.5):
                agulha(s * x, Y + 4, 191, 13, 1.9)
            for nome, a, b, y, alto, xs in (('ala1', 80, 112, Y + 9, 142, (88.5, 102)), ('ala2', 112, 138, Y + 15, 104, (119, 131)), ('ala3', 138, 166, Y + 21, 68, (146, 158))):
                corpo(nome, s * a, s * b, y, alto, [s * x for x in xs], 3.9)
                cornija(s * a, s * b, y, alto)
                agulha(s * (b - 3), y + 4, alto + 5, 11, 1.8)
        # a ponte lá em cima e o arco aberto
        arco = ogiva(w, nasce, .7, 18)
        largo = ogiva(w + 6.4, nasce, .7, 18)
        for (xa, za), (xb, zb) in zip(arco[1:-1], arco[2:-1]):
            m['ponte'].add([(X + xa, Y + 2, B + za), (X + xb, Y + 2, B + zb), (X + xb, Y + 2, B + 196), (X + xa, Y + 2, B + 196)], [(0, 1, 2, 3)])
        for s in (-1, 1):                                                # e o canto entre a beira do arco e a torre
            m['ponte'].box(X + min(s * 28, s * 37), X + max(s * 28, s * 37), Y + 2.4, Y + 6, B + nasce - 6, B + 196)
        for (a, b), (e, f) in zip(zip(arco, arco[1:]), zip(largo, largo[1:])):      # a beira do arco, larga e acesa
            m['dentro'].add([(X + a[0], Y - 1, B + a[1]), (X + b[0], Y - 1, B + b[1]), (X + f[0], Y - 1, B + f[1]), (X + e[0], Y - 1, B + e[1])], [(0, 1, 2, 3)])
        for q, r in ((arco, 1.5), (largo, 1.7)):
            for a, b in zip(q, q[1:]):
                m['ouro'].beam((X + a[0], Y - 1.6, B + a[1]), (X + b[0], Y - 1.6, B + b[1]), r, r, 8)
        cordao(m, [((a[0] + e[0]) / 2, (a[1] + e[1]) / 2) for a, e in zip(arco, largo)], Y - 3, 8.2, 2.3)
        cornija(-36, 36, Y + 1, 196)
        for d in (-19, 0, 19):
            q = ogiva(4.6, 11, .55, 7)
            m['vidro'].prism([(X + d + x, B + 173 + z) for x, z in q][::-1], Y, Y + 3)
            for a, b in zip(q, q[1:]):
                m['ouro'].beam((X + d + a[0], Y - .4, B + 173 + a[1]), (X + d + b[0], Y - .4, B + 173 + b[1]), 1., 1., 6)
        # o frontão da ponte: ponta de arco com um sol no meio
        q = ogiva(20, 5, .7, 14)
        m['alto'].prism([(X + x, B + 201 + z) for x, z in q][::-1], Y + 3, 20)
        for a, b in zip(q[1:], q[2:-1]):
            m['ouro'].beam((X + a[0], Y + 2, B + 201 + a[1]), (X + b[0], Y + 2, B + 201 + b[1]), 1.7, 1.7, 8)
        for k in range(12):
            t = tau * k / 12
            m['ouro'].beam((X + 6 * cos(t), Y + 1.6, B + 216 + 6 * sin(t)), (X + 10 * cos(t), Y + 1.6, B + 216 + 10 * sin(t)), 1.1, .3, 6)
        m['turquesa'].prism([(X + 5 * cos(tau * k / 24), B + 216 + 5 * sin(tau * k / 24)) for k in range(24)], Y + .6, Y + 3)
        agulha(0, Y + 4, 201 + q[len(q) // 2][1] - 1, 15, 2.)
        for k in range(3):                                               # escadaria e tapete
            m['degrau'].box(X - 40 - 7 * k, X + 40 + 7 * k, Y - 10 - 8 * k, Y + 6, B - 3 * k - 3, B - 3 * k)
            m['tapete'].box(X - 8 - k, X + 8 + k, Y - 10.6 - 8 * k, Y + 6, B - 3 * k - 3, B - 3 * k + .4)
        # a entrada, embaixo do arco, com a cúpula de vidro
        bloco('sala', -30, 30, Y + 4, 30, 0, 38)
        cornija(-30, 30, Y + 4, 38)
        m['vidro'].lathe([(15 * cos(pi / 2 * k / 10), 13 * sin(pi / 2 * k / 10)) for k in range(10)] + [(.01, 13)], X, 6, 32, z=B + 43)
        for k in range(5):
            t = pi * (k + .5) / 5
            for a, b in ((i, i + 1) for i in range(8)):
                p = lambda i: (X + 15.3 * cos(pi / 2 * i / 8) * cos(t), 6 - 15.3 * cos(pi / 2 * i / 8) * sin(t), B + 43 + 13.3 * sin(pi / 2 * i / 8))
                m['ouro'].beam(p(a), p(b), .7, .7, 6)
        agulha(0, 6, 55, 10, 1.6)
        for d, larg, alta in ((0, 9, 17), (-20.5, 5.4, 13), (20.5, 5.4, 13)):
            q = ogiva(larg, alta, .55, 8)
            m['porta'].prism([(X + d + x, B + z) for x, z in q][::-1], Y + 2.6, Y + 5)
            for a, b in zip(q, q[1:]):
                m['ouro'].beam((X + d + a[0], Y + 2, B + a[1]), (X + d + b[0], Y + 2, B + b[1]), 1.2, 1.2, 6)
    quente = lambda pe, topo, forca=.5: dict(color='#f0925a', rough=.65, banho=(B + pe, B + topo, '#8e3f7c', '#ff8a2a', forca))      # terracota acesa no pé, malva no alto
    noturna(path, build, dict(torre=quente(0, 196), ala1=quente(0, 158), ala2=quente(0, 122), ala3=quente(0, 86),
                              ponte=quente(120, 215, .35), alto=quente(180, 240), sala=quente(-20, 60),
                              dentro=dict(color='#ffb648', rough=.5, glow='#ff8f1f', power=.55), laje=dict(color='#c06a34', rough=.6), ouro=OURO, lampada=LAMPADA,
                              degrau=dict(color='#ffd9a0', rough=.5, glow='#ff9c34', power=.3), tapete=dict(color='#e8174a', rough=.6, glow='#d00a34', power=.35), vidro=dict(color='#fff0b4', rough=.4, banho=(B, B + 205, '#ffc45a', '#ffe083', 1.25, 1.)), porta=dict(color='#fff6cf', glow='#ffe28a', power=1.2), turquesa=dict(color='#25d3c6', rough=.22, glow='#0fa9ac', power=.42)))
    with open(str(path).replace('.png', '.json'), 'w') as f:
        json.dump(fio, f)


KHALIFA = (634, 470, 462)                                                # o meio, o pé e a altura do Burj, no quadro


def khalifa(path, forca=.4):
    """O Burj Khalifa: três asas de tubos em volta de um miolo, que recuam em espiral conforme sobem; filetes de luz em pé, de alto a baixo, faixas escuras nos andares de máquinas e a agulha."""
    X, B, H = KHALIFA[0], U(KHALIFA[1]), KHALIFA[2]
    faixas = [H * k for k in (.075, .185, .3, .42, .54, .655)]
    def build(m):
        def tubo(x, y, r, h, fios=(0,)):
            m['vidro'].lathe([(r, 0), (r, h - 3), (r * .93, h - 1.2), (r * .7, h), (.01, h + .3)], X + x, y, 32, z=B)
            for a in fios:                                               # filetes em pé, virados para quem olha
                u, v = sin(radians(a)), -cos(radians(a))
                m['luz'].beam((X + x + (r + .1) * u, y + (r + .1) * v, B + 2), (X + x + (r + .1) * u, y + (r + .1) * v, B + h - 5), 1.3, 1.3, 8)
            for z in faixas:
                if z < h - 9:
                    m['maquina'].lathe([(r + .2, z), (r + 1.5, z + .3), (r + 1.5, z + 5.2), (r + .2, z + 5.5)], X + x, y, 32, z=B)
            m['ouro'].lathe([(r + .2, h - 4.6), (r + 1.1, h - 4.1), (r + 1.1, h - 2.2), (r + .2, h - 1.8)], X + x, y, 32, z=B)
        for w in range(3):
            a = radians((-90, 30, 150)[w])
            for k in range(6):
                h = H * (.745 - .112 * k - .037 * ((w * 2 + k) % 3))
                q = 7 + 8.2 * k
                tubo(q * cos(a), q * sin(a), 7.2, h, (0,) if w else (-62, 0, 62))
        tubo(0, 0, 8.6, H * .785, (-50, 0, 50))
        for r, z0, z1 in ((6, .78, .83), (4.3, .825, .872), (2.8, .868, .915)):
            m['vidro'].lathe([(r, H * z0), (r, H * z1 - 1), (r * .8, H * z1)], X, 0, 24, z=B)
            m['ouro'].lathe([(r + .2, H * z1 - 3.6), (r + .8, H * z1 - 3), (r + .8, H * z1 - 1.6), (r + .2, H * z1 - 1.2)], X, 0, 24, z=B)
            for a in (-55, 0, 55):
                m['luz'].beam((X + (r + .1) * sin(radians(a)), -(r + .1) * cos(radians(a)), B + H * z0), (X + (r + .1) * sin(radians(a)), -(r + .1) * cos(radians(a)), B + H * z1 - 4), .5, .5, 6)
        m['aco'].beam((X, 0, B + H * .91), (X, 0, B + H), 1.7, .5, 10)
        m['ponta'].ball((X, 0, B + H), 2.2, 14)
        for r, h, y in ((64, 9, 4), (55, 15, 6)):                          # embasamento
            m['base'].lathe([(r, 0), (r, h - 1.6), (r - 2, h), (.1, h)], X, y, 64, z=B)
            m['ouro'].lathe([(r + .1, h - 3.6), (r + 1, h - 3.2), (r + 1, h - 1.4), (r + .1, h - 1)], X, y, 64, z=B)
        for k in range(15):
            a = radians(-84 + 12 * k)
            m['luz'].box(X + 64.4 * sin(a) - 1.7, X + 64.4 * sin(a) + 1.7, 4 - 64.4 * cos(a) - .8, 4 - 64.4 * cos(a) + .8, B + 1, B + 4.6)
    noturna(path, build, dict(vidro=dict(color='#5468f2', rough=.3, metal=.1, banho=(B, B + H * .8, '#3f7cff', '#5560ff', .42)), luz=dict(color='#ffc62a', rough=.5, banho=(B, B + H * .85, '#ffe49a', '#ffb000', forca * 2.4, forca * 1.8)), maquina=dict(color='#3a2f96', rough=.5),
                              aco=dict(color='#dfe8ff', rough=.3, metal=.3, glow='#a9bcff', power=.3), ouro=OURO, ponta=dict(color='#ff8a8a', glow='#ff3a3a', power=2.), base=dict(color='#ffc886', rough=.6, banho=(B, B + 16, '#e8925a', '#ff9c34', .6))), (((-320, -330, 170), '#c4d4ff', 1.7), ((260, -420, -240), '#ffb45a', .7)))


def khalifa_on(path):
    """O mesmo prédio com todos os filetes acesos: é o que a onda de luz mostra."""
    khalifa(path, 2.6)


VELA = (711, 470, 188)                                                   # o mastro, o pé e a altura da vela, no quadro


def vela(path):
    """O Burj Al Arab, de lado: o mastro reto, o arco branco de aço que abre como vela cheia, as três travas em diagonal, o vidro azul no meio, o heliponto e a ponta do mastro."""
    X, B, H = VELA[0], U(VELA[1]), VELA[2]
    barriga = lambda t: 64 * (1 - t ** 2.7) ** .92                        # quanto a vela abre, do pé (0) ao alto (1)
    def build(m):
        n = 44
        curva = [(barriga(k / n), H * k / n) for k in range(n + 1)]
        m['vidro'].prism([(X, B)] + [(X + x, B + z) for x, z in curva[:-1]] + [(X, B + H)], -6, 14)
        for z in range(13, H - 20, 12):                                  # janelas largas, em poucas fileiras
            fim, x = barriga(z / H) - 5, 6.
            while x + 7.4 < fim:
                m['andar'].box(X + x, X + x + 7.4, -7.2, -6, B + z - 2.4, B + z + 2.4)
                x += 10.8
        anel, roda = [], 12                                              # o arco de aço, numa peça só
        for k, (x, z) in enumerate(curva):
            (xa, za), (xb, zb) = curva[max(0, k - 1)], curva[min(n, k + 1)]
            d = math.hypot(xb - xa, zb - za)
            nx, nz = (zb - za) / d, -(xb - xa) / d
            anel += [(X + x + 2.8 * cos(tau * i / roda) * nx, -9 + 2.8 * sin(tau * i / roda), B + z + 2.8 * cos(tau * i / roda) * nz) for i in range(roda)]
        m['aco'].add(anel, [(k * roda + i, k * roda + (i + 1) % roda, (k + 1) * roda + (i + 1) % roda, (k + 1) * roda + i) for k in range(n) for i in range(roda)], True)
        niveis = [0, .3, .56, .78]
        for t0, t1 in zip(niveis, niveis[1:]):                           # travas: do mastro até o arco, subindo
            m['aco'].beam((X + 1, -9, B + H * t0 + 4), (X + barriga(t1), -9, B + H * t1), 1.7, 1.7, 8)
            m['aco'].beam((X, -9, B + H * t1), (X + barriga(t1), -9, B + H * t1), 1.2, 1.2, 8)
        m['aco'].beam((X, -4, B), (X, -4, B + H + 6), 3.1, 2.3, 14)
        m['aco'].beam((X, -4, B + H + 6), (X, -4, B + H + 34), 1.8, .4, 10)
        m['ponta'].ball((X, -4, B + H + 34), 1.7, 10)
        z = B + H * .8                                                   # o heliponto, de um lado, e o restaurante, do outro
        m['aco'].lathe([(2, -5), (9.5, 0), (9.5, 1.6), (.1, 1.8)], X - 11.5, -4, 28, z=z)
        m['ouro'].lathe([(9.6, .2), (10.4, .5), (10.4, 1.4), (9.6, 1.7)], X - 11.5, -4, 28, z=z)
        m['base'].box(X - 11, X + 73, -22, 22, B - 2, B + 7)
        m['ouro'].box(X - 12, X + 74, -23.5, 22, B + 6.2, B + 8.4)
        for i in range(8):
            m['andar'].box(X - 7 + i * 10, X - 2 + i * 10, -22.8, -21.6, B + .5, B + 4.6)
    noturna(path, build, dict(vidro=dict(color='#2f6bdc', rough=.25, glow='#1f55d0', power=.35), andar=dict(color='#fff0c0', glow='#ffd46a', power=.9), aco=dict(color='#ffffff', rough=.4, glow='#cfd8ff', power=.45), ouro=OURO, ponta=dict(color='#ff8a8a', glow='#ff3a3a', power=2.),
                              base=dict(color='#ffc886', rough=.6, glow='#ff9c34', power=.4)))


def predios(path):
    """A cidade lá atrás, em silhueta de um tom só com poucas janelas: torres de ponta em bico, em degraus e em curva, como as da Sheikh Zayed Road."""
    rnd = random.Random(5)
    P = U(472)
    def build(m):
        def janelas(x, w, h, quanto=.22):
            for i in range(max(2, int(w / 8))):
                for z in range(12, int(h) - 8, 11):
                    if rnd.random() < quanto:
                        u = x - w / 2 + (i + .5) * w / max(2, int(w / 8))
                        m['janela'].box(u - 1.5, u + 1.5, -31, -30, P + z, P + z + 4.6)
        m['fundo'].box(-30, 893, 30, 40, P - 4, P + 38)                  # as casas baixas fecham o pé, sem fresta entre um prédio e outro
        x = -24
        while x < 890:                                                   # a fileira de trás
            w, h = rnd.uniform(24, 46), rnd.uniform(66, 104)
            if x > 326:                                                  # atrás do hotel e dentro do arco dele, só o céu
                m['fundo'].box(x, x + w, 20, 30, P, P + h)
            x += w + rnd.uniform(-2, 7)
        for x, w, h, topo in ((346, 38, 104, 'reto'), (398, 30, 158, 'curva'), (446, 40, 118, 'reto'), (500, 32, 142, 'curva'),
                              (544, 34, 168, 'bico'), (582, 30, 138, 'bico2'), (688, 26, 124, 'curva'), (792, 32, 132, 'bico'), (826, 34, 112, 'reto')):
            a, b = x - w / 2, x + w / 2
            m['torre'].box(a, b, -30, 0, P, P + h * .8)
            if topo == 'bico':                                           # as Emirates Towers: topo cortado em bico, com agulha
                m['torre'].prism([(a, P + h * .8), (b, P + h * .8), (b, P + h * .84), (x + w * .1, P + h)], -30, 0)
                m['torre'].beam((x + w * .1, -15, P + h * .98), (x + w * .1, -15, P + h + 16), 1.1, .4, 6)
            elif topo == 'bico2':
                m['torre'].prism([(a, P + h * .8), (b, P + h * .8), (x - w * .1, P + h), (a, P + h * .84)], -30, 0)
                m['torre'].beam((x - w * .1, -15, P + h * .98), (x - w * .1, -15, P + h + 14), 1.1, .4, 6)
            elif topo == 'curva':
                m['torre'].prism([(a, P + h * .8)] + [(b - w * (1 - cos(pi / 2 * k / 10)) * 1., P + h * .8 + h * .2 * sin(pi / 2 * k / 10)) for k in range(11)], -30, 0)
            janelas(x, w * .86, h * .8)
    tom = lambda cor: dict(color=cor, rough=.9)
    flat(path, build, dict(fundo=tom('#4a2f9a'), torre=tom('#5a37a8'), janela=dict(color='#ffd9a0', glow='#ffbe6a', power=.75)), AR, (((0, -400, 260), '#b9a8ff', 1.),))


def palmeiras(path):
    """Tamareiras baixas em fila no passeio, com luzinhas enroladas no tronco: por serem pequenas, os prédios parecem enormes."""
    def build(m):
        for k, x in enumerate((104, 240, 574, 694, 791)):
            h, y = 52, 479
            palm(m['tronco'], m['folha'], x, -60, U(y), h, k + 3, lean=.04, fronds=15, wide=.86)
            for i in range(15):
                a, t = i * 1.25, i / 15
                q = h * (.056 - .024 * t)
                if sin(a) < .35:
                    m['lampada'].ball((x + q * cos(a), -60 - abs(q * sin(a)) - 1, U(y) + h * .9 * t + 2), 1.3, 8)
    noturna(path, build, dict(tronco=dict(color='#c98447', rough=.8, glow='#ff8a2a', power=.3), folha=dict(color='#4fce86', rough=.55, mottle=.5, second='#1f9a78', scale=.2, glow='#2f9a5a', power=.2), lampada=LAMPADA))


def frame(path):
    """Colunas de azul-noite com medalhões de fio de ouro, bem espaçados, arco de lóbulos nos cantos e um cordão de lâmpadas em toda a beira. Grava o lugar das lâmpadas."""
    reset()
    f = Frame('ouro', 'escuro', 'noite', 'lampada', 'turquesa')
    f.box('noite', -60, 46, 178, 1262, -60, -9)
    def estrela(cx, cy, R, z=-6, gema=.27):
        """Estrela árabe de oito pontas: dois quadrados cruzados em fio de ouro, outros dois dentro, e uma turquesa no meio."""
        for q, r in ((1., 1.3), (.62, 1.)):
            for t0 in (0, pi / 4):
                p = [(cx + R * q * cos(t0 + pi / 4 + pi / 2 * i), cy + R * q * sin(t0 + pi / 4 + pi / 2 * i)) for i in range(4)]
                for a, b in zip(p, p[1:] + p[:1]):
                    f.beam('ouro', (*a, z), (*b, z), r, r, 6)
        f.poly('turquesa', [(cx + R * gema * cos(tau * i / 8 + pi / 8), cy + R * gema * sin(tau * i / 8 + pi / 8)) for i in range(8)], z - 3, z + 4)
    PASSO, C = 78, 27                                                    # poucas estrelas e bem espaçadas: coluna calma
    for k in range(14):
        cy = 224 + k * PASSO
        estrela(C, cy, 16.5)
        if k < 13:
            f.poly('ouro', [(C + x, cy + PASSO / 2 + y) for x, y in ((0, -9), (4.6, 0), (0, 9), (-4.6, 0))], -9, -4)
    for x0, x1, z in ((-40, 2, 6), (45, 62, 8)):
        f.box('ouro', x0, x1, 178, 1262, -20, z)
    f.box('escuro', 49.5, 57.5, 186, 1256, 7, 9)
    fio = [(53.5, y) for y in range(1246, 196, -19)]
    f.box('ouro', -60, 70, 1258, 1342, -60, 16)
    f.box('escuro', -60, 64, 1274, 1310, 10, 18)
    for x in range(4, 64, 12):
        f.poly('ouro', [(x + 5 * cos(tau * i / 4), 1292 + 9 * sin(tau * i / 4)) for i in range(4)], 10, 21)
    f.box('ouro', -60, 74, 1252, 1262, -60, 24)
    f.box('ouro', -60, 74, 1322, 1331, -60, 24)
    f.box('ouro', -60, 70, 170, 186, -40, 20)                            # capitel, de onde nasce o arco
    f.box('ouro', -60, 74, 164, 172, -44, 26)
    # arco de lóbulos: sobe do capitel até o alto do quadro
    lobos = [(66, 164), (72, 128), (84, 94), (102, 62), (127, 33), (158, 8), (190, -14)]
    beira = [lobos[0]]
    for (xa, ya), (xb, yb) in zip(lobos, lobos[1:]):                     # cada lóbulo é meia-lua cavada no ouro
        mx, my, r = (xa + xb) / 2, (ya + yb) / 2, math.hypot(xb - xa, yb - ya) / 2
        a0 = math.atan2(ya - my, xa - mx)
        beira += [(mx + r * cos(a0 + pi * i / 12), my + r * sin(a0 + pi * i / 12) * 1.) for i in range(1, 13)]
    f.poly('noite', [(-60, 164), (-60, -40), (190, -40)] + beira[::-1], -30, 2)
    for (xa, ya), (xb, yb) in zip(beira, beira[1:]):
        f.beam('ouro', (xa, ya, 2), (xb, yb, 2), 4., 4., 14)
        f.ball('ouro', xb, yb, 2, 4.)
    for cx, cy, R in ((33, 112, 19), (58, 45, 22)):       # as mesmas estrelas nos cantos, soltas no azul
        estrela(cx, cy, R, 4)
    andado = 0.
    for (xa, ya), (xb, yb) in zip(beira, beira[1:]):                     # as lâmpadas seguem pela beira do arco
        andado += math.hypot(xb - xa, yb - ya)
        if andado > 15.5 and yb > -6:
            fio.append((xb - 9 * .75, yb - 9 * .6))
            andado = 0.
    for x, y in fio:
        f.ball('lampada', x, y, 12, 4.1)
    f.shoot(path, dict(ouro=dict(color='#ffcb45', rough=.3, metal=.6, glow='#ffa21e', power=.26), escuro=dict(color='#2a1258', rough=.5), noite=dict(color='#2b2a9c', rough=.45, mottle=.45, second='#1a1670', scale=.03, glow='#2a22a8', power=.22),
                       lampada=LAMPADA, turquesa=dict(color='#25d3c6', rough=.22, glow='#0fa9ac', power=.45)), sky=('#8f8cff', '#ffb468', .6), sun=('#ffe2b0', 1.5))
    with open(str(path).replace('.png', '.json'), 'w') as g:
        json.dump([(round(x, 1), round(y, 1)) for x, y in fio], g)
