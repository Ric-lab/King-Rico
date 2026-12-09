"""Real preview: readable drawn reactions, event timing and interruptible state."""
import os
from playwright.sync_api import sync_playwright
from helpers.daily_reward import collect_daily
from helpers.circus import draws_for_grid
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844});errors=[];missing=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('response',lambda r:missing.append(r.url) if r.status>=400 and any(f'/{family}/' in r.url for family in ['violet-v3','leaning-v5']) else None)
 page.goto(BASE+'/circus?demo=off');page.wait_for_function('window.__fc?._parkHook&&!document.querySelector("#kr-boot-screen")')
 collect_daily(page)
 actor=page.locator('[data-king-player="violet-v3"]')
 assert actor.get_attribute('data-king-posture')=='leaning-v5'
 for pose in ['master','blink','wink','look','happy','sad']:
  assert '/leaning-v5/' in actor.locator(f'[data-f={pose}]').get_attribute('src')
 page.wait_for_function('Array.from(document.querySelectorAll("[data-king-player] img")).every(i=>i.complete&&i.naturalWidth)')
 page.evaluate('__fc.kingSet("idle")')
 actor.locator('[data-f="master"]').wait_for(state='attached')
 assert not page.locator('.park-mascot').is_visible(),'No mascot in the approved cloud composition'
 page.wait_for_timeout(150);page.screenshot(path='work/king-v3-idle.png')
 assert actor.get_attribute('data-king-pose')=='master'
 # Trigger a real paid preview spin with an ordinary 0.4x line, not an invented visual payout.
 page.evaluate('''draws=>{const native=window.fetch;window.fetch=async(u,o)=>{const d=o?.body&&JSON.parse(o.body);if(d?.action!=='spin'||!draws)return native(u,o);const values=draws;draws=null;const random=Math.random;let i=0;Math.random=()=>values[i++]??.99;try{return await native(u,o)}finally{Math.random=random}}}''',draws_for_grid([0,0,0,2,6,8,6,8,2]))
 page.locator('[data-spin-btn]').click()
 page.wait_for_function('document.querySelector("[data-king-player]").dataset.kingPose==="look"')
 assert page.evaluate('__fc.state.spinning')
 page.screenshot(path='work/king-v3-spin.png')
 page.wait_for_function('!__fc.state.spinning&&document.querySelector("[data-king-player]").dataset.kingReaction==="happy"')
 page.wait_for_timeout(180);page.screenshot(path='work/king-v3-win.png')
 page.wait_for_function('!__fc.isCeleb()&&!__fc.cloudBusy()',timeout=20000)
 # The same API as the villain scenes; no old payout timer may steal the state.
 page.evaluate('__fc.kingSet("surprise")');page.wait_for_timeout(3600)
 assert actor.get_attribute('data-king-pose')=='surprised'
 page.screenshot(path='work/king-v3-villain.png')
 page.evaluate('__fc.kingSet("sad")');page.wait_for_timeout(150)
 assert actor.get_attribute('data-king-pose')=='sad'
 page.evaluate('__fc.kingSet("root")');page.wait_for_timeout(600)
 assert actor.get_attribute('data-king-pose')=='look'
 page.evaluate('__fc.kingSet("idle")')
 # Sample the full blink cycle (no fake close-by-scaling-eye).
 seen=set();end=page.evaluate('performance.now()+14600')
 while page.evaluate('performance.now()')<end:
  seen.add(actor.get_attribute('data-king-pose'));page.wait_for_timeout(35)
 assert {'master','blink','wink'}<=seen,seen
 assert not missing,missing
 assert not errors,errors
 b.close()
print('King v3: real spin gaze, prize reveal, villain hold, interruption, two blinks + wink: PASS')
