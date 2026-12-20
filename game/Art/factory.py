# King Rico coin factory: the diorama and the coin, modeled in Blender and exported as FBX for Unity.
# Run: python factory.py  (Blender as a Python module, bpy 5.3). Writes Assets/Models/Factory.fbx and Coin.fbx.
#
# Art bible
#   Style: toy-factory diorama inside a circus booth. Chunky rounded blocks, saturated machines,
#          everything slightly bevelled so edges catch the light.
#   Mood:  warm key from the upper left, cool violet bounce in the shadows; coins and wins glow.
#   Every object carries a vertex color: R = ambient occlusion (baked with Cycles), G = height
#   gradient inside the object (0 at its base, 1 at its top). The Unity shader turns both into light.
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "Assets", "Models")
FONT = os.path.join(HERE, "..", "Assets", "Fonts", "Baloo2-ExtraBold.ttf")
FAST = os.environ.get("KR_FAST") == "1"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

# ---------------------------------------------------------------- helpers
def mat(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name)
    return m

def link(obj, coll=None):
    (coll or scene.collection).objects.link(obj)
    return obj

def mesh_obj(name, bm, material, loc=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    me.materials.append(mat(material))
    return link(ob)

def dense_box(size, cell=.18):
    # A box whose faces are subdivided into roughly square cells, so per-vertex occlusion stays smooth.
    bm = bmesh.new()
    sx, sy, sz = size
    nx, ny, nz = (max(1, round(s / cell)) for s in size)
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    def cuts(axis_len_index):
        return [nx, ny, nz][axis_len_index]
    # subdivide edges along each axis independently
    for axis, n in ((0, nx), (1, ny), (2, nz)):
        if n <= 1: continue
        edges = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co)[axis]) > 1e-6]
        bmesh.ops.subdivide_edges(bm, edges=edges, cuts=n - 1, use_grid_fill=True)
    return bm

def bevel(ob, width, segments=4, angle=40):
    m = ob.modifiers.new("Bevel", "BEVEL")
    m.width = width; m.segments = segments; m.limit_method = "ANGLE"; m.angle_limit = math.radians(angle)
    m.harden_normals = False
    return m

def smooth(ob, angle=40):
    for p in ob.data.polygons: p.use_smooth = True
    ob.data.set_sharp_from_angle(angle=math.radians(angle))

def box(name, center, size, material, r=.06, seg=4, cell=.2):
    ob = mesh_obj(name, dense_box(size, cell), material, center)
    if r > 0: bevel(ob, r, seg)
    smooth(ob)
    return ob

def cylinder(name, loc, radius, depth, material, verts=32, rot=(0, 0, 0), r=.02):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=radius, radius2=radius, depth=depth)
    ob = mesh_obj(name, bm, material, loc)
    ob.rotation_euler = rot
    if r > 0: bevel(ob, r, 3)
    smooth(ob, 50)
    return ob

def lathe(name, profile, loc, material, segs=48, rot=(0, 0, 0)):
    # profile: list of (radius, z) from top to bottom; revolved around Z.
    bm = bmesh.new()
    rings = []
    for (r, z) in profile:
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            j = (i + 1) % segs
            bm.faces.new((a[i], a[j], b[j], b[i]))
    if profile[0][0] > 1e-4: bm.faces.new(list(reversed(rings[0])))
    if profile[-1][0] > 1e-4: bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm, material, loc)
    ob.rotation_euler = rot
    smooth(ob, 50)
    return ob

def text(name, body, loc, size, material, depth=.03, rot=(math.radians(90), 0, 0), align="CENTER"):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body; cu.size = size; cu.extrude = depth; cu.bevel_depth = depth * .25; cu.bevel_resolution = 2
    cu.align_x = align; cu.align_y = "CENTER"
    cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    ob = link(bpy.data.objects.new(name, cu))
    ob.location = loc; ob.rotation_euler = rot
    ob.data.materials.append(mat(material))
    bpy.context.view_layer.objects.active = ob
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True)
    bpy.ops.object.convert(target="MESH")
    return bpy.context.view_layer.objects.active

def empty(name, loc):
    e = link(bpy.data.objects.new(name, None)); e.location = loc
    return e

def join(name, objs):
    for o in bpy.context.selected_objects: o.select_set(False)
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]
    bpy.ops.object.join()
    objs[0].name = name
    return objs[0]

