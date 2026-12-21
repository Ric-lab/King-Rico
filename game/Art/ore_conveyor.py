"""blender -b --python-exit-code 1 -P game/Art/ore_conveyor.py
Same origin as RoyalCannon. Distances increase from the wall towards the discharge.
"""
from pathlib import Path
import os, math, random
import bpy
bpy.ops.wm.read_factory_settings(use_empty=True)
colors = dict(Belt='9278de', Ridge='c4b6ff', Tower='ffdfc3', Lip='fff2d8', Base='494584',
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
box('Loop',0,1.34,-1.595,1.82,1.96,.23,'Belt')
for i in range(7):
    box('Tread%02d'%i,0,.36+i*.28,-1.476,1.64,.032,.018,'Ridge',.008)
for d in [.36,2.32]:
    axle('Drum',0,d,1.85,.115,'GunSteel')
    for s in [-1,1]:
        axle('Bearing',s*.951,d,.094,.122,'GunRim')
        axle('Hub',s*1.008,d,.03,.074,'GunShadow')
        axle('Cap',s*1.028,d,.022,.049,'GunSteel')
for s in [-1,1]:
    box('Guide',s*.95,1.34,-1.544,.096,1.99,.206,'GunRim',.03)
# A separate narrow lava trough. Keep the transport surface unobstructed.
box('Lava',1.58,1.26,-1.56,.78,2.04,.064,'Lava',.03)
rng=random.Random(52)
for i in range(22):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1,location=(
        1.58+rng.uniform(-.295,.295),-rng.uniform(.34,2.19),-1.533))
    r=rng.uniform(.035,.088)
    bpy.context.object.scale=(r,r,.026)
    finish('Ember%02d'%i,'Melt',0)
out=Path(__file__).resolve().parents[1]/'Assets/Models/OreConveyor.fbx'
bpy.ops.export_scene.fbx(filepath=str(out),apply_scale_options='FBX_SCALE_ALL',
    bake_space_transform=True,axis_forward='-Z',axis_up='Y',bake_anim=False)
if os.getenv('KR_PROOF_DIR'):
    bpy.ops.export_scene.gltf(filepath=str(Path(os.environ['KR_PROOF_DIR'])/'OreConveyor.glb'))
