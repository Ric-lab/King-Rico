"""Package fixed512px cells from the generated leaning pose sheet. No painted edits."""
from pathlib import Path
from PIL import Image
import hashlib,json
root=Path(__file__).resolve().parents[2]
source=root/'art-source/king-rico/leaning-v4/reactions.png'
out=root/'assets/king-rico/leaning-v4';out.mkdir(parents=True,exist_ok=True)
names=['master','blink','wink','look','happy','sad']
sheet=Image.open(source).convert('RGBA');assert sheet.size==(1536,1024)
for i,name in enumerate(names):
 x,y=(i%3)*512,(i//3)*512
 sheet.crop((x,y,x+512,y+512)).save(out/(name+'.webp'),'WEBP',quality=92,method=6)
manifest={'reference':'assets/king-rico/violet-v3/master.webp','status':'new owner-requested three-quarter leaning pose, preview candidate','source':str(source.relative_to(root)),'method':'image generation from approved reference; fixed512px cell export, no recoloring','names':names,'supportLineY':310,'standingCelebrations':'existing violet-v3 surprise/jump/landing/pilot frames preserved','sha256':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [root/'assets/king-rico/violet-v3/master.webp',source,*sorted(out.glob('*.webp'))]}}
(source.parent/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
print('Exported6 leaning expressions:',sum(p.stat().st_size for p in out.glob('*.webp')),'bytes')
