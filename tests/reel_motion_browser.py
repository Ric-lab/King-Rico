"""A real spin streaks only the three tape viewports, then restores crisp committed symbols."""
import os,json
from playwright.sync_api import sync_playwright
from helpers.daily_reward import collect_daily
from helpers.circus import draws_for_grid
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844});errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(BASE+'/circus?demo=off&slot=8');page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
 page.evaluate('''()=>{const fetch=window.fetch;window.fetch=async(u,o)=>{const d=o?.body&&JSON.parse(o.body);if(d?.action!=='spin'||!window.motionDraws)return fetch(u,o);const values=motionDraws;motionDraws=null;let i=0;const random=Math.random;Math.random=()=>values[i++]??.99;try{return await fetch(u,o)}finally{Math.random=random}}}''')
 grid=[10,2,0,6,8,2,0,10,6]
 for turbo in [False,True]:
  page.wait_for_function('!__fc.cloudBusy()&&!__fc.state.spinning&&!__fc.state.balPending&&!__fc._parkMeterBusy')
  page.evaluate('''args=>{window.motionDraws=args.draws;__fc.setState({turbo:args.turbo})}''',{'draws':draws_for_grid(grid),'turbo':turbo})
  page.locator('[data-spin-btn]').click()
  page.wait_for_function('[...document.querySelectorAll(".park-physical-reel")].length===3&&[...document.querySelectorAll(".park-physical-reel")].every(n=>+n.dataset.motionBlur>7&&+n.dataset.motionBlur<=9)')
  moving=page.evaluate('''()=>({speed:__fc._rs.v0,stops:Object.values(__fc._rs.cells).map(c=>c.pf),views:[...document.querySelectorAll('.park-physical-window')].map(n=>({filter:n.style.filter,height:n.offsetHeight,width:n.offsetWidth})),cabinetFilter:getComputedStyle(document.querySelector('.park-cabinet-body')).filter,frameFilter:getComputedStyle(document.querySelector('.park-reel-frame')).filter})''')
  timings=page.evaluate('''()=>Object.values(__fc._rs.cells).map(c=>[c.delay,c.delay+c.s+c.D+c.settle,c.ps+__fc._rs.v0*c.D/2-c.pf])''')
  for col,(delay,end,bounce) in enumerate(timings):
   assert abs(delay*moving['speed']-128*2.42*col)<.01 and abs(end-((1190 if turbo else 1810)+305*col))<.01,timings
   assert abs(bounce-10)<.01,timings
  # Em velocidade cheia as fileiras ficam inclinadas: cada fita 42% de casa acima da anterior.
  # Só compara depois que a última fita terminou de acelerar e antes de a primeira frear.
  page.evaluate('''()=>{const f=__fc,draw=f.reelsFrame.bind(f);window.reelPhases=[];f.reelsFrame=()=>{const R=f._rs;draw();const c=Object.values(R?.cells||{}),n=[...document.querySelectorAll('.park-physical-reel')].map(x=>+x.dataset.phase);
   const t=f.now()-(R?.t0||0);if(c.length===3&&n.length===3&&c.every(x=>x&&t>x.delay+R.A+40&&t<x.delay+x.s-40))reelPhases.push(n);}}''')
  assert moving['speed']>3 and min(moving['stops'])>=128*12,moving
  assert all(v['filter'].startswith('url(') and v['height']==512 and v['width']==126 for v in moving['views']),moving
  assert moving['cabinetFilter']=='none' and moving['frameFilter']=='none',moving
  page.screenshot(path=f'work/preview-reel-streak-{int(turbo)}.png')
  page.wait_for_function('!__fc._rs&&!__fc.state.spinning',timeout=20000)
  phases=page.evaluate('()=>{delete __fc.reelsFrame;return reelPhases}')
  assert phases and all(abs((n[c]-n[c+1])%128-128*.42)<1 for n in phases for c in range(2)),phases[:3]
  assert page.evaluate('__fc.state.grid')==grid
  assert page.locator('.park-physical-reel').count()==0
  assert page.locator('[id^="park-reel-motion-"]').count()==0
  assert page.locator('[data-sym]').count()==9
  assert page.locator('[data-physical-moving]').count()==0
  page.screenshot(path=f'work/preview-reel-crisp-{int(turbo)}.png')
  print(json.dumps({'turbo':turbo,'travelSymbols':[round(x/128,1) for x in moving['stops']],'directionalBlur':True,'crispResult':True,'errors':errors}),flush=True)
 assert not errors,errors
 b.close()
