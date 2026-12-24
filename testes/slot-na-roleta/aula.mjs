// TESTE · os dois primeiros giros são montados para ensinar: a esmeralda troca, o escudo defende.
import {gem,shield} from './royal-art.mjs';

const AULAS=[
 {grid:[8,2,0,10,8,6,2,8,10],refill:[6,8,10]},
 {villain:'tony'}];
const FRASES=[null,[gem,'A esmeralda troca duas peças e faz a trinca!'],[shield,'O escudo barra o Tony e salva suas moedas!']];
// Tempo a mais, em ms, para ler antes de a joia ou o escudo agir.
export const LER=2300;

// Carteira: monta o giro da vez. Giro escolhido no 🎯 e giro grátis passam na frente, e a aula espera.
export function proximaAula(park,p,data){
 const n=park.aula||0;
 if(data.force||n>=AULAS.length||park.cloverFreeSpinId||data.freeSpinId)return null;
 park.aula=n+1;
 // Quem já gastou tudo recebe uma peça para a aula acontecer.
 return {...AULAS[n],...(n===0&&!(p.peaches>0)?{shots:1}:{}),...(n===1&&!(park.cedros>0)?{shields:1}:{})};
}

// Tela: a frase ocupa o lugar do letreiro, fora da slot e dos números.
export function installAula(stage){
 let atual=null;
 window.KingRicoAula={ler:LER,
  mostra(n){
   this.some();if(!FRASES[n])return;
   const [src,texto]=FRASES[n],b=document.createElement('div'),i=document.createElement('img'),t=document.createElement('span');
   b.className='tr-aula';b.setAttribute('role','status');i.src=src;i.alt='';b.append(i,t);stage.append(b);t.textContent=texto;atual=b;
   stage.classList.add('tr-ensina');
   b.animate([{scale:.7,opacity:0},{scale:1.05,opacity:1,offset:.6},{scale:1}],{duration:320,easing:'ease-out'});
  },
  some(depois=0){
   const b=atual;if(!b)return;
   setTimeout(()=>{if(atual===b){atual=null;stage.classList.remove('tr-ensina');}b.animate([{opacity:1},{opacity:0}],{duration:220,fill:'both'}).finished.catch(()=>{}).then(()=>b.remove());},depois);
  }};
}
