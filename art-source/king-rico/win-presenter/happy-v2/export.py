"""Package the original happy drawing; trim transparent margins only."""
from pathlib import Path
from PIL import Image
import hashlib,json
root=Path(__file__).resolve().parents[4]
source=Path(__file__).with_name('holding-sign.png');im=Image.open(source).convert('RGBA');bounds=im.getbbox();im=im.crop(bounds);im.thumbnail((1024,1024))
out=root/'assets/king-rico/win-presenter/happy-sign.webp';im.save(out,'WEBP',quality=92,method=6)
source.with_name('manifest.json').write_text(json.dumps({'reference':'art-source/king-rico/win-presenter/holding-sign.png','source':str(source.relative_to(root)),'runtime':str(out.relative_to(root)),'transparentCrop':list(bounds),'size':list(im.size),'sourceSha256':hashlib.sha256(source.read_bytes()).hexdigest(),'outputSha256':hashlib.sha256(out.read_bytes()).hexdigest()},indent=2)+'\n')
