"""Escultura em argila digital: formas que se fundem umas nas outras, cada uma com a sua cor (precisa de scikit-image).

As medidas são as de quem chama: x para a direita, y para o fundo, z para cima. Peça pronta vira malha com cor por vértice.
"""
import numpy as np
from skimage.measure import marching_cubes

import bpy
from kit import srgb

vec = lambda p: np.array(p, float)


def curve(points, n=24):
    """Linha suave que passa por todos os pontos (Catmull-Rom)."""
    p = [vec(q) for q in points]
    p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1:i + 3]
        for t in np.arange(n) / n:
            out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out + [p[-2]]


class Clay:
    def __init__(self):
        self.parts = []

    def _add(self, field, lo, hi, color, melt, cut=False, tint=None):
        self.parts.append((field, vec(lo), vec(hi), color, melt, cut, tint))

    def ball(self, c, r, color, melt=0., turn=None, cut=False):
        """Bola ou ovo: r é um número ou três raios; turn é uma matriz 3 × 3 (linhas = eixos do ovo)."""
        c = vec(c)
        r = np.full(3, float(r)) if np.isscalar(r) else vec(r)
        axes = np.eye(3) if turn is None else np.array(turn, float)
        def field(p):
            q = (p - c) @ axes.T
            k0, k1 = np.linalg.norm(q / r, axis=-1), np.linalg.norm(q / (r * r), axis=-1)
            return k0 * (k0 - 1) / np.maximum(k1, 1e-9)
        self._add(field, c - r.max(), c + r.max(), color, melt, cut)

    def cone(self, a, b, r0, r1, color, melt=0., tip=None, flat=1., cut=False):
        """Bastão de pontas redondas; tip é a cor da ponta b e flat achata em y."""
        a, b = vec(a), vec(b)
        s = vec((1, 1 / flat, 1))
        d = (b - a) * s
        size = max(d @ d, 1e-9)
        def along(p):
            return np.clip(((p - a) * s) @ d / size, 0, 1)
        def field(p):
            t = along(p)
            return (np.linalg.norm((p - a) * s - t[..., None] * d, axis=-1) - (r0 + (r1 - r0) * t)) * min(1, flat)
        m = max(r0, r1)
        self._add(field, np.minimum(a, b) - m, np.maximum(a, b) + m, color, melt, cut, (along, tip) if tip else None)

    def tube(self, points, radii, color, melt=0., tip=None, flat=1., n=10):
        """Cordão curvo que engorda e afina: radii acompanha os pontos, e a cor vai até tip na ponta."""
        pts = np.array(curve(points, n))
        k = np.linspace(0, len(radii) - 1, len(pts))
        rad = np.interp(k, np.arange(len(radii)), radii)
        s = vec((1, 1 / flat, 1))
        q = pts * s
        def both(p):
            best, where = np.full(p.shape[:-1], 1e9), np.zeros(p.shape[:-1])
            w = p * s
            for i in range(len(q) - 1):
                d = q[i + 1] - q[i]
                t = np.clip((w - q[i]) @ d / max(d @ d, 1e-9), 0, 1)
                e = np.linalg.norm(w - q[i] - t[..., None] * d, axis=-1) - (rad[i] + (rad[i + 1] - rad[i]) * t)
                hit = e < best
                best, where = np.where(hit, e, best), np.where(hit, (i + t) / (len(q) - 1), where)
            return best * min(1, flat), where
        m = max(radii)
        self._add(lambda p: both(p)[0], pts.min(0) - m, pts.max(0) + m, color, melt, False, (lambda p: both(p)[1], tip) if tip else None)

    def mesh(self, step, pad=2.):
        """Devolve pontos, faces e a cor de cada ponto (linear)."""
        solid = [p for p in self.parts if not p[5]]
        lo, hi = np.min([p[1] for p in solid], 0) - pad * step, np.max([p[2] for p in solid], 0) + pad * step
        size = np.ceil((hi - lo) / step).astype(int) + 1
        grid = np.full(size, 1e3, 'float32')
        axes = [lo[i] + step * np.arange(size[i]) for i in range(3)]
        def window(a, b, room):
            i0 = np.clip(np.floor((a - room - lo) / step).astype(int), 0, size - 1)
            i1 = np.clip(np.ceil((b + room - lo) / step).astype(int) + 1, 1, size)
            return tuple(slice(u, v) for u, v in zip(i0, i1))
        for field, a, b, color, melt, cut, tint in self.parts:
            w = window(a, b, melt * 1.5 + step * 4)
            p = np.stack(np.meshgrid(*(axes[i][w[i]] for i in range(3)), indexing='ij'), -1)
            d, old = field(p), grid[w]
            if cut:
                k = max(melt, 1e-6)
                h = np.clip(.5 - .5 * (old + d) / k, 0, 1)
                grid[w] = old + (-d - old) * h + k * h * (1 - h)
            else:
                k = max(melt, 1e-6)
                h = np.clip(.5 + .5 * (old - d) / k, 0, 1)
                grid[w] = old + (d - old) * h - k * h * (1 - h)
        v, f, _, _ = marching_cubes(grid, 0., spacing=(step,) * 3)
        v = v + lo
        tone, best = np.zeros((len(v), 3)), np.full(len(v), 1e3)          # cor: quem está mais perto manda, com passagem curta
        for field, a, b, color, melt, cut, tint in self.parts:
            if cut and color is None:
                continue
            near = np.all((v > a - melt * 2 - step * 4) & (v < b + melt * 2 + step * 4), 1)
            if not near.any():
                continue
            p = v[near]
            d = np.abs(field(p)) if cut else field(p)
            c = np.array(srgb(color)[:3])[None].repeat(len(p), 0)
            if tint:
                t = np.clip(tint[0](p), 0, 1)[:, None] ** 1.3
                c = c * (1 - t) + np.array(srgb(tint[1])[:3]) * t
            h = np.clip(.5 + .5 * (best[near] - d) / (step * 1.6), 0, 1)
            tone[near] = tone[near] * (1 - h[:, None]) + c * h[:, None]
            best[near] = np.minimum(best[near], d)
        return v, f[:, ::-1], tone


def painted(name, verts, faces, tone, rough=.35, coat=.25, glow=0., move=None):
    """Põe na cena uma malha com cor por vértice."""
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([tuple(p) for p in verts], [], [tuple(int(i) for i in f) for f in faces])
    layer = mesh.color_attributes.new('Cor', 'FLOAT_COLOR', 'POINT')
    layer.data.foreach_set('color', np.concatenate([tone, np.ones((len(tone), 1))], 1).astype('float32').ravel())
    mesh.polygons.foreach_set('use_smooth', [True] * len(mesh.polygons))
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    t, p = m.node_tree, m.node_tree.nodes['Principled BSDF']
    at = t.nodes.new('ShaderNodeVertexColor')
    at.layer_name = 'Cor'
    t.links.new(at.outputs[0], p.inputs['Base Color'])
    p.inputs['Roughness'].default_value = rough
    p.inputs['Coat Weight'].default_value, p.inputs['Coat Roughness'].default_value = coat, .15
    if glow:
        t.links.new(at.outputs[0], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = glow
    mesh.materials.append(m)
    mesh.update()
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(ob)
    if move is not None:
        ob.matrix_world = move
    return ob
