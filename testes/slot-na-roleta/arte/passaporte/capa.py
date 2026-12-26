"""Capa do passaporte do King Rico (Blender/Cycles), de frente, com o ouro e os painéis de luz da moeda aprovada (art-source/king-rico-coin/coin.py).
python -B capa.py saida largura amostras [versao=capa|fita|coroa] [nucleos=4]
Grava saida-luz.png (a peça) e saida-m1.png a -m4.png (que parte é cada ponto, para o acabamento em acaba.py)."""
import bpy, math, sys
import numpy as np
from mathutils import Vector
from medidas import A, B, COROA, FITA, IN, K, LOMBO, O0, O1, OA, OB, OG, OL, QA, QB, S, bx, fa, fx, gy, op
out, W, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); AQUI = __file__.rsplit('/', 1)[0]
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
GRUPO = {}

def mat(name, color, rough, metal=0., coat=0., emit=None, spec=.5):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .10; b.inputs['Specular IOR Level'].default_value = spec
    if emit: b.inputs['Emission Color'].default_value = (*emit[0], 1); b.inputs['Emission Strength'].default_value = emit[1]
    return m
def degrade(name, claro, escuro, rough, coat, passo=.36, spec=.5):
    """esmalte: cor mais clara no alto à esquerda e mais funda embaixo à direita, como o azul do escudo"""
    m = mat(name, claro, rough, 0, coat, None, spec); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    c = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); g = nt.nodes.new('ShaderNodeTexGradient'); r = nt.nodes.new('ShaderNodeValToRGB')
    mp.vector_type = 'POINT'; mp.inputs['Rotation'].default_value = (0, 0, math.radians(231.5)); mp.inputs['Scale'].default_value = (passo,) * 3; mp.inputs['Location'].default_value = (.5, 0, 0)
    nt.links.new(c.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
    r.color_ramp.interpolation = 'EASE'; e = r.color_ramp.elements; e[0].color = (*escuro, 1); e[1].color = (*claro, 1); return m
def ouro_desce(name, alto, baixo, y0, y1, rough=.19):
    """ouro amarelo claro no alto e laranja embaixo, como na moeda"""
    m = mat(name, alto, rough, 1.); nt = m.node_tree; b = nt.nodes['Principled BSDF']; c = nt.nodes.new('ShaderNodeNewGeometry'); se = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); r = nt.nodes.new('ShaderNodeValToRGB')
    mr.inputs['From Min'].default_value = y0; mr.inputs['From Max'].default_value = y1; nt.links.new(c.outputs['Position'], se.inputs[0]); nt.links.new(se.outputs[1], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], b.inputs['Base Color'])
    e = r.color_ramp.elements; e[0].color = (*baixo, 1); e[1].color = (*alto, 1); return m
GOLD = mat('ouro', (1., .66, .12), .22, 1.)
VERDE = degrade('verde', (.006, .230, .078), (.0012, .040, .017), .42, .28, .36, .12); PAINEL = degrade('painel', (.004, .170, .058), (.0008, .028, .012), .42, .22, .36, .10)
SULCO = mat('verde sulco', (.0006, .016, .007), .6, 0, 0, None, .05); DOBRA = mat('verde dobra', (.0014, .060, .022), .5, 0, 0, None, .08)
MAR = degrade('mar', (.012, .22, .86), (.002, .030, .26), .30, .55, 1.0, .2)

def poe(o, g, m=None):
    if m: o.data.materials.append(m)
    if g in ('verde', 'globo'): o.visible_glossy = False                 # o ouro não espelha a capa: a beirada dele saía esverdeada
    GRUPO[o.name] = g; return o
def soft(a, b, rs, n=24):
    """retângulo de cantos redondos; rs = raio de cada canto: cima-direita, cima-esquerda, baixo-esquerda, baixo-direita"""
    P = []
    for (sx, sy, a0), q in zip(((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)), rs):
        P += [(sx * (a - q) + q * math.cos(math.radians(a0 + 90 * i / n)), sy * (b - q) + q * math.sin(math.radians(a0 + 90 * i / n))) for i in range(n + 1)]
    return P
