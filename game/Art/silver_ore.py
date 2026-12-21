"""Silver ore for the Factory. Built in isolation or via goods.py."""
import math
import bmesh
import bpy
from mathutils import Vector

def _mesh_builder():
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

    return mesh, hull


def build_clean(variant):
    # Three cuts of the same metal: split nugget, stepped flake, rising wedge.
    # Each shoulder sinks into the core so the lump reads as one at tray scale.
    mesh, hull = _mesh_builder()
    def cut(points):
        hull(points, 0, .038)

    if variant == 1:
        cut([(-.92,-.1,-.1),(-.61,-.64,-.22),(.08,-.72,-.33),(.62,-.46,-.19),
             (.75,.13,-.26),(.2,.68,-.1),(-.67,.5,-.22),(-.38,.12,-.73),(.29,-.19,-.65),
             (-.8,-.17,.34),(-.35,-.51,.52),(.1,-.39,.59),(.48,.29,.35),
             (-.53,.27,.75),(-.15,.13,.83)])
        cut([(-.12,-.48,-.29),(.38,-.76,-.12),(.86,-.4,-.2),(.95,.22,.2),
             (.44,.56,.26),(.13,.19,.46),(.31,-.43,.58),(.67,-.29,.51),(.39,.2,-.5)])
    elif variant == 2:
        cut([(-1,-.25,-.16),(-.68,-.55,-.15),(.13,-.61,-.27),(.96,-.23,-.15),
             (.86,.28,.03),(.23,.66,-.08),(-.81,.4,-.08),(-.31,-.05,-.52),(.54,.18,-.39),
             (-.85,-.19,.16),(-.24,-.43,.24),(.77,-.26,.17),(.58,.29,.32),(-.48,.36,.2)])
        cut([(-.57,-.38,.12),(.04,-.49,.08),(.64,-.21,.07),(.44,.47,.13),
             (-.49,.39,.09),(-.39,-.22,.32),(.14,-.3,.52),(.56,.06,.39),(.21,.26,.58)])
    elif variant == 3:
        cut([(-.83,-.19,-.41),(-.35,-.57,-.51),(.54,-.52,-.39),(.78,.11,-.32),
             (.31,.54,-.51),(-.59,.48,-.25),(-.12,.17,-.75),(-.62,-.24,.07),
             (.07,-.51,.31),(.59,-.18,.65),(.47,.27,.87),(.02,.16,.81),(-.29,.39,.57)])
        cut([(-.88,.13,-.23),(-.65,-.49,-.34),(-.08,-.64,-.17),(.06,-.12,.15),
             (-.42,.24,.33),(-.64,-.18,.46),(-.41,-.32,.39),(-.29,.27,-.39)])
    else:
        raise ValueError(variant)
    name = 'CleanOre' if variant == 1 else f'CleanOre{variant:02d}'
    return _finish(mesh, name, .172, [SILVER])


EMERALD = ("KR_OreFleck","31ef8c",.24,.16)


def build_emerald():
    # One fractured prism, with a short broken shoulder and an off-centre ridge.
    mesh, hull = _mesh_builder()
    hull([(-.68,-.22,-.39),(-.27,-.54,-.57),(.42,-.43,-.49),(.67,.07,-.42),
          (.23,.52,-.46),(-.47,.39,-.58),(-.09,.06,-.78),
          (-.49,-.26,.38),(-.16,-.58,.13),(.58,-.27,.24),(.76,.12,.07),
          (.36,.55,.42),(-.33,.44,.23),(-.11,.04,.85),(.24,.16,.88),
          (.44,-.17,.77)],0,.035)
    hull([(-.81,-.21,-.31),(-.44,-.63,-.43),(.25,-.55,-.28),(-.16,.16,-.37),
          (-.69,.16,-.28),(-.72,-.23,.19),(-.45,-.52,.06),(-.15,-.48,.21),
          (-.43,.04,.28)],0,.028)
    return _finish(mesh, 'EmeraldShard', .172, [EMERALD])


