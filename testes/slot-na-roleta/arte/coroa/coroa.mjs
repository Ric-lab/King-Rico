// TESTE · a coroa do jogo, desenhada: três pontas com bolas, faixa na base e a boca aparecendo por baixo, no desenho da que está pintada no escudo
// (dono, 26/12: "quero igual a do escudo", "não vai recortar, você vai fazer"). Tudo aqui é curva e luz medidas naquela pintura; nada é recorte dela.
//   node coroa.mjs saida.png largura [abraço]      encaixada no aro dourado da capa do passaporte: sem a boca, e com os cantos da base descendo tantos pontos, para a faixa ter a curva do aro
import {createRequire} from 'node:module';
import {fileURLToPath} from 'node:url';
const {chromium}=createRequire(import.meta.url)('playwright');
// Só grava quando é chamada direto; traco/pecas.mjs importa o desenho para pôr na moeda, no escudo e no baú.
const direto=process.argv[1]===fileURLToPath(import.meta.url),[,,saida,largura='1200',abraco]=direto?process.argv:[];
// Meio da coroa em x=0. Unidade: um quinto de ponto da pintura do escudo.
const D=+(abraco||0),desceBase=(x,y,m)=>`M${-x} ${y+D}Q0 ${m-D} ${x} ${y+D}`;
const CORPO=`M-355 ${866+D}L-424 558L-440 470L-380 470L-215 606Q-201 618 -190 606L-41 325L-32 290L32 290L41 325L190 606Q201 618 215 606L380 470L440 470L424 558L355 ${866+D}Q0 ${742-D} -355 ${866+D}Z`;
const FAIXA=`${desceBase(353,860,740)}Q368 ${862+D} 368 ${878+D}V${944+D}Q368 ${962+D} 348 ${965+D}Q0 ${848-D} -348 ${965+D}Q-368 ${962+D} -368 ${944+D}V${878+D}Q-368 ${862+D} -353 ${860+D}Z`;
const BEIRA='M-368 944Q-362 962 -348 965Q0 848 348 965Q362 962 368 944C366 1000 200 1028 0 1028C-200 1028 -366 1000 -368 944Z';
const BOCA='M-306 968C-306 938 -150 923 0 923C150 923 306 938 306 968C306 992 150 1007 0 1007C-150 1007 -306 992 -306 968Z';
const BOLAS=[[0,228,96],[-439,434,89],[439,434,89]],TRACO=15;
const tons=(id,l,x0,x1)=>`<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="${x0}" y1="0" x2="${x1}" y2="0">${l.map(([x,c])=>`<stop offset="${((x-x0)/(x1-x0)).toFixed(4)}" stop-color="${c}"/>`).join('')}</linearGradient>`;
const desce=(id,l)=>`<linearGradient id="${id}" gradientUnits="userSpaceOnUse" x1="0" y1="${l[0][0]}" x2="0" y2="${l.at(-1)[0]}">${l.map(([y,c,a=1])=>`<stop offset="${((y-l[0][0])/(l.at(-1)[0]-l[0][0])).toFixed(4)}" stop-color="${c}" stop-opacity="${a}"/>`).join('')}</linearGradient>`;
const cor=(l,x)=>{let i=1;while(i<l.length-1&&l[i][0]<x)i++;const [[a,p],[b,q]]=[l[i-1],l[i]],k=Math.min(1,Math.max(0,(x-a)/(b-a))),v=(c,j)=>parseInt(c.slice(j,j+2),16);return '#'+[1,3,5].map(j=>Math.round(v(p,j)+(v(q,j)-v(p,j))*k).toString(16).padStart(2,'0')).join('');};
const TOPO=2451,leque=l=>{const s=[];for(let x=-420;x<420;x+=4){const p=(q,y)=>`${(q*(TOPO-y)/(TOPO-720)).toFixed(1)} ${y}`;s.push(`<path d="M${p(x,240)}L${p(x+6,240)}L${p(x+6,980)}L${p(x,980)}Z" fill="${cor(l,x+2)}"/>`);}return `<g filter="url(#b5)">${s.join('')}</g>`;};
const CONE=[[-420,'#e39a2c'],[-392,'#e79a20'],[-360,'#d67e0d'],[-335,'#cb7005'],[-305,'#e08a0e'],[-275,'#f5b024'],[-240,'#fcd34c'],[-205,'#fdec8c'],[-165,'#fdf4a1'],[-120,'#feec81'],[-80,'#fedc4d'],[-40,'#fed844'],[0,'#fdc935'],[40,'#f7b726'],[80,'#f2a81d'],[120,'#f0a019'],[165,'#f5a920'],[200,'#f2a41e'],[240,'#cf790b'],[280,'#a94c02'],[322,'#983f00'],[352,'#bd5f07'],[385,'#ee9b28'],[420,'#e8962c']];
const MARROM='#752e04',borra=n=>`filter="url(#b${n})"`;
const bola=([x,y,r],i)=>`<radialGradient id="g${i}" gradientUnits="userSpaceOnUse" cx="${x-.2*r}" cy="${y-.45*r}" r="${1.25*r}">${[[0,'#fdfcbc'],[.12,'#fefdb0'],[.25,'#fef593'],[.37,'#fce262'],[.49,'#facd3c'],[.6,'#f6b92f'],[.68,'#f0ae24'],[.75,'#e79c1b'],[.84,'#d58210'],[.96,'#c86f07'],[1.12,'#bd6003'],[1.25,'#b45802']].map(([o,c])=>`<stop offset="${o/1.25}" stop-color="${c}"/>`).join('')}</radialGradient>
 <linearGradient id="a${i}" gradientUnits="userSpaceOnUse" x1="${x-.45*r}" y1="${y-.89*r}" x2="${x+.45*r}" y2="${y+.89*r}"><stop offset="0" stop-color="#f6d468"/><stop offset=".5" stop-color="#eb9c26"/><stop offset=".85" stop-color="#f6a033"/><stop offset="1" stop-color="#e58a22"/></linearGradient>
 <clipPath id="c${i}"><circle cx="${x}" cy="${y}" r="${r}"/></clipPath><g clip-path="url(#c${i})"><circle cx="${x}" cy="${y}" r="${r}" fill="url(#g${i})"/>
 <circle cx="${x}" cy="${y}" r="${r*.95}" fill="none" stroke="url(#a${i})" stroke-width="${r*.13}" opacity=".9" ${borra(5)}/></g>`;
