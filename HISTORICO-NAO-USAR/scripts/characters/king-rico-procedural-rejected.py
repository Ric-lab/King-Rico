"""REJECTED by owner, 28/11/2026. Historical reproduction only, NEVER final art.
Do not use this procedural anatomy as the base of King Rico.
Requires --reproduce-rejected to prevent accidental rebuilding.
"""
import argparse, hashlib, json, math, sys
from pathlib import Path
import bpy
from mathutils import Vector
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--reproduce-rejected',action='store_true');p.add_argument('--preview',action='store_true');p.add_argument('--resolution',type=int,default=768)
a=p.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
if not a.reproduce_rejected: raise SystemExit('Rejected by owner. Use --reproduce-rejected only for historical inspection.')
OUT=ROOT/'archive/characters/king-rico/procedural-rejected-2026-11-28';OUT.mkdir(parents=True,exist_ok=True)
ref=json.loads((ROOT/'docs/personagens/king-rico/manifest.json').read_text())['approvedImage']
assert hashlib.sha256((ROOT/ref['path']).read_bytes()).hexdigest()==ref['sha256']
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=48;s.cycles.use_denoising=False;s.cycles.seed=21
s.render.resolution_x=a.resolution;s.render.resolution_y=round(a.resolution*1.10);s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG';s.render.image_settings.color_mode='RGBA';s.render.film_transparent=True;s.render.fps=24
s.view_settings.view_transform='Standard';s.view_settings.look='Medium High Contrast'
w=bpy.data.worlds.new('StudioWorld');w.use_nodes=True;w.node_tree.nodes['Background'].inputs['Color'].default_value=(.55,.55,.55,1);w.node_tree.nodes['Background'].inputs['Strength'].default_value=.4;s.world=w

def linear(h):
 c=[int(h[i:i+2],16)/255 for i in (1,3,5)]
 return tuple(v/12.92 if v<.04045 else ((v+.055)/1.055)**2.4 for v in c)+(1,)
def mat(name,color,metal=0,rough=.4):
 m=bpy.data.materials.new(name);m.use_nodes=True;q=m.node_tree.nodes['Principled BSDF'];q.inputs['Base Color'].default_value=linear(color);q.inputs['Metallic'].default_value=metal;q.inputs['Roughness'].default_value=rough;return m
M={
 'skin':mat('Skin_Violet','#A775D5',0,.43),'mark':mat('BellyMark_Subtle','#986CBC',0,.46),
 'skin_dark':mat('Skin_SubtleCrease','#8F5FB8',0,.52),
 'gold':mat('Gold','#F1BA3D',.82,.24),'red':mat('Cape_RedVelvet','#CA163A',0,.55),
 'lining':mat('Cape_InnerRed','#8F1031',0,.63),'ivory':mat('Ivory','#FFF1CF',0,.29),
 'white':mat('EyeWhite','#FFF9EE',0,.22),'iris':mat('Iris_Azure','#087BC2',.1,.20),
 'blue':mat('SapphireBlue','#076CDA',.12,.18),'purple':mat('Amethyst','#8E2DDD',.1,.22),
 'green':mat('Emerald','#078C39',.1,.20),'pink':mat('RoseGem','#F42B8E',.1,.2),
 'black':mat('Pupil','#051923',0,.18),'brow':mat('Brows','#352E37',0,.65),
 'mouth':mat('MouthInterior','#39152F',0,.65),'tongue':mat('Tongue','#D9718C',0,.45),
 'clay':mat('Clay_Neutral','#A8A8A8',0,.7)}
M['skin'].node_tree.nodes['Principled BSDF'].inputs['Subsurface Weight'].default_value=.035
M['red'].node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.25
for k in ('blue','purple','green','pink'):
 M[k].node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=.32
objects=[];bindings={};eyes={'L':[],'R':[]};cape_objects=[]
def finish(o,name,material,bone=None,smooth=True):
 o.name=name;o.data.materials.append(M[material]);objects.append(o)
 if o.type=='MESH':
  for f in o.data.polygons:f.use_smooth=smooth
 if bone:bindings[o.name]=bone
 return o