def build_cut_emerald():
    # Emerald cut. Parallel steps around a broad table, clipped corners and a short keel.
    mesh = bmesh.new()
    previous = None
    for x,y,clip,z,tones in [
        (.09,.21,.05,-.59,None),
        (.54,.68,.19,-.36,(1,0,0,1)),
        (.78,.94,.29,-.12,(0,1,1,0)),
        (.84,1.,.32,-.045,(1,1,1,1)),
        (.84,1.,.32,.025,(0,2,0,2)),
        (.79,.95,.30,.105,(2,0,2,0)),
        (.68,.84,.27,.215,(0,1,1,2)),
        (.53,.69,.22,.31,(1,2,0,1)),
        (.47,.63,.20,.331,(2,0,2,0))
    ]:
        ring = [mesh.verts.new((u,v,z)) for u,v in [
            (-x+clip,-y),(x-clip,-y),(x,-y+clip),(x,y-clip),
            (x-clip,y),(-x+clip,y),(-x,y-clip),(-x,-y+clip)]]
        if previous is None:
            mesh.faces.new(ring[::-1]).material_index = 1
        else:
            for i in range(8):
                j = (i+1)%8
                face = mesh.faces.new((previous[i],previous[j],ring[j],ring[i]))
                face.material_index = tones[i%4]
        previous = ring
    mesh.faces.new(ring)
    return _finish(mesh, "CutEmerald", .18, [
        EMERALD, ("KR_GemDepth","008562",.26,.14), ("KR_GemLight","83ffcc",.21,.1)])


SILVER = ('KR_SilverOre','ccddf6',.91,.17)


def build(variant=1):
    mesh, hull = _mesh_builder()
    if variant == 1:
        _wedge(mesh, hull)
        name = 'RawOre'
    elif variant in (2, 3, 4, 5):
        shape = {2: _slab, 3: _peaks, 4: _block, 5: _emerald}[variant]
        shape(mesh, hull)
        bmesh.ops.remove_doubles(mesh, verts=list(mesh.verts), dist=.0005)
        bmesh.ops.dissolve_degenerate(mesh, edges=list(mesh.edges), dist=.0005)
        name = f'RawOre{variant:02d}'
    else:
        raise ValueError(variant)
    materials = [('KR_Basalt','381c56',.12,.49), SILVER]
    if variant >= 2:
        materials.append(('KR_OreGlass','74dafe',.18,.07))
    if variant >= 3:
        materials.append(("KR_OreGold","efb854",.88,.25))
    if variant >= 4:
        materials.append(EMERALD)
    return _finish(mesh, name, .239, materials)


def set_material(m, color, metal, rough):
    m.diffuse_color = tuple((int(color[i:i+2],16)/255)**2.2 for i in (0,2,4))+(1,)
    m.metallic, m.roughness = metal, rough
    m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = m.diffuse_color
    p.inputs['Metallic'].default_value = metal
    p.inputs['Roughness'].default_value = rough


def _finish(mesh, name, radius, materials):
    # Match the radius of the old asset while rotating about the chute axis.
    scale = radius / max(v.co.length for v in mesh.verts)
    for v in mesh.verts:
        v.co *= scale
    mesh.normal_update()
    data = bpy.data.meshes.new(name)
    mesh.to_mesh(data)
    mesh.free()
    data.update()
    for material_name, color, metal, rough in materials:
        m = bpy.data.materials.get(material_name) or bpy.data.materials.new(material_name)
        set_material(m, color, metal, rough)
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


