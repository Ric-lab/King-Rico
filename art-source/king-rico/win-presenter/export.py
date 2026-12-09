"""Deterministic packaging, no repainting or pose regeneration."""
from pathlib import Path
from PIL import Image
import hashlib,json
root=Path(__file__).resolve().parents[3]
source=Path(__file__).with_name('holding-sign.png');out=root/'assets/king-rico/win-presenter/holding-sign.webp'
im=Image.open(source).convert('RGBA');im.thumbnail((1024,1024));out.parent.mkdir(parents=True,exist_ok=True);im.save(out,'WEBP',quality=92,method=6)
source.with_name('manifest.json').write_text(json.dumps({'reference':'assets/king-rico/violet-v3/master.webp','source':str(source.relative_to(root)),'runtime':str(out.relative_to(root)),'dimensions':list(im.size),'status':'owner-requested prize presenter candidate in preview','sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'outputSha256':hashlib.sha256(out.read_bytes()).hexdigest()},indent=2)+'\n')
