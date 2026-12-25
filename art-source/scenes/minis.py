"""Miniaturas do botão de fundo: fotografam o próprio cenário do jogo, com as peças que se mexem.

Refez um cenário? Dê número novo à arte e à miniatura (o teste `places.test.mjs` cobra o par) e rode de novo.
Uso: servir a prévia pronta (`npm run build:preview` e um servidor em dist/) e
     KING_RICO_TEST_URL=http://127.0.0.1:4311 KING_RICO_CHROMIUM=... python3 art-source/scenes/minis.py
"""
import io
import json
import os
import re
import sys
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / 'tests'))
from helpers.daily_reward import collect_daily  # noqa: E402

# Meio do recorte de cada lugar, em pixels da tela de 390 × 844: o monumento fica no centro da miniatura.
MIDDLE = {'circus': 268, 'egypt': 262, 'paris': 283, 'new-york': 285, 'fuji': 232, 'great-wall': 285, 'taj-mahal': 252, 'london': 292, 'moscow': 262}
SIDE, SIZE = 186, 240

places = dict(re.findall(r"id:'([\w-]+)'.*?mini:'/([^']+)'", (ROOT / 'prototypes/circus-preview/places.mjs').read_text('utf8')))
with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM'), args=['--no-sandbox'])
    for place, file in places.items():
        page = browser.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
        page.add_init_script(f'localStorage.setItem("kingRico.fundo.v1",{json.dumps(place)})')
        page.goto(os.environ['KING_RICO_TEST_URL'] + '/circus?demo=off')
        page.wait_for_function('!!window.__fc?._parkHook')
        collect_daily(page)
        page.add_style_tag(content='body *{visibility:hidden!important}.park-circus-ambient,.park-circus-ambient *{visibility:visible!important}')
        page.wait_for_function('p=>document.querySelector(".kr-life")?.dataset.life===p', arg=place)
        page.wait_for_timeout(2600 if place == 'new-york' else 900)          # em Nova York, espera um fogo abrir
        left = min(390 - SIDE, MIDDLE[place] - SIDE / 2)
        shot = page.screenshot(clip={'x': left, 'y': 0, 'width': SIDE, 'height': SIDE})
        Image.open(io.BytesIO(shot)).convert('RGB').resize((SIZE, SIZE), Image.LANCZOS).save(ROOT / file, 'WEBP', quality=82, method=6)
        print(place, (ROOT / file).stat().st_size // 1024, 'KB')
        page.close()
    browser.close()