# ---------------------------------------------------------------- layout (Z up, metres)
# The camera looks into the back corner from the front-left: walls at x = WX and y = WY.
WX, WY = 4.8, 3.4
BLOCKS = {
    # name: (xmin, xmax, ymin, ymax, height)
    "A": (0.0, 2.4, 0.5, 2.7, 7.2),
    "B": (-2.4, 0.0, -0.5, 1.9, 5.0),
    "C": (0.25, 2.45, -1.75, 0.5, 3.4),
    "D": (-2.3, 0.25, -2.6, -0.5, 1.7),
    "E": (2.45, 4.3, -1.3, 0.5, 4.6),
}

def room():
    # Floor of bevelled tiles.
    tiles = []
    n = 0
    for i in range(-9, 5):
        for j in range(-9, 4):
            x, y = i + .5, j + .5
            if x > WX or y > WY: continue
            mname = "KR_Floor" if (i + j) % 2 == 0 else "KR_FloorAlt"
            t = box("Tile", (x, y, -.06), (.96, .96, .12), mname, r=.03, seg=2, cell=.32)
            tiles.append(t); n += 1
    grout = box("Grout", (-2.5, -2.5, -.14), (15, 13, .1), "KR_Grout", r=0, cell=.5)
    # Two walls of circus stripes: wide panels in two violets with a raised rib between them.
    walls = []
    for k in range(-12, 10):
        w = .6
        c = k * w + w / 2
        mname = "KR_Wall" if k % 2 == 0 else "KR_WallAlt"
        if c < WX: walls.append(box("WallX", (c, WY + .1, 7), (w - .04, .2, 14), mname, r=.03, seg=2, cell=.35))
        if c < WY: walls.append(box("WallY", (WX + .1, c, 7), (.2, w - .04, 14), mname, r=.03, seg=2, cell=.35))
    walls.append(box("WallBackX", (-2, WY + .22, 7), (14, .1, 14), "KR_WallAlt", r=0, cell=.6))
    walls.append(box("WallBackY", (WX + .22, -2, 7), (.1, 14, 14), "KR_WallAlt", r=0, cell=.6))
    # Gold baseboard along both walls.
    walls.append(box("Base", (-2.2, WY - .02, .18), (14, .1, .36), "KR_Gold", r=.03, seg=3, cell=.3))
    walls.append(box("Base", (WX - .02, -2.2, .18), (.1, 14, .36), "KR_Gold", r=.03, seg=3, cell=.3))
    return tiles + [grout] + walls

def block(key):
    x0, x1, y0, y1, h = BLOCKS[key]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    sx, sy = x1 - x0, y1 - y0
    parts = []
    parts.append(box(f"Block{key}", (cx, cy, (h - .2) / 2 + .2), (sx - .04, sy - .04, h - .2), "KR_Block", r=.1, seg=5))
    parts.append(box(f"Plinth{key}", (cx, cy, .11), (sx + .04, sy + .04, .22), "KR_Plinth", r=.05, seg=3))
    parts.append(box(f"Cap{key}", (cx, cy, h - .04), (sx + .08, sy + .08, .16), "KR_BlockTop", r=.07, seg=4))
    parts.append(box(f"Trim{key}", (cx, cy, h - .2), (sx + .02, sy + .02, .07), "KR_Gold", r=.02, seg=2))
    return parts, (cx, cy, h, sx, sy)

def chevron_tray(name, cx, cy, top, sx, sy, open_side):
    parts = []
    parts.append(box(name + "Base", (cx, cy, top + .05), (sx - .25, sy - .25, .1), "KR_Blue", r=.03, seg=2))
    # Raised chevrons: V shapes whose tips point toward the open side.
    f = {"-x": Vector((-1, 0, 0)), "-y": Vector((0, -1, 0))}[open_side]
    l = Vector((-f.y, f.x, 0))
    along = sx if open_side == "-x" else sy
    across = sy if open_side == "-x" else sx
    rows = 4; half = (across - .55) / 2; back = .32
    for k in range(rows):
        t = (k + .5) / rows
        tip = Vector((cx, cy, top + .13)) + f * ((along - .7) * (t - .5) + back / 2)
        for s_ in (-1, 1):
            end = tip - f * back + l * s_ * half
            mid = (tip + end) / 2; d = tip - end
            b = box(name + "Chev", tuple(mid), (d.length + .08, .1, .06), "KR_BlueLight", r=.025, seg=2, cell=.1)
            b.rotation_euler = (0, 0, math.atan2(d.y, d.x)); parts.append(b)
    # Rim on three sides, open toward the next machine.
    h = .3; th = .12
    sides = {
        "+x": ((cx + sx / 2 - .16, cy, top + h / 2), (th, sy - .2, h)),
        "-x": ((cx - sx / 2 + .16, cy, top + h / 2), (th, sy - .2, h)),
        "+y": ((cx, cy + sy / 2 - .16, top + h / 2), (sx - .2, th, h)),
        "-y": ((cx, cy - sy / 2 + .16, top + h / 2), (sx - .2, th, h)),
    }
    for k, (loc, size) in sides.items():
        if k == open_side: continue
        parts.append(box(name + "Rim", loc, size, "KR_BlueDark", r=.05, seg=3, cell=.12))
    return parts

