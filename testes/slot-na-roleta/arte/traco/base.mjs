// TESTE · o traço da coroa e do passaporte, para as outras peças da slot (dono, 27/12: "refaça capa, baú, moedas, escudo e esmeralda para o estilo que temos na coroa, passaporte").
// Ouro liso com a luz de cima, cor cheia com sombra macia, filete fino e contorno marrom. Sem reflexo de metal e sem ponto branco. Tudo é curva; nada é recorte de pintura.
import {SVG} from '../coroa/coroa.mjs';
export const MARROM='#3f150d',TRACO=13;
let defs=[],n=0;
export const novo=()=>{defs=[];n=0;};
const id=()=>'t'+n++;
export const fecha=(caixa,corpo)=>`<svg xmlns="http://www.w3.org/2000/svg" viewBox="${caixa.join(' ')}"><defs>${defs.join('')}</defs>${corpo}</svg>`;
const paradas=l=>l.map(([o,c,a=1])=>`<stop offset="${o}" stop-color="${c}" stop-opacity="${a}"/>`).join('');
export const linha=(x1,y1,x2,y2,l)=>{const i=id();defs.push(`<linearGradient id="${i}" gradientUnits="userSpaceOnUse" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}">${paradas(l)}</linearGradient>`);return `url(#${i})`;};
export const roda=(cx,cy,r,l,fx=cx,fy=cy)=>{const i=id();defs.push(`<radialGradient id="${i}" gradientUnits="userSpaceOnUse" cx="${cx}" cy="${cy}" r="${r}" fx="${fx}" fy="${fy}">${paradas(l)}</radialGradient>`);return `url(#${i})`;};
export const borra=s=>{const i='b'+String(s).replace('.','_');if(!defs.some(d=>d.includes(`id="${i}"`)))defs.push(`<filter id="${i}" filterUnits="userSpaceOnUse" x="-700" y="-700" width="1400" height="1900" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="${s}"/></filter>`);return `filter="url(#${i})"`;};
export const corta=(d,dentro)=>{const i=id();defs.push(`<clipPath id="${i}">${d.startsWith('<')?d:`<path d="${d}"/>`}</clipPath>`);return `<g clip-path="url(#${i})">${dentro}</g>`;};
export const risco=(d,cor,w,{b=0,a=1,x=0,y=0,ponta='round'}={})=>`<path d="${d}" fill="none" stroke="${cor}" stroke-width="${w}" stroke-linecap="${ponta}" stroke-linejoin="round" opacity="${a}"${x||y?` transform="translate(${x} ${y})"`:''} ${b?borra(b):''}/>`;
export const cheio=(d,cor,{b=0,a=1,x=0,y=0}={})=>`<path d="${d}" fill="${cor}" opacity="${a}"${x||y?` transform="translate(${x} ${y})"`:''} ${b?borra(b):''}/>`;
export const contorno=(d,w=TRACO)=>`<path d="${d}" fill="${MARROM}" stroke="${MARROM}" stroke-width="${2*w}" stroke-linejoin="round"/>`;
export const circulo=(x,y,r)=>`M${x-r} ${y}A${r} ${r} 0 1 1 ${x+r} ${y}A${r} ${r} 0 1 1 ${x-r} ${y}Z`;
export const espelho=q=>`<g>${q}</g><g transform="scale(-1 1)">${q}</g>`;
// O ouro da coroa num cordão: meio claro, beiras mais fundas, luz de cima e um pouco da esquerda.
export const cordao=(d,w,[x1,y1,x2,y2],{ponta='butt',borda=TRACO*.8,luz=1}={})=>(borda?risco(d,MARROM,w+2*borda,{ponta}):'')
 +risco(d,linha(x1,y1,x2,y2,[[0,'#eba62a'],[.5,'#cf7d10'],[1,'#a95a06']]),w,{ponta})
 +risco(d,linha(x1,y1,x2,y2,[[0,'#ffe06a'],[.35,'#fdca3a'],[.7,'#f2a81f'],[1,'#d98612']]),w*.70,{b:+(w*.07).toFixed(1),ponta,y:-w*.03})
 +risco(d,linha(x1,y1,x2,y2,[[0,'#fff6b4'],[.5,'#ffe983'],[1,'#ffcf52']]),w*.22,{b:+(w*.06).toFixed(1),a:.95*luz,ponta,x:-w*.09,y:-w*.14});
