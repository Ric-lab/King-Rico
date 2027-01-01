// TESTE · os momentos da câmera da rodada (dono, 29/12: "mais mudança de tamanho e mais impacto"). Aqui só se avisa o palco; quanto a slot e a roda crescem em cada momento está em roda.css, e nunca fica abaixo do tamanho parado.
// Além disso o King dá um pulinho em cada momento. Os contadores não: presos ao aro, eles se soltavam dele. Nada aqui decide giro ou prêmio.
const TOTAL={1:.013,2:.018,5:.024,10:.031},ESTOURO={3:[.028],5:[.032,.022],10:[.038,.028,.022]};
const FORA='cubic-bezier(.12,.8,.3,1)',VOLTA='cubic-bezier(.45,0,.3,1)';

export function installZoom(fc,stage){
 // No Rico Robot o pulinho vale para as duas telas dele. A cor do cristal também sai daqui: cada momento avisa a sua, e ela só entra depois que o resultado está na tela (rico-robot.mjs).
 const rei=stage.querySelector('.park-mascot'),boneco=()=>globalThis.KingRico?.motor,pinta=(cor,ms)=>boneco()?.pinta?.(cor,ms),parado=matchMedia('(prefers-reduced-motion: reduce)');
 function pulinho(k,ms,atraso=0){
  if(parado.matches||document.hidden)return;
  for(const n of boneco()?.telas||[rei])n?.animate([[1,0,FORA],[1+k,.26,VOLTA],[1-k*.2,.68,VOLTA],[1,1]].map(([e,offset,easing])=>({transform:`scale(${e})`,offset,...(easing&&{easing})})),{duration:ms,delay:atraso,composite:'add'});
 }
 let degraus=[];
 // Um degrau por clarão, terminando sempre no mais alto do prêmio, que fica até a slot voltar para a trinca.
 function sobe(vezes){
  degraus.forEach(clearTimeout);stage.dataset.trCascata=3;const ate={3:1,5:2,10:3}[vezes]||1,poe=n=>{stage.dataset.trEstouro=n;};
  degraus=[0,250,550].slice(0,ate).map((t,i)=>setTimeout(()=>poe(i+1),t));
  degraus.push(setTimeout(desce,[0,520,800,1150][ate]));
 }
 function desce(){degraus.forEach(clearTimeout);degraus=[];delete stage.dataset.trEstouro;}
 return {
  // Toque no SPIN. Com o Rico Robot o pulinho vem quando ele solta a roda.
  abre(){desce();stage.classList.remove('tr-suspense','tr-poder','tr-foco');const pula=()=>pulinho(.028,620),b=boneco();if(b?.empurra)b.empurra(pula);else pula();},
  // Duas peças iguais já pararam e a terceira está chegando (festa.mjs escolhe em quais giros e com que câmera).
  // tr-foco: daqui até a revelação os números da roda ficam guardados, para não piscarem entre o suspense, a joia e as cascatas.
  suspense(liga){if(liga)stage.classList.add('tr-foco');stage.classList.toggle('tr-suspense',liga);},
  // Esmeralda e escudo: do brilho até as peças pousarem.
  poder(liga,tom){if(liga)pinta(tom==='green'?'verde':'azul');else pinta('rosa',700);if(liga)stage.classList.add('tr-foco');stage.classList.toggle('tr-poder',liga);},
  // Trinca: um pouco mais forte a cada cascata seguida.
  trinca(n,cor='dourado'){pinta(cor);stage.classList.add('tr-foco');stage.dataset.trCascata=Math.min(3,n);pulinho(.014+.0035*Math.min(3,n-1),400);},
  // SUPER, MEGA e MAX: um, dois e três, no compasso dos clarões da oficial.
  estouro(vezes){pinta('dourado');sobe(vezes);(ESTOURO[vezes]||ESTOURO[3]).forEach((k,i)=>pulinho(k,520,[0,250,550][i]));},
  // O número da roleta bateu no visor: do tamanho do multiplicador pago. Com o embalo alto cresce até 60%, sem passar do maior que já existe, e vem em dobro.
  total(x){pinta('dourado');const v=fc._vigor||0,k=Math.min(.038,(TOTAL[x]||.013)*(1+.6*v));pulinho(k,440);if(v>.45)pulinho(k*.6,420,330);},
  // A esmeralda ou o escudo pousou.
  pousa(){pulinho(.017,380);}
 };
}
