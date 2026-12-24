"""Official client with real emulated Auth/Firestore: the current game without preview wallet or presets, an account from the previous version, villains, a swap and an old open wheel."""
from helpers.daily_reward import collect_daily
from playwright.sync_api import sync_playwright
from urllib.request import Request,urlopen
import os,json,uuid
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:5000')
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--enable-unsafe-swiftshader'])
 context=browser.new_context(viewport={'width':390,'height':844},has_touch=True,reduced_motion='reduce')
 page=context.new_page();errors=[];missing=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('response',lambda r:missing.append(r.url) if r.status>=400 and 'favicon' not in r.url else None)
 # Old local/test balances must never enter the shared wallet.
 page.add_init_script("localStorage.setItem('kingRico.cascata.v1',JSON.stringify({balance:999999,tickets:99}));")
 page.goto(BASE+'/circus?demo=tony')
 page.locator('[data-cloud-test-account]').fill('circus-live-'+uuid.uuid4().hex[:18])
 page.get_by_role('button',name='Entrar com conta de teste',exact=True).click()
 try:page.wait_for_function('window.__fc?._parkHook&&KingRicoCloud.player')
 except Exception:
  print(json.dumps({'errors':errors,'missing':missing,'state':page.evaluate('({fc:!!window.__fc,hook:window.__fc?._parkHook,cloud:!!window.KingRicoCloud,player:window.KingRicoCloud?.player,body:document.body.innerText.slice(-1200)})')}),flush=True)
  page.screenshot(path='work/circus-live-boot-error.png');raise
 assert page.evaluate('KingRicoCloud.player.balance')==1000
 collect_daily(page)
 page.wait_for_function('!KingRicoCloud.dailyRewardActive')
 assert page.evaluate('typeof KingRicoPreviewPicker')=='undefined'
 assert page.locator('#kr-preview-picker,[data-preview-preset]').count()==0
 page.locator('.kr-menu-button').click()
 assert 'Escolher próximos giros' not in page.locator('body').inner_text()
 assert 'Escudos cheios' not in page.locator('body').inner_text()
 # Close the real menu, preserving its sound and vibration preferences.
 page.keyboard.press('Escape')
 page.evaluate('''()=>{const native=KingRicoCloud.spin;KingRicoCloud.spin=async(...args)=>{const r=await native(...args);window.liveReceipt=r;return r;};}''')
 before=page.evaluate('KingRicoCloud.player.balance')
 page.locator('[data-spin-btn]').click()
 page.wait_for_function('window.liveReceipt',timeout=30000)
 r=page.evaluate('liveReceipt')
 assert r['outcome']['slotVersion']==10 and r['park']['director']
 assert r['balanceBefore']==before
 expected=before-r['bet']+r['outcome']['winUnits']/100-r['outcome'].get('tony',{}).get('stolenUnits',0)/100
 assert abs(r['player']['balance']-expected)<.0001
 uid=page.evaluate('KingRicoCloud.uid')
 page.reload();page.wait_for_function('window.__fc?._parkHook&&KingRicoCloud.player&&!document.querySelector("#kr-boot-screen")')
 assert page.evaluate('KingRicoCloud.uid')==uid
 assert page.evaluate('KingRicoCloud.player.balance')==r['player']['balance']
 assert page.evaluate('KingRicoCloud.park.revision')==r['park']['revision']
 assert page.locator('.park-goal-bolt').count()==2
 assert page.locator('.park-goal-bolt').evaluate_all('a=>a.every(n=>n.complete&&n.naturalWidth>0)')
 assert page.evaluate('typeof __fc.testFill')=='undefined'
 page.screenshot(path='work/circus-live-wallet.png')
 assert page.locator('.kr-wheel').count()==1 and page.locator('.kr-level').count()==1,'a tela da oficial é a da prévia'
 assert 'PRÉVIA' not in page.locator('body').inner_text()
 livre='!__fc.state.spinning&&!__fc.cloudBusy()&&!__fc.state.balPending&&!document.querySelector(".kr-wallet-coin")'
 field=lambda v:{'nullValue':None} if v is None else {'stringValue':v} if isinstance(v,str) else {'integerValue':str(v)} if isinstance(v,int) else {'arrayValue':{'values':[field(x) for x in v]}} if isinstance(v,list) else {'mapValue':{'fields':{k:field(x) for k,x in v.items()}}}
 def save(path,data):
  mask='&'.join('updateMask.fieldPaths='+k for k in data)
  urlopen(Request(f'http://127.0.0.1:8085/v1/projects/demo-king-rico/databases/(default)/documents/players/{uid}{path}?{mask}',data=json.dumps({'fields':{k:field(v) for k,v in data.items()}}).encode(),method='PATCH',headers={'Authorization':'Bearer owner','Content-Type':'application/json'})).read()
 def reload():page.reload();page.wait_for_function('window.__fc?._parkHook&&KingRicoCloud.player&&!document.querySelector("#kr-boot-screen")')
 # Conta que vinha da versão anterior: saldo, escudos e joias aparecem inteiros, no nível do saldo.
 old={'version':1,'revision':40,'lastOperationId':str(uuid.uuid4()),'playerRevision':3,'tickets':2,'spins':7,'cycleWagerUnits':7000,'wheel':None,'passes':{},'cedros':2,'economyV6':{'version':1,'rounds':300,'wageredUnits':300000,'paidUnits':280000,'tigerUnits':5000}}
 save('',{'balanceUnits':1234550,'peaches':3,'peachBank':{'count':3,'units':3000}});save('/park/state',old);reload()
 page.wait_for_function('document.querySelector(".kr-level b").textContent==="8"')
 assert page.evaluate('[__fc.shownBalance(),document.querySelector(".park-key-count-shield b").textContent,document.querySelector(".park-key-count-wheel b").textContent]')==[12345.5,'2/5','3/5']
 # Escolhe a próxima cena pelo salvo do diretor e confere tela contra conta. Com a janela aberta por cima, a joia espera a conferência.
 def play(balance=1000000,park={},**next_):
  save('',{'balanceUnits':balance,**({'peaches':park.pop('peaches')} if 'peaches' in park else {})})
  save('/park/state',{**park,'director':{'phase':'desce','anchor':balance-20000,'last':balance,'dry':0,'next':{'bala':99,'escudo':99,'vilao':99,'festa':99,'super':99,'mega':999,**next_}}})
  reload();page.evaluate('document.body.insertAdjacentHTML("beforeend",\'<div id="janela" role="dialog" style="position:fixed;left:0;top:0;width:2px;height:2px"></div>\')')
  page.wait_for_function(livre);rev=page.evaluate('KingRicoCloud.player.revision')
  page.locator('[data-spin-btn]').click();page.wait_for_function('r=>KingRicoCloud.player.revision>r',arg=rev,timeout=15000)
  deadline=60
  while not page.evaluate(livre) and deadline>0:
   for name in ('JOGAR DADO','CONTINUAR'):
    button=page.get_by_role('button',name=name,exact=True)
    if button.count() and button.first.is_enabled():button.first.click()
   page.wait_for_timeout(500);deadline-=.5
  out=page.evaluate('({x:__fc._cloudSpin.outcome,shown:__fc.shownBalance(),saved:KingRicoCloud.player.balance,gems:KingRicoCloud.player.peaches,shields:KingRicoCloud.park.cedros,offer:!!KingRicoCloud.park.offer})')
  assert deadline>0,out;assert abs(out['shown']-out['saved'])<.001,out
  return out
 blast=play(super=0);assert blast['x']['cascade']['steps'][0] and any(s['blast'] for s in blast['x']['cascade']['steps']),blast['x']
 shield=play(park={'cedros':2,'peaches':0},vilao=0);assert shield['x'].get('defense') or shield['x'].get('ray'),shield['x']
 # Sem escudo nem joia só o Tony vem, e leva o número do dado em apostas.
 thief=play(park={'cedros':0,'peaches':0},vilao=0);assert thief['x']['tony']['stolenUnits']==1000*thief['x']['tony']['dice']['value'],thief['x']
 # A joia guardada troca duas peças sozinha e paga na conta. As aulas do começo são só da prévia.
 for _ in range(12):
  gem=play(park={'cedros':0,'peaches':2})
  if gem['offer']:break
 page.get_by_role('button',name='A joia vai trocar').wait_for(timeout=8000);page.wait_for_timeout(1300);assert page.evaluate('KingRicoCloud.player.peaches')==2 and page.locator('.kr-aula').count()==0
 page.evaluate('document.getElementById("janela").remove()')
 page.wait_for_function('KingRicoCloud.player.peaches===1',timeout=8000);page.wait_for_timeout(1500);page.wait_for_function(livre,timeout=30000)
 # Paga em moedas ou rende um escudo, e a tela mostra exatamente o que a conta guardou.
 done=page.evaluate('({x:__fc._cloudSpin.outcome,shown:__fc.shownBalance(),saved:KingRicoCloud.player.balance,shields:KingRicoCloud.park.cedros||0,badge:document.querySelector(".park-key-count-shield b").textContent})')
 assert done['x']['swap'] and (done['x']['winUnits']>=1000 or done['x']['cedarAward']==1),done
 assert abs(done['shown']-done['saved'])<.001 and abs(done['saved']-gem['saved']-done['x']['winUnits']/100)<.001,(gem['saved'],done)
 assert done['shields']==(gem['shields'] or 0)+done['x']['cedarAward'] and done['badge']==f"{done['shields']}/5",done
 page.screenshot(path='work/circus-live-swap.png')
 # A guarded fifth wheel opens full screen, spins once and pays the confirmed prize.
 wheel=str(uuid.uuid4())
 state={'id':wheel,'roundId':wheel,'economyVersion':6,'prizeVersion':4,'baseUnits':500,'pockets':[10,2,4,2,6,4,2,8,4,2,6,4,2],'result':None}
 save('/park/state',{'wheel':state});reload()
 spin=page.locator('[data-wheel-spin]');spin.wait_for(timeout=20000);page.wait_for_timeout(1500)
 before=page.evaluate('KingRicoCloud.player.balance');page.screenshot(path='work/circus-live-wheel.png')
 spin.click();page.wait_for_function('document.querySelector(".park-wheel-machine.is-won")',timeout=20000)
 page.screenshot(path='work/circus-live-wheel-won.png')
 prize=page.evaluate('KingRicoPark.state.wheel.result');assert prize['multiplier'] in state['pockets'] and prize['extraUnits']==500*prize['multiplier'],prize
 page.locator('.park-wheel-machine.is-won').wait_for(state='detached',timeout=30000)
 page.wait_for_function('v=>KingRicoPark.state.wheel===null&&Math.abs(__fc.balance()-v)<.001',arg=before+prize['extraUnits']/100,timeout=20000)
 assert not errors,errors
 assert not missing,missing
 print(json.dumps({'realEmulatedWallet':True,'balance':r['player']['balance'],'authPersists':True,'noTestControls':True,'wheel':prize['multiplier'],'missing':missing,'errors':errors}),flush=True)
 browser.close()