def uv(name,loc,scale,material,bone=None):
 bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=24,location=loc)
 o=bpy.context.object;o.scale=scale;return finish(o,name,material,bone)
def mesh(name,vs,fs,material,bone=None,smooth=True):
 d=bpy.data.meshes.new(name);d.from_pydata(vs,[],fs);d.update();o=bpy.data.objects.new(name,d);s.collection.objects.link(o);return finish(o,name,material,bone,smooth)
def line(name,pts,radius,material,bone=None):
 c=bpy.data.curves.new(name,'CURVE');c.dimensions='3D';c.bevel_depth=radius;c.bevel_resolution=3
 q=c.splines.new('POLY');q.points.add(len(pts)-1)
 for p,v in zip(q.points,pts):p.co=(*v,1)
 o=bpy.data.objects.new(name,c);s.collection.objects.link(o);o.data.materials.append(M[material]);objects.append(o)
 if bone:bindings[o.name]=bone
 return o

def catmull(points,radii,steps=6):
 ps=[Vector(x) for x in points];result=[];rr=[]
 for j in range(len(ps)-1):
  v0=ps[max(0,j-1)];v1=ps[j];v2=ps[j+1];v3=ps[min(len(ps)-1,j+2)]
  for k in range(steps):
   t=k/steps;result.append(.5*((2*v1)+(-v0+v2)*t+(2*v0-5*v1+4*v2-v3)*t*t+(-v0+3*v1-3*v2+v3)*t*t*t));rr.append(radii[j]*(1-t)+radii[j+1]*t)
 result.append(ps[-1]);rr.append(radii[-1]);return result,rr

def tube(name,points,radii,material,bone=None,sides=24,steps=6,caps=True):
 ps,rs=catmull(points,radii,steps);vs=[]
 for i,(v,r) in enumerate(zip(ps,rs)):
  tangent=(ps[min(i+1,len(ps)-1)]-ps[max(0,i-1)]).normalized();axis=Vector((0,1,0))
  if abs(axis.dot(tangent))>.95:axis=Vector((1,0,0))
  u=tangent.cross(axis).normalized();z=tangent.cross(u).normalized()
  for k in range(sides):vs.append(tuple(v+r*(u*math.cos(math.tau*k/sides)+z*math.sin(math.tau*k/sides))))
 fs=[]
 for i in range(len(ps)-1):
  for j in range(sides):q=i*sides+j;fs.append((q,i*sides+(j+1)%sides,(i+1)*sides+(j+1)%sides,q+sides))
 if caps:fs.extend([tuple(reversed(range(sides))),tuple((len(ps)-1)*sides+j for j in range(sides))])
 return mesh(name,vs,fs,material,bone),ps

def gem(name,center,width,height,material,bone,depth=.04,n=12):
 x,y,z=center;vs=[]
 for r,d in [(1,0),(.60,-depth),(.20,depth*.5)]:
  for i in range(n):
   angle=math.tau*i/n;vs.append((x+width*r*math.sin(angle),y+d,z+height*r*math.cos(angle)))
 fs=[tuple(range(n,2*n))]
 for i in range(n):j=(i+1)%n;fs.extend([(i,j,n+j,n+i),(i,2*n+i,2*n+j,j)])
 return mesh(name,vs,fs,material,bone,False)

def bezel(name,center,width,height,material,bone,r=.012):
 x,y,z=center;return line(name,[(x+width*math.sin(math.tau*i/64),y,z+height*math.cos(math.tau*i/64)) for i in range(65)],r,material,bone)

