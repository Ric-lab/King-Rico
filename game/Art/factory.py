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

def lathe(name, profile, loc, material, segs=48, rot=(0, 0, 0), closed=False):
    # profile: list of (radius, z) from top to bottom; revolved around Z. A zero radius becomes one pole
    # vertex, so the mesh stays manifold and its normals point out.
    bm = bmesh.new()
    rings = []
    for (r, z) in profile:
        if r < 1e-4:
            rings.append([bm.verts.new((0, 0, z))] * segs)
            continue
        ring = []
        for i in range(segs):
            a = 2 * math.pi * i / segs
            ring.append(bm.verts.new((math.cos(a) * r, math.sin(a) * r, z)))
        rings.append(ring)
    pairs = list(zip(rings, rings[1:])) + ([(rings[-1], rings[0])] if closed else [])
    for a, b in pairs:
        for i in range(segs):
            j = (i + 1) % segs
            quad = [a[i], a[j], b[j], b[i]]
            vs = []
            for v in quad:
                if v not in vs: vs.append(v)
            if len(vs) >= 3: bm.faces.new(vs)
    if not closed and profile[0][0] > 1e-4: bm.faces.new(list(reversed(rings[0])))
    if not closed and profile[-1][0] > 1e-4: bm.faces.new(rings[-1])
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

# ---------------------------------------------------------------- module kit (Z up, metres)
# Every machine is a module: a cream block with a gold trim and a machine on top, built in a local frame
# where the coin flows along +Y. Each module carries its own route points (In, waypoints, Out); a stage
# chains modules into a staircase that comes down toward the camera, and its route is the cannon mouth,
# then each module's points in order, then the treasure chest.
#
# Route markers are named S<k>_P<ii>_<mode>_<pay>:
#   mode, how the coin travels from this point to the next one:
#     f fall (ballistic), b bounce (ballistic, thrown up by a drum), s slide, k slide through pins (tick on
#     arrival), r ride a belt, p pushed by a pusher, e end (the chest)
#   pay, what is paid when a coin touches this point: x nothing, M<j> machine j, C the chest, M<j>C both.
# Money is paid on contact: a machine pays when the coin it threw lands on the next module.

STAGE_DX = 60.0      # stages are modelled side by side so their occlusion bakes stay apart

def rz(t): return Matrix.Rotation(t, 4, "Z")

class Frame:
    # A module's local frame: origin at the block base centre, +Y along the coin flow.
    def __init__(s, origin, d):
        s.o = Vector(origin); s.th = math.atan2(-d[0], d[1]); s.R = rz(s.th); s.parts = []; s.pre = Matrix()
    def p(s, x, y, z):
        return s.o + (s.R @ (s.pre @ Vector((x, y, z))))
    def add(s, ob):
        ob.matrix_world = Matrix.Translation(s.o) @ s.R @ s.pre @ ob.matrix_basis
        s.parts.append(ob); return ob
    def addall(s, obs):
        for o in obs: s.add(o)

def parent_all(root, objs):
    # FBX export with baked axes breaks nested transforms, so the file stays flat: a part's group is the
    # prefix of its name ("S1_M2_belt__BeltCleat"), and Unity rebuilds the hierarchy (FactoryBuild).
    for o in objs:
        o.name = root.name + "__" + o.name

def block(f, sx, sy, h, inset=0):
    f.add(box("Block", (0, 0, (h - .2) / 2 + .2), (sx - .04, sy - .04, h - .2), "KR_Block", r=.1, seg=5))
    f.add(box("Plinth", (0, 0, .11), (sx + .06, sy + .06, .22), "KR_Plinth", r=.05, seg=3))
    f.add(box("Cap", (0, 0, h - .04), (sx + .08, sy + .08, .16), "KR_BlockTop", r=.07, seg=4))
    f.add(box("Trim", (0, 0, h - .2), (sx + .02, sy + .02, .07), "KR_Gold", r=.02, seg=2))
    # Gold studs on the front corners, a little jewel-box detail.
    for sx_ in (-1, 1):
        f.add(lathe("Stud", [(0, .07), (.06, .065), (.075, .03), (.06, 0), (0, 0)], (sx_ * (sx / 2 - .06), -sy / 2 + .06, h - .2), "KR_Gold", 16))

def pusher(f, h):
    # A tray whose back wall shoves the coins to the open front edge.
    S = 2.2
    block(f, S, S, h)
    t = h + .04
    f.add(box("TrayBase", (0, 0, t + .05), (S - .2, S - .2, .1), "KR_Blue", r=.03, seg=2))
    for k in range(5):
        f.add(box("TrayRib", (0, -.55 + k * .35, t + .115), (S - .55, .05, .03), "KR_BlueLight", r=.012, seg=2, cell=.1))
    for sx_ in (-1, 1):
        f.add(box("TrayRim", (sx_ * (S / 2 - .14), 0, t + .17), (.12, S - .2, .34), "KR_BlueDark", r=.05, seg=3, cell=.12))
    f.add(box("TrayLip", (0, S / 2 - .12, t + .1), (S - .3, .1, .12), "KR_Gold", r=.03, seg=3, cell=.12))
    f.add(box("PusherHouse", (0, -S / 2 + .2, t + .32), (S - .2, .3, .64), "KR_BlueDark", r=.06, seg=3, cell=.12))
    f.add(box("Pusher", (0, -S / 2 + .5, t + .22), (S - .62, .3, .3), "KR_Red", r=.06, seg=3, cell=.1))
    f.add(box("PusherStripe", (0, -S / 2 + .66, t + .22), (S - .66, .02, .08), "KR_Gold", r=.008, seg=2, cell=.1))
    return [("In", (0, -.05, t + .22)), ("Out", (0, S / 2 - .05, t + .2))], "p"

def belt(f, h):
    # An inclined conveyor: high at the back, low at the front edge.
    W, L, lift0, lift1 = 1.5, 2.7, .95, .35
    block(f, W + .5, L + .3, h)
    a = math.atan2(lift0 - lift1, L)
    zc = h + (lift0 + lift1) / 2
    base = f.pre
    f.pre = Matrix.Translation((0, 0, zc)) @ Matrix.Rotation(-a, 4, "X")
    f.add(box("BeltFrame", (0, 0, -.06), (W + .24, L, .22), "KR_Dark", r=.05, seg=3))
    f.add(box("BeltBelt", (0, 0, .08), (W, L - .1, .06), "KR_Green", r=.025, seg=2, cell=.12))
    n = int(L / .27)
    for k in range(n):
        y = -L / 2 + .2 + k * (L - .4) / (n - 1)
        f.add(box("BeltCleat", (0, y, .13), (W - .04, .07, .05), "KR_GreenLight", r=.02, seg=2, cell=.12))
    for s in (-1, 1):
        f.add(box("BeltRail", (s * (W / 2 + .14), 0, .2), (.08, L, .22), "KR_Gold", r=.035, seg=3, cell=.15))
        f.add(cylinder("BeltRoller", (0, s * (L / 2 - .02), 0), .14, W + .3, "KR_Metal", 32, (0, math.radians(90), 0), r=.02))
    pin = (0, -L / 2 + .45, .22); pout = (0, L / 2 - .08, .2)
    pin_w = f.pre @ Vector(pin); pout_w = f.pre @ Vector(pout)
    f.pre = base
    # Legs from the block top up to the raised back of the belt.
    for s in (-1, 1):
        for y, top in ((-L / 2 + .25, lift0 - .2), (L / 2 - .3, lift1 - .15)):
            if top > .1:
                f.add(box("BeltLeg", (s * (W / 2 - .05), y, h + top / 2), (.14, .14, top), "KR_Gold", r=.04, seg=3, cell=.12))
    return [("In", tuple(pin_w)), ("Out", tuple(pout_w))], "r"

