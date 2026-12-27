// TESTE · capa, baú, moedas, escudo e esmeralda no traço da coroa e do passaporte (base.mjs).
//   node pecas.mjs pasta largura [nome...]
import {createRequire} from 'node:module';
import {MARROM,TRACO,novo,fecha,linha,roda,borra,corta,risco,cheio,contorno,circulo,espelho,cordao,bola,coroa,facetas} from './base.mjs';
const {chromium}=createRequire(import.meta.url)('playwright');

// ---- Moedas: três de frente, com vãos por onde a cor do medalhão aparece (dono, 26/12)
function moeda(x,y,r,{pedra='relevo',traco=TRACO}={}){
 const luz=[x-r*.7,y-r,x+r*.6,y+r],m=r*.86,d=r*.72;
 return contorno(circulo(x,y,r),traco)+cheio(circulo(x,y,r),linha(...luz,[[0,'#f3b431'],[1,'#a95906']]))
  +cordao(circulo(x,y,m),r*.27,luz,{borda:0})
  +cheio(circulo(x,y,d),MARROM,{a:.75})+cheio(circulo(x,y,d-r*.022),linha(x,y-d,x,y+d,[[0,'#8f4704'],[.5,'#b5670b'],[1,'#dd9019']]))
  +corta(circulo(x,y,d-r*.022),risco(circulo(x,y,d),'#7a3a04',r*.16,{b:+(r*.045).toFixed(1),a:.65,y:r*.045})+risco(circulo(x,y,d-r*.03),'#ffe27e',r*.035,{b:+(r*.014).toFixed(1),a:.8,y:-r*.03}))
  +`<g opacity=".6" ${borra(+(r*.035).toFixed(1))} transform="translate(${r*.02} ${r*.055})"><path d="M${x-r*.40} ${y+r*.33}L${x-r*.46} ${y-r*.12}L${x} ${y-r*.42}L${x+r*.46} ${y-r*.12}L${x+r*.40} ${y+r*.33}Q${x} ${y+r*.46} ${x-r*.40} ${y+r*.33}Z" fill="#6e3003"/></g>`
  +coroa(x,y-r*.02,r*1.16,{pedra});
}
function moedas(){
 const r=262,s=1000-2*r-8,topo=r,alto=s*.866;novo();
 return fecha([-540,-40,1080,1040],[[0,topo],[s/2,topo+alto],[-s/2,topo+alto]].map(([x,y],i)=>moeda(x,y,r)).join(''));
}

// ---- Escudo: a mesma silhueta, aro com rebites, quatro campos de azul liso, cruz e a coroa do medalhão com sombra leve (sem joia, como estava)
function escudo(){
 novo();
 const M='M0 52C95 128 215 158 338 150Q352 150 353 166C356 250 365 340 365 445C365 660 228 822 0 924C-228 822 -365 660 -365 445C-365 340 -356 250 -353 166Q-352 150 -338 150C-215 158 -95 128 0 52Z';
 const luz=[-380,40,330,900],MY=452,q=(x,y,c)=>cheio(`M${x<0?-420:0} ${y<0?0:MY}H${x<0?0:420}V${y<0?MY:1000}H${x<0?-420:0}Z`,c);
 const claro=linha(0,100,0,900,[[0,'#2c97f5'],[1,'#1470dc']]),fundo=linha(0,100,0,900,[[0,'#1261cf'],[1,'#0a49ad']]);
 const campo=corta(M,q(-1,-1,claro)+q(1,-1,fundo)+q(-1,1,fundo)+q(1,1,claro)+risco(M,'#03215f',150,{b:16,a:.55,y:12}));
 const V='M-56 40C-44 240 -42 330 -42 452C-42 600 -44 760 -54 960L54 960C44 760 42 600 42 452C42 330 44 240 56 40Z',H='M-400 396C-250 408 -120 412 0 412C120 412 250 408 400 396L400 508C250 496 120 492 0 492C-120 492 -250 496 -400 508Z';
 const barra=(d,x1,y1,x2,y2)=>cheio(d,'#031c55',{b:12,a:.5,x:5,y:14})+contorno(d,8)+cheio(d,linha(x1,y1,x2,y2,[[0,'#ffe482'],[.3,'#fdd049'],[.65,'#f2a922'],[1,'#c9760d']]));
 const cruz=corta(M,barra(V,-50,0,50,0)+risco('M-45 60C-34 240 -31 330 -31 452C-31 600 -33 760 -43 940','#fff4a8',9,{b:2.5,a:.8})+barra(H,0,402,0,502)+risco('M-390 410C-250 420 -120 424 0 424C120 424 250 420 390 410','#fff4a8',9,{b:2.5,a:.8}));
 const pontos=[[0,52],[-172,142],[172,142],[-346,163],[346,163],[-362,330],[362,330],[-357,520],[357,520],[-286,700],[286,700],[-150,834],[150,834],[0,924]];
 const R=162;
 return fecha([-460,-30,920,1050],risco(M,MARROM,92+2*TRACO)+campo+cruz+corta(M,risco(M,'#04235f',96,{b:9,a:.45,y:10}))+cordao(M,92,luz,{borda:9})+pontos.map(([x,y])=>bola(x,y,18)).join('')
  +cheio(circulo(6,MY+20,R+34),'#3a1503',{b:16,a:.5})+cordao(circulo(0,MY,R),58,[-150,300,130,620],{borda:11})
  +cheio(circulo(0,MY,R-28),MARROM)+cheio(circulo(0,MY,R-33),linha(0,320,0,590,[[0,'#cc7a12'],[.5,'#eba323'],[1,'#fccb45']]))+corta(circulo(0,MY,R-33),risco(circulo(0,MY,R-28),'#7a3a04',34,{b:9,a:.55,y:8}))
  +`<g opacity=".55" ${borra(8)}><ellipse cx="4" cy="${MY+68}" rx="86" ry="20" fill="#6e3003"/></g>`+coroa(0,MY-4,214));
}

