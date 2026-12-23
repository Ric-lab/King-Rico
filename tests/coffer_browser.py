"""Three emeralds: one ball, one landing. The fifth opens the coffer; five shots pay once, also after a reload."""
from helpers.daily_reward import collect_daily
from helpers.circus import edit_save,pick,settled
from playwright.sync_api import sync_playwright
import os,json
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 for mode in ['no-preference','reduce']:
  page=b.new_context(viewport={'width':390,'height':844},reduced_motion=mode).new_page();errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  def ready():page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
  page.goto(BASE+'/circus?demo=off');ready()
  page.evaluate("""()=>{const f=__fc,hap=f.hap.bind(f);f._testLanding=[];f._testArrival=[];
   for(const [name,wanted]of [['bell',[1760,.4,.07,.04]],['pluck',[880,.06,.25]]]){const original=f[name].bind(f);f[name]=(...args)=>{if(JSON.stringify(args)===JSON.stringify(wanted))f._testArrival.push({name,at:performance.now()});return original(...args);};}
   f.hap=(type,...args)=>{if(type==='basketIn')f._testLanding.push(performance.now());return hap(type,...args);};}""")
  pick(page,'Trinca de balas');page.locator('[data-spin-btn]').click()
  page.wait_for_function('document.querySelectorAll(".kr-trio>.kr-orb").length===3',timeout=15000)
  assert page.evaluate('__fc._cloudSpin.outcome.grid.filter(s=>s===11).length')==3
  assert page.evaluate('__fc._cloudSpin.outcome.res.peach.length')==1
  assert page.locator('.park-mascot').is_visible()
  page.wait_for_timeout(300);page.screenshot(path=f'work/preview-shot-trio-{mode}.png')
  settled(page)
  assert page.evaluate('KingRicoCloud.player.peaches')==1
  # The counter is redrawn by a timer, a moment after the wallet.
  page.wait_for_function('document.querySelector(".park-key-count-wheel b").textContent==="1/5"',timeout=3000)
  # Same impact as the shield (bell + pluck), once and timed to the counter contact.
  arrival=page.evaluate('__fc._testArrival');landing=page.evaluate('__fc._testLanding')
  assert len(landing)==1 and [a['name'] for a in arrival]==['bell','pluck'],(arrival,landing)
  assert all(abs(a['at']-landing[0])<30 for a in arrival),(arrival,landing)
  assert page.evaluate('[...document.querySelectorAll("[data-sym]")].every(n=>n.style.visibility!=="hidden"&&n.dataset.reelSymbol!=="11")')
  # The fifth ball opens the coffer by itself.
  pick(page,'Completar 5 balas');page.locator('[data-spin-btn]').click()
  coffer=page.get_by_role('dialog',name='Quebra-cofre',exact=True);coffer.wait_for(timeout=30000)
  before=page.evaluate('KingRicoCloud.player.balance');base=page.evaluate('KingRicoPark.state.wheel.baseUnits')
  assert page.evaluate('KingRicoPark.state.wheel.shots')==0 and coffer.locator('.fracture[opacity="1"]').count()==0
  page.screenshot(path=f'work/preview-coffer-open-{mode}.png')
  fire=coffer.get_by_role('button',name='DISPARAR',exact=True)
  for shot in range(1,4):
   fire.click();page.wait_for_function('n=>document.querySelectorAll(".kr-cofre .fracture[opacity=\'1\']").length===n&&!document.querySelector(".kr-cofre button").disabled',arg=shot)
   assert page.evaluate('KingRicoCloud.player.balance')==before
  # Leaving in the middle keeps the three shots.
  page.reload();ready();coffer.wait_for(timeout=15000)
  assert page.evaluate('KingRicoPark.state.wheel.shots')==3 and coffer.locator('.fracture[opacity="1"]').count()==3
  before=page.evaluate('KingRicoCloud.player.balance')
  for shot in (4,5):
   fire.click();page.wait_for_function('n=>KingRicoPark.state.wheel.shots===n&&!document.querySelector(".kr-cofre button").disabled',arg=shot)
  receive=coffer.get_by_role('button',name='RECEBER',exact=True);receive.wait_for()
  prize=page.evaluate('KingRicoPark.state.wheel.result');assert prize['extraUnits']==base*prize['multiplier'] and prize['multiplier'] in [2,4,6,8,10],prize
  assert abs(page.evaluate('KingRicoCloud.player.balance')-before-prize['extraUnits']/100)<.001
  page.wait_for_timeout(300);page.screenshot(path=f'work/preview-coffer-prize-{mode}.png')
  paid=page.evaluate('KingRicoCloud.player.balance');receive.click();coffer.wait_for(state='detached')
  page.wait_for_function('v=>KingRicoPark.state.wheel===null&&Math.abs(__fc.balance()-v)<.001',arg=paid,timeout=15000)
  assert page.locator('.park-key-count-wheel b').text_content()=='0/5'
  # The machine is free again: a new spin costs one stake.
  edit_save(page,'p.balanceUnits=500000');page.reload();ready();settled(page)
  assert page.locator('.kr-cofre').count()==0
  assert not errors,errors
  print(json.dumps({'mode':mode,'oneLanding':True,'multiplier':prize['multiplier'],'resumedAfter':3}),flush=True)
  page.context.close()
 b.close()