def conveyor(name, cx, cy, top, sx, sy):
    # Belt runs along -y (toward the camera).
    parts = []
    w = sx - .5; L = sy - .1
    parts.append(box(name + "Frame", (cx, cy, top + .12), (w + .24, L, .24), "KR_Dark", r=.05, seg=3))
    parts.append(box(name + "Belt", (cx, cy, top + .27), (w, L - .1, .06), "KR_Green", r=.025, seg=2, cell=.12))
    n = int(L / .26)
    for k in range(n):
        y = cy - L / 2 + .2 + k * (L - .4) / (n - 1)
        parts.append(box(name + "Cleat", (cx, y, top + .32), (w - .04, .07, .05), "KR_GreenLight", r=.02, seg=2, cell=.12))
    for s in (-1, 1):
        parts.append(box(name + "Rail", (cx + s * (w / 2 + .14), cy, top + .4), (.08, L, .22), "KR_Gold", r=.035, seg=3, cell=.15))
        for k in range(4):
            y = cy - L / 2 + .3 + k * (L - .6) / 3
            parts.append(cylinder(name + "Bolt", (cx + s * (w / 2 + .19), y, top + .42), .035, .03, "KR_Metal", 16, (0, math.radians(90), 0), r=.008))
    for s in (-1, 1):
        parts.append(cylinder(name + "Roller", (cx, cy + s * (L / 2 - .02), top + .2), .14, w + .3, "KR_Metal", 32, (0, math.radians(90), 0), r=.02))
    return parts

def pegboard(name, cx, cy, top, sx, sy):
    parts = [box(name + "Plate", (cx, cy, top + .06), (sx - .3, sy - .3, .12), "KR_Red", r=.04, seg=3)]
    rows, cols = 4, 5
    for i in range(rows):
        for j in range(cols):
            off = .5 if i % 2 else 0
            if j + off > cols - .6: continue
            x = cx - (sx - .7) / 2 + (j + off) * (sx - .7) / (cols - 1)
            y = cy - (sy - .7) / 2 + i * (sy - .7) / (rows - 1)
            parts.append(lathe(name + "Peg", [(0, .42), (.06, .41), (.075, .37), (.06, .33), (.035, .3), (.035, .14), (.07, .12), (.07, .1)],
                               (x, y, top), "KR_White" if (i + j) % 2 else "KR_Gold", 20))
    for s in (-1, 1):
        parts.append(box(name + "Side", (cx + s * (sx / 2 - .16), cy, top + .18), (.12, sy - .2, .3), "KR_RedDark", r=.05, seg=3))
    parts.append(box(name + "Back", (cx, cy + sy / 2 - .16, top + .18), (sx - .2, .12, .3), "KR_RedDark", r=.05, seg=3))
    return parts

