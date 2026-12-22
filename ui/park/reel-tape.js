/* Three continuous physical tapes. Identity belongs to a tape index, never a row. */
(function(root){
 const PITCH=128,HEIGHT=512,ORDER=[10,2,0,6,8,5,11,12,13,14];
 // Decorative travel only. One blue landmark per five or six symbols.
 const TRAVEL=[10,2,0,6,13,8,5,0,11,12,14];
 // Only diamond and Tiger retain detail in motion.
 const FOCUS=Object.freeze([0,12]);
 let filterSerial=0;
 function movingWindows(column,cells){
  const rows=[...new Set(cells.filter(i=>i%3===column).map(i=>Math.floor(i/3)))].sort((a,b)=>a-b),windows=[];
  for(const row of rows){const top=row===0?0:64+row*PITCH,bottom=row===2?HEIGHT:64+(row+1)*PITCH,last=windows[windows.length-1];
   if(last&&last[1]===top)last[1]=bottom;else windows.push([top,bottom]);}
  return windows;
 }
 function motionBlur(velocity){return Math.min(9,Math.max(0,(Math.abs(velocity)-.25)*2.55));}
 // Project the moving strip around its middle. Pitch and landing indices stay fixed.
 function bowAmount(velocity){
  const v=Math.min(1,Math.abs(velocity)/4);
  return v*v*(3-2*v);
 }
 function neighbor(symbol,direction){if(symbol<0)return -1;const i=Math.max(0,ORDER.indexOf(symbol));return ORDER[(i+direction+ORDER.length)%ORDER.length];}
 function plan({column,from,target,stop,seed=0,ticket=false,wasTicket=false}){
  const anchor=-Math.round(stop/PITCH),items=[];
  for(let index=anchor-4;index<=5;index++){
   let symbol=TRAVEL[((index+column*4+(seed|0))%TRAVEL.length+TRAVEL.length)%TRAVEL.length],isTicket;
   if(index>=0&&index<3){symbol=from[column+index*3];isTicket=symbol===10;}
   if(index>=anchor&&index<anchor+3){symbol=target[column+(index-anchor)*3];isTicket=symbol===10;}
   if(index===-1)symbol=neighbor(from[column],-1);
   if(index===3)symbol=neighbor(from[column+6],1);
   if(index===anchor-1)symbol=neighbor(target[column],-1);
   if(index===anchor+3)symbol=neighbor(target[column+6],1);
   isTicket=symbol===10;
   items.push(Object.freeze({index,symbol,ticket:isTicket}));
  }
  return Object.freeze(items);
 }
 function create(container,column,cells,options){
  const host=document.createElement('div'),film=document.createElement('div'),view=document.createElement('div');
  host.className='park-physical-reel';host.dataset.column=column;host.style.left=[34.333,164.333,294.333][column]+'px';
  const regions=movingWindows(column,cells);
  if(!(regions.length===1&&regions[0][0]===0&&regions[0][1]===HEIGHT))host.style.clipPath='path("'+regions.map(([top,bottom])=>'M0 '+(top===0?0:top+4)+'H126V'+(bottom===HEIGHT?HEIGHT:bottom-4)+'H0Z').join(' ')+'")';
  film.className='park-physical-film';view.className='park-physical-window';
  // Clip the filtered surface itself as well as its host. A partial roll must
  // never paint blur over held rows when Chrome composites the wider tapes.
  if(host.style.clipPath)view.style.clipPath=host.style.clipPath;
  // Keep the selected pair on a synchronized film inside the same clipped host.
  const detail=document.createElement('div'),tiger=document.createElement('div');
  detail.className=tiger.className='park-physical-film';
  view.append(film);host.append(view,detail,tiger);
  // Filter only the clipped126×512 viewport, never the full long tape or cabinet.
  const ns='http://www.w3.org/2000/svg',svg=document.createElementNS(ns,'svg'),filter=document.createElementNS(ns,'filter'),blur=document.createElementNS(ns,'feGaussianBlur');
  const filterId='park-reel-motion-'+(++filterSerial);filter.id=filterId;
  filter.setAttribute('x','-10%');filter.setAttribute('y','-15%');filter.setAttribute('width','120%');filter.setAttribute('height','130%');filter.setAttribute('color-interpolation-filters','sRGB');
  blur.setAttribute('stdDeviation','0 0');filter.append(blur);svg.append(filter);svg.setAttribute('aria-hidden','true');svg.setAttribute('width','0');svg.setAttribute('height','0');svg.style.position='absolute';host.append(svg);container.append(host);
  const bowed=!!container.closest('.park-circus-stage')?.querySelector('.kr-wheel')&&!root.matchMedia('(prefers-reduced-motion: reduce)').matches;
  if(bowed)host.classList.add('kr-bowed');
  const tiles=[];
  let lastBlur=-1,lastBow=0;
  const windows=cells.map(i=>container.querySelector('[data-sym="'+i+'"]')?.parentElement).filter(Boolean);
  let items,disposed=false;
  return {
   configure(stop){
    if(items)return;
    items=plan({...options,column,stop});
    for(const item of items){
     const tile=document.createElement('div');tile.className='park-tape-cell';tile.dataset.tapeIndex=item.index;tile.style.top=(item.index*PITCH)+'px';
     const art=document.createElement('div');art.className='park-tape-symbol';art.dataset.reelSymbol=item.symbol;art.dataset.tapeIndex=item.index;art.dataset.symbol=item.symbol;art.dataset.ticket=item.ticket;
     art.style.top='2px';
     if(item.symbol<0)art.style.visibility='hidden';
     else if(item.symbol===15)art.classList.add('is-controller');else if(item.symbol===14)art.classList.add('is-ray');
     else if(item.symbol===13)art.classList.add('is-tucker');
     else if(item.symbol===12)art.classList.add('is-tony');
     else if(item.ticket)art.classList.add('is-ticket');
     else art.style.backgroundPositionX=(item.symbol/11*100)+'%';
     if(bowed)tiles.push(tile);
     tile.append(art);(item.symbol===FOCUS[0] ? detail : item.symbol===FOCUS[1] ? tiger : film).append(tile);
    }
    windows.forEach(n=>n.dataset.physicalMoving='true');
   },
   draw(position,velocity=0){
    if(disposed||!items)return;
    host.dataset.phase=position.toFixed(3);tiger.style.transform=detail.style.transform=film.style.transform='translate3d(0,'+(position+64).toFixed(3)+'px,0)';
    if(bowed){
     const bow=bowAmount(velocity);
     if(bow!==lastBow)host.style.setProperty('--bow',bow.toFixed(3));
     if(bow||lastBow){
      const first=items[0].index;
      const middle=1-position/PITCH-first;
      for(let i=Math.max(0,Math.floor(middle)-2);i<=Math.min(tiles.length-1,Math.ceil(middle)+2);i++){
       const y=Math.max(-1,Math.min(1,(i-middle)/2));
       // The outer ends tip away, while the crown moves toward the viewer.
       const lift=bow*(1-y*y);
       const z=lift*64,angle=bow*y*48;
       tiles[i].style.setProperty('--lift',lift.toFixed(2));
       tiles[i].style.setProperty('transform',bow?'perspective(530px) translateZ('+z.toFixed(2)+'px) rotateX('+(-angle).toFixed(2)+'deg)':'none','important');
      }
     }
     lastBow=bow;
    }
    const amount=Math.round(motionBlur(velocity)*2)/2;
    if(amount!==lastBlur){lastBlur=amount;
     // Keep blue facets legible. The face reads easily even with more motion blur.
     detail.style.filter=amount?'saturate(1.15) brightness(1.07)':'none';
     tiger.style.filter=amount?'blur('+(amount*.22)+'px)':'none';
     blur.setAttribute('stdDeviation',amount?'.35 '+amount:'0 0');view.style.filter=amount?'url(#'+filterId+')':'none';host.dataset.motionBlur=amount;}

   },
   dispose(){if(disposed)return;disposed=true;host.remove();windows.forEach(n=>delete n.dataset.physicalMoving);}
  };
 }
 root.KingRicoReelTape={PITCH,HEIGHT,FOCUS,movingWindows,motionBlur,bowAmount,neighbor,plan,create};
})(typeof window!=='undefined'?window:globalThis);
