"""Rebuild the clay inspection studio without changing game assets.

blender -b -t 4 --python scripts/characters/king-rico-studio.py -- --render
The legacy mesh is an inspection candidate, NOT the approved new character/rig.
"""
import argparse
import hashlib
import json
import math
import importlib.util
import sys
from pathlib import Path
import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parents[2]
args = argparse.ArgumentParser()
args.add_argument('--render', action='store_true')
args.add_argument('--resolution', type=int, default=640)
args.add_argument('--source', default='assets/models/king-rico.glb')
args.add_argument('--output', default='art-source/king-rico/studio')
opt = args.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else [])
out = ROOT / opt.output
out.mkdir(parents=True, exist_ok=True)
source = ROOT / opt.source
reference_manifest = json.loads((ROOT / 'docs/personagens/king-rico/manifest.json').read_text())
reference = ROOT / reference_manifest['approvedImage']['path']
assert hashlib.sha256(reference.read_bytes()).hexdigest() == reference_manifest['approvedImage']['sha256']
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = 48
scene.cycles.use_denoising = False
scene.render.resolution_x = opt.resolution
scene.render.resolution_y = opt.resolution
scene.render.resolution_percentage = 100
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_mode = 'RGBA'
scene.render.film_transparent = False
scene.render.fps = 30
scene.cycles.seed = 11
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'Medium High Contrast'
scene.view_settings.exposure = 0
scene.view_settings.gamma = 1
world = bpy.data.worlds.new('StudioNeutralWorld')
world.use_nodes = True
world.node_tree.nodes['Background'].inputs['Color'].default_value = (.34, .34, .34, 1)
world.node_tree.nodes['Background'].inputs['Strength'].default_value = .45
scene.world = world

bpy.ops.import_scene.gltf(filepath=str(source))
meshes = [o for o in scene.objects if o.type == 'MESH']
points = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
low = Vector(tuple(min(p[i] for p in points) for i in range(3)))
high = Vector(tuple(max(p[i] for p in points) for i in range(3)))
height = high.z - low.z
center = (high + low) / 2
scale = 2 / height
# Apply a single world-space normalization; preserve existing relative transforms.
root = bpy.data.objects.new('LegacyCandidate_NOT_APPROVED', None)
scene.collection.objects.link(root)
for o in list(scene.objects):
    if o != root and o.parent is None:
        o.parent = root
root.scale = (scale,) * 3
root.location = (-center.x * scale, -center.y * scale, -low.z * scale)

clay = bpy.data.materials.new('MAT_Clay_Neutral')
clay.use_nodes = True
bsdf = clay.node_tree.nodes.get('Principled BSDF')
bsdf.inputs['Base Color'].default_value = (.42, .42, .42, 1)
bsdf.inputs['Roughness'].default_value = .72
bsdf.inputs['Metallic'].default_value = 0
for o in meshes:
    o.data.materials.clear()
    o.data.materials.append(clay)
    for p in o.data.polygons:
        p.material_index = 0
        p.use_smooth = True

spec = importlib.util.spec_from_file_location('king_accessories', ROOT / 'scripts/characters/king-rico-accessories.py')
accessory_module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(accessory_module)
accessories = accessory_module.build_accessories(scene, root, clay)

def point_at(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()

for name, location, energy, size in [
    ('Key', (-3, -4, 5), 430, 4),
    ('Fill', (3, -2, 3), 220, 4),
    ('Rim', (1, 3, 4), 320, 3),
]:
    light = bpy.data.lights.new(name, 'AREA')
    light.energy, light.shape, light.size = energy, 'DISK', size
    obj = bpy.data.objects.new(name, light)
    scene.collection.objects.link(obj)
    obj.location = location
    point_at(obj, (0, 0, 1))

cameras = {}
for name, position in {
    'front': (0, -6, 1.15), 'three-quarter': (3.5, -6, 1.65),
    'side': (6, 0, 1.15), 'back': (0, 6, 1.15),
}.items():
    cam = bpy.data.cameras.new('Camera_' + name)
    cam.type = 'ORTHO'
    cam.ortho_scale = 2.85
    obj = bpy.data.objects.new('Camera_' + name, cam)
    scene.collection.objects.link(obj)
    obj.location = position
    point_at(obj, (0, 0, 1.15))
    cameras[name] = obj

# Reference is editable in the viewport, excluded from final clay renders.
ref_obj = bpy.data.objects.new('ApprovedReference_FRONT', None)
scene.collection.objects.link(ref_obj)
ref_obj.empty_display_type = 'IMAGE'
ref_obj.data = bpy.data.images.load(str(reference))
ref_obj.data.pack()
ref_obj.location = (2.6, 0, 1)
ref_obj.rotation_euler = (math.pi / 2, 0, 0)
ref_obj.empty_display_size = 2
ref_obj['source_sha256'] = reference_manifest['approvedImage']['sha256']
scene['status'] = 'LEGACY_GEOMETRY_INSPECTION_ONLY_NOT_NEW_MODEL_OR_RIG'
scene['source'] = opt.source
scene.camera = cameras['front']
report = {
    'status': scene['status'], 'blender': bpy.app.version_string,
    'source': opt.source, 'sourceSha256': hashlib.sha256(source.read_bytes()).hexdigest(),
    'referenceSha256': reference_manifest['approvedImage']['sha256'],
    'meshCount': len(meshes), 'vertices': sum(len(o.data.vertices) for o in meshes),
    'triangles': sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in meshes),
    'armatures': sum(o.type == 'ARMATURE' for o in scene.objects),
    'newRigCreated': False, 'approvedForNewCharacter': False,
    'accessories': accessories,
    'motionProofFrames': [1, 14, 22, 30],
    'render': {'engine': 'CYCLES', 'device': 'CPU', 'samples': 48,
               'resolution': opt.resolution, 'seed': 11, 'fps': 30,
               'colorManagement': 'Standard / Medium High Contrast'},
    'cameras': list(cameras),
}
(out / 'studio-report.json').write_text(json.dumps(report, indent=2) + '\n')
bpy.ops.wm.save_as_mainfile(filepath=str(out / 'king-rico-clay-inspection.blend'), compress=True)
if opt.render:
    for name, cam in cameras.items():
        scene.camera = cam
        scene.render.filepath = str(out / ('clay-' + name + '.png'))
        bpy.ops.render.render(write_still=True)
print('KING_RICO_STUDIO_OK', json.dumps(report))
