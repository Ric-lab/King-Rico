# King Rico factory goods: what travels the line before it becomes a coin.
#   RawOre    silver-bearing basalt (what the excavator drops)
#   CleanOre  smaller and lighter, after the crusher (1 raw -> 1 clean)
#   Bar       a silver bar with King Rico engraved on top (2 clean -> 1 bar, in the lava)
#   Piece0-3  the four painted toy pieces for the Park (4 bars -> 1 piece)
# Run: python goods.py   (Blender as a Python module). Writes Assets/Models/<Name>.fbx for each item.
# KR_PREVIEW=1 renders the three side by side with Cycles to KR_PREVIEW_OUT (default /tmp/goods.png) and exits.
import bpy, bmesh, math, os, runpy
from mathutils import Vector, Matrix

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

ore = runpy.run_path(os.path.join(HERE, "silver_ore.py"))

# ---------------------------------------------------------------- bar
def bar():
    # A silver bar: wide base, narrower top, bevelled, with King Rico engraved on top.
    L0, W0, L1, W1, H = .44, .22, .36, .15, .12
    bm = bmesh.new()
    b = [bm.verts.new((x * L0 / 2, y * W0 / 2, 0)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    t = [bm.verts.new((x * L1 / 2, y * W1 / 2, H)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    bm.faces.new(list(reversed(b))); bm.faces.new(t)
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((b[i], b[j], t[j], t[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # Keep the base pivot on the conveyor.
    ob = obj("Bar", bm, ["KR_SilverOre", "KR_BarStamp"])
    bevel = ob.modifiers.new("Cast edges", "BEVEL")
    bevel.width = .016
    bevel.segments = 4
    apply_mods(ob)
    ore["set_material"](mat("KR_SilverOre"), *ore["SILVER"][1:])
    ore["set_material"](mat("KR_BarStamp"), "445579", .85, .26)
    return engrave(ob, king_face(), "KR_BarStamp", .001, .0025, 0)


def king_face():
    # Front-facing reduction of assets/king-rico/fw6/master.webp.
    # Broad ears, tusks in negative space and the characteristic upturned trunk.
    ear = [(24,28),(34,37),(45,41),(57,40),(67,34),(75,24),(83,10),
           (94,0),(92,-6),(84,-10),(87,-14),(84,-20),(77,-23),
           (77,-27),(70,-32),(61,-34),(52,-32),(43,-26),(38,-22),
           (44,-18),(53,-23),(62,-24),(67,-21),(57,-20),(47,-13),
           (41,-4),(36,10),(30,21)]
    cheek = [(28,23),(35,12),(36,1),(43,-5),(46,-12),(43,-18),(38,-20),
             (32,-19),(27,-15),(24,-9),(26,-8),(31,-12),(36,-12),
             (37,-9),(30,-4),(29,8),(25,17)]
    brow = [(7,14),(11,19),(18,20),(21,16),(22,12),(17,14),(10,12)]
    eye = [(10,2),(12,7),(16,9),(20,8),(22,4),(21,-1),(18,-4),(13,-4)]
    ear = [(x+8,y) for x,y in ear]
    for shape in [ear,cheek,brow,eye]:
        for side in (-1,1):
            yield [(x*side,y) for x,y in shape]
    yield [(-20,25),(-27,48),(-12,39),(0,56),(12,39),(27,48),(20,25),(0,28)]
    yield [(-8,-10),(-5,-5),(1,-4),(7,-7),(10,-15),(11,-31),(14,-39),
           (20,-42),(26,-41),(30,-36),(29,-32),(25,-31),(22,-35),(17,-34),
           (17,-29),(22,-24),(29,-23),(36,-27),(39,-35),(36,-43),(30,-49),
           (21,-52),(12,-51),(4,-47),(-1,-40),(-3,-29),(-4,-18)]
    yield [(-30,-20),(-23,-23),(-15,-24),(-8,-22),(-7,-32),(-14,-34),(-21,-31)]


def cut_emerald():
    ob = ore["build_cut_emerald"]()
    crown = [
        [(-54,-22),(54,-22),(72,36),(32,9),(0,51),(-32,9),(-72,36)],
        [(-52,-44),(52,-44),(54,-30),(-54,-30)]
    ]
    return engrave(ob, crown, "KR_GemDepth", .00072, .005, .001)


def engrave(ob, outlines, material, scale, depth, lip):
    top = max(v.co.z for v in ob.data.vertices)
    bm = bmesh.new()
    for outline in outlines:
        if sum(x*v-y*u for (x,y),(u,v) in zip(outline,outline[1:]+outline[:1])) < 0:
            outline = outline[::-1]
        f = bm.faces.new([bm.verts.new((x*scale,y*scale,top-depth)) for x,y in outline])
        ext = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0,0,.02), verts=[v for v in ext["geom"] if isinstance(v,bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    cutter = obj("Die", bm, [material])
    cut = ob.modifiers.new("Recess", "BOOLEAN")
    cut.object = cutter
    cut.operation = "DIFFERENCE"
    cut.solver = "EXACT"
    cut.material_mode = "TRANSFER"
    apply_mods(ob)
    bpy.data.objects.remove(cutter, do_unlink=True)
    if not ob.data.polygons:
        raise ValueError(f"Empty engraving on {ob.name}")
    if not lip:
        return ob
    bevel = ob.modifiers.new("Stamp lip", "BEVEL")
    bevel.width = lip
    bevel.segments = 1
    bevel.angle_limit = math.radians(42)
    apply_mods(ob)
    return ob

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

# KR_ORE_ONLY=1 KR_ORE_VARIANT=2 blender -b -P game/Art/goods.py
# KR_CLEAN_ONLY=1 blender -b -P game/Art/goods.py
# KR_EMERALD_ONLY=1 blender -b -P game/Art/goods.py
# KR_FINISHED_ONLY=1 blender -b -P game/Art/goods.py
if os.getenv("KR_FINISHED_ONLY"):
    items = [bar(), cut_emerald()]
elif os.getenv("KR_EMERALD_ONLY"):
    items = [ore["build_emerald"]()]
elif os.getenv("KR_CLEAN_ONLY"):
    items = [ore["build_clean"](i) for i in range(1, 4)]
else:
    items = [ore["build"](int(os.getenv("KR_ORE_VARIANT", "1")))]
    if not os.getenv("KR_ORE_ONLY"):
        items.extend(ore["build_clean"](i) for i in range(1, 4))
        items += [ore["build_emerald"](), bar(), cut_emerald()] + [piece(k) for k in range(4)]

if os.environ.get("KR_PREVIEW"):
    look = {"KR_OreRaw": (.33, .40, .50, .75, 0), "KR_OreDirt": (.24, .17, .13, .9, 0), "KR_OreClean": (.55, .70, .88, .35, .3),
            "KR_Bar": (.72, .78, .86, .25, 1), "KR_BarStamp": (.09, .13, .25, .26, .85),
            "KR_PieceRed": (1, .07, .2, .35, 0), "KR_PieceYellow": (1, .78, 0, .35, 0), "KR_PieceBlue": (.07, .48, 1, .35, 0),
            "KR_PieceGreen": (.07, .86, .28, .35, 0), "KR_PieceDot": (1, 1, 1, .4, 0)}
    for name, (r, g, b, rough, metal) in look.items():
        m = mat(name); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]
        p.inputs["Base Color"].default_value = (r, g, b, 1); p.inputs["Roughness"].default_value = rough
        p.inputs["Metallic"].default_value = metal
    for i, o in enumerate(items): o.location = ((i - len(items)//2) * .6, 0, 0)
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
