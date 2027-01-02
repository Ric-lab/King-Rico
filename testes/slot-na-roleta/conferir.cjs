// TESTE · mede o formato no navegador, em unidades do palco a partir do centro da roda. Uso, com o site servido:
//   node testes/slot-na-roleta/conferir.cjs http://127.0.0.1:4181/site/ [390x844,360x640]
const {chromium}=require('playwright');const url=process.argv[2]||'http://127.0.0.1:4181/site/';
const erros=[];const diz=(tela,nome,ok,valor)=>{console.log(`${ok?'ok   ':'ERRO '} ${tela} ${nome}: ${valor}`);if(!ok)erros.push(nome);};
async function tela(b,w,h){
 const p=await (await b.newContext({viewport:{width:w,height:h},hasTouch:true,isMobile:true})).newPage(),t=w+'x'+h;
 p.on('pageerror',e=>diz(t,'erro de página',false,e.message));
 await p.goto(url);await p.waitForFunction('window.__fc&&document.querySelector(".tr-espia")');await p.waitForTimeout(900);
 await p.locator('.park-daily-button').click({force:true});await p.locator('.park-daily-button.is-primary').click();await p.waitForTimeout(2200);
 await p.evaluate(()=>{window.__q=e=>{const s=document.querySelector('.park-circus-stage'),o=s.getBoundingClientRect(),z=o.width/s.offsetWidth,r=(typeof e==='string'?s.querySelector(e):e).getBoundingClientRect();return [(r.x+r.width/2-o.x)/z-226.5,(r.y+r.height/2-o.y)/z-422,r.width/z,r.height/z];};});
 for(const aberta of [false,true]){
  if(aberta){await p.evaluate(()=>{window.__auto=true;document.querySelector('.park-circus-stage').classList.add('tr-aberta','tr-apurando');const c=DOMTokenList.prototype.remove;DOMTokenList.prototype.remove=function(...a){if(window.__auto&&(a[0]==='tr-aberta'||a[0]==='tr-apurando'&&!window.__saiu))return;return c.apply(this,a);};});await p.waitForTimeout(600);await p.waitForFunction(()=>!document.getAnimations().some(a=>a.transitionProperty==='scale'||a.animationName==='trSalta'));}
  const m=await p.evaluate(()=>({numero:Math.min(...[...document.querySelectorAll('.park-wheel>span>b')].map(n=>{const q=__q(n);return Math.hypot(q[0],q[1])})),placa:__q('.tr-placa'),aro:__q('.tr-aro'),roda:__q('.park-wheel-rim'),ponta:__q('.park-wheel-pointer'),casas:[...document.querySelectorAll('.park-reels>.park-reel-cell')].map(__q),fitas:[0,1,2].map(i=>__q('.park-reel-fx-column.park-reel-shell-'+i)),pedacos:[...document.querySelectorAll('.tr-espia .park-tape-symbol')].map(__q),toque:Object.keys(__fc._pulse||{}).join(),visor:__q('.kr-factor'),folga:parseFloat(getComputedStyle(document.querySelector('.park-reels')).scale)}));
  // Com as fitas girando a roda vai a 1,068 e a slot a 1,1065 da medida 1 (1,1225, a slot parada da V-97 à V-104); parada ela fica a 0,93, para a roleta ser larga (dono, 29/12). n é o tamanho do número contra o de 19 daquela época.
  const zr=aberta?1.068:1,z=1.0181*1.1225*(aberta?1.1065:.93),n=28/19*(aberta?.46:1),g=m.folga,L=2*166/3*z*g,T=t+(aberta?' aberta':' parada'),f=v=>v.map(q=>q.toFixed(1)).join(' '),perto=(a,b,d=.8)=>Math.abs(a-b)<=d;
  diz(T,'aro no centro da roda',perto(m.aro[0],m.roda[0])&&perto(m.aro[1],m.roda[1])&&perto(m.placa[0],m.aro[0])&&perto(m.placa[1],m.aro[1])&&perto(m.placa[2],342*.985*z,1.5)&&perto(m.aro[2],332*z,1.5)&&perto(m.aro[3],332*z,1.5),f(m.aro));
  diz(T,'peça do meio no centro da roda',perto(m.casas[4][0],0)&&perto(m.casas[4][1],0),f(m.casas[4].slice(0,2)));
  diz(T,'colunas e linhas simétricas',[0,3,6].every(i=>perto(-m.casas[i][0],m.casas[i+2][0]))&&[0,1,2].every(i=>perto(-m.casas[i][1],m.casas[i+6][1])),f([m.casas[0][0],m.casas[2][0],m.casas[0][1],m.casas[6][1]]));
  // Três fitas da mesma largura (dono), de aro a aro, menos a folga de 5 px que a V-63 reservou em volta das peças.
  diz(T,'três fitas iguais em largura',m.fitas.every((c,i)=>perto(c[2],L,.6*zr)&&perto(c[0],(i-1)*L,.6*zr)),f(m.fitas.map(c=>c[2])));
  diz(T,'as três fitas vão de aro a aro',perto(m.fitas.reduce((a,c)=>a+c[2],0),m.aro[2]*g,1.5)&&g>.94&&g<.975,f([m.fitas.reduce((a,c)=>a+c[2],0),m.aro[2]]));
  diz(T,'peças laterais à mesma distância do meio',m.casas.every((c,i)=>perto(c[0],(i%3-1)*100.6/1.0181*z*g,.6)),f(m.casas.slice(0,3).map(c=>c[0])));
  // Conta grossa, pela caixa da letra; a tinta de cada número, com folga de 1,5, é medida mais abaixo em todo zoom.
  diz(T,'miolo não cobre os números',m.numero-7.5*n*zr>=m.placa[2]/2+.6,f([m.numero-7.5*n*zr,m.placa[2]/2]));
  // Roleta larga com tudo parado (dono, 29/12: "tudo parado ela é maior como era antes"): a faixa colorida, do aro à slot, tem os 38 da V-96.
  if(!aberta)diz(T,'faixa da roleta larga',217-m.placa[2]/2>=37.5,(217-m.placa[2]/2).toFixed(1));
  // Ponteiro engastado no aro: a ponta entra pouco na faixa e nunca chega ao número.
  diz(T,'ponteiro pequeno e longe do número',m.ponta[2]<=18*zr&&-(m.ponta[1]+m.ponta[3]/2)>=m.numero+7.45*n*zr+2,f([m.ponta[2],-(m.ponta[1]+m.ponta[3]/2),m.numero+7.45*n*zr]));
  // Regras dos efeitos (LEIA-ME.md): no toque do SPIN, só a onda que sai do botão.
  diz(T,'toque no SPIN com um desenho só',m.toque==='wave',m.toque);
  // A roda no maior tamanho não passa por trás do visor.
  diz(T,'visor fora da roda no maior zoom',m.visor[1]-m.visor[3]/2>=221*1.3*.86-11.5+3,f([m.visor[1]-m.visor[3]/2,221*1.3*.86-11.5]));
 }
 // Câmera: os quatro níveis da oficial, o suspense, a esmeralda, as três trincas seguidas e o prêmio grande, sempre em volta do centro e sem tapar os números.
 // Números (dono, 26/12: "estão invadindo espaços"): a menor folga dos doze, com contorno, até o aro, a slot e a divisa, em pontos da roda, e até a beira da tela, em px.
 // Base (dono, 26/12): o visor encosta no terceiro aro do piso, no mesmo lugar em todas as cenas, e deixa o SPIN livre.
 {const c=await p.evaluate(async()=>{const s=document.querySelector('.park-circus-stage'),guarda=[s.dataset.camera,s.dataset.zoom],espera=async()=>{await new Promise(r=>setTimeout(r,120));for(let n=0;n<60&&document.getAnimations().some(a=>a.transitionProperty==='scale'&&a.playState==='running');n++)await new Promise(r=>setTimeout(r,60));await new Promise(r=>requestAnimationFrame(r));},mede=()=>{const a=__q('.tr-aro'),k=__q('.park-wheel-rim')[2]/442,d=Math.min(...[...document.querySelectorAll('.park-wheel>span>b')].map(n=>{const q=__q(n);return Math.hypot(q[0],q[1]);})),f=document.querySelector('.park-circus-ambient').getBoundingClientRect(),cx=q=>document.querySelector(q).getBoundingClientRect(),texto=document.createRange();
    // Contadores presos ao aro, em pontos do palco: distância das dez peças até a beira da roda (menor e maior) e quanto sobra do trilho até a tela, o visor e o +1.000.
    const presos=visor=>{const w=cx('.park-wheel-rim'),u=w.width/442/(new DOMMatrix(getComputedStyle(document.querySelector('.kr-wheel')).transform).a)/parseFloat(getComputedStyle(document.querySelector('.kr-wheel')).scale),X=w.x+w.width/2,Y=w.y+w.height/2,ad=cx('.kr-hud-ad'),meia=17.5*u,longe=[],tela=[],doVisor=[];
     for(const c of document.querySelectorAll('.tr-contador')){const p=[...c.querySelectorAll('i')].map(n=>{const r=n.getBoundingClientRect();return [r.x+r.width/2,r.y+r.height/2];}),ponta=(a,b)=>[a[0]+(a[0]-b[0])/4,a[1]+(a[1]-b[1])/4],baixo=ponta(p[0],p[1]),alta=ponta(p[4],p[3]),raio=visor.height/2;
      longe.push(...p.map(q=>(Math.hypot(q[0]-X,q[1]-Y)-w.width/2)/u));tela.push(Math.min(alta[0],innerWidth-alta[0])-meia);
      doVisor.push(Math.hypot(Math.max(visor.x+raio-baixo[0],baixo[0]-visor.right+raio,0),baixo[1]-visor.y-raio)-raio-meia);}
     const raioAd=ad.width*.45;return [Math.min(...longe),Math.max(...longe),Math.min(...tela)/u,Math.min(...doVisor)/u,(Math.hypot(ad.x+ad.width/2-X,ad.y+raioAd-Y)-raioAd-w.width/2-37*u)/u];};
    // Tinta dos números, medida na fonte em partes do corpo: largura, 0,325 para cada lado na altura e centro 0,025 para fora.
    const LARGURA={'×1':.85,'×2':.98,'×5':.99,'×10':1.43},casas=()=>{const w=document.querySelector('.park-wheel'),m=new DOMMatrix(getComputedStyle(w).transform),gira=Math.atan2(m.b,m.a),R=cx('.park-wheel-rim'),u=R.width/442,X=R.x+R.width/2,Y=R.y+R.height/2,slot=cx('.tr-placa').width/2/u,r=[99,99,99,99];
     for(const b of w.querySelectorAll('span>b')){const c=getComputedStyle(b),k=parseFloat(c.scale)||1,e=parseFloat(c.fontSize)*k,tinta=parseFloat(c.webkitTextStrokeWidth)/2*k,q=b.getBoundingClientRect(),d=Math.hypot(q.x+q.width/2-X,q.y+q.height/2-Y)/u+.025*e,meia=LARGURA[b.textContent.trim()]*e/2+tinta,fora=d+.325*e+tinta,dentro=d-.325*e-tinta,a=gira+parseFloat(b.parentNode.style.getPropertyValue('--a'))*Math.PI/180;
      r[0]=Math.min(r[0],216.5-fora);r[1]=Math.min(r[1],dentro-slot);r[2]=Math.min(r[2],dentro*Math.tan(Math.PI/12)-1-meia);
      for(const [raio,l] of [[fora,-meia],[fora,meia],[dentro,-meia],[dentro,meia]]){const x=X+(raio*Math.sin(a)+l*Math.cos(a))*u;r[3]=Math.min(r[3],x,innerWidth-x);}}
     return r;};
    // O número do alto, o visor contra os algarismos da aposta e o +1.000 contra o botão de mais: quanto sobra entre eles, em px da tela.
    texto.selectNodeContents(document.querySelector('.park-spin-label'));
    const alto=[...document.querySelectorAll('.park-wheel>span>b')].map(n=>n.getBoundingClientRect()).sort((x,y)=>x.y-y.y)[0],visor=cx('.kr-factor'),so=cx('.tr-placa');
    const algarismos=texto.getBoundingClientRect(),meio=algarismos.y+algarismos.height/2-parseFloat(getComputedStyle(document.querySelector('.park-spin-label')).fontSize)*cx('.park-circus-stage').width/453*.36;
    return [a[0],a[1],a[2],d-13*k-a[2]/2,Math.min(alto.y-cx('.kr-hud-balance').bottom,alto.x,innerWidth-alto.right),f.width/innerWidth,meio-visor.bottom,cx('.park-bet-plus').y-cx('.kr-hud-ad').bottom,(visor.y+visor.height/2)-so.bottom,...presos(visor),...casas(),visor.bottom-f.y-f.height*1371.8/1823,cx('[aria-label="Girar"]').y-visor.bottom,Math.max(...[...document.querySelectorAll('.park-wheel>span>b')].map(n=>+getComputedStyle(n).opacity)),visor.y-Math.max(cx('.park-wheel-rim').bottom,so.bottom),217*k-__q('.tr-placa')[2]/2,
     // Quanto sobra da beira de baixo da roda com os contadores, do visor e do +1.000 até o piso, que começa na curva do terceiro aro (arte/luz/chao.py), em pontos do palco.
     (()=>{const K=cx('.park-circus-stage').width/453,w=cx('.park-wheel-rim'),piso=X=>{const t=1-Math.min(X-f.x,f.right-X)/f.width*2;return f.y+f.height*(1370+40*t*t+2*t**4)/1823;},pontos=[[w.x+w.width/2,w.bottom]];
      for(let g=20;g<180;g+=10){const a=g*Math.PI/180;pontos.push([w.x+w.width/2*(1+Math.cos(a)),w.y+w.height/2*(1+Math.sin(a))]);}
      for(const q of [...[...document.querySelectorAll('.tr-contador')].map(n=>n.getBoundingClientRect())])pontos.push([q.x,q.bottom],[q.x+q.width/2,q.bottom],[q.right,q.bottom]);
      const ad=cx('.kr-hud-ad'),sobra=l=>Math.min(...l.filter(([X])=>X>=0&&X<=innerWidth).map(([X,Y])=>piso(X)-Y))/K;
      return [sobra(pontos),sobra([[visor.x,visor.bottom],[visor.x+visor.width/2,visor.bottom],[visor.right,visor.bottom]]),sobra([[ad.x+ad.width/2,ad.bottom]])];})()];},r={};
   s.dataset.camera='roll';for(const z of ['still','small','medium','large']){s.dataset.zoom=z;await espera();r[z]=mede();}
   s.dataset.camera='rest';for(const z of ['estrelas','traco','pulsa','lupa']){s.classList.add('tr-suspense');s.dataset.suspense=z;if(z==='pulsa')s.dataset.trBatida=2;await espera();r['suspense '+z]=mede();s.classList.remove('tr-suspense');delete s.dataset.suspense;delete s.dataset.trBatida;}
   s.classList.add('tr-poder');await espera();r.poder=mede();s.classList.remove('tr-poder');
   for(const n of [1,2,3]){s.classList.add('kr-trio-zoom');s.dataset.trCascata=n;await espera();r['trinca'+n]=mede();}
   for(const n of [1,2,3]){s.dataset.trEstouro=n;await espera();r['estouro'+n]=mede();}
   s.classList.remove('kr-trio-zoom');delete s.dataset.trCascata;delete s.dataset.trEstouro;
   s.dataset.camera='prize';s.dataset.zoom='max';window.__saiu=true;s.classList.remove('tr-apurando');await espera();r.maximo=mede();window.__auto=false;s.classList.remove('tr-aberta');s.dataset.camera='rest';await espera();r.repouso=mede();s.classList.add('tr-aberta');window.__auto=true;await espera();[s.dataset.camera,s.dataset.zoom]=guarda;await espera();return r;});
  const {repouso,...firmes}=c,b=repouso[2],v=Object.entries(firmes).map(([k,m])=>[k,m[2]/b*.93]),lado=332*1.0181*1.1225*.93;
  // O tamanho da slot em cada momento (dono, 29/12: "você via mais mudança de tamanho e mais impacto com isso"), contra 0,93 dela parada: nenhum é menor que isso (28/12).
  const DEVE={'suspense estrelas':1.17,'suspense traco':1.18,'suspense pulsa':1.19,'suspense lupa':1.2,poder:1.16,trinca1:1.2,trinca2:1.22,trinca3:1.24,estouro1:1.24,estouro2:1.27,estouro3:1.3,maximo:.94};
  diz(t,'cada momento da rodada tem o tamanho dele',v.every(([k,x])=>Math.abs(x-(DEVE[k]||1.1065))<.003),v.map(([k,x])=>k+' '+x.toFixed(3)).join(', '));
  // Na vez da roleta a faixa fica mais larga ainda que parada.
  diz(t,'a roleta abre na vez dela',c.maximo[22]>=c.repouso[22]+4&&c.repouso[22]>=37.5,c.repouso[22].toFixed(1)+' parada, '+c.maximo[22].toFixed(1)+' na vez dela, '+c.still[22].toFixed(1)+' com as fitas girando');
  diz(t,'a slot parada não mudou de tamanho',Math.abs(b/lado-1)<.004,(b/lado).toFixed(3));
  // Nos dois maiores saltos do MEGA e do MAX, roda e slot sobem juntas (--tr-sobe) para não chegar no visor.
  {const SOBE={estouro2:6.5,estouro3:11.5},fora=Object.entries(c).map(([k,m])=>Math.hypot(m[0],m[1]+(SOBE[k]||0)));diz(t,'zoom em volta do centro da roda',fora.every(x=>x<.8),fora.map(x=>x.toFixed(2)).join(' '));}
    diz(t,'cada número dentro da casa dele em todo zoom (aro/slot/divisa)',Object.values(c).every(m=>!m[20]||m[14]>=4&&m[15]>=1.5&&m[16]>=8),Object.values(c).map(m=>m.slice(14,17).map(x=>x.toFixed(1)).join('/')).join(' '));
  // A roda para antes das trincas e fica aberta: o número de cada lado tem de caber inteiro também com a slot no maior tamanho. Com o contorno da V-106 sobra 0,9 px em 360x800, a tela mais justa.
  diz(t,'os doze números inteiros na tela em todo zoom',Object.values(c).every(m=>!m[20]||m[17]>=.5),Object.values(c).map(m=>m[17].toFixed(1)).join(' '));
  // Acima do tamanho do giro a slot passa por cima dos números: eles somem inteiros, em vez de ficar cortados, e voltam na revelação.
  diz(t,'número coberto pela slot some, e volta na revelação',Object.entries(c).every(([k,m])=>m[20]===(/suspense|poder|trinca|estouro/.test(k)?0:1)),Object.entries(c).map(([k,m])=>k+' '+m[20]).join(', '));
  diz(t,'roda e slot longe do visor em todo zoom',Object.values(c).every(m=>m[21]>=2),Object.values(c).map(m=>m[21].toFixed(1)).join(' '));
  // Piso (dono, 30/12: "para a máquina e contadores não tocarem o piso"): nada do conjunto passa do terceiro aro, parado ou no maior salto.
  diz(t,'roda, contadores, visor e +1.000 não tocam o piso',Object.values(c).every(m=>m[23].every(x=>x>=1)),Object.entries(c).map(([k,m])=>k+' '+m[23].map(x=>x.toFixed(1)).join('/')).join(', '));
  // Visor (dono, 27/12: "descer só o suficiente para acomodar a roleta"): no meio do vão entre a roda e o SPIN, logo acima do terceiro aro.
  {const k=(await p.evaluate(()=>document.querySelector('.park-circus-stage').getBoundingClientRect().width))/453;diz(t,'visor parado, solto entre a roda e o piso, e SPIN livre',Object.values(c).every(m=>Math.abs(m[18]-c.still[18])<=.6&&m[18]>=-32*k&&m[18]<=-12*k&&m[19]>=12),Object.values(c).map(m=>(m[18]/k).toFixed(1)+'/'+m[19].toFixed(0)).join(' '));}
    diz(t,'+1.000 não cobre o botão de mais',Object.values(c).every(m=>m[7]>=0),Object.values(c).map(m=>m[7].toFixed(0)).join(' '));
  diz(t,'contadores presos ao aro em todo zoom',Object.values(c).every(m=>m[9]>=17&&m[10]<=22),Object.values(c).map(m=>m[9].toFixed(1)+'-'+m[10].toFixed(1)).join(' '));
  diz(t,'trilho inteiro na tela, sem tapar o visor nem o +1.000',Object.values(c).every(m=>m[11]>=0&&m[12]>=-3&&m[13]>=-3),Object.values(c).map(m=>m.slice(11,14).map(x=>x.toFixed(0)).join('/')).join(' '));
  diz(t,'fundo parado',Object.values(c).every(m=>Math.abs(m[5]-c.still[5])<.001),c.still[5].toFixed(3));}
 // Giros de verdade: luz do prêmio em cima da peça e pedaços sempre diferentes das peças vizinhas.
 await p.evaluate(()=>{window.__auto=false;window.__r={luz:0,desvio:0,grades:new Set(),repete:0,pulo:0,giros:0};const s=document.querySelector('.park-circus-stage'),R=window.__r,cel=[...s.querySelectorAll('.park-reels>.park-reel-cell')];
  setInterval(()=>{
   const cs=cel.map(__q);
   for(const o of s.querySelectorAll('.kr-trio .kr-orb')){const c=__q(o);if(c[2]<20)continue;const d=Math.min(...cs.map(k=>Math.hypot(k[0]-c[0],k[1]-c[1])));
    // Os círculos verde (troca) e azul (escudo) andam de uma casa à outra; só a partida e a chegada têm de bater.
    if(o.classList.contains('kr-blue')||o.classList.contains('kr-green')){R.verde=(R.verde||0)+1;if(d<1.5)R.verdeCerto=(R.verdeCerto||0)+1;continue;}
    R.luz++;R.desvio=Math.max(R.desvio,d);}
   if(cel.some(c=>c.dataset.physicalMoving||c.classList.contains('kr-out'))||s.querySelector('.kr-trio')){R.ant='';return;}
   if([...s.querySelectorAll('.tr-espia')].some(n=>n.style.visibility==='hidden'))R.repete++;
   const g=cel.map(c=>+c.querySelector('[data-sym]').dataset.reelSymbol),v=[0,1].map(q=>[...s.querySelectorAll('.tr-espia[data-ponta="'+q+'"] .park-tape-symbol')].map(n=>+n.dataset.reelSymbol)),k=g+'|'+v;
   if(k!==R.ant){R.ant=k;R.desde=performance.now();return;}
   if(performance.now()-R.desde<450||R.grades.has(k))return;R.grades.add(k);
   if([0,1].some(q=>new Set(v[q]).size<3||v[q].some(x=>g.slice(q*6,q*6+3).includes(x)))){R.repete++;(R.quais??=[]).push(k);}
  },40);
  // A roda, quadro a quadro: ela gira, volta para trás por mais tempo, gira de novo e, parada, o vão do ponteiro é o do valor confirmado.
  const m=s.querySelector('.kr-wheel .park-wheel-machine'),w=m.querySelector('.park-wheel'),vaos=[...w.querySelectorAll('span')];Object.assign(R,{paradas:0,inverteu:0,errou:0,demorou:0});let q=null;
  (function olha(){
   if(m.classList.contains('is-spinning')){const a=+w.style.transform.match(/-?[\d.]+/)[0];const agora=performance.now();q??={a,t:agora,u:agora,tras:0,ida:0,reves:0,fim:0};if(a<q.a&&q.ida<60);/* as mãos puxando antes do arremesso */else if(a<q.a){q.tras+=q.a-a;q.reves+=agora-q.u;}else q[q.reves?'fim':'ida']+=agora-q.u;q.a=a;q.u=agora;}
   else if(q){const g=(360-(+w.style.transform.match(/-?[\d.]+/)[0]%360)+360)%360,i=Math.round(g/30)%12,x=vaos[i].textContent.trim();R.paradas++;if(q.tras>700&&q.reves>q.ida&&q.reves>q.fim)R.inverteu++;R.demorou=Math.max(R.demorou,performance.now()-q.t);
    if(Math.abs(g/30-Math.round(g/30))>.01||!s.classList.contains('tr-apurando')&&!vaos[i].classList.contains('is-drawn')||s.querySelector('.kr-wheel').getAttribute('aria-label')!=='Multiplicador '+x||+x.slice(1)!==(__fc._cloudSpin?.outcome?.cascade?.spinX||1))R.errou++;q=null;}
   requestAnimationFrame(olha);})();
  // O zoom, quadro a quadro: nunca menor que parado (dono, 28/12), a slot não se solta da roda, e do salto do SPIN até a última trinca ela nunca fica abaixo do tamanho do giro: o recuo é da revelação.
  const corpo=s.querySelector('.park-cabinet-body'),K=s.getBoundingClientRect().width/453,p0=[332*1.0181*1.1225*K,442*K];Object.assign(R,{menor:9,maior:0,voltas:0,vaivem:0,tremeu:0});let desde=0,girava=false;
  (function zoom(){const A=s.querySelector('.tr-aro').getBoundingClientRect(),W=s.querySelector('.park-wheel-rim').getBoundingClientRect(),w=W.width,k=A.width/p0[0];if(!corpo.getAnimations().some(a=>!a.transitionProperty&&a.animationName!=='trSalta'))R.tremeu=Math.max(R.tremeu,Math.hypot(A.x+A.width/2-W.x-w/2,A.y+A.height/2-W.y-W.height/2));R.menor=Math.min(R.menor,k/.93,w/p0[1]);R.maior=Math.max(R.maior,k);
   const gira=s.classList.contains('tr-apurando');if(gira!==girava){girava=gira;desde=performance.now();R.voltas+=gira;}if(gira&&performance.now()-desde>700&&k<1.1)R.vaivem++;
   if(!R.basta)requestAnimationFrame(zoom);})();
  const ini=__fc.reelsStart;__fc.reelsStart=(...a)=>{R.giros++;return ini(...a);};
  __fc.toggleAuto();});
 await p.waitForTimeout(38000);                       // os dois primeiros giros são as aulas da oficial, mais longos
 const r=await p.evaluate(()=>{__r.basta=true;return {...__r,grades:__r.grades.size};});
 diz(t,'o zoom nunca fica menor que parado e a slot não se solta da roda',r.menor>.997&&r.maior>1.19&&r.maior<1.33&&r.tremeu<1&&!r.vaivem&&r.voltas<=r.giros,'slot de '+r.menor.toFixed(3)+' a '+r.maior.toFixed(3)+', '+r.voltas+' subidas em '+r.giros+' giros, '+r.tremeu.toFixed(2)+' px fora do centro, '+r.vaivem+' quadros abaixo do tamanho do giro');
 diz(t,'pedaços nunca repetem a linha vizinha',r.grades>2&&!r.repete,r.grades+' grades, '+r.repete+' repetidas '+(r.quais||''));
 diz(t,'círculos da troca e do escudo saem e chegam na casa',!r.verde||r.verdeCerto/r.verde>.5,(r.verdeCerto||0)+' de '+(r.verde||0)+' medidas no centro da casa');
 diz(t,'a roda gira, volta por mais tempo, gira e para no valor confirmado',r.paradas>2&&r.inverteu===r.paradas&&!r.errou,r.paradas+' giros, '+r.inverteu+' com a volta, '+r.errou+' errados, o mais longo '+Math.round(r.demorou)+' ms');
 diz(t,'luz do prêmio em cima da peça',r.desvio<1.5,r.luz+' medidas, maior desvio '+r.desvio.toFixed(2));
 // Contexto da sessão: cada suspense no seu jeito e a última fita parada na peça da carteira; cada festa com a sua cara; embalo que só aumenta a festa, sem luz em volta da roda; ritmo que se escolhe no menu.
 const livre=()=>p.waitForFunction(()=>!__fc.cloudBusy()&&!__fc.state.spinning,null,{timeout:20000});
 await p.evaluate(()=>__fc.setState({auto:false}));await livre().catch(()=>{});
 const sus=[];
 for(const jeito of ['traco','lupa']){
  await p.evaluate(jeito=>{const s=document.querySelector('.park-circus-stage'),R=window.__s={jeito:'',riscos:0};const o=new MutationObserver(()=>{if(s.dataset.suspense)R.jeito=s.dataset.suspense;R.riscos=Math.max(R.riscos,s.querySelectorAll('.tr-riscos line').length);});R.cresce=1;R.olha=setInterval(()=>{if(s.dataset.suspense)R.rei=KingRico.motor?.humor;if(s.dataset.suspense)R.cresce=Math.max(R.cresce||0,new DOMMatrix(getComputedStyle(s.querySelector('[data-sym="3"]')).transform).a);},30);o.observe(s,{attributes:true,childList:true,subtree:true});const F=__fc._festa,gira=F.gira,limpa=F.limpa;F.gira=g=>{R.pedida=g.slice(0,9).join();return gira(g);};F.limpa=()=>{R.parada??=__fc.state.grid.slice(0,9).join();limpa();};R.fim=()=>{o.disconnect();clearInterval(R.olha);F.gira=gira;F.limpa=limpa;};__fc._festa.demo.suspense(jeito);},jeito);
  await p.waitForFunction(()=>__s.jeito,null,{timeout:8000});await livre();
  sus.push(await p.evaluate(()=>{__s.fim();const s=document.querySelector('.park-circus-stage');return [__s.jeito,__s.riscos,__s.pedida===[6,6,2,8,8,0,10,2,6].join()&&__s.parada===__s.pedida,!s.dataset.suspense&&!s.querySelector('.tr-riscos:not(.sai)'),+__s.cresce.toFixed(2),__s.rei];}));
 }
 // Dois vilões iguais: a última fita fica vermelha nos quatro jeitos, e nada dourado sai do par.
 const perigo=[];for(const jeito of ['estrelas','lupa']){
  await p.waitForFunction(()=>!__fc.cloudBusy()&&!__fc.state.spinning&&!document.querySelector('.tr-cena'),null,{timeout:20000});
  perigo.push(await p.evaluate(j=>new Promise(ok=>{const s=document.querySelector('.park-circus-stage'),t0=performance.now();__fc._festa.demo.suspense(j,true);(function olha(){const c=s.querySelector('.tr-cena:not(.sai)');if(!c&&performance.now()-t0<9000)return requestAnimationFrame(olha);setTimeout(()=>ok([c?.querySelectorAll('.tr-coluna').length,c?.querySelectorAll('.tr-coluna.vermelha').length,c?.querySelectorAll('.tr-estrela').length,KingRico.motor?.humor].join()),60);})();}),jeito));}
 await p.waitForFunction(()=>!__fc.cloudBusy()&&!__fc.state.spinning&&!document.querySelector('.tr-cena'),null,{timeout:20000});
 diz(t,'dois vilões iguais deixam a última fita vermelha e o personagem de mãos no rosto',perigo.join(' ')==='1,1,0,unha 1,1,0,unha',perigo.join(' '));
 diz(t,'suspense no jeito pedido, sem mudar a grade nem deixar rastro',sus[0][0]==='traco'&&sus[0][1]===4&&sus[1][0]==='lupa'&&sus[1][1]===0&&sus.every(x=>x[2]&&x[3])&&sus[0][4]===1&&sus[1][4]>1.09,JSON.stringify(sus));
 // O personagem sente o suspense de dois jeitos; no Rico Robot, braços no ar ou mãos perto do rosto.
 diz(t,'o personagem sente o suspense, de dois jeitos',sus.map(x=>x[5]).sort().join()==='quase,unha',sus.map(x=>x[5]).join());
 // Tela parada (dono, 29/12: "faça a onda nas peças começar mais cedo e adicione pequenas reações do King no intervalo entre os giros"): depois de um giro de verdade, a onda vem em perto de um segundo e o King responde em seguida. Os primeiros 0,3 s não contam: a lupa ainda devolve as peças ao tamanho.
 await p.evaluate(()=>__fc.spin());await p.waitForFunction(()=>__fc.cloudBusy()||__fc.state.spinning,null,{timeout:4000}).catch(()=>{});await livre();
 const parada=await p.evaluate(()=>new Promise(fim=>{const K=window.KingRico,play=K.play,t0=performance.now(),l={onda:0,rei:0,qual:''};K.play=m=>{if(!l.rei){l.rei=performance.now()-t0;l.qual=m;}return play(m);};
  (function olha(){const t=performance.now()-t0;if(!l.onda&&t>300&&[...document.querySelectorAll('.park-reels>.park-reel-cell>[data-sym]')].filter(n=>n.getAnimations().some(a=>!a.animationName&&!a.transitionProperty)).length>3)l.onda=t;if(t>6500||l.onda&&l.rei>l.onda){K.play=play;fim([Math.round(l.onda),Math.round(l.rei),l.qual]);}else requestAnimationFrame(olha);})();}));
 diz(t,'tela parada: onda nas peças cedo e o King reage logo depois',parada[0]>300&&parada[0]<2200&&parada[1]>parada[0]&&parada[1]<5000,parada.join());
 const festas={};await p.waitForFunction(()=>!document.querySelector('.kr-sun')&&!__fc.isCeleb(),null,{timeout:9000});await p.evaluate(()=>__fc._festa.demo.embalo(0));
 for(const n of ['parte','normal','maior','maxima']){await p.evaluate(n=>__fc._festa.demo.festa(n),n);await p.waitForTimeout(420);if(n==='parte')await p.waitForFunction(()=>getComputedStyle(document.querySelector('.kr-factor'),'::before').backgroundColor==='rgb(0, 97, 238)',null,{timeout:900}).catch(()=>{});festas[n]=await p.evaluate(()=>[+(getComputedStyle(document.querySelector('.kr-factor'),'::before').backgroundColor==='rgb(0, 97, 238)'),document.querySelectorAll('.kr-sun').length,document.querySelectorAll('.kr-fest').length,__fc.state.kingMood].join());await p.waitForFunction(()=>!document.querySelector('.park-circus-stage').dataset.festa,null,{timeout:6000});}
 diz(t,'cada tamanho de prêmio tem a sua festa',/^1,0,0,(pisca|assente|olha)$/.test(festas.parte)&&festas.normal==='0,0,0,happy'&&festas.maior==='0,1,0,cheer'&&festas.maxima==='0,1,1,dance',JSON.stringify(festas));
 // Luz da vitória: três folhas carregadas, sem as faixas chapadas; atrás da roda. No retorno parcial o visor fica azul perto de dois segundos e volta sozinho.
 const luz=await p.evaluate(async()=>{const F=__fc._festa;F.demo.festa('maior');await new Promise(r=>setTimeout(r,60));const s=document.querySelector('.kr-sun'),q=e=>getComputedStyle(s,e).backgroundImage,l=[getComputedStyle(s).backgroundImage,+getComputedStyle(s).zIndex<0,/roda-luz-rubi/.test(q(':before')),/roda-luz-ouro/.test(q(':after'))];
  for(const u of [q(':before'),q(':after')]){const i=new Image();i.src=u.slice(5,-2);l.push(await i.decode().then(()=>i.naturalWidth,()=>0));}return l.join();});
 diz(t,'luz da vitória nas folhas novas, atrás da roda',luz==='none,true,true,true,840,840',luz);
 await p.waitForFunction(()=>!document.querySelector('.park-circus-stage').dataset.festa&&!document.querySelector('.kr-sun')&&!__fc.isCeleb(),null,{timeout:9000});
 const azul=await p.evaluate(async()=>{const v=document.querySelector('.kr-factor'),a=()=>v.hasAttribute('data-win')&&getComputedStyle(v,'::before').backgroundColor==='rgb(0, 97, 238)';__fc._festa.demo.festa('parte');const t0=performance.now();let fim=0;while(performance.now()-t0<2600){await new Promise(r=>requestAnimationFrame(r));if(a())fim=performance.now()-t0;}return [Math.round(fim),v.hasAttribute('data-win')];});
 diz(t,'retorno parcial: visor azul por perto de dois segundos',azul[0]>=1700&&azul[0]<=2300&&!azul[1],azul.join());
 // Plaquinha dos multiplicadores nas nove casas, no maior texto (×10): dentro do miolo, sem tocar a do lado, e legível.
 const placa=await p.evaluate(()=>{const l=[...document.querySelectorAll('.park-reels>.park-reel-cell')],guarda=l.map(c=>[c.classList.contains('kr-mark'),c.dataset.boost]);l.forEach(c=>{c.classList.add('kr-mark');c.dataset.boost='×10';});
  const a=document.querySelector('.tr-aro').getBoundingClientRect(),k=a.width/2,X=a.x+k,Y=a.y+k,r=l.map(c=>{const s=getComputedStyle(c,':after'),b=c.getBoundingClientRect(),ex=b.width/c.offsetWidth,ey=b.height/c.offsetHeight,w=parseFloat(s.width)*.9145*ex/2,h=parseFloat(s.height)*ey/2;return [b.x+b.width/2,b.y+b.height/2+41*ey,w,h,parseFloat(s.fontSize)*ey];});
  const fora=Math.max(...r.map(([x,y,w,h])=>Math.hypot(Math.abs(x-X)+w-h,y-Y)+h)),lado=Math.min(...[0,1,3,4,6,7].map(i=>r[i+1][0]-r[i+1][2]-r[i][0]-r[i][2]));
  l.forEach((c,i)=>{c.classList.toggle('kr-mark',guarda[i][0]);if(guarda[i][1])c.dataset.boost=guarda[i][1];else delete c.dataset.boost;});return [fora/k,lado,r[0][4]];});
 diz(t,'plaquinha ×N dentro do miolo nas nove casas e legível',placa[0]<=.97&&placa[1]>=8&&placa[2]>=13,placa.map(x=>x.toFixed(2)).join('/'));
 // Tela parada: três segundos depois, as peças fazem uma onda leve, sem passar do que cabe no círculo.
 const pico=await p.evaluate(async()=>{const c=[4,0].map(i=>document.querySelector('[data-sym="'+i+'"]')),k=[1,1],fim=performance.now()+7000;while(performance.now()<fim&&k[0]<1.06){await new Promise(r=>requestAnimationFrame(r));c.forEach((n,i)=>{k[i]=Math.max(k[i],new DOMMatrix(getComputedStyle(n).transform).a);});}return k;});
 diz(t,'com a tela parada as peças fazem uma onda leve',pico[0]>1.05&&pico[0]<1.08&&pico[1]<=1.04,pico.map(k=>k.toFixed(3)).join('/'));
 const emb=[];for(const v of [0,.4,1]){await p.evaluate(v=>__fc._festa.demo.embalo(v),v);emb.push(await p.evaluate(()=>[document.querySelector('.park-circus-stage').dataset.embalo,document.querySelectorAll('.tr-luzes,.tr-halo,.tr-devolveu').length,document.querySelectorAll('.tr-ceu,.kr-fest,.kr-sun').length].join()));}
 diz(t,'o embalo não solta fogos nem luz sem prêmio',emb.join(' ')==='0,0,0 1,0,0 3,0,0',emb.join(' '));
 // A mesma vitória, fria e com o embalo no topo: mais moedas e o King um degrau acima, sem ganhar a luz do prêmio de 3 apostas. Quem chega é recebido pelo King.
 const vivo=[];for(const v of [0,1]){vivo.push(await p.evaluate(async v=>{const F=__fc._festa;F.demo.embalo(v);F.demo.festa('normal');return [document.querySelectorAll('.kr-sun,.kr-fest').length,F.moedas(),__fc.state.kingMood].join();},v));await p.waitForFunction(()=>!document.querySelector('.park-circus-stage').dataset.festa,null,{timeout:6000});}
 diz(t,'o embalo aumenta a festa da mesma vitória',vivo.join(' ')==='0,1,happy 0,2.7,cheer',vivo.join(' '));
 // E a roda responde junto: fria, uma luz dá uma volta e os números ficam quietos; quente, duas luzes e os números pulando; no topo, três. A casa nunca se anima: ela gira por transform, e mexer nele juntava as doze no alto da roda (V-97 a V-114).
 const ola=[];for(const v of [0,.6,1]){ola.push(await p.evaluate(async v=>{const F=__fc._festa;F.demo.embalo(v);F.demo.festa('normal');await new Promise(r=>setTimeout(r,60));const conta=q=>[...document.querySelectorAll('.park-wheel>span'+q)].reduce((n,b)=>n+b.getAnimations().filter(a=>!a.transitionProperty&&!a.animationName).length,0);return [conta('>i'),conta('>b'),conta('')];},v));await p.waitForFunction(()=>!document.querySelector('.park-circus-stage').dataset.festa,null,{timeout:6000});}
 diz(t,'com embalo a luz corre mais a roda e os números pulam',ola[0].join()==='13,0,0'&&ola[1][0]===49&&ola[1][1]>40&&ola[2][0]===73&&ola[2][1]>60&&ola.every(o=>!o[2]),ola.join(' | '));
 await p.evaluate(()=>{__fc._festa.demo.embalo(0);__fc._festa.demo.volta();});const recebeu=await p.waitForFunction(()=>__fc.state.kingMood==='wave',null,{timeout:6000,polling:30}).then(()=>1,()=>0);
 diz(t,'o King recebe quem chega',recebeu===1,String(recebeu));
 const ritmo=await p.evaluate(()=>{const R=KingRicoRitmo,l=[R.valor()];R.muda(0);l.push(R.valor(),+__fc.state.turbo);R.muda(2);l.push(R.valor());return l.join();});
 diz(t,'ritmo começa no rápido e troca',ritmo.startsWith('2,0,')&&ritmo.endsWith(',2'),ritmo);
 // Passaporte: a peça do tamanho das outras, a tela inteira à vista em cada tipo de página, e a viagem do toque até o lugar novo com o giro liberado.
 await p.evaluate(()=>__fc.setState({auto:false}));await p.waitForFunction(()=>!__fc.cloudBusy()&&!__fc.state.spinning&&!document.querySelector('.kr-passe,.park-modal'),null,{timeout:20000}).catch(()=>{});
 const cabe=()=>p.evaluate(()=>{const r=q=>[...document.querySelectorAll('.kr-passe '+q)].map(n=>n.getBoundingClientRect()),partes=['.topo','.livro','.recado','.vai','.mapa'].map(q=>r(q)[0]),v=r('.vaga').map(b=>[b.x+b.width/2,b.y+b.height/2,b.width/2]),f=r('.pagina')[0],perto=[];
  v.forEach((a,i)=>v.slice(i+1).forEach(b=>perto.push(Math.hypot(a[0]-b[0],a[1]-b[1])/(a[2]+b[2]))));
  return {beira:Math.min(...partes.map(b=>Math.min(b.x,b.y,innerWidth-b.right,innerHeight-b.bottom))),vao:Math.min(...partes.slice(1).map((b,i)=>b.y-partes[i].bottom)),carimbos:v.length,perto:Math.min(...perto),dentro:v.every(a=>a[0]-a[2]>=f.x-1&&a[0]+a[2]<=f.right+1&&a[1]+a[2]<=f.bottom+1),texto:[...document.querySelectorAll('.kr-passe .folha>*')].every(n=>n.scrollWidth<=n.clientWidth+1)};});
 const ve=[];
 for(const lugar of [1,2,3]){
  await p.evaluate(async lugar=>{const C=KingRicoCloud;if(C.park.viagem.premio)await C.pagina(10);while(C.park.viagem.lugar<lugar){await C.volta(10,'pronta');await C.viagem(10);}__fc._passe.sincroniza();},lugar);
  await p.locator('.kr-passe-abre').tap();await p.waitForTimeout(900);await p.waitForFunction(()=>['.livro','.vira'].every(q=>!document.querySelector('.kr-passe '+q).getAnimations().length));ve.push(await cabe());await p.locator('.kr-passe .fecha').tap();await p.waitForFunction(()=>!document.querySelector('.kr-passe'));
 }
 diz(t,'passaporte inteiro na tela, sem uma parte por cima da outra',ve.every(m=>m.beira>=0&&m.vao>=4&&m.texto),ve.map(m=>m.beira.toFixed(0)+'/'+m.vao.toFixed(0)+(m.texto?'':' texto cortado')).join(' '));
 diz(t,'carimbos dentro da página e separados',ve.map(m=>m.carimbos).join()==='3,6,10'&&ve.every(m=>m.dentro&&m.perto>=1),ve.map(m=>m.carimbos+' a '+m.perto.toFixed(2)).join(', '));
 // Botões de baixo (dono, 29/12): − e + redondos, inteiros na tela, na mesma altura e sem subir no SPIN; e a pintura de cada um carregada.
 const baixo=await p.evaluate(async()=>{const q=s=>document.querySelector('.park-circus-stage '+s),c=s=>q(s).getBoundingClientRect(),m=c('.park-bet-minus'),s=c('[data-spin-btn]'),n=c('.park-bet-plus'),h=c('.park-bet-minus .park-bet-key-face'),v=c('.park-bet-plus .park-bet-key-face');
  const artes=[['.park-spin-rim','::before'],['.park-spin-rim','::after'],['.park-spin-edge'],['.park-spin-face'],['.park-spin-wash'],['.park-spin-side-wash'],...['minus','plus'].flatMap(l=>[['.park-bet-'+l,'::before'],['.park-bet-'+l+'>.park-bet-key-edge'],['.park-bet-'+l+'>.park-bet-key-face'],['.park-bet-'+l+'>.park-bet-key-face','::before']])].map(([x,y])=>getComputedStyle(q(x),y).backgroundImage).join().match(/https?:[^"')]+/g)||[];
  const abriu=await Promise.all(artes.map(u=>new Promise(r=>{const i=new Image;i.onload=()=>r(i.naturalWidth>0);i.onerror=()=>r(false);i.src=u;})));
  return {esq:m.x,dir:innerWidth-n.right,vao:[s.x-m.right,n.x-s.right],alt:Math.abs(m.y-n.y),redondo:[h.width/h.height,v.width/v.height],pe:innerHeight-Math.max(m.bottom,n.bottom,s.bottom),artes:artes.filter(u=>u.includes('roda-bt-')).length,abriu:abriu.every(Boolean)};});
 diz(t,'− e + inteiros na tela, sem subir no SPIN, com a pintura carregada',baixo.esq>=4&&baixo.dir>=4&&baixo.vao.every(x=>x>=-3)&&baixo.alt<=1&&baixo.redondo.every(x=>x>1&&x<1.35)&&baixo.pe>=0&&baixo.artes===15&&baixo.abriu,'beiras '+baixo.esq.toFixed(1)+' e '+baixo.dir.toFixed(1)+', vãos '+baixo.vao.map(x=>x.toFixed(1)).join(' e ')+', pé '+baixo.pe.toFixed(0)+', artes '+baixo.artes);
 // Aposta máxima do lugar: a tecla + para nela, ganha o cadeado, e o toque a mais só mostra a placa.
 const toca=async q=>{const b=await p.locator(q).boundingBox();await p.touchscreen.tap(b.x+b.width/2,b.y+b.height/2);await p.waitForTimeout(260);};
 for(let i=0;i<6;i++)await toca('.park-bet-plus');
 const teto=await p.evaluate(()=>{const r=q=>{const b=document.querySelector(q)?.getBoundingClientRect();return b&&[b.x,b.y,b.right,b.bottom];};return {aposta:__fc.bet(),cadeado:document.querySelectorAll('.park-bet-plus .kr-cadeado').length,placas:document.querySelectorAll('.kr-teto').length,placa:r('.kr-teto'),mais:r('.park-bet-plus'),w:innerWidth};});
 diz(t,'a aposta para no limite do lugar e a tecla explica',teto.aposta===100&&teto.cadeado===1&&teto.placas===1&&teto.placa[0]>=0&&teto.placa[2]<=teto.w&&teto.placa[3]<=teto.mais[1]+6,'aposta '+teto.aposta+', placa '+teto.placa?.map(Math.round));
 await p.evaluate(()=>__fc._passe.teste('pronta'));await p.waitForTimeout(1100);
 await p.evaluate(()=>{const v=document.querySelector('.kr-passe .vai.parte'),R=window.__v={};v.addEventListener('click',()=>{const t=performance.now(),olha=()=>{const fora=!document.querySelector('.kr-passe');if(fora){R.ms=Math.round(performance.now()-t);R.lugar=document.querySelector('.park-circus-scene').dataset.place;R.livre=!__fc.cloudBusy();R.resto=document.querySelectorAll('body>.conta,.kr-chegada').length;}else if(performance.now()-t<4000)requestAnimationFrame(olha);};olha();},true);});
 await p.locator('.kr-passe .vai.parte').tap({force:true});
 const foi=await p.waitForFunction(()=>KingRicoCloud.park.viagem.lugar===4&&!__fc.cloudBusy()&&!document.querySelector('.kr-passe')&&document.querySelector('.kr-life')?.dataset.life==='new-york',null,{timeout:12000}).then(()=>true,()=>false);
 diz(t,'a viagem leva ao lugar novo e libera o giro',foi,await p.evaluate(()=>KingRicoCloud.park.viagem.lugar+'º lugar, '+document.querySelector('.kr-life')?.dataset.life+', contador '+document.querySelector('.kr-carimbos span').textContent));
 const v=await p.evaluate(()=>__v);diz(t,'VIAJAR cai direto no lugar novo, sem nada no caminho',v.ms<=500&&v.lugar==='new-york'&&v.livre&&!v.resto,v.ms+' ms, '+v.lugar);
 // Rico Robot (dono, 01/01/2027). A espera é de 260 ms, medida com a folga de dois quadros de 30. A cor do cristal só muda depois que o resultado está na tela, o suspense não mexe nela, e a luz da joia e do escudo sai do meio do rosto.
 const cores=await p.evaluate(()=>new Promise(fim=>{const K=KingRico.motor,Z=__fc._zoom,l=[];KingRico.play('root');const t=()=>performance.now();
  setTimeout(()=>{l.push(K.cor);K.suspense(false,500);},700);setTimeout(()=>{l.push(K.cor);const t0=t();Z.trinca(1,'branco');(function olha(){if(K.cor==='branco'||t()-t0>1500){l.push(K.cor,Math.round(t()-t0));Z.trinca(0);KingRico.play('idle');setTimeout(()=>{l.push(K.cor);fim(l);},900);}else requestAnimationFrame(olha);})();},1300);}));
 diz(t,'a cor do cristal espera o resultado e o suspense não mexe nela',cores.slice(0,3).join()==='rosa,rosa,branco'&&cores[3]>=200&&cores[3]<700&&cores[4]==='rosa',cores.join());
 const facho=await p.evaluate(()=>{const [x,y]=KingRico.motor.joia('green'),r=document.querySelector('.tr-rico-tras').getBoundingClientRect(),s=document.querySelector('.park-circus-stage').getBoundingClientRect(),z=s.width/453;return [(x-r.x-r.width*(723.5-260)/928)/z,(y-r.y-r.height*277.5/830)/z].map(v=>+v.toFixed(1));});
 diz(t,'a luz da joia e do escudo sai do meio do rosto',Math.hypot(...facho)<7,facho.join());
 // SPIN: ele puxa a roda para trás, segura até ela sair, leva com as mãos e solta; só aí a slot salta. No fim a roda volta ao lugar certo.
 const em=await p.evaluate(async()=>{const s=document.querySelector('.park-circus-stage'),d=s.querySelector('.park-wheel'),corpo=s.querySelector('.park-cabinet-body');while(__fc.cloudBusy()||__fc.state.spinning||s.classList.contains('tr-aberta'))await new Promise(f=>setTimeout(f,60));
  __fc.setState({auto:false});const bracos=s.querySelector('.tr-rico-frente'),maq=s.querySelector('.park-wheel-machine'),z=()=>+getComputedStyle(bracos).zIndex,r={puxou:0,saiu:0,soltou:0,cresceu:0,parado:z(),frente:0,atras:0},t0=performance.now(),l0=corpo.getBoundingClientRect().width;__fc.spin();
  while(performance.now()-t0<2200){await new Promise(requestAnimationFrame);const t=performance.now()-t0;r.puxou=Math.min(r.puxou,parseFloat(d.style.rotate)||0);if(!r.saiu&&s.classList.contains('tr-apurando'))r.saiu=t;if(r.saiu&&!r.soltou&&!s.classList.contains('tr-empurra'))r.soltou=t;if(r.soltou&&t-r.soltou>130&&maq.classList.contains('is-spinning'))r[z()<0?'atras':'frente']++;if(r.saiu&&!r.soltou)r.cresceu=Math.max(r.cresceu,corpo.getBoundingClientRect().width/l0);}
  return {...r,resto:d.style.rotate,preso:s.classList.contains('tr-empurra')};});
 diz(t,'no SPIN ele puxa a roda, arremessa e só então a slot salta',em.puxou<-9&&em.soltou-em.saiu>140&&em.soltou-em.saiu<420&&em.cresceu<1.08&&!em.resto&&!em.preso,`puxou ${em.puxou}°, soltou ${Math.round(em.soltou-em.saiu)} ms depois de a roda sair, slot ${em.cresceu.toFixed(3)} até ali`);
 diz(t,'com a roda girando os braços ficam atrás dela, e parada eles pousam na frente',em.parado===0&&em.atras>5&&!em.frente,`${em.atras} quadros atrás, ${em.frente} na frente`);
 // A luz do pelo é a da cidade: troca com o lugar e com a hora dele.
 const luzes=[];for(const lugar of ['moon','egypt']){await p.evaluate(l=>{const f=__fc._fundos;f.escolhe(f.lista.find(x=>x.id===l));},lugar);await p.waitForFunction(l=>KingRico.motor.lugar?.[0]===l,lugar,{timeout:9000}).catch(()=>{});luzes.push(await p.evaluate(()=>KingRico.motor.lugar.slice(0,2).join(':')));}
 diz(t,'a luz dele acompanha a cidade e a hora',luzes[0].startsWith('moon')&&/^egypt:(sol|noon)$/.test(luzes[1]),luzes.join());
 // Ele abre sozinho, sem baixar as 12 imagens do King de antes, e a aba Escolhas troca os três. A ordem: qual, motor ligado, desenho no tamanho da tela, imagens do de antes já baixadas, telas na página.
 const rei=()=>p.evaluate(()=>{const c=document.querySelector('.tr-king,.tr-rico-tras'),r=c?.getBoundingClientRect();return [document.documentElement.dataset.king,!!KingRico.motor,!!r&&r.width>100&&c.width>=Math.floor(r.width*.9),[...document.querySelectorAll('[data-king-player] [data-f]')].filter(i=>i.complete&&i.naturalWidth).length,document.querySelectorAll('.tr-king,.tr-rico').length].join();});
 const troca=async (q,certo)=>{await p.evaluate(()=>KingRicoPreviewPicker());await p.locator('#kr-preview-picker button',{hasText:q}).click();await p.waitForFunction(c=>document.documentElement.dataset.king===c&&!!KingRico.motor===(c!=='antes'),certo,{timeout:8000}).catch(()=>{});return rei();};
 const reis=[await rei(),await troca('King de antes','antes'),await troca('King animado','animado'),await troca('Rico Robot','rico')];
 diz(t,'Rico Robot abre sozinho e a aba Escolhas troca os três',reis.join(' ')==='rico,true,true,0,2 antes,false,false,12,0 animado,true,true,12,1 rico,true,true,12,2',reis.join(' '));
}
(async()=>{const b=await chromium.launch();await Promise.all((process.argv[3]?process.argv[3].split(',').map(x=>x.split('x').map(Number)):[[390,844],[360,640],[430,932],[768,1024],[360,800],[412,915]]).map(([w,h])=>tela(b,w,h)));await b.close();console.log(erros.length?erros.length+' ERRO(S)':'TUDO CERTO');process.exit(erros.length?1:0);})().catch(e=>{console.log(e);process.exit(1);});
