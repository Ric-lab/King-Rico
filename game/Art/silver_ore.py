"""Silver ore for the Factory. Built in isolation or via goods.py."""
import math
import random
import bmesh
import bpy
from mathutils import Vector

def build():
    rng = random.Random(89)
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

    def basalt(center, radii, phase):
        points = []
        for k, (z, width, count) in enumerate([(-.83,.58,5),(-.28,1,8),(.42,.88,7),(.86,.46,5)]):
            for i in range(count):
                t = phase + i*math.tau/count + .32*k + rng.uniform(-.14,.14)
                r = width*rng.uniform(.87,1.09)
                points.append(Vector(center) + Vector((math.cos(t)*r*radii[0], math.sin(t)*r*radii[1],
                                                        (z+rng.uniform(-.105,.105))*radii[2])))
        hull(points, 0, .045*min(radii))

    basalt((0,0,0), (1,.88,.91), .32)
    basalt((-.57,-.22,-.19), (.55,.57,.57), .1)
    basalt((.49,.1,-.29), (.59,.65,.53), .23)
    basalt((-.3,.27,.4), (.59,.5,.57), .81)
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

    for d, r, t in [
        ((.05,-1,.73),.32,.2), ((.52,-1,.49),.235,.21), ((.79,-1,.18),.13,.65),
        ((-.48,-1,.88),.16,.34), ((.4,-.2,1),.23,-.4), ((.75,-.17,1),.097,.14),
        ((1,-.22,-.1),.26,.32), ((1,.19,.06),.14,.92), ((-.6,-1,-.29),.17,.1),
        ((-.91,.14,.27),.27,.51), ((-.87,.51,.12),.14,.8), ((-.3,.9,.66),.32,.2),
        ((.13,1,.43),.19,1), ((.63,.88,-.41),.26,.4), ((.18,-.7,-1),.245,.26),
        ((-.4,.3,-1),.31,.1), ((-.16,.15,-1),.145,-.18)]:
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
    for name, color, metal, rough in [('KR_Basalt','2e3851',.20,.44), ('KR_SilverOre','e5f5ff',.9,.19)]:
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
