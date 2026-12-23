"""Ponteiro da roleta do King Rico: triângulo de ouro com uma pedra no meio.
Depois: python contorno.py <saida.png> <arquivo do jogo.webp>.
Uso: python ponteiro.py <saida.png> <altura em px> <amostras> [rubi|safira|ouro]"""
import bpy, math, sys, os
out, H, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
stone = sys.argv[4] if len(sys.argv) > 4 else 'rubi'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

def mat(name, color, rough, metal, coat=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .04
    return m
GOLD = mat('gold', (1.0, .66, .12), .20, 1)
STONE = {'rubi': mat('rubi', (.80, .004, .035), .14, .55, 1), 'safira': mat('safira', (.01, .10, .85), .16, .25, 1), 'ouro': mat('claro', (1, .80, .28), .16, 1)}[stone]

# Triângulo de cantos redondos apontando para baixo: o contorno que abraça três círculos.
# Recuar a borda é só diminuir os três raios, então ela tem a mesma largura em toda a volta.
BALLS = [((.66, .52), .40), ((-.66, .52), .40), ((0, -.86), .26)]
def inset(d, arc=26):
    q = []
    for k in range(3):
        (c, r), (a, ra), (b, rb) = BALLS[k], BALLS[k-1], BALLS[(k+1) % 3]
        def normal(p, rp, s, rs):           # lado de fora da reta que encosta nos círculos p e s
            dx, dy = s[0]-p[0], s[1]-p[1]; return math.atan2(dy, dx)-math.acos((rp-rs)/math.hypot(dx, dy))
        t0, t1 = normal(a, ra, c, r), normal(c, r, b, rb)
        while t1 < t0: t1 += 2*math.pi
        q += [(c[0]+(r-d)*math.cos(t0+(t1-t0)*i/arc), c[1]+(r-d)*math.sin(t0+(t1-t0)*i/arc)) for i in range(arc+1)]
    return q
P = inset(0); n = len(P); C = (0, .14); TOP, LOW = .92, -1.12
def shell(name, rings, m, close):
    V = []; F = []
    for pts, h in rings: V += [(x, -h, z) for x, z in pts]
    for k in range(len(rings)-1):
        for i in range(n):
            j = (i+1) % n; F.append((k*n+i, k*n+j, (k+1)*n+j, (k+1)*n+i))
    if close: V.append((C[0], -close, C[1])); F += [((len(rings)-1)*n+i, (len(rings)-1)*n+(i+1) % n, len(V)-1) for i in range(n)]
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.update(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)
W = .23                                   # largura da borda de ouro, meio cano
rim = [(P, 0)]+[(inset(W/2-W/2*math.cos(t)), .10+.24*math.sin(t)) for t in [math.pi*i/14 for i in range(15)]]+[(inset(W+.02), -.05)]
shell('rim', rim, GOLD, 0)
# Pedra lapidada: dois degraus inclinados e uma mesa plana. Cada lado reflete uma luz diferente.
base = inset(W-.02)
toward = lambda s, h: ([(C[0]+(x-C[0])*s, C[1]+(z-C[1])*s) for x, z in base], h)
shell('stone', [toward(1, .04), toward(.84, .24), toward(.58, .36)], STONE, .36)
for p in bpy.data.objects['stone'].data.polygons: p.use_smooth = False
# A cor clareia para cima, como luz atravessando a pedra.
nt = STONE.node_tree; b = nt.nodes['Principled BSDF']; co = nt.nodes.new('ShaderNodeTexCoord'); se = nt.nodes.new('ShaderNodeSeparateXYZ'); ra = nt.nodes.new('ShaderNodeValToRGB')
nt.links.new(co.outputs['Generated'], se.inputs[0]); nt.links.new(se.outputs['Z'], ra.inputs[0]); nt.links.new(ra.outputs[0], b.inputs['Base Color'])
DARK, LIGHT = {'rubi': ((.30, 0, .02), (.95, .006, .06)), 'safira': ((0, .03, .45), (.05, .35, 1)), 'ouro': ((1, .5, .06), (1, .85, .35))}[stone]
ra.color_ramp.elements[0].position = .05; ra.color_ramp.elements[0].color = (*DARK, 1); ra.color_ramp.elements[1].position = .95; ra.color_ramp.elements[1].color = (*LIGHT, 1)

def panel(loc, sx, sy, power, color):
    l = bpy.data.lights.new('p', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = power; l.color = color
    o = bpy.data.objects.new('p', l); o.location = loc; sc.collection.objects.link(o); o.rotation_euler = (-o.location).to_track_quat('-Z', 'Y').to_euler()
# A mesma luz da moeda (art-source/king-rico-coin).
panel((-2.6, -3.2, 3.2), 2.6, 2.6, 330, (1, .96, .86)); panel((3.4, -2.6, .6), .9, 4, 120, (1, .86, .62))
panel((0, -3.5, -3.4), 4, 1.2, 80, (1, .45, .12)); panel((0, 3, 3), 4, 2, 160, (1, .9, .7))
panel((-1.2, -6.5, 2.2), 3.2, 2.2, 260, (1, .93, .70))  # reflexo de frente: o ouro acende em vez de ficar marrom
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (.72, .36, .10, 1); bg.inputs[1].default_value = .9
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 2.24
eye = bpy.data.objects.new('c', cam); eye.location = (0, -6, (TOP+LOW)/2); eye.rotation_euler = (math.radians(90), 0, 0); sc.collection.objects.link(eye); sc.camera = eye
sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.render.resolution_x = H; sc.render.resolution_y = H; sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 3
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
