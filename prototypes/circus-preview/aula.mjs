// Aulas do começo: os dois primeiros giros de cada jogador são montados para ensinar as peças novas, uma vez só.
// 1ª, a joia troca duas peças e faz a trinca. 2ª, o Tony aparece e o escudo barra. As frases são do dono.
// A carteira da prévia (model.mjs) escolhe o giro e marca outcome.aula; sem essa marca a tela não mostra nada.
import {gem,shield} from './royal-art.mjs';

const AULAS=[
 {grid:[8,2,0,10,8,6,2,8,10],refill:[6,8,10]},
 {villain:'tony'}];
// Começo cheio: quem abre o jogo pela primeira vez já tem com o que se defender e trocar.
export const COMECO={shields:5,shots:5};

// Giro da vez, no formato do giro montado. Cena do 🎯, giro grátis e Garantido passam na frente, e a aula espera.
export function proximaAula(park,p,data){
 const n=park.aula||0;
 if(data.force||data.sure||data.freeSpinId||park.cloverFreeSpinId||n>=AULAS.length)return null;
 park.aula=n+1;
 // Quem já gastou tudo recebe uma peça, para a aula acontecer.
 return {...AULAS[n],...(n===0&&!(p.peaches>0)?{shots:1}:{}),...(n===1&&!(park.cedros>0)?{shields:1}:{})};
}

// `ler`: tempo a mais, em ms, antes de a joia ou o escudo agir. A frase cobre a barra do visor, que nessa hora marca zero.
export function installAula(stage){
 const frases=[null,[gem,'A esmeralda troca duas peças e faz a trinca!'],[shield,'O escudo barra o Tony e salva suas moedas!']];
 let atual=null;
 return {ler:2300,
  mostra(n){
   this.some();if(!frases[n])return;
   const [src,texto]=frases[n],b=document.createElement('div'),i=document.createElement('img'),t=document.createElement('span');
   b.className='kr-aula';b.setAttribute('role','status');i.src=src;i.alt='';b.append(i,t);stage.append(b);t.textContent=texto;atual=b;
   b.animate([{scale:.7,opacity:0},{scale:1.05,opacity:1,offset:.6},{scale:1}],{duration:320,easing:'ease-out'});
  },
  some(){
   const b=atual;if(!b)return;atual=null;
   b.animate([{opacity:1},{opacity:0}],{duration:220,fill:'both'}).finished.catch(()=>{}).then(()=>b.remove());
  }};
}
