import passe from '../../cloud/passaporte.cjs';
import {PLACES} from './places.mjs';
import {carimbo} from './carimbos.mjs';
import {flyToCounter,counterCue} from '../../ui/park/motion.js';
import estilo from './passaporte.css';
// TESTE · tela do passaporte (dono, 26/12/2026): contador na carteira, passaporte que abre com o visto do próximo lugar e os carimbos,
// prêmio da página cheia e a viagem. As contas são de passaporte.cjs; aqui só se mostra o que a carteira já confirmou.
const VOLTA=[...PLACES,{id:'mexico',name:'México'},{id:'castle',name:'Castelo do King Rico'}];
const PECA='/assets/symbols/roda-passaporte.webp',CAPA='/assets/symbols/roda-capa-passaporte.webp',MOEDA='/assets/symbols/sym-coin.webp',ESCUDO='/assets/symbols/roda-escudo.webp',JOIA='/assets/symbols/roda-joia.webp';
const calmo=()=>matchMedia('(prefers-reduced-motion:reduce)').matches,espera=ms=>new Promise(r=>setTimeout(r,calmo()?Math.min(ms,60):ms));
const numero=n=>Number(n).toLocaleString('pt-BR',{maximumFractionDigits:2}),moedas=falta=>{const n=Math.ceil(falta/100);return n===1?'Falta 1 moeda.':`Faltam ${numero(n)} moedas.`;};
const el=(tag,props={},...filhos)=>{const n=Object.assign(document.createElement(tag),props);n.append(...filhos.filter(f=>f!=null));return n;};
const img=(src,className='')=>el('img',{src,alt:'',className,draggable:false});
const anda=(n,quadros,ms,op={})=>n?.animate?.(quadros,{duration:calmo()?1:ms,easing:'ease-out',fill:'both',...op})?.finished.catch(()=>{})||Promise.resolve();
// Onde fica cada carimbo na página, em % da largura e da altura, e o tamanho dele. Dez cabem em 3, 4 e 3.
const VAGAS={
 3:[47,[[26,27],[74,27],[50,70]]],6:[38,[[28,20],[72,20],[28,50],[72,50],[28,80],[72,80]]],
 10:[31,[[19,17],[50,14],[81,17],[19,41],[50,38],[81,41],[19,65],[50,62],[81,65],[50,86]]]};
// O mapa: três fileiras em zigue-zague, ligadas pelo rastro de contas da capa.
const PONTO=VOLTA.map((_,i)=>{const linha=Math.floor(i/5),c=i%5;return [35+75*(linha%2?4-c:c),27+59*linha];});
const conta=(x,y,on)=>`<g opacity="${on?1:.32}"><circle cx="${x}" cy="${y}" r="4.3" fill="#ffc62e" stroke="#6b2e05" stroke-width="1"/><circle cx="${x}" cy="${y}" r="2" fill="#e8342b"/></g>`;
const TRILHA=ate=>PONTO.slice(1).map(([x,y],i)=>{const [a,b]=PONTO[i],vira=a===x;return (vira?[.44,.56]:[.38,.5,.62]).map(t=>conta(a+(x-a)*t,b+(y-b)*t,i+1<ate)).join('');}).join('');
const CADEADO='<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.5 11V8a4.5 4.5 0 0 1 9 0v3" fill="none" stroke="#ffe9a8" stroke-width="2.6"/><rect x="5" y="10.5" width="14" height="10" rx="2.6" fill="#ffc62e" stroke="#6b2e05" stroke-width="1.2"/><circle cx="12" cy="15.4" r="1.7" fill="#6b2e05"/></svg>';