# A new mesh assembly, not a recolor of the legacy GLB.
uv('Torso',(0,0,1.02),(.59,.40,.61),'skin','spine')
for side,x in [('L',-.29),('R',.29)]:
 uv('Leg_'+side,(x,.025,.43),(.215,.235,.35),'skin','shin.'+side)
 uv('Foot_'+side,(x,-.09,.18),(.245,.30,.19),'skin','foot.'+side)
 for j in range(3):uv('ToeNail_'+side+str(j),(x+(j-1)*.12,-.343,.16),(.052,.035,.065),'ivory','foot.'+side)
# Head and cheek volumes are remeshed together to remove intersecting sphere seams.
head=uv('Head',(0,-.015,2.015),(.56,.38,.52),'skin','head')
cheeks=[uv('Cheek_'+str(sign),(sign*.28,-.255,1.845),(.295,.18,.24),'skin','head') for sign in (-1,1)]
bpy.ops.object.select_all(action='DESELECT')
for o in [head]+cheeks:o.select_set(True)
bpy.context.view_layer.objects.active=head;bpy.ops.object.join()
for o in cheeks:
 bindings.pop(o.name if o else '',None) if False else None
remesh=head.modifiers.new('SculptUnion','REMESH');remesh.mode='VOXEL';remesh.voxel_size=.014;remesh.use_smooth_shade=True
bpy.ops.object.modifier_apply(modifier=remesh.name)
sm=head.modifiers.new('SculptPolish','SMOOTH');sm.factor=1.0;sm.iterations=4;bpy.ops.object.modifier_apply(modifier=sm.name)
# Custom thin concave ears with scalloped outer silhouettes.
outline=[(-.07,.29),(.12,.49),(.34,.48),(.50,.31),(.59,.13),(.48,.02),(.55,-.09),(.39,-.26),(.17,-.40),(-.09,-.30)]
for side,sign in [('L',-1),('R',1)]:
 edge=[]
 for i in range(len(outline)):
  pts=[Vector(outline[(i+k)%len(outline)]) for k in (-1,0,1,2)]
  for k in range(6):
   t=k/6;v=.5*((2*pts[1])+(-pts[0]+pts[2])*t+(2*pts[0]-5*pts[1]+4*pts[2]-pts[3])*t*t+(-pts[0]+3*pts[1]-3*pts[2]+pts[3])*t*t*t);edge.append(v)
 n=len(edge);vs=[(sign*.65,.08,2.03)]
 for j in range(1,9):
  t=j/8
  for v in edge:vs.append((sign*(.55+t*v.x),.08-.13*t*t,2.03+t*v.y))
 fs=[(0,1+i,1+(i+1)%n) for i in range(n)]
 for j in range(7):
  for i in range(n):k=1+j*n+i;q=1+j*n+(i+1)%n;fs.append((k,q,q+n,k+n))
 ear=mesh('Ear_'+side,vs,fs,'skin','ear.'+side);solid=ear.modifiers.new('ThinEarThickness','SOLIDIFY');solid.thickness=.035
 rim=[(sign*(.55+v.x),-.05,2.03+v.y) for v in edge];rim.append(rim[0]);line('EarDelicateRim_'+side,rim,.012,'skin','ear.'+side)
# Mouth, individual teeth and tongue.
uv('Mouth_Opening',(-.105,-.366,1.755),(.245,.048,.128),'mouth','head')
uv('Tongue',(-.085,-.411,1.686),(.115,.024,.040),'tongue','head')
for i in range(7):
 x=-.285+i*.052;z=1.805-.03*math.sin(math.pi*i/6)
 uv('UpperTooth_'+str(i),(x,-.411,z),(.029,.023,.038 if i in (0,6) else .030),'ivory','head')