def cannon(mouth, tilt_deg):
    # The coin dispenser is a circus cannon hung from the back wall, mouth down over the first tray.
    parts = []
    prof = [(0, .0), (.3, .0), (.36, -.04), (.36, -.14), (.29, -.18), (.27, -.5), (.31, -.54), (.31, -.62), (.26, -.66),
            (.25, -1.0), (.3, -1.04), (.3, -1.12), (.24, -1.16), (.2, -1.24), (0, -1.26)]
    barrel = lathe("Cannon", prof, mouth, "KR_Red", 48)
    inner = lathe("CannonMouth", [(0, .005), (.24, .005), (.24, -.03), (0, -.03)], mouth, "KR_Dark", 32)
    rings = [lathe("CannonRing", [(0, z + .045), (.335, z + .045), (.35, z), (.335, z - .045), (0, z - .045)], mouth, "KR_Gold", 48)
             for z in (-.1, -.58, -1.08)]
    rot = Matrix.Rotation(math.radians(180 - tilt_deg), 4, "X")
    for o in [barrel, inner] + rings: o.rotation_euler = rot.to_euler()
    parts += [barrel, inner] + rings
    base = Vector(mouth) + rot.to_3x3() @ Vector((0, 0, -1.26))
    # Hub on the base and an arm back to the wall.
    parts.append(cylinder("Hub", tuple(base), .2, .62, "KR_Gold", 32, (0, math.radians(90), 0), r=.04))
    arm_len = WY - base.y
    parts.append(box("Arm", (base.x, base.y + arm_len / 2, base.z), (.26, arm_len, .26), "KR_Gold", r=.08, seg=4, cell=.15))
    parts.append(box("WallPlate", (base.x, WY - .02, base.z), (.8, .08, .8), "KR_Gold", r=.06, seg=3, cell=.15))
    return parts

def cart(cx, cy):
    parts = []
    w, d, h = 1.5, 1.15, .85
    z = .32
    # Tapered bucket: wider at the top.
    bm = bmesh.new()
    bot = [(-w / 2 + .08, -d / 2 + .06), (w / 2 - .08, -d / 2 + .06), (w / 2 - .08, d / 2 - .06), (-w / 2 + .08, d / 2 - .06)]
    top = [(-w / 2, -d / 2), (w / 2, -d / 2), (w / 2, d / 2), (-w / 2, d / 2)]
    ib = [(-w / 2 + .2, -d / 2 + .18), (w / 2 - .2, -d / 2 + .18), (w / 2 - .2, d / 2 - .18), (-w / 2 + .2, d / 2 - .18)]
    it = [(-w / 2 + .1, -d / 2 + .1), (w / 2 - .1, -d / 2 + .1), (w / 2 - .1, d / 2 - .1), (-w / 2 + .1, d / 2 - .1)]
    vb = [bm.verts.new((x, y, 0)) for x, y in bot]
    vt = [bm.verts.new((x, y, h)) for x, y in top]
    vit = [bm.verts.new((x, y, h)) for x, y in it]
    vib = [bm.verts.new((x, y, .12)) for x, y in ib]
    bm.faces.new(list(reversed(vb)))
    for i in range(4):
        j = (i + 1) % 4
        bm.faces.new((vb[i], vb[j], vt[j], vt[i]))
        bm.faces.new((vt[i], vt[j], vit[j], vit[i]))
        bm.faces.new((vit[i], vit[j], vib[j], vib[i]))
    bm.faces.new(vib)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    body = mesh_obj("Cart", bm, "KR_Cart", (cx, cy, z))
    bevel(body, .05, 4, 30); smooth(body)
    parts.append(body)
    parts.append(box("CartRimF", (cx, cy - d / 2 + .05, z + h + .02), (w + .06, .12, .08), "KR_Gold", r=.03, seg=3, cell=.12))
    parts.append(box("CartRimB", (cx, cy + d / 2 - .05, z + h + .02), (w + .06, .12, .08), "KR_Gold", r=.03, seg=3, cell=.12))
    parts.append(box("CartRimL", (cx - w / 2 + .05, cy, z + h + .02), (.12, d + .06, .08), "KR_Gold", r=.03, seg=3, cell=.12))
    parts.append(box("CartRimR", (cx + w / 2 - .05, cy, z + h + .02), (.12, d + .06, .08), "KR_Gold", r=.03, seg=3, cell=.12))
    parts.append(box("CartGlow", (cx, cy, z + .14), (w - .5, d - .45, .02), "KR_Glow", r=0, cell=.1))
    parts.append(box("CartPlate", (cx, cy - d / 2 + .01, z + h * .5), (.9, .05, .36), "KR_CartDark", r=.05, seg=3, cell=.08))
    parts.append(text("CartLabel", "GOLD", (cx, cy - d / 2 - .035, z + h * .5 - .02), .34, "KR_Gold", .025))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(lathe("Wheel", [(0, .06), (.15, .06), (.19, .03), (.19, -.03), (.15, -.06), (0, -.06)],
                               (cx + sx * .48, cy + sy * (d / 2 - .05), .19), "KR_Dark", 32, (math.radians(90), 0, 0)))
            parts.append(lathe("Hubcap", [(0, .075), (.07, .07), (.08, .055), (0, .055)], (cx + sx * .48, cy + sy * (d / 2 - .05), .19),
                               "KR_Gold", 24, (math.radians(-90 if sy < 0 else 90), 0, 0)))
    return parts