const contorno=d=>`<path d="${d}" fill="${MARROM}" stroke="${MARROM}" stroke-width="${2*TRACO}" stroke-linejoin="round"/>`;
const luz=(d,cor,w,b,a=1)=>`<path d="${d}" fill="none" stroke="${cor}" stroke-width="${w}" stroke-linecap="round" stroke-linejoin="round" opacity="${a}" ${borra(b)}/>`;
const boca=`<g id="boca">${contorno(BEIRA)}<clipPath id="ce"><path d="${BEIRA}"/></clipPath><g clip-path="url(#ce)"><path d="${BEIRA}" fill="url(#beira)"/>
 ${luz('M-364 950C-358 998 -200 1022 0 1022C200 1022 358 998 364 950','#f0a344',11,3,.9)}</g><g ${borra(2.5)}><path d="${BOCA}" fill="url(#fundo)"/><path d="${BOCA}" fill="url(#lados)"/>
 <clipPath id="cb"><path d="${BOCA}"/></clipPath><g clip-path="url(#cb)">${luz('M-306 962C-306 934 -150 920 0 920C150 920 306 934 306 962','#4a2100',24,8,.6)}</g></g></g>`;
// A joia (dono, 26/12: "precisa joia na coroa"): safira lapidada em seis lados, com engaste de ouro, como a da coroa do King e a da coroa do baú.
// Azul na peça da slot e na capa do passaporte; nas outras representações (o carimbo), só o relevo, sem cor (dono, 26/12).
// A ponta de baixo encosta na linha da faixa, sem passar (dono, 27/12: "quero que fique só tocando, sem passar"): 646 + 143 de altura + 11 de contorno = 800, o alto da faixa no meio.
const JX=0,JY=646,hexa=(w,h)=>[[0,-h],[w,-h*.5],[w,h*.5],[0,h],[-w,h*.5],[-w,-h*.5]].map(([x,y])=>[JX+x,JY+y]),liga=l=>`M${l.map(p=>p.map(v=>v.toFixed(1)).join(' ')).join('L')}Z`;
const FORA=hexa(82,112),MESA=hexa(46,64);
const AZUL={facetas:['#2fb4ff','#0a6fe0','#0650bd','#0a5fd0','#1f9dff','#8fe0ff'],fundo:'#04246e',mesa:['#3cb8ff','#0d78ea','#0550c4'],brilho:'#c8f1ff',fio:'#7fd4ff'};
const RELEVO={facetas:['#ffe27a','#e39a1c','#b5670a','#c97c10','#f7c040','#fff2ae'],fundo:'#8a4305',mesa:['#ffd75a','#f3ae28','#d98a14'],brilho:'#fff6c4',fio:'#ffeea0'};
const joia=({facetas:FACETAS,fundo,brilho,fio})=>`<g id="joia"><path d="${liga(hexa(112,150))}" fill="#a85505" stroke="#a85505" stroke-width="14" stroke-linejoin="round" opacity=".55" ${borra(8)} transform="translate(5 9)"/>
 <path d="${liga(hexa(106,143))}" fill="${MARROM}" stroke="${MARROM}" stroke-width="22" stroke-linejoin="round"/><path d="${liga(hexa(106,143))}" fill="url(#engaste)" stroke="url(#engaste)" stroke-width="6" stroke-linejoin="round"/>
 <path d="M${JX-103} ${JY+66}V${JY-68}L${JX} ${JY-137}L${JX+103} ${JY-68}" fill="none" stroke="#fff3a8" stroke-width="9" stroke-linejoin="round" ${borra(2.5)}/>
 <path d="${liga(FORA)}" fill="${fundo}" stroke="#4a2100" stroke-width="13" stroke-linejoin="round"/>${FACETAS.map((c,i)=>`<path d="${liga([FORA[i],FORA[(i+1)%6],MESA[(i+1)%6],MESA[i]])}" fill="${c}" stroke="${c}" stroke-width="1.5"/>`).join('')}
 <path d="${liga(MESA)}" fill="url(#mesa)"/><path d="${liga([MESA[5],MESA[0],[JX+20,JY-50],[JX-46,JY+14]])}" fill="${brilho}" opacity=".55"/><path d="${liga(MESA)}" fill="none" stroke="${fio}" stroke-width="4" stroke-linejoin="round" opacity=".8"/></g>`;
