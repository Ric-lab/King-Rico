# King Rico factory goods: what travels the line before it becomes a coin.
#   RawOre    rough blue-grey iron ore (what the excavator drops)
#   CleanOre  smaller and lighter, after the crusher (1 raw -> 1 clean)
#   Bar       a steel bar with the crown stamped on top (2 clean -> 1 bar, in the lava)
#   Piece0-3  the four painted toy pieces for the Park (4 bars -> 1 piece)
# Run: python goods.py   (Blender as a Python module). Writes Assets/Models/<Name>.fbx for each item.
# KR_PREVIEW=1 renders the three side by side with Cycles to KR_PREVIEW_OUT (default /tmp/goods.png) and exits.
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix, noise

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Assets", "Models")
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

def mat(name):
    return bpy.data.materials.get(name) or bpy.data.materials.new(name)

def obj(name, bm, materials):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in materials: me.materials.append(mat(m))
    ob = bpy.data.objects.new(name, me); scene.collection.objects.link(ob)
    return ob

def smooth(ob, angle=40):
    for p in ob.data.polygons: p.use_smooth = True
    mod = ob.modifiers.new("ws", "WEIGHTED_NORMAL"); mod.keep_sharp = True
    ob.data.set_sharp_from_angle(angle=math.radians(angle))

def apply_mods(ob):
    bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)

def lump(radius, seed, squash=(1, 1, 1), rough=.28, subdiv=3, scale=1.6):
    # A noisy blob: an icosphere pushed in and out by low-frequency noise, so it reads chunky, not spiky.
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=radius)
    off = Vector((seed * 3.1, seed * 1.7, seed * 2.3))
    for v in bm.verts:
        n = v.co.normalized()
        d = noise.noise(n * scale + off) * rough + noise.noise(n * scale * 2.3 + off) * rough * .35
        v.co = Vector((n.x * squash[0], n.y * squash[1], n.z * squash[2])) * radius * (1 + d)
    return bm

