"""A luz do parque: o sol acabou de se pôr atrás do King. O clarão vem do meio do quadro, por trás, e desenha a beira das peças; o céu enche a sombra de violeta. Telhado e praça têm cada um a sua luz: a cor da luz soma com a da tinta, e a mesma luz quente deixaria o azul cinza e a pedra salmão."""
from oficina import *
from paleta import *


def poente(sombra=.75, clarao=1.6, espelho=1.):
    """Céu em degradê com um clarão no fundo da cena: um para a sombra e outro, com mais contraste, para o que o ouro e o verniz refletem."""
    w = bpy.data.worlds.new('ceu')
    bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    novo, liga = rede(t)
    at, sep = novo('TexCoord'), novo('SeparateXYZ')
    liga(at.outputs['Generated'], sep.inputs[0])
    altura = novo('MapRange')
    altura.inputs['From Min'].default_value = -1.
    liga(sep.outputs['Z'], altura.inputs[0])
    rumo = novo('VectorMath', operation='DOT_PRODUCT')                       # quanto o raio aponta para o poente
    rumo.inputs[1].default_value = tuple(Vector((0, 1, .10)).normalized())
    liga(at.outputs['Generated'], rumo.inputs[0])
    halo = novo('MapRange', interpolation_type='SMOOTHSTEP')
    halo.inputs['From Min'].default_value, halo.inputs['From Max'].default_value = .35, 1.
    liga(rumo.outputs['Value'], halo.inputs[0])
    pintado = [((OLHO - y) / LONGE, c) for y, c in CEU if y < OLHO] + [(1, '#2c2878')]      # o polido devolve o céu que está pintado: de cima para baixo, da linha dos olhos ao alto
    saidas = []
    for tons, quanto, sol_ in ((AMB_SOMBRA, sombra, clarao),
                               ([(-1, '#3a1c30'), (-.5, '#c88a4a'), (-.25, '#7a4038'), (-.06, '#c08a54')] + pintado, espelho, clarao * .25)):
        r = novo('ValToRGB')
        e = r.color_ramp.elements
        while len(e) < len(tons):
            e.new(.5)
        for k, (alt, cor) in enumerate(sorted(tons)):
            e[k].position, e[k].color = (alt + 1) / 2, (*lin(cor), 1)
        liga(altura.outputs[0], r.inputs[0])
        ceu, poe, soma, forca = novo('Background'), novo('Background'), novo('AddShader'), novo('Math', operation='MULTIPLY')
        liga(r.outputs[0], ceu.inputs['Color'])
        ceu.inputs['Strength'].default_value = quanto
        poe.inputs['Color'].default_value = (*lin(POENTE), 1)
        forca.inputs[1].default_value = sol_
        liga(halo.outputs[0], forca.inputs[0])
        liga(forca.outputs[0], poe.inputs['Strength'])
        liga(ceu.outputs[0], soma.inputs[0])
        liga(poe.outputs[0], soma.inputs[1])
        saidas.append(soma.outputs[0])
    raio, troca = novo('LightPath'), novo('MixShader')
    liga(raio.outputs['Is Glossy Ray'], troca.inputs[0])
    liga(saidas[0], troca.inputs[1])
    liga(saidas[1], troca.inputs[2])
    liga(troca.outputs[0], t.nodes['World Output'].inputs['Surface'])


def fim_de_tarde(chave=CHAVE, beira=BEIRA, ceu=CEU_FORCA):
    """O clarão mora no meio do quadro: por trás do King ele desenha a beira das peças, pela frente ilumina o castelo pela esquerda e o carrossel pela direita."""
    poente(ceu, 1.3, .95)
    sol(*LUZ_TELHA, 8, so_em='telha')
    sol(*LUZ_LAJE, 20, so_difusa=True, so_em='laje')
    for (x, y, z), cor, forca, tamanho in (((431, 330, 300), CONTRA, 2.2e6 * beira, 60), ((431, -165, 200), FRENTE, 4.6e6 * chave, 60)):
        d = bpy.data.lights.new('clarao', 'POINT')
        d.color, d.energy, d.shadow_soft_size = lin(cor), forca, tamanho
        ob = bpy.data.objects.new('clarao', d)
        ob.location = (x, y, U(z))
        ob.visible_glossy = False
        bpy.context.collection.objects.link(ob)
        if y < 0:                                                          # a praça fica fora do alcance: ela tem a luz dela e só devolve a cor das peças
            grupo = bpy.data.collections.new('alcance')
            for o in bpy.data.objects:
                if o.type == 'MESH' and not o.name.startswith(('laje', 'colina')):
                    grupo.objects.link(o)
            ob.light_linking.receiver_collection = grupo
