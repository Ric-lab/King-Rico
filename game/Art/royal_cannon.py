"""blender -b --python-exit-code 1 -P game/Art/royal_cannon.py"""
import math, os
from pathlib import Path
import bpy, bmesh
from mathutils import Vector

bpy.ops.wm.read_factory_settings(use_empty=True)
# Origin is the outer lip. The barrel points along -Y. The guide is fixed to the wall.
palette = {}
for name, color, metal in [
    ('Violet','5524c5',.28),('Rim','ffae16',.6),('Steel','ced5fa',.68),
    ('Shadow','271558',.22),('Guide','9072ff',.28),('Porcelain','f3eaff',.12),
    ('Bore','421e27',.28),('Wall','182d68',0),('Trim','38519b',.14)]:
    m=bpy.data.materials.new('KR_Gun'+name)
    m.use_nodes=True
    p=m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value=tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    p.inputs['Metallic'].default_value=metal
    p.inputs['Roughness'].default_value=.27 if metal else .85
    palette[name]=m

def finish(name, color, bevel=0):
    o=bpy.context.object
    o.name=name
    o.data.materials.append(palette[color])
    bpy.ops.object.transform_apply(location=False,rotation=True,scale=True)
    if bevel:
        mod=o.modifiers.new('Lip','BEVEL')
        mod.width=bevel
        mod.segments=2
        bpy.ops.object.modifier_apply(modifier=mod.name)
        for f in o.data.polygons:
            f.use_smooth=True
        mod=o.modifiers.new('Normals','WEIGHTED_NORMAL')
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return o

def box(n,pos,size,c,r=.012):
    bpy.ops.mesh.primitive_cube_add(size=1,location=pos)
    bpy.context.object.dimensions=size
    return finish(n,c,r)

def pin(n,a,b,r,c):
    d=Vector(b)-Vector(a)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16,radius=r,depth=d.length,location=Vector(a)+d*.5)
    bpy.context.object.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    return finish(n,c,min(.007,r*.2,d.length*.4))

def sleeve(n,y,length,r,hole,c,edge=.009):
    # Through-bore leaves room for the full rock, even during recoil.
    verts=[];faces=[]
    for rad,depth in [(r,y),(r,y+length),(hole,y+length),(hole,y)]:
        for i in range(36):
            a=math.tau*i/36
            verts.append((rad*math.cos(a),depth,rad*math.sin(a)))
    for i in range(4):
        for j in range(36):
            faces.append([36*(a%4)+b%36 for a,b in [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]])
    data=bpy.data.meshes.new(n)
    data.from_pydata(verts,[],faces)
    bpy.ops.object.select_all(action='DESELECT')
    o=bpy.data.objects.new(n,data)
    bpy.context.collection.objects.link(o)
    o.select_set(True)
    bpy.context.view_layer.objects.active=o
    finish(n,c,edge)

box('Backdrop',(0,1.17,-2),(40,.18,34),'Wall',0)
box('Track',(0,.87,.447),(3.8,.24,.13),'Guide',.027)
box('TrackInset',(0,.746,.429),(3.76,.016,.032),'Steel',.006)
for side in (-1,1):
    x=side*1.81
    box('Bracket',(x,.99,.44),(.17,.2,.24),'Trim',.026)
    pin('Bolt',(x,.735,.465),(x,.76,.465),.023,'Steel')
box('Slide',(0,.793,.447),(.38,.24,.18),'Porcelain',.032)
box('SlideLink',(0,.732,.305),(.28,.17,.19),'Shadow',.025)
pin('Back',(0,.65,0),(0,.82,0),.356,'Shadow')
pin('Cap',(0,.69,0),(0,.765,0),.39,'Violet')
sleeve('TubeShell',.135,.525,.375,.277,'Violet',.021)
sleeve('TubeBand',.103,.053,.389,.275,'Steel')
sleeve('TubeSpacer',.075,.03,.363,.27,'Shadow',.005)
sleeve('TubeRing',.05,.033,.372,.267,'Steel')
sleeve('TubeGold',0,.089,.344,.254,'Rim',.014)
sleeve('TubeLining',.057,.53,.273,.253,'Bore',.004)
pin('Chamber',(0,.58,0),(0,.61,0),.27,'Bore')
for side in (-1,1):
    x=side*.411
    for prefix,y,z in [('Tube',.188,-.071),('Rear',.64,.102)]:
        pin(prefix+'Joint',(side*.327,y,z),(side*.43,y,z),.098,'Violet')
        pin(prefix+'Pin',(side*.395,y,z),(side*.463,y,z),.069,'Steel')
        pin(prefix+'Stud',(side*.46,y,z),(side*.47,y,z),.044,'Guide')
    pin('Rod',(x,.188,-.071),(x,.64,.102),.033,'Steel')
    pin('Piston',(x,.465,.035),(x,.64,.102),.049,'Shadow')
# Gold crown on a curved saddle.
bm=bmesh.new()
for points in [[(-54,-22),(54,-22),(72,36),(32,9),(0,51),(-32,9),(-72,36)],
               [(-52,-44),(52,-44),(54,-30),(-54,-30)]]:
    f=bm.faces.new([bm.verts.new((x*.00155,.386+y*.0016,.351)) for x,y in points])
    ext=bmesh.ops.extrude_face_region(bm,geom=[f])
    bmesh.ops.translate(bm,verts=[v for v in ext['geom'] if isinstance(v,bmesh.types.BMVert)],vec=(0,0,.052))
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
data=bpy.data.meshes.new('Crown');bm.to_mesh(data);bm.free()
bpy.ops.object.select_all(action='DESELECT')
o=bpy.data.objects.new('TubeCrown',data);bpy.context.collection.objects.link(o)
o.select_set(True);bpy.context.view_layer.objects.active=o
finish('TubeCrown','Rim',.004)
for name,loc in [('Exit',(0,0,0)),('RearAxis',(0,1,0)),('SideAxis',(1,0,0))]:
    bpy.ops.object.empty_add(type='PLAIN_AXES',location=loc)
    bpy.context.object.name=name
out=Path(__file__).resolve().parents[1]/'Assets/Models/RoyalCannon.fbx'
bpy.ops.export_scene.fbx(filepath=str(out),apply_scale_options='FBX_SCALE_ALL',
                         bake_space_transform=True,axis_forward='-Z',axis_up='Y',bake_anim=False)
if os.getenv('KR_PROOF_DIR'):
    bpy.ops.export_scene.gltf(filepath=str(Path(os.environ['KR_PROOF_DIR'])/'RoyalCannon.glb'))
