import passe from '../../cloud/passaporte.cjs';
import engine from '../../cloud/engine.cjs';
import {PLACES} from './places.mjs';
import {carimbo} from './carimbos.mjs';
import {flyToCounter,counterCue} from '../../ui/park/motion.js';
import estilo from './passaporte.css';
// TESTE · tela do passaporte (dono, 26/12/2026): contador na carteira, passaporte que abre com o visto do próximo lugar e os carimbos,
// prêmio da página cheia e a viagem. As contas são de passaporte.cjs; aqui só se mostra o que a carteira já confirmou.
const {BETS}=engine,VOLTA=PLACES;
const PECA='/assets/symbols/roda-passaporte.webp',CAPA='/assets/symbols/roda-capa-passaporte.webp',FECHADA='/assets/machine/roda-bt-vidro.svg',MOEDA='/assets/symbols/sym-coin.webp',ESCUDO='/assets/symbols/roda-escudo.webp',JOIA='/assets/symbols/roda-joia.webp';
const calmo=()=>matchMedia('(prefers-reduced-motion:reduce)').matches,espera=ms=>new Promise(r=>setTimeout(r,calmo()?Math.min(ms,60):ms));
const numero=n=>Number(n).toLocaleString('pt-BR',{maximumFractionDigits:2}),moedas=falta=>{const n=Math.ceil(falta/100);return n===1?'Falta 1 moeda.':`Faltam ${numero(n)} moedas.`;};
const el=(tag,props={},...filhos)=>{const n=Object.assign(document.createElement(tag),props);n.append(...filhos.filter(f=>f!=null));return n;};
const img=(src,className='')=>el('img',{src,alt:'',className,draggable:false});
const anda=(n,quadros,ms,op={})=>n?.animate?.(quadros,{duration:calmo()?1:ms,easing:'ease-out',fill:'both',...op})?.finished.catch(()=>{})||Promise.resolve();
// Onde fica cada carimbo na página, em % da largura e da altura, e o tamanho dele. Dez cabem em 3, 4 e 3.
const VAGAS={
 3:[47,[[26,27],[74,27],[50,70]]],6:[38,[[28,20],[72,20],[28,50],[72,50],[28,80],[72,80]]],
 10:[31,[[19,17],[50,14],[81,17],[19,41],[50,38],[81,41],[19,65],[50,62],[81,65],[50,86]]]};
// O mapa: três fileiras em zigue-zague, ligadas pelo mesmo rastro da capa: um traço só da primeira à última viagem, de ouro com o miolo vermelho, fino nas pontas e largo no meio.
const PONTO=VOLTA.map((_,i)=>{const linha=Math.floor(i/5),c=i%5;return [35+75*(linha%2?4-c:c),27+59*linha];});
const LARGO=i=>.7+4.5*Math.sin(Math.PI*i/(PONTO.length-1));      // meia largura em cada lugar da volta
// Nas duas laterais ele sai por trás do lugar, dá a volta em meia-lua e entra no de baixo (dono, 26/12: "não faz a curva certo do lado direito").
const TRILHA=ate=>PONTO.slice(1).map(([x,y],i)=>{
 const [a,b]=PONTO[i],vira=x===a,lado=a>185?1:-1,r=(y-b)/2,ini=vira?.22:.31,passos=vira?18:1;
 const p=(t,w)=>{const g=Math.PI*(t-.5),[px,py,u,v]=vira?[a+lado*r*Math.cos(g),b+r+r*Math.sin(g),-lado*Math.sin(g),Math.cos(g)]:[a+(x-a)*t,b,Math.sign(x-a),0];return `${(px-v*w).toFixed(1)} ${(py+u*w).toFixed(1)}`;};
 const T=Array.from({length:passos+1},(_,j)=>ini+(1-2*ini)*j/passos),largo=t=>LARGO(i)+(LARGO(i+1)-LARGO(i))*t;
 const faixa=(k,cor)=>`<path d="M${T.map(t=>p(t,k*largo(t))).join('L')}L${[...T].reverse().map(t=>p(t,-k*largo(t))).join('L')}Z" ${cor}/>`;
 return `<g opacity="${i+1<ate?1:.32}">${faixa(1,'fill="#ffc62e" stroke="#6b2e05" stroke-width="1"')}${faixa(.5,'fill="#e0201a"')}</g>`;
}).join('');
const CADEADO='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.5 11V8a4.5 4.5 0 0 1 9 0v3" fill="none" stroke="#ffe9a8" stroke-width="2.6"/><rect x="5" y="10.5" width="14" height="10" rx="2.6" fill="#ffc62e" stroke="#6b2e05" stroke-width="1.2"/><circle cx="12" cy="15.4" r="1.7" fill="#6b2e05"/></svg>';

