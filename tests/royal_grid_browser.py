"""Real screenshot pixels: three identical useful areas, two identical dividers, centred art, on 6 screens x 3 densities."""
from pathlib import Path
from helpers.daily_reward import collect_daily
from playwright.sync_api import sync_playwright
import base64,os
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
SOURCE=(Path(__file__).parents[1]/'prototypes/circus-preview/royal-trio.mjs').read_text()
SCREENS=[(320,568),(390,761),(390,844),(412,915),(591,1280),(768,1024)]
# Reads the PNG in a blank page. Useful area = columns of pixels where the cream paper shows.
READER='''async([png,top,bottom,tolerances,rows])=>{
 const image=new Image();image.src='data:image/png;base64,'+png;await image.decode();
 const c=document.createElement('canvas');c.width=image.width;c.height=image.height;
 const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(image,0,0);
 const h=bottom-top,data=x.getImageData(0,top,c.width,h).data;
 const find=tolerance=>{const runs=[];
 for(let i=0,start=-1;i<=c.width;i++){
  let clean=0;if(i<c.width)for(let y=0;y<h;y++){const p=(y*c.width+i)*4;if(Math.max(Math.abs(data[p]-255),Math.abs(data[p+1]-249),Math.abs(data[p+2]-236))<=tolerance)clean++;}
  if(clean>=h*.02){if(start<0)start=i;}else if(start>=0){runs.push([start,i]);start=-1;}
 }
 return runs.sort((a,b)=>(b[1]-b[0])-(a[1]-a[0])).slice(0,3).sort((a,b)=>a[0]-b[0]);};
 const found=tolerances.map(find),areas=found[0];
 // Magenta ruler: weighted centre of the piece against the centre of its area.
 const off=(rows||[]).map((y,k)=>{const [s,e]=areas[k],line=x.getImageData(s,y,e-s,1).data;let sum=0,at=0;
  for(let i=0;i<e-s;i++){let v=1-line[i*4+1]/249;if(v<.03)v=0;sum+=v;at+=v*(i+.5);}return sum>10?at/sum-(e-s)/2:99;});
 return {found,width:c.width,off};
}'''
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 # Its own browser: a second open page can leave screenshots of the game waiting.
 other=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox']);reader=other.new_page();os.makedirs('work',exist_ok=True)
 for dpr in (1,2,3):
  page=b.new_context(viewport={'width':390,'height':844},device_scale_factor=dpr).new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(BASE+'/Preview/');page.wait_for_function('window.__fc?._parkHook&&document.querySelector(".kr-factor")');collect_daily(page)
  page.wait_for_function('!__fc.state.balPending&&__fc.state.introLit===false&&!document.querySelector(".kr-wallet-coin")')
  page.add_script_tag(type='module',content=SOURCE.replace('export function installTrio','window.qaTrio=function')+'\n;window.qaReady=true')
  page.wait_for_function('window.qaReady')
  page.evaluate('''()=>{
   window.qaCells=[...Array(9)].map((_,i)=>document.querySelector('[data-sym="'+i+'"]').parentElement);window.qaIgnite=qaTrio({cells:qaCells,reduced:()=>false});
   window.qaAt=ms=>{for(const a of document.getAnimations())if(a.effect?.target?.closest?.('.kr-front')){a.pause();a.currentTime=ms;}};
   window.qaRows=()=>[0,4,8].map(i=>{const r=qaCells[i].getBoundingClientRect();return Math.floor((r.top+r.bottom)/2*devicePixelRatio)});
   window.qaCamera=(c,z)=>{const s=document.querySelector('.park-circus-stage');s.dataset.camera=c;s.dataset.zoom=z;};
   return new Promise(done=>__fc.setState({spinning:false,winDim:false,winCells:[],winLines:[],grid:[10,0,2,6,10,11,2,6,10]},done));
  }''')
  # Zoom held at its end: the easing and the frame's light are not under test.
  page.add_style_tag(content='.park-cabinet-body{transition:none!important} .kr-rim,.kr-grid-back{animation:none!important}')
  def look(rows=None,tolerances=(6,),shot=None):
   # Whole-pixel band around the reels only: the full page at density 3 takes seconds to decode.
   top,bottom=page.evaluate('[qaCells[0].getBoundingClientRect().top,qaCells[8].getBoundingClientRect().bottom].map(Math.round)')
   if shot:page.screenshot(path=shot)
   png=page.screenshot(clip={'x':0,'y':top,'width':page.viewport_size['width'],'height':bottom-top})
   return reader.evaluate(READER,[base64.b64encode(png).decode(),2,(bottom-top)*dpr-2,list(tolerances),[y-top*dpr for y in rows] if rows else None])
  def centred(where):
   # The picture is held still. On a busy machine Chrome can hand over a frame before all of it is painted
   # (CI 22 and 23/12: one medallion missing, one cut), so a reading counts only when the next one repeats it.
   last=None
   for _ in range(6):
    off=look(page.evaluate('qaRows()'))['off']
    if off==last:break
    if last:print('ROYAL_GRID repainted',where,last,off,flush=True)
    last=off
   assert off==last and max(map(abs,off))<.5,(*where,off)
  def equal(where):
   # Two rulers: pure paper, and one that forgives soft edges. Both must read the same.
   seen=look(tolerances=(6,60))
   for a in seen['found']:
    widths=[e-s for s,e in a];dividers=[a[1][0]-a[0][1],a[2][0]-a[1][1]]
    assert len(set(widths))==1 and len(set(dividers))==1 and a[0][0]+a[2][1]==seen['width'],(where,widths,dividers,a)
   return widths[0],dividers[0]
  for w,h in SCREENS:
   page.set_viewport_size({'width':w,'height':h});page.wait_for_function('w=>__fc.state.vw===w',arg=w);page.wait_for_timeout(350)
   name=f'{w}x{h}@{dpr}';width,divider=equal(name);print('ROYAL_GRID',name,'areas',width,'dividers',divider)
   # Zoom and medallions on an even and an odd width; every screen gets the area check.
   if (w,h) not in ((390,844),(591,1280)):continue
   for camera,zoom in (('roll','large'),('prize','max')):
    page.evaluate('([c,z])=>qaCamera(c,z)',[camera,zoom]);page.wait_for_timeout(150);equal(f'{name} {zoom}')
   page.evaluate('qaCamera("rest","still")');page.wait_for_timeout(120)
   page.evaluate('()=>{window.qaBurst=qaIgnite([0,4,8],[[0,4,8]])}');page.wait_for_function('[0,4,8].every(i=>qaCells[i].classList.contains("kr-out"))')
   if (w,h,dpr)==(390,844,2):page.evaluate('qaAt(800)');look(shot='work/preview-grid-capes.png')
   ruler=page.add_style_tag(content='.kr-trio>*{visibility:hidden!important} .kr-confete,.kr-orb:after{display:none} .kr-trio>.kr-orb{visibility:visible!important;background:#f0f!important;box-shadow:none!important}')
   # 127 ms is the peak on the way in, 84 ms on the way out.
   for ms in (127,800):
    page.evaluate('ms=>qaAt(ms)',ms);centred((name,'medallion off centre',ms))
   # The medallion leaves on a timer; hold it, or a slow screenshot misses the peak.
   page.evaluate('()=>{const t=window.setTimeout;window.setTimeout=(f,ms)=>ms===430?(window.qaBack=f,0):t(f,ms);qaBurst(1);window.setTimeout=t;qaAt(84)}');centred((name,'burst off centre'))
   ruler.evaluate('n=>n.remove()');page.evaluate('qaBack()');page.evaluate('qaCells.forEach(c=>c.classList.remove("kr-out"))')
  assert not errors,errors
  page.context.close()
 other.close();b.close()
print('ROYAL_GRID_OK')
