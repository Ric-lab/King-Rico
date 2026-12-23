"""Eight winning lines: medallion, light and symbol stay whole inside the window; same art size at rest and on the tape."""
from pathlib import Path
from helpers.daily_reward import collect_daily
from playwright.sync_api import sync_playwright
import os
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
SOURCE=(Path(__file__).parents[1]/'prototypes/circus-preview/royal-trio.mjs').read_text()
LINES=[[0,1,2],[3,4,5],[6,7,8],[0,3,6],[1,4,7],[2,5,8],[0,4,8],[2,4,6]]
# One line per art, so every shape visits an edge.
ARTS=[6,8,10,0,2,5,14,11]
SHOTS=os.environ.get('KING_RICO_LINE_SHOTS')
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 for w,h in [(320,568),(390,844),(412,915),(768,1024)]:
  page=b.new_page(viewport={'width':w,'height':h});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(BASE+'/Preview/');page.wait_for_function('window.__fc?._parkHook&&document.querySelector(".kr-factor")');collect_daily(page)
  page.wait_for_function('!__fc.state.balPending&&__fc.state.introLit===false&&!document.querySelector(".kr-wallet-coin")')
  page.add_script_tag(type='module',content=SOURCE.replace('export function installTrio','window.qaTrio=function')+'\n;window.qaReady=true')
  page.wait_for_function('window.qaReady')
  page.evaluate('''()=>{
   const cells=[...Array(9)].map((_,i)=>document.querySelector('[data-sym="'+i+'"]').parentElement);
   window.qaCells=cells;window.qaIgnite=qaTrio({cells,reduced:()=>false});
   window.qaBox=n=>{const r=n.getBoundingClientRect();return [r.left,r.top,r.right,r.bottom]};
   window.qaAt=ms=>{
    for(const a of document.getAnimations())if(a.effect?.target?.closest?.('.kr-front')){a.pause();a.currentTime=ms;}
    const [l,t,r,b]=qaBox(document.querySelector('.park-reel-window-back')),out=[];
    for(const n of document.querySelectorAll('.kr-trio>:is(.kr-orb,.kr-ring,.kr-flash,.kr-halo)')){
     let [x,y,X,Y]=qaBox(n);
     // The light canvas carries 34 px of glow on every side of the art.
     if(n.matches('.kr-halo')){const px=(X-x)*34/n.offsetWidth,py=(Y-y)*34/n.offsetHeight;x+=px;X-=px;y+=py;Y-=py;}
     const gap=Math.min(x-l,y-t,r-X,b-Y);if(gap<-.5)out.push([ms,n.className,gap]);
    }
    return out;
   };
  }''')
  for number,(line,art) in enumerate(zip(LINES,ARTS)):
   page.evaluate('''([line,art])=>new Promise(done=>__fc.setState({spinning:false,winDim:false,winCells:[],winLines:[],grid:[...Array(9)].map((_,i)=>line.includes(i)?art:[2,10,0,8][i%4])},done))''',[line,art])
   page.wait_for_function('([line,art])=>line.every(i=>qaCells[i].firstElementChild.dataset.reelSymbol===String(art))',arg=[line,art])
   # Same art, same size: stopped cell against the moving tape.
   sizes=page.evaluate('''line=>{
    const i=line[0],col=i%3,row=(i-col)/3,g=__fc.state.grid,rest=qaBox(qaCells[i].firstElementChild);
    const t=KingRicoReelTape.create(document.querySelector('.park-reels'),col,[col,col+3,col+6],{from:g,target:g});t.configure(768);t.draw(0,0);
    const tape=qaBox(document.querySelector('.park-tape-symbol[data-tape-index="'+row+'"]')),cell=qaBox(document.querySelector('.park-tape-cell[data-tape-index="'+row+'"]'));t.dispose();
    return {rest:[rest[2]-rest[0],rest[3]-rest[1]],tape:[tape[2]-tape[0],tape[3]-tape[1]],inside:tape[0]>=cell[0]&&tape[1]>=cell[1]&&tape[2]<=cell[2]&&tape[3]<=cell[3]};
   }''',line)
   assert max(abs(a-c) for a,c in zip(sizes['rest'],sizes['tape']))<.6,(w,art,'art changes size when the reel starts',sizes)
   assert sizes['inside'],(w,art,'tape cell crops the art',sizes)
   page.evaluate('line=>{window.qaBurst=qaIgnite(line,[line])}',line)
   page.wait_for_function('line=>line.every(i=>qaCells[i].classList.contains("kr-out"))',arg=line)
   cropped=page.evaluate('''()=>{const bad=[];for(let n=document.querySelector('.kr-trio');n&&!n.matches('.park-circus-stage');n=n.parentElement){const c=getComputedStyle(n);if(c.clipPath!=='none'||c.overflow!=='visible')bad.push(n.className);}return bad;}''')
   assert not cropped,(w,line,'something crops the light',cropped)
   for ms in (0,60,92,127,235,420,800):
    outside=page.evaluate('ms=>qaAt(ms)',ms);assert not outside,(w,line,art,outside)
    if SHOTS and ms in (92,800):page.screenshot(path=f'work/preview-line-{w}-{number}-{ms}.png')
   page.evaluate('qaBurst(1)')
   for ms in (40,84,108,200):
    outside=page.evaluate('ms=>qaAt(ms)',ms);assert not outside,(w,line,art,'burst',outside)
   page.wait_for_function('!document.querySelector(".kr-trio,.kr-confete")')
   page.evaluate('qaCells.forEach(c=>c.classList.remove("kr-out"))')
  # All nine at once: neighbours never overlap, from ignition to burst.
  page.evaluate('()=>{window.qaBurst=qaIgnite([0,1,2,3,4,5,6,7,8],[[0,1,2]])}')
  gap='''ms=>{
   qaAt(ms);let least=99;
   for(const kind of ['.kr-orb','.kr-ring','.kr-flash']){
    const nodes=[...document.querySelectorAll('.kr-trio>'+kind)];if(nodes.length!==9)return -99;
    const r=nodes.map(qaBox);for(let i=0;i<9;i++){if(i%3<2)least=Math.min(least,r[i+1][0]-r[i][2]);if(i<6)least=Math.min(least,r[i+3][1]-r[i][3]);}
   }
   return least;
  }'''
  for ms in (0,60,92,127,170,205,235,320,420,800):
   least=page.evaluate(gap,ms);assert least>=0,(w,'medallions overlap',ms,least)
  page.evaluate('qaBurst(1)')
  for ms in (40,84,108,200,300,415):
   least=page.evaluate(gap,ms);assert least>=0,(w,'medallions overlap in the burst',ms,least)
  # Sure Win: at least 48 real px of touch height, without taking any from SPIN.
  touch=page.evaluate("""()=>{const e=document.querySelector('.kr-sure'),r=e.getBoundingClientRect(),x=r.x+r.width/2;let n=0,top=1e9;for(let y=0;y<innerHeight;y++)if(document.elementFromPoint(x,y)?.closest('.kr-sure')){n++;top=Math.min(top,y);}return [n,top-r.top];}""")
  assert touch[0]>=47 and touch[1]>=-1,(w,h,'Sure Win touch area',touch)
  assert not errors,errors
  page.close()
 b.close()
