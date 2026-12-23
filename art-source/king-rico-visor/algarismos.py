"""Algarismos do visor. Uso: python algarismos.py <saida.png> <px_por_celula> <amostras>. Uma linha de 13 células: 0-9 . , +"""
import bpy, math, sys
out, cell, samples = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); CH = '0123456789.,+'
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
font = bpy.data.fonts.load('//baloo.ttf' if False else __file__.rsplit('/', 1)[0]+'/baloo.ttf')
m = bpy.data.materials.new('num'); m.use_nodes = True; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .24; b.inputs['Coat Weight'].default_value = .5
co = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange'); r = nt.nodes.new('ShaderNodeValToRGB')
mr.inputs['From Min'].default_value = -.02; mr.inputs['From Max'].default_value = .66
nt.links.new(co.outputs['Object'], sep.inputs[0]); nt.links.new(sep.outputs[1], mr.inputs[0]); nt.links.new(mr.outputs[0], r.inputs[0])
e = r.color_ramp.elements; e[0].color = (1., .50, .03, 1); e[1].color = (1., .97, .74, 1); k = e.new(.45); k.color = (1., .82, .16, 1)
nt.links.new(r.outputs[0], b.inputs['Base Color']); nt.links.new(r.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = .34
d = bpy.data.materials.new('edge'); d.use_nodes = True; q = d.node_tree.nodes['Principled BSDF']; q.inputs['Base Color'].default_value = (.045, .004, .07, 1); q.inputs['Roughness'].default_value = 1; q.inputs['Specular IOR Level'].default_value = 0
def text(ch, x, z, ext, bev, off, mt, y=0):
    t = bpy.data.curves.new(ch, 'FONT'); t.body = ch; t.font = font; t.align_x = 'CENTER'; t.extrude = ext; t.bevel_depth = bev; t.bevel_resolution = 5; t.offset = off; t.resolution_u = 10
    o = bpy.data.objects.new(ch, t); o.location = (x, y, z); o.data.materials.append(mt); sc.collection.objects.link(o)
for i, ch in enumerate(CH):
    x = (i-(len(CH)-1)/2)*.86
    text(ch, x, .06, .035, .040, -.034, m)
    for dy in (0, -.022, -.045): text(ch, x, -.05, .01, .055, .0, d, dy)
def panel(loc, sx, sy, power, color):
    l = bpy.data.lights.new('p', 'AREA'); l.shape = 'RECTANGLE'; l.size = sx; l.size_y = sy; l.energy = power; l.color = color
    o = bpy.data.objects.new('p', l); o.location = loc; sc.collection.objects.link(o); o.rotation_euler = (-o.location).to_track_quat('-Z', 'Y').to_euler()
panel((0, 3.4, 3.2), 14, 1.2, 520, (1, .97, .9)); panel((0, -3, 3), 14, 1, 90, (1, .7, .4))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, .86, .62, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .45
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = .86*len(CH); c = bpy.data.objects.new('c', cam); c.location = (0, .30, 6); sc.collection.objects.link(c); sc.camera = c
sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 4
sc.render.resolution_x = cell*len(CH); sc.render.resolution_y = round(cell*.98/.86); sc.render.film_transparent = True; sc.view_settings.view_transform = 'Standard'; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = out; bpy.ops.render.render(write_still=True)
