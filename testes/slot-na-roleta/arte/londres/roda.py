"""O London Eye visto de frente, em três dimensões: o que gira (aro, cabos e cabines) e o que fica parado (pernas e plataforma), de dia e aceso na chuva.

python roda.py saída [pontos por raio]        grava gira-dia, fixa-dia, gira-noite e fixa-noite em PNG com fundo transparente

Medidas do verdadeiro, com o raio do aro valendo 1: 32 cabines por fora do aro, aro em treliça, 64 cabos, pernas em A atrás da roda. As cabines e os cabos são
mais grossos que os de lá, para aparecerem no celular. A luz da parte que gira vem de quem olha: assim ela pode girar sem a sombra girar junto.
"""
import sys
from math import cos, pi, sin, tau
from pathlib import Path

import bpy
import numpy as np

CABINES, CHAO, MEIA = 32, -1.30, 1.30                                      # quantas cabines, onde está o chão e a metade da largura do retrato
em = lambda a, r, y=0.: np.array([r * sin(a), y, r * cos(a)])


def material(nome, cor, metal=.2, liso=.3, luz=0., cor_da_luz=None):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*cor, 1)
    p.inputs['Metallic'].default_value, p.inputs['Roughness'].default_value = metal, liso
    p.inputs['Emission Color'].default_value = (*(cor_da_luz or cor), 1)
    p.inputs['Emission Strength'].default_value = luz
    return m


def malha(nome, vertices, faces, mat, lisa=True):
    m = bpy.data.meshes.new(nome)
    m.from_pydata([tuple(v) for v in vertices], [], faces)
    m.polygons.foreach_set('use_smooth', [lisa] * len(m.polygons))
    o = bpy.data.objects.new(nome, m)
    o.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(o)
    return o


def tubos(nome, caminhos, mat, lados=10):
    """Uma malha só com vários tubos. Cada caminho é (pontos, raios, fechado)."""
    vs, fs = [], []
    for pontos, raios, fechado in caminhos:
        pontos = np.asarray(pontos, float)
        n, ini = len(pontos), len(vs)
        raios = np.broadcast_to(raios, n)
        frente = np.roll(pontos, -1, 0) - np.roll(pontos, 1, 0) if fechado else np.gradient(pontos, axis=0)
        for p, d, r in zip(pontos, frente, raios):
            d = d / np.linalg.norm(d)
            u = np.cross(d, (0, 1, 0) if abs(d[1]) < .9 else (1, 0, 0))
            u /= np.linalg.norm(u)
            v = np.cross(d, u)
            vs += [p + r * (cos(tau * k / lados) * u + sin(tau * k / lados) * v) for k in range(lados)]
        for i in range(n if fechado else n - 1):
            a, b = ini + i * lados, ini + (i + 1) % n * lados
            fs += [(a + k, a + (k + 1) % lados, b + (k + 1) % lados, b + k) for k in range(lados)]
        if not fechado:
            fs += [tuple(ini + k for k in range(lados)), tuple(ini + (n - 1) * lados + k for k in reversed(range(lados)))]
    return malha(nome, vs, fs, mat)


def bola(nome, centro, meias, mat):
    n, m = 28, 18
    vs = [np.add(centro, (meias[0] * sin(pi * j / m) * cos(tau * i / n), meias[1] * sin(pi * j / m) * sin(tau * i / n), meias[2] * cos(pi * j / m))) for j in range(m + 1) for i in range(n)]
    return malha(nome, vs, [(j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i) for j in range(m) for i in range(n)], mat)


def caixa(nome, x0, x1, y0, y1, z0, z1, mat):
    vs = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    return malha(nome, vs, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], mat, False)


