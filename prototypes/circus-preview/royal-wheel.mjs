// A roleta do jogo atrás do King: um disco inteiro, com a metade de baixo escondida pela slot.
// Ela mostra o multiplicador que a carteira já confirmou. Aqui nada é sorteado para o prêmio.

// 12 vãos largos (dono, 23/12).
export const POCKETS=[10,1,2,1,5,1,2,1,5,1,2,1];
// Cada valor tem sempre a mesma cor: [escuro, vivo, claro].
const TONES={1:['#1226c4','#1a6bff','#3fd0ff'],2:['#6a07c9','#b31cff','#ff7bff'],5:['#c4004f','#ff1268','#ff7a9a'],10:['#f04a00','#ff9200','#ffe23d']};
// Milissegundos que o número sorteado brilha antes de poder sossegar, num giro sem prêmio.
export const GLOW=900;
// Milissegundos que o número fica parado e grande, à vista.
export const HOLD={2:420,5:560,10:850};
const SEG=360/POCKETS.length,SPEED=.62,LEAD=170;
const spot=(r,deg)=>{const a=(deg-90)*Math.PI/180;return (r*Math.cos(a)).toFixed(2)+' '+(r*Math.sin(a)).toFixed(2);};
// O disco inteiro é uma imagem só: girar custa pouco no celular. As fatias vão até o centro, atrás do King,
// e escurecem para dentro, para ele se destacar.
function disc(){
 const arms=36,twist=34,inner=8;
 const vao=(v,i)=>`<path fill="url(#t${v})" d="M0 0L${spot(100,(i-.5)*SEG)}A100 100 0 0 1 ${spot(100,(i+.5)*SEG)}Z"/>`;
 // Braços em espiral: parados dão relevo, girando puxam o olho para dentro.
 const arm=k=>{const a=k*360/arms,w=180/arms,at=(r,t,s)=>spot(r,a+twist*t+s);return `M${at(inner,-1.9,0)}Q${at(42,-1.05,0)} ${at(71,0,0)}Q${at(85.5,.42,0)} ${at(100,1,0)}L${at(100,1,w)}Q${at(85.5,.42,w)} ${at(71,0,w)}Q${at(42,-1.05,w)} ${at(inner,-1.9,w)}Z`;};
 const stops=c=>[[0,c[0]],[.45,c[0]],[.7,c[1]],[.82,c[1]],[.89,c[0]],[.95,c[1]],[1,c[2]]].map(([at,tone])=>`<stop offset="${at}" stop-color="${tone}"/>`).join('');
 const svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="-100 -100 200 200"><defs>${Object.entries(TONES).map(([v,c])=>`<radialGradient id="t${v}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="100">${stops(c)}</radialGradient>`).join('')}<radialGradient id="k" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="100"><stop offset="0" stop-color="#1b0140" stop-opacity=".6"/><stop offset=".45" stop-color="#1b0140" stop-opacity=".34"/><stop offset=".72" stop-color="#1b0140" stop-opacity="0"/></radialGradient></defs>${POCKETS.map(vao).join('')}<path fill="#fff" opacity=".22" d="${Array.from({length:arms},(_,k)=>arm(k)).join('')}"/><circle r="100" fill="url(#k)"/><path stroke="#fff0a8" stroke-width="1.5" d="${POCKETS.map((_,i)=>`M0 0L${spot(100,(i+.5)*SEG)}`).join('')}"/></svg>`;
 return `url("data:image/svg+xml,${encodeURIComponent(svg)}")`;
}
// Ângulo em que o vão escolhido para no ponteiro, sempre girando para a frente.
export function landing(angle,index,lead=LEAD){
 const goal=(360-index*SEG)%360;
 return angle+lead+((goal-angle-lead)%360+360)%360;
}
// Entre os vãos do mesmo valor, o mais próximo; o ×10 é único e por isso demora mais.
export function nearest(angle,x,lead=LEAD){
 return POCKETS.flatMap((v,index)=>v===x?[{index,to:landing(angle,index,lead)}]:[]).sort((a,b)=>a.to-b.to)[0];
}
export function installWheel(fc,stage,reduced){
 const el=document.createElement('div');
 el.className='kr-wheel';el.setAttribute('role','img');
 el.innerHTML=`<div class="park-wheel-machine"><div class="park-wheel-rim"></div><div class="park-wheel">${POCKETS.map((v,i)=>`<span style="--a:${i*SEG}deg"><b data-x="×${v}">×${v}</b></span>`).join('')}</div><div class="park-wheel-pointer"></div></div>`;
 const mascot=stage.querySelector('.park-mascot');mascot.before(el);
 const machine=el.firstElementChild,rotor=el.querySelector('.park-wheel'),pockets=[...rotor.children];
 rotor.style.background=disc()+' center/100% 100% no-repeat';
 let angle=landing(0,1,0),at=0,raf=0,speed=0,brake=null,index=1,wake=[],done=Promise.resolve(),lit=0;
 const paint=()=>{rotor.style.transform='rotate('+angle.toFixed(2)+'deg)';};
 const label=x=>el.setAttribute('aria-label','Multiplicador ×'+x);
 // O número sorteado brilha até a rodada acabar (calm) e fica dourado, parado, até o próximo giro.
 function rest(drawn=true){
  angle%=360;brake=null;raf=0;paint();machine.classList.remove('is-spinning');label(POCKETS[index]);if(drawn){clear();pockets[index].classList.add('is-drawn');lit=performance.now();}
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
 const clear=()=>pockets.forEach(p=>p.classList.remove('is-winning','is-drawn','is-calm'));
 rest(false);
 return {
  start(){
   clear();if(reduced())return;
   brake=null;speed=raf?speed:0;at=fc.now();machine.classList.add('is-spinning');
   if(!raf)raf=requestAnimationFrame(frame);
  },
  stop,
  // Rodada encerrada: para de piscar.
  calm(){if(!raf&&performance.now()-lit>=GLOW)pockets[index].classList.toggle('is-calm',pockets[index].classList.contains('is-drawn'));},
  win(){pockets[index].classList.remove('is-winning','is-calm');void rotor.offsetWidth;pockets[index].classList.add('is-winning');},
  // O número salta da roleta, para grande no meio dos rolos e mergulha no visor.
  // Tempo real, sem o fator do turbo: o dono precisa ver. Quanto maior o valor, mais tempo no palco.
  async fly(stand,target,dive){
   const x=POCKETS[index],a=pockets[index].firstElementChild.getBoundingClientRect(),m=stand.getBoundingClientRect(),b=target.getBoundingClientRect();
   const n=document.createElement('div');n.className='kr-wheel-fly';n.textContent='×'+x;n.style.setProperty('--tone',TONES[x][0]);document.body.append(n);
   const w=n.offsetWidth/2,h=n.offsetHeight/2,big=m.width/95,p=(r,s)=>`translate(${r.x+r.width/2-w}px,${r.y+r.height/2-h}px) scale(${s})`;
   const step=(frames,duration,easing)=>n.animate(frames,{duration,easing,fill:'forwards'}).finished;
   try{
    if(reduced())await step([{transform:p(m,big)},{transform:p(m,big)}],HOLD[x]+300,'linear');
    else{
     await step([{transform:p(a,.25)},{transform:p(m,big*1.18),offset:.72},{transform:p(m,big)}],300,'ease-out');
     await step([{transform:p(m,big)},{transform:p(m,big*1.07)},{transform:p(m,big)}],HOLD[x],'ease-in-out');
     dive?.();
     await step([{transform:p(m,big)},{transform:p(m,big*1.12),offset:.28},{transform:p(b,.3)}],300,'ease-in');
    }
   }catch{}
   n.remove();
  }
 };
}