def _slab(mesh, hull):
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
    # Keep the core dark between the shelves.
    hull([(-1.13,-.14,-.09),(-.76,-.44,-.09),(-.32,-.51,-.21),(.30,-.56,-.15),
          (1.05,-.26,.02),(1.07,.14,.02),(.36,.48,-.08),(-.62,.41,-.14),
          (-.91,-.21,.03),(-.26,-.46,.06),(.35,-.51,.10),(.86,-.26,.21),
          (.55,.49,.12),(-.43,.46,.04)], 0, .022)
    inset = _surface_insetter(mesh, hull)
    # Local coordinates on each exposed side, radius and cut angle.
    top, bottom = (0,0,1), (0,0,-1)
    front, back = (0,-1,0), (0,1,0)
    for side, cuts in [
        (top, [(-.78,-.08,.14,.3),(-.36,.26,.11,.5),(.08,-.16,.18,.7),(.53,.17,.09,.1),(.90,-.15,.11,.4)]),
        (bottom, [(-.72,.08,.13,.2),(-.24,-.23,.17,.5),(.28,.22,.14,1),(.75,-.14,.14,-.4)]),
        (front, [(-.66,-.11,.10,-.4),(-.26,.04,.16,.4),(.35,-.12,.13,1),(.80,.13,.12,.3)]),
        (back, [(-.73,.11,.11,.3),(-.23,-.11,.17,.6),(.32,.14,.13,.3),(.79,-.03,.09,.5)])]:
        for x, y, size, angle in cuts:
            inset((x,y,0) if side[2] else (x,0,y), side, size, angle, 1)
    for side, p, r in [(top,(-.42,-.20,0),.128),(top,(.40,.03,0),.105),
                       (front,(.61,0,.13),.092),(back,(-.50,0,.14),.115),
                       (bottom,(.08,-.21,0),.12),(bottom,(.54,.05,0),.08)]:
        inset(p, side, r, .62, 2)


def _surface_insetter(mesh, hull):
    # Seat the inclusions on the fractured rock, leaving gaps along the fault.
    from mathutils.bvhtree import BVHTree
    mesh.normal_update()
    rock = BVHTree.FromBMesh(mesh)
    def inset(point, axis, radius, tilt, material):
        d = Vector(axis)
        pos, n, _, _ = rock.ray_cast(Vector(point)+d*2, -d)
        if pos is None:
            raise ValueError(point)
        n = (n+d).normalized()
        tangent = n.orthogonal().normalized()
        a = tangent*math.cos(tilt) + n.cross(tangent)*math.sin(tilt)
        b = n.cross(a)
        profile = [(-1,-.23),(-.45,-.90),(.84,-.52),(1,.26),(-.19,.88)]
        if material == 4 and radius < .075:
            # Tiny emerald flecks with a single sharp highlight.
            hull([pos + radius*(a*x+b*y) for x,y in profile] +
                 [pos-n*radius, pos+n*.78*radius], material, 0)
            return
        crown = .94 if material == 2 else .46
        hull([pos+radius*(r*(a*x+b*y*.81)+n*(z+.16*x-.11*y))
              for x,y in profile for r,z in [(.72,-.87),(1,.09),(.56,crown)]], material, 0)

    return inset


def _peaks(mesh, hull):
    # A shared root and two off-axis fracture planes open into a deep notch.
    hull([(-.68,-.17,-.47),(-.31,-.56,-.46),(.34,-.54,-.51),(.76,-.13,-.32),
          (.57,.38,-.40),(-.25,.53,-.39),(-.65,.27,-.31),(-.44,-.15,-.83),
          (.05,-.30,-.93),(.47,-.04,-.72),(.15,.36,-.75),(-.56,-.2,.03),
          (-.15,-.54,.06),(.38,-.36,-.04),(.58,.1,.04),(-.16,.43,.18)],0,.04)
    hull([(-.70,-.13,-.24),(-.38,-.50,-.26),(.10,-.36,-.15),(.18,.12,-.15),
          (-.05,.48,-.13),(-.61,.31,-.19),(-.72,.15,.44),(-.56,-.32,.54),
          (-.23,-.41,.32),(-.06,-.16,.57),(-.16,.24,.73),(-.50,.25,.84),
          (-.47,-.03,1.03),(-.31,-.14,.92)],0,.034)
    hull([(.03,-.39,-.27),(.48,-.42,-.35),(.77,-.04,-.22),(.60,.37,-.17),
          (.12,.38,-.22),(.06,.07,.07),(.27,-.34,.28),(.65,-.25,.36),
          (.79,.01,.33),(.67,.16,.68),(.48,.23,.59),(.38,-.06,.52)],0,.032)
    hull([(-.63,.18,-.36),(-.34,.55,-.29),(.20,.48,-.25),(.25,.39,.04),
          (-.22,.57,.23),(-.43,.43,.36),(-.62,.17,.22)],0,.025)
    inset = _surface_insetter(mesh, hull)
    _gold_seams(mesh, _peak_faults)
    # Unequal pairs define the silver deposits. Keep the ridge faces open.
    for side, deposits in [
        (-1, [(-.36,.54,.194,.6),(-.49,.35,.089,.37),(.21,-.40,.153,.52),
              (.36,-.31,.076,.95),(.55,.17,.094,-.15)]),
        (1, [(.45,.29,.177,-.52),(.54,.09,.078,-.25),(-.26,-.29,.16,.33),
             (-.43,-.19,.079,.74),(-.35,.64,.096,.3)])]:
        for x,z,r,t in deposits:
            inset((x,0,z),(0,side,0),r,t,1)
    for side,y,z,r in [(-1,.08,.15,.139),(-1,.15,.32,.068),(-1,-.08,-.46,.12),
                        (1,.02,-.21,.148),(1,-.07,-.38,.086),(1,.12,.40,.078)]:
        inset((0,y,z),(side,0,0),r,y-z,1)
    inset((-.19,.05,0),(0,0,-1),.164,.7,1)
    # Blue glass grows out of the cleft and the fractured heel.
    for x,z,side,r,tilt in [(-.095,.055,-1,.135,.84),(.03,.01,-1,.078,-.21),
                            (.10,-.09,1,.12,.32),(.21,-.04,1,.067,.7)]:
        inset((x,0,z),(0,side,0),r,tilt,2)
    for side,y,z,r in [(-1,.07,.69,.101),(1,-.12,.15,.085)]:
        inset((0,y,z),(side,0,0),r,.6,2)
    inset((.29,-.05,0),(0,0,-1),.115,.35,2)


