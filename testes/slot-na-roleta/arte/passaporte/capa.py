"""Capa do passaporte do King Rico (Blender/Cycles), de frente, com o ouro e os painéis de luz da moeda aprovada (art-source/king-rico-coin/coin.py).
python -B capa.py saida largura amostras [versao=capa|fita] [nucleos=4]
Grava saida-luz.png (a peça) e saida-m1.png a -m4.png (que parte é cada ponto, para o acabamento em acaba.py)."""
import bpy, math, sys
import numpy as np
from mathutils import Vector
from medidas import A, B, C0, C1, E2, IN, K, LOMBO, O0, O1, OA, OB, OG, QA, QB, S, bx, fa, fx, gy, op
out, W, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); AQUI = __file__.rsplit('/', 1)[0]; CHIP = op.get('versao', 'capa') == 'capa'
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
VERDE2 = mat('verde fundo', (.003, .100, .036), .5, 0, 0, ((.004, .16, .05), .20), .1); SULCO = mat('verde sulco', (.0006, .016, .007), .6, 0, 0, None, .05); DOBRA = mat('verde dobra', (.0014, .060, .022), .5, 0, 0, None, .08)
PAPEL = mat('papel', (.92, .88, .76), .7, 0, 0, ((1., .95, .82), .10), .1); MAR = degrade('mar', (.012, .22, .86), (.002, .030, .26), .30, .55, 1.0, .2)

def poe(o, g, m=None):
    if m: o.data.materials.append(m)
    if g in ('verde', 'fundo', 'papel', 'globo'): o.visible_glossy = False                 # o ouro não espelha a capa: a beirada dele saía esverdeada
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

# ---- o caderno: contracapa, folhas e capa, com a lombada marcada à esquerda
CANTOS = (.16, .07, .07, .16)
plate('contracapa', soft(A, B, CANTOS), -.22, .026, .024, VERDE2, 'fundo', E2, -E2)
for i in range(3):                                              # as folhas aparecem à direita e embaixo
    k = E2 * (.23 + .18 * i); plate(f'folha{i}', soft(A - .010, B - .010, (.150, .06, .06, .150)), -.080 - .036 * i, .0080, .0060, PAPEL, 'papel', k + .010, -k - .010)
plate('capa', soft(A, B, CANTOS), -.020, .030, .030, VERDE, 'verde')
sulco = -A + LOMBO
plate('sulco', [(sulco + .010 * s, v) for s, v in ((1, B - .012), (-1, B - .012), (-1, -B + .012), (1, -B + .012))], .0405, .0004, 0, DOBRA, 'verde')
tube('dobra', [(sulco + .019, B - .016), (sulco + .019, -B + .016)], .0385, .0085, VERDE, 'verde', 1., fecha=False)

# ---- filete, centrado na parte da frente, à direita da lombada
Z = .040
plate('painel', soft(fa, bx, (.085,) * 4), .0405, .0006, 0, PAINEL, 'verde', fx, 0)
tube('filete', soft(fa, bx, (.085,) * 4), Z + .006, .0195, GOLD, 'filete', 1., fx, 0)
if CHIP:                                                         # o símbolo dos passaportes com chip, preso no filete de baixo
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

# ---- o rastro da viagem: contas de ouro com o miolo vermelho, em fila, como a curva de uma viagem de foguete. Sai miúdo de trás do globo, cruza pela frente e cresce até a ponta
RUBI = mat('rubi', (.74, .006, .014), .34, 0, .10, ((.80, .01, .02), .45), .2); ca, sa = math.cos(math.radians(OG)), math.sin(math.radians(OG))
def orbita(q): t = math.pi * (O0 + (O1 - O0) * q); u, v = OA * R * math.cos(t), OB * R * math.sin(t); return Vector((gx + u * ca - v * sa, gy + u * sa + v * ca, Z + .092 - .080 * math.sin(t)))
q = 0; raio = lambda q: (C0 + (C1 - C0) * q ** 1.25) * K; onde = orbita(0)
while q < 1:
    r = raio(q); x, y, z = onde; bola(x, y, z, r, GOLD, 'conta', .62); bola(x, y, z + .28 * r, .64 * r, RUBI, 'rubi', .80)
    while q < 1 and (orbita(q) - onde).length < (r + raio(q)) * 1.04: q += .0005
    onde = orbita(q)

# ---- a coroa do jogo, nas proporções do símbolo da fita: cones com bolas, faixa e safira sextavada
s = S * K; cx, cy = gx, gy + R * 1.080 + .305 * s; cz = Z + .055
CLARO = ouro_desce('ouro da coroa', (1., .76, .22), (.92, .42, .04), cy - .10 * s, cy + .34 * s, .30); FAIXA = ouro_desce('ouro da faixa', (1., .72, .18), (.94, .44, .05), cy - .34 * s, cy - .10 * s, .30)
BOLA = mat('ouro das bolas', (1., .74, .20), .25, 1.); P3 = lambda x, y: (cx + x * s, cy + y * s)
for lado in (1, -1):
    cone(*P3(.165 * lado, -.12), .070 * s, *P3(.228 * lado, .10), .030 * s, cz - .02 * s, CLARO, 'coroa'); bola(*P3(.230 * lado, .130), cz - .01 * s, .054 * s, BOLA, 'coroa', 1)
    cone(*P3(.292 * lado, -.16), .118 * s, *P3(.408 * lado, .165), .046 * s, cz + .03 * s, CLARO, 'coroa'); bola(*P3(.420 * lado, .215), cz + .04 * s, .083 * s, BOLA, 'coroa', 1)
