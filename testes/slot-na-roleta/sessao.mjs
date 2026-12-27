// TESTE · contexto da sessão (dono, 27/12): tamanho da festa, suspense, humor do King, embalo e ritmo.
// Só apresentação. Tudo aqui lê um resultado que a carteira já confirmou; nada decide, adia nem muda giro, prêmio ou saldo.
// As contas são puras, para o teste conferir sem tela (sessao.test.mjs). Quem desenha é festa.mjs.

// Festa pelo que voltou em relação ao que foi pago no giro. No Garantido o giro custa 5 apostas, e é ali que "devolveu parte" acontece: no giro comum todo prêmio cobre a aposta.
export const FESTA=[['nada',0],['minima',Number.MIN_VALUE],['parte',.5],['normal',1],['maior',3],['maxima',10]];
export const nivel=(ganho,custo)=>{const r=ganho>0&&custo>0?ganho/custo:0;return FESTA.findLast(([,de])=>r>=de)[0];};

// Ritmo: rápido é o de sempre. Mexe só na velocidade das fitas, na pausa entre as cenas e no intervalo entre giros.
// giro, v e A são os números do freio das fitas; primeira e passo, quando cada uma trava; vao, a espera do automático; minimo, a do toque; cena, a pausa das trincas.
export const RITMOS={
 calmo:{nome:'CALMO',turbo:false,giro:1.3,v:.85,A:185,primeira:2350,passo:400,vao:1500,minimo:900,cena:1.25},
 normal:{nome:'NORMAL',turbo:false,giro:1,v:1,A:155,primeira:1810,passo:305,vao:1000,minimo:350,cena:1},
 rapido:{nome:'RÁPIDO',turbo:true,giro:.6,v:1.35,A:115,primeira:1190,passo:305,vao:600,minimo:0,cena:.58}
};

// Suspense: só com dois pares à vista nas duas primeiras fitas. Quem liga é o que o jogador já está vendo; a terceira fita nunca é consultada, senão o suspense entregaria o prêmio.
// Nos dois primeiros giros de quem acabou de voltar, um par basta.
const LINHAS=[[0,1,2],[3,4,5],[6,7,8],[0,4,8],[6,4,2]],JOIA=11;
export const ESTILOS=['estrelas','traco','pulsa','lupa'];
export const pares=grade=>LINHAS.flatMap((casas,i)=>grade[casas[0]]===grade[casas[1]]&&grade[casas[0]]!==JOIA?[{casas,peca:grade[casas[0]],diagonal:i>2,vilao:grade[casas[0]]>=12&&grade[casas[0]]<=14}]:[]);

// Embalo: de 0 a 1. Sobe com prêmio e com giros seguidos; cai devagar no giro sem prêmio e com o tempo parado (metade a cada 20 minutos).
const SOBE={nada:0,minima:0,parte:.03,normal:.09,maior:.22,maxima:.45},SECO=.89,SEGUIDO=.008,PERTO=12e3,MEIA=20*60e3;
// Medido em 4.800 giros do jogo: começo frio só nos cinco primeiros giros, depois 37% morno, 48% quente e 16% no topo, com uma troca a cada nove giros.
export const DEGRAUS=[.3,.5,.7],FOLGA=.1;
// Volta: abrir o jogo, ficar um minuto fora dele ou três minutos sem girar.
export const FORA=60e3,PARADO=180e3,VOLTA=2;

