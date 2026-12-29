// TESTE · o que a tela faz com o contexto da sessão (dono, 27/12): festa do tamanho do prêmio, quatro jeitos de suspense, embalo no céu e no King, e o King reagindo à sequência.
// As contas estão em sessao.mjs. Aqui só se desenha e se toca som: nada mexe em giro, prêmio ou saldo.
import {criaSessao,nivel,humor,RITMOS,PARCIAIS} from './sessao.mjs';
const KEY='kingRico.teste.slotNaRoleta.sessao';
const NS='http://www.w3.org/2000/svg';
const svg=(nome,attrs)=>{const n=document.createElementNS(NS,nome);for(const [k,v] of Object.entries(attrs))n.setAttribute(k,v);return n;};

// Céu livre de cada lugar, no quadro da arte (863 × 1823): entre a carteira e a engrenagem, fora dos monumentos. O circo, Nova York e Dubai já têm fogos próprios; os daqui somam.
const CEU={egypt:[[428,92],[508,64],[452,150]],paris:[[430,80],[540,52],[520,146]],'new-york':[[430,120],[590,150],[560,60]],fuji:[[430,78],[540,54],[492,146]],'taj-mahal':[[640,60],[592,120],[664,150]],
 london:[[430,84],[538,56],[588,128]],'great-wall':[[430,84],[520,58],[566,120]],moscow:[[516,66],[626,92],[572,40]],dubai:[[430,80],[540,52],[526,146]],space:[[452,60],[640,56],[546,44]],circus:[[430,70],[520,110],[560,46]]},PADRAO=[[430,80],[548,56],[640,116]];
const VOO=6400;                                         // uma volta dos fogos; no degrau 3 ela é mais curta e tem as três flores

