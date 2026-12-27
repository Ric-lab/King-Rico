"""Duas nuvens compridas de volume para o céu do parque, com o clarão pegando nelas pela direita. Saem soltas, com transparência e sem cor: quem dá o tom é o céu, no lugar onde cada uma fica.

python nuvens.py pasta-de-saída [largura em pixels] [amostras] [números]
"""
import sys

from oficina import *

FORMAS = [dict(semente=11, larga=340, alta=44, n=30), dict(semente=31, larga=420, alta=34, n=34)]


def algodao(semente, larga, alta, n):
    s = np.random.default_rng(semente)
    m = Malha()
    for k in range(n):
        t = (k + .5) / n
        x = larga * (t - .5) * .84 + s.normal(0, larga * .02)
        corpo = sin(pi * t) ** .8
        r = alta * s.uniform(.26, .5) * (.45 + .75 * corpo)
        z = s.uniform(0, 1) ** 1.3 * alta * .62 * corpo
        m.bola((x, s.normal(0, alta * .30), z), r, 14, .92)
    for v in m.v:                                                          # o pé achatado, como nuvem de verdade
        v[:, 2] = np.where(v[:, 2] < 0, v[:, 2] * .22, v[:, 2])
    ob = m.poe('algodao', bpy.data.materials.new('nada'))
    refaz = ob.modifiers.new('refaz', 'REMESH')
    refaz.mode, refaz.voxel_size = 'VOXEL', alta / 26
    fofo = bpy.data.textures.new('fofo', 'CLOUDS')
    fofo.noise_scale, fofo.noise_depth = alta * .34, 3
    d = ob.modifiers.new('fofo', 'DISPLACE')
    d.texture, d.strength, d.mid_level = fofo, alta * .24, .45
    ob.location = (0, 0, 0)
    for v in ('camera', 'diffuse', 'glossy', 'transmission', 'volume_scatter', 'shadow'):       # escondida no quadro, mas viva para o volume nascer dela
        setattr(ob, 'visible_' + v, False)
    vol = bpy.data.objects.new('volume', bpy.data.volumes.new('volume'))
    bpy.context.collection.objects.link(vol)
    v = vol.modifiers.new('v', 'MESH_TO_VOLUME')
    v.object, v.density, v.interior_band_width = ob, 1., alta * .22
    v.resolution_mode, v.voxel_size = 'VOXEL_SIZE', alta / 46
    mat = bpy.data.materials.new('ar')
    mat.use_nodes = True
    t = mat.node_tree
    novo, liga = rede(t)
    t.nodes.remove(t.nodes['Principled BSDF'])
    p = novo('VolumePrincipled')
    p.inputs['Color'].default_value = (*lin('#f4f4f4'), 1)
    p.inputs['Density'].default_value, p.inputs['Anisotropy'].default_value = 14. / alta, .25
    liga(p.outputs[0], t.nodes['Material Output'].inputs['Volume'])
    vol.data.materials.append(mat)


def faz(k, saida, largura, amostras):
    limpa()
    f = FORMAS[k]
    algodao(**f)
    ambiente([(-1, '#a0a0a0'), (0, '#a8a8a8'), (1, '#c0c0c0')], [(-1, '#a0a0a0'), (1, '#c0c0c0')], 1.1, .5)
    sol((.80, -.35, .30), '#ffffff', 3.4, 25)                                # de lado e macio: o corpo inteiro aparece, e a beira da direita recebe o clarão
    s = bpy.context.scene
    s.cycles.volume_bounces, s.cycles.volume_step_rate, s.cycles.volume_max_steps = 5, 2., 256
    w, h = f['larga'] * 1.16, f['alta'] * 2.
    q = largura / w
    x0, y0 = -w / 2, H - f['alta'] * 1.35
    return foto(f'{saida}/nuvem{k}', (x0, y0, x0 + w, y0 + h), q, amostras, reta=True)


if __name__ == '__main__':
    saida, largura, amostras = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
    for k in [int(v) for v in sys.argv[4:]] or range(len(FORMAS)):
        a = faz(k, saida, largura, amostras)
        print(k, a.shape, float(a[..., 3].max()), flush=True)