def plate(name, P, z, depth, bevel, m, g, x=0, y=0):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth; cu.bevel_depth = bevel; cu.bevel_resolution = 7; cu.offset = -bevel
    sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1); sp.use_cyclic_u = True
    for p, (u, v) in zip(sp.points, P): p.co = (u, v, 0, 1)
    o = bpy.data.objects.new(name, cu); o.location = (x, y, z); sc.collection.objects.link(o); return poe(o, g, m)
def tube(name, P, z, r, m, g, flat=1., x=0, y=0, fecha=True):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 14
    sp = cu.splines.new('POLY'); sp.points.add(len(P) - 1); sp.use_cyclic_u = fecha
    for p, (u, v) in zip(sp.points, P): p.co = (u, v, 0, 1)
    o = bpy.data.objects.new(name, cu); o.location = (x, y, z); o.scale.z = flat; sc.collection.objects.link(o); return poe(o, g, m)
def bola(x, y, z, r, m, g, flat=.85):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=r, location=(x, y, z)); o = bpy.context.object; o.scale.z = flat; bpy.ops.object.shade_smooth(); return poe(o, g, m)
def cone(x0, y0, r0, x1, y1, r1, z, m, g):
    d = Vector((x1 - x0, y1 - y0, 0)); bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=r0, radius2=r1, depth=d.length, location=((x0 + x1) / 2, (y0 + y1) / 2, z), rotation=d.to_track_quat('Z', 'Y').to_euler())
    o = bpy.context.object; bpy.ops.object.shade_smooth(); return poe(o, g, m)
def malha(name, V, F, m, g, liso=True):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update()
    if liso: me.polygons.foreach_set('use_smooth', [True] * len(F))
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return poe(o, g, m)
def circ(r, n=200): return [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)]

