"""Self-contained fixed-art face editor; sources live outside game assets."""
from pathlib import Path
import argparse,base64,hashlib,json,os
ROOT=Path(__file__).resolve().parents[2]
FOLDER=ROOT/'art-source/king-rico/face-position'
p=argparse.ArgumentParser();p.add_argument('--output',default='work/king-rico-face.html');args=p.parse_args()
manifest=json.loads((FOLDER/'manifest.json').read_text())
def embed(key):
 entry=manifest[key];path=ROOT/entry['path'];assert hashlib.sha256(path.read_bytes()).hexdigest()==entry['sha256'],f'Source changed: {path}'
 return 'data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()
config={'sourceURL':embed('source'),'cleanURL':embed('cleanPlate'),'sourceSha256':manifest['source']['sha256'],'sourcePath':manifest['source']['path'],'cleanPlateSha256':manifest['cleanPlate']['sha256']}
js=(FOLDER/'editor.js').read_text();css=(FOLDER/'style.css').read_text()
html=(FOLDER/'index.html').read_text().replace('<link rel="stylesheet" href="style.css">','<style>'+css+'</style>')
html=html.replace('<script src="editor.js"></script>','<script>window.KING_FACE_CONFIG='+json.dumps(config)+';</script><script>'+js+'</script>')
revision=os.environ.get('GITHUB_SHA') or 'local-'+hashlib.sha256((js+css).encode()).hexdigest()[:12]
html=html.replace('</head>','<meta name="king-rico-face-editor-revision" content="'+revision+'"></head>')
out=ROOT/args.output;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(html);print(out.relative_to(ROOT),out.stat().st_size,'bytes')
