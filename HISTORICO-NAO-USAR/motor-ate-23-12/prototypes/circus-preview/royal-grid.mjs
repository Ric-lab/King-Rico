// Grade da máquina em pixels FÍSICOS. As três áreas úteis têm a mesma largura inteira e as duas
// divisórias a mesma espessura inteira; o que sobra da conta fica na lateral da moldura.
// O Chrome arredonda cada caixa para o pixel local ANTES da escala: por isso posição fracionária
// em left/margin nunca fecha. Aqui a moldura e as divisórias são desenhadas num espaço em que
// 1 unidade = 1 pixel da tela, e as peças entram com left inteiro + translate.

// Medidas do desenho royal-reel (400 × 428): a lateral vai de 9.5 a 14.5.
// GROW: quanto a moldura passa da caixa interna de .park-reel-frame.
const ART={w:400,h:428,out:9.5,rail:5},GROW=23,DIVIDER=5;
// Um milionésimo de pixel para mais já vira 6% de mistura na borda (o filtro de textura arredonda para cima).
const HAIR=.01;
export const COLUMN=[97,227,357];

// Tudo em pixels físicos. center pode terminar em ,5 (tela com número ímpar de pixels):
// a paridade da coluna acompanha, senão a borda cairia no meio de um pixel.
export function solve({center,outer,rail,divider}){
 const c=Math.round(center*2)/2,odd=Math.round(c*2)%2,d=Math.max(1,Math.round(divider)),thick=Math.max(2,Math.round(rail));
 const ideal=(outer-2*thick-2*d)/3,column=2*Math.round((ideal-odd)/2)+odd,span=3*column+2*d;
 const left=c-span/2,pitch=column+d;
 return {column,divider:d,span,left,rail:Math.max(thick,Math.round((outer-span)/2)),
  centers:[0,1,2].map(i=>left+column/2+i*pitch),dividers:[left+column,left+column+pitch]};
}

const METAL='<stop stop-color="#ffda63"/><stop offset=".09" stop-color="#fffbd3"/><stop offset=".21" stop-color="#ffaf17"/><stop offset=".34" stop-color="#cb6608"/><stop offset=".47" stop-color="#ffe780"/><stop offset=".52" stop-color="#fffac9"/><stop offset=".64" stop-color="#eda21e"/><stop offset=".77" stop-color="#bf5506"/><stop offset=".91" stop-color="#ffe46a"/><stop offset="1" stop-color="#ffb727"/>';
function draw({column,divider,span,rail},height,bars){
 const wide=span+2*rail,x=wide/(ART.w-2*ART.out),y=height/ART.h,edge=Math.max(1,Math.round(rail/5));
 const side=(left,inset,fill)=>`<rect x="${left+inset}" y="${14*y}" width="${rail-2*inset}" height="${400*y}" fill="${fill}"/>`;
 const sides=(inset,fill)=>side(0,inset,fill)+side(rail+span,inset,fill);
 const bar=n=>`<rect x="${rail+column+n*(column+divider)}" y="${bars[0]}" width="${divider}" height="${bars[1]}" fill="url(#krBar)" shape-rendering="crispEdges"/>`;
 return [wide,`<defs>
  <linearGradient id="krMetal" x2=".84" y2="1">${METAL}</linearGradient>
  <linearGradient id="krSide" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2=".84" y2="1" gradientTransform="matrix(${wide} 0 0 ${400*y} 0 ${14*y})">${METAL}</linearGradient>
  <linearGradient id="krBevel" x2="0" y2="1"><stop stop-color="#fffbd5"/><stop offset=".035" stop-color="#ffa724"/><stop offset=".37" stop-color="#8e3807"/><stop offset=".67" stop-color="#df8120"/><stop offset="1" stop-color="#76320a"/></linearGradient>
  <linearGradient id="krBar"><stop stop-color="#a05f10" stop-opacity=".56"/><stop offset=".3" stop-color="#da9a24" stop-opacity=".62"/><stop offset=".5" stop-color="#fffad6" stop-opacity=".9"/><stop offset=".7" stop-color="#da9a24" stop-opacity=".62"/><stop offset="1" stop-color="#a05f10" stop-opacity=".56"/></linearGradient>
 </defs>${bar(0)}${bar(1)}<g class="kr-rim"><g shape-rendering="crispEdges">${sides(0,'#773007')}${sides(edge,'url(#krSide)')}</g>
 <g transform="matrix(${x} 0 0 ${y} ${-ART.out*x} 0)"><g id="krRail"><rect x="9.5" y="1" width="381" height="17" rx="7" fill="url(#krBevel)" stroke="#773007" stroke-width="1.5"/><rect x="11" y="3" width="378" height="11" rx="5" fill="url(#krMetal)"/><path d="M17 4H383" stroke="#fff9bd" stroke-opacity=".8" stroke-width="1.6"/></g><use href="#krRail" transform="translate(0 428) scale(1 -1)"/></g></g>`,
 // Cópia que fica atrás do papel: só ela tem sombra, para nenhuma coluna receber sombra da moldura.
 `<rect y="${1.5*y}" width="${wide}" height="${height-3*y}" rx="${7*x}" fill="#773007"/>`];
}