def drum(f, h):
    # A circus drum: coins land on the skin and are thrown on to the next machine.
    S = 1.9
    block(f, S, S, h)
    t = h + .04; R = .74; H = .6
    f.add(lathe("DrumBody", [(R, t + H - .06), (R, t + .06)], (0, 0, 0), "KR_Red", 48))
    for z in (t + .05, t + H - .05):
        f.add(lathe("DrumRim", [(R - .03, z + .07), (R + .06, z + .07), (R + .09, z + .03), (R + .09, z - .03), (R + .06, z - .07), (R - .03, z - .07)], (0, 0, 0), "KR_Gold", 48, closed=True))
    # Zigzag cords around the shell.
    n = 10
    for k in range(n):
        for side in (0, 1):
            a0 = 2 * math.pi * (k + side * .5) / n; a1 = 2 * math.pi * (k + .5 + side * .5) / n
            z0, z1 = (t + .12, t + H - .12) if side == 0 else (t + H - .12, t + .12)
            p0 = Vector((math.cos(a0) * (R + .02), math.sin(a0) * (R + .02), z0)); p1 = Vector((math.cos(a1) * (R + .02), math.sin(a1) * (R + .02), z1))
            mid = (p0 + p1) / 2; d = p1 - p0
            c = cylinder("DrumCord", tuple(mid), .022, d.length, "KR_Cream", 8, (0, 0, 0), r=0)
            c.rotation_euler = Vector((0, 0, 1)).rotation_difference(d).to_euler()
            f.add(c)
    # The skin gets a ring at the star's edge, so the star's contact shading stays under the star.
    f.add(lathe("DrumSkin", [(0, t + H + .02), (.2, t + H + .02), (.45, t + H + .02), (R - .02, t + H + .02), (R - .02, t + H - .04), (0, t + H - .04)], (0, 0, 0), "KR_Cream", 48))
    f.add(lathe("DrumStar", [(0, t + H + .034), (.22, t + H + .034), (.22, t + H + .026), (0, t + H + .026)], (0, 0, 0), "KR_Gold", 32))
    return [("In", (0, 0, t + H + .1))], "b"

def pins(f, h):
    # A board of pins: the coin zigzags through the gaps, row by row.
    W, L = 2.0, 2.4
    block(f, W + .2, L + .2, h)
    t = h + .04
    f.add(box("PinPlate", (0, 0, t + .06), (W - .2, L - .2, .12), "KR_Red", r=.04, seg=3))
    rows = [-.66, -.22, .22, .66]
    for i, y in enumerate(rows):
        xs = (-.6, -.2, .2, .6) if i % 2 == 0 else (-.4, 0, .4)
        for j, x in enumerate(xs):
            f.add(lathe("Pin", [(0, .42), (.06, .41), (.075, .37), (.06, .33), (.035, .3), (.035, .14), (.07, .12), (.07, .1)],
                        (x, y, t), "KR_White" if (i + j) % 2 else "KR_Gold", 20))
    for s in (-1, 1):
        f.add(box("PinSide", (s * (W / 2 - .06), 0, t + .18), (.12, L - .2, .3), "KR_RedDark", r=.05, seg=3))
    f.add(box("PinBack", (0, -L / 2 + .06, t + .18), (W - .2, .12, .3), "KR_RedDark", r=.05, seg=3))
    z = t + .2
    pts = [("In", (0, -.95, z)), ("W", (0, -.66, z)), ("W", (.2, -.22, z)), ("W", (0, .22, z)), ("W", (-.2, .66, z)), ("Out", (-.1, L / 2 - .12, z))]
    return pts, "k"

def chest(f):
    # The treasure chest every coin ends in: red wood, gold bands, lid thrown open.
    W, D, H = 1.9, 1.3, .9
    # A real hollow: thick red walls around a deep wine-coloured well, so the heap starts low inside
    # (GPT, #31: the first coins looked as if they lay at rim height).
    FL, WT = .34, .12                      # floor height inside, wall thickness
    f.add(box("ChestBase", (0, 0, (FL + .02) / 2 + .01), (W, D, FL + .02), "KR_Chest", r=.08, seg=4, cell=.14))
    wh = H - FL + .02
    for y in (-D / 2 + WT / 2, D / 2 - WT / 2):
        f.add(box("ChestWall", (0, y, FL + wh / 2), (W, WT, wh), "KR_Chest", r=.05, seg=3, cell=.14))
    for x in (-W / 2 + WT / 2, W / 2 - WT / 2):
        f.add(box("ChestWall", (x, 0, FL + wh / 2), (WT, D - 2 * WT + .02, wh), "KR_Chest", r=.05, seg=3, cell=.14))
    iw, idp = W - 2 * WT, D - 2 * WT
    f.add(box("ChestInner", (0, 0, FL + .02), (iw - .01, idp - .01, .04), "KR_ChestDark", r=.015, seg=2, cell=.12))
    for y in (-idp / 2 + .012, idp / 2 - .012):
        f.add(box("ChestLining", (0, y, FL + wh / 2), (iw - .02, .024, wh - .03), "KR_ChestDark", r=.008, seg=1, cell=.12))
    for x in (-iw / 2 + .012, iw / 2 - .012):
        f.add(box("ChestLining", (x, 0, FL + wh / 2), (.024, idp - .04, wh - .03), "KR_ChestDark", r=.008, seg=1, cell=.12))
    for x in (-W / 2 + .3, W / 2 - .3):
        for y in (-D / 2 + WT / 2, D / 2 - WT / 2):
            f.add(box("ChestBand", (x, y + (-.02 if y < 0 else .02), H / 2 + .02), (.16, WT + .04, H + .04), "KR_ChestGold", r=.04, seg=3, cell=.12))
    for y in (-D / 2 + .02, D / 2 - .02):
        f.add(box("ChestRim", (0, y, H + .01), (W + .06, .14, .1), "KR_ChestGold", r=.035, seg=3, cell=.14))
    for x in (-W / 2 + .02, W / 2 - .02):
        f.add(box("ChestRim", (x, 0, H + .01), (.14, D - .1, .1), "KR_ChestGold", r=.035, seg=3, cell=.14))
    f.add(box("ChestFoot", (0, 0, .05), (W + .08, D + .08, .1), "KR_ChestGold", r=.03, seg=2, cell=.14))
    f.add(box("ChestLock", (0, -D / 2 - .04, H - .2), (.3, .1, .36), "KR_ChestGold", r=.05, seg=3, cell=.08))
    # Lid: a half barrel hinged at the back, opened past vertical.
    lid = []
    bm = bmesh.new()
    segs = 16; rr = D / 2
    ring = []
    for side in (-1, 1):
        row = []
        for i in range(segs + 1):
            a = math.pi * i / segs
            row.append(bm.verts.new((side * W / 2, -math.cos(a) * rr, math.sin(a) * rr * .8)))
        ring.append(row)
    for i in range(segs):
        bm.faces.new((ring[0][i], ring[0][i + 1], ring[1][i + 1], ring[1][i]))
    bm.faces.new(ring[0][::-1]); bm.faces.new(ring[1])
    bm.faces.new((ring[0][0], ring[1][0], ring[1][segs], ring[0][segs]))   # flat underside, so the lid is closed
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    lidob = mesh_obj("ChestLid", bm, "KR_Chest", (0, 0, 0)); bevel(lidob, .04, 3, 30); smooth(lidob)
    band = [box("ChestLidBand", (x, 0, rr * .8 + .01), (.17, .12, .06), "KR_ChestGold", r=.02, seg=2, cell=.08) for x in (-W / 2 + .3, W / 2 - .3)]
    hinge = Matrix.Translation((0, D / 2, H + .05)) @ Matrix.Rotation(math.radians(-105), 4, "X") @ Matrix.Translation((0, -D / 2, 0))
    for o in [lidob] + band:
        o.matrix_world = hinge @ o.matrix_basis
        f.add(o)
    return [("In", (0, 0, H - .05))]

