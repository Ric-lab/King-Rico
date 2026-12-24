"""Troca de peças: a trinca de joias guarda uma; depois das trincas duas vizinhas acendem e a joia as troca sozinha, também no automático, e paga a trinca ou um escudo, uma vez só. É tudo uma jogada: um total e um voo de moedas, no fim. Um toque nos rolos adianta."""
from helpers.daily_reward import collect_daily
from helpers.circus import edit_save,force,pick,refill,settled,veterano
from playwright.sync_api import sync_playwright
import os,sys,json
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
LOSE=[8,2,0,10,8,6,2,8,10];DONE=[8,2,0,10,8,6,2,10,8]  # Baús na diagonal: troca 7 com 8, paga 45 na aposta 10.
OLD="{id:'velho',roundId:'velho',prizeVersion:4,economyVersion:6,baseUnits:1000,pockets:[10,2,4,2,6,4,2,8,4,2,6,4,2],shots:3,result:null}"
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 for mode in sys.argv[1:] or ['no-preference','reduce']:
  page=b.new_context(viewport={'width':412,'height':785},reduced_motion=mode).new_page();errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  def ready():page.wait_for_function('window.__fc?._parkHook&&document.querySelector(".kr-factor")');collect_daily(page);settled(page)
  spin=lambda:page.locator('[data-spin-btn]').click()
  offer=page.locator('.kr-offer');use=page.get_by_role('button',name='A joia vai trocar')
  counter=lambda n:page.wait_for_function('t=>document.querySelector(".park-key-count-wheel b").textContent===t',arg=f'{n}/5',timeout=3000)
  # Brilho sem fim, só no teste, para olhar as duas peças com calma. Recarregar a página volta ao normal.
  hold=lambda on:page.evaluate('on=>{__fc._swap.glow=on?1e6:950}',on)
  coins=lambda:page.evaluate('__fc._parkMotionLog.filter(m=>m.type==="coins:start").length')
  glow=lambda n:page.evaluate('n=>{const l=__fc._parkMotionLog.filter(m=>m.type.startsWith("swap:")).slice(n),at=t=>l.find(m=>m.type===t)?.at;return at("swap:start")-at("swap:offer");}',n)
  swaps=lambda:page.evaluate('__fc._parkMotionLog.filter(m=>m.type.startsWith("swap:")).length')
  veterano(page);page.goto(BASE+'/Preview/');ready();hold(True)
  # A trinca de joias guarda uma, com um pouso só no contador.
  page.evaluate("""()=>{const f=__fc,hap=f.hap.bind(f);f._testLanding=[];f._testArrival=[];
   for(const [name,wanted]of [['bell',[1760,.4,.07,.04]],['pluck',[880,.06,.25]]]){const original=f[name].bind(f);f[name]=(...args)=>{if(JSON.stringify(args)===JSON.stringify(wanted))f._testArrival.push({name,at:performance.now()});return original(...args);};}
   f.hap=(type,...args)=>{if(type==='basketIn')f._testLanding.push(performance.now());return hap(type,...args);};}""")
  force(page,grid=[11,11,11,2,0,0,2,0,0],refill=[8,6,8],shots=0);spin()  # Cai uma grade sem nenhuma troca possível: a joia fica.
  page.wait_for_function('document.querySelectorAll(".kr-trio>.kr-orb").length===3',timeout=15000)
  assert page.evaluate('__fc._cloudSpin.outcome.grid.filter(s=>s===11).length')==3
  assert page.evaluate('__fc._cloudSpin.outcome.res.peach.length')==1
  assert page.locator('.park-mascot').is_visible()
  settled(page);assert page.evaluate('KingRicoCloud.player.peaches')==1;counter(1)
  arrival=page.evaluate('__fc._testArrival');landing=page.evaluate('__fc._testLanding')
  assert len(landing)==1 and [a['name'] for a in arrival]==['bell','pluck'],(arrival,landing)
  assert all(abs(a['at']-landing[0])<30 for a in arrival),(arrival,landing)
  assert page.evaluate('[...document.querySelectorAll("[data-sym]")].every(n=>n.style.visibility!=="hidden"&&n.dataset.reelSymbol!=="11")')
  # Giro sem prêmio e sem joia: nada aparece.
  force(page,grid=LOSE,shots=0);spin();settled(page);page.wait_for_timeout(500);assert offer.count()==0
  # Com joia guardada as duas peças acendem, e todo o vidro dos rolos é o botão.
  force(page,grid=LOSE,shots=2,refill=refill(DONE));spin();use.wait_for(timeout=15000);page.wait_for_timeout(1500)
  assert page.locator('.kr-offer .kr-orb.kr-green').count()==2 and page.locator('.kr-jewel img').is_visible()
  glass=page.locator('.park-reel-window-back').bounding_box();tap=use.bounding_box()
  assert all(glass[k]<=tap[k] and tap[k]+tap[s]<=glass[k]+glass[s] and tap[s]>.93*glass[s] for k,s in (('x','width'),('y','height'))),('o botão é o vidro dos rolos, sem cobrir o King',tap,glass)
  page.screenshot(path=f'work/preview-swap-offer-{mode}.png')
  # Só os rolos trocam: cetro, King e contador não gastam a joia.
  for hit,fx,fy in (('.park-mascot [data-k=body]',.2200,.3312),('.park-mascot',.5,.4),('.park-key-count-wheel',.5,.5)):
   r=page.locator(hit).bounding_box();page.mouse.click(r['x']+r['width']*fx,r['y']+r['height']*fy);page.wait_for_timeout(200)
   if page.get_by_role('button',name='ENTENDI').count():page.get_by_role('button',name='ENTENDI').click()
  assert page.locator('.kr-scepter,.kr-can-swap').count()==0 and page.evaluate('__fc._parkMotionLog.every(m=>m.type!=="swap:start")') and offer.count()==1
  counter(2);before=page.evaluate('__fc.balance()')
  # Dois toques seguidos no canto dos rolos valem uma troca só.
  page.evaluate("""()=>{window.seen=[];const watch=()=>{const c=[...document.querySelectorAll('.park-reel-cell')];if(document.querySelector('.kr-offer'))seen.push({sweep:!!document.querySelector('.kr-sweep'),spinning:__fc.state.spinning,out:c.filter(n=>n.classList.contains('kr-out')).length});requestAnimationFrame(watch);};watch();}""")
  page.mouse.dblclick(tap['x']+tap['width']*.15,tap['y']+tap['height']*.15)
  page.wait_for_function('__fc._parkMotionLog.some(m=>m.type==="swap:land")',timeout=6000);counter(1)
  page.wait_for_function('document.querySelectorAll(".kr-trio:not(.kr-offer)>.kr-orb").length===3',timeout=4000)
  assert page.evaluate('__fc.state.grid.join()')==','.join(map(str,DONE))
  log={m['type']:m['at'] for m in page.evaluate('__fc._parkMotionLog.filter(m=>m.type.startsWith("swap:"))')};took=log['swap:land']-log['swap:start']
  assert (900<took<2400) if mode=='no-preference' else took<900,took
  if mode=='no-preference':assert page.evaluate('seen.some(s=>s.sweep)&&seen.some(s=>s.spinning&&s.out===2)')
  settled(page);page.wait_for_function('v=>Math.abs(__fc.balance()-v)<.001',arg=before+45,timeout=15000)
  assert page.evaluate('[KingRicoCloud.player.balance,KingRicoCloud.player.peaches]')==[before+45,1]
  assert offer.count()==0 and page.locator('.kr-out').count()==0,'uma troca por giro'
  # É a mesma jogada: enquanto as peças brilham o SPIN não abre outra, e o pedido da troca é um só.
  force(page,grid=LOSE,shots=2,refill=refill(DONE));spin();use.wait_for(timeout=15000);old=page.evaluate('KingRicoPark.state.offer?.id||__fc._cloudSpin.outcome.offer.id')
  page.evaluate('__fc.spin()');page.wait_for_timeout(500);assert offer.count()==1 and page.evaluate('__fc._cloudSpin.outcome.offer.id')==old and page.evaluate('__fc.state.spinning')
  use.click();settled(page);assert page.evaluate('KingRicoCloud.player.peaches')==1
  assert page.evaluate('id=>KingRicoCloud.swap(id).then(()=>"pagou",e=>e.message)',old)!='pagou'
  # Sem conexão na hora da troca: as peças apagam, a joia fica guardada e a jogada fecha com o que já tinha pago.
  pick(page,'Depois do prêmio');before=page.evaluate('__fc.balance()')
  page.evaluate('()=>{const c=KingRicoCloud,ok=c.swap;c.swap=async()=>{c.swap=ok;throw new Error("Sem conexão");}}');n=swaps();spin();use.wait_for(timeout=15000);use.click()
  settled(page);won=page.evaluate('__fc._cloudSpin.outcome.winUnits')/100;assert won>0 and page.evaluate('n=>!__fc._parkMotionLog.filter(m=>m.type.startsWith("swap:")).slice(n).some(m=>m.type==="swap:start")',n)
  assert page.evaluate('[__fc.shownBalance(),KingRicoCloud.player.balance,KingRicoCloud.player.peaches]')==[before-10+won]*2+[5] and page.locator('.kr-offer,.kr-out').count()==0;counter(5)
  page.evaluate('document.getElementById("kr-preview-pick").click()');page.get_by_role('button',name='Sorteio normal').click()
  # Sem tocar em nada: as duas brilham quase um segundo e a joia troca sozinha, uma vez.
  hold(False);n=swaps();force(page,grid=LOSE,shots=2,refill=refill(DONE));before=page.evaluate('__fc.balance()');spin()
  page.wait_for_function('n=>__fc._parkMotionLog.filter(m=>m.type.startsWith("swap:")).slice(n).some(m=>m.type==="swap:land")',arg=n,timeout=20000)
  assert 900<glow(n)<1500,glow(n)
  settled(page);page.wait_for_function('v=>Math.abs(__fc.balance()-v)<.001',arg=before-10+45,timeout=15000);counter(1);page.wait_for_timeout(1300)
  assert page.evaluate('[KingRicoCloud.player.balance,KingRicoCloud.player.peaches]')==[before-10+45,1] and offer.count()==0
  hold(True)
  # Recarregar no meio: o prêmio e a joia já estão certos na conta, e nada se repete. Arrastar o dedo sobre os rolos vale como toque.
  force(page,grid=LOSE,shots=2);spin();use.wait_for(timeout=15000);page.wait_for_function('KingRicoCloud.player.peaches===1',timeout=5000);kept=page.evaluate('KingRicoCloud.player.balance');page.reload();page.wait_for_function('window.KingRicoCloud?.player')
  assert page.evaluate('[KingRicoCloud.player.peaches,KingRicoCloud.player.balance]')==[1,kept];ready();hold(True);assert offer.count()==0 and page.evaluate('KingRicoCloud.player.peaches')==1  # O presente do dia volta a cada recarga na prévia.
  force(page,grid=LOSE,shots=5,refill=refill(DONE));spin();use.wait_for(timeout=15000);before=page.evaluate('__fc.balance()')
  # Celular lento: sem o King montado o efeito falha, mas a troca pousa e paga. Já travou o jogo uma vez.
  page.evaluate('''()=>{const m=document.querySelector('.park-mascot');m.querySelector('[data-k=body]').dataset.k='tarde';m.getBoundingClientRect=()=>{throw new Error('King ainda não montou');};}''')
  tap=use.bounding_box();x,y=tap['x']+tap['width']*.5,tap['y']+tap['height']*.8
  page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+90,y,steps=4);page.mouse.up();page.wait_for_function('__fc._parkMotionLog.some(m=>m.type==="swap:start")',timeout=3000)
  settled(page);page.wait_for_function('v=>Math.abs(__fc.balance()-v)<.001',arg=before+45,timeout=15000);counter(4)
  assert page.locator('.kr-jewel-fly,.kr-out').count()==0
  page.evaluate('''()=>{const m=document.querySelector('.park-mascot');delete m.getBoundingClientRect;m.querySelector('[data-k=tarde]').dataset.k='body';}''')
  # Trinca, esmeralda e moedas numa jogada só (pedido do dono): o saldo não se mexe até o fim, as casas ×2 da trinca
  # continuam acesas e valendo, o total soma os dois prêmios e as moedas voam uma vez.
  pick(page,'Depois do prêmio');before=page.evaluate('__fc.balance()');n=coins();spin();use.wait_for(timeout=15000);page.wait_for_timeout(400)
  won=page.evaluate('__fc._cloudSpin.outcome.winUnits')/100;assert won>0
  assert page.evaluate('[__fc.balance(),__fc.shownBalance(),__fc.state.balPending||0,__fc.state.spinning]')==[before-10,before-10,0,True] and coins()==n
  assert page.locator('.kr-mark').count()==3 and page.locator('.kr-factor output>span').inner_text().startswith('+');counter(5)
  page.screenshot(path=f'work/preview-swap-after-{mode}.png');use.click()
  page.wait_for_function('__fc._cloudSpin.outcome.swap&&document.querySelector(".kr-factor").dataset.paid==null&&document.querySelectorAll(".kr-trio:not(.kr-offer)>.kr-orb").length>=3',timeout=9000)
  extra=page.evaluate('__fc._cloudSpin.outcome.winUnits')/100;first=page.evaluate('__fc._cloudSpin.outcome.cascade.steps[0]');assert first['units']==9000 and first['marks'][0]==2,first
  assert page.evaluate('[__fc.shownBalance(),__fc.state.balPending||0]')==[before-10,0] and coins()==n
  page.wait_for_function('__fc.state.balPending>0',timeout=20000);assert page.locator('.kr-factor output').get_attribute('aria-label')=='TOTAL'
  total=float(page.locator('.kr-factor output>span').inner_text().replace('.','').replace(',','.'));assert abs(total-won-extra)<.001,(total,won,extra)
  settled(page);assert page.evaluate('[__fc.balance(),__fc.shownBalance(),KingRicoCloud.player.balance]')==[before-10+won+extra]*3 and coins()==n+1
  page.wait_for_timeout(600);assert page.evaluate('KingRicoCloud.player.peaches')==4 and offer.count()==0 and page.locator('.kr-mark').count()==0,'uma joia por giro'
  # A troca também pode render um escudo: ele voa para o contador, caem peças novas, e o saldo só muda se elas pagarem.
  pick(page,'Rende escudo');spin();use.wait_for(timeout=15000);page.wait_for_timeout(300);before=page.evaluate('__fc.balance()');use.click()
  page.wait_for_function('document.querySelector(".park-key-count-shield b").textContent==="3/5"',timeout=9000);settled(page)
  assert page.evaluate('[KingRicoPark.state.cedros,KingRicoCloud.player.peaches,__fc.balance(),KingRicoCloud.player.balance]')==[3,4]+[before+page.evaluate('__fc._cloudSpin.outcome.winUnits')/100]*2
  assert page.evaluate('__fc.state.grid.filter(s=>s===5).length')==0
  page.evaluate('document.getElementById("kr-preview-pick").click()');page.get_by_role('button',name='Sorteio normal').click()
  # No automático também: a joia troca, o prêmio entra e o giro seguinte vem sozinho.
  hold(False);n=swaps();force(page,grid=LOSE,shots=3,refill=refill(DONE));before=page.evaluate('__fc.balance()')
  page.evaluate('__fc.setState({auto:true},()=>__fc.doSpin())')
  page.wait_for_function('n=>__fc._parkMotionLog.filter(m=>m.type.startsWith("swap:")).slice(n).some(m=>m.type==="swap:land")',arg=n,timeout=20000)
  assert 900<glow(n)<1500,glow(n)
  force(page,grid=[0,2,6,8,10,0,2,6,8]);page.wait_for_function('v=>__fc.state.auto&&__fc.state.spinning&&Math.abs(KingRicoCloud.player.balance-v)<.001',arg=before-10+45-10,timeout=20000)
  page.evaluate('__fc.stopAuto()');settled(page);page.wait_for_function('v=>Math.abs(__fc.balance()-v)<.001',arg=before-20+45,timeout=15000)
  assert page.evaluate('KingRicoCloud.player.peaches')==2 and offer.count()==0
  # Quem tinha um cofrinho aberto recebe o prêmio dele, uma vez, e o jogo segue livre.
  hook=lambda:page.wait_for_function('window.__fc?._parkHook&&KingRicoCloud.player')
  edit_save(page,'p.balanceUnits=500000;s.park.wheel='+OLD);page.reload();hook()  # Antes do presente do dia, que também soma.
  got=page.evaluate('KingRicoCloud.player.balance');assert got in [5020,5040,5060,5080,5100],got
  ready();kept=page.evaluate('KingRicoCloud.player.balance');page.reload();hook()
  assert page.evaluate('KingRicoCloud.player.balance')==kept and page.evaluate('KingRicoPark.state.wheel') is None
  errors=[e for e in errors if e!='King ainda não montou'];assert not errors,errors
  print(json.dumps({'mode':mode,'oneLanding':True,'swapMs':round(took),'oldCoffer':got}),flush=True)
  page.context.close()
 b.close()
