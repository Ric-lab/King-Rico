"""Package an offline HTML demo. No image editing or external dependencies."""
import base64,hashlib,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
folder=ROOT/'art-source/king-rico/rig2d'
manifest=json.loads((ROOT/'docs/personagens/king-rico/manifest.json').read_text())
source=ROOT/manifest['approvedImage']['path']
assert hashlib.sha256(source.read_bytes()).hexdigest()==manifest['approvedImage']['sha256']
def data(p):return 'data:image/png;base64,'+base64.b64encode(p.read_bytes()).decode()
html=(folder/'index.html').read_text()
html=html.replace('<link rel="stylesheet" href="style.css">','<style>'+(folder/'style.css').read_text()+'</style>')
js=(folder/'rig.js').read_text().replace('export class KingRico2D','class KingRico2D').replace('export const rigDefinition','const rigDefinition')
html=html.replace("import {KingRico2D} from './rig.js';",js)
html=html.replace("approved:'approved-master-v2.png'","approved:'"+data(source)+"'").replace('../../../assets/king-rico/model-sheet/approved-front-v1.png',data(ROOT/'assets/king-rico/model-sheet/approved-front-v1.png'))
out=ROOT/'work/king-rico-2d-demo.html';out.parent.mkdir(exist_ok=True);out.write_text(html)
print(str(out),out.stat().st_size,'bytes; source SHA-256 preserved')
