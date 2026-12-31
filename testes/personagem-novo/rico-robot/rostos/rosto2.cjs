// rostos no estilo do desenho dele: olho escuro de vidro, traço simples, sem nariz, sem branco do olho, sem dentes
const {chromium}=require('playwright'),D=__dirname;
const defs=`<defs><radialGradient id="i" cx=".5" cy=".86" r=".95"><stop offset="0" stop-color="#3f9dff"/><stop offset=".3" stop-color="#1450ad"/><stop offset=".62" stop-color="#071f55"/><stop offset="1" stop-color="#020a22"/></radialGradient>
<linearGradient id="h" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset="1" stop-color="#d5efff" stop-opacity=".75"/></linearGradient>
<filter id="o" filterUnits="userSpaceOnUse" x="-150" y="-150" width="300" height="300"><feDropShadow dx="0" dy="2" stdDeviation="1.4" flood-color="#e8fbff" flood-opacity=".85"/></filter>
<filter id="n" filterUnits="userSpaceOnUse" x="-150" y="-150" width="300" height="300"><feGaussianBlur in="SourceGraphic" stdDeviation="9" result="a"/><feGaussianBlur in="SourceGraphic" stdDeviation="3.2" result="b"/><feColorMatrix in="a" result="c" values="0 0 0 0 .1 0 0 0 0 .75 0 0 0 0 1 0 0 0 1.1 0"/><feColorMatrix in="b" result="d" values="0 0 0 0 .55 0 0 0 0 .95 0 0 0 0 1 0 0 0 .95 0"/><feMerge><feMergeNode in="c"/><feMergeNode in="d"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`;
// olho de vidro: corte = [y à esquerda, y à direita] da linha reta que fecha o olho por cima
let k=0;const olho=(x,y,a,b,corte,ox=0)=>{k++;const c=corte||[-b-9,-b-9],topo=Math.max(-b*.42,(c[0]+c[1])/2+b*.36);return `<g filter="url(#o)"><clipPath id="c${k}"><path d="M${x-a-9} ${y+c[0]}L${x+a+9} ${y+c[1]}V${y+b+9}H${x-a-9}Z"/></clipPath><g clip-path="url(#c${k})"><ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="url(#i)"/><ellipse cx="${x-a*.30+ox}" cy="${y+topo}" rx="${a*.27}" ry="${b*.24}" fill="url(#h)"/><circle cx="${x+a*.34+ox}" cy="${y+b*.40}" r="${a*.12}" fill="#9fdcff" opacity=".9"/><path d="M${x-a*.6} ${y+b*.62}Q${x} ${y+b*1.02} ${x+a*.6} ${y+b*.62}" fill="none" stroke="#74c8ff" stroke-width="2.6" stroke-linecap="round" opacity=".75"/></g></g>`;};
const traco=(p,w=9)=>`<path d="${p}" fill="none" stroke="#04143a" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" filter="url(#o)"/>`;
const luz=p=>`<g filter="url(#n)">${p}</g>`;
const canto='M-37 49Q4 74 45 42',ponta='M39 37Q47 38 50 46';
const F={
r1:olho(-49,-8,28,32)+olho(49,-8,28,32)+traco('M-39 48Q2 75 43 46'),
r2:olho(-49,-7,32,34,[-7,-10],5)+olho(49,-9,32,34,[-19,-16],5)+traco(canto)+traco(ponta,7),
r3:olho(-49,-3,32,34,[-7,-10],5)+olho(49,-5,32,34,[-19,-16],5)+traco('M-80 -36Q-52 -46 -22 -39',10)+traco('M20 -58Q52 -76 82 -55',10)+traco(canto)+traco(ponta,7),
r4:luz(`<path d="M-85 -9L-13 -13C-13 12 -28 28 -49 28C-70 28 -85 14 -85 -9Z" fill="#fff"/><path d="M13 -25L85 -22C86 8 70 26 49 26C28 26 13 8 13 -25Z" fill="#fff"/><path d="M-37 55Q4 80 45 48" fill="none" stroke="#fff" stroke-width="9" stroke-linecap="round"/><path d="M39 43Q47 44 50 52" fill="none" stroke="#fff" stroke-width="7" stroke-linecap="round"/>`)};
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:300,height:300},deviceScaleFactor:4});
for(const n in F){await p.setContent(`<body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="300" height="300" viewBox="-150 -150 300 300">${defs}${F[n]}</svg>`);await p.screenshot({path:`${D}/rosto-${n}.png`,omitBackground:true});}
await b.close();})();