def _gold_seams(mesh, paths):
    # Project tapered triangular inlays onto the stone before adding inclusions.
    from mathutils.bvhtree import BVHTree
    mesh.normal_update()
    rock = BVHTree.FromBMesh(mesh)
    def trace(side, path):
        normal = Vector((0, side, 0))
        last = None
        for i, (x, z, w) in enumerate(path):
            center, _, _, _ = rock.ray_cast(Vector((x, 2*side, z)), -normal)
            if center is None:
                raise ValueError((side,x,z))
            a, b, _ = path[max(0, i-1)]
            c, d, _ = path[min(len(path)-1, i+1)]
            across = Vector((d-b,0,a-c)).normalized()*w
            ring = [mesh.verts.new(center+offset) for offset in
                    (normal*.012, across-normal*.004, -across-normal*.004)]
            if last is None:
                mesh.faces.new(ring).material_index = 3
            else:
                for j in range(3):
                    k = (j+1)%3
                    mesh.faces.new((last[j],last[k],ring[k],ring[j])).material_index = 3
            last = ring
        mesh.faces.new(last).material_index = 3
    paths(trace)
    mesh.normal_update()
    bmesh.ops.recalc_face_normals(mesh, faces=[f for f in mesh.faces if f.material_index==3])


def _peak_faults(trace):
    # One main fault per face, branching along the cut edges.
    trace(-1, [(-.46,.84,.003),(-.32,.68,.011),(-.36,.54,.018),(-.22,.36,.015),
               (-.26,.24,.012),(-.12,.11,.018),(-.09,.02,.012),(-.02,-.12,.016),
               (.11,-.19,.012),(.09,-.32,.014),(.23,-.42,.010),(.28,-.56,.003)])
    trace(-1, [(-.02,-.12,.011),(-.22,-.16,.012),(-.25,-.23,.009),(-.37,-.26,.003)])
    trace(-1, [(.13,.02,.003),(.26,.13,.014),(.33,.14,.011),(.41,.35,.004)])
    trace(1, [(.61,.51,.004),(.44,.31,.015),(.36,.13,.011),(.21,.05,.017),
              (.12,-.09,.019),(-.08,-.12,.013),(-.15,-.25,.018),(-.34,-.33,.013),
              (-.30,-.46,.010),(-.44,-.55,.003)])
    trace(1, [(.12,-.09,.010),(.27,-.20,.012),(.25,-.29,.007),(.31,-.39,.003)])
    trace(1, [(-.35,.64,.005),(-.26,.49,.012),(-.32,.38,.009),(-.39,.23,.004)])


