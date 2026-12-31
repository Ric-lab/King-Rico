// TESTE · peças que aparecem pela metade em cima e embaixo de cada fita. São só enfeite: não decidem nem contam prêmio.
// Regra do dono: ali a peça é sempre claramente diferente das que estão perto, para nunca parecer uma quarta linha.
const FAMILIA={10:'vermelho',8:'vermelho',2:'ouro',6:'ouro',0:'azul',5:'azul',11:'verde',9:'verde'},PECAS=Object.keys(FAMILIA).map(Number).filter(s=>s!==9); // cortado, o passaporte vira só um retângulo verde: ele não enfeita as pontas
const TRIOS=PECAS.flatMap(a=>PECAS.flatMap(b=>PECAS.map(c=>[a,b,c]))).filter(([a,b,c])=>a!==b&&b!==c&&a!==c);
const guarda=new Map();
// linha = as três peças que valem, encostadas nesta ponta. Devolve uma peça por fita.
// Nunca repete peça da linha nem entre si; sempre que dá, também não repete a cor da peça vizinha.
export function vizinhas(linha,ponta){
 const chave=ponta+':'+linha;if(guarda.has(chave))return guarda.get(chave);
 const cor=linha.map(s=>FAMILIA[s]);let melhor=null,menor=Infinity;
 // Uma casa ainda sem peça (NaN) não pode zerar a escolha.
 const semente=linha.reduce((n,s,i)=>n+((s||0)+2)*(i*7+3),ponta?5:0);
 TRIOS.forEach((trio,n)=>{
  if(trio.some(s=>linha.includes(s)))return;
  const c=trio.map(s=>FAMILIA[s]);
  let nota=((n*37+semente*61)%211)/1000;
  // Embaixo da fita do meio só aparece o alto da peça: na coroa é uma bolinha e na capa, a gola. Ali vão peças que se reconhecem.
  if(ponta&&(trio[1]===6||trio[1]===10))nota+=20;
  for(let i=0;i<3;i++){if(c[i]===cor[i])nota+=4;if(i<2&&c[i]===c[i+1])nota+=3;for(const j of [i-1,i+1])if(cor[j]&&c[i]===cor[j])nota+=1;}
  if(nota<menor){menor=nota;melhor=trio;}
 });
 melhor=Object.freeze(melhor.slice());guarda.set(chave,melhor);return melhor;
}
export const pontas=grade=>[vizinhas(grade.slice(0,3),0),vizinhas(grade.slice(6,9),1)];

// Lugar de cada pedaço, em unidades do rolo (128 por casa), a partir de onde a próxima peça da fita estaria.
// Nas laterais o círculo fecha antes: a peça vem 8 para o meio. Na fita do meio ela recua 38 e aparece menos.
// k desconta o que as peças que valem cresceram: o pedaço fica do tamanho de sempre e não encosta nelas.
export const LUGAR=[{x:15.3,y:-9.4,k:.83},{x:0,y:-38.3,k:.92},{x:-15.3,y:-9.4,k:.83}];
export function poe(tira,peca,coluna,ponta){
 const l=LUGAR[coluna];tira.style.left=l.x+'px';tira.style.marginTop=(ponta?-l.y:l.y)+'px';tira.style.scale=l.k;tira.classList.add('tr-vizinha');
}
const CLASSE={12:' is-tony',13:' is-tucker',14:' is-ray'};

