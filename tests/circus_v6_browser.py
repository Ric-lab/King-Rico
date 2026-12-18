"""V6: archive redirects, six cash symbols, actual cedar collection, Tony/Tucker defenses and Ray stealing cedars."""
from helpers.daily_reward import collect_daily
from helpers.circus import draws_for_grid
from playwright.sync_api import sync_playwright
import os,json
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':390,'height':844});errors=[];missing=[]
 page.on('pageerror',lambda e:errors.append(str(e)));page.on('response',lambda r:missing.append(r.url) if r.status>=400 else None)
 def ready():
  page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
 page.goto(BASE+'/circus?demo=off&slot=8');ready()
 assert page.evaluate('KingRicoCloud.slotVersion')==8 # ?slot=8: grade forçada
 assert page.locator('.kr-hud-park').count()==0
 page.locator('.park-key-count-shield').click();page.get_by_role('dialog',name='Escudos de defesa').wait_for();page.get_by_role('button',name='ENTENDI').click()
 assert page.locator('.park-meter-goal .park-goal-cloud').count()==0
 assert not page.locator('.park-basket').is_visible()
 assert page.locator('.park-basket [data-wheels]').text_content()=='0/5'
 page.evaluate('KingRicoPreviewPicker()')
 picker=page.locator('#kr-preview-picker')
 picker.wait_for()
 picker_text=picker.inner_text()
 for label in ['Escudo','Good Luck (barra cheia)','Completar 5 roletas']:
  assert label in picker_text,picker_text
 assert 'Cedro' not in picker_text and 'Happeach' not in picker_text,picker_text
 picker.get_by_role('button',name='FECHAR').click()
 page.evaluate('''values=>{const fetch=window.fetch;window.fetch=async(u,o)=>{const d=o?.body&&JSON.parse(o.body);if(d?.action!=='spin'||!values)return fetch(u,o);const q=values;values=null;const random=Math.random;let i=0;Math.random=()=>q[i++]??.99;try{return await fetch(u,o)}finally{Math.random=random}}}''',draws_for_grid([5,5,5,0,2,6,8,10,2]))
 page.locator('[data-spin-btn]').click()
 page.wait_for_function('__fc._parkCloverCelebrating&&__fc.state.winDim&&__fc.state.winCells.length>=3&&__fc.state.winLines.length>0',timeout=15000)
 page.wait_for_timeout(300)
 page.screenshot(path='work/preview-clover-gold-party.png')
 page.wait_for_function('__fc._parkMotionLog?.some(x=>x.type==="tickets:done")',timeout=20000)
 assert page.evaluate('KingRicoPark.state.cedros')==1
 assert page.locator('[data-tickets]').text_content()=='1/5'
 page.screenshot(path='work/preview-cedar-collected.png')
 for kind,draw in [('tony',0),('tucker',.305)]:  # trevo NÃO defende o Ray (dono, 13/11)
  page.evaluate('''()=>{const k='kingRico.parque.mobile-preview.v1',s=JSON.parse(localStorage.getItem(k));s.park.cedros=2;s.park.economyV6={version:1,rounds:0,wageredUnits:0,paidUnits:1000000,tigerUnits:0};const p=s.records.find(([k])=>k==='players/preview')[1];p.peaches=3;p.peachBank={count:3,units:3000};localStorage.setItem(k,JSON.stringify(s));}''')
  page.reload();ready()
  page.evaluate('''r=>{const fetch=window.fetch;window.fetch=async(u,o)=>{const d=o?.body&&JSON.parse(o.body);if(d?.action!=='spin')return fetch(u,o);const random=Math.random;Math.random=()=>r;try{return await fetch(u,o)}finally{Math.random=random}}}''',draw)
  before=page.evaluate('KingRicoCloud.player.balance');page.locator('[data-spin-btn]').click()
  page.locator('.park-defense-scene').wait_for(timeout=15000)
  assert page.locator('.park-defense-caption').count()==0
  assert page.evaluate('__fc._cloudSpin.outcome.defense.against')==kind
  assert page.evaluate('KingRicoCloud.player.balance')==before-10+page.evaluate('__fc._cloudSpin.outcome.winUnits')/100
  assert page.evaluate('KingRicoCloud.player.peaches')==3
  page.screenshot(path='work/preview-cedar-defense-'+kind+'.png')
  page.locator('.park-defense-scene').wait_for(state='detached')
  assert page.locator('[data-tickets]').text_content()=='1/5'
 # Tucker com 0 roletas guardadas ainda deve ser bloqueado pelo trevo
 page.evaluate('''()=>{const k='kingRico.parque.mobile-preview.v1',s=JSON.parse(localStorage.getItem(k));s.park.cedros=1;const p=s.records.find(([k])=>k==='players/preview')[1];p.peaches=0;p.peachBank={count:0,units:0};localStorage.setItem(k,JSON.stringify(s));}''')
 page.reload();ready()
 page.evaluate('KingRicoPreviewPicker()');page.locator('#kr-preview-picker').get_by_role('button',name='Tucker Toucan').click()
 page.locator('[data-spin-btn]').click()
 page.get_by_role('dialog',name='Tucker levou roletas',exact=True).wait_for(timeout=15000)
 assert page.evaluate('__fc._cloudSpin.outcome.defense===undefined')
 assert page.locator('.park-villain-dice').count()==0
 page.get_by_role('dialog',name='Tucker levou roletas',exact=True).get_by_role('button',name='CONTINUAR').click()
 assert page.locator('[data-tickets]').text_content()=='1/5'
 page.evaluate('KingRicoPreviewPicker()');page.locator('#kr-preview-picker').get_by_role('button',name='Aleatório').click()
 # Ray: sem defesa; leva 1 a 2 dos 2 trevos guardados
 page.evaluate('''()=>{const k='kingRico.parque.mobile-preview.v1',s=JSON.parse(localStorage.getItem(k));s.park.cedros=2;s.park.economyV6={version:1,rounds:0,wageredUnits:0,paidUnits:1000000,tigerUnits:0};localStorage.setItem(k,JSON.stringify(s));}''')
 page.reload();ready()
 page.evaluate('''r=>{const fetch=window.fetch;window.fetch=async(u,o)=>{const d=o?.body&&JSON.parse(o.body);if(d?.action!=='spin')return fetch(u,o);const random=Math.random;Math.random=()=>r;try{return await fetch(u,o)}finally{Math.random=random}}}''',.315)
 page.locator('[data-spin-btn]').click()
 page.wait_for_function('__fc._cloudSpin?.outcome?.ray',timeout=15000)
 ray=page.evaluate('__fc._cloudSpin.outcome')
 assert not ray.get('defense') and ray['ray']['before']==2 and ray['ray']['stolen']==min(2,ray['ray']['dice']['value']),ray
 assert page.evaluate('KingRicoPark.state.cedros')==2-ray['ray']['stolen']
 page.get_by_role('button',name='JOGAR DADO',exact=True).click()
 page.locator('.park-tony-result').wait_for(timeout=15000)
 page.screenshot(path='work/preview-ray-steals-cedars.png')
 page.locator('.park-tony-result').get_by_role('button',name='CONTINUAR').click()
 page.wait_for_function('!__fc._cfRun',timeout=15000)
 # Good Luck (barra cheia): trava símbolos na máquina e não mostra o halo antigo da cesta
 page.evaluate('KingRicoPreviewPicker()');page.locator('#kr-preview-picker').get_by_role('button',name='Good Luck (barra cheia)').click()
 page.locator('[data-spin-btn]').click()
 page.wait_for_function('Boolean(__fc.state.feature)',timeout=15000)
 assert page.evaluate('document.querySelectorAll("[style*=fcHalo]").length')==0
 assert page.evaluate('__fc._cloudSpin.outcome.res.win')>0,'Full bar must also have a cash prize in its opening spin'
 feat=page.evaluate('__fc._cloudSpin.outcome.feature')
 assert feat['sym'] in [0,2,6,8,10] and feat['grid'].count(feat['sym'])>=3,feat
 page.wait_for_function('document.querySelectorAll(\'.park-reel-cell[data-held="true"]\').length>=1',timeout=15000)
 page.screenshot(path='work/preview-goodluck-held.png')
 page.wait_for_function('!__fc.state.feature&&!__fc._cfRun&&!__fc.cloudBusy()&&!document.querySelector(".park-bigwin-flight")&&(!document.querySelector("[data-bigwin-modal]")||getComputedStyle(document.querySelector("[data-bigwin-modal]")).visibility==="hidden")',timeout=60000)
 # Completar 5 roletas: o contador .park-basket deve subir junto com as cordas
 page.evaluate('KingRicoPreviewPicker()');page.locator('#kr-preview-picker').get_by_role('button',name='Completar 5 roletas').click()
 page.locator('[data-spin-btn]').click()
 page.wait_for_function('document.querySelector(".park-hoist-deck")?.dataset.hoist==="wheel"',timeout=20000)
 assert page.evaluate('__fc._cloudSpin.outcome.res.win')>0,'Fifth wheel must also have a cash prize in its opening spin'
 assert page.locator('.park-villain-zoom').count()==0,'Zoom image is removed once the wheel is open'
 page.screenshot(path='work/preview-wheel-hoist.png')
 page.evaluate('''()=>{const k='kingRico.parque.mobile-preview.v1',s=JSON.parse(localStorage.getItem(k));s.park.wheel=null;localStorage.setItem(k,JSON.stringify(s));}''')
 # Storage cleanup alone does not dismiss the live fullscreen scene. Reload before using the picker.
 page.reload();ready()
 page.evaluate('KingRicoPreviewPicker()');page.locator('#kr-preview-picker').get_by_role('button',name='Aleatório').click()
 for route in ['park','fingo','flying-clown','bounce']:  # penalty voltou: o controle abre esse jogo
  page.goto(BASE+'/'+route);ready();assert 'Fortune%20Circus.dc.html' in page.url
  assert page.locator('[data-ticket],.kr-hud-park').count()==0
 page.goto(BASE+'/circus?demo=cedar');ready()
 previous=page.evaluate('KingRicoPark.state.cedros||0');page.locator('[data-spin-btn]').click()
 page.wait_for_function('__fc._parkMotionLog?.some(x=>x.type==="tickets:done")',timeout=20000)
 assert page.evaluate('KingRicoPark.state.cedros')==min(5,previous+1)
 page.screenshot(path='work/preview-circus-v6.png')
 assert not errors and not missing,(errors,missing)
 print(json.dumps({'cloverCollection':True,'defense':['tony','tucker','tuckerZeroWheels'],'basketHoistsWithRopes':True,'rayStealsClovers':True,'archivedRoutes':True,'errors':errors,'missing':missing}))
 b.close()
