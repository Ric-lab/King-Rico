"""Three complete positions, stable tape and isolated held cells across viewports."""
import os,json,base64,math
from playwright.sync_api import sync_playwright
from helpers.daily_reward import collect_daily
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
os.makedirs('work',exist_ok=True)
def error(a,b):
 return page.evaluate("""async frames=>{
  const images=await Promise.all(frames.map(async frame=>{const im=new Image;im.src='data:image/png;base64,'+frame;await im.decode();return im}));
  const [a,b]=images;if(a.width!==b.width||a.height!==b.height)throw Error('Screenshot size changed');
  const canvas=document.createElement('canvas');canvas.width=a.width;canvas.height=a.height;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});ctx.drawImage(a,0,0);const first=ctx.getImageData(0,0,a.width,a.height).data;
  ctx.clearRect(0,0,a.width,a.height);ctx.drawImage(b,0,0);const second=ctx.getImageData(0,0,a.width,a.height).data;
  let total=0;for(let i=0;i<first.length;i+=4)for(let c=0;c<3;c++)total+=Math.abs(first[i+c]-second[i+c]);
  return total/(a.width*a.height*3);
 }""",[base64.b64encode(a).decode(),base64.b64encode(b).decode()])
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 for w,h in [(320,740),(390,844),(412,915),(844,390),(768,1024)]:
  page=b.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(BASE+'/circus?demo=off');page.wait_for_function('window.__fc?._parkHook');collect_daily(page)
  page.wait_for_function('!__fc.state.balPending&&__fc.state.introLit===false&&!document.querySelector(".kr-wallet-coin")')
  page.evaluate('''()=>new Promise(resolve=>__fc.setState({grid:Array(9).fill(8),spinning:false,spinCells:[],stopped:[],locked:[],feature:null,winDim:false,winCells:[],winLines:[],winCalm:true,goldGrid:false,introLit:true,introFade:false},resolve))''')
  assert not page.evaluate("performance.getEntriesByType('resource').some(r=>r.name.includes('/king-rico/fw6/'))")
  # The cast shadow is lighter while moving on purpose; compare the art itself.
  page.add_style_tag(content='.park-circus-stage .park-reels.park-reels.park-reels.park-reels :is(.park-reel-cell,.park-tape-cell):is(.park-reel-cell,.park-tape-cell){filter:none!important}')
  frame=page.locator('.park-reel-frame');r=frame.bounding_box()
  assert r['x']>=0 and r['x']+r['width']<=w and r['y']>=0 and r['y']+r['height']<=h,(w,h,r)
  for button in ['[data-spin-btn]','.park-key-count-shield','.park-key-count-wheel']:
   q=page.locator(button).bounding_box();assert (w>h or q['y']>=r['y']+r['height']-1) and q['y']+q['height']<=h,(w,h,button,q)
  page.wait_for_function('[...document.querySelectorAll("[data-sym]")].every(n=>n.dataset.reelSymbol==="8")')
  before=frame.screenshot()
  open(f"work/fit-before-{w}.png","wb").write(before)
  page.evaluate('''()=>{const g=__fc.state.grid,root=document.querySelector('.park-reels');window.fitTapes=[0,1,2].map(col=>{const t=KingRicoReelTape.create(root,col,[col,col+3,col+6],{from:g,target:g});t.configure(128*6);t.draw(0,0);return t})}''')
  assert page.locator('.park-reel-edge').count()==0
  after=frame.screenshot();open(f"work/fit-moving-{w}.png","wb").write(after)
  still_moving_error=error(before,after)
  assert still_moving_error<1.5,(w,h,'Tape/half-symbol pop',still_moving_error)
  page.evaluate('fitTapes.forEach(t=>t.dispose())')
  assert page.locator('.park-reel-edge').count()==0
  # Only the middle cell moves: no film or blur may leak into either held cell.
  held=page.locator('.park-reel-cell[data-park-column="0"]')
  page.evaluate('''()=>{for(const i of[0,6])document.querySelector('[data-sym="'+i+'"]').parentElement.dataset.held='true'}''')
  assert all(held.nth(i).evaluate('n=>getComputedStyle(n).backgroundImage')=='none' for i in [0,2]),'Held cells must not paint old paper patches'
  # Outer tapes intentionally bleed2px. Compare fixed visible viewport regions,
  # avoiding locator.screenshot's scroll-into-view for partly offscreen cells.
  clips=[]
  for i in [0,2]:
   # A still cell is drawn 6% larger, over its neighbour's border: compare its own square, in whole pixels.
   r=held.nth(i).bounding_box();grow=.03/1.06;r={'x':r['x']+r['width']*grow,'y':r['y']+r['height']*grow,'width':r['width']/1.06,'height':r['height']/1.06}
   x=max(0,math.ceil(r['x']));y=max(0,math.ceil(r['y']))
   clips.append({'x':x,'y':y,'width':min(w,math.floor(r['x']+r['width']))-x,'height':min(h,math.floor(r['y']+r['height']))-y})
  locked=[page.screenshot(clip=c) for c in clips]
  page.evaluate('''()=>{const g=__fc.state.grid;window.partialTape=KingRicoReelTape.create(document.querySelector('.park-reels'),0,[3],{from:g,target:g});partialTape.configure(128*6);partialTape.draw(64,3.35)}''')
  host=page.locator('.park-physical-reel');assert host.count()==1
  assert host.evaluate('n=>n.style.clipPath').startswith('path(')
  assert host.locator('.park-physical-window').evaluate('n=>n.style.clipPath')==host.evaluate('n=>n.style.clipPath')
  after_locked=[page.screenshot(clip=c) for c in clips]
  locked_error=max(error(a,b) for a,b in zip(locked,after_locked))
  if locked_error>=.1:
   for i,(a,b) in enumerate(zip(locked,after_locked)):
    open(f'work/preview-held-before-{w}-{i}.png','wb').write(a)
    open(f'work/preview-held-after-{w}-{i}.png','wb').write(b)
  assert locked_error<.1,(w,h,'Moving film leaks behind held art',locked_error)
  page.evaluate('partialTape.dispose()')
  assert page.locator('[data-physical-moving]').count()==0 and not errors,errors
  page.screenshot(path=f'work/preview-reel-fit-{w}-{h}.png')
  print(json.dumps({'viewport':[w,h],'stillMovingError':round(still_moving_error,3),'heldError':round(locked_error,3),'errors':errors}),flush=True)
  page.close()
 b.close()
