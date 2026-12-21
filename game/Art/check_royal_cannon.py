"""blender -b --python-exit-code 1 -P game/Art/check_royal_cannon.py"""
import bpy,bmesh,math
arrivals=[]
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
  assert sum(o.name.startswith('RotorSeat') for o in objects)==8
  assert sum(o.name.startswith('RotorFin') for o in objects)==8
  assert len(points('ChuteRail'))>0
  assert abs(max(v.z for v in points('RotorSeat'))+5.27)<.001
  assert abs(max(v.z for v in points('Landing'))+2.85)<.001
  assert abs(max(-v.y for v in points('Landing'))-4.30)<.001
  assert abs(max(-v.y for v in points('RamBlade'))-2.52)<.001
  assert abs(max(v.z for v in points('TripleTable'))+4.13)<.001
  assert abs(max(v.x for v in points('TripleTable'))-1.04)<.001
  assert abs(max(v.x for v in points('SideWall'))+1.04)<.001
  for lane in range(3):
   prefix='Shoe%d'%lane
   assert len([o for o in objects if o.name.startswith(prefix)])==7
   target=5.40+(lane-1)*.62
   assert abs(-objects[prefix+'Blade'].location.y-target)<.001
   blade=max(v.x for v in points(prefix+'Blade'))
   assert abs(blade+.88)<.001 and blade+1.701<1.04
   plate=points(prefix+'Plate')
   assert all(abs(-v.y-target)<.30 for v in plate)
   assert abs(max(v.z for v in plate)+3.876)<.001
   assert max(v.x for v in points(prefix+'Line'))<-1.04
   for stroke in (0,.85,1.701):
    xs=[-1.21+stroke/2+v.co.x*(1+stroke/.58) for v in objects[prefix+'Plate'].data.vertices]
    assert abs(min(xs)+1.50)<.001
    assert abs(max(xs)-(blade+stroke-.04))<.001
    assert min(v.x for v in points(prefix+'Line'))+stroke>-1.65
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
  # Bound arrival jitter from actual ore heights and both extremes of rear support.
  verts=[(o.matrix_world@v.co)*.735 for o in objects if o.type=='MESH' for v in o.data.vertices]
  h=-min(v.z for v in verts)
  back=max(v.z for v in verts)
  r=.128+h
  a=.51*.27/r+6*.27**2
  vy=(.51+12*r*.27)*math.sin(a)
  air=(math.sqrt(vy**2+20*(1.255+r*math.cos(a)-back))-vy)/10
  t=math.sqrt((1.467-h)/5)
  classic=.1+t+(2.32-.24-1.04*t-.53*.08)/.51+.27+air
  for rear in (0,.18):
   speed=math.sqrt(1.85**2-4.4*(4.3-4.0185-rear))
   flight=math.sqrt((1.28+back-h)/5)
   # The third deck catches along Z, then ejects on X.
   start=-.88+2.1*.75+rear
   assert start<1.04 and 2.1**2>4.4*(1.04-start)
   arrivals.append(classic+1.2+(1.85-speed)/2.2+flight)
 for o in objects:
  if o.type!='MESH':continue
  for m in o.data.materials:assert '["'+m.name+'"]' in palette,m.name
  bm=bmesh.new();bm.from_mesh(o.data)
  assert all(e.is_manifold and e.is_contiguous for e in bm.edges),o.name
  assert all(f.calc_area()>1e-11 for f in bm.faces),o.name
  bm.free()
 print('PASS',name,sum(len(o.data.loop_triangles) for o in objects if o.type=='MESH'))

gap=2.45+min(arrivals)-max(arrivals)
print('Triple arrival interval >=',gap)
assert gap>2.30
