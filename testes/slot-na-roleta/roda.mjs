// TESTE · slot dentro da roleta. Só arruma as peças da prévia no formato novo; não decide giro, prêmio nem saldo.
// Medidas em unidades do palco (453 de largura), a partir do centro da roda.
import {gem,shield} from './royal-art.mjs';
import {instalaVizinhas} from './vizinhas.mjs';
import {installZoom} from './zoom.mjs';

const R=166,ARCO=242,FITA=2*R/3;
// O miolo parado é o papel da slot: o círculo inteiro dividido em três fitas da mesma largura (dono), com uma linha dourada entre elas.
// O papel é claro embaixo da peça inteira e só escurece encostado na linha.
const LINHAS=[-FITA/2,FITA/2];
const divisa=x=>`<path d="M${x} ${-R}V${R}" stroke="#8a4a0e" stroke-width="2.4"/><path d="M${x} ${-R}V${R}" stroke="#ffd257" stroke-width="1.4"/><path d="M${x-.25} ${-R}V${R}" stroke="#fffbd3" stroke-width=".5"/>`;
const sulco=x=>`<rect x="${x-6}" y="${-R}" width="12" height="${2*R}" fill="url(#trSulco)"/>`;
const placa=`<svg class="tr-placa" viewBox="-171 -171 342 342" preserveAspectRatio="none" aria-hidden="true"><defs>
 <linearGradient id="trSulco"><stop stop-color="#8a5a14" stop-opacity="0"/><stop offset=".5" stop-color="#8a5a14" stop-opacity=".3"/><stop offset="1" stop-color="#8a5a14" stop-opacity="0"/></linearGradient>
 <clipPath id="trMiolo"><circle r="${R+1}"/></clipPath></defs>
 <circle r="171" fill="#6d350a"/><g clip-path="url(#trMiolo)"><circle r="${R+1}" fill="#fffdf8"/>${LINHAS.map(sulco).join('')}${LINHAS.map(divisa).join('')}</g></svg>`;
// Aro e sombra da borda ficam por cima das fitas: a peça que passa some atrás do aro.
const aro=`<svg class="tr-aro" viewBox="${-R} ${-R} ${2*R} ${2*R}" preserveAspectRatio="none" aria-hidden="true"><defs>
 <linearGradient id="trAro" x2=".7" y2="1"><stop stop-color="#fff3b0"/><stop offset=".25" stop-color="#f6b73a"/><stop offset=".5" stop-color="#b9700f"/><stop offset=".75" stop-color="#ffdf7a"/><stop offset="1" stop-color="#a9610b"/></linearGradient>
 <radialGradient id="trSombra" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="${R}"><stop offset=".9" stop-color="#7a3f0c" stop-opacity="0"/><stop offset=".96" stop-color="#7a3f0c" stop-opacity=".14"/><stop offset="1" stop-color="#7a3f0c" stop-opacity=".46"/></radialGradient>
 <linearGradient id="trFundo" gradientUnits="userSpaceOnUse" x1="0" y1="${-R}" x2="0" y2="${R}">${/* Em cima e embaixo a luz cai: ali a peça não vale prêmio. */[[0,.7],[.045,.46],[.09,.2],[.13,0]].flatMap(([p,o])=>[[p,o],[1-p,o]]).sort((p,q)=>p[0]-q[0]).map(([p,o])=>`<stop offset="${p}" stop-color="#b8720f" stop-opacity="${o}"/>`).join('')}</linearGradient></defs>
 <circle r="${R}" fill="url(#trFundo)"/><circle r="${R}" fill="url(#trSombra)"/><circle r="${R+2.6}" fill="none" stroke="#6d350a" stroke-width="4.8"/><circle r="${R+2.6}" fill="none" stroke="url(#trAro)" stroke-width="3.2"/></svg>`;
