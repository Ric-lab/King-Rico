"""Eight paid lines pay the approved table, light their own medallions and produce painted, finite coin flights."""
from helpers.daily_reward import collect_daily
from helpers.circus import LINES,LINE_MULTS,PAYS,force,settled,veterano
from playwright.sync_api import sync_playwright
import os
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178');os.makedirs('work',exist_ok=True)
REEL_ONLY=os.environ.get('KING_RICO_REEL_ONLY')=='1'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 veterano(page)
 page.goto(BASE+'/circus?demo=off');page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
 page.evaluate('''()=>{
  window.coinQA={frames:0,painted:false,invalid:0};const create=__fc.coinCanvas.bind(__fc);__fc.fxRef.current.querySelectorAll('canvas[data-coin-flight]').forEach(n=>n.remove());__fc._cf=null;
  __fc.coinCanvas=layer=>{const renderer=create(layer),draw=renderer.draw.bind(renderer);renderer.draw=coins=>{for(const c of coins)if(![c.x,c.y,c.rad,c.ry,c.rz].every(Number.isFinite))coinQA.invalid++;draw(coins);if(coins.some(c=>c.rad>5)){coinQA.frames++;const cv=layer.querySelector('canvas[data-coin-flight]:last-child')||[...layer.querySelectorAll('canvas[data-coin-flight]')].at(-1);if(cv){const ctx=cv.getContext('2d'),d=cv.width/453;for(const c of coins){const x=Math.round(c.x*d),y=Math.round(c.y*d);if(x>=0&&y>=0&&x<cv.width&&y<cv.height&&ctx.getImageData(x,y,1,1).data[3])coinQA.painted=true;}}}};return renderer;};
  window.villainsSeen=[];new MutationObserver(records=>{for(const r of records)for(const e of r.addedNodes)if(e.nodeType===1)for(const n of [e,...e.querySelectorAll('.park-tape-symbol')]){const v=+n.dataset?.symbol;if(v>=12&&v<=14&&!villainsSeen.includes(v))villainsSeen.push(v)}}).observe(document.body,{childList:true,subtree:true});
  window.visibleVillains=[];
  const sample=()=>{for(const n of document.querySelectorAll('.park-tape-symbol')){const v=+n.dataset.symbol;if(v<12||v>14)continue;const r=n.getBoundingClientRect(),clip=n.closest('.park-physical-reel').getBoundingClientRect();if(r.bottom>clip.top+8&&r.top<clip.bottom-8&&!visibleVillains.includes(v))visibleVillains.push(v);}requestAnimationFrame(sample);};requestAnimationFrame(sample);
  __fc.setState({turbo:true});
 }''')
 for li,line in enumerate(LINES):
  page.wait_for_function('!__fc.cloudBusy()&&!__fc._parkMeterBusy&&!__fc.state.balPending')
  grid=[0,2,6,8,2,0,6,8,2]
  for cell in line:grid[cell]=10
  before=page.evaluate('KingRicoCloud.player.balance')
  force(page,grid=grid);page.evaluate('coinQA={frames:0,painted:false,invalid:0}')
  page.get_by_role('button',name='Girar',exact=True).click()
  if REEL_ONLY:
   page.wait_for_function('visibleVillains.length===3',timeout=8000)
   page.screenshot(path='work/preview-villains-passing.png')
  # Exactly the paid cells rise in medallions, centred on their own symbols.
  page.wait_for_function('document.querySelectorAll(".kr-trio>.kr-orb").length===3',timeout=15000)
  hot=page.evaluate('[...Array(9)].map((_,i)=>i).filter(i=>document.querySelector(`[data-sym="${i}"]`).parentElement.classList.contains("kr-hot"))')
  assert hot==sorted(line),(li,hot)
  page.wait_for_timeout(450)
  gaps=page.evaluate("""line=>{const mid=n=>{const r=n.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2]},orbs=[...document.querySelectorAll('.kr-trio>.kr-orb')].map(mid);return line.map(i=>{const [x,y]=mid(document.querySelector('[data-sym="'+i+'"]').parentElement);return Math.min(...orbs.map(o=>Math.hypot(o[0]-x,o[1]-y)))})}""",line)
  assert max(gaps)<3,(li,gaps)
  if li in [0,5]:page.screenshot(path=f'work/preview-payout-line-{li}.png')
  page.wait_for_function('coinQA.frames>0&&coinQA.painted',timeout=8000)
  assert page.evaluate('coinQA.invalid')==0,li
  settled(page,10000)
  expected_win=round(10*PAYS[10]*LINE_MULTS[li],2)
  assert page.evaluate('__fc._cloudSpin.outcome.cascade.steps.length')==1
  assert abs(page.evaluate('KingRicoCloud.player.balance')-(before-10+expected_win))<.001
  print(f'Line {li}: own medallions, painted finite flight and confirmed balance',flush=True)
  if REEL_ONLY:break
 # The table on screen is the approved one.
 assert page.evaluate('__fc.payoutSymbols().map(s=>s.pay)')==PAYS
 before=page.evaluate('KingRicoCloud.player.balance')
 page.evaluate('__fc.setState({betIdx:9})')
 force(page,grid=[6,6,6,0,2,8,10,0,2]);page.get_by_role('button',name='Girar',exact=True).click()
 page.wait_for_function('__fc._cloudSpin?.bet===1000&&!__fc.state.spinning',timeout=15000);settled(page)
 assert abs(page.evaluate('KingRicoCloud.player.balance')-(before-1000+1000*PAYS[6]*LINE_MULTS[0]))<.001
 # Prêmio de 20 apostas ou mais segue o caminho dos outros: visor e moedas, sem janela e sem pedir OK (o voo saiu em 23/12).
 before=page.evaluate('KingRicoCloud.player.balance');force(page,grid=[8,0,2,6,8,10,0,2,8],spinX=5)  # Baús na diagonal com ×5: 22,5 apostas.
 page.get_by_role('button',name='Girar',exact=True).click();page.wait_for_function('__fc.state.balPending>0&&!__fc.state.spinning',timeout=15000)
 won=page.evaluate('__fc._cloudSpin.outcome.winUnits')/100;assert won>=20*1000,won
 assert page.locator('[data-bigwin-modal],[class*=park-bigwin],[role=dialog]:visible').count()==0
 settled(page,20000);assert abs(page.evaluate('__fc.shownBalance()')-(before-1000+won))<.001
 assert sorted(page.evaluate('villainsSeen'))==[12,13,14]
 assert sorted(page.evaluate('visibleVillains'))==[12,13,14]
 assert not errors,errors
 b.close()
print('Eight lines, cold coin renderer and passing Tony/Tucker/Ray: PASS')
