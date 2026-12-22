import {ball,pig} from './royal-art.mjs';
import {installWheel} from './royal-wheel.mjs';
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
 css.textContent=`
 /* The original wallet remains the coin-flight target and animated balance. */
 .park-circus-scene .kr-hud-row:has(.kr-level){--kr-hud-drop:calc(10px / var(--kr-hud-px-scale,1))}
 .park-circus-scene .kr-hud-row:has(.kr-level) .kr-menu-button{translate:0 calc(18px + var(--kr-hud-drop))}
 .park-circus-scene .kr-hud-row .kr-hud-balance:has(.kr-level){
  translate:0 calc(15px + var(--kr-hud-drop));scale:.90;height:39px!important;min-width:168px;max-width:260px;
  padding:0 34px 9px 35px;border:2px solid transparent;border-radius:24px!important;
  background:linear-gradient(#37216d,#170f40) padding-box,linear-gradient(#fff8ad,#f4a123 66%,#ffda68) border-box!important;
  box-shadow:0 2px #9b4514,0 4px 7px #190b4266,inset 0 2px 3px #0d032b}
 .park-circus-scene .kr-hud-row .kr-hud-balance:has(.kr-level)::before{
  width:35px;height:35px;left:-1px;filter:drop-shadow(0 2px 2px #130c42)}
 .kr-hud-row .kr-hud-balance:has(.kr-level)>div>span{font-size:var(--digits,18px)!important;color:white!important;text-shadow:0 2px #160733}
 .kr-hud-balance:has(.kr-level) [data-kr-wallet-value]{color:white!important;-webkit-text-fill-color:white!important}
 .kr-level{display:flex;align-items:center;white-space:nowrap;font:800 14px/1 'Baloo 2',sans-serif;color:#ffdf89;pointer-events:none}
 .kr-level>span{margin:2px 4px 0 3px;font-size:calc(var(--digits,18px) - 3px)}
 .kr-level b{position:absolute;right:-3px;top:-2px;min-width:35px;height:39px;box-sizing:border-box;padding:0 3px;display:grid;place-content:center;justify-items:center;line-height:.92;
  border-radius:18px;border:2px solid #ffdf6d;background:linear-gradient(#b556ed,#6826b8 58%,#401681);
  color:white;box-shadow:inset 0 2px #f9baff99,0 2px #9c4714;text-shadow:0 1px 2px #30094d}
 .kr-level b:before{content:'NV';font-size:10px;letter-spacing:.5px;color:#fff0a2}
 .kr-level i{position:absolute;left:35px;right:36px;bottom:4px;height:7px;background:#0d092c;border-radius:6px;overflow:hidden;box-shadow:0 1px #9970bd77}
 .kr-level i:before{content:'';display:block;width:var(--progress,0%);height:100%;border-radius:inherit;background:linear-gradient(#b9ffea,#23e8bc 44%,#06a7a2)}
 .park-circus-stage .park-reels [data-reel-symbol="11"],.park-pay-wheel{
 --reel-art:url("${ball}")!important;--pay-resource:url("${ball}")!important;--reel-size:94% auto!important;--reel-position:center!important;--reel-clip:0!important}
 .park-circus-stage .park-reels [data-reel-symbol="11"]{scale:.91 .91!important}
 /* Front-facing badges with a raised rim and a separate cast shadow. */
 .park-circus-stage:has(.kr-wheel) .park-reels .park-reel-cell:not([data-physical-moving=true]){
  filter:drop-shadow(0 2px .5px #64182a93) drop-shadow(0 3px 1px #59204452) drop-shadow(0 6px 5px #36133763)}
 /* One flat shadow while moving: the full stack halves the frame rate and the motion blur hides it. */
 .park-circus-stage:has(.kr-wheel) .park-reels .park-tape-cell{filter:drop-shadow(0 4px 0 #59204470)}
 .park-circus-stage:has(.kr-wheel) .park-reels .park-reel-cell:not([data-physical-moving=true]){scale:1.06}
 .park-circus-stage:has(.kr-wheel) .park-reels .park-tape-cell{
  transform:perspective(530px) translateZ(calc(30px + 28px * var(--bow,0)))!important}
 .park-key-count-wheel img,.park-ticket-wallet-art{content:url("${ball}")}
 .kr-royal{position:absolute;z-index:62;text-align:center;font:900 22px/1 'Baloo 2',sans-serif;left:50%;transform:translateX(-50%);border-radius:28px;border:3px solid #ffdb68;box-shadow:inset 0 2px 1px #ffffff73,0 3px 0 #672740,0 4px 7px #37202b66;background:linear-gradient(#8537c4,#321669);text-shadow:0 2px #4c1449;color:#fff6ad}
 .kr-factor{top:calc(629px - var(--park-game-lift));width:362px;height:39px;display:grid;grid-template-columns:1fr;align-items:center;pointer-events:none;white-space:nowrap;
 background:linear-gradient(180deg,#401455,#67187e 54%,#350940);border:3px solid #ffcb56;box-shadow:inset 0 3px 6px #260632,0 2px 0 #9e4f0c,0 4px 5px #33182770}
 .kr-factor output{font:900 20px/1 'Baloo 2',sans-serif;letter-spacing:.35px;color:white}
 .kr-factor[data-paid]{background:linear-gradient(#ffbd28,#ce4810)}
 .park-circus-stage:has(.kr-sure) [data-spin-btn] :is(.park-spin-luck,.park-spin-rim>img){display:none}
 .park-circus-stage:has(.kr-sure) [data-spin-btn][data-spin-btn] .park-spin-rim{height:195px;pointer-events:none}
 .park-circus-stage:has(.kr-sure) [data-spin-btn][data-spin-btn] .park-spin-rim::after{background-image:url("/assets/machine/spin-base-sure.svg")}
 .kr-sure{top:855px;width:var(--sure-width);--sure-width:178px;height:45px;touch-action:none;cursor:pointer;user-select:none;
 border:none;background:none;box-shadow:none;padding:0;--travel:100%}
 .kr-sure svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible;pointer-events:none;transform:perspective(150px) rotateX(25deg) scaleY(.85)}
 .kr-sure text{font:900 22px 'Baloo 2',sans-serif;letter-spacing:.65px;fill:#fffbea;paint-order:stroke;stroke:#561361;stroke-width:2.6px;stroke-linejoin:round}
 .kr-knob{offset-path:path('M18 19 Q99 30 180 19');offset-distance:var(--slide,0%);offset-rotate:0deg;offset-anchor:0 0;transition:offset-distance .18s}
 .kr-knob .tick,.kr-sure[aria-pressed=true] .arrow{display:none}
 .kr-sure[aria-pressed=true] .tick{display:block}
 .kr-sure[aria-pressed=true]{--slide:var(--travel)}
 .kr-sure[aria-pressed=true] .kr-track{fill:url(#krSlideOn)}
 .kr-sure[aria-pressed=true] text{stroke:#004747;fill:white}

 .kr-sure[data-drag] .kr-knob{transition:none}
 .kr-quiet [data-sym]{filter:brightness(.63) saturate(.7)}
 .kr-hot [data-sym]{filter:drop-shadow(0 0 6px #ffe77c)}
 .kr-quiet,.kr-hot{transition:background .18s}
 .kr-quiet{background:#260b4566}
 @media(prefers-reduced-motion:reduce){.kr-knob,.kr-quiet,.kr-hot{transition:none}}
 .kr-paid .park-spin-label{visibility:hidden}
 .kr-paid .park-spin-label:not(.park-spin-label-lit):after{content:attr(data-price);position:absolute;inset:0;display:grid;place-items:center;visibility:visible;color:#fff7ae}
 .kr-sure:disabled{filter:saturate(.74);opacity:.88}
 .park-circus-stage:has([data-overlay="pays"]) .kr-royal{display:none}
 .kr-mark:after{content:attr(data-boost);position:absolute;right:5px;top:6px;border-radius:14px;padding:4px 7px;font:900 19px/1 'Baloo 2',sans-serif;background:#571781;color:#ffef92;box-shadow:inset 0 0 0 2px #fbc830}
 .kr-hot{box-shadow:inset 0 0 0 4px #fff39d,inset 0 0 28px #ffb200;background:#ffbc2899}
 .kr-cofre{position:fixed;inset:0;z-index:99997;display:grid;place-items:center;background:radial-gradient(ellipse at 50% 39%,#9d47d4,#28064dfc 62%,#100623);font:900 25px/1.1 'Baloo 2',sans-serif;text-align:center;color:#fff2a2;text-shadow:0 3px #862350}
 .kr-cofre section{width:min(94vw,51vh,430px);display:grid;justify-items:center;gap:1vh}
 .kr-cofre svg{width:93%;filter:drop-shadow(0 0 20px #ffb3dc70)}
 .kr-cofre button{min-width:75%;font:inherit;color:#591041;border:3px solid #fff2b6;padding:14px;border-radius:40px;background:linear-gradient(#ffed78,#ff9b13);box-shadow:0 6px #b84309}
 .kr-cofre button:disabled{filter:saturate(.6)}
 .kr-cannon{width:100%;height:16vh;position:relative;display:grid;justify-items:center;align-items:end}
 .kr-cannon i{position:relative;width:25%;height:76%;background:linear-gradient(90deg,#18073f,#a085ff 32%,#5623a9 60%,#1f063d);border-radius:12% 12% 35% 35%;border-block:1.5vh solid #ffbe28;box-shadow:0 6px #85274c}
 .kr-cannon i:before{content:'♛';position:absolute;inset:15% 0;color:#ffe06d;font-size:5vh}
 .kr-cannon i:after{content:'';position:absolute;inset:-2.5vh -12% auto;height:2vh;background:#210831;border:5px solid #ffdc64;border-radius:50%}
 .kr-cannon img{position:absolute;height:7vh;bottom:75%;opacity:0}
 /* Preview only. Same relative reduction on both cabinet axes (1.214 × 1.11).
    Keep the spin face and its hit area together, with mirrored side keys. */
@media(max-width:600px) and (orientation:portrait){
 .park-circus-stage:has(.kr-wheel){--park-reel-x:min(1.04,calc((var(--park-view-width,453) + 4) / var(--park-view-scale,1) / 468.604))}
}
.park-circus-stage:has(.kr-wheel){--kr-machine-offset:calc(min(42px,40px / var(--park-view-scale,1)) - 15px / var(--park-view-scale,1))}
.park-circus-stage:has(.kr-wheel) .park-cabinet-body{transform:translateY(calc(14px + var(--kr-machine-offset))) scale(.99,.9052)}
.park-circus-stage .kr-wheel{top:calc(var(--kr-machine-offset) - 2px);height:300px}
.park-circus-stage .kr-wheel .park-wheel-machine{top:251px;transform:translate(-50%,-50%) scale(.94)}
.park-circus-stage:has(.kr-wheel) .park-mascot{translate:0 calc(90px + var(--kr-machine-offset))}
.park-circus-stage .kr-factor{top:calc(661px + var(--kr-machine-offset));width:calc(382px * var(--park-reel-x));height:49px}
.park-circus-stage:has(.kr-wheel) [data-spin-btn][data-spin-btn]{top:734px!important;scale:.76;rotate:x 7deg}
.park-circus-stage:has(.kr-wheel) .park-bet-step{top:778px!important;scale:.81;rotate:x 7deg}
.park-circus-stage:has(.kr-wheel) .park-bet-minus{left:43px!important;transform:skewX(1deg)!important}
.park-circus-stage:has(.kr-wheel) .park-bet-plus{left:320px!important;transform:skewX(-1deg)!important}
.park-circus-stage:has(.kr-wheel) .park-key-count{
 top:calc(662px + var(--kr-machine-offset))!important;z-index:64!important;width:68px!important;height:48px!important;display:flex!important;flex-direction:row;align-items:center;justify-content:center;gap:3px;
 background:none!important;box-shadow:none!important;border:none!important;padding:0!important}
.park-circus-stage:has(.kr-wheel) .park-key-count-shield{left:calc(50% - 148px * var(--park-reel-x) - 34px)!important}
.park-circus-stage:has(.kr-wheel) .park-key-count-wheel{left:calc(50% + 148px * var(--park-reel-x) - 34px)!important}
.park-circus-stage:has(.kr-wheel) .park-key-count b{font-size:17px!important;font-variant-numeric:tabular-nums}
.park-circus-stage:has(.kr-wheel) .park-key-count img{width:32px!important;height:32px!important;filter:drop-shadow(0 1px 1px #631737aa)}
.park-circus-stage:has(.kr-wheel) .park-key-count-wheel{flex-direction:row-reverse}
.park-physical-reel.kr-bowed::after{
 content:'';position:absolute;inset:64px 0;pointer-events:none;opacity:var(--bow,0);
 background:linear-gradient(#32134277,transparent 24%,#fff8c945 46%,#fff9e215 57%,transparent 73%,#37123688);
 box-shadow:inset 3px 0 7px #4911372b,inset -3px 0 7px #4911372b}
/* Replace the outdoor layers only in this skin. */
.park-circus-stage:has(.kr-wheel) :is(.park-aaa-park-fg,.park-aaa-cameo-canvas,.park-aaa-ambient-canvas,.park-aaa-sky-backdrop),
.park-circus-stage:has(.kr-wheel)::before,.park-circus-stage:has(.kr-wheel)::after,
.park-circus-scene:has(.kr-wheel) .park-circus-ambient::after{display:none}
.park-circus-scene:has(.kr-wheel) .park-circus-ambient{background:#131240 url('/assets/scenes/royal-ring.webp') center / 100% 100% no-repeat!important}
.park-circus-scene:has(.kr-wheel) .park-circus-ambient::before{
 content:'';position:absolute;inset:0;background:url('/assets/scenes/royal-egypt.webp') center / 100% 100% no-repeat;
 opacity:0;transition:opacity .65s ease-in-out;pointer-events:none}
.park-circus-scene[data-egypt=true] .park-circus-ambient::before{opacity:1}
@media(prefers-reduced-motion:reduce){.park-circus-scene .park-circus-ambient::before{transition:none}}
.park-circus-stage:has(.kr-wheel) .park-reel-frame::before{
 inset:-23px;height:auto;border-radius:0;box-shadow:none;
 background:url('/assets/machine/royal-reel.svg') center / 100% 100% no-repeat;
 filter:drop-shadow(0 4px 4px #36102485)}
.park-circus-stage:has(.kr-wheel) .park-reel-frame::after{display:none}
.park-circus-stage .kr-factor{
 border-radius:0 0 20px 20px;border:3px solid #9b4810;
 background:linear-gradient(100deg,#964100,#ffcf45 10%,#fff2a3 22%,#d37c0b 50%,#fff2a3 78%,#ffcf45 90%,#964100);
 box-shadow:inset 0 3px #fff7b0,inset 0 -4px #c5790f,0 6px 8px #48173077}
.kr-factor output{display:grid;place-items:center;width:55%;height:41px;justify-self:center;border-radius:0 0 19px 19px;
 background:linear-gradient(#220f39,#67228a);border:3px solid #ffdf69;box-shadow:0 2px 0 #884019,inset 0 3px 6px #210923}
.kr-factor[data-paid] output{background:linear-gradient(#9b3010,#ed8510);color:#fffad4}
 `;document.head.append(css);
 const factor=document.createElement('div'),sure=document.createElement('button');
 factor.className='kr-royal kr-factor';factor.innerHTML='<output aria-label="Prêmio">0</output>';
 const [right]=factor.children,wheel=installWheel(fc,stage,reduced);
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
 const clear=()=>cells.forEach(c=>{c.classList.remove('kr-mark','kr-hot','kr-quiet');delete c.dataset.boost;});
 const start=fc.reelsStart.bind(fc);
 fc.reelsStart=(...args)=>{
  clear();delete factor.dataset.paid;display('Prêmio','0');
  // Gira em todo giro comum, também com vilão: parada, ela entregaria a surpresa.
  if(!fc.state.feature)wheel.start();
  return start(...args);
 };
 async function show(round){
  const pace=fc.state.turbo ? .58 : 1;
  let sum=0,depth=0;
  for(const s of round.steps){
   depth++;sum+=s.units;
   fc.kingSet(depth>1?'cheer':'happy');
   const pitch=440*2**(Math.min(8,depth)/12);
   sound(fc,pitch);setTimeout(()=>sound(fc,pitch*1.5),100);
   display(depth===1?'TRINCA':'CASCATA '+depth,'+'+money(s.units/100));
   cells.forEach((c,i)=>c.classList.add(s.cells.includes(i)?'kr-hot':'kr-quiet'));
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
   await wait((s.lines.length>1?1700:1350)*pace);
   for(const i of s.cells){
    const c=cells[i];
    animate(c.firstElementChild,[{transform:'scale(1)'},{transform:'scale(1.14)',filter:'brightness(1.6)',offset:.4},{transform:'scale(.1)',opacity:0}],360*pace);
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
   cells.forEach(c=>c.classList.remove('kr-hot','kr-quiet'));
   fc.setState({grid:s.next.slice()});
   await new Promise(resolve=>requestAnimationFrame(resolve));
   s.from.forEach((src,i)=>{
    if(i!==src)animate(cells[i].firstElementChild,[{translate:'0 '+((src-i)/3*128)+'px',opacity:src<0?0:1},{translate:'0 7px',offset:.78,opacity:1},{translate:'0 0'}],520*pace);
   });
   await wait(reduced()?160:520*pace);
   sound(fc,300+depth*40,.07);await wait(320*pace);
  }
  if(!sum)display('Prêmio','0');
  if(sum){
   if(round.spinX>1){wheel.win();sound(fc,784,.24);await wheel.fly(right,820*pace);}
   display('TOTAL',money(round.units/100));
   factor.dataset.paid='';
   animate(right,[{scale:.8},{scale:1.18},{scale:1}],450);
   if(round.spinX>1){sound(fc,1046,.32);fc.kingSet('cheer')}
   await wait((round.spinX>1?1200:780)*pace);
  }
 }
 const payout=fc.payout.bind(fc);
 fc.payout=(res,...args)=>{
  const x=fc._cloudSpin?.outcome,r=x?.cascade;
  const stopped=wheel.stop(r?.spinX||1);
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
