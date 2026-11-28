"""Package approved-v2 derived drawings for the existing pose-to-pose player.

Only crops cells, resizes and aligns on transparent 1024px canvases. No paint,
color correction, generated anatomy or mesh deformation. Source sheets retained.
"""
from pathlib import Path
import hashlib,json,shutil
from PIL import Image

ROOT=Path(__file__).resolve().parents[2]
SOURCE=ROOT/'art-source/king-rico/poses-v2'
OUT=ROOT/'assets/king-rico/fw6' # compatibility path used by both players/boarding
MASTER=ROOT/'art-source/king-rico/rig2d/approved-master-v2.png'
SHA='a1f293d49232a87126776bc66463eae1f596dd35b312871b1ea83a1a6d0fe3be'
assert hashlib.sha256(MASTER.read_bytes()).hexdigest()==SHA
SHEETS={
 'happy-wave.png':['happy','happy2','waveIn','wave','wave2','waveOut'],
 'coin-root.png':['coinHold','coinToss','coinLook','coinLowerA','hope','look'],
 'jump.png':['crouch2','cheerRise','cheer','cheerFall','land','dance1'],
 'dance-reactions.png':['dance2','dance3','tapMid','tap','surprised','sad'],
}
# Existing names that are transitional holds reuse the nearest DRAWN key pose.
# No claim that these are 40 distinct new drawings; 24 front keys + one pilot.
ALIASES={
 'wave3':'waveIn','raise':'tapMid','startle':'surprised','sad2':'sad',
 'danceL':'dance3','tapRecover':'look','blink':'master','nail':'hope',
 'danceR2':'dance3','dance2b':'dance2','waveUp':'wave','waveDown':'wave2',
 'happyIn':'happy','sadIn':'sad','surpriseLand':'surprised',
 'coinLowerB':'coinLowerA','jugToss':'coinToss','jugCatch':'coinLook',
}
frames={}
for sheet,names in SHEETS.items():
 im=Image.open(SOURCE/sheet).convert('RGBA');assert im.size==(1536,1024)
 for i,name in enumerate(names):
  x=(i%3)*512;y=(i//3)*512
  cell=im.crop((x,y,x+512,y+512))
  # Sheets use the same physical character scale. Squat/apex stay shorter;
  # do NOT stretch every alpha bbox to match the standing silhouette.
  image=cell.resize((1065,1065),Image.Resampling.LANCZOS)
  canvas=Image.new('RGBA',(1024,1024));canvas.alpha_composite(image,(-42,16))
  frames[name]=canvas
master=Image.open(MASTER).convert('RGBA')
# The canonical PNG has transparent padding below the feet. Register its drawn
# foot line, not the file's bottom; otherwise neutral shrinks/sinks on pose swap.
master=master.crop((0,0,1189,1224))
master=master.resize((940,968),Image.Resampling.LANCZOS)
canvas=Image.new('RGBA',(1024,1024))
canvas.alpha_composite(master,(512-round(640*master.width/1189),994-master.height))
frames['master']=canvas
for alias,target in ALIASES.items():frames[alias]=frames[target]
assert set(p.stem for p in OUT.glob('*.webp'))==set(frames)
for name,im in frames.items():
 if name not in ALIASES:im.save(OUT/(name+'.webp'),'WEBP',quality=88,method=4)
for alias,target in ALIASES.items():shutil.copyfile(OUT/(target+'.webp'),OUT/(alias+'.webp'))
pilot=Image.open(SOURCE/'pilot.png').convert('RGBA')
pilot.thumbnail((1024,1024),Image.Resampling.LANCZOS)
pilot.save(ROOT/'assets/circus/king-pilot-side.webp','WEBP',quality=88,method=4)
report={'masterSha256':SHA,'stage':'preview-derived-poses-not-new-approved-master',
 'method':'full drawings + existing timed swaps / opaque dissolve / body transforms',
 'canvas':[1024,1024],'frontKeys':24,'pilotKeys':1,'aliases':ALIASES,'sheets':SHEETS,
 'inputs':{p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in SOURCE.glob('*.png')},
 'output':{n:hashlib.sha256((OUT/(n+'.webp')).read_bytes()).hexdigest() for n in frames}}
(SOURCE/'manifest.json').write_text(json.dumps(report,indent=2)+'\n')
print(f'Exported {len(frames)} compatibility frames from 24 drawings + master; pilot exported.')
