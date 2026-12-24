"""Uso: python run.py paris [peça]  (dentro de um Python com bpy). Grava PNGs em $SAIDA."""
import importlib
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
out = Path(os.environ.get('SAIDA', '.'))
name, parts = sys.argv[1], sys.argv[2:] or ['monument', 'frame']
place = importlib.import_module(name.replace('-', '_'))
for part in parts:
    start = time.time()
    getattr(place, part)(out / f'{name}-{part}.png')
    print(name, part, f'{time.time() - start:.0f}s', flush=True)
