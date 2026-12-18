"""One real trio, one deposit and one jingle; permanent King/cloud throughout."""
import os
from playwright.sync_api import sync_playwright
from helpers.daily_reward import collect_daily
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844});errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(BASE+'/circus');page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
 page.evaluate('KingRicoPreviewPicker()');picker=page.locator('#kr-preview-picker')
 assert not picker.get_by_role('button',name='Controle',exact=True).count()
 picker.get_by_role('button',name='Trinca de roletas',exact=True).click()
 cloud=page.evaluate('getComputedStyle(document.querySelector(".park-circus-stage"),"::after").backgroundImage')
 page.evaluate('''()=>{const f=__fc,n=f.sfxDance.bind(f);f._testWheelSounds=0;f.sfxDance=()=>{f._testWheelSounds++;return n();};
  f._testArrival=[];f._testLanding=[];
  for(const [name,wanted]of [['bell',[1760,.4,.07,.04]],['pluck',[880,.06,.25]]]){const original=f[name].bind(f);f[name]=(...args)=>{if(JSON.stringify(args)===JSON.stringify(wanted))f._testArrival.push({name,args,at:performance.now()});return original(...args);};}
  const hap=f.hap.bind(f);f.hap=(type,...args)=>{if(type==='basketIn')f._testLanding.push(performance.now());return hap(type,...args);};
 }''')
 page.locator('[data-spin-btn]').click();page.wait_for_function('__fc._dances?.length===1')
 assert page.locator('.park-mascot').is_visible()
 assert not page.locator('.park-win-presenter').count()
 assert page.evaluate('getComputedStyle(document.querySelector(".park-circus-stage"),"::after").backgroundImage')==cloud
 assert page.evaluate('__fc._cloudSpin.outcome.grid.filter(s=>s===11).length')==3,page.evaluate('({version:KingRicoCloud.slotVersion,outcome:__fc._cloudSpin.outcome})')
 assert page.evaluate('__fc._cloudSpin.outcome.res.peach.length')==1
 # Cada roleta gira na própria casa: duas cópias laterais paradas no lugar, sem viajar ao centro.
 assert page.evaluate('''()=>{const c=[...document.querySelectorAll('[data-wheel-spin-cell]')];return c.length===2&&c.every(n=>n.getAnimations().every(a=>a.effect.getKeyframes().every(k=>!String(k.transform).includes('translate'))))}''')
 assert page.evaluate('__fc._testWheelSounds')==1
 page.screenshot(path='work/preview-wheel-trio.png')
 page.wait_for_function('!__fc.cloudBusy()&&!__fc.state.balPending',timeout=25000)
 assert page.evaluate('KingRicoCloud.player.peaches')==1
 assert page.evaluate('Array.from(document.querySelectorAll("[data-sym]")).every(n=>n.style.visibility!=="hidden")')
 assert page.locator('.park-mascot').is_visible()
 assert page.evaluate('__fc._testWheelSounds')==1
 # Same shield impact (bell + pluck), once and timed to the actual counter contact.
 arrival=page.evaluate('__fc._testArrival');landing=page.evaluate('__fc._testLanding')
 assert len(landing)==1 and [a['name'] for a in arrival]==['bell','pluck'],(arrival,landing)
 assert all(abs(a['at']-landing[0])<30 for a in arrival),(arrival,landing)
 assert page.evaluate('__fc._ac.state')=='running'
 # Collection must not deselect only the centre when its flight lands.
 pulses=page.evaluate('''()=>__fc._cloudSpin.outcome.wheelLines.flatMap(li=>[[0,1,2],[3,4,5],[6,7,8],[0,4,8],[2,4,6],[0,3,6],[1,4,7],[2,5,8]][li]).map(i=>{const n=document.querySelector('[data-sym="'+i+'"]'),a=n.getAnimations().find(a=>a.animationName==='fcBeat');return {cell:i,selected:__fc.state.winCells.includes(i),name:getComputedStyle(n).animationName,running:a?.playState,time:a?.currentTime};})''')
 assert len(pulses)==3 and all(p['selected'] and p['name']=='fcBeat' and p['running']=='running' for p in pulses),pulses
 assert max(p['time'] for p in pulses)-min(p['time'] for p in pulses)<50,pulses
 page.screenshot(path='work/preview-wheel-trio-after-flight.png')
 assert not errors,errors
 print('Real wheel trio + one credit + unified sound + permanent King/cloud: PASS')
 b.close()