def cannon(stage_parts, muzzle, target):
    # The coin cannon on a striped circus pole, its mouth aimed at the first machine.
    parts = []
    d = (Vector(target) - Vector(muzzle)).normalized()
    q = Vector((0, 0, 1)).rotation_difference(d).to_matrix().to_4x4()
    prof = [(0, .0), (.3, .0), (.36, -.04), (.36, -.14), (.29, -.18), (.27, -.5), (.31, -.54), (.31, -.62), (.26, -.66),
            (.25, -1.0), (.3, -1.04), (.3, -1.12), (.24, -1.16), (.2, -1.24), (0, -1.26)]
    T = Matrix.Translation(muzzle)
    objs = [lathe("Cannon", prof, (0, 0, 0), "KR_Red", 48), lathe("CannonMouth", [(0, .005), (.24, .005), (.24, -.03), (0, -.03)], (0, 0, 0), "KR_Dark", 32)]
    objs += [lathe("CannonRing", [(0, z + .045), (.335, z + .045), (.35, z), (.335, z - .045), (0, z - .045)], (0, 0, 0), "KR_Gold", 48) for z in (-.1, -.58, -1.08)]
    for o in objs: o.matrix_world = T @ q
    parts += objs
    hub = Vector(muzzle) - d * 1.3
    flat = Vector((-d.x, -d.y, 0)).normalized()
    pole = hub + flat * 1.2
    parts.append(lathe("CannonHub", [(0, .2), (.16, .19), (.22, .1), (.22, -.1), (.16, -.19), (0, -.2)], tuple(hub), "KR_Gold", 32))
    arm = pole - hub; mid = (pole + hub) / 2
    a = box("CannonArm", tuple(mid), (.24, arm.length, .24), "KR_Gold", r=.08, seg=4, cell=.15)
    a.rotation_euler = (0, 0, math.atan2(-arm.x, arm.y)); parts.append(a)
    parts.append(lathe("PoleTop", [(0, .34), (.2, .3), (.28, .14), (.24, 0), (.14, -.06), (0, -.06)], tuple(pole), "KR_Gold", 32))
    top = pole.z
    n = int(top / .5)
    for k in range(n):
        z0 = k * top / n; z1 = (k + 1) * top / n
        parts.append(lathe("Pole", [(.17, z1), (.17, z0)], (pole.x, pole.y, 0), "KR_Red" if k % 2 == 0 else "KR_Cream", 32))
    parts.append(lathe("PoleBase", [(0, .3), (.3, .3), (.42, .18), (.48, 0), (0, 0)], (pole.x, pole.y, 0), "KR_Gold", 32))
    for o in parts: smooth(o, 50)
    return parts

def lawn(name, x0, x1, y0, y1, z, cell):
    # Mowed lawn: strips one metre wide in two greens, aligned to the world grid so stages and the park match.
    out = []
    for j in range(int(math.floor(y0)), int(math.ceil(y1))):
        out.append(box(name, ((x0 + x1) / 2, j + .5, z - .05), (x1 - x0, 1.0, .1), "KR_Grass" if j % 2 == 0 else "KR_GrassAlt", r=0, cell=cell))
    return out

# ---------------------------------------------------------------- stages
KINDS = {"pusher": pusher, "belt": belt, "drum": drum, "pins": pins}
DIRS = {"-y": (0, -1), "-x": (-1, 0), "+x": (1, 0)}
# Each stage: the machines in coin order, each (kind, base centre x, y, block height, flow direction),
# then the chest position. The staircase comes down toward the camera, alternating screen right and left.
STAGES = [
    {"machines": [("pusher", .4, 1.6, 5.0, "-y"), ("belt", -.35, -.75, 3.3, "-x"), ("drum", -3.0, -.55, 1.7, "-y")],
     "chest": (-2.6, -3.0)},
    {"machines": [("belt", .4, 1.5, 5.2, "-y"), ("pins", -.2, -1.2, 3.4, "-x"), ("drum", -3.0, -1.0, 1.7, "-y")],
     "chest": (-2.6, -3.4)},
    {"machines": [("drum", .6, 1.7, 5.6, "-y"), ("pusher", .5, -.4, 4.0, "-x"), ("pins", -2.2, -.2, 2.5, "-y"), ("belt", -2.5, -2.9, 1.0, "-x")],
     "chest": (-5.4, -3.0)},
]