// Os três contornos vêm antes de tudo: a faixa encosta na boca sem risco escuro no meio.
const ENTALHE='M-380 470L-215 606Q-201 618 -190 606L-41 325L-32 290',ENTALHE2='M380 470L215 606Q201 618 190 606L41 325L32 290';
const fora=`<g id="fora">${contorno(CORPO)}<path d="${FAIXA}" fill="${MARROM}" stroke="${MARROM}" stroke-width="${2*TRACO}" stroke-linejoin="round"/>${BOLAS.map(([x,y,r])=>`<circle cx="${x}" cy="${y}" r="${r+TRACO}" fill="${MARROM}"/>`).join('')}</g>`;
const frente=pedra=>`<g id="frente"><clipPath id="cc"><path d="${CORPO}"/></clipPath><g clip-path="url(#cc)">${leque(CONE)}<path d="${CORPO}" fill="url(#alto)"/><path d="${CORPO}" fill="url(#pe)"/>
  ${luz(`M-355 ${866+D}L-424 558L-440 470`,'#f5a83c',26,5,.85)}${luz(`M355 ${866+D}L424 558L440 470`,'#f8aa38',30,5,.9)}
  ${luz(ENTALHE,'#efbb4e',56,5,.95)}${luz(ENTALHE2,'#eeb248',50,5,.9)}
  ${luz('M-374 512L-236 625Q-203 652 -177 620L-26 335','#fdef93',26,7)}${luz('M-368 520L-238 627Q-203 654 -178 623L-32 350','#fff8b8',11,4,.8)}
  ${luz('M374 512L236 625Q208 648 188 630','#fde283',28,7)}${luz('M364 522L240 624','#fff0a6',11,4,.8)}${luz('M172 610L30 345','#f6b435',18,6,.8)}
  ${BOLAS.map(([x,y,r])=>`<circle cx="${x*.985}" cy="${y+7}" r="${r+3}" fill="#b0600a" opacity=".5" ${borra(8)}/>`).join('')}</g>
 <clipPath id="cf"><path d="${FAIXA}"/></clipPath><g clip-path="url(#cf)"><path d="${FAIXA}" fill="url(#faixa)"/>
  ${luz(desceBase(372,862,742),'#b9780f',22,3,.95)}${luz(desceBase(364,887,767),'#fde57e',12,4,.75)}${luz(desceBase(350,948,831),'#fbdc6c',10,4,.45)}${luz(desceBase(348,967,850),'#ae5f12',20,2.5,.95)}
  ${luz(`M-368 ${870+D}V${950+D}`,'#f0ae55',18,5,.7)}${luz(`M368 ${870+D}V${950+D}`,'#f0a04a',18,5,.7)}</g>
 ${BOLAS.map(bola).join('')}${pedra?joia(pedra):''}</g>`;