export function installFesta(fc,{stage,strike,calada,lamps,sunburst,fest,coins,cells,right,reduced}){
 let salvo={};try{salvo=JSON.parse(localStorage.getItem(KEY)||'{}')||{};}catch{}
 const sessao=criaSessao({salvo,guarda:x=>{try{localStorage.setItem(KEY,JSON.stringify(x));}catch{}}});
 const scene=stage.closest('.park-circus-scene'),ambiente=scene.querySelector('.park-circus-ambient'),rolos=stage.querySelector('.park-reels');
 const toca=(...notas)=>{for(const [tipo,...a] of notas)try{fc[tipo](...a);}catch{}};

 // ---------- embalo ----------
 const ceu=document.createElement('div');ceu.className='tr-ceu';ceu.setAttribute('aria-hidden','true');ceu.append(document.createElement('div'));ambiente.append(ceu);
 const cabe=()=>{ceu.firstChild.style.transform=`scale(${ambiente.clientWidth/863},${ambiente.clientHeight/1823})`;};
 new ResizeObserver(cabe).observe(ambiente);cabe();
 let noCeu='';
 const flor=(x,y,r,cor)=>{const f=document.createElement('i');f.style.cssText=`left:${x-r}px;top:${y-r}px;width:${2*r}px;height:${2*r}px;background-position:${cor*50}% 0`;ceu.firstChild.append(f);return f;};
 // Salva: os mesmos fogos do céu, uma vez só e na hora do prêmio ou da chegada.
 function salva(n){
  if(!n||reduced()||document.hidden)return;
  (CEU[scene.dataset.place||'circus']||PADRAO).slice(0,n).forEach(([x,y],i)=>{
   const f=flor(x+(i%2?-20:20),y+16,[80,88,70][i],(i+1)%3);
   f.animate([{opacity:0,transform:'scale(.06)'},{opacity:1,transform:'scale(.06)',offset:.02,easing:'cubic-bezier(.1,.7,.25,1)'},{opacity:1,transform:'scale(1)',offset:.42,easing:'ease-in'},{opacity:0,transform:'translateY(9px) scale(1.04)'}],{duration:1500,delay:i*170,fill:'both'}).finished.catch(()=>{}).then(()=>f.remove());
  });
 }
 function fogos(n){
  const lugar=scene.dataset.place||'circus',chave=!n||reduced()?'':lugar+n;if(chave===noCeu)return;noCeu=chave;
  for(const a of ceu.getAnimations({subtree:true}))a.cancel();ceu.firstChild.replaceChildren();
  if(!chave)return;
  const T=n>2?VOO*.7:VOO,onde=CEU[lugar]||PADRAO;
  onde.slice(0,n).forEach(([x,y],i)=>{
   const f=flor(x,y,[58,66,50][i],i);
   const abre=700/T;
   f.animate([{opacity:0,transform:'scale(.06)',offset:0},{opacity:1,transform:'scale(.06)',offset:.01,easing:'cubic-bezier(.1,.7,.25,1)'},{opacity:1,transform:'scale(.96)',offset:abre,easing:'ease-in'},{opacity:0,transform:'translateY(7px) scale(1)',offset:abre*2.3},{opacity:0,transform:'scale(.06)',offset:1}],
    {duration:T,iterations:Infinity,delay:i*T/n});
  });
 }
 function embalo(){
  const n=sessao.degrau();
  // Quem acabou de chegar encontra pelo menos um fogo no céu, mesmo com o embalo frio.
  stage.dataset.embalo=n;fogos(Math.max(n,sessao.chegando()?1:0));
  if(window.KingRico?.tom)window.KingRico.tom.sorri=n>1;
 }
 // O tempo parado também baixa o embalo, bem devagar; e o lugar pode ter mudado.
 const relogio=setInterval(()=>{if(document.hidden)return;embalo();convida();},1000);addEventListener('pagehide',()=>clearInterval(relogio),{once:true});

 // ---------- volta ----------
 let saiu=0;
 document.addEventListener('visibilitychange',()=>{
  if(document.hidden){saiu=Date.now();return;}
  if(saiu&&sessao.volta(Date.now()-saiu))recebe();
  saiu=0;embalo();
 });
 // Boas-vindas: o King acena e o céu solta uma salva, assim que a tela estiver livre. Vale ao voltar de outra tela e ao abrir o jogo, depois do presente do dia. Quem já saiu girando não espera por elas.
 // As folhas de luz já ficam decodificadas: sem isto a primeira vitória saía sem luz.
 for(const luz of ['/assets/scenes/roda-luz-ouro.webp','/assets/scenes/roda-luz-rubi.webp','/assets/scenes/roda-luz-numero.webp']){const i=new Image();i.src=new URL(luz,document.baseURI);i.decode?.().catch(()=>{});}
 let recebendo=0;
 function recebe(){
  clearInterval(recebendo);let livre=0,tenta=0;
  recebendo=setInterval(()=>{
   if(ocupado()||tenta++>600)return clearInterval(recebendo);
   if(document.hidden||document.getElementById('kr-boot-screen')||!aVista()){livre=0;return;}
   if(++livre<4)return;
   clearInterval(recebendo);fc.kingSet('wave');salva(3);toca(['pluck',523.25,.03,.3],['pluck',659.25,.03,.3,.12],['pluck',783.99,.035,.4,.24]);parou=Date.now();convites=0;
  },300);
 }

 // ---------- tela parada ----------
 // Medido em 27/12: dois segundos depois do giro, a slot, a roda e os botões ficavam totalmente parados. Depois de três segundos sem jogar, as nove peças fazem uma onda leve; repete a cada oito, quatro vezes, e para.
 let parou=Date.now(),convites=0;
 const ocupado=()=>fc.cloudBusy()||fc.state.spinning||fc.state.auto||fc.state.queued||fc.isCeleb();
 // Menu, passaporte, presente ou aba Escolhas por cima da slot: nada se mexe atrás deles.
 const aVista=()=>{const r=cells[4].getBoundingClientRect(),n=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!n&&stage.contains(n);};
 function onda(k,ms){
  if(reduced())return;
  cells.forEach((c,i)=>{const e=1+([0,2,6,8].includes(i)?.45:1)*k;c.firstElementChild?.animate([{transform:'scale(1)'},{transform:`scale(${e})`,offset:.4},{transform:`scale(${1-k*.2})`,offset:.75},{transform:'scale(1)'}],{duration:ms,delay:(i%3)*85+Math.floor(i/3)*45,easing:'ease-in-out'});});
 }
 // As doze casas da roda brilham em sequência, do sorteado para os dois lados. Só com embalo: uma volta quando está quente, duas no topo (V-67: a diferença entre embalo baixo e alto mal aparecia na roda).
 const numeros=[...stage.querySelectorAll('.park-wheel>span')];
 function ola(voltas){
  if(reduced()||!numeros.length)return;
  const daqui=Math.max(0,numeros.findIndex(n=>n.classList.contains('is-drawn')));
  for(let k=0;k<voltas;k++)for(let j=1;j<=6;j++)for(const i of new Set([(daqui+j)%12,(daqui-j+12)%12]))
   numeros[i]?.animate([{transform:'scale(1)'},{transform:'scale(1.22)',offset:.4},{transform:'scale(.96)',offset:.75},{transform:'scale(1)'}],{duration:300,delay:120+k*430+j*52,easing:'ease-in-out'});
 }
 function convida(){
  if(ocupado()){parou=Date.now();convites=0;return;}
  if(convites>3||Date.now()-parou<(convites?8000:3000)||!aVista())return;
  convites++;parou=Date.now();onda(.075,560);
 }

 // ---------- suspense ----------
 // O giro já foi confirmado; daqui sai só como a última fita vai chegar. Ela para sempre na peça que a carteira mandou.
 let agora=null,riscos=null,estilo='',crescidas=[],partes=0;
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
  fc._zoom?.suspense(true);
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
 function limpa(){delete stage.dataset.suspense;fc._zoom?.suspense(false);for(const [i,e,a] of crescidas)if(a){a.cancel();cells[i].firstElementChild.animate([{transform:`scale(${e})`},{transform:'scale(1)'}],{duration:180,easing:'ease-out'});}crescidas=[];if(riscos){const r=riscos;riscos=null;r.classList.add('sai');setTimeout(()=>r.remove(),240);}agora=null;}

 // ---------- tamanho da festa ----------
 // O visor volta à cor neutra quando a rodada acaba, e no retorno parcial isso levava menos de um segundo. Aqui a cor fica o tempo pedido; o próximo giro apaga na hora.
 function segura(n,ms){
  const visor=stage.querySelector('.kr-factor'),vale=()=>stage.dataset.festa===n,acende=()=>{if(vale())visor.toggleAttribute('data-win',true);else o.disconnect();},o=new MutationObserver(acende);
  o.observe(visor,{attributes:true,attributeFilter:['data-win']});acende();
  setTimeout(()=>{o.disconnect();if(vale()&&!fc.cloudBusy()&&!fc.isCeleb())visor.removeAttribute('data-win');},ms);
 }
 let rodada=null,atual='nada',v=0;
 // O que o giro custou de verdade: 5 apostas no Garantido. No giro grátis, que não custa nada, a medida é a aposta.
 const custo=()=>{const r=fc._cloudSpin,c=Math.round((r?.balanceBefore-r?.balanceDebited)*100)/100;return c>0?c:fc.bet();};
 function total(units,pago,multiplicou,mega){
  const n=atual=nivel(units/100,pago);stage.dataset.festa=n;v=sessao.vigor();
  if(n==='minima'){calada();toca(['pluck',392,.035,.2]);return n;}
  if(n==='parte'){
   // Devolveu parte: o visor fica azul em vez de rosa, poucas moedas e duas notas calmas, sem clarão e sem fogos. O King responde de três jeitos (sessao.mjs), e as notas também mudam.
   const [a,b]=[[523.25,659.25],[659.25,783.99],[587.33,523.25]][partes++%3];
   calada();toca(['bell',a,.5,.05],['bell',b,.6,.045,.16]);fc.hap?.('tap');segura('parte',1900);
   return n;
  }
  // Com embalo, a mesma festa fica mais viva: King mais animado, mais moedas, peças em onda e fogos que respondem na hora. Sem embalo ela é a de sempre, nunca menor.
  fc._vigor=v;strike(multiplicou);
  if(v>.15){onda(.05+.07*v,420);ola(v>.75?2:1);salva(Math.ceil(v*3));if(n==='normal')toca(...[1046.5,1318.5,1568].slice(0,Math.ceil(v*3)).map((f,i)=>['bell',f,.4,.035+.015*v,.16+i*.08]));}
  if(n==='maior'){
   setTimeout(()=>{lamps();fc._zoom?.pousa();},230);sunburst(1300+500*v);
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
 function fecha(won){rodada=won;return won.steps?{maior:260+200*v,maxima:900}[atual]||0:0;}
 const grande=(ganho,aposta)=>nivel(ganho,rodada?.custo||aposta)==='maxima';
 const quieta=()=>atual==='parte'||atual==='minima';
 // Quantas moedas voam até a carteira, sobre o de sempre. O valor pago é o mesmo.
 const moedas=()=>quieta()?.6:1+.6*v;
 function rei(ganho,aposta,especial){
  const f=sessao.acaba({ganho,custo:rodada?.custo||aposta,especial:especial||!!rodada?.steps&&!ganho});
  if(window.KingRico?.tom)window.KingRico.tom.forca=f.forca;
  rodada=null;embalo();return f.humor;
 }
 function comeca(){atual='nada';rodada=null;v=fc._vigor=0;clearInterval(recebendo);delete stage.dataset.festa;}

 // ---------- ritmo ----------
 const usa=nome=>{sessao.troca(nome);fc.setState({turbo:sessao.ritmo().turbo});};
 usa(sessao.nomeRitmo());
 globalThis.KingRicoRitmo={nomes:Object.values(RITMOS).map(r=>r.nome),valor:()=>Object.keys(RITMOS).indexOf(sessao.nomeRitmo()),muda(i){usa(Object.keys(RITMOS)[i]);try{fc.sfxClick();}catch{}}};
 fc._sessao=sessao;embalo();recebe();

 // Aba Escolhas: ver cada festa, suspense e embalo sem esperar a sorte. A festa mostrada aqui não paga nem gasta moeda.
 const demo={
  festa(n){const pago=100;comeca();const u={parte:6000,normal:15000,maior:45000,maxima:150000}[n];fc._mostraTotal(u);total(u,pago,false,false);fc.kingSet(n==='parte'?Object.keys(PARCIAIS)[partes%3]:humor(n,false,0,1,{v}));
   // Sem rodada em curso o visor volta sozinho à cor neutra; enquanto a festa é mostrada aqui, ele fica aceso.
   segura(n,n==='maxima'?3600:2200);
   setTimeout(()=>{if(fc.cloudBusy())return;comeca();fc._mostraTotal(0);fc.kingSet('idle');},n==='maxima'?3600:2200);},
  suspense(n){estilo=n;globalThis.KingRicoForce={grid:[6,6,2,8,8,0,10,2,6]};fc.spin();},
  embalo(v){sessao.poe(v);embalo();},
  volta(){sessao.volta(Infinity);embalo();recebe();}
 };
 return fc._festa={gira,parada,tempos,suspense,limpa,total,fecha,custo,grande,quieta,moedas,rei,comeca,demo};
}
