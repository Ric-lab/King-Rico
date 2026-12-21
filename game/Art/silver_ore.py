"""Silver ore for the Factory. Built in isolation or via goods.py."""
import math
import bmesh
import bpy
from mathutils import Vector

def build():
    mesh = bmesh.new()

    def hull(points, material, bevel):
        part = bmesh.new()
        for p in points:
            part.verts.new(p)
        bmesh.ops.convex_hull(part, input=list(part.verts))
        bmesh.ops.delete(part, geom=[v for v in part.verts if not v.link_faces], context='VERTS')
        bmesh.ops.recalc_face_normals(part, faces=list(part.faces))
        if bevel:
            bmesh.ops.bevel(part, geom=list(part.edges)+list(part.verts), offset=bevel,
                            segments=1, clamp_overlap=True, affect='EDGES')
        # Keep hard edges and tight highlights even when seen from underneath.
        verts = {v: mesh.verts.new(v.co) for v in part.verts}
        for f in part.faces:
            mesh.faces.new([verts[v] for v in f.verts]).material_index = material
        part.free()

    # Fractured wedge. Staggered strata and a chipped lower lip break up
    # the silhouette, even when the ore tumbles and the tip faces the camera.
    hull([(-.93,-.36,-.39), (-.64,-.68,-.46), (.42,-.62,-.53), (.94,-.22,-.46),
          (.91,.44,-.27), (-.14,.61,-.48), (-.92,.27,-.26),
          (-.87,-.32,.41), (-.37,-.59,.28), (.13,-.67,.08), (.85,-.39,.03),
          (1.03,.24,.09), (.42,.57,.22), (-.58,.45,.53),
          (-.65,-.17,.81), (-.29,-.29,.83), (.15,.24,.62), (-.58,.25,.75)], 0, .045)
    hull([(-1.08,-.30,.12), (-.88,-.56,.06), (-.47,-.51,.08), (-.45,.23,.35),
          (-.68,.47,.40), (-1.05,.23,.24), (-1.03,-.19,.61), (-.75,-.36,.88),
          (-.58,-.14,.90), (-.68,.37,.77), (-.93,.25,.56)], 0, .035)
    hull([(-.72,-.56,-.48), (-.07,-.79,-.51), (.24,-.62,-.55), (.44,-.32,-.46),
          (-.27,-.30,-.14), (-.71,-.53,.05), (-.31,-.76,.04), (.17,-.78,-.21),
          (.39,-.5,-.23)], 0, .03)
    hull([(.27,-.54,-.33), (.58,-.62,-.34), (1.01,-.46,-.22), (1.12,-.10,-.14),
          (.95,.22,-.07), (.38,.16,.10), (.42,-.50,.31), (.66,-.49,.21),
          (.97,-.28,.05), (.58,.09,.34)], 0, .034)
    hull([(-.79,-.35,-.35), (-.36,-.57,-.66), (.44,-.33,-.68), (.72,.15,-.49),
          (.11,.46,-.62), (-.68,.26,-.54), (-.54,.37,-.14), (.46,.21,-.14),
          (.32,-.39,-.25)], 0, .028)
    mesh.normal_update()
    from mathutils.bvhtree import BVHTree
    surface = BVHTree.FromBMesh(mesh)

    def silver(direction, size, tilt):
        n = Vector(direction).normalized()
        pos, normal, _, _ = surface.ray_cast(n*3, -n)
        axis = (n*.72+normal*.28).normalized()
        x = axis.orthogonal().normalized()
        u = x*math.cos(tilt)+axis.cross(x)*math.sin(tilt)
        v = axis.cross(u)
        # A broad cut face, sloping shoulder and a buried root.
        points = []
        cut = [(-1,-.35),(.46,-.85),(1,.28),(-.4,.96)]
        if size >= .22:
            cut = [(-1.15,-.2),(-.33,-.89),(.93,-.58),(1.03,.24),(-.28,.84)]
        for z, width in [(-.85,.8),(.12,1),(.49,.68)]:
            for a, c in cut:
                points.append(pos + size*(u*(a*width)+v*(c*width*.87)+axis*(z+a*.19-c*.15)))
        hull(points, 1, 0)

    # One slanted seam, smaller satellites, and exposed silver on the reverse.
    for d, r, t in [
        ((-.68,-1,.94),.18,.42), ((-.37,-1,.53),.32,.41), ((.18,-1,.21),.26,.47),
        ((.47,-1,-.07),.13,.62), ((.65,-1,-.33),.09,.34), ((-.8,-1,-.48),.13,.7),
        ((-.64,-.34,1),.24,.55), ((-.2,.15,1),.18,.13), ((.76,.11,1),.105,.48),
        ((1,-.22,.04),.19,.59), ((1,.23,-.09),.13,.82),
        ((-1,.12,.15),.23,.47), ((-1,.44,.32),.12,.45), ((-.61,1,.37),.27,.62),
        ((-.05,1,.15),.20,.92), ((.70,1,-.51),.23,.3), ((.80,-.3,-1),.24,.18),
        ((.23,-.28,-1),.12,-.1), ((-.48,.25,-1),.26,.22)]:
        silver(d, r, t)
    # Match the radius of the old asset while rotating about the chute axis.
    scale = .239 / max(v.co.length for v in mesh.verts)
    for v in mesh.verts:
        v.co *= scale
    mesh.normal_update()
    data = bpy.data.meshes.new('RawOre')
    mesh.to_mesh(data)
    mesh.free()
    data.update()
    for name, color, metal, rough in [('KR_Basalt','381c56',.12,.49), ('KR_SilverOre','ccddf6',.91,.17)]:
        m = bpy.data.materials.new(name)
        m.diffuse_color = tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
        m.metallic, m.roughness = metal, rough
        m.use_nodes = True
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = m.diffuse_color
        p.inputs['Metallic'].default_value = metal
        p.inputs['Roughness'].default_value = rough
        data.materials.append(m)
    obj = bpy.data.objects.new('RawOre', data)
    bpy.context.scene.collection.objects.link(obj)
    return obj
