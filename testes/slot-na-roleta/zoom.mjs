// TESTE · o King na câmera da rodada (dono, 26/12: "aumenta um pouco o zoom na trinca", "dá mais efeitos de zoom").
// O zoom da roda e da slot é todo de roda.css: dois avanços que ficam e um recuo, sem tranco, como da V-62 à V-96. Na V-102 a roda e a slot também davam trancos e recuavam no SPIN; o dono não gostou (28/12: "não ficou bom, antes era top").
// Aqui só o King dá um pulinho em cada momento da rodada. Os contadores não: presos ao aro, eles se soltavam dele. Nada aqui decide giro ou prêmio.
const TOTAL={1:.013,2:.018,5:.024,10:.031},ESTOURO={3:[.028],5:[.032,.022],10:[.038,.028,.022]};
const FORA='cubic-bezier(.12,.8,.3,1)',VOLTA='cubic-bezier(.45,0,.3,1)';

export function installZoom(fc,stage){
 const rei=stage.querySelector('.park-mascot'),parado=matchMedia('(prefers-reduced-motion: reduce)');
 function pulinho(k,ms,atraso=0){
  if(parado.matches||document.hidden)return;
  rei?.animate([[1,0,FORA],[1+k,.26,VOLTA],[1-k*.2,.68,VOLTA],[1,1]].map(([e,offset,easing])=>({transform:`scale(${e})`,offset,...(easing&&{easing})})),{duration:ms,delay:atraso,composite:'add'});
 }
 return {
  // Toque no SPIN.
  abre(){pulinho(.028,620);},
  // Trinca: um pouco mais forte a cada cascata seguida.
  trinca(n){pulinho(.014+.0035*Math.min(3,n-1),400);},
  // SUPER, MEGA e MAX: um, dois e três, no compasso dos clarões da oficial.
  estouro(vezes){(ESTOURO[vezes]||ESTOURO[3]).forEach((k,i)=>pulinho(k,520,[0,250,550][i]));},
  // O número da roleta bateu no visor: do tamanho do multiplicador pago. Com o embalo alto cresce até 60%, sem passar do maior que já existe, e vem em dobro.
  total(x){const v=fc._vigor||0,k=Math.min(.038,(TOTAL[x]||.013)*(1+.6*v));pulinho(k,440);if(v>.45)pulinho(k*.6,420,330);},
  // A esmeralda ou o escudo pousou.
  pousa(){pulinho(.017,380);}
 };
}
