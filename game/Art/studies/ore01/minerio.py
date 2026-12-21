# King Rico / isolated raw ore study. blender -b -t 2 -P minerio.py
import bpy as b,bmesh as bm,random,math,os
from mathutils import Vector as V
from math import sin,cos,pi
b.ops.wm.read_factory_settings(use_empty=True)
s=b.context.scene
rand=random.Random(89)
def rgb(h):
 return tuple((int(h[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
def mat(name,h,metal,rough):
 m=b.data.materials.new(name);m.diffuse_color=rgb(h);m.use_nodes=True
 p=m.node_tree.nodes['Principled BSDF']
 for key,val in [('Base Color',rgb(h)),('Metallic',metal),('Roughness',rough),('Coat Weight',.18),('Coat Roughness',.24)]:p.inputs[key].default_value=val
 m.metallic=metal;m.roughness=rough
 return m
rock=mat('KR_Basalt','28375b',.36,.39)
steel=mat('KR_Slate','425985',.46,.34)
gold=mat('KR_Pyrite','ffa822',.74,.245)
ore=[]
def solid(name,pts,material,bevel,segments=1):
 a=bm.new()
 for p in pts:a.verts.new(p)
 out=bm.ops.convex_hull(a,input=list(a.verts))
 bm.ops.delete(a,geom=[v for v in a.verts if not v.link_faces],context='VERTS')
 bm.ops.recalc_face_normals(a,faces=list(a.faces))
 mesh=b.data.meshes.new(name);a.to_mesh(mesh);a.free();mesh.materials.append(material)
 o=b.data.objects.new(name,mesh);s.collection.objects.link(o)
 mod=o.modifiers.new('Arrestas','BEVEL');mod.width=bevel;mod.segments=segments;mod.use_clamp_overlap=False;mod.harden_normals=True
 mod.angle_limit=.22
 for f in mesh.polygons:f.use_smooth=False
 norm=o.modifiers.new('Normals','WEIGHTED_NORMAL');norm.keep_sharp=True;norm.weight=70
 ore.append(o);return o
def boulder(c,r,phase,material):
 pts=[]
 for k,(z,sz,n) in enumerate([(-.83,.58,5),(-.28,1,8),(.42,.88,7),(.86,.46,5)]):
  for i in range(n):
   t=phase+i*2*pi/n+.32*k+rand.uniform(-.14,.14)
   rad=sz*rand.uniform(.87,1.09)
   pts.append(V(c)+V((cos(t)*rad*r[0],sin(t)*rad*r[1],(z+rand.uniform(-.105,.105))*r[2])))
 return solid('Basalto',pts,material,.058*min(r))
core=boulder((0,0,0),(1,.88,.91),.32,rock)
boulder((-.57,-.22,-.19),(.55,.57,.57),.1,steel)
boulder((.49,.1,-.29),(.59,.65,.53),.23,rock)
boulder((.13,-.59,-.355),(.48,.35,.38),1.14,steel)
boulder((-.3,.27,.4),(.59,.5,.57),.81,steel)
b.context.view_layer.update()
def nugget(d,size,rot):
 n=V(d).normalized();origin=n*3
 hits=[]
 for o in ore:
  if o.name.startswith('Basalto'):
   hit,pos,normal,_=o.ray_cast(origin,-n)
   if hit:hits.append((pos.dot(n),pos,normal))
 if not hits:return
 _,pos,normal=max(hits,key=lambda h:h[0]);axis=(n*.72+normal*.28).normalized()
 x=axis.orthogonal().normalized();y=axis.cross(x)
 u=x*cos(rot)+y*sin(rot);v=axis.cross(u)
 pts=[]
 for z,scale in [(-.76,.89),(.12,1),(.58,.76)]:
  for i,(a,c) in enumerate([(-1,-.73),(.74,-.92),(1,.61),(-.6,.96)]):
   pts.append(pos+size*(u*(a*scale)+v*(c*scale*.81)+axis*(z+a*.12)))
 solid('Pirita',pts,gold,.14*size)
for d,r,t in [
 ((.05,-1,.73),.25,.2),((.48,-1,.55),.16,.5),((.6,-1,.21),.105,.65),
 ((-.4,-1,.84),.102,.34),((.4,-.2,1),.16,-.4),((.64,-.17,1),.082,.14),
 ((1,-.22,-.04),.21,.32),((1,.19,.06),.11,.92),((-.6,-1,-.29),.116,.1),
 ((-.91,.14,.27),.2,.51),((-.87,.42,.12),.1,.8),((-.3,.9,.66),.25,.2),
 ((.06,1,.43),.134,1),((.63,.88,-.41),.19,.4),((.18,-.7,-1),.18,.26),
 ((-.4,.3,-1),.22,.1),((-.16,.15,-1),.105,-.18)]:nugget(d,r,t)
b.ops.object.select_all(action='SELECT');b.context.view_layer.objects.active=core
b.ops.object.convert(target='MESH');b.ops.object.join()
core.name='RawOre';core.data.name='RawOre'
for v in core.data.vertices:v.co*=.19
core.data.update()
print('TRIS',sum(len(f.vertices)-2 for f in core.data.polygons))
b.ops.export_scene.fbx(filepath=os.path.abspath('RawOre.fbx'),use_selection=True,add_leaf_bones=False,axis_forward='-Z',axis_up='Y',bake_anim=False)
b.ops.export_scene.gltf(filepath=os.path.abspath('RawOre.glb'),use_selection=True,export_format='GLB')
def point(o,target=(0,0,0)):o.rotation_euler=(V(target)-o.location).to_track_quat('-Z','Y').to_euler()
def light(p,power,size,h):
 b.ops.object.light_add(type='AREA',location=p);l=b.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.data.color=rgb(h)[:3];point(l)
light((-.44,-.42,.85),19,.52,'fff1d5')
light((.53,-.4,.28),8,.5,'b9e5ff')
light((-.13,.55,.4),19,.45,'94caff')
light((-.5,-.14,.01),3,.2,'c0a0ff')
b.ops.object.camera_add(location=(.65,-1.45,.82));cam=b.context.object;point(cam,(0,0,.012));cam.data.type='ORTHO';cam.data.ortho_scale=.56;s.camera=cam
b.ops.mesh.primitive_plane_add(size=20,location=(0,0,min(v.co.z for v in core.data.vertices)+.009))
b.context.object.data.materials.append(mat('Estudio','352863',.0,.92))
s.world=b.data.worlds.new('Studio');s.world.color=(.2,.2,.29)
s.render.engine='CYCLES';s.cycles.samples=int(os.getenv("SPP","84"));s.cycles.max_bounces=2;s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.045;s.cycles.sample_clamp_indirect=2;s.cycles.use_denoising=False
s.render.resolution_x=s.render.resolution_y=int(os.getenv('SIZE','480'))
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.render.filepath=os.path.abspath('Minerio.png')
b.ops.object.select_all(action='DESELECT');core.select_set(True);b.context.view_layer.objects.active=core
b.context.preferences.filepaths.save_version=0
b.ops.wm.save_as_mainfile(filepath=os.path.abspath('Minerio.blend'))
b.ops.render.render(write_still=True)
s.render.resolution_x=s.render.resolution_y=26
s.cycles.samples=64
s.render.filepath=os.path.abspath('Minerio-26px.png')
b.ops.render.render(write_still=True)
