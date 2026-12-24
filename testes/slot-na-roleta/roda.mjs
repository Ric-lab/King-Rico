// TESTE · slot dentro da roleta. Só arruma as peças da V-109 no formato novo; não decide giro, prêmio nem saldo.
// Medidas em unidades do palco (453 de largura), a partir do centro da roda.
import {gem,shield} from './royal-art.mjs';

const PLACA=163,ARCO=242;
// Placa dourada parada, por cima do disco que gira. Fica lisa: nome, visor e contadores moram fora dela.
const placa=`<svg class="tr-placa" viewBox="-172 -172 344 344" aria-hidden="true"><defs>
 <linearGradient id="trAro" x2=".7" y2="1"><stop stop-color="#fff3b0"/><stop offset=".25" stop-color="#f6b73a"/><stop offset=".5" stop-color="#b9700f"/><stop offset=".75" stop-color="#ffdf7a"/><stop offset="1" stop-color="#a9610b"/></linearGradient>
 <radialGradient id="trOuro" cx=".42" cy=".3" r=".85"><stop stop-color="#ffe695"/><stop offset=".5" stop-color="#eeb748"/><stop offset="1" stop-color="#c98a22"/></radialGradient>
</defs>
 <circle r="172" fill="#6d350a"/><circle r="170.5" fill="url(#trAro)"/><circle r="${PLACA+1}" fill="#7a3f0c"/><circle r="${PLACA}" fill="url(#trOuro)"/>
 <circle r="${PLACA-4}" fill="none" stroke="#fff1b4" stroke-opacity=".55" stroke-width="1.2"/></svg>`;
// Trilhos dos contadores: seguem a borda da roda por fora, nos dois cantos de baixo.
const ponto=(lado,g)=>[lado*ARCO*Math.cos(g*Math.PI/180),ARCO*Math.sin(g*Math.PI/180)],GRAUS=[63.5,56,48.5,41,33.5];
const risco=lado=>{const [a,b]=ponto(lado,65.5),[c,d]=ponto(lado,31.5);return `M${a} ${b}A${ARCO} ${ARCO} 0 0 ${lado>0?0:1} ${c} ${d}`;};
const trilhos=`<svg class="tr-trilhos" viewBox="-226.5 90 453 160" aria-hidden="true"><g fill="none" stroke-linecap="round">${[-1,1].map(l=>`<path d="${risco(l)}" stroke="#6d350a" stroke-width="37"/><path d="${risco(l)}" stroke="#ffcf5c" stroke-width="34"/><path d="${risco(l)}" stroke="#2c1c5e" stroke-width="28"/>`).join('')}</g></svg>`;
const ponteiro=`<svg class="tr-ponteiro" viewBox="0 0 46 40" aria-hidden="true"><defs><linearGradient id="trP" x2="0" y2="1"><stop stop-color="#fff6bd"/><stop offset=".45" stop-color="#ffc13a"/><stop offset="1" stop-color="#a65c0a"/></linearGradient></defs>
 <path d="M4 2H42Q46 2 44 6L25.5 37Q23 40.500 20.500 37L2 6Q0 2 4 2Z" fill="url(#trP)" stroke="#6d350a" stroke-width="1.500"/><path d="M9.500 7.500H36.500L23 30.500Z" fill="#a30d1b"/><path d="M9.500 7.500H36.500L23 15Z" fill="#ff5a5a"/><path d="M9.500 7.500L23 15V30.500Z" fill="#d81c2e"/></svg>`;

// Botão de tela cheia: some quando ela está ligada ou quando o aparelho não oferece.
function telaCheia(stage){
 const b=document.createElement('button');b.type='button';b.className='tr-tela-cheia';b.setAttribute('aria-label','Tela cheia');b.hidden=true;
 b.innerHTML='<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M9 4H4V9M15 4H20V9M9 20H4V15M15 20H20V15"/></svg>';
 b.onclick=()=>window.KingRicoApp?.toggleFullscreen();stage.append(b);
 window.KingRicoApp?.watch(s=>{b.hidden=s.fullscreen||s.displayFullscreen||!s.canFullscreen;});
}

// A slot abre no toque do SPIN e só fecha quando a rodada acabou de verdade: prêmio contado, moedas no saldo, troca feita.
const FECHA=700,ABERTA=.82;
function abreNoGiro(fc,stage){
 const maquina=stage.querySelector('.kr-cabinet-impact');let livre=0;
 const abre=()=>{livre=0;stage.classList.add('tr-aberta');};
 const ocupado=()=>{const s=fc.state;return s.spinning||s.queued||s.auto||s.feature||s.balPending>0||fc._spinQueued||fc._cloudRequest||fc._parkTicketsPlaying||fc._cedarDefending||fc.isCeleb()||stage.querySelector('.kr-offer');};
 const vigia=setInterval(()=>{
  if(ocupado())abre();
  else if(!livre)livre=performance.now();
  else if(performance.now()-livre>FECHA)stage.classList.remove('tr-aberta');
 },80);
 addEventListener('pagehide',()=>clearInterval(vigia),{once:true});
 const gira=fc.spin;fc.spin=(...a)=>{const r=gira(...a);if(ocupado())abre();return r;};
 // Cometas e brilho da moldura miram o tamanho aberto, mesmo que ela ainda esteja crescendo.
 const caixa=fc.reelFrameBox.bind(fc);
 fc.reelFrameBox=()=>{const b=caixa(),k=ABERTA/(parseFloat(getComputedStyle(maquina).scale)||ABERTA),x=b.x+b.width/2,y=b.y+b.height/2,w=Math.round(b.width*k),h=Math.round(b.height*k);return {x:x-w/2,y:y-h/2,width:w,height:h};};
}

export function installRoda(stage,fc){
 const wheel=stage.querySelector('.kr-wheel'),machine=wheel.querySelector('.park-wheel-machine');
 machine.querySelector('.park-wheel').insertAdjacentHTML('afterend',placa);
 machine.querySelector('.park-wheel-pointer').innerHTML=ponteiro;
 wheel.insertAdjacentHTML('beforebegin',trilhos+'<img class="tr-nome" src="/assets/brand/king-rico-nome-v1.webp" alt="King Rico">');
 telaCheia(stage);abreNoGiro(fc,stage);
 // Contadores: cinco peças em arco de cada lado. O texto "n/5" do jogo continua sendo a fonte; aqui só se desenha.
 function arco(counter,src,lado){
  const alvo=counter.querySelector('img'),texto=counter.querySelector('b'),pecas=[];
  counter.classList.add('tr-contador');
  for(let i=0;i<5;i++){
   // Enche de baixo para cima. A caixa do contador começa em (±226.5, 100) a partir do centro da roda.
   const [px,py]=ponto(lado,GRAUS[i]),x=px+(lado<0?226.5:-86.5),y=py-100,n=document.createElement('i');
   n.style.cssText=`left:${x}px;top:${y}px;background-image:url("${src}")`;counter.append(n);pecas.push([n,x,y]);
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
