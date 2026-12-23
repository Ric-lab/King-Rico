from helpers.daily_reward import collect_daily
from helpers.circus import force
"""One UI controller, SPIN rim, liquid charge and shields landing one at a time.
Run after npm run build:preview, against a static/Hosting server via KING_RICO_TEST_URL.
"""
import json,os,time
from playwright.sync_api import sync_playwright
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),headless=True,args=['--no-sandbox','--autoplay-policy=no-user-gesture-required'])
 for mode in ['no-preference','reduce']:
  context=b.new_context(viewport={'width':390,'height':844},reduced_motion=mode)
  page=context.new_page();errors=[];missing=[]
  page.on('pageerror',lambda e:errors.append(str(e)))
  page.on('response',lambda r:missing.append(r.url) if r.status>=400 else None)
  page.add_init_script('''window.motionQA=[];const animate=Element.prototype.animate;Element.prototype.animate=function(k,o){motionQA.push({cls:this.className,duration:o.duration});return animate.call(this,k,o)};''')
  def ready():
   page.wait_for_function('window.__fc?._parkHook&&!document.querySelector("#kr-boot-screen")')
   assert page.evaluate('KingRicoCloud.uid')=='park-preview','Only the fictitious preview wallet is allowed'
   assert page.locator('script[src*="ui/park/client.js"]').count()==0,'Duplicate native UI controller'
   collect_daily(page)
  page.goto(BASE+'/circus?demo=off');ready()
  rim=page.locator('.park-spin-iridescence')
  assert rim.evaluate('e=>getComputedStyle(e).display')=='none','Spin must keep its gold rim, without iridescence'
  assert page.locator('.park-spin-rim>img').get_attribute('src').endswith('spin-king-base-gold-v1.svg')
  assert 'spin-king-cap-purple-v1.svg' in page.locator('.park-spin-face').evaluate('e=>getComputedStyle(e).backgroundImage')
  assert page.locator('.park-spin-label').first.evaluate('e=>getComputedStyle(e).color')=='rgb(255, 250, 240)'
  page.get_by_role('button',name='Girar',exact=True).screenshot(path='work/preview-spin-wine-rest-'+mode+'.png')
  spin_box=page.locator('[data-spin-btn]').bounding_box()
  # Sample synchronously in the real press handler. A remote Playwright query
  # may arrive after the 80–100ms flash has already started fading on a busy runner.
  page.evaluate('''()=>{const press=__fc._spinTouchDown;__fc._spinTouchDown=(...args)=>{press(...args);const s=getComputedStyle(document.querySelector('.park-spin-rim-pulse'));window.pressPulseQA={opacity:Number(s.opacity),color:s.backgroundColor};};}''')
  page.mouse.move(spin_box['x']+spin_box['width']/2,spin_box['y']+spin_box['height']/2);page.mouse.down()
  pulse=page.evaluate('window.pressPulseQA')
  assert pulse['opacity']>.95 and pulse['color']=='rgb(255, 223, 112)',pulse
  assert page.evaluate("(()=>{const e=document.querySelector('.park-spin-rim-pulse'),a=e.getAnimations()[0];__fc.lightsPulse();return e.getAnimations()[0]===a})()"),'Do not restart the rim on the later electric pulse'
  page.wait_for_timeout(90)
  page.get_by_role('button',name='Girar',exact=True).screenshot(path='work/preview-spin-wine-down-'+mode+'.png')
  page.mouse.move(1,120);page.mouse.up()
  page.evaluate("document.querySelector('.park-spin-rim-pulse').getAnimations()[0]?.finish();__fc._parkPulse=null")
  assert page.locator('.park-spin-rim-pulse').evaluate('e=>Number(getComputedStyle(e).opacity)')==0
  if os.environ.get('KING_RICO_PALETTE_ONLY'):
   assert not errors and not missing,(errors,missing)
   page.screenshot(path='work/preview-circus-screen-'+mode+'.png')
   context.close();continue
  if mode=='no-preference':
   audio=page.evaluate('''async()=>{
    const fc=__fc,ac=fc.ac,out=fc.out,gate=fc.gate;
    async function render(current,muted=false,index=0){
     const context=new OfflineAudioContext(1,66150,44100),voices=[],create=context.createOscillator.bind(context);
     context.createOscillator=()=>{const voice=create();voices.push(voice);return voice;};
     fc.ac=()=>context;fc.out=()=>context.destination;fc.gate=()=>!muted;
     try{if(current)fc.sfxTicket(index);else fc.bell(1830,.18,.085);
      const buffer=await context.startRendering(),data=buffer.getChannelData(0);
      return {attackRms:Math.sqrt(data.slice(441,2646).reduce((sum,v)=>sum+v*v,0)/2205),decayRms:Math.sqrt(data.slice(11025,13230).reduce((sum,v)=>sum+v*v,0)/2205),voices:voices.length,frequencies:voices.map(v=>v.frequency.value),tailRms:Math.sqrt(data.slice(22050,26460).reduce((sum,v)=>sum+v*v,0)/4410),rms:Math.sqrt(data.reduce((sum,v)=>sum+v*v,0)/data.length),peak:data.reduce((max,v)=>Math.max(max,Math.abs(v)),0)};
     }finally{fc.ac=ac;fc.out=out;fc.gate=gate;}
    }
    return {previous:await render(false),current:await render(true),second:await render(true,false,1),third:await render(true,false,2),muted:await render(true,true)};
   }''')
   assert audio['current']['rms']>audio['previous']['rms']*2,audio
   assert audio['current']['peak']<1 and audio['muted']['peak']==0,audio
   assert audio['current']['voices']==1 and audio['muted']['voices']==0,audio
   assert audio['current']['tailRms']>.0003,audio
   for note,frequency in zip([audio['current'],audio['second'],audio['third']],[523.25,659.25,783.99]):
    assert note['voices']==1 and abs(note['frequencies'][0]-frequency)<.1 and note['tailRms']>.0003 and note['peak']<1,audio
    assert note['attackRms']>note['decayRms']*2,audio
  ticket_cells=[0,1,2,3,4,6]
  force(page,grid=[5,5,5,5,5,6,5,2,8])
  page.evaluate('''()=>{
   const fc=__fc,chime=fc.hap.bind(fc);window.ticketSounds=[];
   fc.hap=(kind,...rest)=>{if(kind==='basketIn'&&fc._parkTicketsPlaying){const i=fc._parkVisibleTickets-1-(window.__shBefore??0),node=document.querySelectorAll('.park-flying-ticket')[i],r=node.getBoundingClientRect(),target=(document.querySelector('.park-key-count-shield img')||document.querySelector('.kr-hud-row .park-shield-wallet [data-shield-slot="'+Math.max(0,Math.min(4,fc._parkVisibleTickets-1))+'"] img')).getBoundingClientRect();ticketSounds.push({at:performance.now(),count:fc._parkVisibleTickets,shown:document.querySelector('[data-tickets]').textContent,visibleFlights:[...document.querySelectorAll('.park-flying-ticket')].filter(n=>Number(getComputedStyle(n).opacity)>.1).length,opacity:Number(getComputedStyle(node).opacity),distance:Math.hypot(r.x+r.width/2-target.x-target.width/2,r.y+r.height/2-target.y-target.height/2)});}return chime(kind,...rest);};window.__shBefore=fc._parkVisibleTickets||0;
  }''')
  before=page.evaluate('(KingRicoCloud.park.cedros||0)')
  page.get_by_role('button',name='Girar',exact=True).click()
  page.wait_for_function('__fc._parkMotionLog?.some(x=>x.type==="charge:arrived")')
  page.screenshot(path='work/preview-liquid-'+mode+'.png')
  deadline=time.monotonic()+25
  while time.monotonic()<deadline:
   if page.evaluate('__fc._parkMotionLog?.some(x=>x.type==="tickets:done")'):break
   if page.evaluate('__fc.state.showWin'):page.evaluate('__fc.dismissWin()')
   page.wait_for_timeout(150)
  else:raise AssertionError(page.evaluate('({hint:__fc.state.hint,log:__fc._parkMotionLog})'))
  first=page.evaluate('({log:__fc._parkMotionLog,sounds:ticketSounds,anims:motionQA,tickets:__fc._parkVisibleTickets,spins:KingRicoCloud.park.spins})')
  assert sum(x['type']=='charge:done' for x in first['log'])==1,first
  assert sum(x['type']=='tickets:done' for x in first['log'])==1,first
  assert first['spins']==0 and first['tickets']==before+3,first  # Good Luck desligado: a trinca não enche nada.
  assert page.evaluate('__fc._cloudSpin.outcome.grid.flatMap((v,i)=>v===5?[i]:[])')==ticket_cells

  page.screenshot(path='work/preview-tickets-'+mode+'.png')
  assert not page.locator('.park-circus-rails').evaluate('e=>e.classList.contains("has-lit-goals")'),'Goal must not latch before red'
  assert [x['count'] for x in first['sounds']]==[before+1,before+2,before+3],first
  assert [int(x['shown'].split('/')[0]) for x in first['sounds']]==[before+1,before+2,before+3],first
  assert all(x['opacity']>.5 and x['distance']<3 and x['visibleFlights']==1 for x in first['sounds']),first
  arrivals=[x['at'] for x in first['sounds']]
  expected=620 if mode=='no-preference' else 400  # voo + apagar (100ms), igual à roleta
  step=expected+320  # + brilho do impacto (420ms) antes do próximo escudo
  # Flight and absorption are serialized: the endpoint stays visible through the cue.
  # Two compositor completions and the instrumented audio/layout read can add frames.
  flights=[x['duration'] for x in first['anims'] if x['cls']=='park-flying-ticket']
  assert len(flights)==6 and all(abs(a+b-expected)<.01 for a,b in zip(flights[::2],flights[1::2])),first
  assert all(step-65<b-a<step+160 for a,b in zip(arrivals,arrivals[1:])),first
  assert sum(x['cls']=='park-meter-fill' for x in first['anims'])==2,first
  assert not errors,errors
  assert not missing,missing
  print(json.dumps({'motion':mode,'singleCharge':True,'tickets':3,'ticketCells':ticket_cells,'arrivalSounds':len(first['sounds']),'spacingMs':[round(b-a) for a,b in zip(arrivals,arrivals[1:])],'contactDistance':round(max(x['distance'] for x in first['sounds']),2),'errors':errors,'missing':missing}),flush=True)
  context.close()
 b.close()
