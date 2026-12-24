"""Peças de modelagem e render dos cenários da volta ao mundo (Blender como módulo Python: pip install bpy)."""
import math
import os
import random
from math import radians, cos, pi, sin, sqrt, tau

import bpy
from mathutils import Vector, noise


class Mesh:
    """Junta milhares de peças pequenas em uma malha só, para o Blender render depressa."""
    def __init__(self):
        self.v, self.f, self.smooth = [], [], []

    def add(self, verts, faces, smooth=False):
        n = len(self.v)
        self.v += [tuple(p) for p in verts]
        self.f += [tuple(n + i for i in face) for face in faces]
        self.smooth += [smooth] * len(faces)

    def box(self, x0, x1, y0, y1, z0, z1, top=1.):
        """Caixa; top encolhe a face de cima (1 = reta, 0 = pirâmide)."""
        cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
        t = lambda a, c: c + (a - c) * top
        self.add([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
                  (t(x0, cx), t(y0, cy), z1), (t(x1, cx), t(y0, cy), z1), (t(x1, cx), t(y1, cy), z1), (t(x0, cx), t(y1, cy), z1)],
                 [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])

    def beam(self, a, b, r, r2=None, sides=4):
        """Viga ou tubo entre dois pontos."""
        a, b = Vector(a), Vector(b)
        d = (b - a)
        if d.length < 1e-6:
            return
        d.normalize()
        u = d.orthogonal().normalized()
        w = d.cross(u)
        r2 = r if r2 is None else r2
        ring = lambda c, q: [c + (u * cos(tau * (i + .5) / sides) + w * sin(tau * (i + .5) / sides)) * q for i in range(sides)]
        self.add(ring(a, r) + ring(b, r2), [(i, (i + 1) % sides, sides + (i + 1) % sides, sides + i) for i in range(sides)]
                 + [tuple(reversed(range(sides))), tuple(range(sides, 2 * sides))], sides > 6)

    def lathe(self, profile, x=0, y=0, sides=48, shape=None, smooth=True, z=0):
        """Sólido de revolução: profile é uma lista (raio, altura); shape(ângulo, altura) multiplica o raio."""
        verts = []
        for r, h in profile:
            for i in range(sides):
                a = tau * i / sides
                q = r * (shape(a, h) if shape else 1)
                verts.append((x + q * cos(a), y + q * sin(a), z + h))
        faces = [(k * sides + i, k * sides + (i + 1) % sides, (k + 1) * sides + (i + 1) % sides, (k + 1) * sides + i)
                 for k in range(len(profile) - 1) for i in range(sides)]
        self.add(verts, faces, smooth)

    def prism(self, outline, y0, y1):
        """Contorno no plano xz (anti-horário visto de frente, do lado -y) com espessura em y."""
        n = len(outline)
        self.add([(x, y0, z) for x, z in outline] + [(x, y1, z) for x, z in outline],
                 [tuple(range(n)), tuple(reversed(range(n, 2 * n)))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)])

    def ball(self, c, r, sides=20, squash=1.):
        k = sides // 2
        self.lathe([(max(1e-4, r * sin(pi * i / k)), -r * squash * cos(pi * i / k)) for i in range(k + 1)], c[0], c[1], sides, z=c[2])

    def make(self, name, material, move=None):
        mesh = bpy.data.meshes.new(name)
        mesh.from_pydata(self.v, [], self.f)
        mesh.polygons.foreach_set('use_smooth', self.smooth)
        mesh.materials.append(material)
        mesh.update()
        ob = bpy.data.objects.new(name, mesh)
        bpy.context.collection.objects.link(ob)
        if move:
            ob.matrix_world = move
        return ob


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    random.seed(7)


def srgb(h):
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4) for v in c) + (1,)