export function criaSessao({agora=()=>Date.now(),sorte=Math.random,salvo={},guarda=()=>{}}={}){
 let calor=salvo.calor>0?Math.min(1,salvo.calor):0,em=salvo.em||agora(),degrau=0,volta=VOLTA,seca=0,seguidas=0,fim=0,energia=1,saco=[],ultimo='',ritmo=RITMOS[salvo.ritmo]?salvo.ritmo:'rapido';
 const grava=()=>guarda({calor:+calor.toFixed(4),em,ritmo});
 // O relógio do aparelho pode andar para trás: nunca esquenta por isso.
 function esfria(){const t=agora();calor*=.5**(Math.max(0,t-em)/MEIA);em=t;}
 function sorteia(){
  // Os quatro jeitos passam antes de algum repetir, e o primeiro da rodada nova nunca é o último da anterior.
  if(!saco.length){saco=ESTILOS.slice();for(let i=saco.length-1;i;i--){const j=Math.floor(sorte()*(i+1));[saco[i],saco[j]]=[saco[j],saco[i]];}if(saco[0]===ultimo)saco.push(saco.shift());}
  return ultimo=saco.shift();
 }
 return {
  // Chamado uma vez no começo de cada giro, com a grade que vai parar.
  gira(grade){
   const t=agora();
   if(fim){
    const espera=t-fim;
    if(espera>PARADO)volta=VOLTA;
    // Quem gira rápido vê o King um pouco mais ligeiro; quem gira com calma, um pouco mais calmo. Anda um quarto do caminho por giro, para não dar salto.
    const alvo=espera<1500?1.12:espera<4000?1.04:espera<9000?1:.93;energia+=(alvo-energia)*.25;
   }
   const p=pares(grade),chega=volta?1:2;if(volta)volta--;
   return p.length<chega?null:{estilo:sorteia(),extra:300+Math.round(sorte()*200),pares:p,vilao:p.some(x=>x.vilao)};
  },
  // Chamado uma vez no fim. especial: ganhou escudo, joia ou carimbo.
  acaba({ganho=0,custo=1,especial=false}){
   const t=agora(),n=nivel(ganho,custo),perto=fim&&t-fim<PERTO;esfria();
   if(SOBE[n]||especial)calor+=(1-calor)*Math.max(SOBE[n],especial?.05:0);else calor*=SECO;
   if(perto)calor+=(1-calor)*SEGUIDO;
   fim=t;const venceu=n==='normal'||n==='maior'||n==='maxima';
   if(venceu){seguidas++;seca=0;}else{seguidas=0;if(especial||n!=='nada')seca=0;else seca++;}
   grava();
   return {nivel:n,seca,seguidas,humor:humor(n,especial,seca,seguidas),forca:+(energia*(venceu?1+.1*Math.min(3,seguidas-1):1+.07*Math.min(5,Math.max(0,seca-2)))).toFixed(3)};
  },
  // Degrau do embalo, de 0 a 3. Para descer precisa de uma folga: na divisa ele não fica piscando.
  degrau(){esfria();while(degrau<3&&calor>=DEGRAUS[degrau])degrau++;while(degrau&&calor<DEGRAUS[degrau-1]-FOLGA)degrau--;return degrau;},
  // Voltou depois de um tempo fora.
  volta(ausente){if(ausente<FORA)return false;volta=VOLTA;seca=0;return true;},
  voltando:()=>volta>0,
  ritmo:()=>RITMOS[ritmo],nomeRitmo:()=>ritmo,
  troca(nome){if(RITMOS[nome]){ritmo=nome;esfria();grava();}},
  // Quanto falta para o próximo toque valer.
  falta:()=>fim?Math.max(0,RITMOS[ritmo].minimo-(agora()-fim)):0,
  // Só para a aba Escolhas.
  poe(valor){calor=valor;em=agora();degrau=0;grava();},calor:()=>{esfria();return calor;}
 };
}

// Humor do King pela sequência: perder uma vez é um suspiro; na segunda ele já se inclina para a slot e, da quarta em diante, torce cada vez mais forte.
export function humor(n,especial,seca,seguidas){
 if(n==='maxima')return 'dance';
 if(n==='maior'||n==='normal'&&seguidas>=3)return 'cheer';
 if(n==='normal'||especial)return 'happy';
 if(n==='parte')return 'pisca';
 if(n==='minima')return 'espera';
 return seca<2?'sad':seca<4?'espera':'torce';
}
