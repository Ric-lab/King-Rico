"""Real trusted Android-like touch requests Chromium fullscreen, once per page."""
import os
from playwright.sync_api import sync_playwright
from helpers.daily_reward import collect_daily
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
UA='Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 c=b.new_context(viewport={'width':390,'height':844},has_touch=True,is_mobile=True,user_agent=UA)
 c.add_init_script('''(()=>{const native=Element.prototype.requestFullscreen;window.fullscreenRequests=[];Element.prototype.requestFullscreen=function(options){fullscreenRequests.push({hide:options?.navigationUI,trusted:navigator.userActivation.isActive});return native.call(this,options)}})()''')
 page=c.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(BASE+'/circus?demo=off');page.wait_for_function('window.__fc?._parkHook&&!document.querySelector("#kr-boot-screen")');collect_daily(page)
 assert page.evaluate('!document.fullscreenElement&&KingRicoApp.snapshot().canInstall===true')
 # Menu click doesn't use activation or enter full screen automatically.
 page.get_by_role('button',name='Abrir menu',exact=True).click()
 assert page.evaluate('fullscreenRequests.length')==0
 page.get_by_role('button',name='Fechar menu',exact=True).click()
 page.locator('[data-spin-btn]').click()
 page.wait_for_function('!!document.fullscreenElement')
 assert page.evaluate('fullscreenRequests.length===1&&fullscreenRequests[0].hide==="hide"&&fullscreenRequests[0].trusted')
 assert page.evaluate('KingRicoApp.snapshot().installed') is False
 # Exiting is respected, including the next trusted click inside the game.
 page.evaluate('document.exitFullscreen()');page.wait_for_function('!document.fullscreenElement')
 page.evaluate('''()=>{const button=document.createElement('button');button.id='fullscreen-qa';button.textContent='QA';button.style='position:absolute;top:0;left:0;z-index:999';document.querySelector('.park-circus-stage').append(button)}''')
 page.locator('#fullscreen-qa').click();assert page.evaluate('fullscreenRequests.length')==1
 page.evaluate('document.querySelector("#fullscreen-qa").remove()')
 # Escolhas (dono, 26/12): a tela cheia mora na mesma aba dos resultados. Entra, sai e fecha a aba e o menu.
 page.wait_for_function('!__fc.state.spinning&&!__fc.cloudBusy()&&!__fc.state.balPending',timeout=25000)
 for label,on in [('Tela cheia','true'),('Sair da tela cheia','false')]:
  page.get_by_role('button',name='Abrir menu',exact=True).click();page.get_by_role('dialog').get_by_role('button',name='Escolhas',exact=True).click()
  assert page.locator('.kr-menu-dialog').count()==0
  page.locator('#kr-preview-picker').get_by_role('button',name=label,exact=True).click()
  page.wait_for_function('on=>!!document.fullscreenElement===on&&!document.querySelector("#kr-preview-picker")',arg=on=='true')
 # Aparelho que não deixa a página abrir em tela cheia: a aba fica aberta e mostra o caminho.
 page.evaluate('Object.defineProperty(document,"fullscreenEnabled",{value:false,configurable:true});Object.defineProperty(document,"webkitFullscreenEnabled",{value:false,configurable:true});KingRicoPreviewPicker()')
 page.locator('#kr-preview-picker .tela').click();page.wait_for_function('document.querySelector("#kr-preview-picker .aviso")?.textContent.includes("tela inicial")')
 page.get_by_role('button',name='FECHAR',exact=True).click()
 manifest=page.evaluate('async()=>await(await fetch(document.querySelector("link[rel=manifest]").href)).json()')
 assert manifest['display']=='fullscreen' and manifest['display_override']==['fullscreen','standalone']
 assert not errors,errors
 c.close();b.close()
print('Real browser: trusted mobile game click -> native fullscreen with hidden navigation UI; exit respected; manifest fullscreen: PASS')
