// Altura do King com a roleta: sobem o bastante para a mão com o cetro aparecer e nunca entram na faixa do saldo e do menu.
// Onde a tela é curta, os dois encolhem juntos a partir da borda de cima da slot (--kr-hero), sem desalinhar a coroa.
const GAP=3; // Folga abaixo do saldo, em pixels da tela.
export function installHead(stage){
 const wheel=stage.querySelector('.kr-wheel'),tip=wheel.querySelector('.park-wheel-pointer'),row=()=>document.querySelector('.kr-hud-row');
 let seen='';
 function place(){
  const hud=row(),box=wheel.getBoundingClientRect(),view=stage.getBoundingClientRect().width/stage.offsetWidth;
  if(!hud||!box.height||!view)return;
  const bottom=s=>hud.querySelector(s)?.getBoundingClientRect().bottom||0,head=Math.max(bottom('.kr-hud-balance')+GAP,bottom('.kr-menu-button'));
  if(head<=GAP)return; // Saldo escondido (voo do avião): fica como está.
  const now=box.height/wheel.offsetHeight/view,line=box.top+box.height*parseFloat(getComputedStyle(wheel).transformOrigin.split(' ')[1])/wheel.offsetHeight;
  const need=(line-tip.getBoundingClientRect().top)/now,size=Math.min(1,(line-head)/need).toFixed(4);
  if(size===seen||!(size>.5))return;
  seen=size;stage.style.setProperty('--kr-hero',size);
 }
 new MutationObserver(place).observe(stage,{attributes:true,attributeFilter:['style']});
 window.addEventListener('resize',()=>requestAnimationFrame(place));
 document.fonts?.ready.then(place);
 place();
 return place;
}
