"""Special symbols: shield party, emerald plus shield in turn, defence, villain visits, Good Luck and the free spin."""
from helpers.daily_reward import collect_daily
from helpers.circus import LINES,LINE_MULTS,PAYS,edit_save,force,paid,pick,settled,veterano
from playwright.sync_api import sync_playwright
import os,json
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
stage=os.environ.get('KING_RICO_SPECIAL_STAGE','all');os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 page=b.new_page(viewport={'width':390,'height':844});errors=[];missing=[]
 veterano(page)
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('response',lambda r:missing.append(r.url) if r.status>=400 else None)
 def ready(demo='off',reset=True):
  if reset:
   # Apaga fora do jogo: com ele aberto, uma gravação no meio do apagar fazia nascer um jogador novo, de contadores cheios.
   page.goto(BASE+'/version.json');page.evaluate('localStorage.clear()')
  page.goto(BASE+'/circus?demo='+demo);page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
 if stage in ['all','clover']:
  ready('cedar');page.locator('[data-spin-btn]').click()
  page.wait_for_function('__fc._parkMotionLog?.some(x=>x.type==="clover:celebrate")',timeout=15000)
  page.wait_for_timeout(300);assert page.locator('.kr-trio>.kr-orb').count()==3
  page.screenshot(path='work/special-clover-gold.png')
  page.wait_for_function('__fc._parkMotionLog?.some(x=>x.type==="tickets:done")',timeout=15000)
  assert page.locator('[data-tickets]').text_content()=='1/5'
  # O escudo sai dos rolos como as outras peças: caem três baús no lugar, a trinca nova paga e só então a rodada acaba.
  settled(page);assert page.evaluate('__fc.state.grid.filter(s=>s===5).length')==0
  before=page.evaluate('__fc.balance()');force(page,grid=[5,5,5,0,2,6,8,10,0],refill=[8,8,8,10,8,6]);page.locator('[data-spin-btn]').click()
  page.wait_for_function('[0,1,2].every(i=>__fc.state.grid[i]===8)&&document.querySelector("[data-tickets]").textContent==="2/5"&&document.querySelectorAll(".kr-trio>.kr-orb").length===3',timeout=15000)
  # Enquanto a rodada conta, o número da roleta brilha; quando acaba, ele fica dourado e parado.
  assert page.locator('.kr-wheel .is-drawn:not(.is-calm)').count()==1
  settled(page);page.wait_for_function('v=>Math.abs(__fc.balance()-v)<.001&&!__fc.state.balPending',arg=before-10+30,timeout=15000)
  page.locator('.kr-wheel .is-drawn.is-calm').wait_for(state='attached',timeout=3000)
  still='''()=>{const b=document.querySelector('.is-drawn.is-calm b');return b.getAnimations({subtree:true}).filter(a=>a.playState==='running'&&a.effect.getTiming().iterations===Infinity).length}'''
  assert page.evaluate(still)==0
  print('shield cascade pays and the wheel number rests PASS',flush=True)
  print('clover gold/celebration/count PASS',flush=True)
 if stage in ['all','wheel']:
  # Shields and emeralds in the same spin leave together, each one to its own counter; one credit each.
  # As peças que caem não deixam nenhuma troca possível: a joia ganha fica guardada.
  ready();force(page,grid=[5,5,5,11,11,11,10,0,2],refill=[2,6,0,6,0,2]);page.locator('[data-spin-btn]').click()
  page.wait_for_function('__fc._parkMotionLog?.some(x=>x.type==="tickets:done")',timeout=20000)
  settled(page)
  page.wait_for_function('["[data-tickets]",".park-key-count-wheel b"].every(s=>document.querySelector(s).textContent==="1/5")',timeout=3000)
  assert page.evaluate('__fc._cloudSpin.outcome.winUnits')==0 and page.evaluate('__fc.state.grid.join()')=='6,6,2,2,0,0,10,0,2'
  assert page.evaluate('__fc.state.grid.filter(s=>s===11||s===5).length')==0
  print('combined emerald/shield celebration PASS',flush=True)

 if stage in ['all','defense']:
  ready();page.evaluate('()=>{Math.random=()=>0}');force(page,villain='tony',shields=1)
  before=page.evaluate('KingRicoCloud.player.balance');page.locator('[data-spin-btn]').click()
  page.locator('.park-defense-scene[data-phase=warning]').wait_for(timeout=15000)
  assert page.locator('.park-defense-caption').count()==0
  assert page.evaluate('__fc.state.grid.filter(s=>s===12).length')==3
  page.wait_for_function('document.querySelector(".kr-jewel-fly")',timeout=5000);page.screenshot(path='work/special-clover-defense-flight.png')
  page.wait_for_function('__fc.state.grid.filter(s=>s===12).length===2',timeout=10000)
  assert page.locator('.kr-power>.kr-orb.kr-blue').count()>=1
  assert page.evaluate('KingRicoCloud.player.balance')==before-10+page.evaluate('__fc._cloudSpin.outcome.winUnits')/100
  assert page.evaluate('__fc._cloudSpin.outcome.res.win')>0
  page.screenshot(path='work/special-clover-defense-replacement.png')
  page.locator('.park-defense-scene').wait_for(state='detached')
  assert page.locator('[data-tickets]').text_content()=='0/5'
  assert page.locator('.park-tony-scene').count()==0
  print('clover defense: center replacement, real prize, one paid spin PASS',flush=True)
 if stage in ['all','scatter']:
  for grid,count in [([12,2,6,8,10,0,2,6,8],1),([12,2,6,8,13,0,2,6,8],2)]:
   ready();before=page.evaluate('KingRicoCloud.player.balance');force(page,grid=grid);page.locator('[data-spin-btn]').click()
   page.wait_for_function('__fc._cloudSpin&&!__fc.state.spinning',timeout=15000)
   x=page.evaluate('__fc._cloudSpin.outcome')
   assert x['grid']==grid and not x.get('tony') and not x.get('tucker') and not x.get('ray'),x
   settled(page);assert page.evaluate('KingRicoCloud.player.balance')==before-10
   page.screenshot(path=f'work/special-villains-{count}.png')
  print('villain singles/pairs without unbacked attacks PASS',flush=True)
 if stage in ['all','goodluck']:
  ready()
  page.evaluate("""()=>{window.baseSpinCalls=0;window.reelStarts=[];const r=__fc.reelsStart.bind(__fc);__fc.reelsStart=(...a)=>{reelStarts.push({feature:!!__fc.state.feature});return r(...a)};const fetch=window.fetch;window.fetch=(u,o)=>{const d=o?.body&&JSON.parse(o.body);if(d?.action!=='spin')return fetch(u,o);baseSpinCalls++;const real=Math.random;Math.random=()=>.99;return fetch(u,o).finally(()=>Math.random=real)};}""")
  # No free spin locks a symbol by luck, so all five of them play.
  force(page,grid=[10,10,10,0,2,6,8,2,5],luck=True)
  page.locator('[data-spin-btn]').click()
  page.wait_for_function('__fc._parkMotionLog?.some(x=>x.type==="goodluck:entry")',timeout=15000)
  assert page.evaluate('reelStarts.length')==0
  assert page.locator('.park-goal-cloud').count()==0
  page.wait_for_function('__fc._goodLuckEnergyLog?.length>=1',timeout=15000)
  page.locator('.park-gl-bolt').wait_for(state='attached')
  page.wait_for_timeout(350);page.screenshot(path='work/special-goodluck-bolt.png')
  page.wait_for_function('document.querySelector("[data-spin-btn]").hasAttribute("data-tactile-held")')
  page.screenshot(path='work/special-goodluck-click.png')
  page.wait_for_function('__fc._goodLuckEnergyLog?.length===5',timeout=45000)
  energy=page.evaluate('__fc._goodLuckEnergyLog');assert [r['to'] for r in energy]==[8,6,4,2,0],energy
  assert len(set(r['color'] for r in energy))==5,energy
  assert page.locator('.park-goodluck-bolt').count()==0
  assert page.evaluate('reelStarts.every(r=>r.feature)&&baseSpinCalls===1')
  page.wait_for_function('!__fc.state.feature',timeout=20000)
  assert abs(page.evaluate('__fc.state.winAmount')-page.evaluate('__fc._cloudSpin.outcome.winUnits/100'))<.005
  bonus=page.evaluate('__fc._cloudSpin.outcome.feature')
  assert abs(bonus['res']['win']-bonus['bet']*sum(LINE_MULTS[i]*PAYS[bonus['grid'][LINES[i][0]]] for i in paid(bonus['grid'])))<.005,bonus
  page.wait_for_function('!__fc.cloudBusy()&&!__fc.state.balPending&&!__fc._cfRun',timeout=25000)
  assert abs(page.evaluate('__fc.shownBalance()-KingRicoCloud.player.balance'))<.005
  # Persisted ledger still says 10 until the next spin. Settings/snapshots must not refill it.
  page.evaluate('KingRicoPark.state.spins=10;__fc.setState({})')
  for _ in range(4):
   page.wait_for_timeout(300)
  assert page.locator('.park-meter[role=progressbar]').first.get_attribute('aria-valuenow')=='0'
  page.screenshot(path='work/special-goodluck-spent-empty.png')
  page.reload();page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
  pick(page,'Sem trinca')
  page.locator('[data-spin-btn]').click()
  page.wait_for_function('__fc._parkMotionLog?.some(x=>x.type==="charge:done")',timeout=15000)
  bar=page.evaluate('({fill:__fc._parkFeatureFill??null,shown:__fc._parkShown,saved:KingRicoPark.state.spins,trios:__fc._cloudSpin.outcome.triples})')
  assert bar['fill'] is None and bar['shown']==bar['saved']<2 and bar['trios']==0,bar  # Only trios beyond the goal carry over.

  print(json.dumps({'directGoodLuck':True,'charges':energy,'paidSpinCalls':1}),flush=True)
 if stage in ['all','free']:
  ready()
  page.evaluate("""()=>{window.freeCalls=[];const fetch=window.fetch;window.fetch=async(u,o)=>{const r=await fetch(u,o);if(o?.body&&JSON.parse(o.body).action==='spin')freeCalls.push(await r.clone().json());return r;}}""")
  force(page,grid=[5,5,5,0,2,6,8,10,2],shields=5)
  before=page.evaluate('KingRicoCloud.player.balance');page.locator('[data-spin-btn]').click()
  page.locator('.park-free-clover-flight').wait_for(timeout=15000)
  assert page.evaluate('freeCalls.length')==1,'Free request must wait for the clover to land'
  page.wait_for_timeout(500);page.screenshot(path='work/special-free-clover-flight.png')
  page.wait_for_function('freeCalls.length===2',timeout=25000)
  flight=page.evaluate('__fc._parkMotionLog.filter(x=>x.type.startsWith("free-clover:"))')
  assert [x['type'] for x in flight]==['free-clover:start','free-clover:impact']
  assert flight[1]['at']-flight[0]['at']>=900,flight
  assert page.locator('.park-free-spin-caption').count()==0
  calls=page.evaluate('freeCalls');assert calls[0]['outcome']['freeSpinAward'] and calls[1].get('outcome',{}).get('freeSpin'),calls
  assert calls[1]['balanceBefore']==calls[1]['balanceDebited']
  assert page.evaluate('KingRicoCloud.player.balance')==before-10+calls[1]['outcome']['winUnits']/100
  page.wait_for_timeout(3500);assert page.evaluate('freeCalls.length')==2
  print('full clovers: automatic bet-locked spin without second debit PASS',flush=True)
 if stage in ['all','auto-flight']:
  page.add_init_script("""if(new URLSearchParams(location.search).has('directFreeTest')){const si=window.setInterval;window.setInterval=(f,t,...a)=>t===250?0:si(f,t,...a);}""")
  ready('off&directFreeTest=1')
  edit_save(page,'park.cloverFreeBetUnits=1000;park.cloverFreeSpinId=crypto.randomUUID()')
  ready('off&directFreeTest=1',reset=False)
  page.evaluate('__fc.doSpin()')
  page.wait_for_function('__fc._parkFreeCloverFlying||__fc._parkMotionLog?.some(x=>x.type==="free-clover:impact")',timeout=10000)
  page.wait_for_function('__fc._cloudSpin?.outcome?.freeSpin',timeout=15000)
  events=page.evaluate('__fc._parkMotionLog.filter(x=>x.type.startsWith("free-clover:"))')
  assert [e['type'] for e in events]==['free-clover:start','free-clover:impact'],events
  assert page.evaluate('__fc._cloudSpin.balanceBefore===__fc._cloudSpin.balanceDebited')
  print('automatic doSpin entry waits for the clover contact PASS',flush=True)
 if stage in ['all','preset']:
  ready('full-clover');page.locator('[data-spin-btn]').click()
  page.wait_for_function('__fc._cloudSpin?.outcome?.freeSpinAward',timeout=15000)
  page.wait_for_function('__fc._cloudSpin?.outcome?.freeSpin',timeout=15000)
  assert page.evaluate('__fc._cloudSpin.balanceBefore===__fc._cloudSpin.balanceDebited')
  print('full-clover preview picker preset PASS',flush=True)
  # Cinco joias guardadas: a trinca delas dá um giro grátis. Uma troca fecha este giro, e só então a joia voa para o SPIN.
  ready('full-gem');page.locator('[data-spin-btn]').click()
  page.wait_for_function('__fc._cloudSpin?.outcome?.freeSpinAward',timeout=15000)
  page.wait_for_function('__fc._parkMotionLog?.some(x=>x.type==="swap:land")',timeout=20000)
  page.wait_for_selector('.park-free-clover-flight[src*="gem-swap"]',state='attached',timeout=15000)
  page.wait_for_function('__fc._cloudSpin?.outcome?.freeSpin',timeout=15000)
  assert page.evaluate('__fc._cloudSpin.balanceBefore===__fc._cloudSpin.balanceDebited&&KingRicoCloud.player.peaches===4&&!KingRicoPark.state.cloverFreeSpinId')
  order=page.evaluate('__fc._parkMotionLog.map(x=>x.type)');assert order.index('swap:land')<order.index('free-clover:start'),order
  print('five stored gems give a free spin, after the swap of this one PASS',flush=True)
 if stage in ['all','highlights']:
  ready('cape');page.locator('[data-spin-btn]').click()
  page.wait_for_function('document.querySelectorAll(".kr-trio>.kr-orb").length===3',timeout=15000);settled(page)
  # Reproduce retained previous-win fields with a different, losing visible grid.
  page.evaluate('__fc.setState({grid:[0,2,6,8,2,10,2,6,0],winCells:[0,1,2],winLines:[0],winCalm:false,lineGone:false})')
  for n in range(3):
   page.wait_for_timeout(200)
   assert page.locator('.park-part-reel-top .park-win-fx,[data-payline="0"]').count()==0
   assert page.locator('.park-part-reel-top').evaluate_all('es=>es.every(e=>e.getAnimations({subtree:true}).length===0)')
  page.screenshot(path='work/special-no-false-first-row.png')
  page.evaluate('__fc.setState({grid:[10,10,10,0,2,6,8,2,0],winCells:[0,1,2],winLines:[0],winCalm:false,lineGone:false})')
  page.wait_for_function('document.querySelectorAll(".park-part-reel-top .park-win-fx").length===3')
  page.evaluate('__fc.setState({queued:true})')
  page.wait_for_function('document.querySelectorAll(".park-part-reel-top .park-win-fx").length===0')
  print('first-row highlight requires a matching paid/special line and stops on next spin PASS',flush=True)
 if stage in ['all','counters']:
  ready()
  shield=page.locator('.kr-hud-row .park-shield-wallet')
  slots=[n.bounding_box() for n in shield.locator('[data-shield-slot]').all()]
  assert len(slots)==5 and all(a['y']+a['height']<b['y'] for a,b in zip(slots,slots[1:]))
  page.screenshot(path='work/special-stacked-powerups.png')
  print('shield dock PASS',flush=True)
 assert not errors and not missing,(errors,missing)
 b.close()
