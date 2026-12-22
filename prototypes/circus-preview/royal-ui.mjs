import {ball,pig} from './royal-art.mjs';
import {installWheel} from './royal-wheel.mjs';
import {installCoins} from './royal-coins.mjs';
import styles from './royal.css';
import engine from '../../cloud/engine.cjs';
const wait=ms=>new Promise(resolve=>setTimeout(resolve,ms));
const reduced=()=>matchMedia('(prefers-reduced-motion:reduce)').matches;
const money=n=>n.toLocaleString('pt-BR',{maximumFractionDigits:2});
const sound=(fc,hz,length=.14)=>{try{fc.pluck(hz,.05,length)}catch{}};
const animate=(node,frames,duration)=>node?.animate?.(frames,{duration:reduced()?1:duration,easing:'ease-out'});
export function installRoyal(fc,cloud){
 const stage=document.querySelector('.park-circus-stage');
 const scene=stage.closest('.park-circus-scene');
 const wallet=scene.querySelector('[data-bal]');
 const goal=document.createElement('span');
 goal.className='kr-level';goal.setAttribute('role','progressbar');
 goal.innerHTML='<b></b><i></i><span></span>';
 wallet.append(goal);
 let lastLevel=0,lastAmount=-1;
 function paintPhase(){
  const phase=cloud.park?.coinLevel||1;
  const override=scene.dataset.testScene;
  scene.dataset.phase=phase;
  scene.dataset.egypt=String(override?override==='egypt':phase%2===0);
 }
 function syncLevel(){
  const level=cloud.park?.coinLevel,target=cloud.park?.nextLevelCoins;
  if(!target)return;
  const amount=fc.shownBalance();
  if(lastLevel!==level){
   if(lastLevel&&(fc.state.spinning||fc.state.feature||fc.state.featLock||fc._cfRun||fc.state.balPending>0||fc.isCeleb()))return;
   if(lastLevel)delete scene.dataset.testScene;
   lastLevel=level;
   paintPhase();
   goal.firstChild.textContent=level;
   goal.lastChild.textContent='/ '+money(target);
   wallet.style.setProperty('--digits',Math.max(11,18-Math.max(0,money(target).length-5))+'px');
   goal.firstChild.style.fontSize=level<100?'17px':level<10000?'12px':'10px';
   goal.setAttribute('aria-valuemax',target);
   goal.setAttribute('aria-label','Nível '+level+' · meta de moedas');
   lastAmount=-1;
  }
  if(amount===lastAmount)return;
  lastAmount=amount;
  goal.style.setProperty('--progress',Math.min(100,100*amount/target)+'%');
  goal.setAttribute('aria-valuenow',Math.min(amount,target));
  goal.setAttribute('aria-valuetext',money(amount)+' de '+money(target)+' moedas');
 }
 scene.addEventListener('kr-scenery',paintPhase);
 const css=document.createElement('style');
 css.textContent=styles;document.documentElement.style.setProperty('--kr-ball','url("'+ball+'")');document.head.append(css);
 const factor=document.createElement('div'),sure=document.createElement('button');
 factor.className='kr-royal kr-factor';factor.innerHTML='<output aria-label="Prêmio">0</output>';
 const [right]=factor.children,wheel=installWheel(fc,stage,reduced),coins=installCoins(fc,right,reduced);
 function display(title,amount){
  right.setAttribute("aria-label",title);right.textContent=amount;
  right.style.fontSize=amount.length>10?'14px':amount.length>7?'17px':'20px';
 }
 sure.innerHTML=`<svg aria-hidden="true" viewBox="0 0 198 45">
  <defs>
   <linearGradient id="krThumb" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".42" stop-color="#fff5af"/><stop offset="1" stop-color="#ffb420"/></linearGradient>
   <linearGradient id="krSlide"><stop stop-color="#511394"/><stop offset=".35" stop-color="#9c31d6"/><stop offset=".68" stop-color="#d6319d"/><stop offset="1" stop-color="#7622ae"/></linearGradient>
   <linearGradient id="krSlideOn"><stop stop-color="#008982"/><stop offset="1" stop-color="#00bc62"/></linearGradient>
  </defs>
  <path class="kr-track" d="M13 3 Q99 14 185 3 C201 1 201 32 185 34 Q99 45 13 34 C-3 32 -3 1 13 3Z" fill="url(#krSlide)" stroke="#76350a" stroke-width="2.5"/>
  <path id="krSlideCurve" d="M5 26 Q99 37 193 26" fill="none"/>
  <text text-anchor="middle"><textPath href="#krSlideCurve" startOffset="50%">SURE WIN</textPath></text>
  <g class="kr-knob">
   <circle r="13.5" fill="url(#krThumb)" stroke="#8b4506" stroke-width="1.5"/>
   <g fill="none" stroke-linecap="round" stroke-linejoin="round">
    <path class="arrow" d="M-5 -5L0 0L-5 5M2 -5L7 0L2 5" stroke="#802172" stroke-width="3.2"/>
    <path class="tick" d="M-6 0L-2 5L7 -5" stroke="#006548" stroke-width="4"/>
   </g>
  </g>
 </svg>`;

 sure.className='kr-royal kr-sure';sure.type='button';
 stage.append(factor,sure);
 function refresh(){
  syncLevel();
  const free=!!cloud.park?.cloverFreeSpinId;
  const demo=!!document.getElementById('kr-preview-pick');
  if(demo)cloud.sure=false;
  sure.disabled=!!(demo||fc.state.spinning||fc.state.auto||fc.state.queued||fc.state.feature||fc.isCeleb()||free||cloud.park?.wheel);
  sure.setAttribute('aria-pressed',String(!!cloud.sure&&!free));
  stage.classList.toggle('kr-paid',!!cloud.sure&&!free);
  for(const n of stage.querySelectorAll('.park-spin-label'))if(n.dataset.price!==money(fc.bet()*5))n.dataset.price=money(fc.bet()*5);
  const key=stage.querySelector('.park-key-count-wheel');
  if(key?.getAttribute('aria-label')==='Suas roletas')key.setAttribute('aria-label','Balas do quebra-cofre');
  const label=free?'GIRO GRÁTIS':money(fc.bet()*5)+' MOEDAS';
  const hint='Garantido · '+label;
  if(sure.title!==hint){sure.title=hint;sure.setAttribute('aria-label',hint)}
 }
 stage.addEventListener('click',e=>{
  if(!e.target.closest('.park-key-count-wheel'))return;
  e.stopImmediatePropagation();
  const m=window.KingRicoPark.modal('<img class="park-defense-art" src="'+ball+'" alt=""><h2>Quebra-cofre</h2><p>Cada trinca vale uma bala. Junte 5 e dispare no cofrinho para ganhar moedas.</p><p>Garantido custa 5× a aposta e garante uma trinca. O prêmio pode ser menor que o custo.</p><button class="park-action park-action-blue">ENTENDI</button>','Quebra-cofre');
  m.querySelector('button').onclick=m.close;
 },true);
 let drag=null;
 function setSure(on){
  if(sure.disabled||!!cloud.sure===on)return;
  cloud.sure=on;refresh();sound(fc,on?880:440);
 }
 sure.onpointerdown=e=>{
  if(sure.disabled||drag||e.button!==0)return;
  sure.setPointerCapture(e.pointerId);
  drag={id:e.pointerId,x:e.clientX,start:cloud.sure?1:0};
 };
 sure.onpointermove=e=>{
  if(drag?.id!==e.pointerId)return;
  const dx=e.clientX-drag.x;
  if(Math.abs(dx)<5&&!sure.hasAttribute('data-drag'))return;
  sure.dataset.drag='';
  drag.value=Math.max(0,Math.min(1,drag.start+dx/(sure.getBoundingClientRect().width*.75)));
  sure.style.setProperty('--slide','calc('+drag.value+' * var(--travel))');
 };
 function finishSlide(e){
  if(drag?.id!==e.pointerId)return;
  const value=drag.value;
  drag=null;delete sure.dataset.drag;sure.style.removeProperty('--slide');
  if(e.type==='pointerup')setSure(value==null?!cloud.sure:value>=.5);
 }
 sure.onpointerup=sure.onpointercancel=sure.onlostpointercapture=finishSlide;
 sure.onclick=e=>{if(!e.detail)setSure(!cloud.sure)};
 refresh();const timer=setInterval(refresh,160);
 window.addEventListener('pagehide',()=>clearInterval(timer),{once:true});
 const cells=Array.from({length:9},(_,i)=>stage.querySelector('[data-sym="'+i+'"]').parentElement);
 const clear=()=>cells.forEach(c=>{c.classList.remove('kr-mark','kr-hot');delete c.dataset.boost;});
 const start=fc.reelsStart.bind(fc);
 fc.reelsStart=(...args)=>{
  coins.warm();clear();delete factor.dataset.paid;display('Prêmio','0');
  // Gira em todo giro comum, também com vilão: parada, ela entregaria a surpresa.
  if(!fc.state.feature)wheel.start();
  return start(...args);
 };
 // Trinca: cada símbolo salta na sua vez, com uma nota, sobre raios e um fio de luz.
 const BEAT=140;
 function celebrate(s,pitch,hold,pace){
  const lines=[...s.lines.map(i=>engine.ALL_LINES[i]),...s.ammo],still=reduced();
  const layer=document.createElement('div');layer.className='kr-trio';layer.setAttribute('aria-hidden','true');
  const at=i=>[cells[i].offsetLeft+cells[i].offsetWidth/2,cells[i].offsetTop+cells[i].offsetHeight/2];
  for(const line of lines){
   const [a,b]=[at(line[0]),at(line[2])],beam=document.createElement('i'),length=Math.hypot(b[0]-a[0],b[1]-a[1]);
   beam.className='kr-beam';
   beam.style.cssText='left:'+a[0]+'px;top:'+a[1]+'px;width:'+length+'px;rotate:'+Math.atan2(b[1]-a[1],b[0]-a[0])+'rad';
   layer.append(beam);animate(beam,[{transform:'scaleX(0)'},{transform:'scaleX(1)'}],BEAT*2*pace);
  }
  for(const i of s.cells){
   const beat=Math.min(...lines.filter(l=>l.includes(i)).map(l=>l.indexOf(i))),delay=still?0:beat*BEAT*pace;
   const [x,y]=at(i),burst=document.createElement('i');
   burst.className='kr-burst';burst.style.cssText='left:'+x+'px;top:'+y+'px';layer.append(burst);
   if(still)continue;
   burst.animate([{opacity:0,scale:.3},{opacity:1,scale:1.15,offset:.6},{opacity:1,scale:1}],{duration:320*pace,delay,fill:'backwards',easing:'ease-out'});
   cells[i].firstElementChild.animate([{transform:'none'},{transform:'translateY(-13px) scale(1.2)',offset:.11,easing:'ease-in'},{transform:'scale(1.02,.96)',offset:.22,easing:'ease-out'},{transform:'scale(1.08)',offset:.32},{transform:'scale(1.08)'}],{duration:hold-delay,delay,easing:'ease-out'});
  }
  cells[0].parentElement.append(layer);
  [1,1.26,1.5].forEach((step,k)=>setTimeout(()=>sound(fc,pitch*step,k===2?.3:.14),still?k*100:k*BEAT*pace));
  return ()=>{animate(layer,[{opacity:1},{opacity:0}],180);setTimeout(()=>layer.remove(),still?0:170);};
 }
 async function show(round){
  const pace=fc.state.turbo ? .58 : 1;
  let sum=0,depth=0;
  for(const s of round.steps){
   depth++;sum+=s.units;
   fc.kingSet(depth>1?'cheer':'happy');
   const pitch=440*2**(Math.min(8,depth)/12);
   display(depth===1?'TRINCA':'CASCATA '+depth,'+'+money(s.units/100));
   cells.forEach((c,i)=>c.classList.toggle('kr-hot',s.cells.includes(i)));
   animate(right,[{scale:.7},{scale:1.13},{scale:1}],420);
   if(s.ammo.length){
    display('+1 BALA',s.units?'+'+money(s.units/100):'0');
    const center=cells[s.ammo[0][1]].getBoundingClientRect(),end=stage.querySelector('.park-key-count-wheel').getBoundingClientRect();
    const img=document.createElement('img');img.src=ball;
    img.style.cssText='position:fixed;pointer-events:none;z-index:9998;width:64px;left:'+(center.x+center.width/2-32)+'px;top:'+(center.y+center.height/2-32)+'px';
    document.body.append(img);
    animate(img,[{scale:1.3},{translate:(end.x+end.width/2-center.x-center.width/2)+'px '+(end.y+end.height/2-center.y-center.height/2)+'px',scale:.35}],540);
    setTimeout(()=>img.remove(),reduced()?0:530);
   }
   const hold=(s.lines.length>1?1700:1350)*pace,end=celebrate(s,pitch,hold,pace);
   await wait(hold);end();
   for(const i of s.cells){
    const c=cells[i];
    animate(c.firstElementChild,[{transform:'scale(1.08)'},{transform:'scale(1.18)',filter:'brightness(1.6)',offset:.4},{transform:'scale(.1)',opacity:0}],360*pace);
    if(s.ammo.flat().includes(i))continue;
    c.classList.add('kr-mark');c.dataset.boost='×'+Math.min(8,s.marks[i]*2);
   }
   if(!reduced())for(const i of s.cells){
    for(let k=0;k<7;k++){
     const spark=document.createElement('i'),a=k*Math.PI*2/7;
     spark.style.cssText='position:absolute;left:47%;top:47%;width:9px;height:9px;border-radius:50%;background:#fff9c6;box-shadow:0 0 7px 3px #ffbd27';
     cells[i].append(spark);
     animate(spark,[{scale:1},{translate:Math.cos(a)*58+'px '+Math.sin(a)*58+'px',scale:0,opacity:0}],250);
     setTimeout(()=>spark.remove(),240);
    }
   }
   sound(fc,170,.08);
   await wait(reduced()?80:345*pace);
   cells.forEach(c=>c.classList.remove('kr-hot'));
   fc.setState({grid:s.next.slice()});
   await new Promise(resolve=>requestAnimationFrame(resolve));
   s.from.forEach((src,i)=>{
    if(i!==src)animate(cells[i].firstElementChild,[{translate:'0 '+((src-i)/3*128)+'px',opacity:src<0?0:1},{translate:'0 7px',offset:.78,opacity:1},{translate:'0 0'}],520*pace);
   });
   await wait(reduced()?160:520*pace);
   sound(fc,300+depth*40,.07);await wait((depth<round.steps.length?320:90)*pace);
  }
  if(!sum)display('Prêmio','0');
  if(sum){
   if(round.spinX>1){wheel.win();sound(fc,784,.24);await wheel.fly(right,560*pace);}
   // O número bateu no visor: total, última luz, som e moedas no mesmo instante.
   display('TOTAL',money(round.units/100));
   factor.dataset.paid='';
   animate(right,[{scale:.7},{scale:1.35},{scale:1}],380);
   strike(round.spinX>1);
  }
 }
 // Uma batida só: todas as lâmpadas e um clarão atrás da máquina. Substitui as piscadas nas trincas.
 let struck=false,cash=false;
 const glow=document.createElement('div');glow.className='kr-strike';glow.setAttribute('aria-hidden','true');
 stage.querySelector('.kr-wheel').before(glow);
 function strike(multiplied){
  struck=cash=true;coins.hit(multiplied);
  factor.classList.remove('kr-struck');void factor.offsetWidth;if(!reduced())factor.classList.add('kr-struck');
  if(!reduced())glow.animate([{opacity:0,scale:.7},{opacity:1,scale:1,offset:.16},{opacity:0,scale:1.12}],{duration:620,easing:'ease-out'});
  const lights=fc.buildLights();if(!lights)return;
  for(const b of lights){
   fc.lightStop(b);
   b.dA=b.dim.animate([{opacity:0},{opacity:0}],{duration:1,fill:'forwards'});
   b.gA=b.glow.animate([{opacity:.2},{opacity:1,offset:.12},{opacity:1,offset:.4},{opacity:.35}],{duration:700,easing:'ease-out',fill:'forwards'});
  }
  fc._lightsHeld=true;clearTimeout(fc._flashT);fc._flashT=setTimeout(()=>fc.lightsRest(),900);
 }
 const flash=fc.lightsFlash.bind(fc),bar=fc.barPrize.bind(fc),count=fc.countUp.bind(fc);
 fc.lightsFlash=big=>{if(struck)struck=false;else flash(big);};
 // As moedas contam o prêmio. O contador antigo não aparece aqui, apitava por cima e pesava no voo.
 fc.countUp=(total,title,modal)=>{
  if(!cash||modal)return count(total,title,modal);
  clearInterval(fc.counter);fc.setState({displayWin:total,showWin:false,winTitle:title,winBigText:null});
 };
 fc.barPrize=(...args)=>{fc._coinLead=cash?0:630;bar(...args);cash=false;};
 const payout=fc.payout.bind(fc);
 fc.payout=(res,...args)=>{
  const x=fc._cloudSpin?.outcome,r=x?.cascade;
  const stopped=wheel.stop(r?.spinX||1);
  struck=cash=false;fc._payLead=r?.steps.length?0:undefined;
  if(!r)return payout(res,...args);
  if(!r.steps.length){display('Prêmio','0');return payout(res,...args)}
  stopped.then(()=>show(r)).catch(console.error).finally(()=>{
   clear();fc.setState({grid:r.grid.slice(),peaches:cloud.park?.wheel?5:x.peaches,...(cloud.park?.wheel?{auto:false}:{})});
   payout({...res,peach:[],lines:[],cells:[]},...args);
  });
 };
}