if not COROA:
    # ---- a capa, de frente, com a lombada marcada à esquerda
    CANTOS = (.16, .07, .07, .16)
    plate('capa', soft(A, B, CANTOS), -.020, .030, .030, VERDE, 'verde')
    sulco = -A + LOMBO
    plate('sulco', [(sulco + .010 * s, v) for s, v in ((1, B - .012), (-1, B - .012), (-1, -B + .012), (1, -B + .012))], .0405, .0004, 0, DOBRA, 'verde')
    tube('dobra', [(sulco + .019, B - .016), (sulco + .019, -B + .016)], .0385, .0085, VERDE, 'verde', 1., fecha=False)

    # ---- filete, centrado na parte da frente, à direita da lombada
    Z = .040
    plate('painel', soft(fa, bx, (.085,) * 4), .0405, .0006, 0, PAINEL, 'verde', fx, 0)
    tube('filete', soft(fa, bx, (.085,) * 4), Z + .006, .0195, GOLD, 'filete', 1., fx, 0)
    if not FITA:                                                       # o símbolo dos passaportes com chip, preso no filete de baixo
        hx, hy, qy = .118, .070, -bx; plate('placa', soft(hx, hy, (.022,) * 4), Z + .016, .008, .010, GOLD, 'placa', fx, qy)
        for sinal in (1, -1): plate('traço', [(sinal * .044, -.0085), (sinal * .118, -.0085), (sinal * .118, .0085), (sinal * .044, .0085)][::sinal], Z + .0352, .0004, 0, SULCO, 'traço', fx, qy)
        plate('disco', circ(.0440), Z + .0350, .0004, 0, SULCO, 'traço', fx, qy); plate('miolo', circ(.0275), Z + .0362, .0010, .0008, GOLD, 'placa', fx, qy)

    # ---- globo com os continentes de verdade
    d = np.load(AQUI + '/globo.npz'); alt, ter = d['altura'], d['terra']; N = 760; i = np.linspace(0, alt.shape[0] - 1, N).astype(int); alt, ter = alt[i][:, i][::-1], ter[i][:, i][::-1]
    R = .360 * K; gx = fx; v, u = np.mgrid[-1:1:N * 1j, -1:1:N * 1j]; r = np.hypot(u, v)
    some = np.clip((.985 - r) / .13, 0, 1); alt = alt * some * some * (3 - 2 * some)                        # a terra baixa antes do aro, senão passava por cima dele
    z = np.sqrt(np.clip(1.02 - r ** 2, 0, 9)) * .30 * R + alt * .026 * K; dentro = r <= 1.0
    idx = -np.ones((N, N), int); idx[dentro] = np.arange(dentro.sum()); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1).reshape(-1, 4); q = q[(q >= 0).all(1)]
    me = bpy.data.meshes.new('globo'); me.vertices.add(int(dentro.sum())); me.vertices.foreach_set('co', np.c_[u[dentro] * R, v[dentro] * R, z[dentro]].astype('f4').ravel())
    me.loops.add(len(q) * 4); me.loops.foreach_set('vertex_index', q.ravel().astype('i4')); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start', np.arange(0, len(q) * 4, 4, dtype='i4')); me.update(calc_edges=True)
    me.polygons.foreach_set('use_smooth', np.ones(len(q), bool)); at = me.attributes.new('terra', 'FLOAT', 'POINT'); at.data.foreach_set('value', ter[dentro].astype('f4').ravel())
    nt = MAR.node_tree; bs = nt.nodes['Principled BSDF']; gb = nt.nodes.new('ShaderNodeBsdfPrincipled'); mx = nt.nodes.new('ShaderNodeMixShader'); an = nt.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'terra'
    gb.inputs['Base Color'].default_value = (1., .66, .13, 1); gb.inputs['Metallic'].default_value = 1; gb.inputs['Roughness'].default_value = .33
    nt.links.new(an.outputs['Fac'], mx.inputs[0]); nt.links.new(bs.outputs[0], mx.inputs[1]); nt.links.new(gb.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['Material Output'].inputs[0])
    g = bpy.data.objects.new('globo', me); g.location = (gx, gy, Z - .004); sc.collection.objects.link(g); poe(g, 'globo', MAR)
    plate('fundo do globo', circ(R * 1.10), Z - .006, .004, .003, GOLD, 'aro', gx, gy)
    tube('aro', circ(R * 1.080), Z + .030, .037 * K, GOLD, 'aro', .95, gx, gy)

    # ---- o rastro da viagem: uma faixa só, de ouro com o miolo vermelho, como a curva de uma viagem de foguete. Sai fina de trás do globo, engrossa ao cruzar pela frente e afina de novo até a ponta
    RUBI = mat('rubi', (.62, .004, .010), .42, 0, .10, ((.80, .01, .02), .34), .15); ca, sa = math.cos(math.radians(OG)), math.sin(math.radians(OG))
    def orbita(q): t = math.pi * (O0 + (O1 - O0) * q); u, v = OA * R * math.cos(t), OB * R * math.sin(t); return Vector((gx + u * ca - v * sa, gy + u * sa + v * ca, Z + .092 - .080 * math.sin(t)))
    P = np.array([orbita(q) for q in np.linspace(0, 1, 6001)]); passo = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; passo /= passo[-1]      # caminho em passos iguais, para a largura subir e descer por igual
    NS, NC = 481, 33; w = np.linspace(0, 1, NS); P = np.stack([np.interp(w, passo, P[:, k]) for k in range(3)], -1); tg = np.gradient(P[:, :2], axis=0); tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    LARGO = OL * K * np.sin(np.pi * w)
    def faixa(name, meia, base, alto, m, g):
        """tira ao longo da órbita, abaulada: `meia` largura, altura da beira e quanto o meio sobe, ponto a ponto"""
        u = np.linspace(-1, 1, NC); V = np.zeros((NS, NC, 3)); V[..., 0] = P[:, None, 0] - tg[:, None, 1] * meia[:, None] * u; V[..., 1] = P[:, None, 1] + tg[:, None, 0] * meia[:, None] * u
        V[..., 2] = P[:, None, 2] + base[:, None] + alto[:, None] * np.sqrt(np.clip(1 - u * u, 0, 1)); i = np.arange(NS * NC).reshape(NS, NC); malha(name, V.reshape(-1, 3).tolist(), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4).tolist(), m, g)
    miolo = np.clip(LARGO * .60 - .0035 * K, 0, 1)                    # o vermelho acaba antes: as pontas são só de ouro
    faixa('rastro', LARGO, 0 * w, LARGO * .62, GOLD, 'conta'); faixa('miolo do rastro', miolo, LARGO * .50, miolo * .34, RUBI, 'rubi')

