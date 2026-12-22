// A roleta do jogo atrás do King: metade à vista, metade escondida pela slot.
// Ela mostra o multiplicador que a carteira já confirmou. Aqui nada é sorteado para o prêmio.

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
 .kr-wheel .park-wheel{will-change:transform;scale:1.059;overflow:visible;box-shadow:inset 0 0 9px #26052480}
 .kr-wheel .park-wheel-rim{inset:-8px;box-shadow:0 0 0 2px #792e10,0 5px 15px #33082288,inset 0 2px 2px #fffbd4;
 background:linear-gradient(105deg,#b3600a,#ffdf65 18%,#fffbc2 32%,#ffb52e 48%,#fff5a0 70%,#b76008)}
 .kr-wheel .park-wheel>span:before{height:160px;background:linear-gradient(#ffeda5,#ffbf5699)}
 .kr-wheel .park-wheel>span>b{z-index:2;left:-40px;top:-146px;width:80px;text-align:center;font-size:26px;-webkit-text-stroke:4px #361043;paint-order:stroke;color:#fff9d6;text-shadow:0 2px #ffaf27,0 4px #460d22}
 .kr-wheel .park-wheel-pointer{top:-32px;transform:scale(.85);transform-origin:50% 0}
 .kr-wheel .park-wheel:after{content:'';position:absolute;inset:0;border-radius:50%;background:radial-gradient(closest-side,#24034955,transparent 72%,#fff2 94%,transparent)}
 .kr-wheel .is-winning>b{animation:krWheelWin .5s ease-out 2;transform-origin:50% 60%}
 @keyframes krWheelWin{40%{transform:scale(1.32)}}
 .park-circus-stage .park-mascot{translate:0 26px}
 .park-circus-stage:has([data-overlay="pays"]) .kr-wheel{visibility:hidden}
 .kr-wheel-fly{position:fixed;z-index:9998;left:0;top:0;pointer-events:none;font:900 46px/1 'Baloo 2',sans-serif;color:#fff7ab;-webkit-text-stroke:7px #7a2b06;paint-order:stroke;text-shadow:0 0 14px #ffb51f}
 @media(prefers-reduced-motion:reduce){.kr-wheel .is-winning>b{animation:none}}`;
export function installWheel(fc,stage,reduced){
 const style=document.createElement('style');style.textContent=CSS;document.head.append(style);
 const colors=POCKETS.map(x=>({1:'#223599',2:'#8622bb',5:'#d00850',10:'#f6810b'})[x]),el=document.createElement('div');
 el.className='kr-wheel';el.setAttribute('role','img');
 el.innerHTML=`<div class="park-wheel-machine"><div class="park-wheel-rim"></div><div class="park-wheel" style="background:conic-gradient(from ${-SEG/2}deg,${colors.map((c,i)=>`${c} ${i*SEG}deg ${(i+1)*SEG}deg`).join(',')})">${POCKETS.map((v,i)=>`<span style="--a:${i*SEG}deg;--half:${SEG/2}deg"><b>×${v}</b></span>`).join('')}</div><div class="park-wheel-pointer"></div></div>`;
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
