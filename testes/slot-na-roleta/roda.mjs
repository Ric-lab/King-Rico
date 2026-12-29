// TESTE · slot dentro da roleta. Só arruma as peças da prévia no formato novo; não decide giro, prêmio nem saldo.
// Medidas em unidades do palco (453 de largura), a partir do centro da roda.
import {gem,shield} from './royal-art.mjs';
import {instalaVizinhas} from './vizinhas.mjs';
import {installZoom} from './zoom.mjs';

const R=166,FITA=2*R/3;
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
 <linearGradient id="trAro" x2=".55" y2="1">
 <stop stop-color="#fff5a6"/><stop offset=".08" stop-color="#ffca13"/><stop offset=".22" stop-color="#fff878"/><stop offset=".28" stop-color="#fffde1"/><stop offset=".39" stop-color="#ffbd09"/><stop offset=".61" stop-color="#f38a04"/><stop offset=".79" stop-color="#ffdc2d"/><stop offset=".88" stop-color="#fff486"/><stop offset="1" stop-color="#ed8304"/></linearGradient>
 <linearGradient id="trOuroCoroa" x2=".38" y2="1">
  <stop stop-color="#ffd118"/><stop offset=".15" stop-color="#fffcbe"/><stop offset=".24" stop-color="#ffc314"/>
  <stop offset=".5" stop-color="#df6600"/><stop offset=".73" stop-color="#fff395"/><stop offset="1" stop-color="#ed7903"/>
 </linearGradient>
 <radialGradient id="trSombra" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="${R}"><stop offset=".9" stop-color="#7a3f0c" stop-opacity="0"/><stop offset=".96" stop-color="#7a3f0c" stop-opacity=".14"/><stop offset="1" stop-color="#7a3f0c" stop-opacity=".46"/></radialGradient>
 <linearGradient id="trFundo" gradientUnits="userSpaceOnUse" x1="0" y1="${-R}" x2="0" y2="${R}">${/* Em cima e embaixo a luz cai: ali a peça não vale prêmio. */[[0,.7],[.045,.46],[.09,.2],[.13,0]].flatMap(([p,o])=>[[p,o],[1-p,o]]).sort((p,q)=>p[0]-q[0]).map(([p,o])=>`<stop offset="${p}" stop-color="#b8720f" stop-opacity="${o}"/>`).join('')}</linearGradient></defs>
 <circle r="${R}" fill="url(#trFundo)"/><circle r="${R}" fill="url(#trSombra)"/><g fill="none">
 <circle r="${R+1.6}" stroke="#8b3006" stroke-width="3.85"/><circle r="${R+1.6}" stroke="url(#trOuroCoroa)" stroke-width="2.7"/><circle r="${R+2.4}" stroke="#fffad4" stroke-width=".65"/></g></svg>`;
// Contadores: cinco peças num trilho de cada lado, encostado no aro por fora. Trilho e peças são uma coisa só, presa à roda: quando ela cresce, o conjunto se afasta do centro na mesma medida
// e escorrega um pouco pela borda, para não sair da tela (--tr-gx, --tr-gy e --tr-gira, em roda.css). A caixa é um quadrado de 140 em volta da peça do meio.
// O arco do trilho tem um raio entre o da roda parada (240,5) e o da roda aberta (255,5): nas duas a sobra é de menos de um ponto.
const MEIO=49,CURVA=248,PASSO=28;
const noTrilho=(lado,d)=>{const a=MEIO*Math.PI/180+d/CURVA;return [70+lado*(CURVA*Math.cos(a)-CURVA*Math.cos(MEIO*Math.PI/180)),70+CURVA*Math.sin(a)-CURVA*Math.sin(MEIO*Math.PI/180)];};
const trilho=lado=>{const [a,b]=noTrilho(lado,2*PASSO+7),[c,d]=noTrilho(lado,-2*PASSO-7),risco=`M${a} ${b}A${CURVA} ${CURVA} 0 0 ${lado>0?0:1} ${c} ${d}`;return `<svg class="tr-trilho" viewBox="0 0 140 140" aria-hidden="true"><g fill="none" stroke-linecap="round"><path d="${risco}" stroke="#6d350a" stroke-width="35"/><path d="${risco}" stroke="url(#trAro)" stroke-width="32"/><path d="${risco}" stroke="#2c1c5e" stroke-width="26.5"/></g></svg>`;};
// Ponteiro: a pedra da oficial (assets/circus/wheel-gold-v1.svg), sem as abas, engastada no aro fino. O miolo é uma joia azul lapidada desde a V-111.
const ponteiro=`<svg class="tr-ponteiro" viewBox="7.400 -.5 25.200 23.500" aria-hidden="true"><defs><linearGradient id="trP" x1=".1" x2=".8" y2="1"><stop stop-color="#fff6bd"/><stop offset=".35" stop-color="#ffd457"/><stop offset=".75" stop-color="#ee9a17"/><stop offset="1" stop-color="#b8610a"/></linearGradient></defs>
 <path d="M20 1.200L31 8L20 20.500L9 8Z" fill="#7a2e0c" stroke="#7a2e0c" stroke-width="2.800" stroke-linejoin="round"/><path d="M20 1.200L31 8L20 20.500L9 8Z" fill="url(#trP)" stroke="url(#trP)" stroke-width=".8" stroke-linejoin="round"/><path d="M20 2.560L28.800 8L20 18L11.200 8Z" fill="#e2860f" stroke="#a5520a" stroke-width=".9" stroke-linejoin="round"/>
 <path d="M13.4 8L20 3.95L26.6 8L20 15.8Z" fill="#002991" stroke="#792902" stroke-width="1.25"/>
 <path d="M13.4 8L20 3.95V7.1L16 9.9Z" fill="#91ffff"/><path d="M20 3.95L26.6 8L24 9.9L20 7.1Z" fill="#049dff"/>
 <path d="M16 9.9L20 7.1L24 9.9L20 13.7Z" fill="#0163f6"/><path d="M13.4 8L16 9.9L20 15.8Z" fill="#03bcff"/></svg>`;

// A slot abre no toque do SPIN e só fecha quando a rodada acabou de verdade: prêmio contado, moedas no saldo, troca feita.
// MIOLO: escala da slot em relação ao raio base R. Aberta, a roda e o miolo medem o que a câmera pedir (--tr-z e --tr-s, em roda.css).
const FECHA=700,MIOLO=1.0181,ABERTA=1.1225*1.1065; // ABERTA: a slot parada (1,1225) vezes o que ela cresce com as fitas girando (--tr-s)
function abreNoGiro(fc,stage){
 let livre=0;
 const abre=()=>{livre=0;if(!stage.classList.contains('tr-aberta'))stage.classList.add('tr-aberta');};
 const ocupado=()=>{const s=fc.state;return s.spinning||s.queued||s.auto||s.feature||s.balPending>0||fc._spinQueued||fc._cloudRequest||fc._parkTicketsPlaying||fc._cedarDefending||fc.isCeleb()||stage.querySelector('.kr-offer');};
 const vigia=setInterval(()=>{
  if(ocupado())abre();
  else if(!livre)livre=performance.now();
  else if(performance.now()-livre>FECHA)stage.classList.remove('tr-aberta');
 },80);
 addEventListener('pagehide',()=>clearInterval(vigia),{once:true});
 const gira=fc.spin;fc.spin=(...a)=>{const r=gira(...a);if(ocupado())abre();return r;};
 // O pulinho do King no toque do SPIN (zoom.mjs). Um giro emendado no outro não soma dois.
 let ultimo=-1e4;
 function pulso(){if(performance.now()-ultimo<600)return;ultimo=performance.now();fc._zoom.abre();}
 const efeito=fc.spinFx;fc.spinFx=(...a)=>{if(a[0]!=='prebuild')pulso();return efeito.apply(fc,a);};
 // Cometas e brilho da moldura correm o aro no tamanho aberto, mesmo que ele ainda esteja crescendo. A medida é sempre a mesma, para o desenho deles não ser refeito a cada giro.
 const caixa=fc.reelFrameBox.bind(fc),lado=2*R*MIOLO*ABERTA;
 fc.reelFrameBox=()=>{const b=caixa();return {x:b.x+b.width/2-lado/2,y:b.y+b.height/2-lado/2,width:lado,height:lado};};
 // As cem lâmpadas do palco antigo estão escondidas (display:none), mas acendiam a cada giro: 200 animações que ninguém via, somando memória a cada rodada.
 fc.buildLights=()=>[];
}

// O terceiro aro do piso, contando do círculo dos botões: a beira de cima da linha dourada, em parte da altura do fundo. É o mesmo lugar em todos os cenários (arte/fundos.py desenha um piso só).
const ARO3=1371.8/1823;
// Conforme a altura da tela, a prévia desce ou sobe a máquina alguns pontos. Aqui ela tem de ficar no centro da roda, e o visor encostado no terceiro aro do piso: mede e corrige.
function centra(stage){
 const casa=stage.querySelectorAll('.park-reels>.park-reel-cell')[4],roda=stage.querySelector('.kr-wheel .park-wheel-machine'),fundo=document.querySelector('.park-circus-ambient');let ajuste=2.1,aro=0;
 const mede=()=>{
  if(stage.classList.contains('tr-aberta')||!casa.offsetWidth)return;
  const t=stage.getBoundingClientRect(),f=fundo.getBoundingClientRect(),y=(f.y+f.height*ARO3-t.y)*stage.offsetWidth/t.width;
  if(Math.abs(y-aro)>.2){aro=y;stage.style.setProperty('--tr-aro3',y.toFixed(1)+'px');}
  const a=casa.getBoundingClientRect(),b=roda.getBoundingClientRect(),erro=(a.y+a.height/2-b.y-b.height/2)*stage.offsetWidth/t.width;
  if(Math.abs(erro)<.15)return;
  ajuste+=erro;stage.style.setProperty('--tr-ajuste',ajuste.toFixed(2)+'px');
 };
 mede();const relogio=setInterval(mede,250);addEventListener('pagehide',()=>clearInterval(relogio),{once:true});
}

export function installRoda(stage,fc){
 const wheel=stage.querySelector('.kr-wheel'),machine=wheel.querySelector('.park-wheel-machine');
 stage.querySelector('.park-cabinet-body').insertAdjacentHTML('afterbegin',placa);
 machine.querySelector('.park-wheel-pointer').innerHTML=ponteiro;
 stage.querySelector('.park-reel-frame').insertAdjacentHTML('beforeend',aro);
 instalaVizinhas(stage);fc._zoom=installZoom(fc,stage);abreNoGiro(fc,stage);centra(stage);
 // Contadores: cinco peças em arco de cada lado. O texto "n/5" do jogo continua sendo a fonte; aqui só se desenha.
 function arco(counter,src,lado){
  const alvo=counter.querySelector('img'),texto=counter.querySelector('b'),pecas=[];
  counter.classList.add('tr-contador');counter.insertAdjacentHTML('afterbegin',trilho(lado));
  for(let i=0;i<5;i++){
   // Enche de baixo para cima.
   const [x,y]=noTrilho(lado,(2-i)*PASSO),n=document.createElement('i');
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