def _block(mesh, hull):
    # Broad foot, a high tilted cap and a missing front-right corner.
    hull([(-.83,-.45,-.36),(-.61,-.65,-.44),(.52,-.68,-.46),(.85,-.38,-.35),
          (.76,.44,-.36),(.41,.61,-.42),(-.62,.54,-.38),(-.87,.18,-.32),
          (-.55,-.37,-.69),(.34,-.49,-.68),(.64,.28,-.57),(-.47,.41,-.63),
          (-.72,-.36,.14),(.21,-.53,.04),(.66,-.34,-.02),(.59,.4,.21),
          (-.42,.49,.15)],0,.04)
    hull([(-.73,-.36,-.14),(-.50,-.57,-.08),(.15,-.61,-.16),(.6,-.12,-.11),
          (.65,.38,-.05),(.32,.56,-.04),(-.67,.42,-.17),(-.83,.08,.04),
          (-.68,-.24,.48),(-.37,-.48,.56),(.05,-.53,.62),(.49,-.12,.67),
          (.51,.28,.57),(.14,.46,.73),(-.46,.33,.55),(-.59,.05,.60)],0,.04)
    hull([(-.84,-.25,-.18),(-.75,-.53,-.12),(-.45,-.60,-.16),(-.31,-.34,-.1),
          (-.54,-.12,.29),(-.75,-.19,.31),(-.63,-.48,.25),(-.46,-.51,.15)],0,.024)
    hull([(.45,-.03,-.11),(.52,-.17,.29),(.68,.02,.39),(.78,.24,.36),
          (.7,.49,.31),(.45,.42,.23),(.81,.39,-.25),(.80,-.10,-.32)],0,.03)
    inset = _surface_insetter(mesh,hull)
    _gold_seams(mesh, _block_faults)
    # Follow the exposed diagonal with a large deposit and two tapering chips.
    for x,z,r,t in [(.31,.27,.225,.68),(.15,.44,.105,.58),(.49,.14,.096,.44),
                    (-.56,-.12,.144,.3),(-.39,-.19,.076,.43),(.04,-.49,.095,.96)]:
        inset((x,0,z),(0,-1,0),r,t,1)
    for x,z,r in [(-.31,.25,.19),(-.16,.36,.096),(.39,-.26,.16),(.22,-.34,.073)]:
        inset((x,0,z),(0,1,0),r,.48,1)
    for side,y,z,r in [(-1,.19,.30,.152),(-1,-.1,-.38,.117),
                       (1,.24,.19,.152),(1,-.32,-.28,.115)]:
        inset((0,y,z),(side,0,0),r,.7,1)
    for sign,x,y,r in [(1,-.33,.06,.135),(1,-.17,.15,.071),
                       (-1,.18,.08,.16),(-1,-.35,-.20,.1)]:
        inset((x,y,0),(0,0,sign),r,.3,1)
    for x,z,side,r in [(-.33,.29,-1,.105),(-.43,.24,-1,.058),
                       (.58,-.31,-1,.098),(.25,.29,1,.131),(-.56,-.24,1,.08)]:
        inset((x,0,z),(0,side,0),r,.74,2)
    inset((.23,.03,0),(0,0,1),.091,.55,2)
    for side, flecks in [(-1,[(-.1,.07,.05),(-.04,.14,.029),(.24,-.25,.049),
                              (.34,-.27,.031),(-.59,-.36,.034)]),
                         (1,[(-.05,-.07,.05),(.04,-.12,.028),(.40,.09,.044)])]:
        for x,z,r in flecks:
            inset((x,0,z),(0,side,0),r,.27,4)
    for side in (-1,1):
        inset((0,.08,-.06),(side,0,0),.043,.7,4)
        inset((0,.16,-.03),(side,0,0),.026,.3,4)
        inset((-.08,-.21,0),(0,0,side),.043,.7,4)


