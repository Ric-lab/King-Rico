"""blender -b --python-exit-code 1 -P game/Art/ore_conveyor.py
Same origin as RoyalCannon. Distances increase from the wall towards the discharge.
"""
from pathlib import Path
import os, math, random
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
colors = dict(GemDepth='008562', GemLight='83ffcc', Porcelain='ded8ff', Belt='9278de', Ridge='c4b6ff', Tower='ffdfc3', Lip='fff2d8', Base='494584',
              GunSteel='ced5fa', GunRim='ffae16', GunShadow='271558', Lava='ff4a12', Melt='ffbd24')
mats={}
for key,color in colors.items():
    m=bpy.data.materials.new('KR_'+key)
    m.use_nodes=True
    node=m.node_tree.nodes['Principled BSDF']
    node.inputs['Base Color'].default_value=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    node.inputs['Roughness'].default_value=.34
    if key.startswith('Gun'):
        node.inputs['Metallic'].default_value=.5
    if key in ('Melt','Lava'):
        node.inputs['Emission Color'].default_value=node.inputs['Base Color'].default_value
        node.inputs['Emission Strength'].default_value=1.15
    mats[key]=m

def finish(name,mat,r):
    o=bpy.context.object
    o.name=name
    o.data.materials.append(mats[mat])
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    if r:
        bevel=o.modifiers.new('Round','BEVEL')
        bevel.width=r
        bevel.segments=3
        bpy.ops.object.modifier_apply(modifier=bevel.name)
        for f in o.data.polygons:f.use_smooth=True
        normal=o.modifiers.new('Normals','WEIGHTED_NORMAL')
        bpy.ops.object.modifier_apply(modifier=normal.name)

def box(name,x,d,z,w,l,h,mat,r=.02):
    bpy.ops.mesh.primitive_cube_add(size=1,location=(x,-d,z))
    bpy.context.object.dimensions=(w,l,h)
    finish(name,mat,r)

def axle(name,x,d,w,r,mat):
    bpy.ops.mesh.primitive_cylinder_add(vertices=32,radius=r,depth=w,location=(x,-d,-1.595),rotation=(0,math.pi/2,0))
    finish(name,mat,.006)

for x,w in [(0,2.12),(1.58,.96)]:
    box('Foot',x,1.26,-5.91,w+.05,2.28,.25,'Base',.07)
    box('Column',x,1.26,-3.71,w,2.24,4.28,'Tower',.085)
    box('Inset',x,1.26,-1.68,w+.012,2.25,.19,'Lip',.065)
# Flush with both edges of the 2.132 wide top. Keep the discharge fixed.
box('Loop',0,1.275,-1.595,1.96,2.09,.23,'Belt')
def chevron(i):
    # One closed mesh per tread, with the point towards the front roller (-Y).
    outline=[(-.89,.176),(0,-.124),(.89,.176),(.89,.124),(0,-.176),(-.89,.124)]
    verts=[(x,y,z) for z in (-.009,.009) for x,y in outline]
    faces=[tuple(range(6)),tuple(reversed(range(6,12)))]
    for j in range(6):
        k=(j+1)%6
        faces.append((k,j,j+6,k+6))
    name='Tread%02d'%i
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(verts,[],faces)
    bpy.ops.object.select_all(action='DESELECT')
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.collection.objects.link(obj)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    obj.location=(0,-(.465+i*.27),-1.476)
    finish(name,'Ridge',.007)

for i in range(7):
    chevron(i)
for d in [.23,2.32]:
    axle('Drum',0,d,1.96,.115,'GunSteel')
    for s in [-1,1]:
        axle('Bearing',s*1.019,d,.094,.122,'GunRim')
        axle('Hub',s*1.073,d,.018,.074,'GunShadow')
        axle('Cap',s*1.088,d,.014,.049,'GunSteel')
for s in [-1,1]:
    box('Guide',s*1.018,1.275,-1.544,.096,2.12,.206,'GunRim',.03)
# A separate narrow lava trough. Keep the transport surface unobstructed.
box('Lava',1.58,1.26,-1.56,.78,2.04,.064,'Lava',.03)
rng=random.Random(52)
for i in range(22):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(
        1.58+rng.uniform(-.295,.295),-rng.uniform(.34,2.19),-1.533))
    r=rng.uniform(.035,.088)
    bpy.context.object.scale=(r,r,.026)
    finish('Ember%02d'%i,'Melt',0)
# Second deck. The plate slides out of a slot in the first tower.
box('LowerFoot',0,3.345,-5.91,2.17,1.95,.25,'Base',.07)
box('LowerColumn',0,3.345,-4.43,2.12,1.90,2.84,'Tower',.075)
box('LowerLip',0,3.345,-2.99,2.132,1.90,.165,'Lip',.05)
box('Landing',0,3.345,-2.90,1.968,1.91,.10,'Porcelain',.025)
for s in (-1,1):
    box('LowerGuide',s*1.009,3.345,-2.845,.112,1.90,.14,'GunRim',.032)
    box('LowerLine',s*.826,3.36,-2.849,.026,1.77,.005,'Ridge',.002)
box('Slot',0,2.392,-2.703,1.96,.05,.342,'GunShadow',.023)
box('Lintel',0,2.416,-2.523,2.02,.085,.084,'GunRim',.018)
box('RamPlate',0,1.633,-2.719,1.86,1.70,.246,'Belt',.042)
box('RamBlade',0,2.477,-2.723,1.864,.086,.233,'GunRim',.026)
for i in range(3):
    box('RamLine%02d'%i,0,2.263-.235*i,-2.594,1.43,.041,.009,'Lip',.004)
