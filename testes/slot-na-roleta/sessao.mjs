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

// Suspense (dono, 29/12: "cerca de 35% dos giros sem prêmio"). Quem liga é o que o jogador já está vendo nas duas primeiras fitas; a terceira nunca é consultada, senão o suspense entregaria o prêmio.
// Dois pares ligam sempre. Um par só liga depois de dois giros sem suspense, e sempre que o jogador acabou de voltar. Medido em 9 mil giros do jogo: 35,5% dos giros sem prêmio (eram 23%) e nunca mais de seis seguidos sem ele.
export const ESPERA=2;
const LINHAS=[[0,1,2],[3,4,5],[6,7,8],[0,4,8],[6,4,2]],JOIA=11;
export const ESTILOS=['estrelas','traco','pulsa','lupa'];
// Qual dos quatro jeitos: os dez últimos giros dão o clima. Fase seca pede o que concentra na peça; fase boa, o que brilha. Nenhum jeito repete em seguida nem some por mais de seis suspenses.
const CLIMA={seco:{lupa:3,pulsa:3,traco:1,estrelas:1},bom:{estrelas:3,traco:3,pulsa:1,lupa:1},neutro:{}},LEMBRA=10,SUMIU=5;
// O mesmo para quando volta só parte: três jeitos de o King responder, sempre com o visor azul.
// Giro sem prêmio, os três primeiros da sequência: o King tem mais de um jeito de reagir e nunca repete o último (V-67). Da quarta em diante vale humor().
export const SUSPIROS={sad:['sad','ombro','nega'],espera:['espera','anima','ombro']};
// Quem acabou de voltar e não ganhou: o King anima, pisca ou torce, um depois do outro. Nenhum suspiro (dono, 29/12: "o King deve ficar mais caloroso nesse período").
export const ACOLHE=['anima','pisca','torce'];
export const PARCIAIS={pisca:['assente','olha'],assente:['olha','pisca'],olha:['pisca','assente']};
export const pares=grade=>LINHAS.flatMap((casas,i)=>grade[casas[0]]===grade[casas[1]]&&grade[casas[0]]!==JOIA?[{casas,peca:grade[casas[0]],diagonal:i>2,vilao:grade[casas[0]]>=12&&grade[casas[0]]<=14}]:[]);

// Embalo: de 0 a 1. Sobe com prêmio e com giros seguidos; cai devagar no giro sem prêmio e com o tempo parado (metade a cada 20 minutos).
const SOBE={nada:0,minima:0,parte:.03,normal:.09,maior:.22,maxima:.45},SECO=.89,SEGUIDO=.008,PERTO=12e3,MEIA=20*60e3;
// Medido em 4.800 giros do jogo: começo frio só nos cinco primeiros giros, depois 37% morno, 48% quente e 16% no topo, com uma troca a cada nove giros.
export const DEGRAUS=[.3,.5,.7],FOLGA=.1;
// Volta: abrir o jogo, ficar um minuto fora dele ou três minutos sem girar.
export const FORA=60e3,PARADO=180e3;
// Chegada, os quatro primeiros giros depois de voltar (dono, 29/12): um par já liga o suspense, e ele dura perto do máximo; o King sorri, responde a tudo com calor e festeja um degrau acima; o céu tem fogos e o embalo sobe mais rápido e quase não cai.
export const CHEGADA=4,EMPURRA=1.7,SECO_CHEGADA=.97;
// Vigor: quanto do embalo passa para a festa, de 0 (a festa de sempre, nunca menor) a 1.
export const vigor=calor=>Math.max(0,Math.min(1,(calor-.2)/.6));
// Com o embalo alto o King festeja um degrau acima: comemora no prêmio de 1 aposta e dança no de 3.
export const QUENTE=.6;
// Força do movimento do King: até 1,85 com o embalo no topo (eram 1,46).
export const FORCA_MAX=1.85;

