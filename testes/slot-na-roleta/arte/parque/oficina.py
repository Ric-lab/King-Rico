"""Ferramentas do Parque Real em 4K: malha com mapa de pedra e tom por ponto, materiais com quina macia e sombra de contato, luz e a câmera única da cena.

Tudo é medido em pontos do quadro (863 × 1823): x para a direita, y para o fundo e z para cima, com z = 1823 - y do quadro.
"""
from math import atan2, ceil, cos, pi, radians, sin, sqrt, tau
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

from revela import revela

W, H = 863, 1823
U = lambda y: H - y
OURO = dict(cor='#ffcb48', metal=1., aspero=.22, quina=.42, fresta='#d8761c', fundo=.55, alcance=5, luz='#ff9d1e', forca=.09)      # o mesmo ouro em tudo
OLHO, LONGE = 430, 2600                                                 # linha dos olhos de quem está na praça (y do quadro) e distância até o plano das peças


def lin(cor):
    c = np.array([int(cor.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], float) / 255
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


class Malha:
    """Muitas peças pequenas numa malha só, cada ponto com o lugar no mapa da pedra (uv) e um tom que multiplica a cor."""
    def __init__(self):
        self.v, self.f, self.uv, self.tom, self.n = [], [], [], [], 0

    def soma(self, pontos, faces, uv=None, tom=None):
        p = np.asarray(pontos, float).reshape(-1, 3)
        self.v.append(p)
        self.f += [tuple(self.n + i for i in f) for f in faces]
        self.uv.append(np.asarray(uv, float).reshape(-1, 2) if uv is not None else p[:, [0, 2]])
        t = np.ones((len(p), 3)) if tom is None else np.asarray(tom, float)
        self.tom.append(np.broadcast_to(t, (len(p), 3)))
        self.n += len(p)

    def caixa(self, x0, x1, y0, y1, z0, z1, topo=1., tom=None):
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        t = lambda a, c: c + (a - c) * topo
        p = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (t(x0, cx), t(y0, cy), z1), (t(x1, cx), t(y0, cy), z1), (t(x1, cx), t(y1, cy), z1), (t(x0, cx), t(y1, cy), z1)]
        faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        for k, f in enumerate(faces):                                   # cada face com os seus pontos: o mapa da pedra dobra a quina sem esticar
            q = [p[i] for i in f]
            self.soma(q, [(0, 1, 2, 3)], [(a[1], a[2]) if k in (3, 5) else (a[0], a[2]) if k > 1 else (a[0], a[1]) for a in q], tom)

    def gira(self, perfil, x=0., y=0., n=64, z=0., tom=None, forma=None):
        """Torneado: perfil é (raio, altura) de baixo para cima; a emenda do mapa fica nas costas."""
        perfil = np.asarray(perfil, float)
        a = np.linspace(0, tau, n + 1) + pi / 2
        r, h = perfil[:, :1], perfil[:, 1:]
        if forma is not None:
            r = r * forma(a[None], h)
        medio = max(1., float(perfil[:, 0].mean()))
        s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(perfil, axis=0).T))])[:, None]
        p = np.stack([x + r * np.cos(a), y + r * np.sin(a), z + h + 0 * a], -1).reshape(-1, 3)
        uv = np.stack([medio * a[None] + 0 * h, (h if np.ptp(perfil[:, 1]) > np.ptp(perfil[:, 0]) else s) + 0 * a], -1).reshape(-1, 2)
        m, k = n + 1, len(perfil)
        self.soma(p, [(i * m + j, i * m + j + 1, (i + 1) * m + j + 1, (i + 1) * m + j) for i in range(k - 1) for j in range(n)], uv, tom)

    def bola(self, c, r, n=20, achata=1., tom=None):
        k = max(4, n // 2)
        self.gira([(max(1e-3, r * sin(pi * i / k)), -r * achata * cos(pi * i / k)) for i in range(k + 1)], c[0], c[1], n, c[2], tom)

    def tubo(self, pontos, raio, n=10, tom=None, fecha=True):
        """Cordão que passa pelos pontos; raio é um número ou um por ponto."""
        p = np.asarray(pontos, float)
        d = np.gradient(p, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
        r = np.broadcast_to(np.asarray(raio, float), len(p))
        u = np.cross(d[0], (0, 1, 0) if abs(d[0][1]) < .9 else (1, 0, 0))
        aneis, a = [], np.arange(n) / n * tau
        for k in range(len(p)):
            u = u - d[k] * (u @ d[k])
            u /= np.linalg.norm(u) + 1e-9
            w = np.cross(d[k], u)
            aneis.append(p[k] + r[k] * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
        faces = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i) for k in range(len(p) - 1) for i in range(n)]
        if fecha:
            faces += [tuple(reversed(range(n))), tuple((len(p) - 1) * n + i for i in range(n))]
        self.soma(np.concatenate(aneis), faces, None, tom)

    def folha(self, grade, tom=None, uv=None, volta=False):
        """Superfície por uma grade (linhas, colunas, 3)."""
        g = np.asarray(grade, float)
        l, c = g.shape[:2]
        faces = [(i * c + j, i * c + (j + 1) % c, (i + 1) * c + (j + 1) % c, (i + 1) * c + j) for i in range(l - 1) for j in range(c if volta else c - 1)]
        self.soma(g.reshape(-1, 3), faces, uv, tom)

    def poe(self, nome, material, quebra=32.):
        if not self.n:
            return None
        malha = bpy.data.meshes.new(nome)
        malha.from_pydata(np.concatenate(self.v).tolist(), [], self.f)
        de = np.empty(len(malha.loops), 'i4')
        malha.loops.foreach_get('vertex_index', de)
        malha.uv_layers.new(name='pedra').data.foreach_set('uv', np.concatenate(self.uv)[de].astype('f4').ravel())
        tom = np.concatenate(self.tom)
        malha.color_attributes.new('tom', 'FLOAT_COLOR', 'POINT').data.foreach_set('color', np.concatenate([tom, np.ones((len(tom), 1))], 1).astype('f4').ravel())
        malha.polygons.foreach_set('use_smooth', [True] * len(malha.polygons))
        malha.update()
        malha.set_sharp_from_angle(angle=radians(quebra))
        malha.materials.append(material)
        ob = bpy.data.objects.new(nome, malha)
        bpy.context.collection.objects.link(ob)
        return ob


class Pecas(dict):
    """Uma malha por material, criada quando alguém pede."""
    def __missing__(self, nome):
        self[nome] = Malha()
        return self[nome]

    def poe(self, tintas):
        for nome, malha in self.items():
            malha.poe(nome, tinta(nome, **tintas[nome]))


def plano(x, y, z):
    """Parede de frente: P(u, v, d) = direita, para cima e para fora."""
    return lambda u, v, d: (x + u, y - d, z + v)


def cilindro(x, y, r, ang=-pi / 2, z=0.):
    """Parede redonda: u acompanha a curva."""
    return lambda u, v, d: (x + (r + d) * cos(ang + u / r), y + (r + d) * sin(ang + u / r), z + v)


def bloco(m, P, u0, u1, v0, v1, d0, d1, nu=1, afina=0., tom=None):
    """Caixa no espaço da parede; afina encolhe a frente dos lados."""
    us = np.linspace(u0, u1, nu + 1)
    meio = (u0 + u1) / 2
    frente = [meio + (u - meio) * (1 - afina) for u in us]
    n = nu + 1
    pts = [P(u, v0, d0) for u in us] + [P(u, v1, d0) for u in us] + [P(u, v0, d1) for u in frente] + [P(u, v1, d1) for u in frente]
    f = []
    for i in range(nu):
        f += [(2 * n + i, 2 * n + i + 1, 3 * n + i + 1, 3 * n + i), (n + i, n + i + 1, i + 1, i), (3 * n + i, 3 * n + i + 1, n + i + 1, n + i), (i, i + 1, 2 * n + i + 1, 2 * n + i)]
    f += [(0, 2 * n, 3 * n, n), (nu, n + nu, 3 * n + nu, 2 * n + nu)]
    m.soma(pts, f, None, tom)


def perfilado(m, P, w, perfil, u=0., tom=None):
    """Mão-francesa: o perfil (para fora, altura) com a largura 2w."""
    n = len(perfil)
    m.soma([P(u - w, v, d) for d, v in perfil] + [P(u + w, v, d) for d, v in perfil], [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)], None, tom)


