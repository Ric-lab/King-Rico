// TESTE · câmera da rodada (dono, 26/12: "aumenta um pouco o zoom na trinca", "dá mais efeitos de zoom").
// Só aproxima o que já está na tela: slot, roda, contadores presos ao aro e King. O fundo e a base (visor, SPIN e botões) ficam parados, para a slot saltar deles e o celular simples não engasgar.
// Nada é desenhado a mais e nada aqui decide giro ou prêmio. O dono já achou demais quando a slot crescia de 25% a 38% (26/12: "as coisas estão crescendo muito na tela").
// Há dois tipos de movimento: o avanço que fica (--tr-z, em roda.css) e o tranco, que vai e volta em menos de meio segundo (aqui).
// É uma câmera só: roda, slot, contadores e King recebem o mesmo tranco, na mesma hora. Da V-61 à V-101 a roda e a slot não se mexiam nos trancos (só o King e os contadores), e o dono sentiu falta:
// "o zoom ficou do mesmo tamanho da slot, perdeu um pouco dos efeitos" (28/12). Conta do limite: os doze números cabem inteiros na tela até 1,07 vez o tamanho parado; o avanço (1,025) vezes o maior tranco (1,036) dá 1,062 e deixa folga na beira.
const PARADA=[.016,.022,.034],TOTAL={1:.022,2:.03,5:.036,10:.042},ESTOURO={3:[.034],5:[.035,.03],10:[.036,.034,.032]};
const FORA='cubic-bezier(.12,.8,.3,1)',VOLTA='cubic-bezier(.45,0,.3,1)';

export function installZoom(fc,stage){
 const pega=q=>stage.querySelector(q);
 const roda=pega('.kr-wheel'),miolo=pega('.kr-cabinet-impact'),rei=pega('.park-mascot');
 const parado=matchMedia('(prefers-reduced-motion: reduce)');
 // quadros: [quanto cresce, instante de 0 a 1, curva até o próximo].
 // A última fita e a roda param quase juntas: o tranco novo sai de onde o anterior está, em vez de somar com ele. Somados, passavam do limite.
 let vivas=[];const agora=()=>new DOMMatrix(getComputedStyle(roda).transform).a-1;
 function camera(quadros,ms){
  if(parado.matches||document.hidden)return;
  const antes=vivas,inicio=agora();vivas=[];
  const anda=(alvo,como)=>{if(alvo)vivas.push(alvo.animate(quadros.map(([k,offset,easing],i)=>({transform:como(i?k:inicio),offset,...(easing&&{easing})})),{duration:ms,composite:'add'}));};
  anda(roda,k=>`scale(${1+k})`);
  // A slot vai um nada além da roda: é o que a faz saltar da faixa. Com 1,15 vez, o aro nunca chega nos números.
  anda(miolo,k=>`scale(${1+k*1.15})`);
  anda(rei,k=>`scale(${1+k*.7})`);
  // Os contadores estão presos ao aro: seguem a beira pelo mesmo caminho de --tr-gx, --tr-gy e --tr-gira, para continuar inteiros na tela.
  for(const [nome,lado] of [['shield',-1],['wheel',1]])anda(pega('.park-key-count-'+nome),k=>`translate(${(-34*k*lado).toFixed(2)}px,${(312*k).toFixed(2)}px) rotate(${(51.8*k*lado).toFixed(2)}deg)`);
  antes.forEach(a=>a.cancel());
 }
 // Um tranco menor não corta um maior que ainda está no alto.
 const tranco=(k,ms,atraso)=>atraso?setTimeout(tranco,atraso,k,ms):agora()<k&&camera([[0,0,FORA],[k,.26,VOLTA],[-k*.2,.68,VOLTA],[0,1]],ms);

 // Cada fita que trava empurra a cena, a última com mais força. Com duas peças iguais já travadas, a cena avança devagar até a terceira parar:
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
   tranco(PARADA[k],k===2?380:280);
  };
  return para(casas,quando,{...o,onImpact:()=>{o.onImpact?.();bate();},onDone:()=>{bate();o.onDone?.();}});
 };
 function limpa(){suspense=false;stage.classList.remove('tr-suspense','tr-poder');delete stage.dataset.trCascata;}

 return {
  // Toque no SPIN: a cena recua um instante, como quem toma impulso, e salta para a frente. O recuo é o que faz o salto aparecer agora que a slot parada já é grande.
  abre(){camera([[0,0,'cubic-bezier(.3,0,.4,1)'],[-.035,.17,'cubic-bezier(.2,.75,.3,1)'],[.036,.5,VOLTA],[-.006,.8,VOLTA],[0,1]],760);},
  // Trinca: a cena inteira avança e fica. Cada cascata seguinte avança mais um pouco que a anterior.
  trinca(n){stage.dataset.trCascata=Math.min(3,n);tranco(.028+.003*Math.min(2,n-1),420);},
  // SUPER, MEGA e MAX: um, dois e três trancos, no compasso dos clarões da oficial.
  estouro(vezes){(ESTOURO[vezes]||ESTOURO[3]).forEach((k,i)=>tranco(k,520,[0,250,550][i]));},
  // O número da roleta bateu no visor: o tranco é do tamanho do multiplicador que foi pago.
  // Com o embalo alto ele cresce até 60%, sem passar do maior tranco que já existe, e bate duas vezes.
  total(x){const v=fc._vigor||0,k=Math.min(.042,(TOTAL[x]||.022)*(1+.6*v));tranco(k,440);if(v>.45)tranco(k*.6,420,330);},
  // Esmeralda e escudo: avança enquanto as duas peças brilham, segura no raio do King e bate quando elas pousam.
  poder(liga){stage.classList.toggle('tr-poder',liga);},
  pousa(){tranco(.03,400);},
  // A roda parou no número: a cena dá um passinho. Igual em todo giro, para não festejar giro perdido.
  parou(){tranco(.02,300);}
 };
}