// Trilhos dos contadores: seguem a borda da roda por fora, nos dois cantos de baixo.
const ponto=(lado,g)=>[lado*ARCO*Math.cos(g*Math.PI/180),ARCO*Math.sin(g*Math.PI/180)],GRAUS=[63.5,56,48.5,41,33.5];
const risco=lado=>{const [a,b]=ponto(lado,65.5),[c,d]=ponto(lado,31.5);return `M${a} ${b}A${ARCO} ${ARCO} 0 0 ${lado>0?0:1} ${c} ${d}`;};
const trilhos=`<svg class="tr-trilhos" viewBox="-226.5 90 453 160" aria-hidden="true"><g fill="none" stroke-linecap="round">${[-1,1].map(l=>`<path d="${risco(l)}" stroke="#6d350a" stroke-width="37"/><path d="${risco(l)}" stroke="#ffcf5c" stroke-width="34"/><path d="${risco(l)}" stroke="#2c1c5e" stroke-width="28"/>`).join('')}</g></svg>`;
// Ponteiro: a pedra de ouro lapidado da oficial (assets/circus/wheel-gold-v1.svg), sem as abas, engastada no aro fino.
const ponteiro=`<svg class="tr-ponteiro" viewBox="7.400 -.5 25.200 23.500" aria-hidden="true"><defs><linearGradient id="trP" x1=".1" x2=".8" y2="1"><stop stop-color="#fff6bd"/><stop offset=".35" stop-color="#ffd457"/><stop offset=".75" stop-color="#ee9a17"/><stop offset="1" stop-color="#b8610a"/></linearGradient></defs>
 <path d="M20 1.200L31 8L20 20.500L9 8Z" fill="#7a2e0c" stroke="#7a2e0c" stroke-width="2.800" stroke-linejoin="round"/><path d="M20 1.200L31 8L20 20.500L9 8Z" fill="url(#trP)" stroke="url(#trP)" stroke-width=".8" stroke-linejoin="round"/><path d="M20 2.560L28.800 8L20 18L11.200 8Z" fill="#e2860f" stroke="#a5520a" stroke-width=".9" stroke-linejoin="round"/>
 <path d="M11.200 8L20 2.560V5.550L16.040 8Z" fill="#ffe680"/><path d="M20 2.560L28.800 8H23.960L20 5.550Z" fill="#ffc233"/><path d="M28.800 8L20 18V12.200L23.960 8Z" fill="#b75c06"/><path d="M20 5.550L23.960 8L20 12.200L16.040 8Z" fill="#ffe680"/><path d="M16.040 8L20 5.550V8Z" fill="#fffbe0"/></svg>`;

// Botão de tela cheia (dono, 26/12: "um botão para que force tela cheia"): fica sempre à vista, entra e sai. Só some no jogo instalado, que já abre assim.
// Se o aparelho não deixar a página abrir em tela cheia (iPhone), o toque mostra o caminho em vez de não fazer nada.
function telaCheia(stage){
 const app=window.KingRicoApp;if(!app)return;
 const b=document.createElement('button'),recado=document.createElement('p');let some=0;
 b.type='button';b.className='tr-tela-cheia';recado.className='tr-recado';recado.setAttribute('role','status');recado.hidden=true;
 const seta=d=>`<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="${d}"/></svg>`;
 b.innerHTML=seta('M9 4H4V9M15 4H20V9M9 20H4V15M15 20H20V15')+seta('M4 9H9V4M20 9H15V4M4 15H9V20M20 15H15V20');
 b.onclick=async()=>{
  const texto=await app.toggleFullscreen();clearTimeout(some);recado.textContent=texto;recado.hidden=!texto;
  if(texto)some=setTimeout(()=>{recado.hidden=true;},7000);
 };
 stage.append(b,recado);
 app.watch(s=>{b.hidden=s.installed||s.displayFullscreen&&!s.fullscreen;b.classList.toggle('tr-sair',s.fullscreen);b.setAttribute('aria-label',s.fullscreen?'Sair da tela cheia':'Tela cheia');if(s.fullscreen)recado.hidden=true;});
}

