"""Package the pose editor as one self-contained HTML; stdlib only, no art edits."""
import argparse,base64,hashlib,json,os
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
p=argparse.ArgumentParser();p.add_argument('--output',default='work/king-rico-2d-demo.html');args=p.parse_args()
folder=ROOT/'art-source/king-rico/rig2d'
manifest=json.loads((ROOT/'docs/personagens/king-rico/manifest.json').read_text())
source=ROOT/manifest['approvedImage']['path']
sha=hashlib.sha256(source.read_bytes()).hexdigest();assert sha==manifest['approvedImage']['sha256']
html=(folder/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">','<style>'+(folder/'style.css').read_text()+'</style>')
rig=(folder/'rig.js').read_text().replace('export class KingRico2D','class KingRico2D').replace('export const rigDefinition','const rigDefinition')
editor=(folder/'editor.js').read_text().replace("import {KingRico2D,rigDefinition} from './rig.js';",'')
assert "const SOURCE_SHA='"+sha+"';" in editor
editor=editor.replace("'approved-master-v2.png'","'data:image/png;base64,"+base64.b64encode(source.read_bytes()).decode()+"'")
html=html.replace('<script type="module" src="editor.js"></script>','<script type="module">'+rig+'\n'+editor+'</script>')
revision=os.environ.get('GITHUB_SHA') or ('local-'+hashlib.sha256((rig+editor).encode()).hexdigest()[:12])
html=html.replace('</head>','<meta name="king-rico-studio-revision" content="'+revision+'"></head>')
out=ROOT/args.output;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(html)
print(out.relative_to(ROOT),out.stat().st_size,'bytes; source SHA-256 preserved')
