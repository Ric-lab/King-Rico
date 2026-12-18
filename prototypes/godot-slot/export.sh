#!/bin/bash
set -eu
cd "$(dirname "$0")"
# Retain the art and optical sizes shared by all nine positions.
python3 - <<'PY'
import re,shutil,pathlib
root=pathlib.Path('../..')
art=pathlib.Path('src/art')
art.mkdir(exist_ok=True)
data={}
for line in (root/'ui/park/reel-symbols.css').read_text().splitlines():
 if '--reel-art:url' not in line: continue
 key,path,x,y=re.search(r'symbol="(\d+)".*?url\(\'/(.*?)\'\);--reel-size:([\d.]+)% ([\d.]+)%',line).groups()
 if not path.endswith('symbols-v7.webp') or key=='0': shutil.copyfile(root/path,art/(key+'.bin'))
 data[int(key)]=float(y)/100
pathlib.Path('src/symbols.gd').write_text('extends RefCounted\nconst SIZES = '+str(data)+'\n')
PY
cd src
godot --headless --editor --import
godot --headless --export-pack Web ../web/index.pck