// ---- Esmeralda: aro de ouro com pedras, a esmeralda lapidada em faces lisas e as duas setas da troca
function esmeralda(){
 novo();const R=414,W=126,r=344,luz=[-330,-420,300,430];
 const V=['#7dff95','#2bea66','#0bd34c','#02b63f','#019a35','#01812d','#016a25'],{corpo,topo}=facetas(0,0,r,8,V,{mesa:.70,fio:'#d2ffd8',fino:.13});
 const cores=['#e8323c','#f0503c','#f4783a','#f59a34','#f2c22e','#9ccf2e','#33bf55','#17b9a0','#1fa9e0','#2f8df0','#3d63ea','#6a48e6','#a13fe0','#e23fc0','#ee3f8e','#e93560'];
 const pedra=(x,y,c)=>`<circle cx="${x}" cy="${y}" r="35" fill="#8a4305"/><circle cx="${x}" cy="${y}" r="29" fill="${c}"/><circle cx="${x}" cy="${y}" r="29" fill="${roda(x,y,30,[[0,'#ffffff',.0],[.62,'#000000',0],[1,'#14062a',.45]])}"/><ellipse cx="${x-8}" cy="${y-11}" rx="12" ry="8" fill="#fff" opacity=".45" ${borra(2.5)}/>`;
 const SETA='M-232 6C-206 -92 -108 -146 48 -146L48 -204Q48 -222 64 -212L238 -108Q252 -99 238 -90L64 14Q48 24 48 6L48 -52C-60 -58 -150 -42 -206 14Q-228 34 -232 6Z';
 const seta=`<g transform="translate(0 -14)">${cheio(SETA,'#022a14',{b:12,a:.65,x:5,y:15})}${contorno(SETA,13).replaceAll(MARROM,'#03461f')}${cheio(SETA,linha(0,-210,0,20,[[0,'#ffffff'],[.5,'#f1fff0'],[1,'#b9efc2']]))}${risco('M-206 -10C-170 -84 -84 -122 58 -124','#ffffff',12,{b:3,a:.9})}</g>`;
 return fecha([-500,-500,1000,1000],contorno(circulo(0,0,R+W/2),TRACO)+cheio(circulo(0,0,r+10),'#02361a')+corpo+cheio(topo,linha(-160,-200,150,220,[[0,'#0cc34a'],[.5,'#02a03a'],[1,'#017a2c']]))+risco(topo,'#9df5b0',4,{a:.35})
  +corta(circulo(0,0,r+8),risco(circulo(0,0,r+10),'#012a14',44,{b:12,a:.6,y:8}))
  +seta+`<g transform="rotate(180)"><g>${cheio(SETA,'#022a14',{b:12,a:.65,x:-5,y:-29+0})}${contorno(SETA,13).replaceAll(MARROM,'#03461f')}${cheio(SETA,linha(0,-210,0,20,[[0,'#b9efc2'],[.5,'#f1fff0'],[1,'#ffffff']]))}</g></g>`
  +cordao(circulo(0,0,R),W,luz,{borda:10})+cores.map((c,i)=>{const a=i*Math.PI/8;return pedra(+(Math.sin(a)*R).toFixed(1),+(-Math.cos(a)*R).toFixed(1),c);}).join(''));
}

