"""Owner sets local preview money without clearing the outcome choice or progression."""
import os
from playwright.sync_api import sync_playwright
from helpers.daily_reward import collect_daily
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844});errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(BASE+'/circus');page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
 for value,expected in [('1.000,00',1000),('100.000',100000)]:
  page.evaluate('KingRicoPreviewPicker()');page.locator('#kr-preview-balance').fill(value)
  page.get_by_role('button',name='APLICAR SALDO').click();page.wait_for_function('KingRicoCloud.player.balance=='+str(expected))
  assert 'Saldo aplicado' in page.locator('#kr-preview-picker output').inner_text()
  page.get_by_role('button',name='FECHAR',exact=True).click()
  assert page.evaluate('__fc.state.balance')==expected
 page.reload();page.wait_for_function('window.__fc?._parkHook&&KingRicoCloud.player')
 assert page.evaluate('KingRicoCloud.player.balance')==100000
 assert not errors,errors
 print('Preview balance 1,000 / 100,000, live HUD and reload: PASS')
 b.close()