# Eyes, eyebrows and restrained lashes.
for side,sign in [('L',-1),('R',1)]:
 x=sign*.225;z=2.095
 for name,loc,sc,material in [
  ('EyeWhite',(x,-.352,z),(.164,.086,.190),'white'),
  ('IrisRim',(x+.014,-.428,z+.005),(.092,.022,.119),'black'),
  ('Iris',(x+.014,-.445,z+.005),(.083,.018,.108),'iris'),
  ('Pupil',(x+.017,-.460,z+.009),(.045,.012,.070),'black'),
  ('EyeCatchlight',(x-.012,-.475,z+.051),(.024,.012,.030),'white'),
  ('EyeCatchlightSmall',(x+.044,-.472,z-.034),(.010,.007,.012),'white')]:
  eyes[side].append(uv(name+'_'+side,loc,sc,material,'head'))
 for i in range(24):
  t=math.tau*i/24;ox=x+.014+.071*math.sin(t);oz=z+.005+.092*math.cos(t)
  line('IrisFiber_'+side+str(i),[(ox,-.463,oz),(x+.014+.057*math.sin(t),-.464,z+.005+.075*math.cos(t))],.0017,'blue','head')
 pts=[(x+.168*math.cos(t),-.390,z+.190*math.sin(t)) for t in [math.pi*i/32 for i in range(33)]]
 eyes[side].append(line('UpperLid_'+side,pts,.018,'skin','head'))
 tube('Brow_'+side,[(x-.12,-.29,2.35),(x-.055,-.345,2.405),(x+.035,-.345,2.40),(x+.12,-.30,2.35)],[.008,.032,.031,.005],'brow','head',16)
# Trunk with real open nostril rim.
trunkpts=[(0,-.34,2.005),(0,-.48,1.88),(.025,-.58,1.65),(.085,-.63,1.48),(.205,-.65,1.435),(.295,-.66,1.51),(.275,-.65,1.595)]
trunk,curve=tube('Trunk',trunkpts,[.145,.14,.12,.092,.080,.075,.081],'skin',None,32,8,False)
end=Vector(trunkpts[-1]);axis=(end-Vector(trunkpts[-2])).normalized();u=axis.cross(Vector((1,0,0))).normalized();v=axis.cross(u).normalized()
line('Nostril_DonutRim',[tuple(end+.069*(u*math.cos(math.tau*i/48)+v*math.sin(math.tau*i/48))) for i in range(49)],.018,'skin','trunk.5')
mesh('Nostril_Interior',[tuple(end-axis*.035)]+[tuple(end-axis*.025+.052*(u*math.cos(math.tau*i/32)+v*math.sin(math.tau*i/32))) for i in range(32)],[(0,1+i,1+(i+1)%32) for i in range(32)],'mouth','trunk.5')
for sign in (-1,1):tube('Tusk_'+str(sign),[(sign*.36,-.36,1.80),(sign*.43,-.43,1.79),(sign*.49,-.49,1.87),(sign*.475,-.50,1.965)],[.070,.076,.047,.001],'ivory','head',24,8)
# Arms, fingers and natural nails.
arm_points={
 'L':[(-.46,.015,1.29),(-.73,-.025,1.10),(-.95,-.16,1.18)],
 'R':[(.46,.015,1.29),(.68,-.035,1.05),(.79,-.14,.84)]}
for side,pts in arm_points.items():
 arm,_=tube('Arm_'+side,pts,[.18,.16,.125],'skin',None,28,10)
 hand=Vector(pts[-1]);uv('Palm_'+side,hand,(.145,.14,.17),'skin','hand.'+side)
 if side=='L':
  for i in range(3):
   loc=(hand.x-.025,hand.y-.11,hand.z+.095-i*.085)
   uv('Finger_L'+str(i),loc,(.115,.065,.053),'skin','hand.L');uv('FingerNail_L'+str(i),(loc[0]-.03,loc[1]-.05,loc[2]),(.043,.023,.038),'ivory','hand.L')
  uv('Thumb_L',(hand.x+.10,hand.y-.07,hand.z+.10),(.065,.08,.085),'skin','hand.L')
 else:
  for i in range(3):
   loc=(hand.x+(i-1)*.075,hand.y-.02,hand.z-.10)
   uv('Finger_R'+str(i),loc,(.052,.10,.09),'skin','hand.R');uv('FingerNail_R'+str(i),(loc[0],loc[1]-.07,loc[2]-.045),(.035,.028,.042),'ivory','hand.R')
