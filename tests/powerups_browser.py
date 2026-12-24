"""Shields and the swap gem counter: help, picker, collection, Tony/Tucker blocked, Ray stealing and Good Luck."""
from helpers.daily_reward import collect_daily
from helpers.circus import force,pick,settled,veterano
from playwright.sync_api import sync_playwright
import os,json
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':390,'height':844});errors=[];missing=[]
 veterano(page)
 page.on('pageerror',lambda e:errors.append(str(e)));page.on('response',lambda r:missing.append(r.url) if r.status>=400 else None)
 page.goto(BASE+'/circus?demo=off');page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
 page.locator('.park-key-count-shield').click();page.get_by_role('dialog',name='Escudos de defesa').wait_for();page.get_by_role('button',name='ENTENDI').click()
 page.get_by_role('button',name='Joias de troca',exact=True).click()
 help=page.get_by_role('dialog',name='Joias de troca',exact=True)
 assert 'Cabem 5' in help.inner_text() and 'troca sozinha duas peças' in help.inner_text(),help.inner_text()
 page.screenshot(path='work/preview-gem-counter-help.png');help.get_by_role('button',name='ENTENDI').click()
 assert page.locator('.park-key-count-wheel b').text_content()=='0/5'
 page.evaluate('KingRicoPreviewPicker()');picker=page.locator('#kr-preview-picker');picker.wait_for();text=picker.inner_text()
 for label in ['Sorteio normal','Escudo','Troca','Vira SUPER','Depois do prêmio','Ganhar joia']:assert label in text,text
 for old in ['Good Luck','bala','cofre','Cedro','Happeach','roleta','Controle','Abrir parque']:assert old not in text,text
 picker.get_by_role('button',name='FECHAR').click()
 force(page,grid=[5,5,5,0,2,6,8,10,2]);page.locator('[data-spin-btn]').click()
 page.wait_for_function('__fc._parkMotionLog?.some(x=>x.type==="clover:celebrate")&&document.querySelectorAll(".kr-trio>.kr-orb").length===3',timeout=15000)
 page.wait_for_timeout(300);page.screenshot(path='work/preview-shield-party.png')
 page.wait_for_function('__fc._parkMotionLog?.some(x=>x.type==="tickets:done")',timeout=20000)
 assert page.evaluate('KingRicoPark.state.cedros')==1
 assert page.locator('[data-tickets]').text_content()=='1/5'
 for kind in ['tony','tucker']:  # escudo NÃO defende o Ray (dono, 13/11)
  settled(page);before=page.evaluate('KingRicoCloud.player.balance')
  force(page,villain=kind,shields=2,shots=3);page.locator('[data-spin-btn]').click()
  page.locator('.park-defense-scene').wait_for(timeout=15000)
  assert page.locator('.park-key-count-shield b').text_content()=='2/5'
  assert page.locator('.park-defense-caption').count()==0
  assert page.evaluate('__fc._cloudSpin.outcome.defense.against')==kind
  assert abs(page.evaluate('KingRicoCloud.player.balance')-(before-10+page.evaluate('__fc._cloudSpin.outcome.winUnits')/100))<.001
  assert page.evaluate('KingRicoCloud.player.peaches')==3
  # A mesma cena da esmeralda, em azul (pedido do dono): o vilão do meio acende, o escudo pulsa ao lado e salta para a coroa,
  # o raio varre os rolos e as peças se cruzam. O risco vermelho já saiu.
  page.wait_for_function('document.querySelectorAll(".kr-power>.kr-orb.kr-blue").length===1&&document.querySelector(".kr-jewel.kr-blue img")',timeout=3000)
  page.wait_for_timeout(500);page.screenshot(path='work/preview-shield-defense-'+kind+'.png')
  assert page.locator('.park-defense-line').evaluate('n=>getComputedStyle(n).opacity')=='0'
  beam=page.wait_for_function('''()=>{const b=document.querySelector('.kr-sweep.kr-blue');if(!b||!document.querySelector('.kr-cast.kr-blue'))return false;
   const k=document.querySelector('.park-mascot [data-k=body]').getBoundingClientRect();return [Math.hypot(parseFloat(b.style.left)-k.x-k.width*.5016,parseFloat(b.style.top)-k.y-k.height*.1618)];}''',timeout=5000).json_value()
  assert beam[0]<4,('o raio sai da joia da coroa',beam)
  # O escudo quebra a trinca do vilão e fecha a do jogador: ela acende, paga pelo menos a aposta e a rodada segue.
  assert page.locator('.park-defense-scene').get_attribute('data-phase')=='impact' and page.locator('.park-key-count-shield b').text_content()=='1/5'
  page.locator('.park-defense-scene').wait_for(state='detached')
  page.wait_for_function('document.querySelectorAll(".kr-hot").length>=3',timeout=3000)
  x=page.evaluate('__fc._cloudSpin.outcome');assert x['winUnits']>=1000 and x['defense']['cell'] in x['cascade']['steps'][0]['cells'],x
  assert page.locator('[data-tickets]').text_content()=='1/5'
  at={m['type']:m['at'] for m in page.evaluate('__fc._parkMotionLog.filter(m=>m.type.startsWith("defense:"))')};took=at['defense:land']-at['defense:light']
  assert 1900<took<3300,('o ritmo é o da esmeralda: .95 s aceso e 1,1 s de voo, raio e cruzamento',took)
  # Depois do escudo a esmeralda também trabalha, se houver troca, e é tudo a mesma jogada.
  settled(page);extra=page.evaluate('__fc._cloudSpin.outcome.swap?__fc._cloudSpin.outcome.winUnits:0')/100;assert bool(x.get('offer'))==bool(extra)
  assert page.evaluate('[KingRicoCloud.player.balance,__fc.shownBalance(),KingRicoCloud.player.peaches]')==[before-10+x['winUnits']/100+extra]*2+[2 if extra else 3]
  assert page.locator('.kr-power,.kr-out,.kr-jewel-fly').count()==0
 # Tucker sem joia para levar: não gasta escudo nem joga dado.
 settled(page);force(page,villain='tucker',shields=1,shots=0);page.locator('[data-spin-btn]').click()
 empty=page.get_by_role('dialog',name='Tucker levou bônus',exact=True);empty.wait_for(timeout=15000)
 assert page.evaluate('__fc._cloudSpin.outcome.defense===undefined')
 assert page.locator('.park-villain-dice').count()==0
 empty.get_by_role('button',name='CONTINUAR').click()
 assert page.locator('[data-tickets]').text_content()=='1/5'
 # Ray: sem defesa; leva o que o dado mostrar dos 2 escudos guardados.
 settled(page);force(page,villain='ray',shields=2);page.locator('[data-spin-btn]').click()
 page.wait_for_function('__fc._cloudSpin?.outcome?.ray',timeout=15000)
 ray=page.evaluate('__fc._cloudSpin.outcome')
 assert not ray.get('defense') and ray['ray']['before']==2 and ray['ray']['stolen']==ray['ray']['dice']['value'],ray
 assert page.evaluate('KingRicoPark.state.cedros')==2-ray['ray']['stolen']
 page.get_by_role('button',name='JOGAR DADO',exact=True).click()
 page.locator('.park-tony-result').wait_for(timeout=15000)
 page.screenshot(path='work/preview-ray-steals-shields.png')
 page.locator('.park-tony-result').get_by_role('button',name='CONTINUAR').click();settled(page)
 # Good Luck está desligado no jogo, mas continua inteiro: trava símbolos na máquina e o giro de abertura também paga.
 force(page,grid=[10,10,10,0,2,6,8,0,2],luck=True);page.locator('[data-spin-btn]').click()
 page.wait_for_function('Boolean(__fc.state.feature)',timeout=20000)
 assert page.evaluate('__fc._cloudSpin.outcome.res.win')>0,'Full bar must also have a cash prize in its opening spin'
 feat=page.evaluate('__fc._cloudSpin.outcome.feature')
 assert feat['sym'] in [0,2,6,8,10] and feat['grid'].count(feat['sym'])>=3,feat
 page.wait_for_function('document.querySelectorAll(\'.park-reel-cell[data-held="true"]\').length>=1',timeout=15000)
 page.screenshot(path='work/preview-goodluck-held.png')
 assert not errors and not missing,(errors,missing)
 print(json.dumps({'shieldCollection':True,'defense':['tony','tucker'],'tuckerEmpty':True,'raySteals':True,'goodLuck':True}))
 b.close()
