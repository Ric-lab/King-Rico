"""Visor do King Rico. Uso: python visor.py <saida.png> <calmo|aceso> <largura_px> <amostras>"""
import bpy, math, sys
out, mode, W, samples = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
LIT = mode == 'aceso'
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
# 1 unidade = 100 px do palco. Quadro: 420 x 112.
FW, FH = 4.20, 1.12
def mat(name, color, rough, metal=0., coat=0., emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .06
    if emit: b.inputs['Emission Color'].default_value = (*emit[0], 1); b.inputs['Emission Strength'].default_value = emit[1]
    return m
GOLD = mat('gold', (1., .70, .13), .20, 1., 0, ((1., .46, .03), .16))
GOLD2 = mat('gold2', (1., .82, .34), .15, 1., 0, ((1., .55, .06), .12))
DARK = mat('dark', (.10, .022, .008), .6)
BAR = mat('bar', (.085, .012, .34), .5); BAR.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = .06
GEM = mat('gem', (.002, .035, .62), .10, 0, .25, ((.0, .05, .75), .22 if not LIT else .6))
def radial(name, inner, outer, strength, rough):
    m = mat(name, outer, rough); nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Specular IOR Level'].default_value = 0
    co = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); g = nt.nodes.new('ShaderNodeTexGradient'); r = nt.nodes.new('ShaderNodeValToRGB')
    g.gradient_type = 'SPHERICAL'; mp.inputs['Scale'].default_value = (.88, 2.1, 0); mp.inputs['Location'].default_value = (0, -.05, 0)
    nt.links.new(co.outputs['Object'], mp.inputs[0]); nt.links.new(mp.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], r.inputs[0])
    e = r.color_ramp.elements; e[0].color = (*outer, 1); e[1].color = (*inner, 1); e[1].position = .9
    r.color_ramp.interpolation = 'EASE'
    nt.links.new(r.outputs[0], b.inputs['Base Color']); nt.links.new(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = strength
    return m
PANEL = radial('panel', (.95, .035, .30), (.30, .0, .13), .5, .5) if LIT else radial('panel', (.17, .02, .50), (.022, .003, .10), .20, .5)
if LIT:
    # Raios de circo saindo do centro: a cor da lona da trinca.
    nt = PANEL.node_tree; b = nt.nodes['Principled BSDF']; ramp = [n for n in nt.nodes if n.type == 'VALTORGB'][0]; co = [n for n in nt.nodes if n.type == 'TEX_COORD'][0]
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = 14
    si = nt.nodes.new('ShaderNodeMath'); si.operation = 'SINE'; st = nt.nodes.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = -.12; st.inputs['From Max'].default_value = .12; st.inputs['To Max'].default_value = .30
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[7].default_value = (1., .22, .50, 1)
    nt.links.new(co.outputs['Object'], sep.inputs[0]); nt.links.new(sep.outputs[1], at.inputs[0]); nt.links.new(sep.outputs[0], at.inputs[1]); nt.links.new(at.outputs[0], mu.inputs[0]); nt.links.new(mu.outputs[0], si.inputs[0]); nt.links.new(si.outputs[0], st.inputs[0])
    nt.links.new(st.outputs[0], mix.inputs[0]); nt.links.new(ramp.outputs[0], mix.inputs[6]); nt.links.new(mix.outputs[2], b.inputs['Base Color']); nt.links.new(mix.outputs[2], b.inputs['Emission Color'])

def squircle(a, b, n, S=240):
    P = []
    for i in range(S):
        t = 2*math.pi*i/S; c, s = math.cos(t), math.sin(t)
        P.append((a*math.copysign(abs(c)**(2/n), c), b*math.copysign(abs(s)**(2/n), s)))
    return P
def plate(name, P, z, depth, bevel, m, y=0):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '2D'; cu.fill_mode = 'BOTH'; cu.extrude = depth; cu.bevel_depth = bevel; cu.bevel_resolution = 6
    sp = cu.splines.new('POLY'); sp.points.add(len(P)-1); sp.use_cyclic_u = True
    for p, (x, yy) in zip(sp.points, P): p.co = (x, yy, 0, 1)
    o = bpy.data.objects.new(name, cu); o.location = (0, y, z); sc.collection.objects.link(o); cu.materials.append(m); return o
def tube(name, P, z, r, m, y=0, flat=1.):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = r; cu.bevel_resolution = 14
    sp = cu.splines.new('POLY'); sp.points.add(len(P)-1); sp.use_cyclic_u = True
    for p, (x, yy) in zip(sp.points, P): p.co = (x, yy, 0, 1)
    o = bpy.data.objects.new(name, cu); o.location = (0, y, z); o.scale.z = flat; sc.collection.objects.link(o); cu.materials.append(m); return o
def tray(a, top, bottom, r, S=24):
    # Topo reto (encaixa sob o trilho dos rolos), cantos de baixo redondos.
    P = [(-a, top), (a, top)]
    P += [(a-r+r*math.cos(-t*math.pi/2/S), bottom+r+r*math.sin(-t*math.pi/2/S)) for t in range(S+1)]
    P += [(-a+r-r*math.sin(t*math.pi/2/S), bottom+r-r*math.cos(t*math.pi/2/S)) for t in range(S+1)]
    return P[::-1]
# Barra: esmalte roxo com friso de ouro.
plate('barback', tray(1.985, .30, -.262, .22), -.10, .03, .0, DARK)
plate('bar', tray(1.93, .30, -.205, .17), -.06, .03, .02, BAR)
tube('bartrim', tray(1.925, .33, -.205, .18), -.01, .042, GOLD, flat=.9)
# Placa: silhueta macia, aro gordo, filete interno e painel afundado.
A, B, N = 1.12, .385, 5.
plate('back', squircle(A+.045, B+.045, N), .06, .05, .0, DARK, -.012)
tube('rim', squircle(A-.030, B-.030, N), .20, .066, GOLD, flat=.95)
tube('lip', squircle(A-.112, B-.108, N), .19, .017, GOLD2)
plate('panel', squircle(A-.10, B-.095, N), .13, .01, .0, PANEL)
# Safiras lapidadas nas duas pontas do aro.
def gem(x):
    def ell(k, S=64): return [(k*.082*math.cos(2*math.pi*i/S), k*.112*math.sin(2*math.pi*i/S)) for i in range(S)]
    o = plate('bezelback', ell(1.36), .22, .05, .0, DARK); o.location.x = x
    o = plate('bezelin', ell(1.12), .25, .04, .012, GOLD); o.location.x = x
    o = tube('bezel', ell(1.14), .30, .024, GOLD2); o.location.x = x
    K = 12; V = []; F = []
    for r, z in ((1., .30), (.84, .355), (.50, .385)):
        off = math.pi/K if r == .84 else 0
        V += [(x+r*.088*math.cos(2*math.pi*i/K+off), r*.118*math.sin(2*math.pi*i/K+off), z) for i in range(K)]
    for q in (0, 1):
        for i in range(K):
            a, b = q*K+i, q*K+(i+1) % K; c, d = (q+1)*K+i, (q+1)*K+(i+1) % K
            if q == 0: F += [(a, b, c), (b, d, c)]
            else: F += [(a, b, d), (a, d, c)]
    F.append(tuple(range(2*K, 3*K)))
    me = bpy.data.meshes.new('gem'); me.from_pydata(V, [], F); g = bpy.data.objects.new('gem', me); sc.collection.objects.link(g); me.materials.append(GEM)
for x in (-1.09, 1.09): gem(x)

def panel(loc, sx, sy, power, color):
    l = bpy.data.lights.new('p', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = power; l.color = color
    o = bpy.data.objects.new('p', l); o.location = loc; sc.collection.objects.link(o); o.rotation_euler = (-o.location).to_track_quat('-Z', 'Y').to_euler()
panel((0, 3.2, 3.0), 6, 1.1, 230, (1, .97, .88))
panel((-2.6, 1.6, 4.4), 1.6, 1.6, 60, (1, .94, .82))
panel((0, -3.4, 1.8), 6, .8, 60, (1, .50, .16))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
g = nt.nodes.new('ShaderNodeTexGradient'); c = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); r = nt.nodes.new('ShaderNodeValToRGB')
mp.inputs['Rotation'].default_value = (0, 0, math.radians(-90)); mp.inputs['Location'].default_value = (.5, 0, 0); mp.inputs['Scale'].default_value = (.5, .5, .5)
nt.links.new(c.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], r.inputs[0]); nt.links.new(r.outputs[0], bg.inputs[0])
e = r.color_ramp.elements; e[0].color = (.42, .14, .012, 1); e[1].color = (1, .84, .52, 1); m = e.new(.5); m.color = (.80, .40, .07, 1); bg.inputs[1].default_value = 1.2
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = FW; co = bpy.data.objects.new('c', cam); co.location = (0, 0, 6); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 5
sc.render.resolution_x = W; sc.render.resolution_y = round(W*FH/FW); sc.render.film_transparent = True
sc.view_settings.view_transform = 'Standard'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
sc.render.filepath = out; bpy.ops.render.render(write_still=True)