# Four faint heart leaves projected onto the belly surface, no stem.
for i,(cx,cz,ang) in enumerate([(-.125,1.065,-math.pi/4),(.125,1.065,math.pi/4),(-.125,.815,-3*math.pi/4),(.125,.815,3*math.pi/4)]):
 vs=[]
 for k in range(64):
  t=math.tau*k/64;hx=.0085*16*math.sin(t)**3;hz=.0085*(13*math.cos(t)-5*math.cos(2*t)-2*math.cos(3*t)-math.cos(4*t))
  x=cx+hx*math.cos(ang)-hz*math.sin(ang);z=cz+hx*math.sin(ang)+hz*math.cos(ang);y=-.40*math.sqrt(max(.02,1-(x/.59)**2-((z-1.02)/.61)**2))-.0018;vs.append((x,y,z))
 center=tuple(sum(q[j] for q in vs)/len(vs) for j in range(3));vs.append(center);mesh('BellyLeaf_'+str(i),vs,[(64,k,(k+1)%64) for k in range(64)],'mark','spine')
# Crown shell, five rounded points, front sapphire.
n=160;vs=[];phase=-math.pi/2
for level in range(2):
 for i in range(n):
  t=math.tau*i/n;z=2.445 if level==0 else 2.57+.26*max(0,math.cos(5*(t-phase)))**3;r=.27 if level==0 else .31;vs.append((r*math.cos(t),r*math.sin(t),z))
co=mesh('Crown_Shell',vs,[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],'gold','head');so=co.modifiers.new('GoldThickness','SOLIDIFY');so.thickness=.022
be=co.modifiers.new('CrownRoundedEdges','BEVEL');be.width=.014;be.segments=3
for z in (2.445,2.50):line('CrownRim'+str(z),[(.275*math.cos(math.tau*i/96),.275*math.sin(math.tau*i/96),z) for i in range(97)],.020,'gold','head')
for i in range(5):
 t=phase+math.tau*i/5;uv('CrownBall'+str(i),(.31*math.cos(t),.31*math.sin(t),2.84),(.055,)*3,'gold','head')
gem('CrownSapphire',(0,-.307,2.59),.073,.090,'blue','head',.025,6);bezel('CrownGemBezel',(0,-.309,2.59),.080,.097,'gold','head',.009)
# Crown-red cape with separate deformable gold edge strips.
COLS,ROWS=48,24
cape_coordinates=[]
for j in range(ROWS+1):
 t=j/ROWS
 for i in range(COLS+1):
  angle=math.pi*i/COLS;width=.47+.37*t;cape_coordinates.append((width*math.cos(angle),.07+(.23+.20*t)*math.sin(angle)+.035*t*math.sin(12*angle),1.40-1.27*t+.045*t*math.sin(angle)))
faces=[]
for j in range(ROWS):
 for i in range(COLS):k=j*(COLS+1)+i;faces.append((k,k+1,k+COLS+2,k+COLS+1))
cape=mesh('Cape_Cloth',cape_coordinates,faces,'red');cape_objects.append(cape)
solid=cape.modifiers.new('ClothThickness','SOLIDIFY');solid.thickness=.012
sub=cape.modifiers.new('ClothSmooth','SUBSURF');sub.levels=sub.render_levels=1
for name,inds in [('left',[j*(COLS+1) for j in range(ROWS+1)]),('right',[j*(COLS+1)+COLS for j in range(ROWS+1)]),('hem',[ROWS*(COLS+1)+i for i in range(COLS+1)])]:
 o=line('CapeGoldEdge_'+name,[cape_coordinates[i] for i in inds],.018,'gold');cape_objects.append(o)