def build_stage(k, spec):
    ox = STAGE_DX * (k + 1)
    root = empty(f"Stage{k + 1}", (ox, 0, 0))
    route = []   # (point, mode, pay)
    modules = []
    for j, (kind, x, y, h, d) in enumerate(spec["machines"]):
        f = Frame((ox + x, y, 0), DIRS[d])
        pts, mode = KINDS[kind](f, h)
        mroot = empty(f"S{k + 1}_M{j + 1}_{kind}", tuple(f.o)); mroot.rotation_euler = (0, 0, f.th)
        parent_all(mroot, f.parts); modules.append(mroot)
        for tag, p in pts:
            m = "b" if kind == "drum" else ("f" if tag == "Out" else mode)
            pay = f"M{j}" if (tag == "In" and j > 0) else "x"
            route.append((f.p(*p), m, pay))
        # Label anchor: above the back-right corner of the block, facing the camera.
        top = max(p[2] for _, p in pts)
        empty(f"S{k + 1}_Label_M{j + 1}", tuple(f.p(0, 0, top + 1.0)))
    cx, cy = spec["chest"]
    last = spec["machines"][-1]
    f = Frame((ox + cx, cy, 0), (0, 1))   # lock and open front toward the camera
    pin = chest(f)
    croot = empty(f"S{k + 1}_M{len(spec['machines']) + 1}_chest", tuple(f.o)); croot.rotation_euler = (0, 0, f.th)
    parent_all(croot, f.parts); modules.append(croot)
    route.append((f.p(*pin[0][1]), "e", f"M{len(spec['machines'])}C"))
    empty(f"S{k + 1}_Drop_Chest", tuple(f.p(0, 0, 1.4)))
    # The cannon: mouth up and behind the first machine's landing point.
    first = route[0][0]
    # Off to the screen right of the landing point, so the barrel reads side on instead of end on.
    muzzle = first + Vector((1.55, -.55, 1.5))
    cparts = cannon(None, tuple(muzzle), tuple(first))
    c0 = empty(f"S{k + 1}_M0_cannon", (muzzle.x, muzzle.y, 0)); parent_all(c0, cparts); modules.insert(0, c0)
    route.insert(0, (muzzle, "f", "x"))
    for i, (p, m, pay) in enumerate(route):
        empty(f"S{k + 1}_P{i:02d}_{m}_{pay}", tuple(p))
    # Ground patch baked with the stage, so blocks get soft contact shadows on the grass.
    xs = [m.location.x for m in modules] + [ox + cx]; ys = [m.location.y for m in modules] + [cy]
    gx0, gx1 = math.floor(min(xs) - 3.5), math.ceil(max(xs) + 3.5); gy0, gy1 = math.floor(min(ys) - 3.5), math.ceil(max(ys) + 3.5)
    ground = lawn("Grass", gx0, gx1, gy0, gy1, 0, .25)
    g = empty(f"S{k + 1}_Ground", (ox, 0, 0)); parent_all(g, ground)
    # Camera aim: the middle of the stage, a little above.
    allp = [p for p, _, _ in route]
    tgt = Vector((sum(p.x for p in allp) / len(allp), sum(p.y for p in allp) / len(allp), 3.2))
    empty(f"S{k + 1}_Cam", tuple(tgt))
    print("STAGE", k + 1, "route", len(route), "modules", len(modules))
    return root

# ---------------------------------------------------------------- the park around the stages
def cloud(name, c, s):
    puffs = [(0, 0, 0, 1), (-.9, .1, -.15, .72), (.95, -.05, -.2, .7), (-.4, .2, .45, .62), (.45, .1, .4, .66), (1.6, 0, -.35, .45), (-1.6, .05, -.35, .48)]
    out = []
    for i, (x, y, z, r) in enumerate(puffs):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r * s)
        o = mesh_obj(name, bm, "KR_Cloud", (c[0] + x * s, c[1] + y * s, c[2] + z * s)); o.scale = (1, .7, .85); smooth(o, 80); out.append(o)
    return out

def tree(name, c, s, leaf):
    out = [cylinder(name + "Trunk", (c[0], c[1], .7 * s), .14 * s, 1.4 * s, "KR_Trunk", 16, r=.02)]
    for (x, y, z, r) in [(0, 0, 1.9, .95), (-.5, .1, 1.6, .62), (.5, -.1, 1.65, .66), (0, -.2, 2.5, .6)]:
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r * s)
        o = mesh_obj(name, bm, leaf, (c[0] + x * s, c[1] + y * s, z * s)); smooth(o, 80); out.append(o)
    return out

def tent(c, s):
    out = []
    n = 16
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        bm = bmesh.new()
        def ring(r, z, a): return (math.cos(a) * r * s, math.sin(a) * r * s, z * s)
        vs = [bm.verts.new(ring(1.9, 2.0, a0)), bm.verts.new(ring(1.9, 2.0, a1)), bm.verts.new(ring(0, 4.0, a1)), bm.verts.new(ring(0, 4.0, a0))]
        bm.faces.new(vs)
        ws = [bm.verts.new(ring(1.9, 0, a0)), bm.verts.new(ring(1.9, 0, a1)), bm.verts.new(ring(1.9, 2.0, a1)), bm.verts.new(ring(1.9, 2.0, a0))]
        bm.faces.new(ws)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
        out.append(mesh_obj("Tent", bm, "KR_Red" if i % 2 == 0 else "KR_Cream", c))
    out.append(lathe("TentRim", [(0, 2.05 * s), (1.95 * s, 2.05 * s), (2.0 * s, 1.95 * s), (1.95 * s, 1.85 * s), (0, 1.85 * s)], c, "KR_Gold", 48))
    out.append(cylinder("TentFlagPole", (c[0], c[1], c[2] + 4.4 * s), .04 * s, .9 * s, "KR_Gold", 12, r=0))
    fl = box("TentFlag", (c[0] + .3 * s, c[1], c[2] + 4.65 * s), (.55 * s, .04, .32 * s), "KR_Violet", r=.02, seg=2, cell=.1)
    out.append(fl)
    return out

def park():
    objs = []
    objs += lawn("Lawn", -34, 30, -30, 34, -.006, 2.0)
    # Hills and trees around the back of the stage, a circus tent among them.
    C = Vector((-1, -.5, 0))
    for (ang, r, sx, sz) in [(-35, 11, 4, 2.0), (0, 11.5, 4.5, 2.6), (35, 11, 4.2, 2.2), (70, 11.5, 4.6, 2.7), (105, 11, 4.2, 2.1), (140, 11.5, 4, 1.9)]:
        a = math.radians(ang); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=20, radius=1)
        o = mesh_obj("Hill", bm, "KR_Hill", (C.x + math.cos(a) * r, C.y + math.sin(a) * r, -.3)); o.scale = (sx, sx, sz); smooth(o, 80); objs.append(o)
    for i, (ang, r, s) in enumerate([(-8, 8.2, 1.1), (12, 8.8, .95), (30, 8.0, 1.2), (66, 8.3, 1.05), (98, 8.6, 1.15), (124, 8.0, .95), (-30, 8.6, 1.0), (150, 8.6, 1.05)]):
        a = math.radians(ang)
        objs += tree("Tree", (C.x + math.cos(a) * r, C.y + math.sin(a) * r, 0), s, "KR_Leaf" if i % 2 else "KR_LeafAlt")
    a = math.radians(105); objs += tent((C.x + math.cos(a) * 10.5, C.y + math.sin(a) * 10.5, 0), 1.15)
    # Bushes along the stage edge.
    for (ang, r, s) in [(-45, 7.0, .6), (-18, 7.2, .7), (20, 7.0, .55), (82, 7.1, .7), (112, 6.9, .6), (165, 7.2, .65)]:
        a = math.radians(ang)
        for (x, y, z, rr) in [(0, 0, .35, .6), (.5, .1, .25, .45), (-.5, .05, .25, .48)]:
            bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=12, radius=rr * s)
            o = mesh_obj("Bush", bm, "KR_LeafAlt", (C.x + math.cos(a) * r + x * s, C.y + math.sin(a) * r + y * s, z * s)); smooth(o, 80); objs.append(o)
    # Sky cyclorama: a curved backdrop shaded by height in Unity (KR/Sky), clouds in front of it.
    bm = bmesh.new(); R = 15; rows = []
    for zi in range(9):
        z = -1 + zi * 4
        row = []
        for ai in range(41):
            a = math.radians(-60 + ai * 240 / 40)
            row.append(bm.verts.new((C.x + math.cos(a) * R, C.y + math.sin(a) * R, z)))
        rows.append(row)
    for a_, b_ in zip(rows, rows[1:]):
        for i in range(40): bm.faces.new((b_[i], b_[i + 1], a_[i + 1], a_[i]))   # wound to face the centre
    sky = mesh_obj("Sky", bm, "KR_Sky"); objs.append(sky)
    for (ang, r, z, s) in [(-15, 13, 8.5, 1.3), (22, 13.5, 11, 1.6), (58, 13, 8, 1.2), (92, 13.5, 10.5, 1.5), (128, 13, 8.5, 1.2), (5, 12.5, 6, .9)]:
        a = math.radians(ang); objs += cloud("Cloud", (C.x + math.cos(a) * r, C.y + math.sin(a) * r, z), s)
    env = empty("Park", (0, 0, 0)); parent_all(env, objs)
    return env

