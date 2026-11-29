"""Package approved-character derived drawings; no recoloring or painted edits.

Fixed cell registration preserves the source scale (never fit each expression's
bounds independently). Original sheets and hashes let every colleague reproduce.
"""
from pathlib import Path
import hashlib
import json
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / 'art-source/king-rico/poses-v3'
OUT = ROOT / 'assets/king-rico/violet-v3'
OUT.mkdir(parents=True, exist_ok=True)
SHEETS = {
    'reactions.png': ['master', 'blink', 'wink', 'look', 'happy', 'sad'],
    'jump.png': ['surprised', 'crouch2', 'cheerRise', 'cheer', 'cheerFall', 'land'],
}
for source, names in SHEETS.items():
    sheet = Image.open(SRC / source).convert('RGBA')
    assert sheet.size == (1536, 1024), sheet.size
    for i, name in enumerate(names):
        x, y = (i % 3) * 512, (i // 3) * 512
        # Transparent sprites remain 512x512; no unneeded 1024px phone textures.
        sheet.crop((x, y, x + 512, y + 512)).save(
            OUT / (name + '.webp'), 'WEBP', quality=92, method=6)
pilot = Image.open(SRC / 'pilot.png').convert('RGBA')
pilot.thumbnail((512, 512), Image.Resampling.LANCZOS)
canvas = Image.new('RGBA', (512, 512))
canvas.alpha_composite(pilot, ((512-pilot.width)//2, 512-pilot.height))
canvas.save(OUT / 'pilotSide.webp', 'WEBP', quality=92, method=6)
manifest = {
    'reference': 'art-source/king-rico/reference-violet-v3/turnaround-three-views-profile-tusk.png',
    'referenceStatus': 'owner accepted 29/11/2026: E é esse cara msm kk',
    'animationStatus': 'derived drawings for game motion review, not independent approved masters',
    'method': 'drawn keys, fixed 512px cell registration, opaque pose dissolve; no generated runtime frames',
    'sheets': SHEETS,
    'sha256': {str(f.relative_to(ROOT)): hashlib.sha256(f.read_bytes()).hexdigest()
               for f in [ROOT/'art-source/king-rico/reference-violet-v3/turnaround-three-views-profile-tusk.png',
                         *sorted(SRC.glob('*.png')), *sorted(OUT.glob('*.webp'))]},
}
(SRC / 'manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(f'13 poses: {sum(f.stat().st_size for f in OUT.glob("*.webp")) / 1024:.0f} KiB total')