export function installPasse(fc,{cloud,scene,wallet,goal,pinta}){
 document.head.append(el('style',{textContent:estilo}));
 for(const src of [PECA,CAPA]){const i=new Image();i.src=src;}
 const viagem=()=>cloud.park?.viagem,ocupado=fc.cloudBusy.bind(fc);
 let tela=null,marcado=null,lugar=0,aguarda=false,mostrando=false;
 // Passaporte na tela, ou página cheia esperando a rodada acabar: ninguém gira por baixo.
 fc.cloudBusy=(...a)=>!!(tela||aguarda||mostrando)||ocupado(...a);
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
 function conta1(n=marcado){
  marcado=n;
  const e=situa(),visto=n>=e.pede,texto=!visto?numero(n)+'/'+numero(e.pede):e.breve?'EM BREVE':e.falta?'FALTAM '+numero(Math.ceil(e.falta/100)):'VIAJAR';
  if(goal.lastChild.textContent!==texto){goal.lastChild.textContent=texto;goal.style.setProperty('--letra',texto.length>8?'10px':'12px');}
  goal.style.setProperty('--progress',Math.min(100,100*n/e.pede)+'%');
  goal.toggleAttribute('data-pronto',visto&&!e.breve&&!e.falta);
  goal.setAttribute('aria-valuemax',e.pede);goal.setAttribute('aria-valuenow',Math.min(n,e.pede));goal.setAttribute('aria-label','Carimbos do passaporte');
  botao.setAttribute('aria-label','Abrir o passaporte. '+(visto?'Visto pronto.':`${n} de ${e.pede} carimbos.`));
 }
 // Chamado a cada 160 ms por royal-ui.mjs. O contador só anda com a tela parada; no giro, quem o move é o carimbo que pousa.
 function sincroniza(){
  const v=viagem();if(!v)return;
  if(!lugar){lugar=v.lugar;pinta();conta1(v.carimbos);}
  if(!parado()||tela||mostrando)return;
  if(v.carimbos<marcado&&v.lugar===lugar){for(const n of goal.children)n.animate?.([{translate:'0 0'},{translate:'-4px 0'},{translate:'4px 0'},{translate:'-3px 0'},{translate:'0 0'}],{duration:420});goal.firstChild.animate?.([{filter:'none'},{filter:'brightness(.5) sepia(1) hue-rotate(-50deg) saturate(6)'},{filter:'none'}],{duration:900});}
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
  visto.append(el('small',{textContent:v.lugar+1+'ª parada'}),nome,foto,e.breve?el('span',{className:'preco',textContent:'Em breve'}):el('span',{className:'preco'},'Passagem ',img(MOEDA),el('b',{textContent:numero(e.preco)})));
  if(e.visto&&!nova)visto.append(aprovado());
  const [lado,onde]=VAGAS[p.vagas],paginas=Math.ceil(e.pede/passe.PAGINA);
  pagina.innerHTML='';
  pagina.append(el('small',{},p.fora?'Página de prêmio':`Página ${p.pagina+1} de ${paginas}`,el('b',{textContent:p.fora?p.cheias+'/'+p.vagas:numero(v.carimbos)+'/'+numero(e.pede)})));
  const vagas=el('div',{className:'vagas'});vagas.style.setProperty('--lado',lado+'%');
  onde.forEach(([x,y],i)=>{const vaga=el('span',{className:'vaga'});vaga.style.cssText=`left:${x}%;top:${y}%`;if(i<p.cheias){vaga.innerHTML=carimbo(desenho);vaga.style.setProperty('--gira',[-7,5,-3,8,-5,3,-8,6,-4,7][i]+'deg');vaga.dataset.tinta='';}else vaga.textContent=i+1;vagas.append(vaga);});
  pagina.append(vagas);
  tela.ultimo=nova?vagas.children[p.cheias-1]:null;if(tela.ultimo)tela.ultimo.style.visibility='hidden';
  // Recado e botão: uma coisa a fazer por vez.
  const resta=Math.max(0,e.pede-v.carimbos),gratis=!!cloud.park.cloverFreeSpinId;
  recado.textContent=nova?'':!e.visto?`Três passaportes em linha valem um carimbo. ${resta===1?'Falta 1':'Faltam '+numero(resta)} para o visto.`
   :e.breve?'Essa parada ainda está em construção. Os carimbos continuam enchendo páginas de prêmio.'
   :e.falta?`${moedas(e.falta)} A passagem custa ${numero(e.preco)}, e é preciso chegar com ${numero(aposta()*passe.SOBRA)} para jogar.`
   :gratis?'Use o giro grátis antes de embarcar.':'Visto aprovado! Boa viagem.';
  const parte=e.visto&&!e.breve&&!e.falta&&!gratis;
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
   b.onclick=()=>{fc.sfxClick();if(aberto){fc._fundos?.escolhe(l);sai();}else recado.textContent=`${l.name}: ${i+1}ª parada da volta.`;};
   mapa.append(b);
  });
 }
 const aprovado=()=>{const s=el('span',{className:'aprovado'});s.innerHTML='<svg viewBox="0 0 120 46" aria-label="Aprovado"><rect x="2" y="2" width="116" height="42" rx="7" fill="none" stroke="currentColor" stroke-width="3.4"/><rect x="7" y="7" width="106" height="32" rx="3.6" fill="none" stroke="currentColor" stroke-width="1.2"/><text x="60" y="31" text-anchor="middle" textLength="94" lengthAdjust="spacingAndGlyphs" font-size="22">APROVADO</text></svg>';return s;};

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
  if(e.visto&&!t.visto.querySelector('.aprovado')){const s=aprovado();s.style.visibility='hidden';t.visto.append(s);await bate(s,1.4);}
  const guarda=t.recado.firstChild;escreve2(guarda);
  t.fecha.disabled=false;anda(t.vai,[{scale:.6,opacity:0},{scale:1.06,opacity:1,offset:.65},{scale:1,opacity:1}],300,{fill:'none'});t.vai.focus({preventScroll:true});
 }
 // Refaz botão e mapa sem apagar o prêmio nem a página que acabou de encher.
 function escreve2(guarda){
  const t=tela,velha=[...t.pagina.childNodes],folha=[...t.visto.childNodes];escreve();t.pagina.replaceChildren(...velha);t.visto.replaceChildren(...folha);if(guarda)t.recado.replaceChildren(guarda);
 }
 // A viagem: paga, fecha o passaporte e ele volta para a carteira deixando o rastro de contas; o lugar novo aparece por trás.
 async function embarca(){
  const t=tela;t.vai.disabled=t.fecha.disabled=true;t.mapa.inert=true;
  let r;try{r=(await cloud.viagem(aposta())).viagem;}catch(erro){cloud.error(erro);t.fecha.disabled=false;t.mapa.inert=false;escreve();return;}
  mostrando=true;
  try{await parte(t,r);}finally{some();mostrando=false;}
 }
 async function parte(t,r){
  const novo=VOLTA[r.para-1];
  t.vai.classList.add('foi');
  try{fc.hap('winMid');}catch{}
  await soma(cloud.player.balance,520);fc.setState({balance:cloud.player.balance});
  const calma=[...t.raiz.children].filter(n=>!n.classList.contains('palco'));calma.forEach(n=>anda(n,[{opacity:1},{opacity:0}],240));
  t.vira.style.transform=FECHADO;
  await Promise.all([anda(t.vira,[{transform:'rotateY(0deg)'},{transform:FECHADO}],460,{easing:'cubic-bezier(.5,0,.4,1)'}),anda(t.livro,[{transform:'none'},{transform:LADO}],460,{easing:'cubic-bezier(.5,0,.4,1)'})]);
  try{fc.pluck(98,.12,.14);fc.hap('impact');}catch{}
  await espera(260);
  // O lugar muda enquanto o fundo da tela clareia. Quem tinha voltado a um lugar antigo segue viagem também.
  lugar=r.para;fc._fundos?.escolhe(PLACES[r.para-1]);pinta();conta1(0);
  anda(t.raiz,[{backgroundColor:getComputedStyle(t.raiz).backgroundColor},{backgroundColor:'#0a021400'}],700);t.raiz.dataset.voo='';
  await voo(t);
  some();await chegada(novo,r.para);
 }
 // Arco de foguete, como o da capa: sai do globo, sobe por fora e termina na carteira.
 async function voo(t){
  const a=t.livro.getBoundingClientRect(),b=goal.firstChild.getBoundingClientRect(),x0=innerWidth/2,y0=a.y+a.height/2,x3=b.x+b.width/2,y3=b.y+b.height/2;
  const x1=innerWidth*1.02,y1=y0+a.height*.42,x2=innerWidth*.9,y2=y3-20,ponto=u=>{const w=1-u;return [w*w*w*x0+3*w*w*u*x1+3*w*u*u*x2+u*u*u*x3,w*w*w*y0+3*w*w*u*y1+3*w*u*u*y2+u*u*u*y3];};
  const ms=1180,n=34,fim=b.height/a.height,quadros=[...Array(25)].map((_,i)=>{const u=i/24,[x,y]=ponto(u),k=1+(fim-1)*Math.min(1,u*1.18);return {offset:u,transform:`translate(${x-x0}px,${y-y0}px) scale(${k}) ${LADO}`};});
  if(!calmo())for(let i=1;i<n;i++){
   const u=i/n,[x,y]=ponto(u),c=el('i',{className:'conta'}),s=8+7*u;c.style.cssText=`left:${x-s/2}px;top:${y-s/2}px;width:${s}px;height:${s}px`;t.raiz.prepend(c);
   anda(c,[{scale:0,opacity:1},{scale:1.25,opacity:1,offset:.12},{scale:1,opacity:1,offset:.2},{scale:1,opacity:1,offset:.72},{scale:.3,opacity:0}],1250,{delay:u*ms});
  }
  try{[523,587,659,784,880,1047,1175,1319].forEach((f,i)=>fc.bell(f,.25,.035,i*.11));}catch{}
  await anda(t.livro,quadros,ms,{easing:'cubic-bezier(.45,.05,.55,1)'});
  t.livro.style.visibility='hidden';counterCue(fc,goal.firstChild);
  await espera(520);
 }
 async function chegada(l,n){
  const placa=el('div',{className:'kr-chegada'},el('span',{},el('small',{textContent:n+'ª parada'}),el('strong',{textContent:l.name})));placa.style.setProperty('--n',Math.max(7,l.name.length));
  placa.setAttribute('role','status');document.body.append(placa);
  try{fc.kingSet('cheer');[659,784,988,1319].forEach((f,i)=>fc.bell(f,.6,.07,i*.09));fc.hap('jackpot');}catch{}
  await anda(placa,[{scale:.4,opacity:0},{scale:1.1,opacity:1,offset:.7},{scale:1,opacity:1}],420);
  await espera(1300);await anda(placa,[{opacity:1,scale:1},{opacity:0,scale:1.08}],300);
  placa.remove();fc.kingSet('idle');
 }
 // Aba Escolhas.
 async function teste(faz){
  if(!parado()||tela)throw Error('Conclua a jogada antes.');
  await cloud.volta(aposta(),faz);fc.setState({balance:cloud.player.balance});
  if(faz==='zero'){lugar=0;fc._fundos?.escolhe(PLACES[0]);sincroniza();}else{conta1(viagem().carimbos);abre();}
 }
 // O carimbo que está em jogo, para a tela do Tucker mostrar o que ele quis levar.
 const desenho=()=>{const v=viagem();return carimbo(passe.agora(v).fora?'coroa':(VOLTA[v.lugar]||VOLTA.at(-1)).id);};
 return fc._passe={sincroniza,voa,abre,teste,desenho};
}