export function installGrid(stage){
 const cabinet=stage.querySelector('.park-cabinet-body'),reels=cabinet.querySelector('.park-reels'),frame=cabinet.querySelector('.park-reel-frame');
 const layer=name=>{const n=document.createElementNS('http://www.w3.org/2000/svg','svg');n.setAttribute('class',name);n.setAttribute('aria-hidden','true');return n;};
 const front=layer('kr-grid'),back=layer('kr-grid kr-grid-back');
 cabinet.querySelector('.park-reel-window-back').before(back);frame.before(front);
 let drawn='',seen='';
 function place(){
  const parent=stage.offsetParent.getBoundingClientRect(),dpr=window.devicePixelRatio||1;
  if(!parent.width||!stage.offsetWidth)return;
  // O palco cai em meio pixel nas telas pares; o Chrome já o pinta arredondado. Aqui a conta passa a dizer o mesmo.
  for(const [side,size] of [['left',(parent.width-stage.offsetWidth)/2],['top',parseFloat(getComputedStyle(stage).marginTop)||0]]){
   const fix=+(Math.round(size)-size).toFixed(3)+'px';if(stage.style[side]!==fix)stage.style[side]=fix;
  }
  const box=stage.getBoundingClientRect(),view=box.width/stage.offsetWidth,look=getComputedStyle(stage),body=getComputedStyle(cabinet),inner=getComputedStyle(reels),edge=getComputedStyle(frame);
  const m=new DOMMatrix(body.transform),n=new DOMMatrix(inner.transform),[ox,oy]=body.transformOrigin.split(' ').map(parseFloat),rx=parseFloat(inner.transformOrigin);
  // Aproximação da câmera: calcula já para o tamanho em que ela vai parar.
  const near=(/^(roll|prize)$/.test(stage.dataset.camera)||stage.classList.contains('kr-trio-zoom'))&&!matchMedia('(prefers-reduced-motion: reduce)').matches;
  const push=near?parseFloat(look.getPropertyValue('--kr-push'))||1:1,lift=near?parseFloat(look.getPropertyValue('--kr-lift'))||0:0;
  const at=p=>{const kx=dpr*view*p*m.a,ky=dpr*view*p*m.d;return {kx,ky,x:dpr*(box.left+view*ox)-kx*ox,y:dpr*(box.top+view*(oy+(p===1?0:lift)+p*m.f))-ky*oy};};
  const key=[dpr,box.left,box.top,view,parent.left,parent.width,push,lift,body.transform,inner.transform,edge.width,edge.height].join();
  if(key===seen)return;
  seen=key;
  const px=name=>parseFloat(edge[name])||0,pad=GROW-px('borderTopWidth');
  const rest=at(1),now=at(push),art=px('width')+2*(GROW-px('borderLeftWidth'));
  const size=k=>({center:dpr*(parent.left+parent.width/2),outer:art*(1-2*ART.out/ART.w)*k,rail:art*ART.rail/ART.w*rest.kx,divider:DIVIDER*n.a*rest.kx});
  const g=solve(size(now.kx)),kr=now.kx*n.a,zero=now.x+now.kx*(rx*(1-n.a)+n.e);
  g.centers.forEach((x,i)=>cabinet.style.setProperty('--kr-x'+i,((x-zero)/kr-COLUMN[i]).toFixed(4)+'px'));
  const top=Math.round(now.y+(px('top')-pad)*now.ky),height=Math.round((px('height')+2*pad)*now.ky),half=(g.span+g.rail)/2/now.kx;
  cabinet.style.setProperty('--kr-paper-x',(g.left+g.span/2-now.x)/now.kx-half+'px');cabinet.style.setProperty('--kr-paper-w',2*half+'px');
  // As divisórias terminam debaixo dos trilhos de cima e de baixo.
  const y=height/ART.h,ends=Math.round(9*y),picture=[...Object.values(g),height].join();
  if(picture!==drawn){
   drawn=picture;
   const [wide,rim,shade]=draw(g,height,[ends,height-2*ends]);
   for(const [node,art] of [[front,rim],[back,shade]]){node.setAttribute('width',wide);node.setAttribute('height',height);node.innerHTML=art;}
  }
  // translateZ(0): camada só dela. Junto com as peças, o navegador a pintaria deslocada numa fração de pixel.
  const left=g.left-g.rail,transform=`matrix(${1/now.kx},0,0,${1/now.ky},${(left-HAIR-now.x)/now.kx},${(top-HAIR-now.y)/now.ky}) translateZ(0)`;
  for(const node of [front,back]){node.style.transform=transform;node.style.setProperty('--kr-px',dpr*view);}
 }
 new MutationObserver(place).observe(stage,{attributes:true,attributeFilter:['style','class','data-camera','data-zoom']});
 window.addEventListener('resize',place);
 place();
 return place;
}
