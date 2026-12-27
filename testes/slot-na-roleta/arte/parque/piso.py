"""O piso do jogo em 3D: losangos de pedra polida, um tom quase igual ao outro, e os quatro anéis do picadeiro, no mesmo lugar do piso pintado das outras cenas (é a régua dos botões, do SPIN e do visor)."""
from oficina import *
from paleta import *

TOPO, HORIZONTE, PE = 900, 760, 1322                                      # onde o piso começa, a linha do horizonte dele e o pé dos pedestais (y do quadro)
E, ACHATA, MEIO = 400., 2.87, 1.2425                                       # tamanho da cena por medida do desenho, achatado dos anéis e distância do centro deles
ANEIS = ((.655, .0175), (.90, .009), (1.12, .008), (1.36, .008))
CHAO = U(HORIZONTE) - 1000 / W * E
X = lambda u: W / 2 + u * E
Y = lambda v: (v / ACHATA + MEIO) * E - W                                    # a câmera fica em y = -W, com foco de W pontos
LADO = .34


def losangos():
    """Cada losango é uma placa com a beira chanfrada; os dois tons se alternam e cada placa varia um nada."""
    m, s = Malha(), np.random.default_rng(5)
    escuro, claro = lin(PISO_ESCURO), lin(PISO_CLARO)
    junta, chanfro = .0042, .0062
    for p in range(-60, 70):
        for q in range(-60, 70):
            c = np.array([(p + .5 + q + .5) / 2 * LADO, (p - q) / 2 * LADO / .72])
            longe = c[1] / ACHATA + MEIO
            if not .55 < longe < 7.6 or abs(c[0]) > longe * .5 + .5:
                continue
            cantos = np.array([(-.5 * LADO, 0), (0, -.5 * LADO / .72), (.5 * LADO, 0), (0, .5 * LADO / .72)])
            def anel(d, z):
                k = 1 - d / (.5 * LADO * .81)
                return [(X(c[0] + a * k), Y(c[1] + b * k), CHAO + z) for a, b in cantos]
            tom = (claro if (p + q) % 2 else escuro) * s.uniform(.95, 1.05)
            pts = anel(junta, -1.6) + anel(junta, -.55) + anel(junta + chanfro, 0)
            m.soma(pts, [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [(4 + i, 4 + (i + 1) % 4, 8 + (i + 1) % 4, 8 + i) for i in range(4)] + [(8, 9, 10, 11)], None, tom)
    mat = tinta('pedra_do_piso', '#ffffff', aspero=.17, verniz=.5, quina=0, manchas=.0)
    t = mat.node_tree
    novo, liga = rede(t)
    p = t.nodes['Principled BSDF']
    tom, at, r = novo('VertexColor', layer_name='tom'), novo('TexCoord'), novo('TexNoise')      # um claro e escuro largo por cima das placas, para o piso não parecer impresso
    liga(at.outputs['Object'], r.inputs['Vector'])
    r.inputs['Scale'].default_value, r.inputs['Detail'].default_value, r.inputs['Distortion'].default_value = .016, 5, .6
    nuvem = novo('MapRange')
    for k, v in (('From Min', .3), ('From Max', .7), ('To Min', .78), ('To Max', 1.28)):
        nuvem.inputs[k].default_value = v
    liga(r.outputs[0], nuvem.inputs[0])
    vezes = novo('VectorMath', operation='SCALE')
    liga(tom.outputs['Color'], vezes.inputs[0])
    liga(nuvem.outputs[0], vezes.inputs['Scale'])
    liga(vezes.outputs[0], p.inputs['Base Color'])
    m.poe('pedra_do_piso', mat)
    b = Malha()
    b.folha([[(X(u), Y(v), CHAO - 1.5) for u in (-4.5, 4.5)] for v in (-1.8, 20)])
    b.poe('junta_do_piso', tinta('junta_do_piso', PISO_JUNTA, aspero=.5, quina=0))


def ouro():
    m = Malha()
    for raio, meia in ANEIS:                                              # anéis: fita boleada com um friso de cada lado
        k = meia / .0175
        perfil = [(-1.16, -.5), (-1.12, .7), (-1., 1.2), (-.88, .7), (-.8, .5), (-.62, 1.9), (-.3, 2.9), (0, 3.2), (.3, 2.9), (.62, 1.9), (.8, .5), (.88, .7), (1., 1.2), (1.12, .7), (1.16, -.5)]
        n = 720
        g = [[(X((raio + o * meia) * cos(a)), Y((raio + o * meia) * sin(a)), CHAO + h * max(k, .55)) for a in np.linspace(0, tau, n + 1)[:-1]] for o, h in perfil]
        m.folha(g, volta=True)
    m.caixa(-900, W + 900, Y((1000 / (TOPO - HORIZONTE) - MEIO) * ACHATA) - 6, Y((1000 / (TOPO - HORIZONTE) - MEIO) * ACHATA) + 60, CHAO - 4, CHAO + 26)      # a soleira de ouro que fecha o piso lá atrás
    m.poe('ouro_do_piso', tinta('ouro_do_piso', **dict(OURO, quina=.25, alcance=4)))


def cartaz(arquivo, q):
    """A moldura já fotografada, em pé no piso, só para ele refletir as colunas e receber a sombra delas."""
    a = np.load(arquivo).astype('f4')
    h, w = a.shape[:2]
    im = bpy.data.images.new('moldura', w, h, alpha=True, float_buffer=True)
    im.colorspace_settings.name, im.alpha_mode = 'Non-Color', 'CHANNEL_PACKED'
    im.pixels.foreach_set(a[::-1].ravel())
    longe = 1000 / (PE - HORIZONTE) * E
    k = longe / W
    m = Malha()
    x0, x1, y0, y1 = 0, w / q, 0, PE
    P = lambda x, y: (W / 2 + (x - W / 2) * k, longe - W, U(HORIZONTE) + (HORIZONTE - y) * k)
    m.soma([P(x0, y1), P(x1, y1), P(x1, y0), P(x0, y0)], [(0, 1, 2, 3)], [(0, 1 - PE * q / h), (1, 1 - PE * q / h), (1, 1), (0, 1)])
    mat = bpy.data.materials.new('cartaz')
    mat.use_nodes = True
    t = mat.node_tree
    novo, liga = rede(t)
    t.nodes.remove(t.nodes['Principled BSDF'])
    im_, luz, nada, junta, uv = novo('TexImage'), novo('Emission'), novo('BsdfTransparent'), novo('AddShader'), novo('UVMap')
    im_.image, im_.extension = im, 'CLIP'
    liga(uv.outputs[0], im_.inputs[0])
    liga(im_.outputs['Color'], luz.inputs['Color'])                          # a cor já vem multiplicada pela transparência
    resto = novo('Math', operation='SUBTRACT')
    resto.inputs[0].default_value = 1.
    liga(im_.outputs['Alpha'], resto.inputs[1])
    liga(resto.outputs[0], nada.inputs['Color'])
    liga(luz.outputs[0], junta.inputs[0])
    liga(nada.outputs[0], junta.inputs[1])
    liga(junta.outputs[0], t.nodes['Material Output'].inputs['Surface'])
    ob = m.poe('cartaz', mat)
    ob.visible_camera = ob.visible_diffuse = False


def luz():
    ambiente([(-1, '#3a2060'), (0, '#b090c0'), (.3, '#8070c8'), (1, '#4a48a8')],
             [(-1, '#1a0c28'), (0, '#e0a898'), (.10, '#b080b4'), (.28, '#6a54b4'), (.6, '#40389a'), (1, '#241f70')], .5, .7)
    refletor = (W / 2, Y(-.2), CHAO + 900), (W / 2, Y(.05), CHAO), '#fff0e0'
    foco(*refletor, 4.8e7, 90, 34, 1.).visible_glossy = False                # o refletor do picadeiro clareia a pedra; o espelho dele é fraco, senão vira risco branco no chanfro
    foco(*refletor, 1.4e6, 160, 62, 1.).visible_diffuse = False
    sol((-.45, -.35, .85), '#fff0de', .8, 8, so_difusa=True)
    sol((-.35, -.5, .8), '#fff4e4', 1.3, 26, so_reflexo=True, so_em='ouro')   # brilho no ouro, sem se espelhar na pedra


def ergue(moldura=None, q=1.):
    losangos()
    ouro()
    if moldura:
        cartaz(moldura, q)
    luz()


def fotografa(caminho, q, amostras, recorte=(0, TOPO - 6, W, H)):
    return foto(caminho, recorte, q, amostras, olho=HORIZONTE, longe=W)
