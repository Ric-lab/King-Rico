"""O chão do parque e a mureta azul de estrelas, na mesma câmera do castelo e do carrossel: um chão só, de coluna a coluna."""
from oficina import *

CHAO = U(472)
MURETA = 543                                                              # y do quadro onde a mureta encosta no chão
_X0, FRENTE, K = no_chao(0, MURETA)
TINTAS = dict(
    azul=dict(cor='#2a50e6', aspero=.25, verniz=.8, quina=.12, fresta='#1a1470', fundo=.6, alcance=2.5),
    ouro=dict(OURO, quina=.15, alcance=2),
    joia=dict(cor='#ffc93c', metal=.35, aspero=.25, verniz=.6, quina=.1, luz='#ffb020', forca=.12),
    base=dict(cor='#fff3e8', aspero=.4, verniz=.3, quina=.15, fresta='#b48ad6', fundo=.6, alcance=2.5))


def laje():
    """Lajotas claras e lisas em xadrez calmo, com rejunte fino de ouro velho e um polido que devolve as luzes."""
    m = Malha()
    ys = np.concatenate([np.linspace(-2560, -1200, 60), np.linspace(-1180, 5200, 60)])
    xs = np.linspace(-3200, 4060, 90)
    m.folha([[(x, y, CHAO) for x in xs] for y in ys], None, [(x - 431.5, y) for y in ys for x in xs])
    mat = tinta('laje', '#ffe8d2', aspero=.2, verniz=.35, quina=0)
    t = mat.node_tree
    novo, liga = rede(t)
    p = t.nodes['Principled BSDF']
    at, b, x = novo('UVMap'), novo('TexBrick', offset=0.), novo('TexChecker')
    liga(at.outputs[0], b.inputs['Vector'])
    larga, funda = 18., 64.
    for k, v in (('Color1', (1, 1, 1, 1)), ('Color2', (1, 1, 1, 1)), ('Mortar', (0, 0, 0, 1)), ('Scale', 1.), ('Brick Width', larga), ('Row Height', funda), ('Mortar Size', .22), ('Mortar Smooth', .3)):
        b.inputs[k].default_value = v
    escala = novo('VectorMath', operation='DIVIDE')
    escala.inputs[1].default_value = (larga, funda, 1)
    liga(at.outputs[0], escala.inputs[0])
    liga(escala.outputs[0], x.inputs['Vector'])
    x.inputs['Scale'].default_value = 1.
    x.inputs['Color1'].default_value, x.inputs['Color2'].default_value = (*lin('#ffe9d8'), 1), (*lin('#f8d3c4'), 1)
    junta = novo('Mix', data_type='RGBA')
    liga(b.outputs['Factor'], junta.inputs[0])
    liga(x.outputs['Color'], junta.inputs[6])
    junta.inputs[7].default_value = (*lin('#dc9a72'), 1)
    liga(junta.outputs[2], p.inputs['Base Color'])
    return m.poe('laje', mat)


def mureta(m):
    """Faixa de esmalte azul com estrelas de ouro em relevo, entre duas molduras de ouro."""
    e = 1 / K                                                             # um ponto do quadro, medido lá na frente
    lugar = lambda x, y: (W / 2 + (x - W / 2) * e, FRENTE, CHAO + (MURETA - y) * e)
    P0 = plano(0, FRENTE, CHAO)
    x0, x1 = lugar(-40, 0)[0], lugar(903, 0)[0]
    def regua(nome, perfil):
        m[nome].folha([[P0(x, v * e, d * e) for x in (x0, x1)] for v, d in perfil])
    regua('base', [(0, 3.5), (5.4, 3.5), (6, 2.6)])
    regua('ouro', [(5.6, 2), (6, 3.4), (7, 3.9), (8, 3.4), (8.6, 2.2), (8.6, 0)])
    regua('azul', [(8, 0), (30, 0)])
    regua('ouro', [(29, 0), (29.4, 1.6), (30.6, 2.2), (31.2, 3.8), (32.6, 5), (34.4, 5.2), (35.6, 4.2), (36, 2.6), (36, -14)])
    for x in range(26, W, 54):
        cx, _, cz = lugar(x, 524)
        P = plano(cx, FRENTE - .2 * e, cz)
        pontas = [((9.4 if i % 2 == 0 else 4.3) * e * sin(tau * i / 10), (9.4 if i % 2 == 0 else 4.3) * e * cos(tau * i / 10)) for i in range(10)]
        m['joia'].soma([P(0, 0, 3.2 * e)] + [P(a, b, 1. * e) for a, b in pontas] + [P(a, b, -.4 * e) for a, b in pontas], [(0, 1 + (i + 1) % 10, 1 + i) for i in range(10)] + [(1 + i, 1 + (i + 1) % 10, 11 + (i + 1) % 10, 11 + i) for i in range(10)])
        m['joia'].bola((lugar(x + 27, 524)[0], FRENTE - .6 * e, cz), 1.7 * e, 14)


def ergue():
    laje()
    m = Pecas()
    mureta(m)
    for nome, malha in m.items():
        malha.poe('pr_' + nome, tinta('pr_' + nome, **TINTAS[nome]))