export function installPasse(fc,{cloud,scene,wallet,goal,pinta,aquece}){
 document.head.append(el('style',{textContent:estilo}));
 for(const src of [PECA,CAPA,FECHADA]){const i=new Image();i.src=src;}
 const viagem=()=>cloud.park?.viagem,ocupado=fc.cloudBusy.bind(fc);
 let tela=null,marcado=null,lugar=0,aguarda=false;
 // Passaporte na tela, ou página cheia esperando a rodada acabar: ninguém gira por baixo.
 fc.cloudBusy=(...a)=>!!(tela||aguarda)||ocupado(...a);
 // O presente do dia abre sozinho pouco depois da página. Até ele ser recolhido e as moedas pousarem, o passaporte não passa na frente.
 let recolhido=false,folga=0;
 const presente=()=>{
  const dia=cloud.dayKey?.(),espera=cloud.dailyRewardActive||!recolhido&&!aguarda&&dia!=null&&cloud.player?.bonus?.day!==String(dia).replace(/^(....)(..)(..)$/,'$1-$2-$3');
  if(espera)folga=performance.now()+1500;else recolhido=true;
  return espera||performance.now()<folga;
 };
 const coberto=()=>fc.state.menu||fc.state.pays||[...document.querySelectorAll('[role=dialog]')].some(e=>e.getClientRects().length);
 const parado=()=>!!viagem()&&!cloud.dailyRewardActive&&!fc.state.homeOpen&&!(fc.state.balPending>0)&&!ocupado();
 const aposta=()=>fc.bet(),situa=()=>passe.embarque(cloud.park,Math.round((cloud.player?.balance||0)*100),Math.round(aposta()*100));

 // Contador: a carteira mostra os carimbos no lugar do nível.
 goal.classList.add('kr-carimbos');goal.innerHTML='<b></b><i></i><span></span>';
 wallet.append(el('button',{type:'button',className:'kr-passe-abre',onclick:()=>{if(parado()){fc.sfxClick();abre();}}}));
 const botao=wallet.lastChild;
 // A ponta da barra que passa só um fio da plaquinha do número parecia um parêntese ("2/3)"): nesse trecho ela para embaixo da plaquinha.
 let ultima='';
 const enche=(v,texto)=>{
  if(ultima===(ultima=v+texto))return;
  const [,trilho,placa]=goal.children,w=trilho.offsetWidth,fim=w&&(placa.offsetLeft+placa.offsetWidth/2-trilho.offsetLeft)/w*100;
  goal.style.setProperty('--progress',(v<100&&v>fim-5&&v<fim+800/w?fim-5:v)+'%');
 };
 function conta1(n=marcado){
  marcado=n;
  const e=situa(),visto=n>=e.pede,texto=!visto?numero(n)+'/'+numero(e.pede):e.fim?'COMPLETO':e.falta?'FALTAM '+numero(Math.ceil(e.falta/100)):'VIAJAR';
  if(goal.lastChild.textContent!==texto){goal.lastChild.textContent=texto;goal.style.setProperty('--letra',texto.length>8?'10px':'12px');}
  enche(Math.min(100,100*n/e.pede),texto);
  goal.toggleAttribute('data-pronto',visto&&!e.fim&&!e.falta);
  goal.setAttribute('aria-valuemax',e.pede);goal.setAttribute('aria-valuenow',Math.min(n,e.pede));goal.setAttribute('aria-label','Carimbos do passaporte');
  botao.setAttribute('aria-label','Abrir o passaporte. '+(visto?'Visto pronto.':`${n} de ${e.pede} carimbos.`));
 }
 // Chamado a cada 160 ms por royal-ui.mjs. O contador só anda com a tela parada; no giro, quem o move é o carimbo que pousa.
 function sincroniza(){
  const v=viagem();if(!v)return;
  // Aposta guardada acima do que o lugar libera desce para o limite.
  if(aposta()>limite()&&!fc.cloudBusy())fc.setState({betIdx:topo()},()=>fc.save());
  mede();
  if(!lugar){lugar=v.lugar;pinta();conta1(v.carimbos);}
  if(!parado()||tela)return;
  if(v.lugar!==lugar){lugar=v.lugar;pinta();}
  conta1(v.carimbos);
  if(!v.premio)aguarda=false;
  else if(!presente()&&!coberto()){aguarda=false;abre(true);}
 }
 // A trinca estourou: o passaporte voa das casas até a carteira e o carimbo conta quando pousa.
 function voa(casa,x){
  if(x.cheia){aguarda=true;fc.setState({auto:false});}
  return flyToCounter({src:PECA,from:casa,to:goal.firstChild,landed:()=>{counterCue(fc,goal.firstChild);conta1(x.carimbos);}}).arrival;
 }

 function abre(nova=false){
  if(tela)return;
  const antes=document.activeElement,raiz=el('div',{className:'kr-passe'});
  raiz.setAttribute('role','dialog');raiz.setAttribute('aria-modal','true');raiz.setAttribute('aria-label','Passaporte');
  tela={raiz,saldo:fc.shownBalance(),nova,fechando:false};
  const moedas=el('span',{className:'moedas'},img(MOEDA),el('b',{textContent:numero(tela.saldo)}));
  const fecha=el('button',{type:'button',className:'fecha',ariaLabel:'Fechar o passaporte',textContent:'✕',onclick:()=>{fc.sfxClick();sai();}});
  const visto=el('section',{className:'folha visto'}),pagina=el('section',{className:'folha pagina'});
  const vira=el('div',{className:'vira'},el('div',{className:'face'},visto),el('div',{className:'face capa'},img(CAPA)));
  const livro=el('div',{className:'livro'},el('div',{className:'meio'},pagina),vira);
  const recado=el('p',{className:'recado'}),vai=el('button',{type:'button',className:'vai'}),mapa=el('nav',{className:'mapa',ariaLabel:'Volta ao mundo'});
  recado.setAttribute('role','status');
  raiz.append(el('div',{className:'topo'},moedas,fecha),el('div',{className:'palco'},livro),recado,vai,mapa);
  Object.assign(tela,{moedas,fecha,visto,pagina,vira,livro,recado,vai,mapa});
  raiz.onkeydown=e=>{if(e.key==='Escape'&&!fecha.disabled)sai();else if(e.key==='Tab'){const f=[...raiz.querySelectorAll('button:not(:disabled)')],i=f.indexOf(document.activeElement);e.preventDefault();f[(i+(e.shiftKey?-1:1)+f.length)%f.length]?.focus();}};
  tela.volta=()=>antes?.focus?.({preventScroll:true});
  escreve(nova);document.body.append(raiz);(nova?vai:fecha).focus({preventScroll:true});
  (async()=>{
   fecha.disabled=vai.disabled=nova;
   await entra();
   if(nova)await festeja();
  })().catch(erro=>{console.error(erro);if(tela){tela.fecha.disabled=false;escreve();}});
 }
 // A página que está à vista: a do carimbo que acabou de cair ou a que ainda está enchendo.
 function qual(v,nova){
  const pede=passe.etapa(v.lugar).carimbos,agora=passe.agora(v);
  return nova||!agora.vaga&&v.carimbos>=pede?{...passe.vaga(v.carimbos-1,pede),cheias:passe.vaga(v.carimbos-1,pede).vagas}:{...agora,cheias:agora.vaga};
 }
 function escreve(nova=false){
  const {visto,pagina,recado,vai,mapa}=tela,v=viagem(),e=situa(),destino=VOLTA[v.lugar]||VOLTA.at(-1),p=qual(v,nova),desenho=p.fora?'coroa':destino.id;
  visto.innerHTML='';
  const foto=el('div',{className:'foto'});
  if(destino.mini)foto.style.backgroundImage=`url("${destino.mini}")`;else foto.innerHTML=carimbo(destino.id);
  const nome=el('strong',{textContent:destino.name});nome.style.setProperty('--n',Math.max(...destino.name.split(' ').map(s=>s.length),destino.name.length/1.6));
  visto.append(el('small',{textContent:e.fim?'Última parada':v.lugar+1+'ª parada'}),nome,foto,e.fim?el('span',{className:'preco',textContent:'Final da volta'}):el('span',{className:'preco'},'Passagem ',img(MOEDA),el('b',{textContent:numero(e.preco)})));
  const libera=passe.etapa(v.lugar+1).aposta;
  if(!e.fim)visto.append(el('span',{className:'preco libera'},'Aposta atual até ',el('b',{textContent:numero(e.aposta)})),el('span',{className:'preco libera'},'No destino até ',el('b',{textContent:numero(libera)})));
  if(e.visto&&!nova)visto.append(aprovado(e.fim));
  const [lado,onde]=VAGAS[p.vagas],paginas=Math.ceil(e.pede/passe.PAGINA);
  pagina.innerHTML='';
  pagina.append(el('small',{},p.fora?'Página de prêmio':`Página ${p.pagina+1} de ${paginas}`,el('b',{textContent:p.fora?p.cheias+'/'+p.vagas:numero(v.carimbos)+'/'+numero(e.pede)})));
  const vagas=el('div',{className:'vagas'});vagas.style.setProperty('--lado',lado+'%');
  onde.forEach(([x,y],i)=>{const vaga=el('span',{className:'vaga'});vaga.style.cssText=`left:${x}%;top:${y}%`;if(i<p.cheias){vaga.innerHTML=carimbo(desenho);vaga.style.setProperty('--gira',[-7,5,-3,8,-5,3,-8,6,-4,7][i]+'deg');vaga.dataset.tinta='';}else vaga.textContent=i+1;vagas.append(vaga);});
  pagina.append(vagas);
  tela.ultimo=nova?vagas.children[p.cheias-1]:null;if(tela.ultimo)tela.ultimo.style.visibility='hidden';
  // Recado e botão: uma coisa a fazer por vez.
  const resta=Math.max(0,e.pede-v.carimbos),gratis=!!cloud.park.cloverFreeSpinId;
  recado.textContent=nova?'':!e.visto?`Três passaportes em linha valem um carimbo. ${resta===1?'Falta 1':'Faltam '+numero(resta)} para ${e.fim?'completar a volta':'o visto'}.`
   :e.fim?'Você completou a volta! Os carimbos continuam enchendo páginas de prêmio.'
   :e.falta?`${moedas(e.falta)} A passagem custa ${numero(e.preco)}, e é preciso chegar com ${numero(aposta()*passe.SOBRA)} para jogar.`
   :gratis?'Use o giro grátis antes de embarcar.':'Visto aprovado! Boa viagem.';
  const parte=e.visto&&!e.fim&&!e.falta&&!gratis;
  if(parte)aquece(PLACES[v.lugar]);
  vai.className='vai'+(parte?' parte':'');vai.disabled=false;
  vai.replaceChildren(...parte?['VIAJAR',img(MOEDA),numero(e.preco)]:['CONTINUAR JOGANDO']);
  vai.onclick=()=>{fc.sfxClick();parte?embarca():sai();};
  mapa.innerHTML=`<svg viewBox="0 0 370 172" aria-hidden="true">${TRILHA(v.lugar)}</svg>`;
  const aqui=fc._fundos?.atual();
  VOLTA.forEach((l,i)=>{
   const aberto=i<v.lugar,b=el('button',{type:'button',ariaLabel:l.name+(aberto?'':', fechado')});
   b.style.cssText=`left:${PONTO[i][0]/3.7}%;top:${PONTO[i][1]/1.72}%`;
   if(l.mini)b.append(img(l.mini));if(!aberto)b.insertAdjacentHTML('beforeend',CADEADO);
   b.dataset.lugar=aberto?'aberto':i===v.lugar?'proximo':'fechado';if(l===aqui)b.setAttribute('aria-current','location');
   b.onclick=()=>{fc.sfxClick();if(aberto){fc._fundos?.escolhe(l);sai();}else recado.textContent=`${l.name}: ${i+1}ª parada, aposta até ${numero(passe.etapa(i+1).aposta)}.`;};
   mapa.append(b);
  });
 }
 const aprovado=fim=>{const s=el('span',{className:'aprovado'});s.innerHTML=`<svg viewBox="0 0 120 46" aria-label="${fim?'Completa':'Aprovado'}"><rect x="2" y="2" width="116" height="42" rx="7" fill="none" stroke="currentColor" stroke-width="3.4"/><rect x="7" y="7" width="106" height="32" rx="3.6" fill="none" stroke="currentColor" stroke-width="1.2"/><text x="60" y="31" text-anchor="middle" textLength="94" lengthAdjust="spacingAndGlyphs" font-size="22">${fim?'COMPLETA':'APROVADO'}</text></svg>`;return s;};

 // Do bolso para a tela: o passaporte sobe da carteira fechado e abre.
 const daCarteira=()=>{const a=goal.firstChild.getBoundingClientRect(),b=tela.livro.getBoundingClientRect(),k=a.height/b.height;return {x:a.x+a.width/2-(b.x+b.width/2),y:a.y+a.height/2-(b.y+b.height/2),k};};
 const FECHADO='rotateY(180deg)',LADO='translateX(-25%)';
 async function entra(){
  const {raiz,livro,vira}=tela,o=daCarteira();
  try{fc.pluck(392,.05,.2);fc.pluck(587,.05,.25,.09);}catch{}
  anda(raiz,[{opacity:0},{opacity:1}],200);
  vira.style.transform=FECHADO;
  await anda(livro,[{transform:`translate(${o.x}px,${o.y}px) scale(${o.k}) ${LADO}`},{transform:`translate(0,0) scale(1) ${LADO}`}],340,{easing:'cubic-bezier(.2,.8,.3,1)'});
  if(!tela)return;
  vira.style.transform='';
  await Promise.all([anda(vira,[{transform:FECHADO},{transform:'rotateY(0deg)'}],430,{easing:'cubic-bezier(.4,.1,.3,1)'}),anda(livro,[{transform:LADO},{transform:'none'}],430,{easing:'cubic-bezier(.4,.1,.3,1)'})]);
  vira.getAnimations().concat(livro.getAnimations()).forEach(a=>a.cancel());
 }
 function some(){
  const t=tela;tela=null;if(!t)return;
  t.raiz.remove();fc.setState({balance:cloud.player.balance,peaches:cloud.player.peaches});fc._parkVisibleTickets=cloud.park.cedros??0;fc._parkRefresh?.();t.volta();
 }
 async function sai(){
  if(!tela||tela.fechando)return;tela.fechando=true;
  conta1(viagem().carimbos);
  await anda(tela.raiz,[{opacity:1},{opacity:0}],170);some();
 }
 // Batida de carimbo: cai grande, amassa e a página treme.
 async function bate(n,forte=1){
  n.style.visibility='';
  const cai=anda(n,[{scale:2.6,opacity:0},{scale:.92,opacity:1,offset:.62},{scale:1,opacity:1}],300,{easing:'cubic-bezier(.5,0,.9,.6)'});
  await espera(185);
  try{fc.pluck(98,.16*forte,.16);fc.pluck(196,.07*forte,.1);fc.hap('impact');}catch{}
  tela?.livro.animate?.([{translate:'0 0'},{translate:`0 ${5*forte}px`},{translate:`0 ${-2*forte}px`},{translate:'0 0'}],{duration:200});
  await cai;n.getAnimations().forEach(a=>a.cancel());
 }
 function soma(ate,ms=620){
  const alvo=tela,de=alvo.saldo,b=alvo.moedas.lastChild,t0=performance.now();alvo.saldo=ate;
  return new Promise(fim=>{let nota=0;(function passo(){const u=calmo()?1:Math.min(1,(performance.now()-t0)/ms);b.textContent=numero(u<1?Math.round(de+(ate-de)*u):ate);
   if(performance.now()-t0>nota*90&&nota<6){nota++;try{fc.bell(ate>de?1400+nota*90:1100-nota*60,.12,.04);}catch{}}
   if(u<1&&tela===alvo)requestAnimationFrame(passo);else fim();})();});
 }
 // Página cheia: a última batida, o prêmio e, se o visto fechou, o carimbo de aprovado.
 async function festeja(){
  const t=tela,pago=cloud.pagina(aposta());
  await espera(160);await bate(t.ultimo);
  t.pagina.querySelectorAll('.vaga').forEach((n,i)=>anda(n,[{scale:1},{scale:1.16,offset:.4},{scale:1}],260,{delay:i*38,fill:'none'}));
  try{[523,659,784,1047].forEach((f,i)=>fc.bell(f,.4,.06,.06+i*.07));}catch{}
  const {premio}=await pago;await espera(330);
  if(premio){
   const chapa=(src,texto)=>el('span',{},img(src),el('b',{textContent:texto}));
   t.recado.replaceChildren(el('span',{className:'premio',ariaLabel:`Página cheia: ${numero(premio.moedas/100)} moedas, escudos e joias completos`},chapa(MOEDA,'+'+numero(premio.moedas/100)),chapa(ESCUDO,'5/5'),chapa(JOIA,'5/5')));
   [...t.recado.firstChild.children].forEach((n,i)=>anda(n,[{scale:0},{scale:1.18,offset:.6},{scale:1}],320,{delay:i*110}));
   try{fc.hap('winBig');}catch{}
   await soma(cloud.player.balance);
  }
  const e=situa();conta1(viagem().carimbos);
  if(e.visto&&!t.visto.querySelector('.aprovado')){const s=aprovado(e.fim);s.style.visibility='hidden';t.visto.append(s);await bate(s,1.4);}
  const guarda=t.recado.firstChild;escreve2(guarda);
  t.fecha.disabled=false;anda(t.vai,[{scale:.6,opacity:0},{scale:1.06,opacity:1,offset:.65},{scale:1,opacity:1}],300,{fill:'none'});t.vai.focus({preventScroll:true});
 }
 // Refaz botão e mapa sem apagar o prêmio nem a página que acabou de encher.
 function escreve2(guarda){
  const t=tela,velha=[...t.pagina.childNodes],folha=[...t.visto.childNodes];escreve();t.pagina.replaceChildren(...velha);t.visto.replaceChildren(...folha);if(guarda)t.recado.replaceChildren(guarda);
 }
 // A viagem é um toque: paga, o passaporte some e o lugar novo já está lá (dono, 26/12). Nada segura o próximo giro.
 async function embarca(){
  const t=tela;t.vai.disabled=t.fecha.disabled=true;t.mapa.inert=true;
  let r;try{r=(await cloud.viagem(aposta())).viagem;}catch(erro){cloud.error(erro);t.fecha.disabled=false;t.mapa.inert=false;escreve();return;}
  const subiu=passe.etapa(r.para).aposta>passe.etapa(r.de).aposta;
  try{[659,988,1319].forEach((f,i)=>fc.bell(f,.4,.06,i*.07));fc.hap('winMid');}catch{}
  // Quem tinha voltado a um lugar antigo segue viagem também. O passaporte sai quando o lugar já está pintado, sem um aparecer por dentro do outro.
  lugar=r.para;fc._fundos?.escolhe(PLACES[lugar-1]);pinta();conta1(0);
  for(let i=0;i<14&&scene.dataset.place!==PLACES[lugar-1].id;i++)await espera(30);
  const fundo=scene.querySelector('.park-circus-ambient');fundo.removeAttribute('data-enter');
  fundo.querySelectorAll('.kr-life').forEach(n=>n.getAnimations().forEach(a=>a.finish()));some();
  mede();
  if(subiu){const n=tecla(),k=+getComputedStyle(n).scale||1;n.animate?.([{scale:k},{scale:k*1.13},{scale:k}],{duration:520,iterations:3,easing:'ease-in-out'});} // a tecla + abriu mais um degrau
 }
 // A maior aposta abre com os lugares. No limite, a tecla + ganha um cadeado, e o toque diz por cima do visor onde abre a próxima.
 const tecla=()=>scene.querySelector('.park-bet-plus'),limite=()=>passe.limite(cloud.park);
 function mede(){
  const n=tecla();if(!n)return;
  const fechada=aposta()>=limite()&&limite()<BETS.at(-1);
  if(n.hasAttribute('data-teto')===fechada)return;
  n.toggleAttribute('data-teto',fechada);n.querySelector('.kr-cadeado')?.remove();
  if(fechada)n.insertAdjacentHTML('beforeend','<i class="kr-cadeado">'+CADEADO+'</i>');
 }
 let aviso=null;
 function teto(){
  if(!viagem()||aposta()<limite()||limite()>=BETS.at(-1))return false;
  const proxima=VOLTA.findIndex((_,i)=>passe.etapa(i+1).aposta>limite()),n=tecla(),b=scene.querySelector('.kr-factor').getBoundingClientRect();
  fc.sfxClick();n.querySelector('.kr-cadeado')?.animate([{rotate:'0deg'},{rotate:'-16deg'},{rotate:'14deg'},{rotate:'-9deg'},{rotate:'0deg'}],{duration:380});
  aviso?.remove();aviso=el('p',{className:'kr-teto'},'Aposta '+numero(passe.etapa(proxima+1).aposta),el('b',{textContent:'abre na '+(proxima+1)+'ª parada'}));
  aviso.setAttribute('role','status');aviso.style.cssText=`left:${b.x+b.width/2}px;top:${b.y+b.height/2}px;min-width:${b.width+4}px`;document.body.append(aviso);
  const meu=aviso;anda(meu,[{opacity:0},{opacity:1,offset:.08},{opacity:1,offset:.88},{opacity:0}],1900).then(()=>meu.remove());
  return true;
 }
 // Aba Escolhas.
 async function teste(faz){
  if(!parado()||tela)throw Error('Conclua a jogada antes.');
  await cloud.volta(aposta(),faz);fc.setState({balance:cloud.player.balance});
  if(faz==='zero'){lugar=0;fc._fundos?.escolhe(PLACES[0]);sincroniza();}else{conta1(viagem().carimbos);abre();}
 }
 // Até onde a tecla + vai, na lista de apostas.
 const topo=()=>viagem()?BETS.indexOf(limite()):BETS.length-1;
 // Tela parada, sem giro, janela nem passaporte: o presente do dia que virou com o jogo aberto pode aparecer.
 const livre=()=>parado()&&!tela&&!aguarda&&!coberto()&&!fc.state.spinning&&!fc.state.auto&&!fc.isCeleb?.();
 return fc._passe={sincroniza,voa,abre,teste,topo,teto,livre};
}