# Front shoulder collar.
line('CapeFrontGoldCollar',[(.48*math.cos(math.pi*i/64),-.24*math.sin(math.pi*i/64),1.405-.05*math.sin(math.pi*i/64)) for i in range(65)],.024,'gold','spine')
uv('CapeClaspGold',(0,-.305,1.385),(.115,.045,.12),'gold','spine');gem('CapeSapphire',(0,-.35,1.385),.087,.091,'blue','spine',.025,12);bezel('CapeGemBezel',(0,-.355,1.385),.093,.098,'gold','spine',.009)
# Detailed scepter: gold/green shaft, amethyst left, emerald center, rose right.
SX,SY=-1.02,-.18
line('ScepterGreenHandle',[(SX,SY,.56),(SX,SY,2.0)],.033,'green','hand.L')
for z in (.56,.62,1.90,1.96):uv('ScepterGoldCollar'+str(z),(SX,SY,z),(.052,.050,.023),'gold','hand.L')
uv('ScepterGripEnd',(SX,SY,.525),(.058,.055,.075),'gold','hand.L')
uv('ScepterGoldOrb',(SX,SY,2.13),(.215,.16,.235),'gold','hand.L');uv('ScepterTopBall',(SX,SY,2.425),(.050,)*3,'gold','hand.L')
for name,x,z,wi,he,col in [('Central',SX,2.16,.078,.106,'green'),('Lower',SX,2.007,.059,.048,'green')]+[(f'{col}{j}',SX+sign*.153,z,.049,.067,col) for sign,col in [(-1,'purple'),(1,'pink')] for j,z in enumerate((2.23,2.08))]+[('SmallPurple',SX-.102,1.96,.021,.023,'purple'),('SmallPink',SX+.102,1.96,.021,.023,'pink')]:
 y=SY-.145 if abs(x-SX)<.12 else SY-.102;gem('ScepterGem_'+name,(x,y,z),wi,he,col,'hand.L',.022,12);bezel('ScepterBezel_'+name,(x,y-.002,z),wi+.006,he+.006,'gold','hand.L',.008)
for i in range(9):
 t=math.tau*i/9;uv(f'Scepter_GreenStud_{i+1:02d}',(SX+.118*math.sin(t),SY-.156,2.16+.137*math.cos(t)),(.014,)*3,'green','hand.L')
# Custom named armature: no automatic human skinning.
arm_data=bpy.data.armatures.new('KingRicoRig');rig=bpy.data.objects.new('KingRicoRig',arm_data);s.collection.objects.link(rig);bpy.context.view_layer.objects.active=rig;rig.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
bones={}
def bone(name,h,t,parent=None):
 b=arm_data.edit_bones.new(name);b.head=h;b.tail=t
 if parent:b.parent=bones[parent]
 bones[name]=b
bone('root',(0,0,0),(0,0,.25));bone('pelvis',(0,0,.5),(0,0,.85),'root');bone('spine',(0,0,.85),(0,0,1.45),'pelvis');bone('head',(0,0,1.45),(0,0,2.1),'spine')
for side,sign in [('L',-1),('R',1)]:
 bone('ear.'+side,(sign*.45,.04,2.03),(sign*.95,.04,2.2),'head')
 pts=arm_points[side];bone('upper_arm.'+side,pts[0],pts[1],'spine');bone('forearm.'+side,pts[1],pts[2],'upper_arm.'+side);bone('hand.'+side,pts[2],(pts[2][0],pts[2][1],pts[2][2]+.13),'forearm.'+side)
 bone('thigh.'+side,(sign*.29,0,.70),(sign*.29,0,.40),'pelvis');bone('shin.'+side,(sign*.29,0,.40),(sign*.29,0,.18),'thigh.'+side);bone('foot.'+side,(sign*.29,0,.18),(sign*.29,-.25,.18),'shin.'+side)
for i in range(6):bone('trunk.'+str(i),trunkpts[i],trunkpts[i+1],'head' if i==0 else 'trunk.'+str(i-1))
for i in range(3):bone('cape.'+str(i),(0,.28,1.40-i*.42),(0,.28,1.40-(i+1)*.42),'spine' if i==0 else 'cape.'+str(i-1))
bpy.ops.object.mode_set(mode='OBJECT');rig.show_in_front=True
# Convert curves to mesh, retaining names and material slots.
for o in list(bpy.data.objects):
 if o.type=='CURVE' and o in list(s.objects):
  bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH')