def rails(y):
    parts = []
    for s in (-1, 1):
        parts.append(box("Rail", (-2.6, y + s * .48, .06), (14, .09, .12), "KR_Gold", r=.03, seg=3, cell=.3))
    for k in range(-16, 10):
        parts.append(box("Sleeper", (k * .55, y, .03), (.26, 1.35, .07), "KR_Dark", r=.025, seg=2, cell=.15))
    return parts

def pill_sign(name, loc):
    return empty(name, loc)

# ---------------------------------------------------------------- build
static = []
static += room()
tops = {}
for k in BLOCKS:
    p, t = block(k); static += p; tops[k] = t

cxA, cyA, hA, sxA, syA = tops["A"]
static += chevron_tray("TrayA", cxA, cyA, hA + .04, sxA, syA, "-x")
cxB, cyB, hB, sxB, syB = tops["B"]
static += conveyor("BeltB", cxB, cyB, hB + .04, sxB, syB)
cxC, cyC, hC, sxC, syC = tops["C"]
static += chevron_tray("TrayC", cxC, cyC, hC + .04, sxC, syC, "-y")
cxD, cyD, hD, sxD, syD = tops["D"]
static += pegboard("PegsD", cxD, cyD, hD + .04, sxD, syD)
cxE, cyE, hE, sxE, syE = tops["E"]
static.append(box("SlotE", (cxE, cyE, hE + .05), (sxE - .45, syE - .45, .03), "KR_Slot", r=.012, seg=2))
static.append(text("PlusE", "+", (cxE, cyE, hE + .08), 1.1, "KR_SlotMark", .02, (0, 0, math.radians(45))))
static += cannon((cxA + .1, cyA - .1, hA + 1.7), 30)
static += rails(-3.6)
static += cart(-.9, -3.6)

# Markers read by Unity: coin drop zones, label anchors and the camera.
empty("Drop_A", (cxA + .1, cyA, hA + .6))
empty("Drop_B", (cxB, cyB, hB + .7))
empty("Drop_C", (cxC, cyC, hC + .6))
empty("Drop_D", (cxD, cyD, hD + .9))
empty("Drop_Cart", (-.9, -3.6, 1.6))
empty("Label_A", (cxA + sxA / 2 + .3, cyA - syA / 2, hA + .5))
empty("Label_B", (cxB - sxB / 2 - .1, cyB - syB / 2, hB + .5))
empty("Label_C", (cxC + sxC / 2 + .2, cyC - syC / 2, hC + .5))
empty("Label_D", (cxD - sxD / 2 - .1, cyD - syD / 2, hD + .5))
empty("Label_E", (cxE - .3, cyE + .2, hE + 1.0))
empty("Muzzle", (cxA + .1, cyA - .1, hA + 1.7))
# The coin route, in order. Unity flies each coin through these points (no free physics): a drop
# between two points when the next is clearly lower, a slide or a belt ride otherwise.
ROUTE = [
    (cxA + .1, cyA - .1, hA + 1.7),     # 0 cannon mouth
    (1.45, 1.55, hA + .26),             # 1 lands on tray A
    (.3, 1.25, hA + .26),               # 2 slides down the chevrons
    (.05, 1.15, hA + .22),              # 3 tray A edge (A pays here)
    (-1.1, 1.6, hB + .38),              # 4 drops on the belt
    (-1.1, -.35, hB + .38),             # 5 belt front end (B pays here)
    (-1.025, -1.08, hD + .2),           # 6 drops between the third and second rows of pins
    (-.794, -1.317, hD + .2),           # 7 through the gaps, row by row (the pins sit on a .4625 grid)
    (-1.025, -1.783, hD + .2),          # 8
    (-.794, -2.25, hD + .2),            # 9
    (-.794, -2.5, hD + .18),            # 10 pin board edge (D pays here)
    (-.9, -3.55, .78),                  # 11 lands in the cart
]
for i, p in enumerate(ROUTE): empty(f"Path_{i:02d}", p)
empty("AxisX", (1, 0, 0))
empty("CamTarget", (.2, -.3, 4.4))
empty("CamFrom", (.2 - 1, -.3 - 1.05, 4.4 + 1.15))
empty("KeyFrom", (-1, -.25, 1.0))
empty("KeyOrigin", (0, 0, 0))

