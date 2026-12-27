"""O chão do parque, pedra polida e lisa de coluna a coluna, e as colinas ao longe, na mesma câmera do castelo e do carrossel."""
from oficina import *

CHAO = U(472)


def laje(cor='#b3a0d0', junta='#9884bc'):
    """Lajes largas, com um rejunte que quase não se vê e um polido que devolve as luzes. Escurece para o lilás conforme chega perto: é o fundo do aro de ouro da roda."""
    from ceu import macio
    m = Malha()
    ys = np.concatenate([np.linspace(-2560, -1200, 60), np.linspace(-1180, 5200, 60)])
    xs = np.linspace(-3200, 4060, 90)
    perto = macio(470, 860, OLHO + (472 - OLHO) * LONGE / (LONGE + ys))[:, None]
    m.folha([[(x, y, CHAO) for x in xs] for y in ys], np.repeat(1 - perto * (1 - np.array([.40, .36, .62])), len(xs), 0), [(x - 431.5, y) for y in ys for x in xs])
    mat = tinta('laje', cor, aspero=.26, verniz=.2, quina=0)
    t = mat.node_tree
    novo, liga = rede(t)
    p = t.nodes['Principled BSDF']
    at, b = novo('UVMap'), novo('TexBrick', offset=0.)
    liga(at.outputs[0], b.inputs['Vector'])
    for k, v in (('Color1', (*lin(cor), 1)), ('Color2', (*lin(cor), 1)), ('Mortar', (*lin(junta), 1)), ('Scale', 1.), ('Brick Width', 27.), ('Row Height', 110.), ('Mortar Size', .26), ('Mortar Smooth', .6)):
        b.inputs[k].default_value = v
    tom, vezes = novo('VertexColor', layer_name='tom'), novo('Mix', data_type='RGBA', blend_type='MULTIPLY')
    vezes.inputs[0].default_value = 1.
    liga(b.outputs['Color'], vezes.inputs[6])
    liga(tom.outputs['Color'], vezes.inputs[7])
    liga(vezes.outputs[2], p.inputs['Base Color'])
    return m.poe('laje', mat)


def colinas():
    """Duas ondas de um tom só, escuras dos lados e baixas no meio, onde fica o clarão. É contra elas que os cavalos se destacam."""
    from ceu import macio
    for fundo, alto, base, perto, longe_, onda in ((5120, 62, 434, '#7a63ac', '#e6a9b0', 1.3), (4900, 44, 441, '#43347e', '#b07ca8', 4.4)):
        k = LONGE / (LONGE + fundo)
        m = Malha()
        xs = np.linspace(-60, W + 60, 160)
        lado = 1 - np.exp(-((xs - 431) / 225) ** 2)
        topo = base - alto * lado * (.86 + .14 * np.sin(xs / 47 + onda) + .06 * np.sin(xs / 19 + onda * 2)) - 4
        g, tons = [], []
        for t in np.linspace(0, 1, 7):
            y = topo + (452 - topo) * t
            g.append(np.stack([W / 2 + (xs - W / 2) / k, np.full_like(xs, fundo), U(OLHO) + (OLHO - y) / k], -1))
            cor = lin(perto)[None] * lado[:, None] ** .8 + lin(longe_)[None] * (1 - lado[:, None] ** .8)
            tons.append(cor * (1 + .55 * t))                                 # o pé some na bruma
        m.folha(np.array(g), np.array(tons).reshape(-1, 3))
        mat = bpy.data.materials.new('colina')
        mat.use_nodes = True
        t = mat.node_tree
        novo, liga = rede(t)
        t.nodes.remove(t.nodes['Principled BSDF'])
        cor, luz = novo('VertexColor', layer_name='tom'), novo('Emission')
        liga(cor.outputs[0], luz.inputs['Color'])
        liga(luz.outputs[0], t.nodes['Material Output'].inputs['Surface'])
        ob = m.poe('colina', mat)
        ob.visible_diffuse = ob.visible_shadow = False


def ergue():
    laje()
    colinas()
