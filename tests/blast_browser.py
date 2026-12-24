"""SUPER (5 ou 6 ligadas) paga ×2, MEGA (7 ou 8) ×5 e MAX (as 9) ×10: estouram a grade inteira, o letreiro aparece, o visor multiplica, caem nove novas e o saldo confere. Duas linhas iguais lado a lado são só duas trincas."""
from helpers.daily_reward import collect_daily
from helpers.circus import PAYS,LINE_MULTS,LINES,force,paid,pick,settled,veterano
from playwright.sync_api import sync_playwright
import os
BASE=os.environ.get('KING_RICO_TEST_URL','http://127.0.0.1:4178')
SHAPES={'X':([6,0,6,2,6,8,6,10,6],4),'T':([2,2,2,0,2,6,8,2,10],1),'L':([8,0,6,8,2,10,8,8,8],6),'cruz':([2,0,6,0,0,0,8,0,10],4),
 'X e coluna':([10,10,10,2,10,8,10,10,10],4),'X e linha':([2,0,2,2,2,2,2,8,2],4),'U':([0,6,0,0,2,0,0,0,0],6),'quadro':([10,10,10,10,2,10,10,10,10],0),'as nove':([10]*9,4)}
BOOMS={2:1,5:2,10:3};LETTERS={2:6,5:5,10:4} # letras mais o ×N
ROWS={'linhas de cima':[6,6,6,6,6,6,0,2,8],'linhas de baixo':[2,8,0,10,10,10,10,10,10],'colunas':[0,0,8,0,0,6,0,0,2]}
os.makedirs('work',exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
 for (w,h),shapes,motion in [((412,915),SHAPES,'no-preference'),((360,640),['L','quadro','as nove'],'no-preference'),((412,915),['X','U'],'reduce')]:
  page=b.new_page(viewport={'width':w,'height':h},reduced_motion=motion);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  veterano(page)
  page.goto(BASE+'/Preview/');page.wait_for_function('window.__fc?._parkHook&&document.querySelector(".kr-factor")');collect_daily(page);settled(page)
  # Where the drawing sits in each square cell of the lettering, from the centre, in cells.
  page.evaluate("""async()=>{window.qaArt={};for(const [times,name] of [[2,'super'],[5,'mega'],[10,'max']]){
   const img=new Image();img.src='/assets/machine/'+name+'-letters.webp';await img.decode();const h=img.height,c=document.createElement('canvas'),x=c.getContext('2d',{willReadFrequently:true});c.width=img.width;c.height=h;x.drawImage(img,0,0);
   qaArt[times]=Array.from({length:img.width/h},(_,k)=>{const d=x.getImageData(k*h,0,h,h).data,b=[h,h,0,0];for(let i=0;i<h*h;i++)if(d[i*4+3]>100){const u=i%h,v=i/h|0;b[0]=Math.min(b[0],u);b[1]=Math.min(b[1],v);b[2]=Math.max(b[2],u+1);b[3]=Math.max(b[3],v+1);}return b.map(v=>v/h-.5);});}}""")
  page.evaluate("""()=>{
   window.qaCells=[...Array(9)].map((_,i)=>document.querySelector('[data-sym="'+i+'"]').parentElement);window.qa={};
   new MutationObserver(records=>{for(const r of records)for(const n of r.addedNodes)if(n.classList?.contains('kr-boom')){
    const mid=e=>{const q=e.getBoundingClientRect();return [q.x+q.width/2,q.y+q.height/2]},[x,y]=mid(n);
    qa.booms=(qa.booms||0)+1;qa.empty=qaCells.filter(c=>c.classList.contains('kr-out')).length;
    qa.center=qaCells.map((c,i)=>{const [a,z]=mid(c);return [Math.hypot(a-x,z-y),i]}).sort((a,z)=>a[0]-z[0])[0][1];
   }}).observe(document.querySelector('.kr-front'),{childList:true,subtree:true});
   const visor=()=>document.querySelector('.kr-factor output>span').textContent;
   new MutationObserver(records=>{for(const r of records){
    for(const n of r.addedNodes)if(n.classList?.contains('kr-sign')){
     qa.before=visor();const g=document.querySelector('.park-reel-window-back').getBoundingClientRect();
     setTimeout(()=>{// Measures the drawing inside each cell, not the transparent cell.
      const k=[...n.querySelectorAll('i,b')].map((e,c)=>{const r=e.getBoundingClientRect(),x=r.x+r.width/2,y=r.y+r.height/2,w=e.offsetWidth,[l,t,q,b]=qaArt[n.dataset.times][c];return {left:x+l*w,right:x+q*w,top:y+t*w,bottom:y+b*w};});
      qa.letters=k.length;qa.times=n.dataset.times;qa.spill=Math.max(g.left-Math.min(...k.map(b=>b.left)),Math.max(...k.map(b=>b.right))-g.right,g.top-Math.min(...k.map(b=>b.top)),Math.max(...k.map(b=>b.bottom))-g.bottom);},n.dataset.times==='2'?1050:1650);
    }
    for(const n of r.removedNodes)if(n.classList?.contains('kr-sign'))setTimeout(()=>qa.after=visor());
   }}).observe(document.body,{childList:true});
  }""")
  for name in shapes:
   grid,center=SHAPES[name];ones={i for l in paid(grid) for i in LINES[l]};times=2 if len(ones)<7 else 5 if len(ones)<9 else 10
   before=page.evaluate('KingRicoCloud.player.balance');page.evaluate('qa={}')
   force(page,grid=grid);page.get_by_role('button',name='Girar',exact=True).click()
   page.wait_for_function('qaCells.filter(c=>c.classList.contains("kr-mark")).length===9',timeout=15000)
   assert set(page.evaluate('qaCells.map(c=>c.dataset.boost)'))=={f'×{times}'},name
   if motion=='reduce':assert page.evaluate('!qa.booms'),'reduced motion must not flash'
   else:
    seen=page.evaluate('qa');assert seen['booms']>=1 and seen['empty']==9 and seen['center']==4,(name,seen)
   page.wait_for_function('qa.after',timeout=8000);sign=page.evaluate('qa');half=sum(10*PAYS[grid[center]]*LINE_MULTS[i] for i in paid(grid))
   assert [float(sign[k].replace('.','').replace(',','.')) for k in ('before','after')]==[half,times*half],(name,sign)
   assert sign['letters']==LETTERS[times] and sign['times']==str(times) and sign.get('booms',0)==(0 if motion=='reduce' else BOOMS[times]) and sign['spill']<4,(name,'sign leaves the window',sign)
   settled(page,30000)
   steps=page.evaluate('__fc._cloudSpin.outcome.cascade.steps');assert len(steps)==1 and all(s<0 for s in steps[0]['from']),(name,steps)
   win=round(times*sum(10*PAYS[grid[center]]*LINE_MULTS[i] for i in paid(grid)),2)
   assert abs(page.evaluate('KingRicoCloud.player.balance')-(before-10+win))<.001,(name,win)
   assert page.evaluate('__fc.state.grid')==steps[0]['next'],name
   page.wait_for_function('!document.querySelector(".kr-trio,.kr-confete")&&!document.querySelector(".kr-out,.kr-mark")')
   print(f'{w}x{h} {motion} {name}: PASS',flush=True)
  if motion!='reduce' and w==412:
   # Trinca com trinca em duas linhas ou colunas vizinhas: prêmio normal, sem letreiro nem explosão da grade.
   for name,grid in ROWS.items():
    before=page.evaluate('KingRicoCloud.player.balance');page.evaluate('qa={}');force(page,grid=grid);page.get_by_role('button',name='Girar',exact=True).click()
    page.wait_for_function('qaCells.some(c=>c.classList.contains("kr-mark"))',timeout=15000);marks=page.evaluate('qaCells.map(c=>c.classList.contains("kr-mark")?c.dataset.boost:"")')
    settled(page,15000);step=page.evaluate('__fc._cloudSpin.outcome.cascade.steps[0]');win=round(sum(10*PAYS[grid[LINES[i][0]]]*LINE_MULTS[i] for i in paid(grid)),2)
    assert len(paid(grid))==2 and step['blast'] is None and page.evaluate('!qa.booms&&!qa.letters&&!qa.before') and marks.count('×2')==6,(name,step,marks)
    assert abs(page.evaluate('KingRicoCloud.player.balance')-(before-10+win))<.001,(name,win)
    page.wait_for_function('!document.querySelector(".kr-trio,.kr-confete")&&!document.querySelector(".kr-out,.kr-mark")');print(f'{name}: duas trincas, PASS',flush=True)
   # O seletor também monta.
   for label,booms in [('Em T',1),('Em U',2),('De capas',3)]:
    pick(page,label);page.evaluate('qa={}');page.get_by_role('button',name='Girar',exact=True).click()
    page.wait_for_function(f'qa.booms==={booms}',timeout=15000);settled(page,60000) # As peças novas são sorteadas valendo ×5: pode vir outro prêmio e o voo do avião (uns 20 s).
  assert not errors,errors;page.close()
 b.close()
print('SUPER, MEGA and MAX: every shape, blast from the middle, sign inside the window, visor multiplies, two rows stay two trios, reduced motion and picker: PASS')