export function instalaVizinhas(stage){
 const rolos=stage.querySelector('.park-reels'),T=window.KingRicoReelTape;
 // Pela internet o arquivo dos rolos pode chegar depois deste: espera por ele.
 if(!T){setTimeout(instalaVizinhas,60,stage);return;}
 const casas=[...rolos.querySelectorAll('.park-reel-cell')],le=()=>casas.map(c=>+c.querySelector('[data-sym]').dataset.reelSymbol);
 const mostra=pontas(le()).map(p=>[...p]),pecas=[[],[]];let espera=0,estourou=false;
 function pinta(ponta,c,suave){
  const {peca}=pecas[ponta][c],s=mostra[ponta][c];if(peca.dataset.reelSymbol===String(s))return;
  peca.dataset.reelSymbol=peca.dataset.symbol=s;peca.className='park-tape-symbol'+(CLASSE[s]||'');peca.style.backgroundPositionX=s<12?s/11*100+'%':'';
  // A peça certa entra na hora; só o aparecer é suave.
  if(suave&&!pecas[ponta][c].host.hidden)peca.animate([{opacity:0},{opacity:1}],{duration:220,easing:'ease-out'});
 }
 for(const ponta of [0,1])for(let c=0;c<3;c++){
  const host=document.createElement('div'),filme=document.createElement('div'),tira=document.createElement('div'),peca=document.createElement('div');
  host.className='park-physical-reel tr-espia';host.dataset.column=c;host.dataset.ponta=ponta;host.setAttribute('aria-hidden','true');
  filme.className='park-physical-film';filme.style.transform='translate3d(0,64px,0)';tira.className='park-tape-cell';tira.style.top=(ponta?3:-1)*T.PITCH+'px';peca.style.top='2px';
  poe(tira,peca,c,ponta);tira.append(peca);filme.append(tira);host.append(filme);rolos.append(host);
  pecas[ponta][c]={host,tira,peca};pinta(ponta,c);
 }
 const some=()=>{for(const ponta of [0,1])for(let c=0;c<3;c++)pecas[ponta][c].host.hidden=casas[ponta*6+c].dataset.physicalMoving==='true';};
 // Parou tudo: confere com a grade que está na tela (cascata e troca mudam peça sem girar a fita).
 const confere=()=>{
  if(casas.some(c=>c.dataset.physicalMoving==='true')||casas.some(c=>c.classList.contains('kr-out'))){espera=setTimeout(confere,60);return;}
  const novo=pontas(le());for(const p of [0,1])for(let c=0;c<3;c++){mostra[p][c]=novo[p][c];pinta(p,c,!estourou);}
  if(estourou)volta();
 };
 // Depois da explosão os pedaços novos caem junto com as nove peças, no mesmo tempo e na mesma ordem das fitas.
 function volta(){
  estourou=false;
  for(const ponta of [0,1])for(let c=0;c<3;c++){
   const {host,peca}=pecas[ponta][c];host.style.visibility='';
   peca.animate([{translate:'0 -128px',opacity:0},{translate:'0 7px',offset:.78,opacity:1},{translate:'0 0',opacity:1}],{duration:520,delay:c*70,easing:'ease-out',fill:'backwards'});
  }
 }
 const vigia=new MutationObserver(()=>{some();clearTimeout(espera);confere();});
 for(const casa of casas)vigia.observe(casa,{attributes:true,subtree:true,attributeFilter:['data-physical-moving','data-reel-symbol','class']});
 // A fita sai mostrando a peça que já estava na ponta e chega com a que vai ficar: nada pisca nem muda de lugar.
 window.KingRicoVizinhas={poe,
  // Explosão da grade: entrega onde está cada pedaço, no espaço dos rolos, e some com ele. Quem faz voar é royal-trio.mjs.
  alvos:()=>pecas.flat().map(({host,tira,peca})=>({peca,x:host.offsetLeft+tira.offsetLeft+peca.offsetLeft,y:host.offsetTop+64+tira.offsetTop+peca.offsetTop,w:peca.offsetWidth,h:peca.offsetHeight,k:parseFloat(getComputedStyle(tira).scale)||1})),
  estoura(){estourou=true;for(const {host} of pecas.flat())host.style.visibility='hidden';},
  sai:(c,ponta)=>+pecas[ponta][c].peca.dataset.reelSymbol,
  chega(c,ponta,grade){const s=pontas(grade)[ponta][c];mostra[ponta][c]=s;queueMicrotask(()=>pinta(ponta,c));return s;}};
}
