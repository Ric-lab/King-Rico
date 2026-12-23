"""Verify the approved reference bytes/pixels/palette, without modifying anything.

Usage: python docs/personagens/king-rico/verify-master.py
Requires Pillow. This checks the source, NOT the identity of a newly generated pose.
"""
import hashlib
import importlib.util
import json
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

def require(condition, message):
    if not condition:
        raise SystemExit('FAIL: ' + message)

def main():
    manifest = json.loads((HERE / 'manifest.json').read_text())
    approved = manifest['approvedImage']
    require(approved['ownerApproved'] and approved['available'], 'reference is not approved/available')
    source = ROOT / approved['path']
    require(hashlib.sha256(source.read_bytes()).hexdigest() == approved['sha256'], 'PNG bytes changed; do not silently relock')
    with Image.open(source) as im:
        require(im.mode == approved['mode'], 'pixel format changed')
        require(list(im.size) == approved['size'], 'dimensions changed')
        require(hashlib.sha256(im.tobytes()).hexdigest() == approved['pixelSha256'], 'pixel content changed')
        require(im.getchannel('A').getextrema()[0] == 0, 'transparency missing')
    spec = importlib.util.spec_from_file_location('palette_reader', HERE / 'sample-palette.py')
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    expected = json.loads((HERE / 'palette.json').read_text())
    require(reader.sample() == expected, 'palette/source mismatch')
    print('PASS: approved PNG bytes, pixels, dimensions, alpha and measured palette unchanged.')
    print('Scope: source identity only; new poses still require visual review of one shared model/rig.')

if __name__ == '__main__':
    main()
