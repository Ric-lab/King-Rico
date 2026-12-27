// TESTE · o que a tela faz com o contexto da sessão (dono, 27/12): festa do tamanho do prêmio, quatro jeitos de suspense, embalo no aro da roda e no céu, e o King reagindo à sequência.
// As contas estão em sessao.mjs. Aqui só se desenha e se toca som: nada mexe em giro, prêmio ou saldo.
import {criaSessao,nivel,RITMOS} from './sessao.mjs';
const KEY='kingRico.teste.slotNaRoleta.sessao';
const NS='http://www.w3.org/2000/svg';
const svg=(nome,attrs)=>{const n=document.createElementNS(NS,nome);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);return n;};

// Céu livre de cada lugar, no quadro da arte (863 × 1823): entre a carteira e a engrenagem, fora dos monumentos. O circo, Nova York e Dubai já têm fogos próprios; os daqui somam.
const CEU={egypt:[[428,92],[508,64],[452,150]],paris:[[430,80],[540,52],[520,146]],'new-york':[[430,120],[590,150],[560,60]],fuji:[[430,78],[540,54],[492,146]],'taj-mahal':[[640,60],[592,120],[664,150]],
 london:[[430,84],[538,56],[588,128]],'great-wall':[[430,84],[520,58],[566,120]],moscow:[[516,66],[626,92],[572,40]],dubai:[[430,80],[540,52],[526,146]],space:[[452,60],[640,56],[546,44]],circus:[[430,70],[520,110],[560,46]]},PADRAO=[[430,80],[548,56],[640,116]];
const VOO=6400;                                         // uma volta dos fogos; no degrau 3 ela é mais curta e tem as três flores

