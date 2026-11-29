"""Restored official drawings: real spin head movement and opaque visible poses."""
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
 page.on('response',lambda r:missing.append(r.url) if r.status>=400 and ('/fw6/' in r.url or 'king-pilot-side' in r.url) else None)
 page.goto(BASE+'/circus?demo=off');page.wait_for_function('window.__fc?._parkHook&&!document.querySelector("#kr-boot-screen")')
 collect_daily(page)
 actor=page.locator('[data-king-player="official-fw6"]')
 page.wait_for_function('Array.from(document.querySelectorAll("[data-king-player] [data-f]")).every(i=>i.complete&&i.naturalWidth)')
 page.evaluate('__fc.setState({turbo:false})')
 page.evaluate('''draws=>{const native=window.fetch;window.fetch=async(u,o)=>{const d=o?.body&&JSON.parse(o.body);if(d?.action!=='spin'||!draws)return native(u,o);const values=draws;draws=null;const random=Math.random;let i=0;Math.random=()=>values[i++]??.99;try{return await native(u,o)}finally{Math.random=random}}}''',draws_for_grid([0,2,6,8,6,0,2,8,2]))
 page.locator('[data-spin-btn]').click()
 page.wait_for_function('document.querySelector("[data-king-player]").dataset.kingPose==="hope"')
 assert page.evaluate('__fc.state.spinning')
 page.screenshot(path='work/king-official-hope.png')
 page.wait_for_function('document.querySelector("[data-king-player]").dataset.kingPose==="look"')
 assert actor.locator('[data-f="look"]').evaluate('e=>getComputedStyle(e).visibility')=='visible'
 page.wait_for_timeout(160);page.screenshot(path='work/king-official-look.png')
 page.wait_for_function('!__fc.state.spinning')
 page.wait_for_function('!__fc.cloudBusy()&&!__fc.isCeleb()',timeout=30000)
 page.evaluate('__fc.kingSet("idle")')
 seen=set();end=page.evaluate('performance.now()+4600')
 while page.evaluate('performance.now()')<end:
  seen.add(actor.get_attribute('data-king-pose'));page.wait_for_timeout(30)
 assert {'coinHold','coinToss','coinLook','coinLowerA'}<=seen,seen
 page.screenshot(path='work/king-official-idle.png')
 assert not errors,errors
 assert not missing,missing
 b.close()
print('Official King: original head movement and coin poses restored; frames rendered without errors: PASS')
