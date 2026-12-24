"""Wireframe v7: joined prize plaque, aligned cabinet and reachable spin on phones."""
import os,json,base64
from playwright.sync_api import sync_playwright
from helpers.daily_reward import collect_daily
from helpers.circus import br_money,settled,veterano
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 for w,h in [(320,740),(390,844),(412,915),(393,700)]:
  page=b.new_page(viewport={'width':w,'height':h});errors=[];missing=[]
  veterano(page)
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('response',lambda r:missing.append(r.url) if r.status>=400 else None)
  page.goto(BASE+'/circus?demo=cape');page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
  def rect(s):return page.locator(s).first.evaluate('n=>{const {x,y,width,height}=n.getBoundingClientRect();return {x,y,width,height};}')
  prize=rect('.park-prize-value');cloud=rect('.park-part-prize')
  assert abs(cloud['width']-prize['width'])<1 and abs(cloud['height']-prize['height'])<1,(cloud,prize)
  frame=rect('.park-reel-frame');spin=rect('[data-spin-btn]')
  assert page.locator('#kr-ad-banner').count()==0
  stage=rect('.park-circus-stage');scale=stage['width']/453
  inside=lambda r:0<=r['x'] and r['x']+r['width']<=w and 0<=r['y'] and r['y']+r['height']<=h
  middle=lambda r:abs(r['x']+r['width']/2-stage['x']-stage['width']/2)<4*scale
  bottom=lambda r:r['y']+r['height']
  king=rect('.park-mascot');wheel=rect('.kr-wheel');win=rect('.kr-factor');sure=rect('.kr-sure')
  # From top to bottom: half wheel behind the King, slot, WIN display, SPIN and SURE WIN, all centred.
  # Nothing of the wheel reaches the balance and menu row, and the hand with the sceptre shows above the slot.
  for name,box in dict(king=king,slot=frame,win=win,spin=spin,sure=sure).items():assert inside(box) and middle(box),(w,name,box)
  assert .84<frame['width']/stage['width']<.88 or h/w<1.8,(frame,stage)
  assert wheel['y']<king['y'] and all(frame['y']<bottom(r)<frame['y']+.15*frame['height'] for r in (wheel,king)),(wheel,king,frame)
  head=max(bottom(rect(s)) for s in ('.kr-hud-balance','.kr-menu-button'));tip=rect('.kr-wheel .park-wheel-pointer')
  assert tip['y']>=head-.6,('wheel under the balance row',head,tip)
  # Roleta inteiriça: o número de cima cabe entre a ponta do ponteiro e a coroa (dono, 23/12).
  assert tip['width']<=38.5*scale and tip['width']>1.5*tip['height'] and tip['height']<=23.5*scale,('ponteiro: largo, sem crescer na altura',tip)
  near=page.evaluate('''()=>{const b=[...document.querySelectorAll('.kr-wheel .park-wheel b')].map(n=>n.getBoundingClientRect()).sort((p,q)=>p.y-q.y)[0];return {y:b.y,height:b.height};}''')
  ink=.18*near['height'];print((w,h),'pointer/number',round(near['y']+ink-bottom(tip),1))
  assert near['y']+ink>=bottom(tip)-1,('pointer over the number',near,tip)
  # O dono pediu a roleta crescendo para os lados, sem subir: o aro ocupa a maior parte da largura da slot.
  rim=rect('.kr-wheel .park-wheel-rim');print((w,h),'rim/slot',round(rim['width']/frame['width'],2));assert .68<rim['width']/frame['width']<=1,('wheel too narrow',rim,frame)
  # A ponta da coroa fica a 3,4% do topo da caixa do corpo.
  body=rect('.park-mascot [data-k=body]')
  crown=body['y']+.034*body['height']-bottom(near)+ink;print((w,h),'crown gap',round(crown,1));assert crown>2.5,('crown on the number',crown,body,near)
  hand=body['y']+.65*body['height'];assert hand<frame['y']-8*scale,('sceptre hand hidden',hand,frame)
  assert 12<(spin['y']-bottom(win))/scale<34,('slot too close to SPIN',win,spin)
  assert 3<(win['y']-bottom(frame))/scale<9,(win,frame)
  assert bottom(win)<spin['y'] and spin['y']<sure['y'] and h*.03<h-bottom(sure)<h*.16,(win,spin,sure)
  # O SURE WIN é da arte da base: o botãozinho cai dentro do trilho entalhado, e a base acende quando liga.
  knob=rect('.kr-knob circle');slope=rect('.park-spin-rim')
  assert knob['y']>slope['y']+.68*slope['height'] and bottom(knob)<bottom(slope) and page.locator('.kr-sure text').count()==0,(knob,slope)
  for kind,step in [('shield','minus'),('wheel','plus')]:
   counter=rect('.park-key-count-'+kind);bet=rect('.park-bet-'+step)
   assert inside(counter) and inside(bet) and bottom(frame)<=counter['y']+1 and bottom(counter)<bet['y']+1,(counter,bet)
  assert page.locator('.park-reel-edge:visible').count()==0
  assert page.locator('[data-sym]').count()==9
  assert page.evaluate('KingRicoViewport.height===innerHeight')
  assert page.evaluate('KingRicoReelTape.HEIGHT===512')
  assert page.locator('.park-mascot').is_visible(),'Permanent reactive King'
  geometry=page.evaluate("""()=>{
   const f=__fc,stage=document.querySelector('.park-circus-stage'),hud=document.querySelector('.kr-hud-row'),ad=document.querySelector('.kr-hud-ad');
   const sc=parseFloat(getComputedStyle(hud).getPropertyValue('--kr-hud-px-scale'))||1;
   f.spinFx('prebuild');const old=f._pulse,frame=f.reelFrameBox();
   const body=document.querySelector('.park-cabinet-body'),before=body.style.transform;
   body.style.transform='translateY(-31px) scale(1.02)';f.spinFx('prebuild');
   const rebuilt=f._pulse!==old&&!old.host.isConnected&&!old.launch.isConnected;
   body.style.transform=before;f.spinFx(false);
   const wave=f._pulse.wave.getAnimations()[0];
   wave.pause();wave.currentTime=110;
   const cap=document.querySelector('.park-spin-face').getBoundingClientRect(),ring=f._pulse.wave.getBoundingClientRect();
   const centered=Math.hypot(cap.x+cap.width/2-ring.x-ring.width/2,cap.y+cap.height/2-ring.y-ring.height/2)<1;
   f.spinFx(true);
   for(const a of f._pulse.host.getAnimations({subtree:true})){a.pause();a.currentTime=150;}
   const r=document.querySelector('.park-reel-frame').getBoundingClientRect(),host=f.fxRef.current.getBoundingClientRect(),scale=host.width/f.fxRef.current.offsetWidth;
   const light=f._pulse.host.getBoundingClientRect();
   return {centered,aligned:['left','top','right','bottom'].every(k=>Math.abs(light[k]-r[k])<1),rebuilt,frame:f.reelFrameBox(),expected:{x:(r.x-host.x)/scale,y:(r.y-host.y)/scale,width:r.width/scale,height:r.height/scale},
    glow:[parseFloat(f._pulse.glow.style.width)-2*f._pulse.PAD,parseFloat(f._pulse.glow.style.height)-2*f._pulse.PAD],
    heroTop:parseFloat(getComputedStyle(document.querySelector('.park-mascot')).top),prizeTop:parseFloat(getComputedStyle(document.querySelector('.park-prize-block')).top)};
  }""")
  assert geometry['centered'] and geometry['rebuilt'] and geometry['aligned'],geometry
  for k in ['x','y','width','height']:assert abs(geometry['frame'][k]-geometry['expected'][k])<.1,geometry
  for got,want in zip(geometry['glow'],[geometry['frame']['width'],geometry['frame']['height']]):assert abs(got-want)<.1,geometry
  assert abs(geometry['prizeTop']-154)<.1,geometry
  ad=rect('.kr-hud-ad')
  assert ad['y']+ad['height']<frame['y'],(ad,frame)
  page.screenshot(path=f'work/preview-layout-live-pulse-{w}.png')
  page.evaluate('[__fc._pulse.host,__fc._pulse.launch].forEach(n=>n.getAnimations({subtree:true}).forEach(a=>a.cancel()))')
  shells=page.locator('.park-reel-shell').all()
  widths=[n.bounding_box()['width'] for n in shells]
  assert all(n.evaluate('e=>getComputedStyle(e).boxShadow')=='none' for n in shells),'All paper faces need identical lighting'
  assert max(widths)-min(widths)<.1,('Unequal tapes',widths)
  for shell in shells:
   r=shell.bounding_box()
   assert r['x']>=frame['x']-1 and r['x']+r['width']<=frame['x']+frame['width']+1,(frame,r)
   assert r['y']>=frame['y']-1 and r['y']+r['height']<=frame['y']+frame['height']+1,(frame,r)
  # The Good Luck gold covers each paper; the dark veil stays off (owner: no darkening).
  assert page.locator('.park-grid-shade').evaluate_all('ns=>ns.every(n=>getComputedStyle(n).visibility==="hidden")')
  page.evaluate('__fc.setState({goldGrid:true})')
  for i,shell in enumerate(shells):
   paper=shell.bounding_box();fx=rect('.park-reel-fx-column.park-reel-shell-'+str(i))
   for key in ['x','y','width','height']:assert abs(paper[key]-fx[key])<1,(paper,fx)
   for overlay in ['.park-grid-shade','.park-grid-gold']:
    mask=rect('.park-reel-fx-column.park-reel-shell-'+str(i)+' '+overlay)
    for key in ['y','height']:assert abs(mask[key]-fx[key])<1,(fx,mask)
    assert mask['x']<=fx['x'] and mask['x']+mask['width']>=fx['x']+fx['width'],(fx,mask)
    assert mask['width']-fx['width']<6*scale,(fx,mask)
  page.screenshot(path=f'work/preview-layout-gold-{w}.png')
  page.evaluate('__fc.setState({goldGrid:false})')
  assert not page.locator('.park-basket').is_visible()
  page.screenshot(path=f'work/preview-layout-idle-{w}.png')
  page.wait_for_function('!__fc.cloudBusy()&&!__fc.state.balPending')
  page.get_by_role('button',name='Abrir menu',exact=True).click()
  page.get_by_role('button',name='Tabela de pagamentos',exact=True).click()
  sheet=page.locator('[data-overlay="pays"]');sheet.wait_for();page.wait_for_timeout(250)
  assert sheet.locator('[data-pay-specials]').inner_text().strip()=='','Specials must have no captions'
  assert sheet.locator('.park-pay-wheel').get_attribute('aria-label')=='Bônus guardados'
  # Both bonus pictures are the emerald of the current game, never the retired wheel.
  assert sheet.locator('.park-pay-wheel').evaluate('e=>getComputedStyle(e).maskImage.includes("gem-swap-emerald-v1.webp")')
  assert sheet.locator('.park-pay-bonus').evaluate('e=>getComputedStyle(e).backgroundImage.includes("gem-swap-emerald-v1.webp")')
  assert page.locator('.park-bet-step,.park-key-count').evaluate_all('ns=>ns.length===4&&ns.every(n=>getComputedStyle(n).visibility==="hidden")'),'Game controls must stay behind the payment sheet'
  page.screenshot(path=f'work/preview-paytable-clean-{w}.png')
  sheet.get_by_text('OK',exact=True).click()
  page.get_by_role('button',name='Fechar menu',exact=True).click()
  assert page.locator('.park-bet-step,.park-key-count').evaluate_all('ns=>ns.every(n=>getComputedStyle(n).visibility==="visible")')
  if w==390:
   page.locator('[data-spin-btn]').click()
   page.wait_for_function('document.querySelector(".kr-factor").hasAttribute("data-paid")',timeout=15000);page.wait_for_timeout(500)
   prize=rect('.kr-factor');digits=page.locator('.kr-factor output i')
   # Visor rosa só na hora do prêmio; parado, neutro, com o valor ainda à vista.
   assert page.locator('.kr-factor').evaluate('e=>e.hasAttribute("data-win")&&getComputedStyle(e,"::after").opacity==="0"')
   assert page.locator('.park-mascot').is_visible()
   assert digits.count()>0 and page.locator('.kr-factor output>span').text_content()==br_money(page.evaluate('__fc._cloudSpin.outcome.winUnits')/100).removesuffix(',00')
   for n in digits.all():
    text=n.bounding_box();assert prize['x']<text['x'] and text['x']+text['width']<prize['x']+prize['width'] and prize['y']<text['y']+1 and text['y']+text['height']<prize['y']+prize['height']+1,(prize,text)
   page.screenshot(path='work/preview-layout-win.png')
   settled(page);page.wait_for_function('!document.querySelector(".kr-factor").hasAttribute("data-win")&&getComputedStyle(document.querySelector(".kr-factor"),"::after").opacity==="1"',timeout=5000)
   assert page.locator('.kr-factor output>span').text_content()!='0'
  if w==390:
   page.evaluate('KingRicoPreviewPicker()');picker=page.locator('#kr-preview-picker');text=picker.inner_text()
   assert 'Trevo' not in text and 'Escudo' in text and 'Vira SUPER' in text,text
   page.screenshot(path='work/preview-picker-updated.png')
   stock=page.evaluate('KingRicoCloud.player.peaches');assert stock<5,stock
   picker.get_by_role('button',name='Ganhar joia',exact=True).click();page.locator('[data-spin-btn]').click()
   page.wait_for_function('document.querySelector(".kr-factor output>span").textContent==="0"',timeout=5000)
   page.wait_for_function('n=>KingRicoCloud.player.peaches===n',arg=stock+1);assert page.evaluate('__fc._cloudSpin.outcome.res.peach.length')==1
   # A joia ganha pousa no contador e, se houver troca boa, já sai dele na mesma jogada.
   page.wait_for_function('t=>document.querySelector(".park-key-count-wheel b").textContent===t',arg=f'{stock+1}/5',timeout=15000)
   settled(page);used=page.evaluate('!!__fc._cloudSpin.outcome.swap')
   page.wait_for_function('t=>document.querySelector(".park-key-count-wheel b").textContent===t',arg=f'{stock+1-used}/5',timeout=3000)
   assert page.evaluate('KingRicoPark.state.wheel===null')
  assert not errors and not missing,(errors,missing)
  print(json.dumps({'phone':[w,h],'joinedPrize':True,'alignedDrums':True,'spinTop':round(spin['y']),'errors':errors}),flush=True)
  page.close()
 b.close()