// ---- Capa: de frente, pano liso com dobras macias, barra de ouro e o broche com a pedra da coroa
function capa(){
 novo();
 // O pano dos ombros para baixo, 10% mais comprido: a capa ocupa quase a altura do baú (dono, 25/12: "mais altas")
 const cai=d=>d.replace(/(-?[\d.]+) (-?[\d.]+)/g,(_,x,y)=>`${x} ${y>240?(240+(y-240)*1.1).toFixed(1):y}`);
 const pano=(d,extra='')=>cheio(d,linha(-60,120,60,1020,[[0,'#f23a33'],[.45,'#dc1f28'],[1,'#ad0f1d']]))+corta(d,extra);
 // Forro: o lado de dentro, no vão
 const FORRO=cai('M-150 190L150 190C180 420 220 660 262 846C170 896 80 912 0 912C-80 912 -170 896 -262 846C-220 660 -180 420 -150 190Z');
 const forro=contorno(FORRO)+cheio(FORRO,linha(0,200,0,940,[[0,'#4c0710'],[.55,'#760c18'],[1,'#8f111e']]))+corta(FORRO,risco(cai('M-70 260C-60 520 -84 760 -110 940'),'#3a040c',46,{b:16,a:.8})+risco(cai('M66 260C64 520 84 760 104 940'),'#3a040c',46,{b:16,a:.8})+risco(cai('M0 300C4 560 0 760 0 940'),'#a81a28',44,{b:16,a:.7}));
 const barraFundo=corta(FORRO,cordao(cai('M-330 800C-200 878 -90 890 0 890C90 890 200 878 330 800'),42,[0,920,0,990],{borda:7}));
 // Folha direita (a esquerda é o espelho, com a luz trocada)
 const FOLHA=cai('M44 226C66 430 110 640 196 846Q206 872 236 868C330 852 420 806 492 744Q504 732 498 716C440 560 392 400 356 208L200 150Z');
 const FRENTE=cai('M60 200C82 432 128 636 212 836Q218 850 236 846C326 830 410 788 540 676');
 const folha=lado=>contorno(FOLHA)+pano(FOLHA,risco(cai('M356 250C392 430 440 580 500 730'),lado>0?'#8f0a18':'#a80f1d',70,{b:20,a:.75})+risco(cai('M206 240C226 440 270 640 330 860'),'#8f0a18',34,{b:15,a:.8})+risco(cai('M150 240C176 440 220 640 282 860'),lado>0?'#f8524a':'#ff6a5c',30,{b:13,a:.8})+risco(cai('M286 240C312 440 362 620 424 800'),lado>0?'#f0443f':'#ff6a5c',34,{b:15,a:.75})+risco(cai('M70 240C92 430 138 640 224 850'),'#7d0814',40,{b:12,a:.6,x:34}))+corta(FOLHA,cordao(FRENTE,50,[60,240,470,920],{borda:7}));
 // Pala dos ombros
 const PALA='M0 236C40 214 74 190 100 158L214 84C300 116 366 172 398 236Q404 250 392 260L366 284Q354 294 338 290C230 262 120 262 22 296L0 300Z',BARRA='M-20 278C110 238 240 238 430 288';
 const pala=lado=>corta(FOLHA,cheio(PALA,'#4c0510',{b:14,a:.6,y:22}))+contorno(PALA)+pano(PALA,risco('M150 120C230 150 300 190 350 240',lado>0?'#fb5a50':'#ff7566',34,{b:13,a:.8})+risco('M110 160C190 190 260 210 330 240','#a30d1b',22,{b:10,a:.6}))+corta(PALA,cordao(BARRA,46,[0,220,0,300],{borda:7}));
 // Gola em pé: a boca escura e as duas abas que se encontram no broche
 const BOCA='M-206 66C-150 20 150 20 206 66C190 130 90 200 0 214C-90 200 -190 130 -206 66Z',ABA='M0 246C-4 216 10 196 34 184C110 148 166 108 188 62Q196 44 214 54C236 70 250 92 252 118C226 170 120 226 34 252Q4 262 0 246Z';
 const gola=contorno('M-212 60C-150 6 150 6 212 60L252 118L0 250L-252 118Z',TRACO)+cheio('M-212 60C-150 6 150 6 212 60L252 118L0 250L-252 118Z','#8f111e')+cheio(BOCA,linha(0,20,0,214,[[0,'#7e0e1b'],[1,'#3d050d']]))+risco('M-206 60C-150 18 150 18 206 60','#e2323a',16,{b:4,a:.9});
 const aba=lado=>contorno(ABA,9)+pano(ABA,risco('M30 214C120 176 196 124 222 74',lado>0?'#fb5a50':'#ff7f70',24,{b:9,a:.9})+risco('M20 250C120 214 220 160 250 116','#980c1a',20,{b:8,a:.8}));
 const lados=f=>`<g transform="scale(-1 1)">${f(-1)}</g>${f(1)}`;
 // Broche: engaste redondo de ouro e a safira em seis lados
 const hexa=(w,h,y=232)=>`M0 ${y-h}L${w} ${y-h*.5}V${y+h*.5}L0 ${y+h}L${-w} ${y+h*.5}V${y-h*.5}Z`,pt=(w,h)=>[[0,232-h],[w,232-h*.5],[w,232+h*.5],[0,232+h],[-w,232+h*.5],[-w,232-h*.5]],F=pt(38,44),T=pt(21,25),AZ=['#2fb4ff','#0a6fe0','#0650bd','#0a5fd0','#1f9dff','#8fe0ff'];
 const broche=cheio(circulo(4,244,76),'#3a040c',{b:12,a:.6})+cordao(circulo(0,232,56),34,[-60,170,50,300],{borda:9})+cheio(circulo(0,232,44),'#8a4305')+cheio(hexa(38,44),'#04246e')+AZ.map((c,i)=>`<path d="M${F[i]}L${F[(i+1)%6]}L${T[(i+1)%6]}L${T[i]}Z" fill="${c}"/>`).join('')+cheio(hexa(21,25),linha(0,206,0,258,[[0,'#3cb8ff'],[1,'#0550c4']]))+risco(hexa(21,25),'#7fd4ff',2.5,{a:.8});
 return fecha([-540,-10,1080,1050],forro+barraFundo+lados(folha)+gola+lados(pala)+lados(aba)+broche);
}