export function installFesta(fc,{stage,factor,strike,calada,lamps,sunburst,fest,coins,cells,right,reduced}){
 let salvo={};try{salvo=JSON.parse(localStorage.getItem(KEY)||'{}')||{};}catch{}
 const sessao=criaSessao({salvo,guarda:x=>{try{localStorage.setItem(KEY,JSON.stringify(x));}catch{}}});
 const scene=stage.closest('.park-circus-scene'),ambiente=scene.querySelector('.park-circus-ambient'),roda=stage.querySelector('.kr-wheel'),rolos=stage.querySelector('.park-reels');
 const toca=(...notas)=>{for(const [tipo,...a] of notas)try{fc[tipo](...a);}catch{}};

 // ---------- embalo ----------
 // Luzes no aro: apagadas não aparecem, e o aro fica liso como sempre foi. Acendem de baixo para cima, dos dois lados, até o ponteiro.
 const LUZES=40,RAIO=218.4,luzes=svg('svg',{class:'tr-luzes',viewBox:'-221 -221 442 442','aria-hidden':'true'});
 for(let i=0;i<LUZES;i++){const lado=i%2?1:-1,a=Math.PI-(Math.floor(i/2)+.5)*(Math.PI-.16)/(LUZES/2);const g=svg('g',{}),onde={cx:(lado*RAIO*Math.sin(a)).toFixed(1),cy:(-RAIO*Math.cos(a)).toFixed(1)};g.append(svg('circle',{...onde,r:9.5,fill:'url(#trLuz)'}),svg('circle',{...onde,r:2.9}));luzes.append(g);}
 luzes.insertAdjacentHTML('afterbegin','<defs><radialGradient id="trLuz"><stop offset=".2" stop-color="var(--calor)" stop-opacity=".95"/><stop offset=".55" stop-color="var(--calor)" stop-opacity=".38"/><stop offset="1" stop-color="var(--calor)" stop-opacity="0"/></radialGradient></defs>');
 const lampadas=[...luzes.querySelectorAll('g')];
 roda.append(luzes);
 const halo=document.createElement('div');halo.className='tr-halo';halo.setAttribute('aria-hidden','true');roda.before(halo);
 const ceu=document.createElement('div');ceu.className='tr-ceu';ceu.setAttribute('aria-hidden','true');ceu.append(document.createElement('div'));ambiente.append(ceu);
 const cabe=()=>{ceu.firstChild.style.transform=`scale(${ambiente.clientWidth/863},${ambiente.clientHeight/1823})`;};
 new ResizeObserver(cabe).observe(ambiente);cabe();
 let acesas=-1,noCeu='';
 function fogos(n){
  const lugar=scene.dataset.place||'circus',chave=n<2||reduced()?'':lugar+n;if(chave===noCeu)return;noCeu=chave;
  for(const a of ceu.getAnimations({subtree:true}))a.cancel();ceu.firstChild.replaceChildren();
  if(!chave)return;
  const T=n>2?VOO*.7:VOO,onde=CEU[lugar]||PADRAO;
  onde.slice(0,n).forEach(([x,y],i)=>{
   const r=[58,66,50][i],f=document.createElement('i');f.style.cssText=`left:${x-r}px;top:${y-r}px;width:${2*r}px;height:${2*r}px;background-position:${i*50}% 0`;ceu.firstChild.append(f);
   const abre=700/T;
   f.animate([{opacity:0,transform:'scale(.06)',offset:0},{opacity:1,transform:'scale(.06)',offset:.01,easing:'cubic-bezier(.1,.7,.25,1)'},{opacity:1,transform:'scale(.96)',offset:abre,easing:'ease-in'},{opacity:0,transform:'translateY(7px) scale(1)',offset:abre*2.3},{opacity:0,transform:'scale(.06)',offset:1}],
    {duration:T,iterations:Infinity,delay:i*T/n});
  });
 }
 function embalo(){
  const n=sessao.degrau(),quantas=Math.round(sessao.calor()*LUZES/2)*2;
  stage.dataset.embalo=n;fogos(n);
  if(window.KingRico?.tom)window.KingRico.tom.sorri=n>1;
  if(quantas===acesas)return;
  lampadas.forEach((c,i)=>{const liga=i<quantas;if(liga===c.classList.contains('acesa'))return;c.classList.toggle('acesa',liga);if(liga&&acesas>=0&&!reduced())c.animate([{scale:.2},{scale:2.4,offset:.4},{scale:1}],{duration:460,delay:Math.max(0,i-acesas)*28,fill:'backwards',easing:'ease-out'});});
  acesas=quantas;
 }
 // O tempo parado também apaga luzes, bem devagar; e o lugar pode ter mudado.
 const relogio=setInterval(()=>{if(!document.hidden)embalo();},1500);addEventListener('pagehide',()=>clearInterval(relogio),{once:true});

 // ---------- volta ----------
 let saiu=0;
 document.addEventListener('visibilitychange',()=>{
  if(document.hidden){saiu=Date.now();return;}
  if(saiu&&sessao.volta(Date.now()-saiu)&&!fc.cloudBusy())setTimeout(()=>{if(!fc.cloudBusy()&&!document.hidden)fc.kingSet('wave');},500);
  saiu=0;embalo();
 });

 // ---------- suspense ----------
 // O giro já foi confirmado; daqui sai só como a última fita vai chegar. Ela para sempre na peça que a carteira mandou.
 let agora=null,riscos=null,estilo='',crescidas=[];
 function gira(grade){
  limpa();agora=sessao.gira(grade);
  if(agora&&estilo)agora.estilo=estilo;estilo='';
  if(agora)stage.dataset.suspense=agora.estilo;
  return agora;
 }
 const parada=()=>agora.estilo==='pulsa'||agora.estilo==='lupa'?'big':'soft';
 // 300 a 500 ms a mais no ritmo rápido; nos outros, na mesma proporção.
 const tempos=()=>{const ms=agora.extra*sessao.ritmo().giro/.6;return {S2:ms,H:ms*.35,L:ms*.65};};
 const SOM={
  estrelas(){fc.sfxAntic();},
  traco(){toca(...[392,523.25,659.25,784,1046.5].map((f,i)=>['bell',f,.34,.05+i*.008,i*.11]));},
  pulsa(){toca(['tone',92,.16,'sine',.16],['tone',74,.2,'sine',.13,.15],['tone',92,.16,'sine',.18,.46],['tone',74,.2,'sine',.15,.61]);fc.hap?.('tease');},
  lupa(){toca(...[261.63,311.13,369.99,440,523.25,622.25].map((f,i)=>['pluck',f,.055+i*.006,.3,i*.1]));}
 };
 function suspense(){
  if(!agora)return fc.sfxAntic();
  try{SOM[agora.estilo]();}catch{}
  const pecas=[...new Set(agora.pares.flatMap(p=>p.casas.slice(0,2)))];
  if(agora.estilo==='traco'){
   // Um risco de luz sai do par e aponta a casa que falta, na linha ou na diagonal.
   const caixa=rolos.getBoundingClientRect(),meio=i=>{const r=cells[i].getBoundingClientRect();return [(r.x+r.width/2-caixa.x)/caixa.width*1000,(r.y+r.height/2-caixa.y)/caixa.height*1000];};
   riscos=svg('svg',{class:'tr-riscos',viewBox:'0 0 1000 1000',preserveAspectRatio:'none','aria-hidden':'true'});
   for(const p of agora.pares){const [a,b]=[meio(p.casas[0]),meio(p.casas[2])];for(const camada of ['fora','dentro']){const l=svg('line',{x1:a[0],y1:a[1],x2:b[0],y2:b[1],class:camada+(p.vilao?' vilao':''),pathLength:1,'vector-effect':'non-scaling-stroke'});riscos.append(l);
    if(!reduced())l.animate([{strokeDasharray:'0 1.2'},{strokeDasharray:'1 1.2'}],{duration:380,easing:'ease-out'});}}
   rolos.prepend(riscos);
  }
  if(reduced())return;
  // Nos cantos a peça cresce menos, para continuar dentro do círculo (V-63).
  // O tamanho da peça é da folha de estilo e não se deixa animar (scale !important): o movimento vai por cima, em transform.
  const cresce=i=>[0,2,6,8].includes(i)?1.05:1.12,anda=(i,quadros,o)=>cells[i].firstElementChild?.animate(quadros.map(([k,offset])=>({transform:`scale(${k})`,...(offset&&{offset})})),o);
  if(agora.estilo==='pulsa')for(const i of pecas)anda(i,[[1],[cresce(i),.3],[.95,.55],[1]],{duration:460,iterations:2,easing:'ease-out'});
  // Lupa: os pares crescem, as outras peças já paradas recuam, e tudo fica assim até a última fita parar.
  if(agora.estilo==='lupa')crescidas=[0,1,3,4,6,7].map(i=>{const e=pecas.includes(i)?cresce(i):.8;return [i,e,anda(i,[[1],[e]],{duration:520,easing:'cubic-bezier(.3,1.2,.5,1)',fill:'forwards'})];});
 }
 function limpa(){delete stage.dataset.suspense;for(const [i,e,a] of crescidas)if(a){a.cancel();cells[i].firstElementChild.animate([{transform:`scale(${e})`},{transform:'scale(1)'}],{duration:180,easing:'ease-out'});}crescidas=[];if(riscos){const r=riscos;riscos=null;r.classList.add('sai');setTimeout(()=>r.remove(),240);}agora=null;}

 // ---------- tamanho da festa ----------
 let rodada=null,atual='nada';
 // O que o giro custou de verdade: 5 apostas no Garantido. No giro grátis, que não custa nada, a medida é a aposta.
 const custo=()=>{const r=fc._cloudSpin,c=Math.round((r?.balanceBefore-r?.balanceDebited)*100)/100;return c>0?c:fc.bet();};
 const volta=document.createElement('span');volta.className='tr-devolveu';volta.setAttribute('aria-hidden','true');volta.innerHTML=`<svg viewBox="0 0 174 56">${['','cheio'].map(c=>`<path class="${c}" d="M87 49.5H28A21.5 21.5 0 0 1 28 6.5H146A21.5 21.5 0 0 1 146 49.5Z" pathLength="100"/>`).join('')}</svg>`;factor.append(volta);
 function total(units,pago,multiplicou,mega){
  const n=atual=nivel(units/100,pago);stage.dataset.festa=n;
  if(n==='minima'){calada();toca(['pluck',392,.035,.2]);return n;}
  if(n==='parte'){
   // Devolveu parte: a luz contorna o visor só até onde o dinheiro voltou. Duas notas calmas, sem clarão, sem fogos e sem tremor.
   calada();toca(['bell',523.25,.5,.05],['bell',659.25,.6,.045,.16]);fc.hap?.('tap');
   const parte=Math.min(99,units/pago);volta.style.setProperty('--parte',parte);
   volta.querySelector('.cheio').animate([{strokeDasharray:'0 100'},{strokeDasharray:`${parte} 100`}],{duration:reduced()?1:620,easing:'ease-out'});
   return n;
  }
  strike(multiplicou);
  if(n==='maior'){
   setTimeout(()=>{lamps();fc._zoom?.pousa();},230);sunburst(1300);
   toca(...[784,1046.5,1318.5].map((f,i)=>['bell',f,.5,.06,.12+i*.09]));
  }
  if(n==='maxima'){
   // MEGA e MAX já soltaram fogos no estouro: aqui não se repete a chuva por cima dela.
   sunburst(2500);if(!mega)fest(cells[4],1);
   for(const at of [460,960])setTimeout(()=>{lamps();fc._zoom?.pousa();},at);
   toca(...[523.25,659.25,784,1046.5,1318.5,1568].map((f,i)=>['bell',f,.7,.075,.1+i*.1]));
  }
  return n;
 }
 // Fim das trincas: devolve a pausa antes de as moedas saírem, para a festa maior ser vista.
 function fecha(won){rodada=won;return won.steps?{maior:260,maxima:900}[atual]||0:0;}
 const grande=(ganho,aposta)=>nivel(ganho,rodada?.custo||aposta)==='maxima';
 const quieta=()=>atual==='parte'||atual==='minima';
 function rei(ganho,aposta,especial){
  const f=sessao.acaba({ganho,custo:rodada?.custo||aposta,especial:especial||!!rodada?.steps&&!ganho});
  if(window.KingRico?.tom)window.KingRico.tom.forca=f.forca;
  rodada=null;embalo();return f.humor;
 }
 function comeca(){atual='nada';rodada=null;delete stage.dataset.festa;}

 // ---------- ritmo ----------
 const usa=nome=>{sessao.troca(nome);fc.setState({turbo:sessao.ritmo().turbo});};
 usa(sessao.nomeRitmo());
 globalThis.KingRicoRitmo={nomes:Object.values(RITMOS).map(r=>r.nome),valor:()=>Object.keys(RITMOS).indexOf(sessao.nomeRitmo()),muda(i){usa(Object.keys(RITMOS)[i]);try{fc.sfxClick();}catch{}}};
 fc._sessao=sessao;embalo();

 // Aba Escolhas: ver cada festa, suspense e embalo sem esperar a sorte. A festa mostrada aqui não paga nem gasta moeda.
 const demo={
  festa(n){const pago=100;comeca();const u={parte:6000,normal:15000,maior:45000,maxima:150000}[n];fc._mostraTotal(u);total(u,pago,false,false);fc.kingSet({parte:'pisca',normal:'happy',maior:'cheer',maxima:'dance'}[n]);
   setTimeout(()=>{if(fc.cloudBusy())return;comeca();fc._mostraTotal(0);fc.kingSet('idle');},n==='maxima'?3600:2200);},
  suspense(n){estilo=n;globalThis.KingRicoForce={grid:[6,6,2,8,8,0,10,2,6]};fc.spin();},
  embalo(v){sessao.poe(v);embalo();}
 };
 return fc._festa={gira,parada,tempos,suspense,limpa,total,fecha,custo,grande,quieta,rei,comeca,demo};
}