cone(*P3(0, -.16), .205 * s, *P3(0, .39), .056 * s, cz + .10 * s, CLARO, 'coroa'); bola(*P3(0, .465), cz + .10 * s, .104 * s, BOLA, 'coroa', 1)
perfil = [(-.345, -.05), (-.345, .000), (-.338, .014), (-.322, .026), (-.302, .031), (-.282, .026), (-.268, .012), (-.262, .000), (-.230, -.004), (-.190, -.005), (-.152, -.002), (-.146, .008), (-.134, .016), (-.120, .016), (-.108, .008), (-.102, -.006), (-.100, -.06)]
T = 97; V = []; F = []
for j, (y, dr) in enumerate(perfil):
    for i in range(T):
        t = math.radians(-90 + 180 * i / (T - 1)); r = .400 + dr; V.append((cx + r * math.sin(t) * s, cy + (y - .052 * math.cos(t)) * s, cz + r * math.cos(t) * .62 * s))
        if j and i: k = j * T + i; F.append((k - T - 1, k - T, k, k - 1))
malha('faixa', V, F, FAIXA, 'faixa')
def hexa(f, z, x0=0, y0=-.075): return [(cx + (x0 + .100 * f * math.cos(math.radians(a)) / math.cos(math.radians(30))) * s, cy + (y0 + .150 * f * math.sin(math.radians(a))) * s, z) for a in range(30, 390, 60)]
gz = cz + .30 * s; pl = [(x, y) for x, y, _ in hexa(1.42, 0)]; plate('engaste', pl, gz, .020 * s, .022 * s, GOLD, 'engaste')
V = hexa(1.0, gz + .040 * s) + hexa(.60, gz + .085 * s); AZUIS = {'topo': (.06, .46, 1.), 'alto': (.16, .66, 1.), 'meio': (.008, .10, .66), 'fundo': (.002, .030, .34), 'baixo': (.03, .40, 1.), 'mesa': (.004, .060, .58)}
for i, tom in enumerate(('topo', 'alto', 'meio', 'baixo', 'fundo', 'fundo')):                   # cada faceta com o seu azul, como na coroa da fita
    q = [V[i], V[(i + 1) % 6], V[6 + (i + 1) % 6], V[6 + i]]; malha('faceta', q, [(0, 1, 2, 3)], mat('safira ' + tom, AZUIS[tom], .22, 0, .12, (AZUIS[tom], .42), .1), 'gema', False)
malha('mesa', V[6:], [tuple(range(6))], mat('safira mesa', AZUIS['mesa'], .20, 0, .20, (AZUIS['mesa'], .50), .1), 'gema', False)

# ---- luz: os mesmos painéis da moeda, com a câmera de frente
def panel(loc, sx, sy, power, color):
    l = bpy.data.lights.new('p', 'AREA'); l.shape = 'ELLIPSE'; l.size = sx; l.size_y = sy; l.energy = power; l.color = color
    o = bpy.data.objects.new('p', l); o.location = loc; sc.collection.objects.link(o); o.rotation_euler = (-o.location).to_track_quat('-Z', 'Y').to_euler()
panel((-2.6, 3.2, 3.4), 2.4, 2.4, 260, (1, .96, .88)); panel((3.4, .6, 2.6), .9, 4, 70, (1, .88, .66)); panel((0, -3.4, 2.4), 4, 1.2, 46, (1, .50, .16)); panel((-.9, 1.3, 7.5), 5.6, 4.6, 46, (1, .97, .90))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
gr = nt.nodes.new('ShaderNodeTexGradient'); c = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); rr = nt.nodes.new('ShaderNodeValToRGB')
mp.inputs['Rotation'].default_value = (0, 0, math.radians(-90)); mp.inputs['Location'].default_value = (.5, 0, 0); mp.inputs['Scale'].default_value = (.5, .5, .5)
nt.links.new(c.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], gr.inputs[0]); nt.links.new(gr.outputs[0], rr.inputs[0]); nt.links.new(rr.outputs[0], bg.inputs[0])
e = rr.color_ramp.elements; e[0].color = (.34, .10, .01, 1); e[1].color = (1, .84, .52, 1); m = e.new(.5); m.color = (.66, .30, .05, 1); bg.inputs[1].default_value = .85

cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = QB; co = bpy.data.objects.new('c', cam); co.location = (E2 / 2, -E2 / 2, 9); sc.collection.objects.link(co); sc.camera = co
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
for n, canais in (('m1', (('papel',), ('verde', 'fundo'), ('mar',))), ('m2', (('filete', 'placa', 'traço'), ('aro',), ('coroa', 'faixa', 'engaste', 'gema'))), ('m3', (('terra',), ('engaste', 'gema'), ('gema', 'faixa'))), ('m4', (('conta',), ('rubi',), ()))):
    cor = lambda g: tuple(float(g in c) for c in canais); feito = {}
    for o in bpy.data.objects:
        if o.name in GRUPO: g = GRUPO[o.name]; m = feito.setdefault(g, chapada(cor('mar'), cor('terra')) if g == 'globo' else chapada(cor(g))); o.data.materials[0] = m
    grava(n, 24, False)