# ---- a coroa do jogo, no modelo da moeda (dono, 26/12): três pontas, de frente. O desenho é o de art-source/king-rico-coin/coin.py; aqui a chapa é um pouco abaulada e leva a safira
if COROA: s, cx, cy, cz = 1, 0, -.045, 0
else: s = S * K; cx, cy = gx, gy + R * 1.080 + .315 * s; cz = Z + .055
CLARO = ouro_desce('ouro da coroa', (1., .76, .22), (.92, .42, .04), cy - .42 * s, cy + .34 * s, .22); BOLA = mat('ouro das bolas', (1., .74, .20), .25, 1.)
def contorno(n=60):
    """a silhueta da moeda, com a base curva. As pontas entram nas bolas, para nenhuma parecer solta"""
    P = [(-.378, .152), (-.17, -.04), (0, .335), (.17, -.04), (.378, .152)] + [(.29 - .58 * i / n, -.33 - .045 * math.cos(math.pi * (i / n - .5))) for i in range(n + 1)]
    return np.array(P) * 1.12
def distancia(X, Y, P):
    """distância até a beirada, positiva por dentro"""
    d = np.full(X.shape, 9.); fora = np.zeros(X.shape, bool)
    for (x0, y0), (x1, y1) in zip(P, np.roll(P, -1, 0)):
        ex, ey = x1 - x0, y1 - y0; h = np.clip(((X - x0) * ex + (Y - y0) * ey) / (ex * ex + ey * ey), 0, 1); d = np.minimum(d, np.hypot(X - x0 - ex * h, Y - y0 - ey * h))
        fora ^= ((y0 > Y) != (y1 > Y)) & (X < (x1 - x0) * (Y - y0) / (y1 - y0 + 1e-12) + x0)
    return np.where(fora, d, -d)
NX, NY = 900, 860; xs_, ys_ = np.linspace(-.44, .44, NX), np.linspace(-.44, .40, NY); X, Y = np.meshgrid(xs_, ys_); D = distancia(X, Y, contorno()); BE, RE = .046, .034
def macio(t): t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)
ZC = .085 * np.sqrt(np.clip(1 - (1 - np.clip(D / BE, 0, 1)) ** 2, 0, 1)) - .016 * macio((D - BE) / RE) + .150 * (1 - (X / .42) ** 2)      # beirada redonda, um degrau miúdo para dentro e a chapa abaulada de lado a lado
dentro_ = D > 0; ix = -np.ones(D.shape, int); ix[dentro_] = np.arange(dentro_.sum()); q = np.stack([ix[:-1, :-1], ix[:-1, 1:], ix[1:, 1:], ix[1:, :-1]], -1).reshape(-1, 4); q = q[(q >= 0).all(1)]
malha('coroa', np.c_[cx + X[dentro_] * s, cy + Y[dentro_] * s, cz + ZC[dentro_] * s].tolist(), q.tolist(), CLARO, 'coroa')
for x, y, r in ((-.420, .190, .092), (0, .396, .105), (.420, .190, .092)): bola(cx + x * s, cy + y * s, cz + (.085 + .11 * (1 - (x / .42) ** 2)) * s, r * s, BOLA, 'faixa', .85)
def hexa(f, z, x0=0, y0=-.150): return [(cx + (x0 + .080 * f * math.cos(math.radians(a)) / math.cos(math.radians(30))) * s, cy + (y0 + .116 * f * math.sin(math.radians(a))) * s, z) for a in range(30, 390, 60)]
gz = cz + .232 * s; pl = [(x, y) for x, y, _ in hexa(1.40, 0)]; plate('engaste', pl, gz, .016 * s, .020 * s, GOLD, 'engaste')
V = hexa(1.0, gz + .036 * s) + hexa(.60, gz + .075 * s); AZUIS = {'topo': (.06, .46, 1.), 'alto': (.16, .66, 1.), 'meio': (.008, .14, .80), 'fundo': (.002, .045, .46), 'baixo': (.03, .40, 1.), 'mesa': (.006, .13, .84)}
for i, tom in enumerate(('topo', 'alto', 'meio', 'baixo', 'fundo', 'fundo')):                   # cada faceta com o seu azul, como na coroa da fita
    q = [V[i], V[(i + 1) % 6], V[6 + (i + 1) % 6], V[6 + i]]; malha('faceta', q, [(0, 1, 2, 3)], mat('safira ' + tom, AZUIS[tom], .22, 0, .12, (AZUIS[tom], .42), .1), 'gema', False)
