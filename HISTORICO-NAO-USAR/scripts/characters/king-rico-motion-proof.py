"""Render a small motion proof from the saved studio; never saves scene changes.

blender -b art-source/king-rico/studio/king-rico-clay-inspection.blend -t 4 \
  --python scripts/characters/king-rico-motion-proof.py
Requires ffmpeg to encode MP4. Frames remain under ignored work/.
"""
import json
import subprocess
from pathlib import Path
import bpy

root = Path(__file__).resolve().parents[2]
scene = bpy.context.scene
motion = bpy.data.objects['CTRL_CharacterMotion']
cape = bpy.data.objects['Cape_Cloth']
head = bpy.data.objects['SOCKET_Head_Provisional']
hand = bpy.data.objects['SOCKET_LeftHand_Provisional']
studs = [o for o in scene.objects if o.name.startswith('Scepter_GreenStud_')]
assert len(studs) == 9
assert head.parent == motion and hand.parent == motion
assert cape.parent.name == 'SOCKET_Cape_Shoulders'
assert bpy.data.objects['Crown_Shell'].parent == head
assert bpy.data.objects['Scepter_Orb'].parent == hand
scene.frame_set(1)
base = motion.location.z
scene.frame_set(14)
assert abs(motion.location.z - base - .16) < 1e-5
assert abs(cape.data.shape_keys.key_blocks['Cape_Sway'].value - .8) < 1e-5
scene.frame_set(30)
assert abs(motion.location.z - base) < 1e-5
assert abs(cape.data.shape_keys.key_blocks['Cape_Sway'].value) < 1e-5

scene.render.resolution_x = scene.render.resolution_y = 256
scene.cycles.samples = 12
scene.cycles.use_denoising = False
scene.camera = bpy.data.objects['Camera_three-quarter']
folder = root / 'work/king-rico-motion-proof'
folder.mkdir(parents=True, exist_ok=True)
for i, frame in enumerate(range(1, 31, 2)):
    scene.frame_set(frame)
    scene.render.filepath = str(folder / f'{i:03d}.png')
    bpy.ops.render.render(write_still=True)
target = root / 'art-source/king-rico/studio/accessory-motion-proof.mp4'
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', '15',
                '-i', str(folder / '%03d.png'), '-c:v', 'libx264', '-pix_fmt',
                'yuv420p', '-crf', '23', '-movflags', '+faststart', str(target)], check=True)
report = {'status': 'PASS', 'accessoryParenting': True, 'capeShapeKeyMotion': True,
          'loopEndpointsVerified': True, 'greenStudCount': 9,
          'video': str(target.relative_to(root)), 'width': 256, 'height': 256,
          'fps': 15, 'frames': 15, 'bytes': target.stat().st_size,
          'limitation': 'Rigid body hop + cape shape-key proof; NOT final skeletal animation or final character geometry.'}
(target.parent / 'motion-report.json').write_text(json.dumps(report, indent=2) + '\n')
print('KING_RICO_MOTION_PROOF_PASS', json.dumps(report))
