// TESTE · mede o formato no navegador, em unidades do palco a partir do centro da roda. Uso, com o site servido:
//   node testes/slot-na-roleta/conferir.cjs http://127.0.0.1:4181/site/
const {chromium}=require('playwright');const url=process.argv[2]||'http://127.0.0.1:4181/site/';
const erros=[];const diz=(tela,nome,ok,valor)=>{console.log(`${ok?'ok   ':'ERRO '} ${tela} ${nome}: ${valor}`);if(!ok)erros.push(nome);};
async function tela(b,w,h){
 const p=await (await b.newContext({viewport:{width:w,height:h},hasTouch:true,isMobile:true})).newPage(),t=w+'x'+h;
 p.on('pageerror',e=>diz(t,'erro de página',false,e.message));
 await p.goto(url);await p.waitForFunction('window.__fc&&document.querySelector(".tr-espia")');await p.waitForTimeout(900);
 await p.locator('.park-daily-button').click({force:true});await p.locator('.park-daily-button.is-primary').click();await p.waitForTimeout(2200);
 await p.evaluate(()=>{window.__q=e=>{const s=document.querySelector('.park-circus-stage'),o=s.getBoundingClientRect(),z=o.width/s.offsetWidth,r=(typeof e==='string'?s.querySelector(e):e).getBoundingClientRect();return [(r.x+r.width/2-o.x)/z-226.5,(r.y+r.height/2-o.y)/z-434,r.width/z,r.height/z];};});
 for(const aberta of [false,true]){
  if(aberta){await p.evaluate(()=>{window.__auto=true;document.querySelector('.park-circus-stage').classList.add('tr-aberta');const c=DOMTokenList.prototype.remove;DOMTokenList.prototype.remove=function(...a){if(window.__auto&&a[0]==='tr-aberta')return;return c.apply(this,a);};});await p.waitForTimeout(600);await p.waitForFunction(()=>!document.getAnimations().some(a=>a.transitionProperty==='scale'));}
  const m=await p.evaluate(()=>({numero:Math.min(...[...document.querySelectorAll('.park-wheel>span>b')].map(n=>{const q=__q(n);return Math.hypot(q[0],q[1])})),placa:__q('.tr-placa'),aro:__q('.tr-aro'),roda:__q('.park-wheel-rim'),ponta:__q('.park-wheel-pointer'),casas:[...document.querySelectorAll('.park-reels>.park-reel-cell')].map(__q),fitas:[0,1,2].map(i=>__q('.park-reel-fx-column.park-reel-shell-'+i)),pedacos:[...document.querySelectorAll('.tr-espia .park-tape-symbol')].map(__q),moldura:__fc.reelFrameBox(),visor:__q('.kr-factor'),}));
  const zr=aberta?1.02:1,z=.94*zr*(aberta?1.085:1),D=41.1/.94*z,A=166*z,T=t+(aberta?' aberta':' parada'),f=v=>v.map(n=>n.toFixed(1)).join(' '),perto=(a,b,d=.8)=>Math.abs(a-b)<=d;
  diz(T,'aro no centro da roda',perto(m.aro[0],m.placa[0])&&perto(m.aro[1],m.placa[1])&&perto(m.aro[2],332*z,1.5)&&perto(m.aro[3],332*z,1.5),f(m.aro));
  diz(T,'peça do meio no centro da roda',perto(m.casas[4][0],0)&&perto(m.casas[4][1],0),f(m.casas[4].slice(0,2)));
  diz(T,'colunas e linhas simétricas',[0,3,6].every(i=>perto(-m.casas[i][0],m.casas[i+2][0]))&&[0,1,2].every(i=>perto(-m.casas[i][1],m.casas[i+6][1])),f([m.casas[0][0],m.casas[2][0],m.casas[0][1],m.casas[6][1]]));
  // Um terço da área do círculo para cada fita; o brilho de cada uma vai da divisa ao aro.
  const terco=2*(D*Math.sqrt(A*A-D*D)+A*A*Math.asin(D/A))/(Math.PI*A*A);
  diz(T,'cada fita com um terço do miolo',perto(terco*100,33.3,.6)&&perto(m.fitas[1][0],0)&&perto(m.fitas[1][2],2*D,1)&&[0,2].every(i=>perto(m.fitas[i][2],A-D,1)&&perto(Math.abs(m.fitas[i][0]),(A+D)/2,1)),(terco*100).toFixed(1)+'% no meio, larguras '+f(m.fitas.map(c=>c[2])));
  diz(T,'vão entre colunas parecido com o vão entre linhas',Math.abs((m.casas[1][0]-m.casas[0][0])-(m.casas[3][1]-m.casas[0][1]))<4.4,f([m.casas[1][0]-m.casas[0][0],m.casas[3][1]-m.casas[0][1]]));
  if(aberta)diz(T,'roda inteira dentro da tela',m.roda[2]/2<=226.5,f([m.roda[2]/2]));
  diz(T,'miolo não cobre os números',m.numero-16.4*zr>=172*z-.3,f([m.numero-16.4*zr,172*z]));
  diz(T,'cometas correm o aro',perto(m.moldura.width,332*.94*1.02*1.085,1)&&perto(m.moldura.x+m.moldura.width/2,226.5,1)&&perto(m.moldura.y+m.moldura.height/2,434,1),f([m.moldura.x+m.moldura.width/2-226.5,m.moldura.y+m.moldura.height/2-434,m.moldura.width]));
  diz(T,'visor fora da roda',m.visor[1]-m.visor[3]/2>=219*zr-14,f([m.visor[1]-m.visor[3]/2,m.ponta[1]-m.ponta[3]/2]));
 }
 // Giros de verdade: luz do prêmio em cima da peça e pedaços sempre diferentes das peças vizinhas.
 await p.evaluate(()=>{window.__auto=false;window.__r={luz:0,desvio:0,grades:new Set(),repete:0,pulo:0,giros:0};const s=document.querySelector('.park-circus-stage'),R=window.__r,cel=[...s.querySelectorAll('.park-reels>.park-reel-cell')];
  setInterval(()=>{
   const cs=cel.map(__q);
   for(const o of s.querySelectorAll('.kr-trio .kr-orb')){const c=__q(o);if(c[2]<20)continue;const d=Math.min(...cs.map(k=>Math.hypot(k[0]-c[0],k[1]-c[1])));
    // O círculo verde da troca anda de uma casa à outra; só a partida e a chegada têm de bater.
    if(o.classList.contains('kr-green')){R.verde=(R.verde||0)+1;if(d<1.5)R.verdeCerto=(R.verdeCerto||0)+1;continue;}
    R.luz++;R.desvio=Math.max(R.desvio,d);}
   if(cel.some(c=>c.dataset.physicalMoving||c.classList.contains('kr-out'))||s.querySelector('.kr-trio')){R.ant='';return;}
   if([...s.querySelectorAll('.tr-espia')].some(n=>n.style.visibility==='hidden'))R.repete++;
   const g=cel.map(c=>+c.querySelector('[data-sym]').dataset.reelSymbol),v=[0,1].map(q=>[...s.querySelectorAll('.tr-espia[data-ponta="'+q+'"] .park-tape-symbol')].map(n=>+n.dataset.reelSymbol)),k=g+'|'+v;
   if(k!==R.ant){R.ant=k;R.desde=performance.now();return;}
   if(performance.now()-R.desde<450||R.grades.has(k))return;R.grades.add(k);
   if([0,1].some(q=>new Set(v[q]).size<3||v[q].some(x=>g.slice(q*6,q*6+3).includes(x)))){R.repete++;(R.quais??=[]).push(k);}
  },40);__fc.toggleAuto();});
 await p.waitForTimeout(28000);
 const r=await p.evaluate(()=>({...__r,grades:__r.grades.size}));
 diz(t,'pedaços nunca repetem a linha vizinha',r.grades>2&&!r.repete,r.grades+' grades, '+r.repete+' repetidas '+(r.quais||''));
 diz(t,'círculo da troca sai e chega na casa',!r.verde||r.verdeCerto/r.verde>.5,(r.verdeCerto||0)+' de '+(r.verde||0)+' medidas no centro da casa');
 diz(t,'luz do prêmio em cima da peça',r.desvio<1.5,r.luz+' medidas, maior desvio '+r.desvio.toFixed(2));
}
(async()=>{const b=await chromium.launch();await Promise.all([[390,844],[360,640],[430,932],[768,1024]].map(([w,h])=>tela(b,w,h)));await b.close();console.log(erros.length?erros.length+' ERRO(S)':'TUDO CERTO');process.exit(erros.length?1:0);})().catch(e=>{console.log(e);process.exit(1);});
