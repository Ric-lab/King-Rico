// TESTE · câmera da rodada (dono, 26/12: "aumenta um pouco o zoom na trinca", "dá mais efeitos de zoom").
// Só aproxima o que já está na tela: slot, roda, contadores presos ao aro e King. O fundo e a base (visor, SPIN e botões) ficam parados, para a slot saltar deles e o celular simples não engasgar.
// Nada é desenhado a mais e nada aqui decide giro ou prêmio. As medidas caíram pela metade em 26/12, quando o dono achou que as coisas estavam "crescendo muito na tela".
// Há dois tipos de movimento. O avanço que fica (roda e slot juntas --tr-z, slot sobre a roda --tr-m, em roda.css) e o tranco, que vai e volta em menos de meio segundo (aqui).
// Nos trancos da cena inteira a roda e a slot crescem o mesmo tanto, então o aro nunca chega mais perto dos números.
const PARADA=[.012,.016,.024],TOTAL={1:.018,2:.026,5:.034,10:.044},ESTOURO={3:[.04],5:[.046,.032],10:[.054,.04,.032]};
const FORA='cubic-bezier(.12,.8,.3,1)',VOLTA='cubic-bezier(.45,0,.3,1)';

export function installZoom(fc,stage){
 const pega=q=>stage.querySelector(q);
 const roda=pega('.kr-wheel'),miolo=pega('.kr-cabinet-impact'),rei=pega('.park-mascot');
 const parado=matchMedia('(prefers-reduced-motion: reduce)');
 const quadros=k=>[[1,0,FORA],[1+k,.26,VOLTA],[1-k*.2,.68,VOLTA],[1,1]].map(([e,offset,easing])=>({transform:`scale(${e})`,offset,easing}));
 function tranco(alvos,ms,atraso=0){
  if(parado.matches||document.hidden)return;
  for(const [alvo,k] of alvos)if(k)alvo?.animate(quadros(k),{duration:ms,delay:atraso,composite:'add'});
 }
 // Os contadores estão presos ao aro: vão para fora o mesmo tanto que ele.
 function borda(quadros,ms,atraso=0){
  if(parado.matches||document.hidden)return;
  const mola=(alvo,x,y)=>alvo?.animate(quadros.map(({k,...q})=>({...q,transform:`translate(${(x*k).toFixed(2)}px,${(y*k).toFixed(2)}px)`})),{duration:ms,delay:atraso,composite:'add'});
  mola(pega('.park-key-count-shield'),-155,178);mola(pega('.park-key-count-wheel'),155,178);
 }
 const vai=k=>[[0,0,FORA],[k,.26,VOLTA],[-k*.2,.68,VOLTA],[0,1]].map(([k,offset,easing])=>({k,offset,...(easing&&{easing})}));
 const tudo=(k,ms,atraso)=>{tranco([[roda,k],[miolo,k],[rei,k*.7]],ms,atraso);borda(vai(k),ms,atraso);};

 // Cada fita que trava empurra a slot, a última com mais força. Com duas peças iguais já travadas, a slot avança devagar até a terceira parar:
 // é o mesmo suspense que a oficial marca com o som, e ele vem das peças que já estão à vista, ganhe ou não.
 const para=fc.reelColumnStop.bind(fc);let suspense=false;
 fc.reelColumnStop=(casas,quando,o)=>{
  const k=casas[0]%3;if(k===0)limpa();if(k===2)suspense=!!o.suspense;
  // Em celular lento o aviso da batida pode não vir (o motor tem uma janela de poucos quadros); o fim da fita sempre vem.
  let bateu=false;
  const bate=()=>{
   if(bateu)return;bateu=true;
   if(k===2)stage.classList.remove('tr-suspense');
   if(fc.state.feature)return;
   if(k===1&&suspense)stage.classList.add('tr-suspense');
   tranco([[miolo,PARADA[k]]],k===2?360:260);
  };
  return para(casas,quando,{...o,onImpact:()=>{o.onImpact?.();bate();},onDone:()=>{bate();o.onDone?.();}});
 };
 function limpa(){suspense=false;stage.classList.remove('tr-suspense','tr-poder');delete stage.dataset.trCascata;}

 return {
  // Toque no SPIN: o King e os contadores acompanham o pulso da roda (roda.mjs).
  abre(quadros,ms){tranco([[rei,.028]],620);borda(quadros,ms);},
  // Trinca: a cena inteira avança e fica. Cada cascata seguinte avança mais um pouco que a anterior.
  trinca(n){stage.dataset.trCascata=Math.min(3,n);tudo(.02+.005*Math.min(3,n-1),400);},
  // SUPER, MEGA e MAX: um, dois e três trancos, no compasso dos clarões da oficial.
  estouro(vezes){(ESTOURO[vezes]||ESTOURO[3]).forEach((k,i)=>tudo(k,520,[0,250,550][i]));},
  // O número da roleta bateu no visor: o tranco é do tamanho do multiplicador que foi pago.
  // Com o embalo alto ele cresce até 60%, sem passar do maior tranco que já existe, e bate duas vezes.
  total(x){const v=fc._vigor||0,k=Math.min(.054,(TOTAL[x]||.018)*(1+.6*v));tudo(k,440);if(v>.45)tudo(k*.6,420,330);},
  // Esmeralda e escudo: avança enquanto as duas peças brilham, segura no raio do King e bate quando elas pousam.
  poder(liga){stage.classList.toggle('tr-poder',liga);},
  pousa(){tudo(.024,380);},
  // A roda parou no número: só ela dá um passinho. Igual em todo giro, para não festejar giro perdido.
  parou(){tranco([[roda,.018],[miolo,.018]],300);borda(vai(.018),300);}
 };
}