// Bola de ouro: a mesma luz das bolas da coroa.
export const bola=(x,y,r)=>`<circle cx="${x+r*.12}" cy="${y+r*.3}" r="${r*1.12}" fill="#7a3a04" opacity=".55" ${borra(+(r*.22).toFixed(1))}/><circle cx="${x}" cy="${y}" r="${r}" fill="${roda(x-.2*r,y-.45*r,1.3*r,[[0,'#fefcc0'],[.22,'#fef08a'],[.45,'#facd3c'],[.66,'#e79c1b'],[.85,'#c86f07'],[1,'#a85305']])}"/>`;
// A coroa do jogo dentro de outra peça. pedra: 'azul', 'relevo' ou nada.
export const coroa=(cx,cy,larg,{pedra='',gira=0}={})=>{const p='k'+n++,h=larg*964/1140,s=SVG(pedra).replace(/ id="([^"]+)"/g,` id="${p}$1"`).replace(/url\(#([^)]+)\)/g,`url(#${p}$1)`).replace('<svg ',`<svg x="${cx-larg/2}" y="${cy-h/2}" width="${larg}" height="${h}" `);return `<g transform="rotate(${gira} ${cx} ${cy})">${s}</g>`;};
// Pedra lapidada em faces chapadas, como a joia da coroa. A cor de cada face sai do lado para onde ela olha.
const mistura=(t,l)=>{const i=Math.min(l.length-2,Math.floor(t*(l.length-1))),k=t*(l.length-1)-i,v=(c,j)=>parseInt(c.slice(j,j+2),16);return '#'+[1,3,5].map(j=>Math.round(v(l[i],j)+(v(l[i+1],j)-v(l[i],j))*k).toString(16).padStart(2,'0')).join('');};
export const facetas=(cx,cy,r,lados,tons,{mesa=.56,gira=0,fio='#ffffff',fino=.28,achata=1}={})=>{
 const p=(raio,a)=>[cx+Math.sin(a)*raio*r,cy-Math.cos(a)*raio*r*achata],P=l=>'M'+l.map(q=>q.map(v=>v.toFixed(1)).join(' ')).join('L')+'Z',A=2*Math.PI/lados,g=gira*Math.PI/180;let s='';
 const face=(l,a,sobe=0)=>{const t=Math.min(1,Math.max(0,.5+.46*Math.cos(a+.45)+sobe));const c=mistura(1-t,tons);s+=`<path d="${P(l)}" fill="${c}" stroke="${c}" stroke-width="1.5" stroke-linejoin="round"/>`;};
 const meio=(1+mesa)/2;
 for(let i=0;i<lados;i++){const a=g+i*A,b=a+A,m=a+A/2;
  face([p(1,a),p(1,m),p(meio,a)],a+.12,.05);face([p(1,b),p(1,m),p(meio,b)],b-.12,-.10);
  face([p(meio,a),p(1,m),p(meio,b),p(mesa,m)],m,(i%2?-.06:.04));
  face([p(mesa,m),p(meio,a),p(mesa,a-A/2)],a,i%2?.13:-.12);}
 const topo=P([...Array(lados)].map((_,i)=>p(mesa,g+(i+.5)*A)));
 return {corpo:s+[...Array(lados)].map((_,i)=>{const a=g+i*A,m=a+A/2;return risco(`M${p(meio,a)}L${p(mesa,m)}M${p(meio,a+A)}L${p(mesa,m)}M${p(1,m)}L${p(meio,a)}M${p(1,m)}L${p(meio,a+A)}`,fio,r*.007,{a:fino});}).join(''),topo};
};
