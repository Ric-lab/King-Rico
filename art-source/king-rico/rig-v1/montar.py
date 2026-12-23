"""Blender 4.3 • blender -b -t 2 -P montar.py"""
import bpy, math, json, os
from pathlib import Path
from mathutils import Vector
base=Path(__file__).resolve().parent
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
def collection(name):
    c=bpy.data.collections.new(name);sc.collection.children.link(c);return c
puppet=collection('01 | King 2D')
ref=collection('02 | Referencias')
volume=collection('03 | Guia 3D')
def obj(c,n,data):
    o=bpy.data.objects.new(n,data);c.objects.link(o);return o
def xyz(x,z,y=0):return ((x-627)/600,y/600,(1216-z)/600)
def armature(c,name):
    a=obj(c,name,bpy.data.armatures.new(name));a.show_in_front=True;a.data.display_type='STICK'
    bpy.context.view_layer.objects.active=a;a.select_set(True);bpy.ops.object.mode_set(mode='EDIT');return a
def bone(n,p,q,parent=None):
    b=a.data.edit_bones.new(n);b.head=xyz(*p);b.tail=xyz(*q)
    if dim==2:b.align_roll(Vector((0,-1,0)))
    if parent:b.parent=a.data.edit_bones[parent]
    return n
def end():
    bpy.ops.object.mode_set(mode='OBJECT');a.select_set(False)
for dim in (2,3):
    a=armature(puppet if dim==2 else volume,'King_'+str(dim)+'D')
    def pt(x,z,y):return (x,z,y if dim==3 else 0)
    bone('root',(627,1216),(627,1100))
    bone('hips',(627,957),(627,861),'root')
    bone('chest',(627,861),(627,640),'hips')
    bone('head',(627,575),(627,248),'chest')
    bone('crown',(627,235),(627,55),'head')
    bone('cape',pt(627,643,128),pt(627,1140,308),'chest')
    bone('clasp',pt(627,648,-187),pt(627,703,-190),'chest')
    last='head'
    chain=[pt(627,427,-156),pt(633,491,-217),pt(662,553,-267),pt(701,583,-322),pt(742,570,-355)]
    if dim==2:chain=[chain[0],chain[-1]]
    for i,(p,q) in enumerate(zip(chain,chain[1:])):last=bone('trunk'+str(i+1),p,q,last)
    for side,sg in [('L',1),('R',-1)]:
        def P(x,z,y=0):return pt(627+sg*x,z,y)
        def B(n,p,q,parent):return bone(n+'.'+side,p,q,parent)
        B('ear',P(165,351,20),P(437,386,100),'head')
        u=B('arm',P(215,699),P(314,783,-10),'chest')
        l=B('forearm',P(314,783,-10),P(372,846,-36),u)
        h=B('hand',P(372,846,-36),P(401,901,-50),l)
        B('socket',P(397,866,-62),P(397,821,-62),h)
        t=B('thigh',P(126,955),P(136,1058,-15),'hips')
        s=B('shin',P(136,1058,-15),P(139,1132),t)
        B('foot',P(139,1132),P(139,1195,-145),s)
        if dim==3:
            B('eye',P(65,374,-130),P(65,374,-179),'head')
            B('brow',P(42,289,-140),P(113,300,-134),'head')
            B('capeEdge',P(220,660,87),P(422,1098,258),'chest')
    if dim==3:bone('jaw',pt(627,496,-90),pt(627,538,-166),'head')
    end()
    for b in a.data.bones:
        if b.name.startswith(('socket','root')):b.use_deform=False
    if dim==2:rig=a
imgs={}
for name in ('Frente','Vistas','Partes'):
    im=bpy.data.images.load(str(base/(name+'.png')));im.pack();imgs[name]=im
for name,src,loc,rot,w,off in [('Frente','Frente',(0,.9,1.02),0,2.09,-.5),('Perfil','Vistas',(-1,0,1),90,6.15,-.183),('Costas','Vistas',(0,-1,1),180,6.15,-.5)]:
    o=obj(ref,name,None);o.empty_display_type='IMAGE';o.data=imgs[src];o.empty_display_size=w;o.empty_image_offset=(off,-.5)
    o.rotation_euler=(math.pi/2,0,math.radians(rot));o.location=loc;o.color[3]=.62;o.use_empty_image_alpha=True;o.show_empty_image_only_axis_aligned=True;o.empty_image_side='FRONT';o.hide_render=True