// ---- Baú: de frente, vermelho com filete de ouro como a capa do passaporte. A coroa continua um objeto de verdade, tombada e meio enterrada nas moedas (dono, 26/12)
function gema(x,y,r,gira=0){const T=['#8fe4ff','#2fb4ff','#0f86f2','#0a62d8','#0547b4','#04328c'],g=gira*Math.PI/180,{corpo,topo}=facetas(x,y,r,4,T,{mesa:.56,gira,fio:'#bfeaff'}),borda='M'+[...Array(8)].map((_,i)=>[x+Math.sin(g+i*Math.PI/4)*r,y-Math.cos(g+i*Math.PI/4)*r].map(v=>v.toFixed(1)).join(' ')).join('L')+'Z';return contorno(borda,9)+corpo+cheio(topo,linha(x-r*.4,y-r*.5,x+r*.4,y+r*.5,[[0,'#4fc4ff'],[.5,'#1486f0'],[1,'#0650c4']]))+risco(topo,'#a5e4ff',3,{a:.6});}
function bau(){
 novo();const verm=(y1,y2)=>linha(0,y1,0,y2,[[0,'#ee3a36'],[.5,'#cf1b26'],[1,'#a20d1b']]);
 // Tampa aberta, vista por dentro
 const FORA='M-452 500L-478 232C-482 96 -330 14 0 14C330 14 482 96 478 232L452 500Z',DENTRO='M-386 500L-404 248C-404 150 -276 92 0 92C276 92 404 150 404 248L386 500Z',MEIO='M-420 500L-440 240C-440 124 -304 54 0 54C304 54 440 124 440 240L420 500';
 const tampa=contorno(FORA)+cheio(FORA,verm(10,500))+corta(FORA,risco('M-452 500L-468 232C-470 104 -326 28 0 28C326 28 470 104 468 232L452 500','#ff7a68',13,{b:4,a:.75}))+cordao(MEIO,30,[-300,40,300,500],{borda:7})
  +contorno(DENTRO,7)+cheio(DENTRO,linha(0,90,0,500,[[0,'#5a0812'],[.6,'#8a101d'],[1,'#6a0a15']]))+corta(DENTRO,risco('M-404 500L-404 248C-404 150 -276 92 0 92C276 92 404 150 404 248L404 500','#2d0308',60,{b:18,a:.7})+risco('M-250 190C-120 150 120 150 250 190','#c0222f',40,{b:20,a:.5}));
 // Tesouro
 const m=(x,y,r=82)=>moeda(x,y,r,{pedra:'',traco:9});
 const tesouro=m(-300,440,74)+m(300,440,74)+m(-196,372,74)+m(204,372,74)+m(-86,338,70)+m(100,340,70)
  +cheio('M-190 470L-150 300L170 300L200 470Z','#4a1a02',{b:16,a:.35})+coroa(18,318,420,{pedra:'azul',gira:9})
  +m(-352,500,72)+m(352,500,72)+gema(-262,456,74,8)+gema(282,452,74,-10)+m(-150,494,84)+m(172,498,84)+m(6,512,90)+gema(92,540,56,14)+m(-250,540,70)+m(268,546,70);
 // Caixa
 const CAIXA='M-452 560H452L424 892Q420 926 386 926H-386Q-420 926 -424 892Z',BEIRA='M-484 520Q-484 496 -460 496H460Q484 496 484 520V566Q484 590 460 590H-460Q-484 590 -484 566Z';
 const FILETE='M-408 640H408L388 860Q386 882 364 882H-364Q-386 882 -388 860Z';
 const caixa=contorno(CAIXA)+cheio(CAIXA,verm(560,926))+corta(CAIXA,risco('M-470 604H470','#5a0610',44,{b:14,a:.6})+risco('M-420 926H420','#7a0713',50,{b:18,a:.6}))
  +cordao(FILETE,24,[-300,620,300,890],{borda:6})
  +corta(CAIXA,cheio(BEIRA,'#3a040a',{b:12,a:.5,y:14}))+contorno(BEIRA)+cheio(BEIRA,verm(490,590))+risco('M-452 512H452','#ff8a76',11,{b:4,a:.8})+cordao('M-470 566H470',20,[0,550,0,580],{borda:6});
 const letra=(cor,x,y,b)=>`<text x="${x}" y="${818+y}" text-anchor="middle" font-family="Georgia,'DejaVu Serif',serif" font-weight="700" font-size="150" letter-spacing="14" fill="${cor}" ${b?borra(b):''}>RICO</text>`;
 const nome=letra('#5a0610',4,8,3)+letra('#ff8a72',-3,-4,1.5)+letra('#d8232c',0,0,0);
 // Fecho: escudo de ouro com o rosto do elefante em relevo
 const FECHO='M-74 508H74Q88 508 88 524C90 600 62 654 0 690C-62 654 -90 600 -88 524Q-88 508 -74 508Z';
 // Rosto do elefante gravado: orelhas abertas, testa, tromba e presas
 const ORELHA='M-14 548C-30 526 -62 526 -68 552C-73 578 -56 606 -34 604C-24 603 -18 594 -16 584Z',CARA='M0 532C20 532 29 548 28 566C27 582 20 590 17 602C14 620 17 634 27 636C34 637 36 630 34 625C46 632 40 654 22 654C2 654 -8 634 -10 612C-11 598 -20 590 -27 576C-34 556 -24 532 0 532Z';
 const elefante=`<g transform="translate(0 -8)">${cheio(ORELHA+CARA,'#7a3a04',{b:3,a:.8,y:5})}${espelho(contorno(ORELHA,3.5)+cheio(ORELHA,'#f2ab22'))}${contorno(CARA,3.5)}${cheio(CARA,'#ffd758')}<circle cx="-12" cy="566" r="4.500" fill="${MARROM}"/><circle cx="13" cy="566" r="4.500" fill="${MARROM}"/></g>`;
 const fecho=cheio(FECHO,'#3a040a',{b:12,a:.6,y:14})+contorno(FECHO,10)+cheio(FECHO,linha(-70,510,70,680,[[0,'#ffe47e'],[.4,'#fbc53a'],[1,'#c9750d']]))+risco('M-70 520H70','#fff6b8',8,{b:3,a:.8})+elefante;
 return fecha([-520,-20,1040,980],tampa+corta('M-540 -100H540V560H-540Z',tesouro)+caixa+nome+fecho);
}
export const PECAS={moeda:moedas,escudo,joia:esmeralda,capa,bau};
const [,,pasta,larg='1536',...quais]=process.argv;
const b=await chromium.launch();
await Promise.all((quais.length?quais:Object.keys(PECAS)).map(async q=>{const s=PECAS[q](),[, ,w,h]=s.match(/viewBox="([^"]+)"/)[1].split(' ').map(Number),W=+larg,H=Math.round(W*h/w),p=await b.newPage({viewport:{width:W,height:H}});
 await p.setContent(`<style>*{margin:0}svg{display:block}body>svg{width:${W}px;height:${H}px}</style>${s}`);await p.screenshot({path:`${pasta}/${q}.png`,omitBackground:true});}));
await b.close();