park()
for k, spec in enumerate(STAGES): build_stage(k, spec)

# ---------------------------------------------------------------- the pilot piece line (?linha=1)
# Ricardo's and GPT's recipe (#31): every tap throws one raw ore into the crusher; one raw becomes one clean
# ore that waits on a 12-place tray; the claw takes two cleans to the lava and one bar comes out onto the
# oven's rack (4 places); four bars make one piece in the oven-mould; the paint booth gives it its colour and
# it lands in its bin on the stock shelf, which feeds the Park. Modules here are world aligned (no flow
# rotation), and their markers are named L_<what> for LineGame. Moving parts keep their own names.
LINE_X = STAGE_DX * 5

def at(ob, p):
    # Moves an object's origin to the point p (same frame), so it can turn or slide about that point.
    ob.data.transform(Matrix.Translation(Vector(ob.location) - Vector(p))); ob.location = p
    return ob

def beam(name, p0, p1, w, t, material, r=.03, cell=.12):
    # A box running from p0 to p1.
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0
    ob = box(name, tuple((p0 + p1) / 2), (w, d.length, t), material, r=r, seg=3, cell=cell)
    ob.rotation_euler = Vector((0, 1, 0)).rotation_difference(d.normalized()).to_euler()
    return ob

def fused(name, objs):
    # Applies every part's modifiers, then joins them into one object (the first part's origin).
    for o in objs:
        for x in bpy.context.selected_objects: x.select_set(False)
        o.select_set(True); bpy.context.view_layer.objects.active = o
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
    return join(name, objs)

def pole(name, x, y, top, r=.14):
    out = []
    n = max(2, int(top / .5))
    for k in range(n):
        z0, z1 = k * top / n, (k + 1) * top / n
        out.append(lathe(name, [(r, z1), (r, z0)], (x, y, 0), "KR_Red" if k % 2 == 0 else "KR_Cream", 32))
    out.append(lathe(name + "Base", [(0, .28), (r + .12, .28), (r + .24, .16), (r + .3, 0), (0, 0)], (x, y, 0), "KR_Gold", 32))
    out.append(lathe(name + "Top", [(0, .14), (r + .06, .13), (r + .1, .05), (r + .06, -.02), (0, -.02)], (x, y, top), "KR_Gold", 32))
    return out

def marks(prefix, f, pts):
    for n, p in pts: empty(f"L_{n}", tuple(f.p(*p)))

def crusher(f, h):
    # Blue jaw crusher: a square hopper over two toothed steel rollers, a chute to the tray in front.
    block(f, 1.9, 1.9, h)
    t = h + .04
    for s in (-1, 1):
        f.add(box("CrushCheek", (s * .64, 0, t + .44), (.22, 1.32, .88), "KR_Blue", r=.08, seg=3, cell=.14))
        for y in (-.22, .22):
            f.add(cylinder("CrushHub", (s * .77, y, t + .5), .1, .06, "KR_Gold", 24, (0, math.radians(90), 0), r=.015))
    for y in (-.6, .6):
        f.add(box("CrushWall", (0, y, t + .3), (1.1, .14, .6), "KR_BlueDark", r=.05, seg=3, cell=.14))
    for y in (-.22, .22):
        parts = [cylinder("CrushRoller", (0, y, t + .5), .17, 1.04, "KR_Metal", 32, (0, math.radians(90), 0), r=.02)]
        for k in range(8):
            a = 2 * math.pi * k / 8
            tooth = box("CrushTooth", (0, y + math.cos(a) * .18, t + .5 + math.sin(a) * .18), (.98, .08, .08), "KR_Gold", r=.025, seg=2, cell=.12)
            tooth.rotation_euler = (a, 0, 0); parts.append(tooth)
        f.add(fused("CrushRoller", parts))
    # The hopper: a square funnel (a four-sided lathe turned 45 degrees), with a gold rim.
    q = math.radians(45)
    f.add(lathe("Hopper", [(.96, t + 1.42), (.46, t + .86), (.38, t + .86), (.88, t + 1.42)], (0, 0, 0), "KR_BlueLight", 4, (0, 0, q), closed=True))
    f.add(lathe("HopperRim", [(.84, t + 1.5), (1.0, t + 1.5), (1.0, t + 1.4), (.84, t + 1.4)], (0, 0, 0), "KR_Gold", 4, (0, 0, q), closed=True))
    # Chute from under the rollers down to the back of the tray (the tray sits 2.37 m in front, 1 m lower).
    c0, c1 = Vector((0, -.66, t + .3)), Vector((0, -1.52, h - .78))
    f.add(beam("Chute", c0, c1, .5, .06, "KR_Metal", r=.02))
    for s in (-1, 1):
        f.add(beam("ChuteRail", c0 + Vector((s * .27, 0, .07)), c1 + Vector((s * .27, 0, .07)), .06, .16, "KR_Gold", r=.025))
    return [("Hopper", (0, 0, t + 1.5)), ("Nip", (0, 0, t + .62)), ("ChuteTop", tuple(c0 + Vector((0, 0, .16)))), ("ChuteOut", tuple(c1 + Vector((0, 0, .16))))]

