// A roleta do jogo atrás do King: metade à vista, metade escondida pela slot.
// Ela mostra o multiplicador que a carteira já confirmou. Aqui nada é sorteado para o prêmio.
import {pocketColors} from '../../ui/park/wheel-palette.js';
export const POCKETS=[10,1,2,1,5,1,2,1,5,1,2,1];
const SEG=360/POCKETS.length,SPEED=.62,LEAD=170;
// Ângulo em que o vão escolhido para no ponteiro, sempre girando para a frente.
export function landing(angle,index,lead=LEAD){
 const goal=(360-index*SEG)%360;
 return angle+lead+((goal-angle-lead)%360+360)%360;
}
// Entre os vãos do mesmo valor, o mais próximo; o ×10 é único e por isso demora mais.
export function nearest(angle,x,lead=LEAD){
 return POCKETS.flatMap((v,index)=>v===x?[{index,to:landing(angle,index,lead)}]:[]).sort((a,b)=>a.to-b.to)[0];
}
const CSS=`
 .kr-wheel{position:absolute;z-index:0;left:0;width:453px;top:-20px;height:calc(203px - var(--park-game-lift));overflow:hidden;pointer-events:none}
 .kr-wheel .park-wheel-machine{left:226.5px;top:calc(217px - var(--park-game-lift));transform:translate(-50%,-50%) scale(1.09)}
 .kr-wheel .park-wheel{will-change:transform;overflow:visible}
 .kr-wheel .park-wheel-bulb.park-wheel-bulb{animation:none;box-shadow:0 0 6px #ffbd39}
 .kr-wheel .park-wheel-rim{box-shadow:0 4px 12px #0005}
 .kr-wheel .park-wheel>span:before{height:160px}
 .kr-wheel .park-wheel>span>b{left:-40px;top:-156px;width:80px;text-align:center;font-size:31px;-webkit-text-stroke:5px #3b0d4d;paint-order:stroke;color:#fff6cf;text-shadow:0 2px #3b0d4d}
 .kr-wheel .park-wheel-pointer{top:-25px;transform:scale(.72);transform-origin:50% 0}
 .kr-wheel .is-winning>b{animation:krWheelWin .5s ease-out 2;transform-origin:50% 60%}
 @keyframes krWheelWin{40%{transform:scale(1.32)}}
 .park-circus-stage .park-mascot{translate:0 26px}
 .park-circus-stage:has([data-overlay="pays"]) .kr-wheel{visibility:hidden}
 .kr-wheel-fly{position:fixed;z-index:9998;left:0;top:0;pointer-events:none;font:900 46px/1 'Baloo 2',sans-serif;color:#fff7ab;-webkit-text-stroke:7px #7a2b06;paint-order:stroke;text-shadow:0 0 14px #ffb51f}
 @media(prefers-reduced-motion:reduce){.kr-wheel .is-winning>b{animation:none}}`;
export function installWheel(fc,stage,reduced){
 const style=document.createElement('style');style.textContent=CSS;document.head.append(style);
 const colors=pocketColors(POCKETS.length,POCKETS),el=document.createElement('div');
 el.className='kr-wheel';el.setAttribute('role','img');
 el.innerHTML=`<div class="park-wheel-machine"><div class="park-wheel-rim"></div>${Array.from({length:24},(_,i)=>`<i class="park-wheel-bulb" style="--bulb-angle:${i*15}deg;--bulb-delay:${-i*.08}s"></i>`).join('')}<div class="park-wheel" style="background:conic-gradient(from ${-SEG/2}deg,${colors.map((c,i)=>`${c} ${i*SEG}deg ${(i+1)*SEG}deg`).join(',')})">${POCKETS.map((v,i)=>`<span style="--a:${i*SEG}deg;--half:${SEG/2}deg"><b>×${v}</b></span>`).join('')}</div><div class="park-wheel-pointer"></div></div>`;
 const mascot=stage.querySelector('.park-mascot');mascot.before(el);
 const machine=el.firstElementChild,rotor=el.querySelector('.park-wheel'),pockets=[...rotor.children];
 let angle=landing(0,1,0),at=0,raf=0,speed=0,brake=null,index=1,wake=[],done=Promise.resolve();
 const paint=()=>{rotor.style.transform='rotate('+angle.toFixed(2)+'deg)';};
 const label=x=>el.setAttribute('aria-label','Multiplicador ×'+x);
 function rest(){
  angle%=360;brake=null;raf=0;paint();machine.classList.remove('is-spinning');label(POCKETS[index]);
  for(const f of wake.splice(0))f();
 }
 function frame(){
  const now=fc.now(),dt=Math.min(60,Math.max(0,now-at));at=now;
  if(brake){
   const u=Math.min(1,(now-brake.t)/brake.ms);
   angle=brake.from+(brake.to-brake.from)*u*(2-u);paint();
   if(u>=1)return rest();
  }else{
   // Falta só a última fita: já começa a frear, para ninguém esperar pela roleta.
   if(Object.keys(fc._rs?.cells||{}).length===1&&speed>=SPEED)stop(fc._cloudSpin?.outcome?.cascade?.spinX);
   else{speed=Math.min(SPEED,speed+dt*SPEED/220);angle+=speed*dt;paint();}
  }
  raf=requestAnimationFrame(frame);
 }
 // Freia no valor confirmado e avisa quando o ponteiro parou nele. Chamar de novo não muda a parada.
 function stop(x){
  if(!POCKETS.includes(x))x=1;
  if(brake&&POCKETS[index]===x)return done;
  if(!raf||reduced()){
   if(POCKETS[index]!==x){const n=nearest(angle,x,0);index=n.index;angle=n.to;}
   cancelAnimationFrame(raf);rest();return Promise.resolve();
  }
  const n=nearest(angle,x);index=n.index;
  brake={t:fc.now(),from:angle,to:n.to,ms:2*(n.to-angle)/Math.max(.2,speed)};
  return done=new Promise(resolve=>{wake.push(resolve);setTimeout(resolve,3500);});
 }
 const clear=()=>pockets.forEach(p=>p.classList.remove('is-winning'));
 rest();
 return {
  start(){
   clear();if(reduced())return;
   brake=null;speed=raf?speed:0;at=fc.now();machine.classList.add('is-spinning');
   if(!raf)raf=requestAnimationFrame(frame);
  },
  stop,
  win(){clear();void rotor.offsetWidth;pockets[index].classList.add('is-winning');},
  // O número salta da roleta para o prêmio.
  async fly(target,ms){
   const x=POCKETS[index],a=pockets[index].firstElementChild.getBoundingClientRect(),b=target.getBoundingClientRect();
   const n=document.createElement('div');n.className='kr-wheel-fly';n.textContent='×'+x;document.body.append(n);
   const w=n.offsetWidth/2,h=n.offsetHeight/2,p=(r,s)=>`translate(${r.x+r.width/2-w}px,${r.y+r.height/2-h}px) scale(${s})`;
   try{await n.animate([{transform:p(a,.7)},{transform:p(a,1.5),offset:.35},{transform:p(b,.75)}],{duration:reduced()?1:ms,easing:'ease-in-out'}).finished;}catch{}
   n.remove();
  }
 };
}