bpy.context.view_layer.update()
def bind(o,weights):
 o.parent=rig;mod=o.modifiers.new('KingRicoSkinning','ARMATURE');mod.object=rig
 groups={}
 for v in o.data.vertices:
  world=o.matrix_world@v.co;ws=weights(world);total=sum(ws.values())
  for name,value in ws.items():
   if value<=0:continue
   if name not in groups:groups[name]=o.vertex_groups.new(name=name)
   groups[name].add([v.index],value/total,'REPLACE')
def nearest_chain(v,pts,names):
 best=[]
 for i in range(len(names)):
  start,end=Vector(pts[i]),Vector(pts[i+1]);t=max(0,min(1,(v-start).dot(end-start)/(end-start).length_squared));distance=(v-(start+t*(end-start))).length;best.append((distance,names[i]))
 best.sort();d0,n0=best[0]
 if len(best)<2 or best[1][0]>.25:return {n0:1}
 d1,n1=best[1];w0=1/(.02+d0)**3;w1=1/(.02+d1)**3;return {n0:w0,n1:w1}
for o in [o for o in list(s.objects) if o.type=='MESH']:
 if o.name=='Trunk':bind(o,lambda v:nearest_chain(v,trunkpts,['trunk.'+str(i) for i in range(6)]))
 elif o.name.startswith('Arm_'):
  side=o.name[-1];bind(o,lambda v,side=side:nearest_chain(v,arm_points[side],['upper_arm.'+side,'forearm.'+side]))
 elif o.name=='Cape_Cloth' or o.name.startswith('CapeGoldEdge'):
  bind(o,lambda v:nearest_chain(v,[(0,.28,1.4-i*.42) for i in range(4)],['cape.'+str(i) for i in range(3)]))
 elif o.name in bindings:bind(o,lambda v,n=bindings[o.name]:{n:1})
# Blink keys on eyes; driver controlled, preserving same anatomical meshes.
for side,items in eyes.items():
 rig['Blink_'+side]=0.0
 for old in items:
  o=bpy.data.objects.get(old.name)
  if o is None or o.type!='MESH':continue
  o.shape_key_add(name='Basis');k=o.shape_key_add(name='Blink')
  inv=o.matrix_world.inverted()
  for v in k.data:
   q=o.matrix_world@v.co;q.z=2.095+(q.z-2.095)*.035;v.co=inv@q
  driver=k.driver_add('value').driver;driver.type='AVERAGE';var=driver.variables.new();var.name='blink';var.type='SINGLE_PROP';var.targets[0].id=rig;var.targets[0].data_path='["Blink_'+side+'"]'
# Three actual skeletal clips using the same mesh/materials.
def reset():
 for pb in rig.pose.bones:pb.rotation_mode='XYZ';pb.location=(0,0,0);pb.rotation_euler=(0,0,0);pb.scale=(1,1,1)
 rig['Blink_L']=rig['Blink_R']=0
