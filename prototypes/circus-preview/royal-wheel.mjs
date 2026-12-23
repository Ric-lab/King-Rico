// A roleta do jogo atrás do King: metade à vista, metade escondida pela slot.
// Ela mostra o multiplicador que a carteira já confirmou. Aqui nada é sorteado para o prêmio.

// 16 vãos: a largura do vão do topo bate nas bolinhas de fora da coroa (ver --kr-hub em royal.css).
export const POCKETS=[10,1,2,1,5,1,2,1,5,1,2,1,5,1,2,1];
// Milissegundos que o número fica parado e grande, à vista.
export const HOLD={2:420,5:560,10:850};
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
export function installWheel(fc,stage,reduced){
 const colors=POCKETS.map(x=>({1:'#223599',2:'#8622bb',5:'#d00850',10:'#f6810b'})[x]),el=document.createElement('div');
 el.className='kr-wheel';el.setAttribute('role','img');
 el.innerHTML=`<div class="park-wheel-machine"><div class="park-wheel-rim"></div><div class="park-wheel" style="background:conic-gradient(from ${-SEG/2}deg,${colors.map((c,i)=>`${c} ${i*SEG}deg ${(i+1)*SEG}deg`).join(',')})">${POCKETS.map((v,i)=>`<span style="--a:${i*SEG}deg;--half:${SEG/2}deg"><b data-x="×${v}"${v===10?' style="font-size:39px"':''}>×${v}</b></span>`).join('')}</div><div class="park-wheel-pointer"></div></div>`;
 const mascot=stage.querySelector('.park-mascot');mascot.before(el);
 const machine=el.firstElementChild,rotor=el.querySelector('.park-wheel'),pockets=[...rotor.children];
 let angle=landing(0,1,0),at=0,raf=0,speed=0,brake=null,index=1,wake=[],done=Promise.resolve();
 const paint=()=>{rotor.style.transform='rotate('+angle.toFixed(2)+'deg)';};
 const label=x=>el.setAttribute('aria-label','Multiplicador ×'+x);
 // O número sorteado fica dourado até o próximo giro.
 function rest(drawn=true){
  angle%=360;brake=null;raf=0;paint();machine.classList.remove('is-spinning');label(POCKETS[index]);if(drawn){clear();pockets[index].classList.add('is-drawn');}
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
 const clear=()=>pockets.forEach(p=>p.classList.remove('is-winning','is-drawn'));
 rest(false);
 return {
  start(){
   clear();if(reduced())return;
   brake=null;speed=raf?speed:0;at=fc.now();machine.classList.add('is-spinning');
   if(!raf)raf=requestAnimationFrame(frame);
  },
  stop,
  win(){pockets[index].classList.remove('is-winning');void rotor.offsetWidth;pockets[index].classList.add('is-winning');},
  // O número salta da roleta, para grande no meio dos rolos e mergulha no visor.
  // Tempo real, sem o fator do turbo: o dono precisa ver. Quanto maior o valor, mais tempo no palco.
  async fly(stand,target,dive){
   const x=POCKETS[index],a=pockets[index].firstElementChild.getBoundingClientRect(),m=stand.getBoundingClientRect(),b=target.getBoundingClientRect();
   const n=document.createElement('div');n.className='kr-wheel-fly';n.textContent='×'+x;n.style.setProperty('--tone',colors[index]);document.body.append(n);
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
