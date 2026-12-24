// TESTE · slot dentro da roleta. Só arruma as peças da V-109 no formato novo; não decide giro, prêmio nem saldo.
// Medidas em unidades do palco (453 de largura), a partir do centro da roda.
import {gem,shield} from './royal-art.mjs';

const R=166,ARCO=242,GOMO=R/3;
// O miolo parado é o papel da slot: um círculo dividido em três fitas de largura igual.
const fita=i=>`<rect x="${-R+2*GOMO*i}" y="${-R}" width="${2*GOMO}" height="${2*R}" fill="url(#trFita)"/>`;
const divisa=x=>`<path d="M${x} ${-R}V${R}" stroke="#8a4a0e" stroke-width="6"/><path d="M${x} ${-R}V${R}" stroke="#ffd257" stroke-width="4"/><path d="M${x-.6} ${-R}V${R}" stroke="#fffbd3" stroke-width="1.3"/>`;
const placa=`<svg class="tr-placa" viewBox="-172 -172 344 344" aria-hidden="true"><defs>
 <linearGradient id="trFita"><stop stop-color="#ecd9ae"/><stop offset=".16" stop-color="#fff6e2"/><stop offset=".5" stop-color="#fffdf6"/><stop offset=".84" stop-color="#fff6e2"/><stop offset="1" stop-color="#ecd9ae"/></linearGradient>
 <clipPath id="trMiolo"><circle r="${R+1}"/></clipPath></defs>
 <circle r="172" fill="#6d350a"/><g clip-path="url(#trMiolo)">${[0,1,2].map(fita).join('')}${divisa(-GOMO)}${divisa(GOMO)}</g></svg>`;
// Aro e sombra da borda ficam por cima das fitas: a peça que passa some atrás do aro.
const aro=`<svg class="tr-aro" viewBox="${-R} ${-R} ${2*R} ${2*R}" preserveAspectRatio="none" aria-hidden="true"><defs>
 <linearGradient id="trAro" x2=".7" y2="1"><stop stop-color="#fff3b0"/><stop offset=".25" stop-color="#f6b73a"/><stop offset=".5" stop-color="#b9700f"/><stop offset=".75" stop-color="#ffdf7a"/><stop offset="1" stop-color="#a9610b"/></linearGradient>
 <radialGradient id="trSombra" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="${R}"><stop offset=".86" stop-color="#7a3f0c" stop-opacity="0"/><stop offset="1" stop-color="#7a3f0c" stop-opacity=".5"/></radialGradient></defs>
 <circle r="${R}" fill="url(#trSombra)"/><circle r="${R+2.5}" fill="none" stroke="#6d350a" stroke-width="8"/><circle r="${R+2.5}" fill="none" stroke="url(#trAro)" stroke-width="5.5"/></svg>`;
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
const FECHA=700,ABERTA=1.06;
function abreNoGiro(fc,stage){
 let livre=0;
 const abre=()=>{livre=0;stage.classList.add('tr-aberta');};
 const ocupado=()=>{const s=fc.state;return s.spinning||s.queued||s.auto||s.feature||s.balPending>0||fc._spinQueued||fc._cloudRequest||fc._parkTicketsPlaying||fc._cedarDefending||fc.isCeleb()||stage.querySelector('.kr-offer');};
 const vigia=setInterval(()=>{
  if(ocupado())abre();
  else if(!livre)livre=performance.now();
  else if(performance.now()-livre>FECHA)stage.classList.remove('tr-aberta');
 },80);
 addEventListener('pagehide',()=>clearInterval(vigia),{once:true});
 const gira=fc.spin;fc.spin=(...a)=>{const r=gira(...a);if(ocupado())abre();return r;};
 // Cometas e brilho da moldura correm o aro no tamanho aberto, mesmo que ele ainda esteja crescendo.
 const caixa=fc.reelFrameBox.bind(fc);
 fc.reelFrameBox=()=>{const b=caixa(),lado=2*R*ABERTA;return {x:b.x+b.width/2-lado/2,y:b.y+b.height/2-lado/2,width:lado,height:lado};};
}

// Na fita do meio o círculo é mais alto que três peças: aparece um pedaço da vizinha de cima e da de baixo.
// É a mesma vizinha que o rolo mostra ao parar e ao sair, então nada pisca. Não conta para prêmio.
function espia(stage){
 const rolos=stage.querySelector('.park-reels'),T=window.KingRicoReelTape,casas=[...rolos.querySelectorAll('.park-reel-cell')];
 // Pela internet o arquivo dos rolos pode chegar depois deste: espera por ele.
 if(!T){setTimeout(espia,60,stage);return;}
 for(const [casa,passo,topo] of [[casas[1],-1,-T.PITCH],[casas[7],1,3*T.PITCH]]){
  const host=document.createElement('div'),filme=document.createElement('div'),tira=document.createElement('div'),peca=document.createElement('div');
  host.className='park-physical-reel tr-espia';host.dataset.column=1;host.setAttribute('aria-hidden','true');
  filme.className='park-physical-film';filme.style.transform='translate3d(0,64px,0)';tira.className='park-tape-cell';tira.style.top=topo+'px';peca.style.top='2px';
  tira.append(peca);filme.append(tira);host.append(filme);rolos.append(host);
  const dona=casa.querySelector('[data-sym]');
  const pinta=()=>{
   host.hidden=casa.dataset.physicalMoving==='true';
   const s=T.neighbor(+dona.dataset.reelSymbol,passo);if(peca.dataset.reelSymbol===String(s))return;
   peca.dataset.reelSymbol=peca.dataset.symbol=s;peca.className='park-tape-symbol'+({12:' is-tony',13:' is-tucker',14:' is-ray'}[s]||'');
   peca.style.visibility=s<0?'hidden':'';peca.style.backgroundPositionX=s<12?s/11*100+'%':'';
  };
  new MutationObserver(pinta).observe(casa,{attributes:true,subtree:true,attributeFilter:['data-physical-moving','data-reel-symbol']});pinta();
 }
}

export function installRoda(stage,fc){
 const wheel=stage.querySelector('.kr-wheel'),machine=wheel.querySelector('.park-wheel-machine');
 machine.querySelector('.park-wheel').insertAdjacentHTML('afterend',placa);
 machine.querySelector('.park-wheel-pointer').innerHTML=ponteiro;
 wheel.insertAdjacentHTML('beforebegin',trilhos+'<img class="tr-nome" src="/assets/brand/king-rico-nome-v1.webp" alt="King Rico">');
 stage.querySelector('.park-reel-frame').insertAdjacentHTML('beforeend',aro);
 espia(stage);telaCheia(stage);abreNoGiro(fc,stage);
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
