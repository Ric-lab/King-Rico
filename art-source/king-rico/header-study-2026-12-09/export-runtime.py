"""Repackage the approved sources; no repainting or regeneration."""
from pathlib import Path
from PIL import Image
import hashlib,json
root=Path(__file__).resolve().parents[3]
source=Path(__file__).parent
rows=[]
for name,target,width in [('sky-clouds-left-center.png','left-center.webp',1280),('sky-cloud-center-refined.png','central.webp',1280),('sky-clean-top.png','sky-clean.webp',941)]:
 im=Image.open(source/name).convert('RGBA');im.thumbnail((width,4096))
 out=root/'assets/circus/cloud-win'/target;out.parent.mkdir(parents=True,exist_ok=True)
 im.save(out,'WEBP',quality=92,method=6)
 rows.append({'source':name,'output':str(out.relative_to(root)),'size':list(im.size),'sourceSha256':hashlib.sha256((source/name).read_bytes()).hexdigest(),'outputSha256':hashlib.sha256(out.read_bytes()).hexdigest()})
(source/'runtime-manifest.json').write_text(json.dumps(rows,indent=2)+'\n')