SLOT = .36
def tray(f, h):
    # Green tray with 12 cups in two columns: clean ore waits here, moving to the front pair the claw takes.
    block(f, 1.5, 2.6, h)
    t = h + .04
    f.add(box("TrayBase", (0, 0, t + .06), (1.16, 2.3, .12), "KR_Green", r=.04, seg=3))
    for s in (-1, 1):
        f.add(box("TrayRim", (s * .56, 0, t + .17), (.1, 2.3, .26), "KR_CartDark", r=.04, seg=3, cell=.12))
    f.add(box("TrayBack", (0, 1.12, t + .17), (1.16, .1, .26), "KR_CartDark", r=.04, seg=3, cell=.12))
    f.add(box("TrayLip", (0, -1.12, t + .14), (1.2, .1, .14), "KR_Gold", r=.03, seg=3, cell=.12))
    pts = []
    for i in range(12):
        x, y = (i % 2 - .5) * SLOT, -.9 + (i // 2) * SLOT
        f.add(lathe("Cup", [(0, t + .125), (.13, t + .125), (.155, t + .14), (.16, t + .12), (.0, t + .115)], (x, y, 0), "KR_GreenLight", 24))
        pts.append((f"Slot{i:02d}", (x, y, t + .25)))
    return pts

def lava(f, h):
    # The lava foundry: a cast-iron cauldron of glowing lava on gold feet, a spout toward the oven.
    block(f, 2.0, 2.0, h)
    t = h + .04
    for k in range(3):
        a = 2 * math.pi * k / 3 + .5
        f.add(lathe("CauldronFoot", [(0, .2), (.1, .19), (.13, .1), (.1, 0), (0, 0)], (math.cos(a) * .55, math.sin(a) * .55, t), "KR_Gold", 16))
    z0 = t + .16
    f.add(lathe("Cauldron", [(0, z0 + .62), (.74, z0 + .62), (.82, z0 + .5), (.84, z0 + .3), (.76, z0 + .1), (.56, z0), (0, z0)], (0, 0, 0), "KR_Dark", 48))
    for z in (z0 + .22, z0 + .42):
        f.add(lathe("CauldronBand", [(.8, z + .04), (.87, z + .03), (.87, z - .03), (.8, z - .04)], (0, 0, 0), "KR_Gold", 48, closed=True))
    f.add(lathe("LavaSurface", [(0, z0 + .67), (.72, z0 + .67), (.72, z0 + .6), (0, z0 + .6)], (0, 0, 0), "KR_Lava", 48))
    f.add(lathe("CauldronRim", [(.7, z0 + .76), (.86, z0 + .76), (.9, z0 + .7), (.86, z0 + .63), (.7, z0 + .63)], (0, 0, 0), "KR_Gold", 48, closed=True))
    s0, s1 = Vector((0, -.7, z0 + .6)), Vector((0, -1.5, z0 + .38))
    f.add(beam("Spout", s0, s1, .3, .12, "KR_Dark", r=.04))
    f.add(beam("SpoutLava", s0 + Vector((0, 0, .07)), s1 + Vector((0, 0, .07)), .16, .03, "KR_Lava", r=.01))
    return [("LavaIn", (0, 0, z0 + .66)), ("Spout", tuple(s1 + Vector((0, -.06, .02))))]

def oven(f, h):
    # The oven-mould: a red kiln with a rack of four bars on its roof, a gold press that thumps the bars into
    # a piece, and a door in front that lifts to let the new piece out.
    block(f, 2.0, 1.8, h)
    t = h + .04
    f.add(box("OvenBody", (0, -.2, t + .5), (1.4, 1.0, 1.0), "KR_Red", r=.14, seg=5, cell=.14))
    f.add(box("OvenTop", (0, -.2, t + 1.02), (1.5, 1.1, .1), "KR_RedDark", r=.05, seg=3, cell=.14))
    f.add(box("OvenBand", (0, -.2, t + .2), (1.44, 1.04, .08), "KR_Gold", r=.03, seg=2, cell=.12))
    f.add(box("OvenMouth", (0, -.7, t + .4), (.72, .06, .6), "KR_Dark", r=.04, seg=2, cell=.1))
    f.add(box("OvenGlow", (0, -.67, t + .38), (.6, .04, .5), "KR_Lava", r=.02, seg=2, cell=.1))
    f.add(box("OvenDoor", (0, -.75, t + .4), (.68, .06, .56), "KR_Gold", r=.04, seg=3, cell=.1))
    # Rack for four bars across the back of the roof.
    for y in (-.05, .25):
        f.add(box("RackRail", (0, y, t + 1.1), (1.3, .07, .07), "KR_Metal", r=.025, seg=2, cell=.12))
    for x in (-.66, .66):
        f.add(box("RackStop", (x, .1, t + 1.14), (.07, .4, .14), "KR_Gold", r=.03, seg=2, cell=.1))
    # Press over the front of the roof: a dark housing on two posts and a gold ram.
    for x in (-.32, .32):
        f.add(box("PressPost", (x, -.48, t + 1.32), (.1, .1, .5), "KR_Gold", r=.03, seg=2, cell=.1))
    f.add(box("PressHouse", (0, -.48, t + 1.6), (.84, .3, .16), "KR_Dark", r=.05, seg=3, cell=.1))
    f.add(at(lathe("OvenPress", [(0, t + 1.52), (.07, t + 1.52), (.07, t + 1.3), (.15, t + 1.28), (.15, t + 1.17), (0, t + 1.17)], (0, -.48, 0), "KR_Gold", 24), (0, -.48, t + 1.52)))
    pts = [(f"Rack{i}", (.45 - i * .3, .1, t + 1.14)) for i in range(4)]
    return pts + [("OvenIn", (0, -.48, t + 1.1)), ("OvenOut", (0, -.86, t + .1))]

def paint(f, h):
    # The paint booth: a violet arch over a turntable, four paint pots on top, a gold nozzle that sprays.
    block(f, 1.6, 1.6, h)
    t = h + .04
    f.add(lathe("PaintPlate", [(0, t + .12), (.42, t + .12), (.46, t + .08), (.46, t + .02), (0, t + .02)], (0, 0, 0), "KR_White", 40))
    f.add(lathe("PaintBase", [(.5, t + .04), (.5, t)], (0, 0, 0), "KR_Gold", 40))
    for s in (-1, 1):
        f.add(box("PaintPost", (s * .62, .2, t + .66), (.18, .26, 1.32), "KR_Violet", r=.06, seg=3, cell=.12))
    f.add(box("PaintBeam", (0, .2, t + 1.38), (1.48, .34, .22), "KR_Violet", r=.07, seg=3, cell=.12))
    f.add(box("PaintStripe", (0, .02, t + 1.38), (1.5, .04, .07), "KR_Gold", r=.015, seg=2, cell=.1))
    for k, m in enumerate(["KR_PieceRed", "KR_PieceYellow", "KR_PieceBlue", "KR_PieceGreen"]):
        x = -.5 + k * .333
        f.add(lathe("PaintPot", [(.11, t + 1.72), (.12, t + 1.7), (.12, t + 1.5), (.11, t + 1.49)], (x, .2, 0), m, 24))
        f.add(lathe("PaintLid", [(0, t + 1.76), (.12, t + 1.75), (.13, t + 1.71), (0, t + 1.71)], (x, .2, 0), "KR_Gold", 24))
    f.add(box("PaintHose", (0, .12, t + 1.17), (.07, .07, .22), "KR_Dark", r=.02, seg=2, cell=.1))
    f.add(at(lathe("PaintNozzle", [(0, t + 1.1), (.08, t + 1.09), (.1, t + 1.0), (.05, t + .9), (0, t + .9)], (0, .12, 0), "KR_Gold", 20), (0, .12, t + 1.1)))
    return [("Plate", (0, 0, t + .12)), ("Nozzle", (0, .12, t + .9))]

PIECE_BINS = ["KR_PieceRed", "KR_PieceYellow", "KR_PieceBlue", "KR_PieceGreen"]
def stock(f):
    # The stock shelf on the lawn: four open bins, each fronted in its piece's colour.
    block(f, 2.7, 1.0, .55)
    t = .59
    pts = []
    for k, m in enumerate(PIECE_BINS):
        x = -.96 + k * .64
        f.add(box("BinFloor", (x, 0, t + .03), (.58, .72, .06), "KR_Cream", r=.02, seg=2, cell=.1))
        f.add(box("BinFront", (x, -.34, t + .17), (.58, .06, .3), m, r=.025, seg=2, cell=.1))
        f.add(box("BinBack", (x, .34, t + .2), (.58, .06, .36), "KR_Cream", r=.025, seg=2, cell=.1))
        for s in (-1, 1):
            f.add(box("BinSide", (x + s * .27, 0, t + .18), (.05, .72, .32), "KR_Gold", r=.02, seg=2, cell=.1))
        pts.append((f"Bin{k}", (x, 0, t + .06)))
    return pts

def plot(f):
    # The Park's building plot: a round stage with a socket in each piece's colour, in front of the wheel.
    f.add(lathe("PlotBase", [(0, .28), (.92, .28), (.98, .22), (.98, .05), (1.03, 0), (0, 0)], (0, 0, 0), "KR_Plinth", 48))
    f.add(lathe("PlotTop", [(0, .33), (.86, .33), (.9, .29), (0, .28)], (0, 0, 0), "KR_BlockTop", 48))
    f.add(lathe("PlotRim", [(.86, .35), (.96, .35), (.98, .3), (.86, .3)], (0, 0, 0), "KR_Gold", 48, closed=True))
    pts = []
    for k, m in enumerate(PIECE_BINS):
        x = -.45 + k * .3
        f.add(lathe(f"PlotSocket{k}", [(0, .37), (.12, .37), (.13, .35), (.13, .33), (0, .33)], (x, -.6, 0), m, 28))
        pts.append((f"Socket{k}", (x, -.6, .37)))
    return pts

WHEEL_H, WHEEL_R = 2.0, 1.12
def wheel(f):
    # The Ferris wheel: violet A-frame legs, a gold double rim on eight spokes, and eight cabins in the
    # four piece colours that stay upright as it turns. Local Y is the wheel's axle (toward the camera's left).
    H, R = WHEEL_H, WHEEL_R
    for y in (-.3, .3):
        for x in (-.72, .72):
            f.add(beam("WheelLeg", (x, y, .32), (0, y, H), .13, .13, "KR_Violet", r=.04))
        f.add(beam("WheelBrace", (-.42, y, .9), (.42, y, .9), .08, .08, "KR_Gold", r=.025))
    parts = [cylinder("WheelHub", (0, 0, H), .17, .8, "KR_Gold", 32, (math.radians(90), 0, 0), r=.03)]
    for y in (-.18, .18):
        prof = [(R + .05 * math.cos(a), -y + .05 * math.sin(a)) for a in [2 * math.pi * i / 12 for i in range(12)]]
        parts.append(lathe("WheelRing", prof, (0, 0, H), "KR_Gold", 64, (math.radians(90), 0, 0), closed=True))
    for k in range(8):
        a = 2 * math.pi * k / 8
        cx, cz = math.cos(a) * R, H + math.sin(a) * R
        for y in (-.18, .18):
            parts.append(beam("WheelSpoke", (0, y, H), (cx * .97, y, H + math.sin(a) * R * .97), .045, .045, "KR_Cream", r=.015, cell=.1))
        parts.append(beam("WheelBar", (cx, -.2, cz), (cx, .2, cz), .06, .06, "KR_Gold", r=.02, cell=.1))
    f.add(fused("WheelRim", parts))
    pts = [("WheelHub", (0, 0, H)), ("WheelAxle", (0, 1, H))]
    for k in range(8):
        a = 2 * math.pi * k / 8 + math.pi / 8
        hx, hz = math.cos(a) * R, H + math.sin(a) * R
        rod = cylinder("GondolaRod", (hx, 0, hz - .1), .025, .2, "KR_Gold", 12, r=0)
        cab = box("GondolaCab", (hx, 0, hz - .34), (.34, .3, .26), PIECE_BINS[k % 4], r=.07, seg=3, cell=.1)
        roof = box("GondolaRoof", (hx, 0, hz - .19), (.4, .34, .06), "KR_Gold", r=.025, seg=2, cell=.1)
        g = fused("Gondola", [rod, cab, roof]); at(g, (hx, 0, hz)); f.add(g)
    return pts

def build_line():
    ox = LINE_X
    root = empty("Line", (ox, 0, 0))
    mods = []
    def module(j, kind, x, y, build, *args, d=(0, 1)):
        f = Frame((ox + x, y, 0), d)
        pts = build(f, *args)
        m = empty(f"L_M{j}_{kind}", tuple(f.o)); m.rotation_euler = (0, 0, f.th)
        parent_all(m, f.parts); mods.append(m)
        marks("L", f, pts)
        return f, pts
    module(1, "crusher", 1.05, 2.35, crusher, 4.6)
    module(2, "tray", .92, -.02, tray, 3.6)
    module(4, "lava", -.99, .99, lava, 2.8)
    module(5, "oven", -1.6, -1.1, oven, 1.6)
    module(6, "paint", -1.06, -3.2, paint, 1.0)
    module(7, "stock", -3.96, -2.55, stock, d=(math.sqrt(.5), math.sqrt(.5)))
    # The Park: the Ferris wheel's plot, and the wheel itself (hidden in the game until it is built).
    dd = (math.sqrt(.5), math.sqrt(.5))
    module(8, "plot", -2.47, -5.31, plot, d=dd)
    module(9, "wheel", -2.47, -5.31, wheel, d=dd)
    # The claw gantry: a gold rail between two circus poles, from over the tray's front pair to over the lava.
    home = Vector((ox + .92, -.92, 0)); over = Vector((ox - .99, .99, 0))
    a = (over - home).normalized(); RZ = 5.4
    p1, p2 = home - a * .95, over + a * 1.6
    parts = pole("GantryPole", p1.x, p1.y, RZ + .1) + pole("GantryPole", p2.x, p2.y, RZ + .1)
    parts.append(beam("GantryRail", (p1.x, p1.y, RZ + .1), (p2.x, p2.y, RZ + .1), .2, .16, "KR_Gold", r=.05))
    parts.append(beam("GantryTrack", (p1.x, p1.y, RZ - .02), (p2.x, p2.y, RZ - .02), .1, .08, "KR_Dark", r=.02))
    ang = math.atan2(a.y, a.x)
    car = box("ClawCarriage", (home.x, home.y, RZ - .2), (.56, .4, .3), "KR_Red", r=.08, seg=4, cell=.1); car.rotation_euler = (0, 0, ang)
    head = at(lathe("ClawHead", [(0, 0), (.12, -.01), (.2, -.08), (.2, -.16), (.15, -.2), (0, -.2)], (home.x, home.y, RZ - 1.0), "KR_Gold", 32), (home.x, home.y, RZ - 1.0))
    jaws = []
    for s, n in ((1, "ClawJawA"), (-1, "ClawJawB")):
        c = home + a * (s * .26)
        j = box(n, (c.x, c.y, RZ - 1.42), (.08, .3, .46), "KR_Red", r=.035, seg=3, cell=.1); j.rotation_euler = (0, 0, ang + math.pi / 2)
        tip = box(n + "Tip", (c.x - a.x * s * .06, c.y - a.y * s * .06, RZ - 1.62), (.08, .3, .08), "KR_Gold", r=.03, seg=2, cell=.1); tip.rotation_euler = (0, 0, ang + math.pi / 2)
        jw = fused(n, [j, tip]); at(jw, (c.x, c.y, RZ - 1.2)); jaws.append(jw)
    parts += [car, head] + jaws
    g = empty("L_M3_claw", (home.x, home.y, 0)); parent_all(g, parts); mods.append(g)
    empty("L_ClawHome", (home.x, home.y, RZ - .2)); empty("L_ClawOver", (over.x, over.y, RZ - .2))
    # The excavator's cannon throws the raw ore into the hopper from the screen right.
    hop = scene.objects["L_Hopper"].location.copy()
    muzzle = hop + Vector((1.3, -1.0, .9))
    cparts = cannon(None, tuple(muzzle), tuple(hop))
    c0 = empty("L_M0_cannon", (muzzle.x, muzzle.y, 0)); parent_all(c0, cparts); mods.insert(0, c0)
    empty("L_Muzzle", tuple(muzzle))
    xs = [m.location.x for m in mods]; ys = [m.location.y for m in mods]
    gx0, gx1 = math.floor(min(xs) - 3.5), math.ceil(max(xs) + 3.5); gy0, gy1 = math.floor(min(ys) - 3.5), math.ceil(max(ys) + 3.5)
    gr = empty("L_Ground", (ox, 0, 0)); parent_all(gr, lawn("Grass", gx0, gx1, gy0, gy1, 0, .25))
    empty("L_Cam", (ox - .42, -.71, 2.0))
    print("LINE modules", len(mods))
    return root

build_line()

empty("KeyFrom", (-1, -.25, 1.0))
empty("CamDirA", (0, 0, 0))
empty("CamDirB", (-1, -1.05, 1.15))   # the camera looks down this line, from the front left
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

# Preview: KR_PREVIEW=<stage> renders that stage from the game camera with flat palette colors and exits.
PREVIEW = os.environ.get("KR_PREVIEW")
if PREVIEW:
    import re
    pal = dict(re.findall(r'\["(KR_\w+)"\]=L\("([0-9a-f]{6})"', open(os.path.join(HERE, "..", "Assets", "Scripts", "Factory", "FactoryPalette.cs")).read()))
    pal["KR_Sky"] = "8fd0ff"
    for m in bpy.data.materials:
        h = pal.get(m.name.split(".")[0], "ff00ff"); col = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        bsdf = m.node_tree.nodes.get("Principled BSDF")
        col = [c ** 2.2 for c in col]
        bsdf.inputs["Base Color"].default_value = (*col, 1); bsdf.inputs["Roughness"].default_value = .6
    line = PREVIEW == "L"
    k = 0 if line else int(PREVIEW)
    for o in scene.objects:
        mm = re.match(r"S(\d)_", o.name)
        if mm and (line or int(mm.group(1)) != k): o.hide_render = True
        elif mm: o.location.x -= STAGE_DX * k
        elif o.name.startswith("L_"):
            if line: o.location.x -= LINE_X
            else: o.hide_render = True
    bpy.context.view_layer.update()
    tgt = scene.objects["L_Cam" if line else f"S{k}_Cam"].matrix_world.translation
    if os.environ.get("KR_PREVIEW_AT"): tgt = scene.objects[os.environ["KR_PREVIEW_AT"]].matrix_world.translation + Vector((0, 0, 2))
    d = Vector((-1, -1.05, 1.15)).normalized()
    cam = bpy.data.cameras.new("Cam"); cam.sensor_fit = "VERTICAL"; cam.angle = math.radians(24)
    co = bpy.data.objects.new("Cam", cam); scene.collection.objects.link(co)
    co.location = tgt + d * float(os.environ.get("KR_PREVIEW_DIST", "36")); co.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
    scene.camera = co
    sun = bpy.data.lights.new("Sun", "SUN"); sun.energy = 3.5; so = bpy.data.objects.new("Sun", sun); scene.collection.objects.link(so)
    so.rotation_euler = Vector((-1, -.25, 1.0)).normalized().to_track_quat("Z", "Y").to_euler()
    world.use_nodes = True; world.node_tree.nodes["Background"].inputs[0].default_value = (.55, .7, .9, 1); world.node_tree.nodes["Background"].inputs[1].default_value = .9
    scene.render.resolution_x, scene.render.resolution_y = 540, 1170
    scene.cycles.samples = 24; scene.render.filepath = os.environ.get("KR_PREVIEW_OUT", "/tmp/preview.png")
    bpy.ops.render.render(write_still=True)
    print("PREVIEW", scene.render.filepath); sys.exit(0)

# Bake every object at once (one scene sync); the sky backdrop is shaded in Unity and needs no occlusion.
bakeable = [o for o in meshes if not o.name.startswith("Sky")]
for o in meshes:
    ca = o.data.color_attributes.new("AO", "BYTE_COLOR", "CORNER")
    o.data.color_attributes.active_color = ca
for x in bpy.context.selected_objects: x.select_set(False)
for o in bakeable: o.select_set(True)
bpy.context.view_layer.objects.active = bakeable[0]
print("BAKE objects", len(bakeable), "verts", sum(len(o.data.vertices) for o in bakeable))
bpy.ops.object.bake(type="AO")
for o in meshes:
    # Pack the height gradient into G: 0 at the bottom of the object, 1 at its top (world space).
    zs = [(o.matrix_world @ v.co).z for v in o.data.vertices]
    z0, z1 = min(zs), max(zs); span = max(z1 - z0, 1e-4)
    data = o.data.color_attributes["AO"].data
    sky = o.name.startswith("Sky")
    for li, loop in enumerate(o.data.loops):
        c = data[li].color
        data[li].color = (1 if sky else c[0], (zs[loop.vertex_index] - z0) / span, 0, 1)
print("BAKED")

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
# Amber on the milled edge, light gold reserved for the faces (GPT, #31).
body.data.materials.append(mat("KR_CoinEdge"))
for poly in body.data.polygons:
    if abs(poly.normal.z) < .5: poly.material_index = 1
CROWN = [(-.52, -.32), (.52, -.32), (.6, .3), (.3, .02), (0, .42), (-.3, .02), (-.6, .3)]
def crown(name, z, up):
    # The King Rico crown embossed on both faces.
    bm = bmesh.new()
    pts = [bm.verts.new((x * R * .62, y * R * .62 - R * .03, z)) for x, y in CROWN]
    f = bm.faces.new(pts if up else list(reversed(pts)))
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    vs = [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, 0, .016 if up else -.016), verts=vs)
    c = sum((v.co for v in vs), Vector()) / len(vs)
    for v in vs: v.co = c + (v.co - c) * .9
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    ob = mesh_obj(name, bm, "KR_CoinStar")
    smooth(ob, 35)
    return ob
s1 = crown("CrownTop", T / 2 - .013, True)
s2 = crown("CrownBottom", -T / 2 + .013, False)
coin = join("Coin", [body, s1, s2])
apply_mods(coin)
export(os.path.join(OUT, "Coin.fbx"), [coin])
print("COIN done")
