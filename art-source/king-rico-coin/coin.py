"""Moeda do King Rico: modelo e sequência de giro. Uso: python coin.py <saida> <tamanho> <amostras> <frames...|all>"""
import bpy, math, sys, os
out, size, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
N = 24
which = range(N) if sys.argv[4] == 'all' else [int(x) for x in sys.argv[4].split(',')]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
root = bpy.data.objects.new('Coin', None); sc.collection.objects.link(root)

def mat(name, color, rough, metal=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    return m
GOLD = mat('gold', (1.0, .66, .12), .20)
FIELD = mat('field', (.95, .42, .03), .36)
CROWN = mat('crown', (1.0, .76, .22), .17)

def add(name, verts, faces, m, bevel=0, seg=3, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); o.parent = root
    me.materials.append(m)
    for p in me.polygons: p.use_smooth = smooth
    if bevel:
        b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = seg; b.limit_method = 'ANGLE'; b.angle_limit = math.radians(35)
        w = o.modifiers.new('w', 'WEIGHTED_NORMAL'); w.keep_sharp = False
    return o

# Perfil torneado: borda alta e gorda, com serrilha na lateral. Eixo da moeda = Y.
T = .15
def lathe(profile, m, name, ridges=0):
    S = 288; V = []; F = []
    for i in range(S):
        a = 2*math.pi*i/S
        for r, y, rid in profile:
            rr = r - (.022*(.5+.5*math.cos(a*ridges)) if rid else 0)
            V.append((rr*math.cos(a), y, rr*math.sin(a)))
    k = len(profile)
    for i in range(S):
        for j in range(k-1):
            a, b = i*k+j, ((i+1) % S)*k+j
            F.append((a, a+1, b+1, b))
    return add(name, V, F, m)
def arc(cx, cy, r, a0, a1, n, rid=False):
    return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)), cy+r*math.sin(math.radians(a0+(a1-a0)*i/n)), rid) for i in range(n+1)]
half = [(.735, T*.30, 0), (.745, T*.42, 0)] + arc(.795, T*.62, .055, 180, 90, 8) + arc(.925, T*.62-.012, .067, 90, 15, 10)
rim = half + [(1.0, T*.42, 1), (1.0, -T*.42, 1)] + [(r, -y, k) for r, y, k in reversed(half)]
lathe(rim, GOLD, 'rim', 72)
for s in (1, -1):
    V = [(0, s*T*.36, 0)]; F = []; S = 128
    rings = [(.3, .36), (.55, .33), (.74, .30)]
    for r, y in rings:
        V += [(r*math.cos(2*math.pi*i/S), s*T*y, r*math.sin(2*math.pi*i/S)) for i in range(S)]
    for i in range(S):
        F.append((0, 1+i, 1+(i+1) % S))
        for q in range(len(rings)-1): F.append((1+q*S+i, 1+(q+1)*S+i, 1+(q+1)*S+(i+1) % S, 1+q*S+(i+1) % S))
    add('field', V, F, FIELD)
    # Coroa em relevo, com a base curva e as três bolas da arte oficial.
    top = [(-.36, .10), (-.17, -.04), (0, .28), (.17, -.04), (.36, .10)]
    base = [(.29-.58*i/12, -.33-.045*math.cos(math.pi*(i/12-.5))) for i in range(13)]
    P = [(x*1.12, z*1.12) for x, z in top+base]; n = len(P); d0, d1 = T*.30, T*.36+.085
    V = [(x, s*d0, z) for x, z in P]+[(x, s*d1, z) for x, z in P]
    add('crown', V, [tuple(range(n)), tuple(range(n, 2*n))]+[(i, (i+1) % n, n+(i+1) % n, n+i) for i in range(n)], CROWN, .05, 7)
    for x, z, r in ((-.40, .19, .092), (0, .385, .105), (.40, .19, .092)):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=r, location=(x*1.06, s*(T*.36+.045), z*1.06))
        o = bpy.context.object; o.scale.y = .85; o.parent = root; o.data.materials.append(CROWN); bpy.ops.object.shade_smooth()
for o in list(sc.objects):
    if o.type == 'MESH' and o.name.startswith(('rim', 'field', 'crown')):
        bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); o.select_set(False)

# Estúdio: três painéis para reflexos limpos; fundo quente para o ouro nunca ficar cinza.
def panel(loc, sx, sy, power, color):
    l = bpy.data.lights.new('p', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = power; l.color = color
    o = bpy.data.objects.new('p', l); o.location = loc; sc.collection.objects.link(o)
    o.rotation_euler = (-o.location).to_track_quat('-Z', 'Y').to_euler()
panel((-2.6, -3.2, 3.2), 2.6, 2.6, 330, (1, .96, .86))
panel((3.4, -2.6, .6), .9, 4, 120, (1, .86, .62))
panel((0, -3.5, -3.4), 4, 1.2, 80, (1, .45, .12))
panel((0, 3, 3), 4, 2, 160, (1, .9, .7))
# Painel que só a face de frente reflete: a moeda acende a cada meia volta.
panel((0, -7.4, -3.6), 5.5, 3.2, 190, (1, .90, .62))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree
bg = nt.nodes['Background']; g = nt.nodes.new('ShaderNodeTexGradient'); c = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); r = nt.nodes.new('ShaderNodeValToRGB')
mp.inputs['Rotation'].default_value = (0, math.radians(90), 0); mp.inputs['Location'].default_value = (.5, 0, 0); mp.inputs['Scale'].default_value = (.5, .5, .5)
nt.links.new(c.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0])
e = r.color_ramp.elements; e[0].color = (.30, .085, .01, 1); e[1].color = (1, .80, .46, 1); m = e.new(.5); m.color = (.62, .25, .04, 1)
bg.inputs[1].default_value = .85

cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 2.14
co = bpy.data.objects.new('c', cam); co.location = (0, -6, 0); co.rotation_euler = (math.radians(90), 0, 0); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.render.resolution_x = sc.render.resolution_y = size; sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
os.makedirs(out, exist_ok=True)
# Meia volta basta: os dois lados são iguais. A inclinação mostra a borda no meio do giro.
for f in which:
    root.rotation_mode = 'XYZ'; root.rotation_euler = (math.radians(14), 0, math.pi*f/N)
    sc.render.filepath = f'{out}/{f:02d}.png'; bpy.ops.render.render(write_still=True)
if '--blend' in sys.argv: root.rotation_euler = (0, 0, 0); bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(sys.argv[sys.argv.index('--blend')+1]))
