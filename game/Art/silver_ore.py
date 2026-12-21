"""Silver ore for the Factory. Built in isolation or via goods.py."""
import math
import bmesh
import bpy
from mathutils import Vector

def build(variant=1):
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

    if variant == 1:
        _wedge(mesh, hull)
        name = 'RawOre'
    elif variant == 2:
        _slab(hull)
        bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=.0005)
        bmesh.ops.dissolve_degenerate(mesh, edges=list(mesh.edges), dist=.0005)
        name = 'RawOre02'
    else:
        raise ValueError(variant)
    # Match the radius of the old asset while rotating about the chute axis.
    scale = .239 / max(v.co.length for v in mesh.verts)
    for v in mesh.verts:
        v.co *= scale
    mesh.normal_update()
    data = bpy.data.meshes.new(name)
    mesh.to_mesh(data)
    mesh.free()
    data.update()
    for material_name, color, metal, rough in [('KR_Basalt','381c56',.12,.49), ('KR_SilverOre','ccddf6',.91,.17)]:
        m = bpy.data.materials.new(material_name)
        m.diffuse_color = tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
        m.metallic, m.roughness = metal, rough
        m.use_nodes = True
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = m.diffuse_color
        p.inputs['Metallic'].default_value = metal
        p.inputs['Roughness'].default_value = rough
        data.materials.append(m)
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _wedge(mesh, hull):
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


def _slab(hull):
    # Split slab: two shelves with a sloping fault and a sheared end.
    hull([(-1.22,-.11,-.08),(-.98,-.41,-.14),(-.36,-.56,-.18),(.36,-.62,-.13),
          (1.12,-.28,.08),(1.02,.31,.05),(.39,.53,-.04),(-.65,.41,-.16),
          (-.92,-.12,-.30),(-.33,-.34,-.43),(.52,-.36,-.39),(.92,-.06,-.26),
          (.21,.42,-.34),(-.54,.29,-.41),(-.32,.06,.12)], 0, .036)
    hull([(-1.15,-.13,-.04),(-.78,-.43,-.02),(.21,-.52,.08),(.85,-.34,.19),
          (1.04,.14,.17),(.48,.53,.06),(-.44,.49,-.07),(-.96,.29,-.08),
          (-.84,-.23,.18),(-.36,-.28,.36),(.24,-.36,.41),(.64,-.25,.37),
          (.71,.19,.40),(.13,.39,.44),(-.52,.24,.28)], 0, .035)
    # The broken end is offset from the grain.
    hull([(.49,.16,.1),(.61,-.29,.11),(1.04,-.27,.14),(1.20,.02,.08),
          (1.09,.18,.21),(.85,.32,.25),(.73,-.17,.47),(.98,-.09,.34)], 0, .025)
    hull([(-.88,-.37,-.12),(-.54,-.60,-.13),(-.11,-.56,-.17),(-.44,-.34,-.31),
          (-.58,-.56,-.27),(-.89,-.43,-.22)], 0, .018)
    # A purple spur breaks through the seam at the tapered end.
    hull([(-1.18,-.14,-.03),(-.88,-.49,-.14),(-.65,-.55,-.22),(-.51,-.42,-.06),
          (-.63,-.49,.08),(-.96,-.27,.21),(-.68,-.17,.17),(-.93,-.12,-.16)], 0, .025)
    # Silver connects both halves. Individual facets break up the exposed seam.
    hull([(-1.13,-.14,-.09),(-.76,-.44,-.09),(-.32,-.51,-.21),(.30,-.56,-.15),
          (1.05,-.26,.02),(1.07,.14,.02),(.36,.48,-.08),(-.62,.41,-.14),
          (-.91,-.21,.03),(-.26,-.46,.06),(.35,-.51,.10),(.86,-.26,.21),
          (.55,.49,.12),(-.43,.46,.04)], 1, .022)
    def chip(center, axis, across, depth):
        c, a, b, n = map(Vector, (center, axis, across, depth))
        outline = [(-1,-.27),(-.54,-.98),(.85,-.48),(1,.31),(-.25,.97)]
        hull([c+(a*x+b*y)*r+n*(z+.18*x-.2*y) for x,y in outline
              for r,z in [(.82,-1.6),(1,0),(.69,.68)]], 1, 0)
    for x,y,z,w,h in [(-.53,-.50,-.06,.115,.065),
                      (-.19,-.55,-.06,.22,.14),(.17,-.56,-.04,.25,.09),
                      (.47,-.52,.02,.19,.15),(.78,-.42,.10,.20,.085),
                      (-.42,.46,-.03,.20,.10),(.08,.50,.01,.32,.13),(.54,.46,.06,.19,.09)]:
        chip((x,y,z),(w,0,.21*w),(-.04,0,h),(0,math.copysign(.085,y),.012))
    chip((-.20,-.44,.19),(.14,.12,.16),(.11,-.05,-.045),(-.03,-.085,.05))
    chip((-.05,-.28,.35),(.15,.19,.04),(.13,-.09,.02),(0,0,.1))
    for x,y,z,r in [(-.40,-.22,.32,.135),(-.28,-.04,.36,.09),(.53,.22,.41,.105),
                    (.18,-.23,-.394,.15),(.36,-.06,-.37,.105),(-.39,.24,-.37,.115)]:
        chip((x,y,z),(.56*r,r,.01),(r,-.45*r,0),(0,0,math.copysign(.085,z)))
    chip((1.09,-.06,.085),(0,.14,.04),(0,-.03,.12),(.07,0,0))
