// TESTE · slot dentro da roleta. Só arruma as peças da V-109 no formato novo; não decide giro, prêmio nem saldo.
// Medidas em unidades do palco (453 de largura), a partir do centro da roda.
import {gem,shield} from './royal-art.mjs';

const PLACA=159,ROLOS=111;
// Placa dourada, moldura dos rolos e o nome gravado: uma imagem só, parada, por cima do disco que gira.
const placa=`<svg class="tr-placa" viewBox="-170 -170 340 340" aria-hidden="true"><defs>
 <linearGradient id="trAro" x2=".7" y2="1"><stop stop-color="#fff3b0"/><stop offset=".25" stop-color="#f6b73a"/><stop offset=".5" stop-color="#b9700f"/><stop offset=".75" stop-color="#ffdf7a"/><stop offset="1" stop-color="#a9610b"/></linearGradient>
 <radialGradient id="trOuro" cx=".42" cy=".3" r=".85"><stop stop-color="#ffe695"/><stop offset=".5" stop-color="#eeb748"/><stop offset="1" stop-color="#c98a22"/></radialGradient>
 <linearGradient id="trLetra" x2="0" y2="1"><stop stop-color="#fff2b8"/><stop offset=".55" stop-color="#f3bf4e"/><stop offset="1" stop-color="#d1912a"/></linearGradient>
 <path id="trArco" d="M-92 -110Q0 -153 92 -110"/></defs>
 <circle r="168" fill="#6d350a"/><circle r="166.5" fill="url(#trAro)"/><circle r="${PLACA+1}" fill="#7a3f0c"/><circle r="${PLACA}" fill="url(#trOuro)"/>
 <circle r="${PLACA-4}" fill="none" stroke="#fff1b4" stroke-opacity=".55" stroke-width="1.2"/>
 <g font-family="'Rammetto One','Baloo 2',sans-serif" font-size="24" text-anchor="middle" letter-spacing=".6">
  <text fill="#fff6cf" stroke="#fff6cf" stroke-width="1.2" opacity=".8" transform="translate(0 1.7)"><textPath href="#trArco" startOffset="50%">KING RICO</textPath></text>
  <text fill="url(#trLetra)" stroke="#7a430d" stroke-width="3.6" stroke-linejoin="round" paint-order="stroke"><textPath href="#trArco" startOffset="50%">KING RICO</textPath></text>
 </g></svg>`;
const ponteiro=`<svg class="tr-ponteiro" viewBox="0 0 46 40" aria-hidden="true"><defs><linearGradient id="trP" x2="0" y2="1"><stop stop-color="#fff6bd"/><stop offset=".45" stop-color="#ffc13a"/><stop offset="1" stop-color="#a65c0a"/></linearGradient></defs>
 <path d="M4 2H42Q46 2 44 6L25.5 37Q23 40.500 20.500 37L2 6Q0 2 4 2Z" fill="url(#trP)" stroke="#6d350a" stroke-width="1.500"/><path d="M9.500 7.500H36.500L23 30.500Z" fill="#a30d1b"/><path d="M9.500 7.500H36.500L23 15Z" fill="#ff5a5a"/><path d="M9.500 7.500L23 15V30.500Z" fill="#d81c2e"/></svg>`;

export function installRoda(stage){
 const wheel=stage.querySelector('.kr-wheel'),machine=wheel.querySelector('.park-wheel-machine');
 machine.querySelector('.park-wheel').insertAdjacentHTML('afterend',placa);
 machine.querySelector('.park-wheel-pointer').innerHTML=ponteiro;
 // Contadores: cinco peças em arco de cada lado. O texto "n/5" do jogo continua sendo a fonte; aqui só se desenha.
 function arco(counter,src,lado){
  const alvo=counter.querySelector('img'),texto=counter.querySelector('b'),pecas=[];
  counter.classList.add('tr-contador');
  for(let i=0;i<5;i++){
   // Enche de baixo para cima.
   const y=(2-i)*28.5,x=lado*Math.sqrt(141**2-y*y),n=document.createElement('i');
   n.style.cssText=`left:${x-lado*132}px;top:${y}px;background-image:url("${src}")`;counter.append(n);pecas.push([n,x-lado*132,y]);
  }
  let antes=-1;
  const pinta=()=>{
   const n=Math.max(0,Math.min(5,parseInt(texto.textContent)||0));if(n===antes)return;
   pecas.forEach(([p],i)=>{p.classList.toggle('tr-cheia',i<n);if(antes>=0&&i>=antes&&i<n)p.animate([{scale:.4},{scale:1.45,offset:.5},{scale:1}],{duration:420,easing:'ease-out'});});
   antes=n;
   // A peça que voa pousa na próxima vaga, não no meio do arco.
   const [,x,y]=pecas[Math.min(4,n)];alvo.style.left=x+'px';alvo.style.top=y+'px';
  };
  new MutationObserver(pinta).observe(texto,{childList:true,characterData:true,subtree:true});pinta();
 }
 const falta=new Set(['shield','wheel']);
 const procura=()=>{for(const nome of falta){const c=stage.querySelector('.park-key-count-'+nome);if(c){falta.delete(nome);arco(c,nome==='shield'?shield:gem,nome==='shield'?-1:1);}}return !falta.size;};
 if(!procura()){const o=new MutationObserver(()=>{if(procura())o.disconnect();});o.observe(stage,{childList:true});}
}