// pedra: 'azul', 'relevo' (sem cor) ou nenhuma
export const SVG=(pedra='azul')=>{const P={azul:AZUL,relevo:RELEVO}[pedra];return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-570 96 1140 964"><defs>${[2,2.5,3,4,5,6,7,8].map(n=>`<filter id="b${n}" x="-30%" y="-30%" width="160%" height="160%" filterUnits="objectBoundingBox" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="${n}"/></filter>`).join('')}
${tons('faixa',[[-368,'#cf7f1e'],[-330,'#c86e07'],[-285,'#c46d08'],[-245,'#f0ae2a'],[-205,'#feea8c'],[-160,'#fff7b0'],[-120,'#fef29a'],[-80,'#fee368'],[-40,'#fddc59'],[0,'#fdd34a'],[40,'#f9bf32'],[80,'#f4ac25'],[120,'#ed9917'],[165,'#f0a321'],[205,'#d47d0d'],[245,'#a04900'],[285,'#973f00'],[325,'#d07208'],[368,'#cf7a1d']],-368,368)}
${tons('beira',[[-368,'#a95a18'],[-300,'#8f4410'],[-150,'#9e4f12'],[0,'#ae5e16'],[150,'#9f5012'],[300,'#8d4210'],[368,'#a25415']],-368,368)}
${tons('lados',[[-306,'#4a2100'],[-150,'#5a2a00'],[0,'#7a3a00'],[150,'#5c2b00'],[306,'#4a2100']],-306,306).replace(/#4a2100"/g,'#4a2100" stop-opacity=".75"').replace(/#5a2a00"|#5c2b00"/g,'$& stop-opacity=".5"').replace(/#7a3a00"/,'$& stop-opacity="0"')}
${desce('engaste',[[466,'#ffe27a'],[560,'#fcc93a'],[650,'#e99a14'],[758,'#c06406']])}${desce('mesa',(P||AZUL).mesa.map((c,i)=>[[548,610,676][i],c]))}
${desce('fundo',[[922,'#4a2100'],[952,'#653000'],[980,'#6d3503'],[1007,'#8e4705']])}
${desce('alto',[[330,'#ffdc50',.38],[480,'#ffd548',.30],[660,'#ffd23c',0]])}${desce('pe',[[742,'#c06a04',0],[866,'#b45f04',.42]])}</defs>${fora+(abraco?'':boca)+frente(P)}</svg>`;};
if(saida){const w=+largura,h=Math.round(w*964/1140),b=await chromium.launch(),p=await b.newPage({viewport:{width:w,height:h}});
 await p.setContent(`<style>*{margin:0}svg{display:block;width:${w}px;height:${h}px}</style>${SVG()}`);await p.screenshot({path:saida,omitBackground:true});await b.close();}