def _block_faults(trace):
    trace(-1,[(-.52,.42,.004),(-.34,.29,.015),(-.24,.16,.012),(-.10,.07,.015),
              (.05,.11,.01),(.12,.21,.015),(.31,.27,.004)])
    trace(-1,[(-.24,.16,.009),(-.36,.04,.014),(-.34,-.05,.009),(-.56,-.12,.003)])
    trace(-1,[(.43,.17,.003),(.34,.04,.014),(.37,-.09,.011),(.24,-.25,.013),
              (.08,-.33,.01),(.04,-.49,.004)])
    trace(1,[(-.36,.46,.004),(-.31,.25,.013),(-.16,.05,.017),(-.05,-.07,.01),
             (.13,-.05,.015),(.24,-.19,.013),(.39,-.26,.004)])
    trace(1,[(.13,-.05,.01),(.19,.11,.012),(.26,.17,.008),(.25,.29,.003)])
    # Thin offshoots across the upper face, the broken corner and the back.
    trace(-1,[(.05,.11,.010),(-.03,.25,.013),(-.01,.36,.009),(-.15,.51,.003)])
    trace(-1,[(.37,-.09,.011),(.49,-.15,.013),(.57,-.14,.009),(.60,-.30,.003)])
    trace(1,[(-.16,.05,.010),(-.30,.01,.013),(-.39,-.12,.008),(-.54,-.21,.003)])


def _emerald(mesh, hull):
    # Keep a continuous, fractured basalt silhouette around shallow deposits.
    hull([(-.98,-.16,-.12),(-.64,-.53,-.25),(-.08,-.71,-.18),(.63,-.49,-.29),
          (.91,-.08,-.12),(.68,.48,-.09),(-.03,.68,-.12),(-.75,.37,-.21),
          (-.51,-.22,-.57),(.10,-.34,-.66),(.62,.12,-.48),(-.26,.43,-.53),
          (-.70,-.16,.29),(-.22,-.52,.48),(.48,-.38,.37),(.76,.05,.29),
          (.33,.38,.58),(-.42,.44,.36),(-.16,.02,.73),(.22,-.13,.66)],0,.038)
    hull([(-.92,-.20,-.22),(-.74,-.42,-.26),(-.33,-.47,-.11),(-.14,-.05,.40),
          (-.53,-.28,.59),(-.82,-.12,.31),(-.73,.28,.24),(-.53,.11,.51)],0,.028)
    hull([(.15,-.57,-.32),(.59,-.53,-.37),(.92,-.25,-.19),(.80,.21,-.23),
          (.54,-.31,.22),(.40,-.52,.11),(.82,-.18,.16)],0,.024)
    inset = _surface_insetter(mesh,hull)
    _gold_seams(mesh, _emerald_faults)
    # Large patches break into smaller chips at the edge of each fracture.
    for side, cuts in [
        (-1,[(-.50,.16,.23,.52),(-.26,.32,.115,.4),(.03,-.12,.29,-.4),
             (.28,-.26,.125,-.5),(.56,.14,.17,.61),(-.47,-.31,.09,.2)]),
        (1,[(-.42,-.12,.256,.35),(-.14,-.24,.108,.26),(.28,.27,.23,.68),
            (.51,.11,.112,.35),(.34,-.29,.14,.25)])]:
        for x,z,r,t in cuts:
            inset((x,0,z),(0,side,0),r,t,4)
        for x,z,r in [(-.15,.18,.05),(.46,-.17,.056),(-.34,-.31,.041),(.09,.38,.038)]:
            inset((x,0,z),(0,side,0),r,.31,4)
    for side in (-1,1):
        inset((0,.04,-.04),(side,0,0),.193,.94,4)
        inset((0,.27,-.11),(side,0,0),.085,.21,4)
        inset((.13,.02,0),(0,0,side),.22,.16,4)
        inset((-.32,.19,0),(0,0,side),.145,.45,4)
        inset((-.29,0,-.12),(0,side,0),.063,.53,1)
        inset((.32,0,.11),(0,side,0),.065,.12,2)


def _emerald_faults(trace):
    trace(-1,[(-.46,.12,.003),(-.34,.06,.011),(-.23,.08,.009),(-.13,-.05,.004)])
    trace(1,[(.34,.26,.004),(.15,.12,.009),(.09,.13,.008),(-.04,-.02,.003)])