def arco(w, h, n=14):
    """Caminho do vão de ponta redonda, do pé esquerdo ao direito: (u, v, para fora em u, para fora em v)."""
    return [(-w, 0, -1, 0), (-w, h * .5, -1, 0)] + [(-w * cos(pi * i / n), h + w * sin(pi * i / n), -cos(pi * i / n), sin(pi * i / n)) for i in range(n + 1)] + [(w, h * .5, 1, 0), (w, 0, 1, 0)]


def varre(m, P, caminho, perfil, tom=None):
    """Moldura: leva o perfil (afastamento, para fora) pelo caminho."""
    m.folha([[P(u + a * q, v + b * q, d) for q, d in perfil] for u, v, a, b in caminho], tom)


def vidro(m, P, w, h, d, n=12, folga=0.):
    """Vidro aceso do vão, em tiras que acompanham a curva da parede; o mapa vai de -1 a 1 na largura e de 0 a 1 na altura."""
    us, vs = -w * np.cos(np.linspace(0, pi, n + 1)), np.linspace(0, 1, 7)
    alto = h + np.sqrt(np.maximum(0, w * w - us * us))
    g = [[P(u, folga + (a - folga) * v, d) for u, a in zip(us, alto)] for v in vs]
    m.folha(g, None, [(u / w, a * v / (h + w)) for v in vs for u, a in zip(us, alto)])