mat=bpy.data.materials.new('Atlas RGBA');mat.use_nodes=True
nodes=mat.node_tree.nodes;nodes.clear()
add=nodes.new;link=mat.node_tree.links.new
tex=add('ShaderNodeTexImage');tex.image=imgs['Partes'];tex.location=(-500,100)
em=add('ShaderNodeEmission');tr=add('ShaderNodeBsdfTransparent');mix=add('ShaderNodeMixShader');out=add('ShaderNodeOutputMaterial')
em.location=(-210,60);tr.location=(-210,-90);mix.location=(0,0);out.location=(210,0)
link(tex.outputs['Color'],em.inputs[0]);link(tex.outputs['Alpha'],mix.inputs[0]);link(tr.outputs[0],mix.inputs[1]);link(em.outputs[0],mix.inputs[2]);link(mix.outputs[0],out.inputs[0])
# UV outlines in the generated atlas. Destination in the approved front's 1254px space.
parts=[]
def layer(n,b,uv,dst,poly=None):
    x,y,w,h=uv;X,Y,W,H=dst
    points=poly or [(x,y),(x,y+h),(x+w,y+h),(x+w,y)]
    verts=[xyz(X+(u-x)*W/w,Y+(v-y)*H/h,-len(parts)*4) for u,v in points]
    mesh=bpy.data.meshes.new(n);mesh.from_pydata(verts,[],[list(range(len(verts)))]);mesh.update()
    coords=mesh.uv_layers.new()
    for loop in mesh.loops:
        u,v=points[loop.vertex_index];coords.data[loop.index].uv=(u/1774,1-v/887)
    o=obj(puppet,n,mesh);mesh.materials.append(mat);o.parent=rig;o.parent_type='BONE';o.parent_bone=b
    o.matrix_parent_inverse=(rig.matrix_world@rig.pose.bones[b].matrix@__import__('mathutils').Matrix.Translation((0,rig.data.bones[b].length,0))).inverted()
    if b.startswith(('arm.','thigh.')):
        import bmesh
        from mathutils import geometry
        bm=bmesh.new();bm.from_mesh(mesh)
        # Preserve UVs while inserting transverse sections around both joints.
        side=b[-1];arm=b.startswith('arm')
        chain=[b,('forearm.' if arm else 'shin.')+side,('hand.' if arm else 'foot.')+side]
        joints=[rig.data.bones[k] for k in chain]
        axis=(joints[-1].tail_local-joints[0].head_local).normalized()
        stops=[j.head_local.dot(axis) for j in joints[1:]]
        for dist in stops:
            for shift in range(-5,6):
                bmesh.ops.bisect_plane(bm,geom=list(bm.verts)+list(bm.edges)+list(bm.faces),plane_co=axis*(dist+shift*.012),plane_no=axis,dist=.00001)
        bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.to_mesh(mesh);bm.free()
        o.parent_type='OBJECT';o.matrix_parent_inverse=__import__('mathutils').Matrix.Identity(4)
        mod=o.modifiers.new('Articulacoes','ARMATURE');mod.object=rig
        groups=[o.vertex_groups.new(name=k) for k in chain]
        for v in mesh.vertices:
            def weight(t):
                u=min(1,max(0,.5+(v.co.dot(axis)-t)/.12));return u*u*(3-2*u)
            f,g=map(weight,stops)
            for grp,val in zip(groups,[1-f,f-g,g]):
                if val>0:grp.add([v.index],val,'REPLACE')
    parts.append(dict(layer=n,bone=b,uv=points,frame=dst,box=uv))