export function openPig(fc,w,request,close,finish){
 const el=document.createElement('div');
 el.className='kr-cofre';el.setAttribute('role','dialog');el.setAttribute('aria-label','Quebra-cofre');
 el.innerHTML=`<section>QUEBRA-COFRE REAL${pig}<strong></strong><div class="kr-cannon"><img alt="" src="${ball}"><i></i></div><button>DISPARAR</button></section>`;
 document.body.append(el);
 const btn=el.querySelector('button'),target=el.querySelector('svg'),barrel=el.querySelector('i'),score=el.querySelector('strong');
 let shots=w.shots,prize=w.result?.extraUnits;
 function paint(){
  el.querySelectorAll('.fracture').forEach((n,i)=>n.setAttribute('opacity',i<shots?1:0));
  score.textContent=shots===5?'+'+money(prize/100)+' MOEDAS':'● '.repeat(5-shots)+'○ '.repeat(shots);
  if(shots>0&&shots<5)score.textContent+='  +'+money(Math.floor(w.baseUnits/10)*shots/100);
  if(shots===5){btn.textContent='RECEBER';target.style.opacity='0';barrel.style.visibility='hidden';score.style.fontSize='1.4em';score.style.translate='0 -10vh'}
 }
 paint();btn.focus();
 btn.onclick=async()=>{
  if(btn.disabled)return;
  btn.disabled=true;
  try{
   if(shots===5){
    await close();el.remove();finish();return;
   }
   const result=await request(w.id,shots+1);
   shots=result.shots;prize=result.prizeUnits;
   sound(fc,88,.32);fc.hap('lastStop');
   animate(barrel,[{translate:'0 0'},{translate:'0 20px'},{translate:'0 0'}],320);
   animate(el.querySelector('img'),[{opacity:1},{opacity:1,translate:'0 -22vh',scale:.6}],220);
   await wait(reduced()?0:215);
   sound(fc,480+shots*75);paint();
   animate(target,shots===5?[{scale:1,opacity:1},{scale:1.32,filter:'brightness(3)'},{scale:.2,opacity:0}]:[{rotate:'-6deg'},{rotate:'5deg'},{rotate:'0deg'}],390);
   if(shots===5){
    for(let i=0;i<22&&!reduced();i++){
     const coin=document.createElement('b'),a=i*Math.PI*2/22;
     coin.textContent='♛';
     coin.style.cssText='position:absolute;top:39%;left:47%;pointer-events:none;border-radius:50%;background:#ffb800;color:#b04a06;border:3px solid #fff294;width:32px;height:32px;text-shadow:none';
     el.append(coin);
     animate(coin,[{scale:0},{translate:Math.cos(a)*17+'vh '+Math.sin(a)*16+'vh',offset:.45},{translate:Math.cos(a)*24+'vh 47vh',rotate:'540deg',opacity:0}],920);
     setTimeout(()=>coin.remove(),910);
    }
    fc.sfxCoins();fc.kingSet('cheer')}
   await wait(390);
  }catch(e){score.textContent=e.message}
  finally{btn.disabled=false}
 };
}
