"""Wireframe v7: joined prize plaque, aligned cabinet and reachable spin on phones."""
import os,json,base64
from playwright.sync_api import sync_playwright
from helpers.daily_reward import collect_daily
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 for w,h in [(320,740),(390,844),(412,915),(393,700)]:
  page=b.new_page(viewport={'width':w,'height':h});errors=[];missing=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('response',lambda r:missing.append(r.url) if r.status>=400 else None)
  page.goto(BASE+'/circus?demo=ticket');page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
  def rect(s):return page.locator(s).first.evaluate('n=>{const {x,y,width,height}=n.getBoundingClientRect();return {x,y,width,height};}')
  prize=rect('.park-prize-value');cloud=rect('.park-part-prize')
  assert cloud['width']>prize['width'] and cloud['height']>prize['height'],(cloud,prize)
  frame=rect('.park-reel-frame');spin=rect('[data-spin-btn]')
  assert page.locator('#kr-ad-banner').count()==0
  assert frame['width']>.95*rect('.park-circus-stage')['width'],frame
  assert page.locator('.park-reel-edge:visible').count()==0
  assert page.locator('[data-sym]').count()==9
  assert page.evaluate('KingRicoViewport.height===innerHeight')
  assert page.evaluate('KingRicoReelTape.HEIGHT===512')
  scale=rect('.park-circus-stage')['width']/453
  prize_gap=(frame['y']-prize['y']-prize['height'])/scale
  button_gap=(spin['y']-frame['y']-frame['height'])/scale
  assert page.locator('.park-prize-block').is_visible(),'Cloud win must remain visible'
  assert abs(prize['x']+prize['width']/2-w/2)<4,(w,prize)
  assert prize['y']+prize['height']+8*scale<frame['y'],(prize,frame)
  assert not page.locator('.park-mascot').is_visible(),'Mascot removed from the main screen'
  assert 40<button_gap<85,button_gap  # owner red-line reference: breathing room; controls keep their positions
  assert .65*h<spin['y']<.80*h,(h,spin)
  assert spin['y']+spin['height']<.96*h,(h,spin)
  geometry=page.evaluate("""()=>{
   const f=__fc,stage=document.querySelector('.park-circus-stage'),hud=document.querySelector('.kr-hud-row'),ad=document.querySelector('.kr-hud-ad');
   const sc=parseFloat(getComputedStyle(hud).getPropertyValue('--kr-hud-px-scale'))||1;
   f.spinFx('prebuild');const old=f._pulse,frame=f.reelFrameBox();
   const body=document.querySelector('.park-cabinet-body'),before=body.style.transform;
   body.style.transform='translateY(-31px) scale(1.02)';f.spinFx('prebuild');
   const rebuilt=f._pulse!==old&&!old.host.isConnected;
   body.style.transform=before;f.spinFx(true);
   for(const a of f._pulse.host.getAnimations({subtree:true})){a.pause();a.currentTime=150;}
   const r=document.querySelector('.park-reel-frame').getBoundingClientRect(),host=f.fxRef.current.getBoundingClientRect(),scale=host.width/f.fxRef.current.offsetWidth;
   return {rebuilt,frame:f.reelFrameBox(),expected:{x:(r.x-host.x)/scale,y:(r.y-host.y)/scale,width:r.width/scale,height:r.height/scale},
    glow:[parseFloat(f._pulse.glow.style.width)-2*f._pulse.PAD,parseFloat(f._pulse.glow.style.height)-2*f._pulse.PAD],
    heroTop:parseFloat(getComputedStyle(document.querySelector('.park-mascot')).top),prizeTop:parseFloat(getComputedStyle(document.querySelector('.park-prize-block')).top),
    adTop:parseFloat(getComputedStyle(ad).top),adExpected:Math.max(66,34.5+22/sc+4)+30};
  }""")
  assert geometry['rebuilt'],geometry
  for k in ['x','y','width','height']:assert abs(geometry['frame'][k]-geometry['expected'][k])<.1,geometry
  for got,want in zip(geometry['glow'],[geometry['frame']['width'],geometry['frame']['height']]):assert abs(got-want)<.1,geometry
  assert abs(geometry['prizeTop']-94)<.1,geometry
  assert abs(geometry['adTop']-geometry['adExpected'])<.1,geometry
  page.screenshot(path=f'work/preview-layout-live-pulse-{w}.png')
  page.evaluate('__fc._pulse.host.getAnimations({subtree:true}).forEach(a=>a.cancel())')
  shells=page.locator('.park-reel-shell').all()
  widths=[n.bounding_box()['width'] for n in shells]
  assert all(n.evaluate('e=>getComputedStyle(e).boxShadow')=='none' for n in shells),'All paper faces need identical lighting'
  assert max(widths)-min(widths)<.1,('Unequal tapes',widths)
  stage=rect('.park-circus-stage')
  rim=page.locator('.park-reel-frame').evaluate('n=>getComputedStyle(n).borderImageWidth').split()
  assert [float(v.removesuffix('px')) for v in (rim*2 if len(rim)==2 else rim)]==[10,0,10,0],rim
  for i,shell in enumerate(shells):
   r=shell.bounding_box()
   if i==0:assert abs(r['x']+2)<.25,(stage,r)
   elif i==2:assert abs(r['x']+r['width']-(w+2))<.25,(stage,r)
   else:assert r['x']>=frame['x']+2 and r['x']+r['width']<=frame['x']+frame['width']-2,(frame,r)
   assert r['y']>=frame['y'] and r['y']+r['height']<=frame['y']+frame['height']+1,(frame,r)
  # Shade/gold cover the whole white panel, including the former border padding.
  page.evaluate('__fc.setState({goldGrid:true})')
  for i,shell in enumerate(shells):
   paper=shell.bounding_box();fx=rect('.park-reel-fx-column.park-reel-shell-'+str(i))
   backing=rect('.park-reel-window-back')
   for key in ['x','width']:assert abs(paper[key]-fx[key])<1,(paper,fx)
   for key in ['y','height']:assert abs(backing[key]-fx[key])<1,(backing,fx)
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
  assert sheet.locator('.park-pay-wheel').get_attribute('aria-label')=='Roletas'
  assert 'wheel-symbol-v1.webp' in sheet.locator('.park-pay-wheel').evaluate('e=>getComputedStyle(e).maskImage')
  assert page.locator('.park-bet-step,.park-key-count').evaluate_all('ns=>ns.length===4&&ns.every(n=>getComputedStyle(n).visibility==="hidden")'),'Game controls must stay behind the payment sheet'
  page.screenshot(path=f'work/preview-paytable-clean-{w}.png')
  sheet.get_by_text('OK',exact=True).click()
  page.get_by_role('button',name='Fechar menu',exact=True).click()
  assert page.locator('.park-bet-step,.park-key-count').evaluate_all('ns=>ns.every(n=>getComputedStyle(n).visibility==="visible")')
  if w==390:
   page.locator('[data-spin-btn]').click()
   page.wait_for_function('__fc.state.displayWin>0&&!__fc.state.spinning',timeout=15000)
   page.wait_for_function('document.querySelector(".park-prize-value>span").getAnimations().every(a=>a.playState!=="running")')
   prize=rect('.park-prize-value');text=rect('.park-prize-value>span')
   assert page.locator('.park-prize-block').get_attribute('data-win-present')=='true'
   assert page.locator('.park-win-presenter').is_visible()
   assert page.locator('.park-win-presenter>img').evaluate_all('ns=>ns.length===2&&ns.every(n=>n.complete&&n.naturalWidth>0)')
   blink=page.locator('.park-presenter-eyes-closed')
   assert blink.evaluate('e=>getComputedStyle(e).maskImage')!='none'
   assert blink.evaluate('e=>{const a=e.getAnimations()[0];a.pause();a.currentTime=0;return a.effect.getTiming().duration}')==3800
   assert blink.evaluate('e=>+getComputedStyle(e).opacity')==0
   blink.evaluate('e=>e.getAnimations()[0].currentTime=893')
   assert blink.evaluate('e=>+getComputedStyle(e).opacity')==1
   blink.evaluate('e=>e.getAnimations()[0].play()')
   assert prize['x']<text['x'] and text['x']+text['width']<prize['x']+prize['width'],(prize,text)
   assert prize['y']<text['y'] and text['y']+text['height']<prize['y']+prize['height'],(prize,text)
   assert page.locator('[data-payline]').count()>0
   page.screenshot(path='work/preview-layout-win.png')
   page.wait_for_function('!__fc.cloudBusy()&&!__fc.state.balPending',timeout=20000)
  if w==390:
   page.evaluate('KingRicoPreviewPicker()');picker=page.locator('#kr-preview-picker');text=picker.inner_text()
   assert 'Trevo' not in text and 'Escudo' in text and 'Completar 5 roletas' in text,text
   page.screenshot(path='work/preview-picker-updated.png')
   stock=page.evaluate('KingRicoCloud.player.peaches');assert stock<4,stock
   picker.get_by_role('button',name='1 roleta',exact=True).click();page.locator('[data-spin-btn]').click()
   assert page.locator('.park-prize-value>span').is_hidden(),'Old prize must not jump back onto the cloud when King leaves'
   assert page.locator('.park-presenter-eyes-closed').evaluate('e=>e.getAnimations().length')==0,'Stop blinking when the sign leaves'
   page.wait_for_function('!__fc.cloudBusy()&&!__fc.state.balPending',timeout=25000)
   assert page.evaluate('KingRicoCloud.player.peaches')==stock+1
   assert page.evaluate('__fc._cloudSpin.outcome.res.peach.length')==1
   assert page.evaluate('KingRicoPark.state.wheel===null')
  if w==393:
   page.evaluate('clearTimeout(__fc._il1);clearTimeout(__fc._il2)')
   for height in [700,851]:
    page.set_viewport_size({'width':w,'height':height});page.wait_for_function('(h)=>__fc.state.vh===h',arg=height)
    for lit in [True,False]:
     page.evaluate('(v)=>new Promise(r=>__fc.setState({introLit:v,introFade:false,goldGrid:false},r))',lit)
     page.wait_for_timeout(150);paper=rect('.park-reel-shell-0')
     wallet=page.locator('.kr-hud-balance').first
     assert wallet.evaluate('n=>getComputedStyle(n,"::after").content') in ['none','normal'],'Balance must remain normally lit'
     shade=page.locator('.park-prize-block').evaluate('n=>{const s=getComputedStyle(n,"::after");return {position:s.maskPosition,transition:s.transition,pointer:s.pointerEvents};}')
     assert page.locator('.park-prize-block').evaluate('n=>getComputedStyle(n,"::after").display')=='none','Scenery cloud stays naturally lit'
     assert shade['pointer']=='none',shade
     assert page.locator('.park-grid-shade').first.evaluate('n=>getComputedStyle(n).maskPosition')==('0px 100%' if lit else '0px 0%')
     pixels=page.evaluate("""async ({png,y})=>{const im=new Image;im.src='data:image/png;base64,'+png;await im.decode();const c=document.createElement('canvas');c.width=im.width;c.height=im.height;const ctx=c.getContext('2d');ctx.drawImage(im,0,0);return [0,2,c.width-3,c.width-1].map(x=>[...ctx.getImageData(x,y,1,1).data].slice(0,3));}""",{'png':base64.b64encode(page.screenshot()).decode(),'y':round(paper['y']+paper['height']/2)})
     assert max(abs(a-b) for color in pixels for a,b in zip(color,pixels[1]))<=2,(height,lit,pixels)
     if lit:assert pixels[0]==[255,249,236],pixels
     else:assert max(pixels[0])<220,pixels
     page.screenshot(path=f'work/preview-edge-paint-{height}-{lit}.png')
  assert not errors and not missing,(errors,missing)
  print(json.dumps({'phone':[w,h],'joinedPrize':True,'alignedDrums':True,'spinTop':round(spin['y']),'errors':errors}),flush=True)
  page.close()
 b.close()