for i in range(8):
    box('RamStripe%02d'%i,-.778+i*.222,2.521,-2.723,.101,.009,.18,'GunShadow',.004)
    bpy.context.object.rotation_euler.y=-.42
# Third deck turns toward +X. One continuous surface per lane, anchored inside the wall.
box('TripleFoot',-.302,5.40,-5.91,2.745,2.17,.25,'Base',.07)
box('TripleColumn',-.302,5.40,-5.035,2.685,2.12,1.58,'Tower',.075)
box('TripleLip',-.302,5.40,-4.27,2.685,2.132,.165,'Lip',.05)
box('TripleTable',0,5.40,-4.18,2.08,1.968,.10,'Porcelain',.025)
for s in (-1,1):
    box('TripleGuide',0,5.40+s*1.009,-4.125,2.07,.112,.14,'GunRim',.032)
    box('LaneMark',0,5.40+s*.31,-4.13,2,.022,.006,'Belt',.002)
box('SideWall',-1.345,5.40,-3.855,.61,2.12,.59,'Tower',.045)
box('SideCap',-1.345,5.40,-3.553,.63,2.132,.088,'Lip',.026)
box('TripleSlot',-1.04,5.40,-3.983,.05,1.96,.342,'GunShadow',.023)
box('TripleLintel',-1.02,5.40,-3.803,.085,2.02,.084,'GunRim',.018)
for i in range(3):
    d=5.40+(i-1)*.62
    prefix='Shoe%d'%i
    box(prefix+'Plate',-1.21,d,-3.999,.58,.588,.246,'Belt',.012)
    for j in range(3):
        box(prefix+'Line%d'%j,-1.106-.213*j,d,-3.874,.041,.41,.009,'Lip',.003)
    box(prefix+'Blade',-.923,d,-4.003,.086,.598,.233,'GunRim',.024)
    for j in range(2):
        box(prefix+'Stripe%d'%j,-.879,d+(j-.5)*.224,-4.003,.009,.102,.176,'GunShadow',.004)
        bpy.context.object.rotation_euler.x=.42
# Rotary sorter. Local +X and -Y point to the two stationary chutes.
cx,cd=2.52,5.40
def disc(name,x,d,h,r,depth,mat,bevel=.014):
    bpy.ops.mesh.primitive_cylinder_add(vertices=64 if r>.55 else 32 if r>.2 else 16,radius=r,depth=depth,location=(x,-d,h))
    finish(name,mat,bevel)
def badge(prefix,x,d,h,green):
    if green:
        box(prefix+'Diamond',x,d,h,.166,.166,.025,'GemLight',.011)
        bpy.context.object.rotation_euler.z=math.pi/4
    else:
        disc(prefix+'Coin',x,d,h,.112,.026,'Melt',.008)
disc('CarouselFoot',cx,cd,-5.91,1.46,.25,'Base',.05)
disc('CarouselColumn',cx,cd,-5.64,1.409,.38,'Tower',.04)
disc('CarouselBand',cx,cd,-5.48,1.43,.088,'GunRim')
disc('CarouselRim',cx,cd,-5.405,1.422,.09,'Lip')
disc('RotorFloor',cx,cd,-5.328,1.38,.064,'Belt')
disc('RotorHub',cx,cd,-5.204,.562,.19,'GunShadow',.035)
disc('RotorCollar',cx,cd,-5.091,.509,.094,'GunRim',.028)
disc('RotorButton',cx,cd,-5.035,.433,.074,'Belt',.026)
# Gold three-point crown on the bearing.
box('RotorCrown',cx,cd+.064,-4.984,.45,.127,.036,'GunRim',.016)
for j in (-1,0,1):
    box('RotorPoint',cx+.176*j,cd-.041,-4.984,.112,.212-.065*abs(j),.036,'GunRim',.016)
    bpy.context.object.rotation_euler.z=-j*.32
    disc('RotorPearl',cx+.204*j,cd-.156+.04*abs(j),-4.98,.052,.04,'Melt',.012)
for i in range(8):
    a=i*math.pi/4
    b=a+math.pi/8
    x,d=cx+math.cos(a),cd+math.sin(a)
    disc('RotorSeat',x,d,-5.288,.326,.036,'GemDepth' if i%2 else 'GunShadow',.012)
    badge('Rotor',x,d,-5.258,i%2)
    box('RotorFin',cx+.958*math.cos(b),cd+.958*math.sin(b),-5.218,.787,.063,.152,'Lip',.023)
    bpy.context.object.rotation_euler.z=-b
for i in range(2):
    x,d=cx+1.63*(1-i),cd+1.63*i
    box('Chute',x,d,-5.440,.62,.65,.166,'GemDepth' if i else 'GunShadow',.038)
    badge('ExitMark',x,d,-5.345,i)
    for j in (-1,1):
        box('ChuteRail',x+i*j*.343,d+(1-i)*j*.343,-5.334,.60 if not i else .075,.075 if not i else .60,.114,'GunRim',.022)
out=Path(__file__).resolve().parents[1]/'Assets/Models/OreConveyor.fbx'
bpy.ops.export_scene.fbx(filepath=str(out),apply_scale_options='FBX_SCALE_ALL',
    bake_space_transform=True,axis_forward='-Z',axis_up='Y',bake_anim=False)
if os.getenv('KR_PROOF_DIR'):
    bpy.ops.export_scene.gltf(filepath=str(Path(os.environ['KR_PROOF_DIR'])/'OreConveyor.glb'))
