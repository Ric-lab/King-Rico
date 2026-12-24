"""Primeira vez no jogo: abre com 5 escudos e 5 joias e os dois primeiros giros ensinam a troca e a defesa, uma vez só."""
from helpers.daily_reward import collect_daily
from helpers.circus import force,pick,settled
from playwright.sync_api import sync_playwright
import os,json
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
FRASES=[None,'A esmeralda troca duas peças e faz a trinca!','O escudo barra o Tony e salva suas moedas!']
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 for mode,size in [('no-preference',(390,844)),('reduce',(360,640))]:
  page=b.new_context(viewport={'width':size[0],'height':size[1]},reduced_motion=mode).new_page();errors=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  def ready():page.wait_for_function('window.__fc?._parkHook&&document.querySelector(".kr-factor")');collect_daily(page);settled(page)
  spin=lambda:page.locator('[data-spin-btn]').click()
  aula=page.locator('.kr-aula');counts=lambda:[page.locator(f'.park-key-count-{k} b').text_content() for k in ('shield','wheel')]
  def quando(tipo):page.wait_for_function('t=>__fc._parkMotionLog.some(m=>m.type===t)',arg=tipo,timeout=20000);return page.evaluate('t=>__fc._parkMotionLog.filter(m=>m.type===t).at(-1).at',tipo)
  def frase(n):
   aula.wait_for(timeout=20000);page.wait_for_timeout(400);assert aula.inner_text().strip()==FRASES[n] and aula.count()==1
   # Cabe na barra: não cobre peça, não sai da tela e não encosta no SPIN.
   box,glass,button=aula.bounding_box(),page.locator('.park-reel-window-back').bounding_box(),page.locator('[data-spin-btn]').bounding_box()
   last=max(page.locator(f'[data-sym="{i}"]').bounding_box()['y']+page.locator(f'[data-sym="{i}"]').bounding_box()['height'] for i in (6,7,8))
   assert box['x']>=0 and box['x']+box['width']<=size[0] and box['y']>=last-2 and box['y']+box['height']<=button['y']+button['height']*.12,(box,last,button)
   assert aula.locator('span').evaluate('e=>e.offsetHeight<=e.parentElement.clientHeight-4&&e.scrollWidth<=e.offsetWidth'),'a frase cabe'
   page.screenshot(path=f'work/preview-aula-{n}-{mode}.png')
  page.goto(BASE+'/Preview/');ready();assert counts()==['5/5','5/5'],counts()
  start=page.evaluate('KingRicoCloud.player.balance')
  # 1ª: as duas peças acendem com a frase. Sem tocar em nada, a joia age depois de dar tempo de ler.
  spin();frase(1);assert page.locator('.kr-offer .kr-orb.kr-green').count()==2 and page.evaluate('__fc._cloudSpin.outcome.winUnits')==0
  offered=quando('swap:offer')
  if mode=='reduce':page.get_by_role('button',name='A joia vai trocar').click()  # Tocar nos rolos adianta a troca, não pula a lição.
  went=quando('swap:start')-offered;assert went<2600 if mode=='reduce' else 3100<went<4000,went
  aula.wait_for(state='detached',timeout=5000);settled(page)
  won=page.evaluate('__fc._cloudSpin.outcome.winUnits')/100;assert won>=45
  page.wait_for_function('v=>Math.abs(__fc.balance()-v)<.001',arg=start-10+won,timeout=15000);assert counts()==['5/5','4/5'],counts()
  # 2ª: o Tony aparece com a frase, e o escudo só sai depois.
  spin();frase(2);assert page.locator('.park-defense-scene').get_attribute('data-phase')=='warning' and counts()[0]=='5/5'
  x=page.evaluate('__fc._cloudSpin.outcome');assert x['defense']['against']=='tony' and x['tony']['stolenUnits']==0 and x['winUnits']>=1000
  aula.wait_for(state='detached',timeout=9000);page.wait_for_function('__fc._parkMotionLog.some(m=>m.type==="defense:land")',timeout=5000)
  page.wait_for_timeout(600);assert aula.count()==0  # A frase do escudo não volta, nem se a esmeralda agir depois dele.
  settled(page);depois=['4/5','3/5' if x.get('offer') else '4/5'];assert counts()==depois,counts()
  # Depois, só o sorteio, também depois de recarregar.
  page.reload();ready();assert counts()==depois,counts()
  spin();page.wait_for_function('n=>__fc._cloudSpin&&!__fc._cloudSpin.outcome.aula',arg=0,timeout=15000)
  page.wait_for_timeout(2500);assert aula.count()==0;settled(page)
  if mode=='no-preference':
   # Pelo 🎯 as aulas voltam do começo, com os contadores cheios, e no automático também ensinam.
   page.wait_for_function('!document.querySelector(".kr-offer")',timeout=15000);settled(page);page.reload();ready()
   pick(page,'Aulas do começo');page.evaluate('__fc.setState({auto:true},()=>__fc.doSpin())')
   frase(1);aula.wait_for(state='detached',timeout=9000);frase(2);troca=page.evaluate('!!__fc._cloudSpin.outcome.offer');page.evaluate('__fc.stopAuto()');aula.wait_for(state='detached',timeout=9000);settled(page)
   assert counts()==['4/5','3/5' if troca else '4/5'] and page.evaluate('KingRicoPark.state.aula')==2,counts()
   assert page.locator('#kr-preview-pick').count()==0
  assert not errors,errors
  print(json.dumps({'mode':mode,'leitura':round(went)}),flush=True);page.context.close()
 b.close()
