"""Editable gray accessory blockout and secondary-motion proof, not final art."""
import math
import bpy

def build_accessories(scene, body_root, clay):
    def empty(name, parent=None, location=(0, 0, 0)):
        o = bpy.data.objects.new(name, None)
        scene.collection.objects.link(o)
        o.empty_display_type = 'PLAIN_AXES'
        o.empty_display_size = .12
        o.parent = parent
        o.location = location
        return o

    motion = empty('CTRL_CharacterMotion')
    body_root.parent = motion
    head = empty('SOCKET_Head_Provisional', motion, (0, 0, 1.88))
    hand = empty('SOCKET_LeftHand_Provisional', motion, (-.66, -.20, .76))
    cape_root = empty('SOCKET_Cape_Shoulders', motion, (0, .04, 1.25))
    for socket in (head, hand, cape_root):
        socket['status'] = 'BLOCKOUT_ATTACHMENT_REPLACE_WITH_FINAL_RIG_BONE'

    def mesh(name, verts, faces, parent, smooth=True):
        data = bpy.data.meshes.new(name)
        data.from_pydata(verts, [], faces)
        data.update()
        obj = bpy.data.objects.new(name, data)
        scene.collection.objects.link(obj)
        obj.parent = parent
        obj.data.materials.append(clay)
        for p in obj.data.polygons:
            p.use_smooth = smooth
        return obj

    def sphere(name, parent, loc, scale, semantic=None):
        bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12)
        obj = bpy.context.object
        obj.name = name
        obj.parent, obj.location, obj.scale = parent, loc, scale
        obj.data.materials.append(clay)
        for p in obj.data.polygons:
            p.use_smooth = True
        if semantic:
            obj['future_material'] = semantic
        return obj

    def tube(name, parent, coords, radius):
        curve = bpy.data.curves.new(name, 'CURVE')
        curve.dimensions = '3D'
        curve.bevel_depth, curve.bevel_resolution = radius, 3
        spl = curve.splines.new('POLY')
        spl.points.add(len(coords) - 1)
        for p, v in zip(spl.points, coords):
            p.co = (*v, 1)
        obj = bpy.data.objects.new(name, curve)
        scene.collection.objects.link(obj)
        obj.parent = parent
        obj.data.materials.append(clay)
        return obj

    # Crown: one editable open shell, five lobes and five terminal spheres.
    n = 100
    verts = []
    for level in range(2):
        for i in range(n):
            a = math.tau * i / n
            z = 0 if level == 0 else .12 + .19 * max(0, math.cos(5*a))**3
            r = .255 if level == 0 else .27
            verts.append((r*math.cos(a), r*math.sin(a), z))
    crown = mesh('Crown_Shell', verts,
                 [(i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n)], head)
    solid = crown.modifiers.new('CrownThickness', 'SOLIDIFY')
    solid.thickness = .022
    bevel = crown.modifiers.new('CrownSoftEdges', 'BEVEL')
    bevel.width, bevel.segments = .012, 3
    tube('Crown_BaseRim', head,
         [(.257*math.cos(math.tau*i/n), .257*math.sin(math.tau*i/n), .015) for i in range(n+1)], .025)
    for i in range(5):
        a = math.tau*i/5
        sphere(f'Crown_Tip_{i+1}', head, (.27*math.cos(a), .27*math.sin(a), .315), (.055,)*3)
    sphere('Crown_BlueGem', head, (0, -.272, .11), (.060, .023, .075), 'sapphire_blue')

    # Scepter: rigid geometry follows its hand socket, never deforms like skin.
    tube('Scepter_Shaft', hand, [(0, 0, -.35), (0, 0, .65)], .031)
    sphere('Scepter_Orb', hand, (0, 0, .76), (.19, .14, .205), 'gold')
    sphere('Scepter_Top', hand, (0, 0, 1.005), (.045,)*3)
    sphere('Scepter_MainGreen', hand, (0, -.133, .80), (.070, .025, .095), 'emerald_green')
    sphere('Scepter_LowerGreen', hand, (0, -.135, .655), (.055, .025, .047), 'emerald_green')
    for side, color in [(-1, 'amethyst_purple'), (1, 'rose_pink')]:
        for i, z in enumerate((.85, .715)):
            sphere(f'Scepter_{color}_{i+1}', hand, (.14*side, -.09, z), (.043, .024, .060), color)
        sphere(f'Scepter_{color}_small', hand, (.10*side, -.105, .605), (.020, .016, .023), color)
    for i in range(9):
        a = math.tau*i/9
        sphere(f'Scepter_GreenStud_{i+1:02d}', hand,
               (.105*math.sin(a), -.141, .80+.127*math.cos(a)), (.014,)*3, 'emerald_green')
    sphere('Scepter_GripBottom', hand, (0, 0, -.37), (.05, .05, .07))

    # Cape: separate deformable mesh with deterministic delayed secondary motion.
    cols, rows = 32, 18
    verts = []
    for j in range(rows+1):
        t = j/rows
        width = .38 + .32*t
        for i in range(cols+1):
            a = math.pi*i/cols
            verts.append((width*math.cos(a),
                          .12 + (.16+.18*t)*math.sin(a)+.025*t*math.sin(10*a),
                          -1.10*t + .04*t*math.sin(a)))
    faces = []
    for j in range(rows):
        for i in range(cols):
            k = j*(cols+1)+i
            faces.append((k, k+1, k+cols+2, k+cols+1))
    cape = mesh('Cape_Cloth', verts, faces, cape_root)
    cape.shape_key_add(name='Basis')
    flutter = cape.shape_key_add(name='Cape_Sway')
    flutter.slider_min = -1
    for i, v in enumerate(flutter.data):
        t = (i//(cols+1))/rows
        v.co.y += .19*t*t
        v.co.x += .07*t*t
        v.co.z += .10*t*t
    for frame, value in [(1, 0), (7, .1), (14, .8), (22, -.35), (30, 0)]:
        flutter.value = value
        flutter.keyframe_insert('value', frame=frame)
    solid = cape.modifiers.new('ClothThickness', 'SOLIDIFY')
    solid.thickness = .012
    sub = cape.modifiers.new('ClothSmooth', 'SUBSURF')
    sub.levels = sub.render_levels = 1
    cape['motion_note'] = 'Shape-key secondary-motion proof, not a simulated/final cloth rig.'
    # A small rigid-body hop demonstrates that ALL accessories travel with body.
    for frame, z in [(1, 0), (7, 0), (14, .16), (22, 0), (30, 0)]:
        motion.location.z = z
        motion.keyframe_insert('location', frame=frame)
    scene.frame_start, scene.frame_end = 1, 30
    scene.frame_set(1)
    return {'controller': motion.name, 'cape': cape.name,
            'crownSocket': head.name, 'scepterSocket': hand.name,
            'smallGreenStudCount': 9,
            'status': 'ACCESSORY_BLOCKOUT_AND_SECONDARY_MOTION_PROOF_NOT_FINAL_RIG'}
