"""blender -b --python-exit-code 1 -P game/Art/check_royal_cannon.py"""
import bpy,bmesh
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'Assets'
palette=(p/'Scripts/Factory/FactoryPalette.cs').read_text()
for name in ['RoyalCannon','OreConveyor','RawOre','RawOre02','RawOre03','RawOre04','RawOre05']:
 bpy.ops.wm.read_factory_settings(use_empty=True)
 bpy.ops.import_scene.fbx(filepath=str((p/'Models'/(name+'.fbx')).absolute()))
 objects=bpy.context.scene.objects
 if name=='RoyalCannon':
  assert {'Exit','RearAxis','SideAxis','TubeCrown','Chamber','Backdrop','Track'} <= set(objects.keys())
  assert abs((objects['Exit'].location-objects['RearAxis'].location).length-1)<.001
 elif name=='OreConveyor':
  assert len([o for o in objects if o.name.startswith('Tread')])==7
  assert len([o for o in objects if o.name.startswith('Drum')])==2
  assert len([o for o in objects if o.name.startswith('Ember')])==22
  def points(name):
   return [o.matrix_world@v.co for o in objects if o.name.startswith(name) for v in o.data.vertices]
  assert len([o for o in objects if o.name.startswith('Ram')])==13
  assert abs(max(v.z for v in points('Landing'))+2.85)<.001
  assert abs(max(-v.y for v in points('Landing'))-4.30)<.001
  assert abs(max(-v.y for v in points('RamBlade'))-2.52)<.001
  for side in (-1,1):
   assert abs(max(side*p.x for p in points('Guide'))-1.066)<.001
  for i in range(7):
   rib=points('Tread%02d'%i)
   tip=min(p.y for p in rib if abs(p.x)<.02)
   ends=min(p.y for p in rib if abs(p.x)>.86)
   assert ends-tip>.27
  top=max((o.matrix_world@v.co).z for o in objects if o.name.startswith('Tread') for v in o.data.vertices)
  assert abs(top+1.467)<.001
  assert abs(min(o.location.y for o in objects if o.name.startswith('Drum'))+2.32)<.001
 else:
  assert max(v.co.length for v in objects[0].data.vertices)*.735 < .18
  assert -min((o.matrix_world@v.co).z for o in objects if o.type=="MESH" for v in o.data.vertices)*.735 > .08
 for o in objects:
  if o.type!='MESH':continue
  for m in o.data.materials:assert '["'+m.name+'"]' in palette,m.name
  bm=bmesh.new();bm.from_mesh(o.data)
  assert all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  assert all(f.calc_area()>1e-11 for f in bm.faces),o.name
  bm.free()
 print('PASS',name,sum(len(o.data.loop_triangles) for o in objects if o.type=='MESH'))