malha('mesa', V[6:], [tuple(range(6))], mat('safira mesa', AZUIS['mesa'], .20, 0, .20, (AZUIS['mesa'], .50), .1), 'gema', False)

# ---- luz: os mesmos painéis da moeda, com a câmera de frente
def panel(loc, sx, sy, power, color):
    l = bpy.data.lights.new('p', 'AREA'); l.shape = 'ELLIPSE'; l.size = sx; l.size_y = sy; l.energy = power; l.color = color
    o = bpy.data.objects.new('p', l); o.location = loc; sc.collection.objects.link(o); o.rotation_euler = (-o.location).to_track_quat('-Z', 'Y').to_euler()
panel((-2.6, 3.2, 3.4), 2.4, 2.4, 260, (1, .96, .88)); panel((3.4, .6, 2.6), .9, 4, 70, (1, .88, .66)); panel((0, -3.4, 2.4), 4, 1.2, 150 if COROA else 46, (1, .62, .22) if COROA else (1, .50, .16)); panel((-.9, 1.3, 7.5), 5.6, 4.6, 46, (1, .97, .90))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
gr = nt.nodes.new('ShaderNodeTexGradient'); c = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); rr = nt.nodes.new('ShaderNodeValToRGB')
mp.inputs['Rotation'].default_value = (0, 0, math.radians(-90)); mp.inputs['Location'].default_value = (.5, 0, 0); mp.inputs['Scale'].default_value = (.5, .5, .5)
nt.links.new(c.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], gr.inputs[0]); nt.links.new(gr.outputs[0], rr.inputs[0]); nt.links.new(rr.outputs[0], bg.inputs[0])
e = rr.color_ramp.elements; e[0].color = (.34, .10, .01, 1); e[1].color = (1, .84, .52, 1); m = e.new(.5); m.color = (.66, .30, .05, 1); bg.inputs[1].default_value = .85

cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = QB; co = bpy.data.objects.new('c', cam); co.location = (0, 0, 9); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.max_bounces = 6; sc.render.resolution_x = W; sc.render.resolution_y = round(W * QB / QA); sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.render.threads_mode = 'FIXED'; sc.render.threads = int(op.get('nucleos', 4))
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
def grava(nome, n, limpa): sc.cycles.samples = n; sc.cycles.use_denoising = limpa; sc.render.filepath = f'{out}-{nome}.png'; bpy.ops.render.render(write_still=True)
grava('luz', samples, True)
# ---- que parte é cada ponto: quatro fotos de cor chapada, uma cor por grupo
for o in list(bpy.data.objects):
    if o.type == 'LIGHT': bpy.data.objects.remove(o)
bg.inputs[1].default_value = 0; sc.view_settings.view_transform = 'Raw'; sc.cycles.max_bounces = 0
def chapada(cor, terra=None):
    m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (*cor, 1); saida = em
    if terra is not None: e2 = nt.nodes.new('ShaderNodeEmission'); e2.inputs[0].default_value = (*terra, 1); an = nt.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'terra'; saida = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(an.outputs['Fac'], saida.inputs[0]); nt.links.new(em.outputs[0], saida.inputs[1]); nt.links.new(e2.outputs[0], saida.inputs[2])
    nt.links.new(saida.outputs[0], nt.nodes['Material Output'].inputs[0]); return m
for n, canais in (('m1', ((), ('verde',), ('mar',))), ('m2', (('filete', 'placa', 'traço'), ('aro',), ('coroa', 'faixa', 'engaste', 'gema'))), ('m3', (('terra',), ('engaste', 'gema'), ('gema', 'faixa'))), ('m4', (('conta',), ('rubi',), ()))):
    cor = lambda g: tuple(float(g in c) for c in canais); feito = {}
    for o in bpy.data.objects:
        if o.name in GRUPO: g = GRUPO[o.name]; m = feito.setdefault(g, chapada(cor('mar'), cor('terra')) if g == 'globo' else chapada(cor(g))); o.data.materials[0] = m
    grava(n, 24, False)