rig.animation_data_create()
for action_name,length in [('Idle',48),('Jump',48),('Celebrate',60)]:
 action=bpy.data.actions.new(action_name);rig.animation_data.action=action
 for frame in range(1,length+1):
  reset();t=(frame-1)/(length-1)
  if action_name=='Idle':
   rig.pose.bones['spine'].scale=(1+.004*math.sin(t*math.tau),1+.004*math.sin(t*math.tau),1)
   blink=max(0,1-abs(t-.55)/.04);rig['Blink_L']=rig['Blink_R']=blink
  elif action_name=='Jump':
   lift=.32*max(0,math.sin(math.pi*max(0,min(1,(t-.18)/.62))))**1.3 if .18<t<.8 else 0
   anticipation=-.035*math.sin(math.pi*t/.18) if t<.18 else 0
   rig.pose.bones['root'].location.z=lift+anticipation
   for side,sgn in [('L',-1),('R',1)]:
    rig.pose.bones['ear.'+side].rotation_euler.y=sgn*.10*math.sin(t*math.tau)
    rig.pose.bones['upper_arm.'+side].rotation_euler.y=sgn*.14*max(0,math.sin(math.pi*t))
   for i in range(3):rig.pose.bones['cape.'+str(i)].rotation_euler.x=.18*(i+1)/3*math.sin(t*math.tau-.3)*math.sin(math.pi*t)
   rig.pose.bones['trunk.3'].rotation_euler.x=.08*math.sin(t*math.tau)
  else:
   for side,sgn in [('L',-1),('R',1)]:rig.pose.bones['upper_arm.'+side].rotation_euler.y=sgn*.24*math.sin(math.pi*t)
   rig.pose.bones['head'].rotation_euler.y=.06*math.sin(2*math.tau*t)
   rig.pose.bones['trunk.4'].rotation_euler.x=.10*math.sin(2*math.tau*t)
  for pb in rig.pose.bones:
   pb.keyframe_insert('location',frame=frame);pb.keyframe_insert('rotation_euler',frame=frame);pb.keyframe_insert('scale',frame=frame)
  rig.keyframe_insert('["Blink_L"]',frame=frame);rig.keyframe_insert('["Blink_R"]',frame=frame)
 action.use_fake_user=True
rig.animation_data.action=bpy.data.actions['Idle'];s.frame_start=1;s.frame_end=48;s.frame_set(1)
# Studio cameras/light rig, separated from the character.
def aim(o,p):o.rotation_euler=(Vector(p)-o.location).to_track_quat('-Z','Y').to_euler()
for name,loc,power,size in [('Key',(-3,-4,5),450,4),('Fill',(3,-3,3),250,4),('Rim',(1,3,4),380,3)]:
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);s.collection.objects.link(o);o.location=loc;aim(o,(0,0,1.5))
for name,loc in [('Hero',(1.0,-12,2.65)),('Front',(0,-12,1.50)),('Side',(12,0,1.50)),('Back',(0,12,1.50))]:
 d=bpy.data.cameras.new('Camera_'+name);d.type='ORTHO';d.ortho_scale=3.10;o=bpy.data.objects.new('Camera_'+name,d);s.collection.objects.link(o);o.location=loc;aim(o,(-.10,0,1.47))
s.camera=bpy.data.objects['Camera_Hero'];s['stage']='REJECTED_BY_OWNER_NOT_A_BASE_FOR_FINAL_CHARACTER';s['reference_sha256']=ref['sha256']
refobj=bpy.data.objects.new('ApprovedReference',None);s.collection.objects.link(refobj);refobj.empty_display_type='IMAGE';refobj.data=bpy.data.images.load(str(ROOT/ref['path']));refobj.data.pack();refobj.location=(3,0,1.5);refobj.empty_display_size=3;refobj.rotation_euler=(math.pi/2,0,0)
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'rejected-model.blend'),compress=True)
report={'stage':s['stage'],'blender':bpy.app.version_string,'referenceSha256':ref['sha256'],'source':'scripts/characters/king-rico-master.py','legacyMeshUsed':False,'meshObjects':len([o for o in s.objects if o.type=='MESH']),'boneCount':len(rig.data.bones),'actions':['Idle','Jump','Celebrate'],'resolution':[s.render.resolution_x,s.render.resolution_y],'materials':{k:tuple(v.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value) for k,v in M.items()},'newModelOwnerApproved':False}
(OUT/'model-report.json').write_text(json.dumps(report,indent=2)+'\n')
if a.preview:
 s.render.filepath=str(OUT/'rejected-beauty.png');bpy.ops.render.render(write_still=True)
print('KING_RICO_MASTER_BUILT',json.dumps(report))
