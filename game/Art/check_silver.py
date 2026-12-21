"""blender -b -t 4 -P game/Art/check_silver.py. Set KR_PROOF_DIR to render previews."""
import math
import os
from pathlib import Path
import bpy
import bmesh
from mathutils import Matrix

assets = Path(__file__).resolve().parents[1] / 'Assets'
bpy.ops.wm.read_factory_settings(use_empty=True)
clean = int(os.getenv('KR_CLEAN_VARIANT','0'))
name = {1:'CleanOre', 2:'CleanOre02', 3:'CleanOre03'}[clean] if clean else {1:'RawOre', 2:'RawOre02', 3:'RawOre03', 4:'RawOre04', 5:'RawOre05'}[int(os.getenv('KR_ORE_VARIANT','1'))]
bpy.ops.import_scene.fbx(filepath=str(assets/'Models'/f'{name}.fbx'))
scene = bpy.context.scene
ore, = scene.objects
assert ore.name == name and ore.type == 'MESH'
assert ore.location.length < .001 and max(abs(x-1) for x in ore.scale) < .001
radius = max((ore.matrix_world @ v.co).length for v in ore.data.vertices)
assert abs(radius-.172)<.001 if clean else .22 < radius <= .241
assert len(ore.data.loop_triangles) <= 1500
expected = {'KR_Basalt','KR_SilverOre'}
if clean:
    expected = {'KR_SilverOre'}
elif name != 'RawOre':
    expected.add('KR_OreGlass')
if name in ("RawOre03","RawOre04","RawOre05"):
    expected.add("KR_OreGold")
if name in ("RawOre04","RawOre05"):
    expected.add("KR_OreFleck")
assert {m.name for m in ore.data.materials} == expected
if 'KR_OreGlass' in expected:
    glass = ore.data.materials['KR_OreGlass'].node_tree.nodes['Principled BSDF']
    assert glass.inputs['Alpha'].default_value == 1
    assert glass.inputs['Transmission Weight'].default_value == 0
assert {p.material_index for p in ore.data.polygons} == set(range(len(expected)))
palette = (assets/'Scripts/Factory/FactoryPalette.cs').read_text()
assert all(f'["{m.name}"]=L(' in palette for m in ore.data.materials)
mesh = bmesh.new()
mesh.from_mesh(ore.data)
assert all(e.is_manifold and e.is_contiguous for e in mesh.edges)
assert all(f.calc_area() > 1e-11 for f in mesh.faces)
mesh.free()
print('KR_SILVER_OK', len(ore.data.loop_triangles), 'triangles', tuple(ore.dimensions))
if not os.getenv('KR_PROOF_DIR'):
    bpy.ops.wm.quit_blender()
else:
    out = Path(os.environ['KR_PROOF_DIR'])
    out.mkdir(parents=True, exist_ok=True)
    # Approximate the Unity film at grazing angles on the reimported FBX.
    silver = ore.data.materials['KR_SilverOre']
    silver.use_nodes = True
    tree = silver.node_tree
    facing = tree.nodes.new('ShaderNodeLayerWeight')
    tint = tree.nodes.new('ShaderNodeValToRGB')
    ramp = tint.color_ramp
    ramp.interpolation = 'EASE'
    ramp.elements.remove(ramp.elements[1])
    ramp.elements[0].color = (.62,.73,.92,1)
    for pos, rgba in [(.17,(.36,.84,1,1)),(.51,(.61,.51,1,1)),(.90,(1,.63,.82,1))]:
        ramp.elements.new(pos).color = rgba
    tree.links.new(facing.outputs['Facing'], tint.inputs['Fac'])
    tree.links.new(tint.outputs['Color'], tree.nodes['Principled BSDF'].inputs['Base Color'])

    def point(obj):
        obj.rotation_euler = (-obj.location).to_track_quat('-Z','Y').to_euler()

    def light(p, power, size, rgb):
        bpy.ops.object.light_add(type='AREA', location=p)
        obj = bpy.context.object
        obj.data.energy, obj.data.size, obj.data.color = power, size, rgb
        obj.data.shape = 'DISK'
        point(obj)

    light((-.44,-.42,.85), 14,.56, (1,.96,.88))
    light((.53,-.4,.28), 4,.32, (.58,.81,1))
    light((-.13,.55,.4), 18,.39, (.45,.72,1))
    light((-.5,-.14,.01), 2,.23, (.55,.4,1))
    bpy.ops.object.camera_add(location=(.65,-1.45,.82))
    cam = scene.camera = bpy.context.object
    point(cam)
    cam.data.type, cam.data.ortho_scale = 'ORTHO', .57
    bpy.ops.mesh.primitive_plane_add(size=10)
    plane = bpy.context.object
    mat = bpy.data.materials.new('Stage')
    mat.diffuse_color = (.032,.021,.105,1)
    plane.data.materials.append(mat)
    scene.world = bpy.data.worlds.new('Studio')
    scene.world.color = (.32,.34,.42)
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = int(os.getenv("KR_SPP", "48"))
    scene.cycles.max_bounces = 2
    scene.cycles.use_denoising = False
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    rest = ore.rotation_euler.to_matrix()
    for i, (axis, angle) in enumerate([('Z',0),('Z',90),('Z',180),('Z',270),('X',90),('X',180)]):
        ore.rotation_euler = (Matrix.Rotation(math.radians(angle),3,axis) @ rest).to_euler()
        bpy.context.view_layer.update()
        plane.location.z = min((ore.matrix_world @ v.co).z for v in ore.data.vertices)+.002
        for size in (int(os.getenv("KR_SIZE","640")) if i == 0 else 228, 26):
            scene.render.resolution_x = scene.render.resolution_y = size
            scene.render.filepath = str(out/f'ore-{i}-{size}.png')
            bpy.ops.render.render(write_still=True)