# ---------------------------------------------------------------- raw and clean ore
def raw():
    # Raw iron ore: a rough blue-grey stone with darker crusts of earth.
    bm = lump(.19, 1, squash=(1.1, .95, .82), rough=.34, subdiv=2, scale=1.5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    for f in bm.faces:
        c = f.calc_center_median().normalized()
        f.material_index = 1 if noise.noise(c * 3.2 + Vector((9, 2, 5))) > .18 else 0
    ob = obj("RawOre", bm, ["KR_OreRaw", "KR_OreDirt"])
    smooth(ob, 28)
    return ob

def clean():
    # Clean ore after the crusher: smaller, smoother and lighter, with soft facets that catch the light.
    bm = lump(.15, 3, squash=(1.05, 1, .85), rough=.16, subdiv=2, scale=1.1)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = obj("CleanOre", bm, ["KR_OreClean"])
    smooth(ob, 22)
    return ob

# ---------------------------------------------------------------- bar
def bar():
    # A steel bar: wide base, narrower top, bevelled, with the King's crown stamped on top.
    L0, W0, L1, W1, H = .44, .22, .36, .15, .12
    bm = bmesh.new()
    b = [bm.verts.new((x * L0 / 2, y * W0 / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    t = [bm.verts.new((x * L1 / 2, y * W1 / 2, H)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(list(reversed(b))); bm.faces.new(t)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((b[i], b[j], t[j], t[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = obj("Bar", bm, ["KR_Bar", "KR_BarStamp"])
    bv = ob.modifiers.new("bv", "BEVEL"); bv.width = .018; bv.segments = 3; bv.limit_method = "ANGLE"
    apply_mods(ob)
    crown = [(-.52, -.32), (.52, -.32), (.6, .3), (.3, .02), (0, .42), (-.3, .02), (-.6, .3)]
    bm = bmesh.new(); s = .085
    f = bm.faces.new([bm.verts.new((x * s * 1.2, y * s, H + .002)) for x, y in crown])
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(0, 0, .01), verts=[g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    st = obj("BarStamp", bm, ["KR_BarStamp"])
    smooth(ob, 35); smooth(st, 35)
    return join(ob, [st])

# ---------------------------------------------------------------- pieces
# The four toy pieces, built from rounded cells on a 3x2 grid (same cells as the Web line):
# red square, yellow line, blue corner, green T. Each cell carries a round dimple on top.
CELLS = [[0, 1, 3, 4], [0, 1, 2], [0, 3, 4], [0, 1, 2, 4]]
PIECE_MATS = ["KR_PieceRed", "KR_PieceYellow", "KR_PieceBlue", "KR_PieceGreen"]
def piece(k):
    C, H = .16, .13
    cells = CELLS[k]
    xs = [n % 3 for n in cells]; ys = [n // 3 for n in cells]
    cx = (min(xs) + max(xs)) / 2; cy = (min(ys) + max(ys)) / 2
    parts = []
    for n in cells:
        x, y = (n % 3 - cx) * C, -(n // 3 - cy) * C
        bm = bmesh.new()
        bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = Vector((x + v.co.x * C * 1.02, y + v.co.y * C * 1.02, v.co.z * H + H / 2))
        o = obj(f"Cell{n}", bm, [PIECE_MATS[k]])
        bv = o.modifiers.new("bv", "BEVEL"); bv.width = .028; bv.segments = 3
        apply_mods(o); smooth(o, 40); parts.append(o)
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=C * .27, radius2=C * .24, depth=.022)
        for v in bm.verts: v.co += Vector((x, y, H + .009))
        d = obj(f"Dimple{n}", bm, ["KR_PieceDot"]); smooth(d, 50); parts.append(d)
    ob = join(parts[0], parts[1:]); ob.name = f"Piece{k}"
    # Fuse coincident cells so the piece reads as one toy, not separate cubes.
    bm = bmesh.new(); bm.from_mesh(ob.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.002); bm.to_mesh(ob.data); bm.free()
    return ob

def join(base, others):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in [base] + others: o.select_set(True)
    bpy.context.view_layer.objects.active = base
    bpy.ops.object.join()
    return base

def export(path, ob):
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                             bake_space_transform=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="OFF",
                             use_mesh_modifiers=True, add_leaf_bones=False, bake_anim=False)

items = [raw(), clean(), bar()] + [piece(k) for k in range(4)]

if os.environ.get("KR_PREVIEW"):
    look = {"KR_OreRaw": (.33, .40, .50, .75, 0), "KR_OreDirt": (.24, .17, .13, .9, 0), "KR_OreClean": (.55, .70, .88, .35, .3),
            "KR_Bar": (.72, .78, .86, .25, 1), "KR_BarStamp": (1, .78, .25, .2, 1),
            "KR_PieceRed": (1, .07, .2, .35, 0), "KR_PieceYellow": (1, .78, 0, .35, 0), "KR_PieceBlue": (.07, .48, 1, .35, 0),
            "KR_PieceGreen": (.07, .86, .28, .35, 0), "KR_PieceDot": (1, 1, 1, .4, 0)}
    for name, (r, g, b, rough, metal) in look.items():
        m = mat(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (r, g, b, 1); p.inputs["Roughness"].default_value = rough
        p.inputs["Metallic"].default_value = metal
    for i, o in enumerate(items): o.location = ((i - 3) * .6, 0, 0)
    bpy.ops.mesh.primitive_plane_add(size=6, location=(0, 0, -.2))
    cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); scene.collection.objects.link(cam)
    cam.location = (0, -3.6, 1.9); cam.rotation_euler = (math.radians(62), 0, 0); scene.camera = cam
    cam.data.lens = 40
    sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); scene.collection.objects.link(sun)
    sun.rotation_euler = (math.radians(40), math.radians(-25), math.radians(20)); sun.data.energy = 3.5
    w = bpy.data.worlds.new("w"); scene.world = w; w.use_nodes = True
    w.node_tree.nodes["Background"].inputs["Color"].default_value = (.75, .85, 1, 1)
    w.node_tree.nodes["Background"].inputs["Strength"].default_value = .8
    scene.render.engine = "CYCLES"; scene.cycles.samples = 48; scene.cycles.device = "CPU"
    scene.render.resolution_x, scene.render.resolution_y = 1400, 420
    scene.render.filepath = os.environ.get("KR_PREVIEW_OUT", "/tmp/goods.png")
    bpy.ops.render.render(write_still=True)
    print("GOODS preview", scene.render.filepath)
else:
    for o in items: export(os.path.join(OUT, o.name + ".fbx"), o)
    print("GOODS done")
