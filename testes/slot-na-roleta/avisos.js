// Aros de aviso do Tony, do Tucker, do Ray e da defesa (V-100 e V-101, direto no site em 28/12), com um selo de alerta no canto. A linha de ataque termina na borda de cada retrato, inclusive nas diagonais, e o rosto fica livre.
let krWarningId=0;
function krWarningRings(rects){
 const id="krWarning"+(++krWarningId);
 // As peças ainda podem estar em fases diferentes do zoom de parada.
 const points=rects.map(({x,y,width,height})=>({x:x+width/2,y:y+height/2}));
 let radius=Math.min(...rects.map(r=>Math.min(r.width,r.height)))/2;
 for(let i=1;i<points.length;i++){
  const a=points[i-1],b=points[i];
  radius=Math.min(radius,.45*Math.hypot(b.x-a.x,b.y-a.y));
 }
 const links=points.slice(1).map((b,i)=>{
  const a=points[i],dx=b.x-a.x,dy=b.y-a.y,len=Math.hypot(dx,dy);
  if(len<=2*radius)return "";
  const d=`M${a.x+dx*radius/len},${a.y+dy*radius/len}L${b.x-dx*radius/len},${b.y-dy*radius/len}`;
  return `<path d="${d}" stroke="#66052f" stroke-width="4"/><path d="${d}" stroke="#ff2347" stroke-width="3"/><path d="${d}" stroke="#ffda99" stroke-width="1.15"/>`;
 }).join("");
 const rings=points.map(p=>`<use href="#${id}R" transform="translate(${p.x} ${p.y}) scale(${radius/60})"/>`).join("");
 return `<defs>
  <linearGradient id="${id}M" x2=".16" y2="1">
   <stop stop-color="#ff9461"/><stop offset=".18" stop-color="#ff3846"/><stop offset=".55" stop-color="#ec002b"/>
   <stop offset=".8" stop-color="#ff3b21"/><stop offset="1" stop-color="#d5052b"/>
  </linearGradient>
  <linearGradient id="${id}Gold" x2="0" y2="1">
   <stop stop-color="#fffac4"/><stop offset=".45" stop-color="#ffdc30"/><stop offset="1" stop-color="#ff8804"/>
  </linearGradient>
  <g id="${id}R" fill="none">
   <circle r="59.5" stroke="#920e2a" stroke-width="9"/>
   <circle r="59.5" stroke="url(#${id}M)" stroke-width="6.5"/>
   <circle r="56.3" stroke="#ff664d" stroke-width="1.6"/>
   <path d="M-51 -33A61 61 0 0 1 21 -57M42 44A61 61 0 0 1 -15 59" stroke="#ffdab4" stroke-width="1.9"/>
   <g transform="translate(40 41) scale(.92)">
    <circle cy="1.2" r="17.6" fill="#781023"/>
    <circle r="16.4" fill="url(#${id}Gold)"/>
    <circle r="13.6" fill="#a60525"/>
    <circle r="12.8" fill="url(#${id}M)"/>
    <path d="M-10 -6Q-5 -14 5 -10" stroke="#fff7dc" stroke-width="1.4"/>
    <path d="M-2.5 -6Q-2.5 -8 0 -8Q2.5 -8 2.5 -6L1.8 1Q1.7 2.4 0 2.4Q-1.7 2.4 -1.8 1Z" fill="#fff"/>
    <circle cy="6.5" r="2.2" fill="#fff"/>
   </g>
  </g>
 </defs><g fill="none" stroke="none" stroke-linecap="round">${links}${rings}</g>`;
}
// O aviso pode nascer com a câmera ainda andando (--tr-z e --tr-m, em roda.css): os aros acompanham a slot e continuam em volta dos rostos.
export function avisa(svg,rects){
 svg.innerHTML=krWarningRings(rects);
 const slot=document.querySelector('.tr-aro');if(!slot)return;
 const a=slot.getBoundingClientRect();svg.style.transformOrigin=(a.x+a.width/2)+'px '+(a.y+a.height/2)+'px';
 (function segue(){if(!svg.isConnected)return;const w=slot.getBoundingClientRect().width;if(w)svg.style.transform='scale('+(w/a.width).toFixed(4)+')';requestAnimationFrame(segue);})();
}
