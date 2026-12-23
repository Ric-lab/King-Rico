"""Cinco peças ligadas: juntam no cruzamento, estouram no meio a grade inteira, caem nove novas e o saldo confere."""
from helpers.daily_reward import collect_daily
from helpers.circus import PAYS,LINE_MULTS,force,paid,pick,settled
from playwright.sync_api import sync_playwright
import os
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
SHAPES={'X':([6,0,6,2,6,8,6,10,6],4),'T':([2,2,2,0,2,6,8,2,10],1),'L':([8,0,6,8,2,10,8,8,8],6),'cruz':([2,0,6,0,0,0,8,0,10],4)}
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 for (w,h),shapes,motion in [((412,915),SHAPES,'no-preference'),((360,640),['L'],'no-preference'),((412,915),['X'],'reduce')]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion=motion);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  page.goto(BASE+'/Preview/');page.wait_for_function('window.__fc?._parkHook&&document.querySelector(".kr-factor")');collect_daily(page);settled(page)
  page.evaluate("""()=>{
   window.qaCells=[...Array(9)].map((_,i)=>document.querySelector('[data-sym="'+i+'"]').parentElement);window.qa={};
   new MutationObserver(records=>{for(const r of records)for(const n of r.addedNodes)if(n.classList?.contains('kr-boom')){
    const mid=e=>{const q=e.getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]},[x,y]=mid(n);
    qa.booms=(qa.booms||0)+1;qa.empty=qaCells.filter(c=>c.classList.contains('kr-out')).length;
    qa.center=qaCells.map((c,i)=>{const [a,z]=mid(c);return [Math.hypot(a-x,z-y),i]}).sort((a,z)=>a[0]-z[0])[0][1];
   }}).observe(document.querySelector('.kr-front'),{childList:true,subtree:true});
  }""")
  for name in shapes:
   grid,center=SHAPES[name];before=page.evaluate('KingRicoCloud.player.balance');page.evaluate('qa={}')
   force(page,grid=grid);page.get_by_role('button',name='Girar',exact=True).click()
   page.wait_for_function('qaCells.filter(c=>c.classList.contains("kr-mark")).length===9',timeout=15000)
   assert set(page.evaluate('qaCells.map(c=>c.dataset.boost)'))=={'×2'},name
   if motion=='reduce':assert page.evaluate('!qa.booms'),'reduced motion must not flash'
   else:
    seen=page.evaluate('qa');assert seen['booms']==1 and seen['empty']==9 and seen['center']==4,(name,seen)
   settled(page,12000)
   steps=page.evaluate('__fc._cloudSpin.outcome.cascade.steps');assert len(steps)==1 and all(s<0 for s in steps[0]['from']),(name,steps)
   win=round(sum(10*PAYS[grid[center]]*LINE_MULTS[i] for i in paid(grid)),2)
   assert abs(page.evaluate('KingRicoCloud.player.balance')-(before-10+win))<.001,(name,win)
   assert page.evaluate('__fc.state.grid')==steps[0]['next'],name
   page.wait_for_function('!document.querySelector(".kr-trio,.kr-confete")&&!document.querySelector(".kr-out,.kr-mark")')
   print(f'{w}x{h} {motion} {name}: PASS',flush=True)
  if motion!='reduce' and w==412:
   # O seletor também monta a explosão.
   pick(page,'Em T');page.evaluate('qa={}');page.get_by_role('button',name='Girar',exact=True).click()
   page.wait_for_function('qa.booms===1',timeout=15000);settled(page,15000)
  assert not errors,errors;page.close()
 b.close()
print('Explosion of five, every shape, always from the middle, reduced motion and picker: PASS')
