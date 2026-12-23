"""Two fixed cells; no repainting, recoloring or per-frame registration changes."""
from pathlib import Path
from PIL import Image
import hashlib,json
root=Path(__file__).resolve().parents[4]
source=Path(__file__).with_name('sheet.png');im=Image.open(source).convert('RGBA');w,h=im.size;assert w%2==0
items=[]
for i,name in enumerate(['open','closed']):
 box=(i*w//2,0,(i+1)*w//2,h);cell=im.crop(box);cell.thumbnail((1080,1080));out=root/'assets/king-rico/win-presenter/blink-v3'/(name+'.webp');out.parent.mkdir(parents=True,exist_ok=True);cell.save(out,'WEBP',quality=92,method=6)
 items.append({'name':name,'cell':list(box),'output':str(out.relative_to(root)),'size':list(cell.size),'sha256':hashlib.sha256(out.read_bytes()).hexdigest()})
source.with_name('manifest.json').write_text(json.dumps({'reference':'art-source/king-rico/win-presenter/happy-v2/holding-sign.png','sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'sheetSize':[w,h],'frames':items},indent=2)+'\n')