def rede(t):
    """Atalhos para ligar nós."""
    novo = lambda tipo, **k: (lambda n: ([setattr(n, a, b) for a, b in k.items()], n)[1])(t.nodes.new('ShaderNode' + tipo))
    liga = lambda a, b: t.links.new(a, b)
    return novo, liga


def tinta(nome, cor, aspero=.5, metal=0., verniz=0., luz=None, forca=0., quina=.5, fresta=None, fundo=.6, alcance=9., blocos=None, outra=None, junta='#d9b4b4', relevo=.5, veludo=0., manchas=0., escala=.02, vitral=None, polpa=0., cavado=0.):
    """Principled com quina macia (Bevel), fresta escurecida (AO), blocos de pedra pelo mapa uv, manchas largas e vidro aceso (vitral = cor do meio, da beira e força)."""
    mat = bpy.data.materials.new(nome)
    mat.use_nodes = True
    t = mat.node_tree
    novo, liga = rede(t)
    p = t.nodes['Principled BSDF']
    p.inputs['Roughness'].default_value, p.inputs['Metallic'].default_value = aspero, metal
    p.inputs['Coat Weight'].default_value, p.inputs['Coat Roughness'].default_value = verniz, .12
    if veludo:
        p.inputs['Sheen Weight'].default_value, p.inputs['Sheen Roughness'].default_value = veludo, .35
        p.inputs['Sheen Tint'].default_value = (*lin('#ff9a90'), 1)
    if polpa:
        p.inputs['Subsurface Weight'].default_value, p.inputs['Subsurface Radius'].default_value, p.inputs['Subsurface Scale'].default_value = polpa, (1., .45, .3), 4.
    rgba = lambda c: (*lin(c), 1)
    def mistura(fator, a, b, modo='MIX'):
        n = novo('Mix', data_type='RGBA', blend_type=modo)
        n.inputs[0].default_value = fator if isinstance(fator, (int, float)) else 0
        if not isinstance(fator, (int, float)):
            liga(fator, n.inputs[0])
        for k, v in ((6, a), (7, b)):
            if isinstance(v, str):
                n.inputs[k].default_value = rgba(v)
            else:
                liga(v, n.inputs[k])
        return n.outputs[2]
    if vitral:
        meio, beira, forca_ = vitral
        at, sep = novo('UVMap'), novo('SeparateXYZ')
        liga(at.outputs[0], sep.inputs[0])
        dist = novo('VectorMath', operation='LENGTH')
        junto = novo('CombineXYZ')
        a = novo('Math', operation='MULTIPLY_ADD')
        a.inputs[1].default_value, a.inputs[2].default_value = 1.1, -.42
        liga(sep.outputs['Y'], a.inputs[0])
        liga(sep.outputs['X'], junto.inputs[0])
        liga(a.outputs[0], junto.inputs[1])
        liga(junto.outputs[0], dist.inputs[0])
        faixa = novo('MapRange', interpolation_type='SMOOTHSTEP')
        faixa.inputs['From Min'].default_value, faixa.inputs['From Max'].default_value = .15, 1.15
        liga(dist.outputs['Value'], faixa.inputs[0])
        cor_ = mistura(faixa.outputs[0], meio, beira)
        p.inputs['Base Color'].default_value = rgba('#3a1a08')
        liga(cor_, p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = forca_
        return mat
    normal = None
    if quina:
        b = novo('Bevel', samples=6)
        b.inputs['Radius'].default_value = quina
        normal = b.outputs[0]
    base = None
    if blocos:
        at, b = novo('UVMap'), novo('TexBrick', offset=.5)
        liga(at.outputs[0], b.inputs['Vector'])
        for k, v in (('Color1', rgba(cor)), ('Color2', rgba(outra or cor)), ('Mortar', rgba(junta)), ('Scale', 1.), ('Brick Width', blocos[0]), ('Row Height', blocos[1]), ('Mortar Size', blocos[2] if len(blocos) > 2 else .42), ('Mortar Smooth', .6), ('Bias', 0.)):
            b.inputs[k].default_value = v
        base = b.outputs['Color']
        alto = novo('Bump', invert=True)
        alto.inputs['Strength'].default_value, alto.inputs['Distance'].default_value = relevo, .8
        liga(b.outputs['Factor'], alto.inputs['Height'])
        if normal:
            liga(normal, alto.inputs['Normal'])
        normal = alto.outputs[0]
    elif manchas:
        at, r = novo('TexCoord'), novo('TexNoise')
        r.inputs['Scale'].default_value, r.inputs['Detail'].default_value = escala, 3
        liga(at.outputs['Object'], r.inputs['Vector'])
        faixa = novo('MapRange')
        faixa.inputs['From Min'].default_value, faixa.inputs['From Max'].default_value, faixa.inputs['To Max'].default_value = .35, .68, manchas
        liga(r.outputs[0], faixa.inputs[0])
        base = mistura(faixa.outputs[0], cor, outra or cor)
    tom = novo('VertexColor', layer_name='tom')
    base = mistura(1., tom.outputs['Color'], base if base is not None else cor, 'MULTIPLY')
    if fresta:
        ao = novo('AmbientOcclusion', samples=6)
        ao.inputs['Distance'].default_value = alcance
        if normal:
            liga(normal, ao.inputs['Normal'])
        faixa = novo('MapRange')
        faixa.inputs['From Min'].default_value, faixa.inputs['From Max'].default_value = .25, .95
        faixa.inputs['To Min'].default_value, faixa.inputs['To Max'].default_value = fundo, 0.
        liga(ao.outputs['AO'], faixa.inputs[0])
        base = mistura(faixa.outputs[0], base, mistura(1., base, fresta, 'MULTIPLY'))
    liga(base, p.inputs['Base Color'])
    if normal:
        liga(normal, p.inputs['Normal'])
    if luz:
        p.inputs['Emission Color'].default_value, p.inputs['Emission Strength'].default_value = rgba(luz), forca
    return mat


def sol(de, cor, forca, abre=3., so_reflexo=False, so_difusa=False, so_em=None):
    """Luz de longe: de é a direção de onde ela vem; so_em é o começo do nome das peças que ela alcança."""
    d = bpy.data.lights.new('sol', 'SUN')
    d.color, d.energy, d.angle = lin(cor), forca, radians(abre)
    ob = bpy.data.objects.new('sol', d)
    ob.rotation_euler = (-Vector(de)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(ob)
    if so_reflexo:
        ob.visible_diffuse = False
    if so_difusa:
        ob.visible_glossy = False
    if so_em:
        grupo = bpy.data.collections.new('alcance')
        for o in bpy.data.objects:
            if o.type == 'MESH' and o.name.startswith(so_em):
                grupo.objects.link(o)
        ob.light_linking.receiver_collection = grupo
    return ob


def foco(em, para, cor, forca, tamanho=6., abre=70., macio=.6):
    """Refletor: em e para são pontos da cena."""
    d = bpy.data.lights.new('foco', 'SPOT')
    d.color, d.energy, d.shadow_soft_size, d.spot_size, d.spot_blend = lin(cor), forca, tamanho, radians(abre), macio
    ob = bpy.data.objects.new('foco', d)
    ob.location = em
    ob.rotation_euler = (Vector(para) - Vector(em)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(ob)
    return ob


def ambiente(difusa, reflexo, forca=1., forca_reflexo=1.):
    """Céu em degradê (altura de -1 a 1, cor): um para a sombra e outro, com mais contraste, para o que o ouro e o verniz refletem."""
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
    saidas = []
    for tons, quanto in ((difusa, forca), (reflexo, forca_reflexo)):
        r, fundo = novo('ValToRGB'), novo('Background')
        e = r.color_ramp.elements
        while len(e) < len(tons):
            e.new(.5)
        for k, (alt, cor) in enumerate(sorted(tons)):
            e[k].position, e[k].color = (alt + 1) / 2, (*lin(cor), 1)
        liga(altura.outputs[0], r.inputs[0])
        liga(r.outputs[0], fundo.inputs['Color'])
        fundo.inputs['Strength'].default_value = quanto
        saidas.append(fundo.outputs[0])
    raio, troca = novo('LightPath'), novo('MixShader')
    liga(raio.outputs['Is Glossy Ray'], troca.inputs[0])
    liga(saidas[0], troca.inputs[1])
    liga(saidas[1], troca.inputs[2])
    liga(troca.outputs[0], t.nodes['World Output'].inputs['Surface'])


def limpa():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def foto(caminho, recorte=(0, 0, W, H), q=1., amostras=64, reta=False, vazio=True, olho=OLHO, longe=LONGE, ate=1e5):
    """Fotografa um pedaço do quadro, q vezes maior, sempre da mesma câmera. Devolve cor linear já multiplicada pela transparência. reta = sem perspectiva."""
    x0, y0, x1, y1 = recorte
    s, w, h = bpy.context.scene, x1 - x0, y1 - y0
    d = bpy.data.cameras.new('c')
    cam = bpy.data.objects.new('c', d)
    bpy.context.collection.objects.link(cam)
    s.camera = cam
    d.clip_start, d.clip_end, d.sensor_fit, d.sensor_width = 1., ate, 'HORIZONTAL', 36.      # ate: distância onde a cena é cortada
    cam.rotation_euler = (pi / 2, 0, 0)
    if reta:
        cam.location = ((x0 + x1) / 2, -LONGE, U((y0 + y1) / 2))
        d.type, d.ortho_scale = 'ORTHO', w
    else:
        cam.location = (W / 2, -longe, U(olho))
        d.lens = 36. * longe / w
        d.shift_x, d.shift_y = ((x0 + x1) / 2 - W / 2) / w, (olho - (y0 + y1) / 2) / w
    r = s.render
    r.engine, r.film_transparent = 'CYCLES', vazio
    r.resolution_x, r.resolution_y, r.resolution_percentage = round(w * q), round(h * q), 100
    s.cycles.samples, s.cycles.use_denoising, s.cycles.denoiser = amostras, True, 'OPENIMAGEDENOISE'
    s.cycles.use_adaptive_sampling, s.cycles.adaptive_threshold = True, .015
    s.cycles.max_bounces, s.cycles.diffuse_bounces, s.cycles.glossy_bounces = 6, 3, 3
    s.cycles.sample_clamp_indirect = 6.
    s.cycles.filter_width = 1.2
    r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = 'OPEN_EXR', 'RGBA', '16'
    exr = str(Path(caminho).with_suffix('.exr'))
    r.filepath = exr
    bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(exr)
    im.colorspace_settings.name, im.alpha_mode = 'Non-Color', 'CHANNEL_PACKED'
    a = np.empty(im.size[0] * im.size[1] * 4, 'f4')
    im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)[::-1]
    np.save(Path(caminho).with_suffix('.npy'), a.astype('f2'))
    Path(exr).unlink()
    return a


def projeta(x, y, z, olho=OLHO):
    """Onde um ponto da cena aparece no quadro (para as lâmpadas, os mastros e o que se mexe)."""
    k = LONGE / (LONGE + y)
    return W / 2 + (x - W / 2) * k, olho - (z - U(olho)) * k


def a_vista(pontos, folga=1.5):
    """Quais pontos da cena a câmera enxerga, sem nada na frente."""
    bpy.context.view_layer.update()
    olho = Vector((W / 2, -LONGE, U(OLHO)))
    ve = []
    for p in pontos:
        d = Vector(p) - olho
        bateu, onde, *_ = bpy.context.scene.ray_cast(bpy.context.evaluated_depsgraph_get(), olho, d.normalized())
        ve.append(not bateu or (onde - olho).length > d.length - folga)
    return ve


def no_chao(x, y, chao=472, olho=OLHO):
    """Peça que pisa na praça em (x, y) do quadro: (x na cena, profundidade, quanto a cena cresce ali)."""
    k = (y - olho) / (chao - olho)
    return W / 2 + (x - W / 2) / k, LONGE / k - LONGE, k
