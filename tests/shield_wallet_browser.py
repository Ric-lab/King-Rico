"""V7 shield dock: actual account stock, readable phones and full-size long balances."""
from helpers.daily_reward import collect_daily
from helpers.circus import edit_save,veterano
from playwright.sync_api import sync_playwright
import json,os
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 for width,height in [(320,740),(375,812),(390,844),(412,915)]:
  page=b.new_page(viewport={'width':width,'height':height});errors=[]
  veterano(page)
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(BASE+'/circus?demo=off');page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
  edit_save(page,'park.cedros=3')
  page.reload();page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
  wallet=page.locator('.park-shield-wallet');wallet.wait_for()
  assert wallet.locator('[data-tickets]').text_content()=='3/5'
  assert wallet.locator('img').count()==5
  assert wallet.locator('img').evaluate_all("es=>es.every(n=>n.complete&&n.naturalWidth>0&&n.src.includes('shield-defense-blue-cross-v1.webp'))")
  assert wallet.locator('[data-shield-slot].is-filled').count()==3
  # Coluna do header saiu (dono, 21/11): estoque visível no contador redondo abaixo do −, que abre o modal.
  counter=page.locator('.park-key-count-shield');counter.wait_for()
  assert counter.locator('b').text_content()=='3/5'
  box=counter.bounding_box()
  for kind,step in [('shield','minus'),('wheel','plus')]:
   badge=page.locator('.park-key-count-'+kind).bounding_box()
   key=page.locator('.park-bet-'+step).bounding_box()
   # Hoje cada contador fica logo acima do seu botão, sem encostar nele.
   assert 0<key['y']-badge['y']-badge['height']<60,(badge,key)
   assert abs(badge['x']+badge['width']/2-key['x']-key['width']/2)<12,(badge,key)
   assert badge['width']>badge['height']>30,badge
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1')
  counter.click();page.get_by_role('dialog',name='Escudos de defesa',exact=True).wait_for()
  page.get_by_role('button',name='ENTENDI',exact=True).click()
  page.screenshot(path=f'work/shield-wallet-{width}.png')
  # A huge balance shrinks to fit: still readable, inside its pill and clear of the level badge.
  edit_save(page,'p.balanceUnits=10000000065')
  page.reload();page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
  page.wait_for_function('KingRicoCloud.player.balance>=100000000.65')
  page.wait_for_function('document.querySelector("[data-kr-wallet-value]").textContent==="100.000.000,65"')
  assert page.locator('[data-kr-wallet-value]').evaluate('n=>parseFloat(getComputedStyle(n).fontSize)')>=12
  value=page.locator('[data-kr-wallet-value]').bounding_box();pill=page.locator('.kr-hud-balance').first.bounding_box();level=page.locator('.kr-level b').bounding_box()
  assert pill['x']<value['x'] and value['x']+value['width']<=level['x'],(pill,value,level)
  assert counter.locator('b').text_content()=='3/5'
  assert not errors,errors
  print(json.dumps({'width':width,'stock':3,'layout':box,'longBalance':True,'errors':errors}),flush=True)
  page.close()
 b.close()