export function criaSessao({agora=()=>Date.now(),sorte=Math.random,salvo={},guarda=()=>{}}={}){
 let calor=salvo.calor>0?Math.min(1,salvo.calor):0,em=salvo.em||agora(),degrau=0,calmos=0,chegada=CHEGADA,acolhidas=0,seca=0,seguidas=0,fim=0,energia=1,ultimo='',parcial='',suspiro='',idade={},giros=[],ritmo=RITMOS[salvo.ritmo]?salvo.ritmo:'rapido';
 const grava=()=>guarda({calor:+calor.toFixed(4),em,ritmo});
 // O relógio do aparelho pode andar para trás: nunca esquenta por isso.
 function esfria(){const t=agora();calor*=.5**(Math.max(0,t-em)/MEIA);em=t;}
 // Clima dos últimos giros: poucos prêmios em dez é fase seca, metade ou mais é fase boa.
 function clima(){const bons=giros.filter(n=>n==='normal'||n==='maior'||n==='maxima').length;return giros.length<5?'neutro':bons<=2?'seco':bons>=5?'bom':'neutro';}
 function sorteia(){
  const peso=CLIMA[clima()],livres=ESTILOS.filter(e=>e!==ultimo),sumido=livres.filter(e=>(idade[e]??0)>=SUMIU).sort((a,b)=>idade[b]-idade[a])[0];
  let r=sorte()*livres.reduce((n,e)=>n+(peso[e]??2),0),vai=sumido;
  if(!vai)vai=livres.find(e=>(r-=peso[e]??2)<0)||livres.at(-1);
  for(const e of ESTILOS)idade[e]=e===vai?0:(idade[e]??0)+1;
  return ultimo=vai;
 }
 // Voltou só parte: o King nunca responde igual duas vezes seguidas. Depois de prêmio ele aprova com a cabeça; se partes se repetem, ele olha para a slot esperando mais.
 function responde(){
  const partes=giros.filter(n=>n==='parte').length,antes=giros.at(-1),quer=partes>=2?'olha':antes==='normal'||antes==='maior'||antes==='maxima'?'assente':'pisca';
  return parcial=quer!==parcial?quer:PARCIAIS[quer][Math.floor(sorte()*2)];
 }
 function suspira(base){const livres=SUSPIROS[base].filter(h=>h!==suspiro);return suspiro=livres[Math.floor(sorte()*livres.length)];}
 return {
  // Chamado uma vez no começo de cada giro, com a grade que vai parar.
  gira(grade){
   const t=agora();
   if(fim){
    const espera=t-fim;
    if(espera>PARADO)chegada=CHEGADA;
    // Quem gira rápido vê o King um pouco mais ligeiro; quem gira com calma, um pouco mais calmo. Anda um quarto do caminho por giro, para não dar salto.
    const alvo=espera<1500?1.12:espera<4000?1.04:espera<9000?1:.93;energia+=(alvo-energia)*.25;
   }
   const p=pares(grade),chega=chegada>0,liga=p.length>1||p.length===1&&(chega||calmos>=ESPERA);calmos=liga?0:calmos+1;
   return liga?{estilo:sorteia(),extra:chega?420+Math.round(sorte()*80):300+Math.round(sorte()*200),pares:p,vilao:p.some(x=>x.vilao)}:null;
  },
  // Chamado uma vez no fim. especial: ganhou escudo, joia ou carimbo.
  acaba({ganho=0,custo=1,especial=false}){
   const t=agora(),n=nivel(ganho,custo),perto=fim&&t-fim<PERTO;esfria();
   const chega=chegada>0,v=vigor(calor);if(chega)chegada--;
   if(SOBE[n]||especial)calor+=(1-calor)*Math.min(.6,Math.max(SOBE[n],especial?.05:0)*(chega?EMPURRA:1));else calor*=chega?SECO_CHEGADA:SECO;
   if(perto||chega)calor+=(1-calor)*SEGUIDO*(chega?3:1);
   fim=t;const venceu=n==='normal'||n==='maior'||n==='maxima';
   if(venceu){seguidas++;seca=0;}else{seguidas=0;if(especial||n!=='nada')seca=0;else seca++;}
   let reacao=n==='parte'&&!especial?responde():humor(n,especial,seca,seguidas,{chega,v});
   if(n==='nada'&&!especial)reacao=chega?ACOLHE[acolhidas++%3]:SUSPIROS[reacao]?suspira(reacao):reacao;
   giros.push(n);if(giros.length>LEMBRA)giros.shift();grava();
   return {nivel:n,seca,seguidas,humor:reacao,forca:+Math.min(FORCA_MAX,(1+.55*v)*(chega?1.12:1)*energia*(venceu?1+.1*Math.min(3,seguidas-1):1+.07*Math.min(5,Math.max(0,seca-2)))).toFixed(3)};
  },
  // Degrau do embalo, de 0 a 3. Para descer precisa de uma folga: na divisa ele não fica piscando.
  degrau(){esfria();while(degrau<3&&calor>=DEGRAUS[degrau])degrau++;while(degrau&&calor<DEGRAUS[degrau-1]-FOLGA)degrau--;return degrau;},
  // Voltou depois de um tempo fora.
  volta(ausente){if(ausente<FORA)return false;chegada=CHEGADA;seca=0;return true;},
  chegando:()=>chegada>0,
  vigor(){esfria();return vigor(calor);},
  ritmo:()=>RITMOS[ritmo],nomeRitmo:()=>ritmo,
  troca(nome){if(RITMOS[nome]){ritmo=nome;esfria();grava();}},
  // Quanto falta para o próximo toque valer.
  falta:()=>fim?Math.max(0,RITMOS[ritmo].minimo-(agora()-fim)):0,
  // Só para a aba Escolhas.
  poe(valor){calor=valor;em=agora();degrau=0;chegada=0;grava();},calor:()=>{esfria();return calor;}
 };
}

// Humor do King pela sequência: perder uma vez é um suspiro; na segunda ele já se inclina para a slot e, da quarta em diante, torce cada vez mais forte, um giro sim e outro não.
// Para quem acabou de chegar, ou com o embalo alto, ele responde um degrau acima.
export function humor(n,especial,seca,seguidas,{chega=false,v=0}={}){
 if(n==='maxima')return 'dance';
 if(n==='maior')return chega||v>=QUENTE?'dance':'cheer';
 if(n==='normal'&&(seguidas>=3||chega||v>=QUENTE))return 'cheer';
 if(n==='normal'||especial)return 'happy';
 if(n==='parte')return 'pisca';
 if(n==='minima')return 'espera';
 return seca<2?'sad':seca<4?'espera':seca%2?'olha':'torce';
}
