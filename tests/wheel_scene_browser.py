"""Viewport portal and circular covers in both directions, including native fullscreen."""
import os,math
from playwright.sync_api import sync_playwright
from helpers.daily_reward import collect_daily
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
UA='Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Mobile Safari/537.36'
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 for width,height,mode,android in [(320,740,'no-preference',False),(390,844,'no-preference',True),(844,390,'reduce',False)]:
  context=b.new_context(viewport={'width':width,'height':height},reduced_motion=mode,**({'user_agent':UA,'has_touch':True,'is_mobile':True} if android else {}))
  page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.add_init_script('''(()=>{window.wheelQA={entry:0,returnCover:0,coveredSwap:false,landing:1e6};function sample(){const q=wheelQA,z=document.querySelector('.park-wheel-zoom'),n=document.querySelector('.park-flying-bonus-disc'),scene=document.querySelector('.park-wheel-scene');if(z){const r=z.getBoundingClientRect();q.entry=Math.max(q.entry,Math.min(r.width,r.height)/Math.hypot(innerWidth,innerHeight));}if(n){const r=n.getBoundingClientRect(),m=new DOMMatrix(getComputedStyle(n).transform),d=parseFloat(getComputedStyle(n,'::before').width)*Math.hypot(m.a,m.b),x=r.x+r.width/2,y=r.y+r.height/2,far=Math.hypot(Math.max(x,innerWidth-x),Math.max(y,innerHeight-y));q.returnCover=Math.max(q.returnCover,d/(2*far));if(d/(2*far)>1.1&&scene&&+getComputedStyle(scene).opacity<.05)q.coveredSwap=true;const target=document.querySelector('[data-park-prize]')?.getBoundingClientRect();if(target&&d<target.height*1.5)q.landing=Math.min(q.landing,Math.hypot(x-target.x-target.width/2,y-target.y-target.height/2));}requestAnimationFrame(sample)}requestAnimationFrame(sample)})()''')
  page.goto(BASE+'/circus?demo=off');page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
  page.evaluate('''()=>{const key='kingRico.parque.mobile-preview.v1',s=JSON.parse(localStorage.getItem(key)),id=crypto.randomUUID();s.park.spins=10;s.park.wheel={id,roundId:id,prizeVersion:3,baseUnits:1000,pockets:[10,2,4,2,6,4,2,8,4,2,6,4,2],result:{index:0,multiplier:10,winUnits:10000,extraUnits:9000}};localStorage.setItem(key,JSON.stringify(s))}''')
  page.reload();page.wait_for_function('window.__fc?._parkHook');collect_daily(page);page.wait_for_function('document.querySelector(".park-wheel-scene")?.dataset.phase==="ready"',timeout=15000)
  if android:
   page.locator('.park-wheel-heading').click();page.wait_for_function('!!document.fullscreenElement');page.wait_for_timeout(120)
  geometry=page.locator('.park-wheel-scene').evaluate('''el=>{const r=el.getBoundingClientRect(),bg=el.querySelector('.park-wheel-backdrop').getBoundingClientRect(),heading=el.querySelector('.park-wheel-heading').getBoundingClientRect(),button=el.querySelector('[data-wheel-spin]').getBoundingClientRect();return {portal:el.parentElement===document.body,rect:[r.x,r.y,r.width,r.height],bg:[bg.x,bg.y,bg.width,bg.height],viewport:[innerWidth,innerHeight],fits:heading.y>=0&&button.bottom<=innerHeight&&button.x>=0&&button.right<=innerWidth}}''')
  assert geometry['portal'] and geometry['fits'],geometry
  for rect in [geometry['rect'],geometry['bg']]:assert all(abs(a-b)<1 for a,b in zip(rect,[0,0,*geometry['viewport']])),geometry
  page.screenshot(path=f'work/preview-wheel-fullscreen-{width}.png')
  page.locator('.park-wheel-machine.is-won').wait_for(timeout=12000)
  page.wait_for_function('!__fc._parkWheelVisible&&!__fc._parkCollecting&&!__fc.state.balPending',timeout=25000)
  q=page.evaluate('wheelQA')
  if mode=='no-preference':assert q['entry']>1.2 and q['returnCover']>1.15 and q['coveredSwap'],q
  assert q['landing']<4,q
  assert page.locator('.park-wheel-scene,.park-wheel-zoom,.park-hoisted-item,[data-wheel-hidden]').count()==0
  assert page.locator('.park-circus-scene').evaluate('e=>!e.inert')
  assert not errors,errors
  print({'viewport':[width,height],'motion':mode,'nativeFullscreen':android,'coverage':q},flush=True)
  context.close()
 b.close()
print('Wheel: viewport scene, cover-in/cover-out, exact win landing and clean restore: PASS')