layer('Capa','cape',(1254,414,520,439),(167,436,920,745),[(1352,544),(1254,740),(1254,853),(1774,853),(1774,760),(1690,544)])
layer('Perna.R','thigh.R',(830,490,208,329),(398,876,221,344),[(848,490),(848,730),(830,761),(830,819),(1038,819),(1038,490)])
layer('Perna.L','thigh.L',(1040,490,211,331),(637,876,220,344))
layer('Corpo','chest',(229,446,411,411),(400,592,456,429),[(300,446),(271,550),(230,620),(229,857),(640,857),(640,604),(575,446)])
layer('Braco.R','arm.R',(4,453,274,299),(157,627,302,305),[(4,453),(4,751),(205,751),(205,617),(278,546),(278,453)])
layer('Braco.L','arm.L',(599,454,250,298),(795,627,303,305),[(599,454),(600,530),(612,566),(650,608),(680,655),(680,752),(828,752),(847,710),(847,454)])
layer('Orelha.R','ear.R',(333,20,362,406),(126,141,422,481),[(333,20),(333,426),(695,426),(680,295),(695,20)])
layer('Orelha.L','ear.L',(1065,19,377,407),(710,140,420,482),[(1065,19),(1065,424),(1340,424),(1442,363),(1442,19)])
layer('Gola','clasp',(1318,414,407,115),(308,535,638,165),[(1318,414),(1318,540),(1334,537),(1360,510),(1410,508),(1482,518),(1495,529),(1545,529),(1560,518),(1630,507),(1680,511),(1725,542),(1725,414)])
layer('Cabeca','head',(681,68,385,358),(412,175,437,405),[(696,68),(687,230),(681,314),(681,426),(1066,426),(1066,68)])
layer('Coroa','crown',(26,88,302,263),(458,10,340,264),[(26,88),(26,316),(74,316),(104,309),(177,305),(245,309),(290,317),(328,317),(328,88)])
layer('Tromba','trunk1',(1486,78,251,312),(553,382,220,250))
(base/'mapa.json').write_text(json.dumps(dict(canvas=1254,atlas=[1774,887],parts=parts,bones={b.name:dict(parent=b.parent.name if b.parent else None,head=list(b.head_local),tail=list(b.tail_local)) for b in rig.data.bones}),indent=2))
volume.hide_viewport=True;ref.hide_viewport=True
cam=obj(puppet,'Camera',bpy.data.cameras.new('Frontal'));cam.data.type='ORTHO';cam.data.ortho_scale=2.15;cam.location=(0,-6,1);cam.rotation_euler[0]=math.pi/2;sc.camera=cam
sc.render.engine='CYCLES';sc.cycles.samples=2;sc.cycles.use_denoising=False
sc.view_settings.view_transform='Standard';sc.render.film_transparent=True
sc.render.resolution_x=sc.render.resolution_y=800;sc.render.resolution_percentage=100
sc.render.filepath=str(base/'Prova.png')
bpy.ops.render.render(write_still=True)
sc.render.filepath='//Prova.png'
sc.frame_start=1;sc.frame_end=48;sc.render.fps=24
# Local Z is perpendicular to the artwork, including on mirrored limbs.
keys={'arm.L':[0,22,16,24,0],'forearm.L':[0,28,40,27,0],'hand.L':[0,-12,8,-12,0],
      'ear.R':[0,7,-2,5,0],'head':[0,-5,-2,-4,0],'trunk1':[0,16,5,14,0]}
for k,values in keys.items():
    b=rig.pose.bones[k];b.rotation_mode='XYZ'
    for frame,v in zip((1,14,24,34,48),values):
        b.rotation_euler.z=math.radians(v);b.keyframe_insert(data_path='rotation_euler',frame=frame)
rig.animation_data.action.name='King | Aceno de teste'
sc.frame_set(14);sc.render.filepath=str(base/'Aceno.png');bpy.ops.render.render(write_still=True)
sc.frame_set(1);sc.render.filepath='//Prova.png'
for b in rig.pose.bones:b.lock_rotation=(True,True,False)
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            v=area.spaces.active;v.region_3d.view_perspective='CAMERA';v.shading.type='MATERIAL'
rig.select_set(True);bpy.context.view_layer.objects.active=rig
bpy.ops.wm.save_as_mainfile(filepath=str(base/'King-Rico.blend'),compress=True)
