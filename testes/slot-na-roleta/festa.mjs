// TESTE · o que a tela faz com o contexto da sessão (dono, 27/12): festa do tamanho do prêmio, quatro jeitos de suspense, embalo no céu e no King, e o King reagindo à sequência.
// As contas estão em sessao.mjs. Aqui só se desenha e se toca som: nada mexe em giro, prêmio ou saldo.
import {criaSessao,nivel,humor,RITMOS,PARCIAIS,PARADO,QUENTE} from './sessao.mjs';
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
  // O King sorri com o embalo quente e com quem acabou de chegar; no topo ele ginga entre um giro e outro.
  const tom=window.KingRico?.tom;if(tom){tom.sorri=n>1||sessao.chegando();tom.ginga=n>2&&vez<PAUSAS.length?1:0;}
 }
 // O tempo parado também baixa o embalo, bem devagar; e o lugar pode ter mudado.
 const relogio=setInterval(()=>{if(!document.hidden)embalo();},1000),olho=setInterval(()=>{if(!document.hidden)convida();},200);
 addEventListener('pagehide',()=>{clearInterval(relogio);clearInterval(olho);},{once:true});

 // ---------- volta ----------
 let saiu=0;
 document.addEventListener('visibilitychange',()=>{
  if(document.hidden){saiu=Date.now();return;}
  if(saiu&&sessao.volta(Date.now()-saiu))recebe();
  saiu=0;mexeu=Date.now();embalo();
 });
 // Três minutos sem tocar em nada, com o jogo aberto, também é volta: o primeiro toque já é recebido.
 document.addEventListener('pointerdown',()=>{if(!ocupado()&&Date.now()-mexeu>PARADO&&sessao.volta(Infinity)){embalo();recebe();}mexeu=Date.now();},{passive:true});
 // Boas-vindas: o King acena, as peças fazem uma onda, o céu solta uma salva e ele chama com um pulinho, assim que a tela estiver livre. Vale ao voltar de outra tela e ao abrir o jogo, depois do presente do dia. Quem já saiu girando não espera por elas.
 // As folhas de luz já ficam decodificadas: sem isto a primeira vitória saía sem luz.
 for(const luz of ['/assets/scenes/roda-luz-ouro.webp','/assets/scenes/roda-luz-rubi.webp','/assets/scenes/roda-luz-numero.webp']){const i=new Image();i.src=new URL(luz,document.baseURI);i.decode?.().catch(()=>{});}
 let recebendo=0;
 function recebe(){
  clearInterval(recebendo);let livre=0,tenta=0;
  recebendo=setInterval(()=>{
   if(ocupado()||tenta++>600)return clearInterval(recebendo);
   if(document.hidden||document.getElementById('kr-boot-screen')||!aVista()){livre=0;return;}
   if(++livre<4)return;
   clearInterval(recebendo);fc.kingSet('wave');salva(3);onda(.09,560);toca(['pluck',523.25,.03,.3],['pluck',659.25,.03,.3,.12],['pluck',783.99,.035,.4,.24]);parou=Date.now()+1300;vez=0;
   setTimeout(()=>{if(!ocupado())gesto('anima');},1300);
  },300);
 }

 // ---------- tela parada ----------
 // Dono, 29/12: "faça a onda nas peças começar mais cedo e adicione pequenas reações do King no intervalo entre os giros". Um segundo depois do giro as peças fazem uma onda leve; daí em diante King e peças se alternam,
 // cada vez mais espaçados, e depois de um minuto tudo descansa. No automático, com menu aberto ou durante o giro, nada disso acontece.
 const PAUSAS=[1000,1900,2500,2900,3500,4200,5200,6400,8000,10000],GESTOS=['assente','pisca','espera','olha'],VIVOS=['anima','olha','torce','pisca'];
 let parou=Date.now(),mexeu=Date.now(),vez=0,gestos=0,rumo=0;
 const ocupado=()=>fc.cloudBusy()||fc.state.spinning||fc.state.auto||fc.state.queued||fc.isCeleb();
 // Menu, passaporte, presente ou aba Escolhas por cima da slot: nada se mexe atrás deles.
 const aVista=()=>{const r=cells[4].getBoundingClientRect(),n=document.elementFromPoint(r.x+r.width/2,r.y+r.height/2);return !!n&&stage.contains(n);};
 // Direto no King: a tela do jogo não precisa se refazer por causa de um gesto. Quando ele acaba, o King volta sozinho ao repouso.
 const gesto=nome=>{if(!reduced())window.KingRico?.play(nome);};
 // Três rumos, um de cada vez: da esquerda para a direita, do meio para fora e de cima para baixo.
 const RUMOS=[i=>(i%3)*85+Math.floor(i/3)*45,i=>Math.hypot(i%3-1,Math.floor(i/3)-1)*130,i=>Math.floor(i/3)*110+(2-i%3)*40];
 function onda(k,ms){
  if(reduced())return;
  const atraso=RUMOS[rumo++%3];
  cells.forEach((c,i)=>{const e=1+([0,2,6,8].includes(i)?.45:1)*k;c.firstElementChild?.animate([{transform:'scale(1)'},{transform:`scale(${e})`,offset:.4},{transform:`scale(${1-k*.2})`,offset:.75},{transform:'scale(1)'}],{duration:ms,delay:atraso(i),easing:'ease-in-out'});});
 }
 function convida(){
  if(ocupado()){parou=mexeu=Date.now();vez=0;return;}
  if(vez>=PAUSAS.length||Date.now()-parou<PAUSAS[vez]||!aVista())return;
  parou=Date.now();
  if(vez++%2===0)return onda(vez>1?.075:.09,560);
  // Com o embalo quente ou para quem acabou de chegar, os gestos são os mais animados. O mesmo gesto nunca vem duas vezes seguidas.
  const lista=sessao.degrau()>1||sessao.chegando()?VIVOS:GESTOS;if(lista[gestos%4]===fc.state.kingMood)gestos++;
  gesto(lista[gestos++%4]);
 }

 // ---------- suspense ----------
 // O giro já foi confirmado; daqui sai só como a última fita vai chegar. Ela para sempre na peça que a carteira mandou.
 // Quatro jeitos que se distinguem de relance, mesmo no ritmo rápido (dono, 29/12: "deixe a diferença entre os estilos mais legível"). Cada um tem o próprio desenho, som e câmera (roda.css):
 //   estrelas  estrelas saltam do par e sobem pela última fita, toda em ouro; a slot avança macia
 //   traço     um risco sai do par e fecha um anel de mira na casa que falta; a slot avança de uma vez, junto com o anel
 //   pulsa     o par bate como coração, com um anel rosa a cada batida e a última fita no mesmo compasso; a slot sobe um degrau por batida
 //   lupa      o par cresce, o resto encolhe e a slot vem devagar até a última fita parar, no maior avanço dos quatro
 let agora=null,camada=null,estilo='',crescidas=[],partes=0,batidas=[];
 function gira(grade){
  limpa();agora=sessao.gira(grade);
  if(agora&&estilo)agora.estilo=estilo;estilo='';
  if(agora)stage.dataset.suspense=agora.estilo;
  return agora;
 }
 const parada=()=>agora.estilo==='pulsa'||agora.estilo==='lupa'?'big':'soft';
 // 300 a 500 ms a mais no ritmo rápido; nos outros, na mesma proporção.
 const tempos=()=>{const ms=agora.extra*sessao.ritmo().giro/.6;return {S2:ms,H:ms*.35,L:ms*.65};};
 const BATE=330;
 const SOM={
  estrelas(){fc.sfxAntic();},
  traco(){toca(...[392,523.25,659.25,784].map((f,i)=>['bell',f,.3,.05+i*.008,i*.07]),['bell',1046.5,.5,.09,.3]);},
  pulsa(){batidas.forEach((_,i)=>toca(['tone',92,.15,'sine',.17,i*BATE/1e3],['tone',70,.18,'sine',.14,i*BATE/1e3+.12]));fc.hap?.('tease');},
  lupa(){toca(...[261.63,311.13,369.99,440,523.25,622.25].map((f,i)=>['pluck',f,.055+i*.006,.3,i*.1]));}
 };
 function suspense(){
  if(!agora)return fc.sfxAntic();
  const {estilo:qual,pares:lista}=agora,pecas=[...new Set(lista.flatMap(p=>p.casas.slice(0,2)))],dura=sessao.ritmo().passo+tempos().S2;
  // Quantas batidas cabem até a última fita parar: duas no ritmo rápido, mais nos outros.
  batidas=qual==='pulsa'?Array.from({length:Math.max(2,Math.floor(dura/BATE))},(_,i)=>setTimeout(()=>{stage.dataset.trBatida=i+1;},i*BATE)):[];
  stage.style.setProperty('--tr-dura',Math.round(dura)+'ms');fc._zoom?.suspense(true);
  try{SOM[qual]();}catch{}
  // Centro e meia largura de cada casa, no quadro das fitas.
  const caixa=rolos.getBoundingClientRect(),casa=i=>{const r=cells[i].getBoundingClientRect();return [(r.x+r.width/2-caixa.x)/caixa.width*100,(r.y+r.height/2-caixa.y)/caixa.height*100,r.width/2/caixa.width*100,r.width/2/caixa.height*100];};
  camada=document.createElement('div');camada.className='tr-cena';camada.setAttribute('aria-hidden','true');
  const poe=(classe,[x,y,rx,ry],k)=>{const n=document.createElement('i');n.className=classe;n.style.cssText=`left:${x-rx*k}%;top:${y-ry*k}%;width:${2*rx*k}%;height:${2*ry*k}%`;camada.append(n);return n;};
  // A última fita acesa: em ouro nas estrelas, em rosa no compasso das batidas. Com vilão no par ela já vem em vermelho.
  if((qual==='estrelas'||qual==='pulsa')&&!lista.some(p=>p.vilao)){const n=document.createElement('i');n.className='tr-coluna'+(qual==='pulsa'?' rosa':'');camada.append(n);}
  if(qual==='traco'){
   // Um risco de luz sai do par, na linha ou na diagonal, e fecha o anel na casa que falta.
   const riscos=svg('svg',{class:'tr-riscos',viewBox:'0 0 1000 1000',preserveAspectRatio:'none'});camada.append(riscos);
   for(const p of lista){const a=casa(p.casas[0]),b=casa(p.casas[2]);for(const parte of ['fora','dentro']){const l=svg('line',{x1:a[0]*10,y1:a[1]*10,x2:b[0]*10,y2:b[1]*10,class:parte+(p.vilao?' vilao':''),pathLength:1,'vector-effect':'non-scaling-stroke'});riscos.append(l);
    if(!reduced())l.animate([{strokeDasharray:'0 1.2'},{strokeDasharray:'1 1.2'}],{duration:240,easing:'ease-out'});}}
   for(const alvo of new Set(lista.map(p=>p.casas[2]))){const m=poe('tr-mira'+(lista.some(p=>p.vilao&&p.casas[2]===alvo)?' vilao':''),casa(alvo),.82);
    if(!reduced())m.animate([{opacity:0,transform:'scale(1.9)'},{opacity:1,transform:'scale(.9)',offset:.6},{opacity:1,transform:'scale(1)'}],{duration:260,delay:190,easing:'ease-out',fill:'backwards'});}
  }
  rolos.prepend(camada);
  if(reduced())return;
  // Nos cantos a peça cresce menos, para continuar dentro do círculo (V-63).
  // O tamanho da peça é da folha de estilo e não se deixa animar (scale !important): o movimento vai por cima, em transform.
  const canto=i=>[0,2,6,8].includes(i),anda=(i,quadros,o)=>cells[i].firstElementChild?.animate(quadros.map(([k,offset])=>({transform:`scale(${k})`,...(offset&&{offset})})),o);
  if(qual==='estrelas'){
   pecas.forEach((i,n)=>{const [x,y,rx,ry]=casa(i);for(let k=0;k<4;k++){const a=(k*90+45+n*25)*Math.PI/180,e=poe('tr-estrela',[x+rx*.72*Math.cos(a),y+ry*.72*Math.sin(a),rx,ry],.42);
    e.animate([{opacity:0,transform:'scale(.1) rotate(-50deg)'},{opacity:1,transform:'scale(1.1) rotate(0deg)',offset:.4},{opacity:0,transform:'scale(.2) rotate(50deg)'}],{duration:460,delay:k*75+n*30,easing:'ease-in-out',fill:'both'});}});
   // E sobem pela última fita, por trás das peças, uma de cada lado.
   const [x,y,rx,ry]=casa(5),sobe=caixa.height*ry/100*2;
   for(let k=0;k<8;k++)poe('tr-estrela',[x+rx*[-.98,.92,-.5,1.02,-.94,.6,-1.04,.96][k],y+ry*2.6,rx,ry],[.4,.5,.34,.42,.48,.36,.42,.5][k]).animate([{opacity:0,transform:'translateY(0) rotate(0deg)'},{opacity:1,offset:.12},{opacity:1,offset:.85},{opacity:0,transform:`translateY(${-sobe*2.7}px) rotate(${k%2?150:-150}deg)`}],{duration:720,delay:k*95,iterations:Math.ceil(dura/760)+1,easing:'linear',fill:'both'});
  }
  if(qual==='pulsa')for(const i of pecas){
   anda(i,[[1],[canto(i)?1.08:1.18,.28],[.95,.62],[1]],{duration:BATE,iterations:batidas.length,easing:'ease-out'});
   poe('tr-pulso'+(lista.some(p=>p.vilao&&p.casas.includes(i))?' vilao':''),casa(i),.8).animate([{opacity:0,transform:'scale(.72)'},{opacity:1,transform:'scale(.95)',offset:.2},{opacity:0,transform:'scale(1.42)'}],{duration:BATE,iterations:batidas.length,easing:'ease-out',fill:'both'});
  }
  // Lupa: os pares crescem, as outras peças já paradas recuam, e tudo fica assim até a última fita parar.
  if(qual==='lupa')crescidas=[0,1,3,4,6,7].map(i=>{const e=pecas.includes(i)?canto(i)?1.07:1.17:.7;return [i,e,anda(i,[[1],[e]],{duration:360,easing:'cubic-bezier(.3,1.2,.5,1)',fill:'forwards'})];});
 }
 function limpa(){
  batidas.forEach(clearTimeout);batidas=[];delete stage.dataset.trBatida;delete stage.dataset.suspense;fc._zoom?.suspense(false);
  for(const [i,e,a] of crescidas)if(a){a.cancel();cells[i].firstElementChild.animate([{transform:`scale(${e})`},{transform:'scale(1)'}],{duration:180,easing:'ease-out'});}crescidas=[];
  if(camada){const c=camada;camada=null;c.classList.add('sai');setTimeout(()=>c.remove(),240);}agora=null;
 }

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
  // Com embalo, a mesma festa fica bem mais viva (dono, 29/12: "deixe a diferença entre embalo baixo e alto bem clara, principalmente nas festas de 1× e 3×"). Sem embalo ela é a de sempre, nunca menor.
  //   morno   peças em onda, números da roda pulando atrás da luz, um fogo no céu, mais moedas
  //   quente  duas luzes correndo a roda duas vezes, dois ou três fogos, King um degrau acima, mais alto e com dois pulos inteiros
  //   topo    três luzes na roda, quase o triplo de moedas num jorro mais aberto, luz atrás da roda já no prêmio de 1 aposta, e fogos com chuva de moedas no de 3
  const topo=Math.max(0,(v-.5)*2);
  fc._vigor=v;abre(v);strike(multiplicou);
  if(v>.15){onda(.06+.08*v,420);salva(Math.ceil(v*3));if(n==='normal')toca(...[1046.5,1318.5,1568,2093].slice(0,Math.ceil(v*4)).map((f,i)=>['bell',f,.4,.035+.02*v,.16+i*.075]));}
  if(n==='normal'&&topo>.3){sunburst(800+500*topo);setTimeout(lamps,300);}
  if(n==='maior'){
   setTimeout(()=>{lamps();fc._zoom?.pousa();},230);sunburst(1300+900*v);
   toca(...[784,1046.5,1318.5].map((f,i)=>['bell',f,.5,.06,.12+i*.09]));
   if(topo>.1&&!mega){fest(cells[4],.3+.4*topo);setTimeout(()=>{lamps();salva(3);},620);toca(...[1568,2093].map((f,i)=>['bell',f,.6,.06,.4+i*.09]));}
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
 // Quantas moedas voam até a carteira, sobre o de sempre: até 2,7 vezes no topo (14 viram 38), com teto de 44. O valor pago é o mesmo.
 const TETO=44,moedas=()=>quieta()?.6:(1+1.7*v)*ensaio;
 // Com mais moedas o jorro abre mais, na mesma duração.
 let ensaio=1;
 const jorro=fc._coinPace&&{burst:fc._coinPace.burst,spread:fc._coinPace.spread,reach:fc._coinPace.reach};
 function abre(v){if(jorro)Object.assign(fc._coinPace,{burst:jorro.burst+80*v,spread:jorro.spread+.35*v,reach:jorro.reach+.5*v});}
 function rei(ganho,aposta,especial){
  const f=sessao.acaba({ganho,custo:rodada?.custo||aposta,especial:especial||!!rodada?.steps&&!ganho});
  if(window.KingRico?.tom)Object.assign(window.KingRico.tom,{forca:f.forca,bis:v>=QUENTE});
  rodada=null;embalo();return f.humor;
 }
 function comeca(){atual='nada';rodada=null;v=fc._vigor=0;abre(0);clearInterval(recebendo);delete stage.dataset.festa;}

 // ---------- ritmo ----------
 const usa=nome=>{sessao.troca(nome);fc.setState({turbo:sessao.ritmo().turbo});};
 usa(sessao.nomeRitmo());
 globalThis.KingRicoRitmo={nomes:Object.values(RITMOS).map(r=>r.nome),valor:()=>Object.keys(RITMOS).indexOf(sessao.nomeRitmo()),muda(i){usa(Object.keys(RITMOS)[i]);try{fc.sfxClick();}catch{}}};
 fc._sessao=sessao;embalo();recebe();

 // Aba Escolhas: ver cada festa, suspense e embalo sem esperar a sorte. A festa mostrada aqui não paga nem gasta moeda.
 const demo={
  festa(n){const pago=100;comeca();const u={parte:6000,normal:15000,maior:45000,maxima:150000}[n];fc._mostraTotal(u);total(u,pago,false,false);if(!quieta())fc._voltaDeLuz(v);const h=n==='parte'?Object.keys(PARCIAIS)[partes%3]:humor(n,false,0,1,{v});if(window.KingRico?.tom)Object.assign(window.KingRico.tom,{forca:1+.55*v,bis:v>=QUENTE});fc.kingSet(h);
   // As moedas voam só de mostra: valem zero, e o saldo não se mexe.
   ensaio={parte:1,normal:1,maior:22/14,maxima:32/14}[n];fc.coinFly(0,()=>{});ensaio=1;
   // Sem rodada em curso o visor volta sozinho à cor neutra; enquanto a festa é mostrada aqui, ele fica aceso.
   segura(n,n==='maxima'?3600:2200);
   setTimeout(()=>{if(fc.cloudBusy())return;comeca();fc._mostraTotal(0);fc.kingSet('idle');},n==='maxima'?3600:2200);},
  suspense(n){estilo=n;globalThis.KingRicoForce={grid:[6,6,2,8,8,0,10,2,6]};fc.spin();},
  embalo(v){sessao.poe(v);embalo();},
  volta(){sessao.volta(Infinity);embalo();recebe();}
 };
 return fc._festa={gira,parada,tempos,suspense,limpa,total,fecha,custo,grande,quieta,moedas,TETO,rei,comeca,demo};
}
