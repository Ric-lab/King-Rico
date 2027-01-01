// híbrido: o olho redondo do desenho dele, feito de luz dentro do cristal. cor = [halo largo, halo curto, centro do olho, beirada do olho]
const {chromium}=require('playwright'),D=__dirname;
const mat=(c,a)=>{const h=c.match(/\w\w/g).map(x=>parseInt(x,16)/255);return `0 0 0 0 ${h[0]} 0 0 0 0 ${h[1]} 0 0 0 0 ${h[2]} 0 0 0 ${a} 0`;};
const defs=([l,p,c,b])=>`<defs><radialGradient id="e" cx=".5" cy=".42" r=".66"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="${c}"/><stop offset="1" stop-color="${b}"/></radialGradient>
<filter id="n" filterUnits="userSpaceOnUse" x="-150" y="-150" width="300" height="300"><feGaussianBlur in="SourceGraphic" stdDeviation="11" result="a"/><feGaussianBlur in="SourceGraphic" stdDeviation="3.6" result="b"/><feColorMatrix in="a" result="c" values="${mat(l,1.15)}"/><feColorMatrix in="b" result="d" values="${mat(p,.95)}"/><feMerge><feMergeNode in="c"/><feMergeNode in="d"/><feMergeNode in="SourceGraphic"/></feMerge></filter></defs>`;
const AZUL=['19c8ff','8df3ff','#f2fdff','#9eeaff'],OURO=['ffae00','fff0a0','#fffdf0','#ffe27a'];
let k=0;const olho=(x,y,a,b,corte,brilho=1)=>{k++;const c=corte||[-b-9,-b-9];return `<clipPath id="c${k}"><path d="M${x-a-9} ${y+c[0]}L${x+a+9} ${y+c[1]}V${y+b+9}H${x-a-9}Z"/></clipPath><g clip-path="url(#c${k})"><ellipse cx="${x}" cy="${y}" rx="${a}" ry="${b}" fill="url(#e)"/>${brilho?`<path d="M${x-a*.56} ${y+b*.60}Q${x} ${y+b*.98} ${x+a*.56} ${y+b*.60}" fill="none" stroke="#3fc4ff" stroke-width="3" stroke-linecap="round" opacity=".55"/>`:''}</g>`;};
const t=(p,w=11)=>`<path d="${p}" fill="none" stroke="#fff" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round"/>`;
const F={
h1:[AZUL,olho(-54,-12,33,39)+olho(54,-12,33,39)+t('M-46 56Q2 90 50 54')],
h2:[AZUL,olho(-54,-10,36,39,[-12,-15])+olho(54,-12,36,41,[-26,-22])+t('M-46 56Q4 90 52 50')+t('M46 44Q55 45 58 54',8)],
h3:[AZUL,olho(-38,-12,33,39,[-19,-19])+olho(70,-12,30,39,[-25,-25])+t('M-20 62Q18 74 56 52')+t('M50 46Q59 47 61 55',8)],
h4:[OURO,t('M-88 4Q-54 -46 -20 4',14)+t('M20 4Q54 -46 88 4',14)+`<path d="M-54 42Q2 58 58 42C58 84 32 104 2 104C-28 104 -54 84 -54 42Z" fill="url(#e)" stroke="#fff" stroke-width="5" stroke-linejoin="round"/>`]};
(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:300,height:300},deviceScaleFactor:4});
for(const n in F){await p.setContent(`<body style="margin:0;background:transparent"><svg xmlns="http://www.w3.org/2000/svg" width="300" height="300" viewBox="-150 -150 300 300">${defs(F[n][0])}<g filter="url(#n)">${F[n][1]}</g></svg>`);await p.screenshot({path:`${D}/rosto-${n}.png`,omitBackground:true});}
await b.close();})();