// A slot abre no toque do SPIN e só fecha quando a rodada acabou de verdade: prêmio contado, moedas no saldo, troca feita.
// MIOLO: escala da slot em relação ao raio base R. Aberta, a roda mede 1,02 e o miolo o que a câmera pedir (--tr-m, em roda.css).
const FECHA=700,MIOLO=1.0181;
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
 // Tranco do giro (dono): a roda inteira avança e, um instante depois, só o miolo salta para a frente e assenta.
 const roda=stage.querySelector('.kr-wheel'),miolo=stage.querySelector('.kr-cabinet-impact');let ultimo=-1e4;
 const s=(...v)=>v.map(([k,offset,easing])=>({transform:`scale(${k})`,offset,easing}));
 function pulso(){
  if(performance.now()-ultimo<600||matchMedia('(prefers-reduced-motion: reduce)').matches)return;
  ultimo=performance.now();fc._zoom.abre();
  const fora='cubic-bezier(.15,.8,.3,1)',volta='cubic-bezier(.45,0,.3,1)';
  roda.animate(s([1,0,fora],[1.09,.3,volta],[.985,.72,volta],[1,1]),{duration:620,composite:'add'});
  // A slot acompanha o avanço da roda e soma o salto dela, 110 ms depois.
  miolo.animate(s([1,0,fora],[1.09,.3,volta],[.985,.72,volta],[1,1]),{duration:620,composite:'add'});
  miolo.animate(s([1,0,fora],[1.13,.34,volta],[.975,.74,volta],[1,1]),{duration:680,delay:110,composite:'add'});
 }
 const efeito=fc.spinFx;fc.spinFx=(...a)=>{if(a[0]!=='prebuild')pulso();return efeito.apply(fc,a);};
 // Cometas e brilho da moldura correm o aro no tamanho aberto, mesmo que ele ainda esteja crescendo.
 const caixa=fc.reelFrameBox.bind(fc);
 fc.reelFrameBox=()=>{const b=caixa(),lado=2*R*1.02*MIOLO*(parseFloat(getComputedStyle(stage).getPropertyValue('--tr-m'))||1);return {x:b.x+b.width/2-lado/2,y:b.y+b.height/2-lado/2,width:lado,height:lado};};
}

// Conforme a altura da tela, a prévia desce ou sobe a máquina alguns pontos. Aqui ela tem de ficar no centro da roda: mede e corrige.
function centra(stage){
 const casa=stage.querySelectorAll('.park-reels>.park-reel-cell')[4],roda=stage.querySelector('.kr-wheel .park-wheel-machine');let ajuste=2.1;
 const mede=()=>{
  if(stage.classList.contains('tr-aberta')||!casa.offsetWidth)return;
  const t=stage.getBoundingClientRect(),a=casa.getBoundingClientRect(),b=roda.getBoundingClientRect(),erro=(a.y+a.height/2-b.y-b.height/2)*stage.offsetWidth/t.width;
  if(Math.abs(erro)<.15)return;
  ajuste+=erro;stage.style.setProperty('--tr-ajuste',ajuste.toFixed(2)+'px');
 };
 mede();const relogio=setInterval(mede,250);addEventListener('pagehide',()=>clearInterval(relogio),{once:true});
}

export function installRoda(stage,fc){
 const wheel=stage.querySelector('.kr-wheel'),machine=wheel.querySelector('.park-wheel-machine');
 stage.querySelector('.park-cabinet-body').insertAdjacentHTML('afterbegin',placa);
 machine.querySelector('.park-wheel-pointer').innerHTML=ponteiro;
 wheel.insertAdjacentHTML('beforebegin',trilhos);
 stage.querySelector('.park-reel-frame').insertAdjacentHTML('beforeend',aro);
 instalaVizinhas(stage);telaCheia(stage);fc._zoom=installZoom(fc,stage);abreNoGiro(fc,stage);centra(stage);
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