# ---------------------------------------------------------------- bake occlusion into vertex colors
def apply_mods(ob):
    for o in bpy.context.selected_objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob
    for m in list(ob.modifiers):
        bpy.ops.object.modifier_apply(modifier=m.name)

meshes = [o for o in scene.objects if o.type == "MESH"]
for o in meshes: apply_mods(o)

scene.render.engine = "CYCLES"
scene.cycles.device = "CPU"
scene.cycles.samples = 16 if FAST else 96
scene.render.bake.target = "VERTEX_COLORS"
world = bpy.data.worlds.new("World"); scene.world = world
world.light_settings.distance = .9

# Mesh objects need a Cycles node tree for baking; a plain diffuse is enough.
for m in bpy.data.materials:
    m.use_nodes = True

print("BAKE objects", len(meshes), "verts", sum(len(o.data.vertices) for o in meshes))
for i, o in enumerate(meshes):
    ca = o.data.color_attributes.new("AO", "BYTE_COLOR", "CORNER")
    o.data.color_attributes.active_color = ca
    for x in bpy.context.selected_objects: x.select_set(False)
    o.select_set(True); bpy.context.view_layer.objects.active = o
    bpy.ops.object.bake(type="AO")
    # Pack the height gradient into G: 0 at the bottom of the object, 1 at its top (world space).
    zs = [(o.matrix_world @ v.co).z for v in o.data.vertices]
    z0, z1 = min(zs), max(zs); span = max(z1 - z0, 1e-4)
    data = ca.data
    for li, loop in enumerate(o.data.loops):
        c = data[li].color
        g = (zs[loop.vertex_index] - z0) / span
        data[li].color = (c[0], g, 0, 1)
    if i % 50 == 0: print("baked", i)

# ---------------------------------------------------------------- export
os.makedirs(OUT, exist_ok=True)
def export(path, objs):
    for x in bpy.context.selected_objects: x.select_set(False)
    for o in objs: o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, apply_unit_scale=True, apply_scale_options="FBX_SCALE_ALL",
                             bake_space_transform=True, axis_forward="-Z", axis_up="Y", mesh_smooth_type="OFF",
                             use_mesh_modifiers=True, colors_type="LINEAR", add_leaf_bones=False, bake_anim=False)
export(os.path.join(OUT, "Factory.fbx"), [o for o in scene.objects if o.type in ("MESH", "EMPTY")])
print("FACTORY done")

# ---------------------------------------------------------------- the coin (dynamic, no bake)
for o in list(scene.objects): bpy.data.objects.remove(o, do_unlink=True)
R, T = .22, .075
prof = [(0, T / 2 - .012), (R * .62, T / 2 - .012), (R * .68, T / 2 - .004), (R * .8, T / 2 + .004), (R * .9, T / 2 + .006),
        (R * .97, T / 2 + .002), (R, T / 2 - .012), (R, -T / 2 + .012), (R * .97, -T / 2 - .002), (R * .9, -T / 2 - .006),
        (R * .8, -T / 2 - .004), (R * .68, -T / 2 + .004), (R * .62, -T / 2 + .012), (0, -T / 2 + .012)]
body = lathe("Coin", prof, (0, 0, 0), "KR_Coin", 48)
def star(name, z, up):
    bm = bmesh.new()
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5
        r = R * (.5 if i % 2 == 0 else .21)
        pts.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
    f = bm.faces.new(pts if up else list(reversed(pts)))
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    vs = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, .014 if up else -.014), verts=vs)
    c = sum((v.co for v in vs), Vector()) / len(vs)
    for v in vs: v.co = c + (v.co - c) * .86 + Vector((0, 0, 0))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = mesh_obj(name, bm, "KR_CoinStar")
    bevel(ob, .004, 2, 30); smooth(ob, 35)
    return ob
s1 = star("StarTop", T / 2 - .013, True)
s2 = star("StarBottom", -T / 2 + .013, False)
coin = join("Coin", [body, s1, s2])
apply_mods(coin)
export(os.path.join(OUT, "Coin.fbx"), [coin])
print("COIN done")