def monta(noite):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    if noite:
        aco, cabo, no_meio = material('aco', (.20, .20, .36), .3, .35), material('cabo', (.55, .50, .62), .1, .5, .35, (1., .78, .62)), material('meio', (.5, .4, .3), .2, .3, .80, (1., .66, .26))
        vidro, aro_da_cabine = material('vidro', (.05, .03, .01), 0, .4, 1., (1., .52, .10)), material('anel', (.45, .36, .40), .2, .4, .22, (1., .5, .25))
    else:
        aco, cabo, no_meio = material('aco', (.40, .46, .59), .45, .25), material('cabo', (.30, .36, .48), .2, .45), material('meio', (.48, .55, .68), .5, .20)
        vidro, aro_da_cabine = material('vidro', (.04, .19, .47), 0, .12), material('anel', (.44, .50, .63), .3, .3)
    volta = np.linspace(0, tau, 257)[:-1]
    gira = [tubos('aro', [([em(a, 1., y) for a in volta], .0145, True) for y in (-.05, .05)] + [([em(a, .915) for a in volta], .0105, True)], aco)]
    passo = tau / 64
    zigue = [([em((k + v) * passo, .915), em((k + .5) * passo, 1., y)], .0052, False) for k in range(64) for v in (0, 1) for y in (-.05, .05)]
    zigue += [([em((k + .5) * passo, 1., -.05), em((k + .5) * passo, 1., .05)], .0052, False) for k in range(64)]
    gira.append(tubos('trelica', zigue, aco, 6))
    gira.append(tubos('cabos', [([em((k + (.9 if k % 4 < 2 else -.9)) * passo, .062, -.10 if k % 2 else .10), em(k * passo, .912)], .0027, False) for k in range(64)], cabo, 6))
    gira.append(tubos('cubo', [([(0, -.13, 0), (0, .13, 0)], .046, False)] + [([(0, y - .012, 0), (0, y + .012, 0)], .078, False) for y in (-.10, .10)], no_meio, 40))
    gira.append(bola('nariz', (0, -.13, 0), (.043, .035, .043), no_meio))
    for k in range(CABINES):
        a = k * tau / CABINES
        gira.append(bola(f'cabine{k}', em(a, 1.086), (.056, .105, .056), vidro))
        c, u, w = em(a, 1.086), em(a, 1.), em(a + pi / 2, 1.)
        gira.append(tubos(f'anel{k}', [([c + (0, y, 0) + .057 * (cos(t) * u + sin(t) * w) for t in np.linspace(0, tau, 33)[:-1]], .0068, True) for y in (-.05, .05)]
                          + [([em(a, 1., y), em(a, 1.03, y)], .012, False) for y in (-.05, .05)], aro_da_cabine, 8))
    t = np.linspace(0, 1, 24)
    fixa = [tubos('pernas', [([(s * (.03 + .33 * v), .20 + .12 * v, -.02 + (CHAO - .1) * v) for v in t], .028 + .030 * np.sin(pi * np.clip(t, 0, 1)) ** .8, False) for s in (-1, 1)], aco, 20),
            tubos('eixo', [([(0, .10, 0), (0, .30, 0)], .055, False), ([(-.075, .22, -.03), (.075, .22, -.03)], .040, False)], aco, 24),
            caixa('deque', -.78, .78, -.10, .25, CHAO + .045, CHAO + .075, aro_da_cabine), caixa('muro', -.78, .78, -.08, .25, CHAO - .1, CHAO + .045, aco),
            tubos('corrimao', [([(-.78, -.09, CHAO + .115), (.78, -.09, CHAO + .115)], .006, False)] + [([(x, -.09, CHAO + .07), (x, -.09, CHAO + .115)], .0045, False) for x in np.linspace(-.78, .78, 27)], aro_da_cabine, 6)]
    return gira, fixa


def luzes(noite, parado):
    mundo = bpy.data.worlds.new('ceu')
    bpy.context.scene.world = mundo
    mundo.use_nodes = True
    mundo.node_tree.nodes['Background'].inputs[0].default_value = (.30, .34, .60, 1) if noite else (.72, .82, 1., 1)
    mundo.node_tree.nodes['Background'].inputs[1].default_value = .28 if noite else .50

    def painel(onde, tamanho, forca, cor):
        l = bpy.data.lights.new('l', 'AREA')
        l.size, l.energy, l.color = tamanho, forca, cor
        o = bpy.data.objects.new('l', l)
        o.location = onde
        bpy.context.scene.collection.objects.link(o)
        alvo = -np.array(onde, float)
        from mathutils import Vector
        o.rotation_euler = Vector(alvo).to_track_quat('-Z', 'Y').to_euler()
    if noite:
        painel((0, -4, 0), 1.2, 26, (.85, .55, 1.))
        if parado:
            painel((0, -1.2, CHAO - .3), .8, 75, (1., .26, .70))
            painel((0, -1.5, .1), .7, 60, (.92, .50, .95))
    else:
        painel((0, -4.2, .15), 1.0, 108, (1., .98, .95))                    # um só, de quem olha: brilho no meio do tubo e beirada escura
        if not parado:
            painel((-1.9, -2.6, 2.3), 1.5, 150, (.90, .96, 1.))              # o brilho do céu no vidro das cabines
        if parado:
            painel((3.2, -1.6, .2), 1.4, 90, (1., .80, .50))               # o pôr do sol, do lado do King


def retrata(caminho, some, pontos):
    s = bpy.context.scene
    for o in s.objects:
        o.hide_render = o in some
    cam = bpy.data.cameras.new('c')
    cam.type, cam.ortho_scale = 'ORTHO', 2 * MEIA
    o = bpy.data.objects.new('c', cam)
    o.location, o.rotation_euler = (0, -6, 0), (pi / 2, 0, 0)
    s.collection.objects.link(o)
    s.camera = o
    s.render.engine, s.cycles.device, s.cycles.samples, s.cycles.use_denoising = 'CYCLES', 'CPU', 72, False
    s.cycles.use_adaptive_sampling = True
    s.render.film_transparent, s.view_settings.view_transform = True, 'Standard'
    s.render.resolution_x = s.render.resolution_y = round(2 * MEIA * pontos)
    s.render.image_settings.file_format, s.render.image_settings.color_mode, s.render.filepath = 'PNG', 'RGBA', str(caminho)
    bpy.ops.render.render(write_still=True)


if __name__ == '__main__':
    saida, pontos = Path(sys.argv[1]).resolve(), int(sys.argv[2]) if sys.argv[2:] else 420
    for nome in sys.argv[3:] or ('gira-dia', 'fixa-dia', 'gira-noite', 'fixa-noite'):
        noite, parado = 'noite' in nome, 'fixa' in nome
        gira, fixa = monta(noite)
        luzes(noite, parado)
        retrata(saida / f'{nome}.png', gira if parado else fixa, pontos)
