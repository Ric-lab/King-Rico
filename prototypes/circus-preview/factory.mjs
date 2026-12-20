import {oreImpact,laneDelay,metalImpact} from './factory-timing.mjs';
import {mineralBank} from './mineral-bank.mjs';
import {createFactorySfx} from './factory-sfx.mjs';
import {freshForge,cycleMs,intervals,upgradeFor,count,autoLane,stageOf,stages} from './forge.mjs';

const silver=['#fff','#dceefe','#9eaeca','#f8ffff','#b8cde8'];
const gold=['#fff4ac','#ffca25','#ed8105','#ffd546','#9e4308'];
const wine=['#c74584','#88215b','#5a1043','#370e38'];
const fmt=n=>n.toLocaleString('pt-BR');

export function openFactory(cloud,host,fc){
 const sfx=createFactorySfx(fc);
 const root=document.createElement('section');
 root.className='kr-forge';
 root.innerHTML=`<div class="forge-stock"><span><img src="/assets/symbols/sym-coin.webp" alt="Moedas"><b></b></span><span><i></i><b></b></span></div>
 <div class="forge-stages">
 ${cloud.flush?'<span></span>':'<button type="button" data-step="-1" aria-label="Fase anterior"></button>'}
 <div class="forge-level"><b aria-live="polite"></b><div><i></i></div>
 ${cloud.flush?'':`<select aria-label="Testar fase da Factory"><option value="0">Seguir meu progresso</option>
 ${stages.map(({name},i)=>`<option value="${i+1}">Fase ${i+1} · ${name}</option>`).join('')}</select>`}</div>
 ${cloud.flush?'<span></span>':'<button type="button" data-step="1"  aria-label="Próxima fase"></button>'}
 </div>
 <button class="forge-machine" aria-label="Soltar minério"><canvas width="720" height="920"></canvas>${mineralBank()}</button>
 <button type="button" class="forge-shake" aria-label="Sacudir máquina" title="Sacudir máquina">
  <svg viewBox="0 0 36 36" aria-hidden="true"><path d="M7 13l-3 5 3 5M29 13l3 5-3 5" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><rect x="11" y="9" width="14" height="18" rx="4" fill="#ffe15a" stroke="#6c2308" stroke-width="2.4"/><path d="M15 15h6M15 20h6" stroke="#6c2308" stroke-width="2.4" stroke-linecap="round"/></svg>
  <span>Sacudir</span>
 </button>
 <div class="forge-banner" hidden></div>
 <div class="forge-hint" role="status"></div>
 <div class="forge-shop">${['power','speed','auto'].map((id,i)=>`<button data-upgrade="${id}">${['Produção','Velocidade','Auto'][i]}<small></small><strong></strong></button>`).join('')}</div>`;
 host.append(root);
 const [coins,iron]=root.querySelectorAll('b'),machine=root.querySelector('.forge-machine'),hint=root.querySelector('.forge-hint');
 const shakeBtn=root.querySelector('.forge-shake'),banner=root.querySelector('.forge-banner');
 const ctx=machine.firstElementChild.getContext('2d');
 ctx.scale(2,2);
 const reduced=matchMedia('(prefers-reduced-motion: reduce)');
 const upgrades=root.querySelectorAll('[data-upgrade]');
 let f=cloud.park.forge??freshForge(),mask=0,queuedMask=0,alive=true,pending=false,start=performance.now(),frame,flash=0;
 let shakeAt=-9999,lastRealPhase=stageOf(f),bannerTimer=0,cueTime=0;
 let draw3D,loading=true;
 machine.setAttribute('aria-busy','true');
 machine.firstElementChild.hidden=true;
 const controller=new AbortController();
 const sceneURL='/ui/park/factory-three.js?v=10';
 import(sceneURL).then(async scene=>{
  if(!alive)return;
  draw3D=await scene.createWorkshop(machine,controller.signal);
 }).catch(error=>{
  console.warn('Factory 2D',error);
  machine.firstElementChild.hidden=false;
 }).finally(()=>{
  loading=false;
  start=performance.now();
  machine.removeAttribute('aria-busy');
 });
 let drawnAt=-Infinity;
 const chooser=root.querySelector('.forge-level select');
 const currentStage=()=>Number(chooser?.value)||stageOf(f);
 if(chooser)chooser.onchange=refresh;
 for(const arrow of root.querySelectorAll('.forge-stages button')){
  arrow.onclick=()=>{
   chooser.value=String(1+(currentStage()-1+Number(arrow.dataset.step)+stages.length)%stages.length);
   refresh();
  };
 }
 let shown,phaseTime=0;
 const incoming=()=>mask|autoLane(f);
 function refresh(){
  coins.textContent=fmt(cloud.player.balance);
  iron.textContent=fmt(f.iron)+(f.iron===1?' barra':' barras');
  const realPhase=stageOf(f);
  if(realPhase>lastRealPhase){
   lastRealPhase=realPhase;
   banner.textContent=`Fase ${realPhase} · ${stages[realPhase-1].name}!`;
   banner.hidden=false;
   clearTimeout(bannerTimer);
   bannerTimer=setTimeout(()=>{if(alive)banner.hidden=true;},2200);
   sfx.stageUp();
  }
  const phase=currentStage(),{name,start:from,route,goal}=stages[phase-1];
  const progress=Math.max(0,Math.min((f.total??0)-from,goal));
  const testing=!!Number(chooser?.value);
  root.querySelector('.forge-level b').textContent='Fase '+phase+' · '+name+
    (testing?' · teste':progress===goal?' · concluída':'  '+fmt(progress)+'/'+fmt(goal))+(chooser?' ▾':'');
  root.querySelector('.forge-level i').style.width=(testing?100*phase/stages.length:100*progress/goal)+'%';
  root.dataset.phase=phase;root.dataset.route=route;
  if(shown&&shown!==phase&&!reduced.matches){
   machine.animate([{opacity:.4},{opacity:1}],{duration:320,easing:'ease-out'});
  }
  shown=phase;
  showFeed();
  for(const btn of upgrades){
   const key=btn.dataset.upgrade,{level,cost,phase:required}=upgradeFor(f,key);
   const locked=required>stageOf(f);
   btn.querySelector('small').textContent=key==='power'?'×'+(level+1)+' por toque':key==='speed'?fmt(cycleMs(f)/1000)+' s por ciclo':
    level?'1 a cada '+intervals[level]+' ciclos':'Desligado';
   btn.querySelector('strong').textContent=locked?'Fase '+required:cost?fmt(cost):'Máximo';
   btn.classList.toggle('no-price',locked||!cost);
   btn.disabled=locked||!cost||cloud.player.balance<cost||pending;
  }
 }
 function showFeed(){
  const n=count(queuedMask||incoming());
  hint.textContent=n?(queuedMask?'Próxima carga':'Caçamba')+' · '+n+'/5':'Toque para carregar a caçamba';
 }
 function paint(x,y,w,h,colors,vertical=true){
  if(!Array.isArray(colors))return colors;
  const g=ctx.createLinearGradient(x,y,x+(vertical?0:w),y+(vertical?h:0));
  colors.forEach((c,i)=>g.addColorStop(i/(colors.length-1),c));return g;
 }
 function box(x,y,w,h,r,c,stroke,line=1.5){
  ctx.beginPath();ctx.roundRect(x,y,w,h,r);ctx.fillStyle=paint(x,y,w,h,c);ctx.fill();
  if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=line;ctx.stroke();}
 }
 function path(points,fill,line){
  ctx.beginPath();
  for(let i=0;i<points.length;i+=2)ctx.lineTo(points[i],points[i+1]);
  ctx.closePath();ctx.fillStyle=fill;ctx.fill();
  if(line){ctx.strokeStyle=line;ctx.lineWidth=1.4;ctx.stroke();}
 }
 function crown(x,y,s,color){
  ctx.save();ctx.translate(x,y);ctx.scale(s,s);
  path([-18,-8,-8,-2,0,-14,8,-2,18,-8,14,8,-14,8],color);
  box(-14,10,28,3,1,color);ctx.restore();
 }
 function bar(x,y,size,angle=0){
  ctx.save();ctx.translate(x,y);ctx.rotate(angle);ctx.scale(size,size);
  box(-25,-5,50,21,6,'#100d2e88');
  path([-25,0,-19,-13,19,-13,25,0,25,9,21,12,-21,12,-25,9],paint(-25,0,50,0,['#59688d','#d4e5f7','#7389ac','#45577c'],false),'#243154');
  box(-24,-3,48,12,3,['#a6b5d8','#7389ab','#b7cce0']);
  path([-24,-2,-18,-14,18,-14,24,-2],paint(-23,0,46,0,silver,false),'#f5ffff');
  crown(0,-8,.31,'#839bb7');
  box(-19,-2,38,1.5,1,'white');ctx.restore();
 }
 function oval(x,y,w,h,c){
  ctx.beginPath();ctx.ellipse(x,y,w,h,0,0,Math.PI*2);ctx.fillStyle=c;ctx.fill();
 }
 function ore(x,y,i,angle=0){
  ctx.save();ctx.translate(x,y);ctx.rotate(angle+i*.73);ctx.scale(.78,.78);
  path([-10,-4,-4,-11,5,-10,11,-3,9,6,1,10,-8,7],paint(-6,-10,12,20,['#a0a6b9','#454663','#171325']),'#241732');
  path([-10,-4,-4,-11,5,-10,2,-4,-5,0],'#9493a3');
  path([-5,0,2,-4,9,6,1,10],'#393652');
  path([-6,0,-1,-4,3,-3,0,0],'#ffac32');
  path([5,-9,9,-4,4,-3],'#ffe591');
  ctx.restore();
 }
 function gear(x,y,r,angle){
  ctx.save();ctx.translate(x,y);ctx.rotate(angle);
  for(let i=0;i<8;i++){ctx.rotate(Math.PI/4);box(-3,-r,6,7,1,'#ec9130');}
  oval(0,0,r-3,r-3,'#ffce4c');oval(0,0,r-6,r-6,'#7d3044');oval(0,0,3,3,'#ffe695');ctx.restore();
 }
 // A sloping conveyor in screen space. Its two faces share the same top edge.
 function belt(x,y,X,Y,t){
  const d=Math.sign(X-x),w=32*d,h=16;
  const front=paint(0,y,0,Y-y+65,['#ffd785','#c96a42','#782855']);
  const edge=[x-w,y+h,X-w,Y+h,X+w,Y-h,x+w,y-h];
  path([x-w,y+h,X-w,Y+h,X-w,Y+h+41,x-w,y+h+41],front,'#381743');
  path([X-w,Y+h,X+w,Y-h,X+w,Y-h+41,X-w,Y+h+41],'#69274b','#361433');
  for(let i=0;i<4;i++)gear(x-w+(X-x)*(.12+i*.25),y+h+19+(Y-y)*(.12+i*.25),11,d*t*2*Math.PI);
  path(edge,'#2a1f40','#ffc368');
  ctx.save();ctx.clip();
  for(let n=-1;n<12;n++){
   const u=(n+t*10%1)/10,a=x+u*(X-x),b=y+u*(Y-y);
   path([a-w,b+h,a+w,b-h,a+w+d*16,b-h+6,a-w+d*16,b+h+6],paint(a,b-14,1,30,['#9083ad','#676389','#454165']),'#29233e');
  }
  ctx.restore();
  for(const k of [-1,1]){
   const a=x+k*w,b=y-k*h;
   path([a,b,X+k*w,Y-k*h,X+k*w,Y-k*h-5,a,b-5],'#ffbe39','#ffea97');
  }
 }
 function portal(x,y,blue,t){
  ctx.save();ctx.translate(x,y);ctx.scale(.6,1);
  const c=blue?'#43faff':'#ffbe39';
  ctx.shadowBlur=14;ctx.shadowColor=c;oval(0,0,27,27,c);ctx.shadowBlur=0;
  oval(0,0,22,22,'#271031');ctx.rotate(t*Math.PI*2);
  for(let j=0;j<6;j++){ctx.rotate(Math.PI/3);oval(0,24,3,2,'white');}
  ctx.restore();
 }
 function draw(t){
  ctx.clearRect(0,0,360,460);
  const phase=stages[currentStage()-1].route,feed=incoming(),now=reduced.matches?0:t;
  const progress=reduced.matches?.48:t;
  const run=(bits,fn)=>{
   for(let i=0;i<5;i++)if(bits&(1<<i))fn(i,(i-2)*11);
  };
  oval(182,404,163,47,'#10082550');
  const tint=['','#8543db','#2686ee','#e43964','#4a60df','#a53ede','#138eae'][phase];
  for(const [x,y,w,h] of [[49,95,64,226],[226,182,34,174],[75,252,58,108],[186,321,52,63]]){
   path([x,y,x+w,y,x+w,y+h+20,x,y+h],paint(x,y,w,h,[tint,tint,'#321a63']),'#441032');
   path([x+w,y,x+w+32,y-16,x+w+32,y+h+4,x+w,y+h+20],'#481331');
   path([x,y+h-6,x+w,y+h+14,x+w+32,y+h-2,x+w+32,y+h+4,x+w,y+h+20,x,y+h],'#eb9b39');
   box(x+5,y,4,h-10,2,'#ffbf7280');
  }
  belt(80,94,260,170,now);
  // The ram pushes the batch onto the conveyor and returns behind the next drop.
  const ram=22*Math.sin(Math.PI*Math.min(1,now*3));
  const rx=74+ram,ry=91+ram*.42;
  path([rx-22,ry+11,rx+22,ry-11,rx+22,ry-21,rx-22,ry+1],paint(rx,ry-18,1,25,gold),'#853533');
  // Canvas fallback for phones without WebGL.
  const armTime=feed?progress:0;
  const reach=Math.min(1,armTime/.31,(1-armTime)/.34);
  const wrist=156-57*reach,wy=19+23*reach;
  box(225,14,41,24,6,gold,'#241c38',3);
  ctx.save();
  ctx.lineCap='round';
  for(const [color,width] of [['#28203a',16],['#ffb321',11]]){
   ctx.beginPath();ctx.moveTo(241,28);ctx.lineTo(179,10);ctx.lineTo(wrist,wy);
   ctx.strokeStyle=color;ctx.lineWidth=width;ctx.stroke();
  }
  for(const [x,y] of [[241,28],[179,10],[wrist,wy]]){
   oval(x,y,8,8,'#363353');oval(x,y,4,4,'#d1e4f9');
  }
  ctx.translate(wrist,wy);ctx.rotate(.7-1.62*Math.sin(Math.PI*Math.min(1,armTime/.85))**4);
  path([-4,0,6,0,4,19,-6,24,-34,21,-22,12,-6,13],'#ffac20','#543022',2);
  ctx.restore();
  run(feed,(i,k)=>{
   const t=Math.max(0,Math.min(1,(progress-.35-.02*i)/.38));
   ore(wrist-11+(91+k-wrist)*t,wy+9+(82-k*.48-wy)*t*t,i,t*5);
  });
  run(f.rows[0],(i,k)=>{
   const u=Math.min(1,progress*1.14);
   const stagger=i%2?6:-6;
   const x=80+180*u+k+stagger,y=94+76*u-k*.48+stagger*.5;
   oval(x,y+4,10,4,'#180c284d');ore(x,y-5,i,u*5);
  });
  belt(260,205,93,282,now);
  const q=progress;
  if(phase===3){portal(214,211,false,now);portal(158,237,true,now);}
  if(phase===2){
   box(183,213,52,11,5,['#98fffb','#1bafb7']);
   for(let j=0;j<3;j++)box(195+j*13,217,6,14,3,silver);
  }
  if(phase===4)for(let j=0;j<7;j++)oval(118+j*18,260-j*8+(j%2?8:-8),5,5,'#ffc539');
  if(phase===5)gear(177,244,29,now*2*Math.PI);
  if(phase===6)for(let j=0;j<12;j++)oval(182+Math.cos(j)*12,202+((j/12+now*2)%1)*46,2,3,'#62ebff');
  run(f.rows[1],(i,k)=>{
   let u=q;
   if(phase===3)u=q<.5?q*.56:.61+(q-.5)*.78;
   const stagger=i%2?6:-6;
   const x=260-167*u+k-stagger,y=205+77*u+k*.48+stagger*.5;
   const lift=phase===2?Math.abs(Math.sin(q*2*Math.PI))*46:
    phase===4?Math.abs(Math.sin(6*q*Math.PI))*13:phase===5?26*Math.sin(q*2*Math.PI):0;
   oval(x,y+4,10,4,'#180c2855');
   ore(x,y-6-lift-28*Math.max(0,1-q*7),i,-u*6);
  });
  belt(94,319,262,393,now);
  // The press hides the conversion. Bars emerge only through its wine-coloured mouth.
  box(42,236,104,84,14,wine,'#35112e',3);
  box(38,229,112,15,6,gold,'#8a3f2b');
  for(const a of [49,125])box(a,244,13,64,5,silver);
  const heat=ctx.createRadialGradient(94,296,3,94,296,42);
  heat.addColorStop(0,'#fffacc');heat.addColorStop(.55,'#ff8618');heat.addColorStop(1,'#8a1624');
  box(63,267,62,42,6,'#360f35');ctx.fillStyle=heat;ctx.fill();
  gear(94,258,15,now*2*Math.PI);
  const down=Math.sin(Math.PI*now)**4;
  box(72,269,44,8+16*down,3,silver);
  box(38,295,113,29,9,wine,'#f9ad42',3);
  box(47,303,95,15,6,'#200b23');
  box(52,305,85,4,2,['#ff8b14','#ffe493']);
  for(let j=0;j<6;j++){
   const v=(now+j*.37)%1;
   oval(94+Math.sin(j*7)*25,285-35*v,1.8*(1-v),3*(1-v),'#ffef86');
  }
  if(phase===6){
   oval(94,286,38,12,'#ff6209');
   oval(94,285,31,8,'#ffcb25');
   for(let i=0;i<7;i++)oval(94+23*Math.sin(i*9+now*6),285+4*Math.cos(i*7+now*6),4,2,'#fff497');
   if(f.rows[2]&&q<.64){
    for(let i=0;i<=24;i++){
     const a=i/24;
     if(a>q/.39)break;
     oval(94+78*a,288+65*a*a,6,6,'#ff6400');
     oval(94+78*a,286+65*a*a,3,3,'#ffdf45');
    }
   }
   for(let i=0;i<14;i++){
    const a=(now*3+i*.37)%1;
    oval(198-25*a,310+45*a*a,2,3,'#89faff');
    if(f.rows[2]&&q>.39&&q<.82)oval(172+13*Math.sin(i),353-34*a,3+6*a,3+7*a,'#e2ffff65');
   }
  }
  // The cart's front wall masks the fall into the bin.
  for(const a of [228,292]){
   oval(a,437,13,13,'#1b152c');oval(a,437,8,8,'#adb3da');oval(a,437,4,4,'#5d4063');
  }
  box(202,391,119,44,12,wine,'#3e1036');
  box(200,386,123,26,12,gold);box(207,390,109,17,9,'#29102e');
  run(f.rows[2],(i,k)=>{
   if(phase===6&&q<.39)return;
   const u=Math.min(1,q*1.19),fall=Math.max(0,(q-.84)/.16);
   const stagger=(i%2?9:-9)*(1-fall);
   const x=94+168*u+k+stagger,y=319+74*u-k*.5+stagger*.48;
   oval(x,y+5,11,4,'#1e113755');
   bar(x,y-4+fall*29,.40,fall*.35);
  });
  box(203,403,116,30,10,wine,'#f9b737',2);
  crown(261,417,.77,'#ffd057');
  if(flash&&t<.55){
   ctx.font="900 24px 'Baloo 2',sans-serif";ctx.textAlign='center';
   ctx.strokeStyle='#350d30';ctx.lineWidth=5;ctx.strokeText('+'+flash,288,365);
   ctx.fillStyle='#ffed85';ctx.fillText('+'+flash,288,365);
  }
 }
 async function submit(command){
  if(pending||!alive)return;
  pending=true;
  const queued=mask;
  if(command!=='press')upgrades.forEach(b=>b.disabled=true);
  try{
   const r=await cloud.factory(command,queued);
   if(!alive)return;
   f=r.park.forge;
   if(command!=='press')start=performance.now()-phaseTime*cycleMs(f);
   if(command==='press'){
    mask=queuedMask;queuedMask=0;phaseTime=cueTime=0;flash=r.produced;start=performance.now();
    if(flash)sfx.collect(flash);
   }else sfx.upgrade();
   pending=false;refresh();
  }catch(e){pending=false;refresh();hint.textContent=e.message;start=performance.now();}
 }
 function tick(now){
  if(!alive)return;
  if(loading){frame=requestAnimationFrame(tick);return;}
  shakeBtn.disabled=(now-shakeAt)<3000;
  const resting=!f.auto&&!mask&&!queuedMask&&!f.rows.some(Boolean);
  if(resting){start=now;flash=0;}
  const t=phaseTime=Math.min(1,Math.max(0,(now-start)/cycleMs(f)));
  // Coalesce simultaneous impacts, including a jump from Shake.
  if(t>cueTime&&!resting&&!document.hidden){
   const {route,depth}=stages[currentStage()-1];
   const feed=incoming(),contact=[0,.35,.50,.12,.36,.55,.78][route];
   let stone=-1,metal=-1,tool=Infinity;
   for(let i=0;i<5;i++){
    const bit=1<<i,delay=laneDelay(i,depth);
    const hit=oreImpact(i),land=delay+metalImpact*(1-delay);
    if((feed&bit)&&cueTime<hit&&hit<=t)stone=i;
    if((f.rows[2]&bit)&&cueTime<land&&land<=t)metal=i;
    if(f.rows[1]&bit)tool=Math.min(tool,delay+contact*(1-delay));
   }
   if(feed&&cueTime<.275&&t>=.275)sfx.scoop();
   if(stone>=0)sfx.rock(stone);
   if(metal>=0){
    if(route===6)sfx.quench();
    sfx.steel(metal);
   }
   if(cueTime<tool&&tool<=t)sfx.machine(route);
  }
  cueTime=t;
  if(t>=1&&!pending&&!document.hidden)submit('press');
  if(now-drawnAt>=(resting?100:30)){
   if(draw3D)draw3D(t,f,incoming(),flash,currentStage(),shakeAt);
   else draw(t);
   drawnAt=now;
  }
  frame=requestAnimationFrame(tick);
 }
 machine.onclick=e=>{
  const b=machine.getBoundingClientRect();
  const lane=e.detail?Math.max(0,Math.min(4,Math.floor(5*(e.clientX-b.left)/b.width))):2;
  // Once the bucket leaves the bank, queue new taps for the following pass.
  const next=phaseTime>.24||incoming()===31||queuedMask!==0;
  const occupied=next?queuedMask|autoLane({...f,turn:f.turn+1}):incoming();
  const free=[0,1,2,3,4].filter(i=>!(occupied&(1<<i))).sort((a,b)=>Math.abs(a-lane)-Math.abs(b-lane));
  if(!free.length)return;
  if(!mask&&!queuedMask&&!f.auto&&!f.rows.some(Boolean))start=performance.now();
  if(next)queuedMask|=1<<free[0];
  else mask|=1<<free[0];
  showFeed();
  sfx.drop(count(next?queuedMask:incoming()));
 };
 shakeBtn.onclick=()=>{
  const now=performance.now();
  if(now-shakeAt<3000)return;
  shakeAt=now;
  const wasResting=!mask&&!queuedMask&&!f.auto&&!f.rows.some(Boolean);
  const next=!wasResting&&(phaseTime>.24||incoming()===31||queuedMask!==0);
  const occupied=next?queuedMask|autoLane({...f,turn:f.turn+1}):incoming();
  const free=[0,1,2,3,4].filter(i=>!(occupied&(1<<i)));
  for(const lane of free.slice(0,2)){
   if(next)queuedMask|=1<<lane;
   else mask|=1<<lane;
  }
  if(wasResting)start=now;
  else start-=cycleMs(f)*.32;
  showFeed();
  shakeBtn.classList.remove('is-pop');void shakeBtn.offsetWidth;shakeBtn.classList.add('is-pop');
  sfx.shake();
 };
 upgrades.forEach(btn=>btn.onclick=()=>submit(btn.dataset.upgrade));
 refresh();frame=requestAnimationFrame(tick);
 return ()=>{alive=false;clearTimeout(bannerTimer);controller.abort();cancelAnimationFrame(frame);};
}