def material(name, color, rough=.55, metal=0., glow=None, power=0., mottle=0., scale=1., bump=0., second=None, brick=None, joint='#000000'):
    """Principled com manchas suaves (mottle) entre color e second, relevo opcional, ou tijolos: brick = (largura, altura) e joint a cor da junta."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t = m.node_tree
    p = t.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = srgb(color)
    p.inputs['Roughness'].default_value = rough
    p.inputs['Metallic'].default_value = metal
    if glow:
        p.inputs['Emission Color'].default_value = srgb(glow)
        p.inputs['Emission Strength'].default_value = power
    if brick:
        at, sep, along, flat_uv, b, rise = (t.nodes.new('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'Math', 'CombineXYZ', 'TexBrick', 'Bump'))
        t.links.new(at.outputs['Object'], sep.inputs[0])
        t.links.new(sep.outputs['X'], along.inputs[0])
        t.links.new(sep.outputs['Y'], along.inputs[1])
        t.links.new(along.outputs[0], flat_uv.inputs['X'])
        t.links.new(sep.outputs['Z'], flat_uv.inputs['Y'])
        t.links.new(flat_uv.outputs[0], b.inputs['Vector'])
        for k, v in (('Color1', srgb(color)), ('Color2', srgb(second or color)), ('Mortar', srgb(joint)), ('Scale', 1.), ('Brick Width', brick[0]), ('Row Height', brick[1]),
                     ('Mortar Size', brick[1] * .055), ('Mortar Smooth', .4), ('Bias', 0.)):
            b.inputs[k].default_value = v
        t.links.new(b.outputs['Color'], p.inputs['Base Color'])
        rise.inputs['Strength'].default_value, rise.inputs['Distance'].default_value = .6, brick[1] * .12
        rise.invert = True
        t.links.new(b.outputs['Fac'], rise.inputs['Height'])
        t.links.new(rise.outputs[0], p.inputs['Normal'])
        return m
    if mottle or bump:
        at = t.nodes.new('ShaderNodeTexCoord')
        n = t.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = scale
        n.inputs['Detail'].default_value = 6
        t.links.new(at.outputs['Object'], n.inputs['Vector'])
        if mottle:
            mix = t.nodes.new('ShaderNodeMix')
            mix.data_type = 'RGBA'
            mix.inputs[6].default_value = srgb(color)
            mix.inputs[7].default_value = srgb(second or '#000000')
            ramp = t.nodes.new('ShaderNodeMapRange')
            ramp.inputs['From Min'].default_value, ramp.inputs['From Max'].default_value = .35, .7
            ramp.inputs['To Max'].default_value = mottle
            t.links.new(n.outputs[0], ramp.inputs[0])
            t.links.new(ramp.outputs[0], mix.inputs[0])
            t.links.new(mix.outputs[2], p.inputs['Base Color'])
        if bump:
            b = t.nodes.new('ShaderNodeBump')
            b.inputs['Strength'].default_value = bump
            t.links.new(n.outputs[0], b.inputs['Height'])
            t.links.new(b.outputs[0], p.inputs['Normal'])
    return m


def light(kind, at, to, color, power, size=1.):
    data = bpy.data.lights.new(kind, kind)
    data.color, data.energy = srgb(color)[:3], power
    if kind == 'SUN':
        data.angle = size
    elif kind == 'AREA':
        data.size = size
    else:
        data.shadow_soft_size = size
    ob = bpy.data.objects.new(kind, data)
    ob.location = at
    ob.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    bpy.context.collection.objects.link(ob)
    return ob


def ambient(top, bottom, power=1.):
    """Céu simples em degradê: ilumina a sombra com a cor do cenário."""
    w = bpy.data.worlds.new('w')
    bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    bg = t.nodes['Background']
    bg.inputs['Strength'].default_value = power
    at, sep, ramp, mix = (t.nodes.new('ShaderNode' + k) for k in ('TexCoord', 'SeparateXYZ', 'MapRange', 'Mix'))
    mix.data_type = 'RGBA'
    mix.inputs[6].default_value, mix.inputs[7].default_value = srgb(bottom), srgb(top)
    ramp.inputs['From Min'].default_value = -.25
    t.links.new(at.outputs['Generated'], sep.inputs[0])
    t.links.new(sep.outputs['Z'], ramp.inputs[0])
    t.links.new(ramp.outputs[0], mix.inputs[0])
    t.links.new(mix.outputs[2], bg.inputs['Color'])


def shoot(path, size, at=None, to=None, lens=60, ortho=None, samples=48, rise=0.):
    """Fotografa com fundo transparente. ortho = largura do quadro em unidades (câmera sem perspectiva); rise desloca o horizonte sem entortar as verticais."""
    s = bpy.context.scene
    data = bpy.data.cameras.new('c')
    cam = bpy.data.objects.new('c', data)
    bpy.context.collection.objects.link(cam)
    s.camera = cam
    data.clip_end, data.clip_start = 1e5, .1
    cam.location = at
    cam.rotation_euler = (Vector(to) - Vector(at)).to_track_quat('-Z', 'Y').to_euler()
    if ortho:
        data.type = 'ORTHO'
        data.ortho_scale = ortho * max(1, size[1] / size[0])
    else:
        data.lens, data.shift_y = lens, rise
    r = s.render
    r.engine = 'CYCLES'
    s.cycles.samples, s.cycles.use_denoising = samples, True
    s.cycles.max_bounces = 5
    r.film_transparent = True
    r.resolution_x, r.resolution_y, r.resolution_percentage = *size, 100
    s.view_settings.view_transform = 'Standard'
    r.image_settings.file_format, r.image_settings.color_mode = 'PNG', 'RGBA'
    r.filepath = str(path)
    bpy.ops.render.render(write_still=True)


class Frame:
    """Moldura desenhada em pixels do quadro (863 × 1823, y para baixo). Tudo que entra pela esquerda sai espelhado na direita."""
    W, H = 863, 1823
    sides = (0, 1)

    def __init__(self, *names):
        self.m = {n: Mesh() for n in names}

    def __getattr__(self, name):
        return self.__dict__['m'][name]

    def box(self, name, x0, x1, y0, y1, z0, z1, top=1.):
        """z0 é o fundo e z1 a frente (perto de quem olha)."""
        for a, b in ((x0, x1), (self.W - x1, self.W - x0)):
            self.m[name].box(a, b, -z1, -z0, self.H - y1, self.H - y0, top)

    def beam(self, name, a, b, r, r2=None, sides=4):
        for s in self.sides:
            p = [(x if s == 0 else self.W - x, -z, self.H - y) for x, y, z in (a, b)]
            self.m[name].beam(*p, r, r2, sides)

    def lathe(self, name, x, z, prof, sides=32, smooth=True, shape=None):
        """prof: lista (raio, y) de cima para baixo."""
        for s in (0, 1):
            self.m[name].lathe([(r, self.H - y) for r, y in reversed(prof)], x if s == 0 else self.W - x, -z, sides, shape, smooth)

    def poly(self, name, points, z0, z1):
        """Contorno (x, y) no sentido horário da tela, com espessura."""
        for s in self.sides:
            pts = [(x if s == 0 else self.W - x, self.H - y) for x, y in points]
            self.m[name].prism(pts if s else pts[::-1], -z1, -z0)

    def put(self, name, verts, faces, smooth=True):
        """Malha pronta em (x, y, z) do quadro, com o espelho da direita."""
        for s in self.sides:
            self.m[name].add([(x if s == 0 else self.W - x, -z, self.H - y) for x, y, z in verts], faces, smooth)

    def clay(self, verts, faces, tone, **look):
        """Escultura pintada (clay.py), já nas medidas do Blender, com o espelho da direita."""
        from clay import painted
        flip = verts * (-1, 1, 1) + (self.W, 0, 0)
        painted('argila', verts, faces, tone, **look)
        painted('argila', flip, faces[:, ::-1], tone, **look)

    def ball(self, name, x, y, z, r, seg=20):
        for s in self.sides:
            self.m[name].ball((x if s == 0 else self.W - x, -z, self.H - y), r, seg)

    def foliage(self, clumps, leaves, core, leaf=6., each=120, seed=3, petal=False, reach=105):
        """Copa em tufos: clumps é (x, y, raio, z); leaves é uma lista (malha, peso)."""
        rnd = random.Random(seed)
        names, weights = zip(*leaves)
        for s in (0, 1):
            for x, y, r, z in clumps:
                if s and x > reach:                       # na direita sobra espaço para o monumento
                    continue
                x0 = x if s == 0 else self.W - x
                self.m[core].ball((x0, -z, self.H - y), r * .8, 14)
                for _ in range(round(each * (r / 26) ** 2)):
                    a, h = rnd.random() * tau, rnd.uniform(-.75, 1)
                    q = sqrt(1 - h * h)
                    n = Vector((q * cos(a), -abs(q * sin(a)), h))
                    c = Vector((x0, -z, self.H - y)) + n * r * rnd.uniform(.82, 1.1)
                    long = (n.cross(Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1)))).normalized() + n * .35 + Vector((0, 0, -.25))).normalized()
                    wide = long.cross(n).normalized()
                    q = leaf * rnd.uniform(.7, 1.25)
                    m = self.m[rnd.choices(names, weights)[0]]
                    if petal:
                        m.add([c + (long * cos(tau * i / 5) + wide * sin(tau * i / 5)) * q * .62 for i in range(5)], [tuple(range(5))])
                    else:
                        m.add([c - long * q * .8, c + wide * q * .42 - n * 1.2, c + long * q, c - wide * q * .42 - n * 1.2, c + long * q * .1], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)])

    def shoot(self, path, materials, sky=('#b99cf0', '#ff9f7a', .6), sun=('#ffe0b0', 1.5), front=0., samples=24):
        for name, mat in materials.items():
            if self.m[name].v:
                self.m[name].make(name, material(name, **mat))
        ambient(*sky)
        c = self.W / 2
        for x in (0, self.W):                                      # a luz vem do meio do quadro, dos dois lados igual
            light('SUN', (c, -420 - front, 1500), (x, 0, 900), *sun, .08)
        shoot(path, (self.W, self.H), (c, -2000, self.H / 2), (c, 0, self.H / 2), ortho=self.W, samples=samples)


CORNER = [(8, 20, 34, 60), (52, 8, 30, 66), (98, 2, 27, 60), (142, -6, 24, 54), (182, -12, 19, 50), (22, 66, 32, 74), (70, 46, 27, 80), (116, 32, 22, 72),
          (158, 16, 17, 64), (4, 112, 28, 66), (44, 98, 24, 84), (84, 78, 19, 80), (12, 152, 22, 70), (40, 134, 17, 78), (4, 184, 16, 62), (202, 2, 12, 50)]
GOLD = dict(color='#ffb92e', rough=.24, metal=.85, glow='#ff9a1a', power=.06)


def roof(m, x, y, z, half, top, h, lift, n=9, rings=6, deep=1.):
    """Telhado oriental: quatro águas côncavas com as pontas levantadas. half e top são meias larguras."""
    def ring(k):
        t = k / rings
        w = half + (top - half) * t ** .72
        pts = []
        for s in range(4):
            for i in range(n):
                q = -1 + 2 * i / n
                a, b = ((q, -1), (1, q), (-q, 1), (-1, -q))[s]
                pts.append((x + a * w, y + b * w * deep, z + h * t ** 1.25 + lift * (1 - t) ** 2 * abs(q) ** 5))
        return pts
    rows = [ring(k) for k in range(rings + 1)]
    c = 4 * n
    under = [(px, py, pz - h * .09) for px, py, pz in rows[0]]
    m.add(under + [p for r in rows for p in r], [(k * c + i, k * c + (i + 1) % c, (k + 1) * c + (i + 1) % c, (k + 1) * c + i) for k in range(rings + 1) for i in range(c)]
          + [tuple(range(c - 1, -1, -1)), tuple((rings + 1) * c + i for i in range(c))])


def wave(a, seed, parts=5, base=3):
    """Ruído suave que dá a volta (0 a 2π) sem emenda."""
    r = random.Random(seed)
    return sum(sin(a * (base * 2 ** k + r.randrange(3)) + r.random() * tau) / 1.7 ** k for k in range(parts)) / 2


def flat(path, build, materials, sky, suns, samples=24):
    """Peça avulsa desenhada em pixels do quadro (x para a direita, altura = 1823 - y), sem espelho."""
    reset()
    m = {n: Mesh() for n in materials}
    build(m)
    for n, mat in materials.items():
        if m[n].v:
            m[n].make(n, material(n, **mat))
    ambient(*sky)
    for at, color, power in suns:
        light('SUN', at, (0, 0, 0), color, power, .06)
    shoot(path, (863, 1823), (431.5, -3000, 911.5), (431.5, 0, 911.5), ortho=863, samples=samples)


def moving(path, build, materials, box, sky, suns, scale=2, samples=24):
    """Peça que o jogo mexe, desenhada em pixels do quadro e fotografada só no recorte box (x0, y0, x1, y1), scale vezes maior."""
    reset()
    m = {n: Mesh() for n in materials}
    build(m)
    for n, mat in materials.items():
        if m[n].v:
            m[n].make(n, material(n, **mat))
    ambient(*sky)
    for at, color, power in suns:
        light('SUN', at, (0, 0, 0), color, power, .06)
    x0, y0, x1, y1 = box
    c = ((x0 + x1) / 2, 0, 1823 - (y0 + y1) / 2)
    shoot(path, (round((x1 - x0) * scale), round((y1 - y0) * scale)), (c[0], -3000, c[2]), c, ortho=x1 - x0, samples=samples)


def sierra(m, x0, x1, y, depth, foot, crest, rough, seed, nx=260, ny=70):
    """Serra em pixels do quadro: crest(x) dá a altura do cume, rough o tamanho das quebras."""
    off = Vector((seed * 13.7, seed * 5.1, seed * 2.3))
    def ridged(x, d):
        v, amp, f = 0, 1., 1 / 95
        for k in range(6):
            v += amp * (1 - abs(noise.noise(Vector((x * f, d * f * 1.6, 0)) + off * (k + 1))) * 2.1)
            amp, f = amp * .5, f * 2.05
        return v / 1.9 - .5
    pts = []
    for j in range(ny + 1):
        t = j / ny
        for i in range(nx + 1):
            x = x0 + (x1 - x0) * i / nx
            body = 1 - abs(2 * t - 1) ** 1.25
            pts.append((x, y - depth / 2 + depth * t, foot + crest(x) * body + rough * ridged(x, t * depth) * (.25 + .75 * body)))
    m.add(pts, [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)], True)


def blob(m, c, r, turn=0., sides=20):
    """Elipsoide com três raios, girado em z."""
    x, y, z = c
    a, b, h = r
    k = sides // 2
    verts = []
    for i in range(k + 1):
        t = pi * i / k
        for j in range(sides):
            q = tau * j / sides
            u, v = a * sin(t) * cos(q), b * sin(t) * sin(q)
            verts.append((x + u * cos(turn) - v * sin(turn), y + u * sin(turn) + v * cos(turn), z - h * cos(t)))
    m.add(verts, [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(k) for j in range(sides)], True)


def gores(meshes, profile, n, x=0., y=0., z=0., steps=5, sag=0., turn=0.):
    """Lona em gomos: cada gomo vai para uma malha da lista, em rodízio. sag afunda o pano entre as costuras."""
    for g in range(n):
        m, verts = meshes[g % len(meshes)], []
        for r, h in profile:
            for i in range(steps + 1):
                t = i / steps
                a = turn + tau * (g + t) / n
                q = r * (1 - sag * sin(pi * t))
                verts.append((x + q * cos(a), y + q * sin(a), z + h))
        w = steps + 1
        m.add(verts, [(k * w + i, k * w + i + 1, (k + 1) * w + i + 1, (k + 1) * w + i) for k in range(len(profile) - 1) for i in range(steps)], True)


def palm(trunk, leaf, x, y, z, h, seed=1, lean=.12, fronds=13, wide=1.):
    """Palmeira: tronco curvo e folhas com pontas caídas."""
    r = random.Random(seed)
    a = r.random() * tau
    tip = Vector((x + h * lean * cos(a), y + h * lean * sin(a), z + h))
    last = Vector((x, y, z))
    for k in range(1, 9):
        t = k / 8
        p = Vector((x + h * lean * cos(a) * t * t, y + h * lean * sin(a) * t * t, z + h * t))
        trunk.beam(last, p, h * (.05 - .022 * (t - .125)), h * (.046 - .022 * t), 9)
        last = p
    for k in range(fronds):
        b, up = tau * k / fronds + r.uniform(-.2, .2), r.uniform(.1, .75)
        size = h * .5 * r.uniform(.85, 1.1) * wide
        rib = []
        for i in range(9):
            t = i / 8
            rib.append(tip + Vector((cos(b) * size * t, sin(b) * size * t, size * (up * t - (.75 + up * .7) * t * t))))
        side = Vector((-sin(b), cos(b), 0))
        for i in range(8):
            t = (i + .5) / 8
            w = size * .2 * sin(pi * min(1, t * .85 + .14)) ** .7
            for s in (-1, 1):
                p, q = rib[i], rib[i + 1]
                leaf.add([p, q, q + side * s * w * .9 + (q - p) * .5 - Vector((0, 0, w * .55)), p + side * s * w + (q - p) * .5 - Vector((0, 0, w * .55))], [(0, 1, 2, 3)])


def broad_leaf(f, name, x, y, a, size, z, wide=.3, droop=.5, right=1.):
    """Folha larga (bananeira) em pixels do quadro: sai de x,y no ângulo a, com nervura funda e ponta caída.

    right encurta a folha da direita, que não pode tapar o monumento."""
    n, full = 14, size
    for s in (0, 1):
        q, size = (1, full) if s == 0 else (-1, full * right)
        x0 = x if s == 0 else f.W - x
        rows = []
        for i in range(n + 1):
            t = i / n
            cx, cy = x0 + q * cos(a) * size * t, f.H - (y + sin(a) * size * t + droop * size * .4 * t * t)
            w = size * wide * sin(pi * min(1, t * .9 + .09)) ** .62 * (1 - t ** 7)
            nx, ny = sin(a + droop * t * .7) * q, cos(a + droop * t * .7)
            wave_ = 1 + .07 * sin(i * 2.6)
            rows.append([(cx + nx * w * k * wave_, -z - 16 * sin(pi * t) + 9 * abs(k), cy + ny * w * k * wave_) for k in (-1, -.5, 0, .5, 1)])
        f.m[name].add([p for r in rows for p in r], [(i * 5 + k, i * 5 + k + 1, i * 5 + k + 6, i * 5 + k + 5) for i in range(n) for k in range(4)], True)
        f.m['rib'].beam((x0, -z - 3, f.H - y), rows[-2][2], size * .014, size * .006, 6)


def mix(a, b, t):
    """Meio do caminho entre duas poses (dicionários de ângulos e deslocamentos)."""
    t = t * t * (3 - 2 * t)
    lerp = lambda p, q: tuple(lerp(i, j) for i, j in zip(p, q)) if isinstance(p, tuple) else p + (q - p) * t
    return {k: lerp(a[k], b[k]) for k in a}


def figure(m, pose, s=1., x=0., z=0., stand=True, face=1):
    """Pessoa de perfil em três quartos, virada para face (1 direita, -1 esquerda), no plano y = 0.

    pose: hip (deslocamento x), lean (tronco), head, e arm0/arm1, leg0/leg1 = (de cima, de baixo). 0 aponta para baixo,
    90 para a frente, 180 para cima. O 0 é o membro de perto. m usa as malhas skin, top, trim, leg, wrap, shoe, dark e hair.
    """
    way = lambda a: (face * sin(radians(a)), -cos(radians(a)))
    step = lambda p, a, d: (p[0] + way(a)[0] * d, p[1] + way(a)[1] * d)
    hip = (0., 0.)
    neck = step(hip, 180 - pose['lean'], 2.55)
    legs = []
    for k in (0, 1):
        a, b = pose[f'leg{k}']
        knee = step(hip, a, 1.95)
        legs.append((knee, step(knee, b, 1.95), b))
    dx = x + pose['hip'] * s * face
    dz = z - (min(min(q[1] for q in leg[:2]) for leg in legs) - .42) * s if stand else z - neck[1] * s
    P = lambda p, y=0.: (dx + p[0] * s, y * s, dz + p[1] * s)
    for k, y in ((1, .62), (0, -.62)):
        knee, foot, b = legs[k]
        hipk = (0, .05)
        m['leg'].beam(P(hipk, y * .8), P(knee, y), .82 * s, .66 * s, 14)
        m['leg'].ball(P(knee, y), .66 * s, 14)
        mid = step(knee, b, 1.05)
        m['leg'].beam(P(knee, y), P(mid, y), .66 * s, .6 * s, 14)
        m['wrap'].beam(P(mid, y), P(foot, y), .46 * s, .36 * s, 12)
        toe = step(foot, b + 82, .85)
        m['shoe'].beam(P(foot, y), P(toe, y), .42 * s, .3 * s, 12)
        m['shoe'].ball(P(foot, y), .43 * s, 12)
        m['shoe'].ball(P(toe, y), .3 * s, 12)
    low, chest = step(hip, 180 - pose['lean'], -.35), step(hip, 180 - pose['lean'], 1.95)
    m['top'].beam(P(low), P(step(hip, 180 - pose['lean'], .6)), .98 * s, .86 * s, 18)
    m['top'].beam(P(step(hip, 180 - pose['lean'], .6)), P(chest), .86 * s, 1.08 * s, 18)
    m['top'].ball(P(chest), 1.08 * s, 18)
    m['trim'].beam(P(step(hip, 180 - pose['lean'], .35)), P(step(hip, 180 - pose['lean'], .78)), .96 * s, .94 * s, 18)
    m['skin'].beam(P(chest), P(step(neck, 180 - pose['head'], .5)), .42 * s, .4 * s, 12)
    c = step(neck, 180 - pose['head'], 1.42)
    m['skin'].ball(P(c), 1.12 * s, 24)
    m['skin'].ball(P((c[0] + face * 1.06, c[1] - .22), -.2), .24 * s, 10)
    m['skin'].ball(P((c[0] - face * .12, c[1] - .12), -1.06), .3 * s, 10)
    for q in (.42, .86):
        r = sqrt(max(0, 1.1 ** 2 - q * q))
        m['dark'].ball(P((c[0] + face * q, c[1] + .1), -r * .98), .15 * s, 10)
    for k, y in ((1, 1.0), (0, -1.0)):
        a, b = pose[f'arm{k}']
        sh = step(neck, 180 - pose['lean'], -.62)
        el = step(sh, a, 1.5)
        hand = step(el, b, 1.45)
        m['top'].ball(P(sh, y), .56 * s, 14)
        m['top'].beam(P(sh, y), P(el, y), .54 * s, .5 * s, 12)
        m['top'].ball(P(el, y), .5 * s, 12)
        m['top'].beam(P(el, y), P(step(el, b, .75), y), .5 * s, .62 * s, 12)
        m['skin'].beam(P(el, y), P(hand, y), .33 * s, .28 * s, 12)
        m['skin'].ball(P(hand, y), .42 * s, 14)
    return P, c, neck


def strip(path, build, poses, materials, size, wide, at, to, sky, suns, samples=20, only=None):
    """Quadros de uma animação: um PNG por pose (path-00.png, path-01.png...)."""
    from pathlib import Path
    path = Path(path)
    only = only or os.environ.get('QUADROS')                          # QUADROS=0:5 refaz só um pedaço
    for k, pose in list(enumerate(poses))[slice(*(int(i) if i else None for i in only.split(':'))) if only else slice(None)]:
        reset()
        m = {n: Mesh() for n in materials}
        build(m, pose)
        for n, mat in materials.items():
            if m[n].v:
                m[n].make(n, material(n, **mat))
        ambient(*sky)
        for spot, color, power in suns:
            light('SUN', spot, (0, 0, 0), color, power, .06)
        shoot(path.with_name(f'{path.stem}-{k:02d}.png'), size, at, to, ortho=wide, samples=samples)
