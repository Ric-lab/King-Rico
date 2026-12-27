// TESTE · monta a prévia de 26/12/2026 (commit fixo: a oficial de 25/12 mais a aba Escolhas) com o formato "slot dentro da roleta".
// Trabalha numa cópia em work/slot-na-roleta/: não escreve na prévia, na oficial nem em dist/.
//   node testes/slot-na-roleta/montar.mjs   ->   work/slot-na-roleta/site/
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile,writeFile,rm,mkdir,cp,access,readdir,rename} from 'node:fs/promises';
import path from 'node:path';
const BASE='70f4e0dbefcfde76da6c69f2f5c940810e3c2ce1';
const aqui=import.meta.dirname,raiz=path.resolve(aqui,'../..'),obra=path.join(raiz,'work/slot-na-roleta'),jogo=path.join(obra,'jogo'),site=path.join(obra,'site');
const git=(...a)=>execFileSync('git',a,{cwd:raiz,encoding:'utf8',maxBuffer:1<<28});
const existe=f=>access(f).then(()=>true,()=>false);
try{git('cat-file','-e',BASE);}catch{git('fetch','origin','preview');}
await mkdir(jogo,{recursive:true});
for(const nome of await readdir(jogo))if(nome!=='node_modules')await rm(path.join(jogo,nome),{recursive:true,force:true});
execFileSync('tar',['-x','-C',jogo],{input:execFileSync('git',['archive',BASE],{cwd:raiz,maxBuffer:1<<30})});
if(!await existe(path.join(jogo,'node_modules')))execFileSync('npm',['ci','--ignore-scripts','--no-audit','--no-fund'],{cwd:jogo,stdio:'inherit'});
// Cada troca tem de achar o texto exato da base: se não achar, para aqui em vez de montar algo errado.
async function troca(arquivo,...pares){
 const f=path.join(jogo,arquivo);let t=await readFile(f,'utf8');
 for(const [de,para] of pares){if(t.split(de).length<2)throw Error(`${arquivo}: não achei "${de}"`);t=t.replaceAll(de,para);}
 await writeFile(f,t);
}
const P='prototypes/circus-preview/';
for(const f of ['roda.mjs','vaivem.mjs','vizinhas.mjs','vida.mjs','zoom.mjs'])await cp(path.join(aqui,f),path.join(jogo,P,f));
// Uma música por lugar, no lugar da música única da base.
await cp(path.join(aqui,'musica.mjs'),path.join(jogo,'ui/park/circus-music.js'));
await cp(path.join(aqui,'musica/faixas'),path.join(jogo,'assets/music'),{recursive:true});
// As dez peças da slot com a mesma direção de arte (arte/simbolos.py e arte/padrao.py): quatro moram na folha da prévia, seis em arquivo próprio.
// Os vilões só trocam na fita e na tabela de prêmios: nas cenas em que eles atacam, a cabeça continua a do corpo.
await cp(path.join(aqui,'arte/symbols-v7.webp'),path.join(jogo,'assets/symbols-v7.webp'));
await cp(path.join(aqui,'arte/pecas'),path.join(jogo,'assets/symbols'),{recursive:true});
const BAU=['assets/symbols/treasure-chest-red-v4.webp','assets/symbols/roda-bau.webp'],ESCUDO=['assets/symbols/shield-defense-blue-cross-v1.webp','assets/symbols/roda-escudo.webp'],JOIA=['assets/symbols/gem-swap-emerald-v1.webp','assets/symbols/roda-joia.webp'];
const VILOES=[['assets/tony/head.webp','assets/symbols/roda-tony.webp'],['assets/tucker/head.webp','assets/symbols/roda-tucker.webp'],['assets/ray/head-v1.webp','assets/symbols/roda-ray.webp']];
await troca('ui/park/reel-symbols.css',BAU,ESCUDO,...VILOES);await troca('ui/park/park.css',...VILOES);await troca('Fortune Circus.dc.html',BAU,ESCUDO,...VILOES);
await troca(P+'royal-art.mjs',ESCUDO,JOIA);await troca(P+'test-picker.mjs',BAU,ESCUDO,JOIA,...VILOES);await troca('ui/park/clover-free-spin.js',ESCUDO,JOIA);
await troca('ui/art-manifest.json',ESCUDO);
for(const f of ['cabinet.css','spin-v7.css','motion.js','index.js'])await troca('ui/park/'+f,ESCUDO);
await writeFile(path.join(jogo,P,'royal.css'),await readFile(path.join(jogo,P,'royal.css'),'utf8')+'\n'+await readFile(path.join(aqui,'roda.css'),'utf8'));
await troca(P+'royal-ui.mjs',["import styles from './royal.css';","import styles from './royal.css';\nimport {installRoda} from './roda.mjs';"],['stage.append(factor,sure);','stage.append(factor,sure);installRoda(stage,fc);'],
 // Tremor da explosão: a roda treme junto com a slot.
 ["{duration:460,easing:'ease-out',composite:'add'});","{duration:460,easing:'ease-out',composite:'add'});\n  stage.querySelector('.kr-wheel').animate(hits,{duration:460,easing:'ease-out',composite:'add'});"],
 // Endereço completo: a mesma variável é lida por folhas de estilo de pastas diferentes.
 [`'url("'+gem+'")'`,`'url("'+new URL(gem,document.baseURI)+'")'`]);
// Vai e vem da roda no giro (vaivem.mjs): muda só o caminho. O vão da parada continua sendo o do valor confirmado.
await troca(P+'royal-wheel.mjs',['export const POCKETS=',"import {FOLGA,solta,percurso,freada,freando} from './vaivem.mjs';\nexport const POCKETS="],
 ['let angle=landing(0,1,0),at=0,','let sai=0,parte=0,angle=landing(0,1,0),at=0,'],
 ['const u=Math.min(1,(now-brake.t)/brake.ms);\n   angle=brake.from+(brake.to-brake.from)*u*(2-u);paint();\n   if(u>=1)return rest();','const q=freando(brake,now);angle=q.angulo;paint();\n   if(q.parou)return rest();'],
 ['speed=Math.min(SPEED,speed+dt*SPEED/220);angle+=speed*dt;paint();','speed=Math.min(SPEED,speed+dt*SPEED/220);angle=parte+percurso(now-sai);paint();'],
 ['const n=nearest(angle,x);index=n.index;\n  brake={t:fc.now(),from:angle,to:n.to,ms:2*(n.to-angle)/Math.max(.2,speed)};','const t=fc.now();brake=freada(brake?freando(brake,t):{angulo:parte+percurso(t-sai),v:solta(t-sai)},t,meio=>nearest(meio,x,FOLGA));index=brake.index;'],
 ['brake=null;speed=raf?speed:0;','brake=null;speed=raf?speed:0;sai=fc.now();parte=angle;']);
// Letreiros SUPER, MEGA e MAX e o número que salta da roda medem-se pela casa. Na oficial a janela tem 3 casas de largura; aqui o círculo tem 4,3.
// Vezes 1,3 eles voltam a tomar a janela inteira, com os raios terminando no aro.
await troca(P+'royal-sign.mjs',['font-size:${m.width}px','font-size:${m.width*1.3}px']);
await troca(P+'royal-wheel.mjs',['big=m.width/95','big=m.width*1.3/95']);
// Câmera (zoom.mjs): o jogo avisa cada momento da rodada. Nenhuma espera, conta ou sorteio muda.
await troca(P+'royal-ui.mjs',["stage.classList.add('kr-trio-zoom');","stage.classList.add('kr-trio-zoom');fc._zoom?.trinca(depth);"],
 ['boom();lamps();quake();','boom();lamps();quake();fc._zoom?.estouro(times);'],
 ['struck=cash=true;coins.hit(multiplied);lamps();','struck=cash=true;coins.hit(multiplied);lamps();fc._zoom?.total(multiplied?fc._cloudSpin?.outcome?.cascade?.spinX:1);']);
// Animação sem fim continua viva fora da tela e segura a cena inteira na memória: ela é encerrada antes de a cena sair.
const SOLTA='layer.remove=()=>{for(const a of layer.getAnimations({subtree:true}))if(a.effect.getTiming().iterations===Infinity)a.cancel();Element.prototype.remove.call(layer);};';
await troca(P+'royal-power.mjs',["fit();front.append(layer);coins.offer();","fit();front.append(layer);fc._zoom?.poder(true);coins.offer();"],
 ['off(){live=false;','off(){live=false;fc._zoom?.poder(false);'],["layer.className='kr-trio kr-power';","layer.className='kr-trio kr-power';"+SOLTA],
 ["await later(CROSS);\n  coins.land();","await later(CROSS);\n  fc._zoom?.poder(false);fc._zoom?.pousa();coins.land();"]);
await troca(P+'royal-wheel.mjs',["if(q.parou)return rest();","if(q.parou){rest();fc._zoom?.parou();return;}"]);
// Escudo e joia voam maiores e pousam no tamanho da vaga; o escudo da defesa sai da vaga nesse mesmo tamanho.
await troca('ui/park/motion.js',['scale(${(1.15-.55*e).toFixed(2)})','scale(${(1.4-.99*e).toFixed(2)})'],['translate(${tx-H}px,${ty-H}px) scale(.6)','translate(${tx-H}px,${ty-H}px) scale(.41)']);
// O contador agora traz o trilho junto: o pulo de quando a peça chega é menor, para o trilho não subir na roda.
await troca('ui/park/motion.js',["{transform:'scale(1.22)'},{transform:'scale(1)'}],{duration:230","{transform:'scale(1.07)'},{transform:'scale(1)'}],{duration:230"]);
// Respingos do prêmio nas casas da slot aberta.
await troca('ui/park/circus-aaa-fx.js',['return { x: 78 + col * 148, y: 260 + row * 134 };','return { x: 120.8 + col * 105.7, y: 353.9 + row * 80.1 };']);
// Peças das pontas da fita: quem escolhe é vizinhas.mjs. O recorte do giro parcial acompanha o círculo, mais alto e mais largo que a janela antiga.
await troca('ui/park/reel-tape.js',
 ['symbol=neighbor(from[column],-1)','symbol=root.KingRicoVizinhas?.sai(column,0)??neighbor(from[column],-1)'],
 ['symbol=neighbor(from[column+6],1)','symbol=root.KingRicoVizinhas?.sai(column,1)??neighbor(from[column+6],1)'],
 ['symbol=neighbor(target[column],-1)','symbol=root.KingRicoVizinhas?.chega(column,0,target)??neighbor(target[column],-1)'],
 ['symbol=neighbor(target[column+6],1)','symbol=root.KingRicoVizinhas?.chega(column,1,target)??neighbor(target[column+6],1)'],
 // A fita já nasce no lugar: sem isto, o primeiro quadro do giro a mostrava meia casa acima.
 ["view.append(film);host.append(view,detail,tiger);","tiger.style.transform=detail.style.transform=film.style.transform='translate3d(0,64px,0)';view.append(film);host.append(view,detail,tiger);"],
 ["tile.append(art);","const fim=-Math.round(stop/PITCH);if(item.index===-1||item.index===fim-1)root.KingRicoVizinhas?.poe(tile,art,column,0);if(item.index===3||item.index===fim+3)root.KingRicoVizinhas?.poe(tile,art,column,1);\n     tile.append(art);"],
 ["'M0 '+(top===0?0:top+4)+'H126V'+(bottom===HEIGHT?HEIGHT:bottom-4)+'H0Z'","'M-30 '+(top===0?-30:top+4)+'H156V'+(bottom===HEIGHT?HEIGHT+30:bottom-4)+'H-30Z'"],
 // Ao parar, a fita fica mais uns quadros atrás da peça fixa, no mesmo lugar: sem isto a terceira fita piscava vazia depois do suspense, enquanto o navegador desenhava a peça.
 ["dispose(){if(disposed)return;disposed=true;host.remove();","dispose(fica){if(disposed)return;disposed=true;const fim=performance.now()+130,sai=()=>!fica||performance.now()>fim||windows.some(n=>n.classList.contains('kr-out'))?host.remove():requestAnimationFrame(sai);sai();"]);
await troca('Fortune Circus.dc.html',['c.onDone?.();tape?.dispose();','c.onDone?.();tape?.dispose(true);']);
// SUPER, MEGA e MAX: os seis pedaços das pontas explodem junto com a grade.
// A primeira trinca parava a tela uns 0,2 s: a folha das peças (6144x512) era aberta na hora de desenhar a luz, no meio da festa. Agora ela já fica aberta, fora da linha principal, desde a entrada.
await troca(P+'royal-trio.mjs',
 ["const i=new Image();i.src=url;images.set(url,i);","const i=new Image();i.src=url;images.set(url,i);fetch(url).then(r=>r.blob()).then(createImageBitmap).then(b=>{i.aberta=b;},()=>{});"],
 ["s.clip();s.drawImage(image,","s.clip();s.drawImage(image.aberta||image,"],
 // O raio da trinca corre sem fim: ficava uma trinca na memória por prêmio.
 ["layer.className='kr-trio';","layer.className='kr-trio';"+SOLTA]);
await troca(P+'royal-trio.mjs',
 ["const core=piece('kr-core',meet,layer)","const pontas=(window.KingRicoVizinhas?.alvos()||[]).map(v=>{const light=halo(v.peca,null,true),own=numbers(getComputedStyle(v.peca).scale);light.style.cssText+=`;left:${v.x-PAD}px;top:${v.y-PAD}px;scale:${own[0]*v.k} ${own[1]*v.k};visibility:hidden`;layer.append(light);return {light,at:[v.x+v.w/2,v.y+v.h/2]};});\n   const core=piece('kr-core',meet,layer)"],
 ["cells.forEach(cell=>cell.classList.add('kr-out'));","cells.forEach(cell=>cell.classList.add('kr-out'));window.KingRicoVizinhas?.estoura();"],
 ["for(const {i,light} of others){\n    const at=middle(i),","for(const {i,light,at=middle(i)} of [...others,...pontas]){\n    const "]);
// Brilho e cometas da moldura: agora correm um círculo.
await troca('Fortune Circus.dc.html',['const r = 6, X = PAD + 1','const r = frame.width / 2 - 1, X = PAD + 1'],
 ['K(CX + 30, B, .04, 1), K(R, B, o1, 1), K(R, T, o2, 1), K(CX + 8, T, .97, 1)','...volta(.04, .97)'],
 ['K(R - 6, B + 6, f(lead), 1),\n        K(R, B, f(lead) + (1 - f(lead)) * o1 * .15, 1), K(R, T, f(lead) + (1 - f(lead)) * o2, 1), K(CX + 8, T, .97, 1)','...volta(f(lead), .97)'],
 ["opacity: op });\n      if (late)","opacity: op }), volta = (a, b) => Array.from({ length: 13 }, (_, n) => { const g = Math.PI * (.04 + .94 * n / 12); return K(CX + s1 * Math.sin(g), (T + B) / 2 + s1 * Math.cos(g), a + (b - a) * n / 12, 1); });\n      if (late)"]);
// Tela cheia no primeiro toque, onde quer que ele caia (o presente do dia vem antes da slot), e não só em Android.
await troca('ui/app-shell.js',["/Android/i.test(navigator.userAgent) && ",''],["closest?.('.park-circus-stage,.park-wheel-scene')","closest?.('body')"],['a,[role="dialog"],.kr-hud-row,.kr-menu-button','a,.kr-menu-button'],
 // O site do teste não tem o sw.js: pedi-lo só deixava um erro 404 em toda abertura.
 ["if ('serviceWorker' in navigator) {\n    addEventListener('load', () => navigator.serviceWorker.register('/sw.js', {updateViaCache:'none'}).catch(() => {}), {once:true});\n  }\n",'']);
// Abertura (dono, 27/12: "o mais leve possível que abra em todo celular"). Antes de abrir, a base espera por doze desenhos da máquina quadrada que a slot redonda nunca mostra: 1,9 MB para baixar.
// Aqui eles saem da fila e entra a cena do lugar em que a pessoa parou (places.mjs guarda a lista): o jogo só aparece com a pintura pronta, e já nela; o que se mexe vem junto, sem segurar a abertura. Na primeira vez, ou se a pintura mudou de nome numa publicação, abre pelo parque.
const SOBRA=['stage-lit','stage-off6','reel-strip','reel-strip-blur','symbols/sym-candy','machine/reel-frame-v1','machine/reel-paper-v2','machine/gauge-v2','fx/machine-front5','fx/machine-front6-off'];
await troca('ui/art-manifest.json',...SOBRA.map(n=>[`"assets/${n}.webp",`,'']),['assets/scenes/circus-garden-lawn-v2.webp",','assets/scenes/roda-circus.webp","assets/scenes/roda-horse.webp","assets/scenes/roda-carousel.webp","assets/scenes/roda-cover-circus.webp","assets/scenes/roda-sparks.webp",']);
await troca('ui/park/park.css',["background-image:url('/assets/scenes/circus-garden-lawn-v2.webp')",'background-image:none']);
await troca('Fortune Circus.dc.html',...['stage-lit','reel-strip','reel-strip-blur','stage-off6'].map(n=>[`<img data-asset="assets|${n}.webp" src="assets/${n}.webp" alt="">`,'']),['<img data-asset="assets|bleed|stage-bleed-v5.png" src="assets/bleed/stage-bleed-v5-lossless.webp" alt="">',''],
 ["[FC_ASSET('assets/reel-strip.webp'), FC_ASSET('assets/reel-strip-blur.webp'), ...reelArts]",'reelArts'],["[FC_ASSET('assets/stage-lit.webp'), ...reelArts]",'reelArts']);
// Cada desenho da fila tinha 15 s para chegar. Em internet de 2 megabits a fila inteira leva mais que isso, e o jogo não abria. O aviso de demora, com o botão de tentar de novo, continua aos 15 s.
await troca('ui/loading.js',["reject(new Error('Image timeout')),15000)","reject(new Error('Image timeout')),90000)"],
 ['  Promise.all([...art.map(loadImage),',`  const doParque=/\\/roda-(circus|horse|carousel|cover-circus|sparks)/,parque=art.filter(src=>doParque.test(src));let cena=parque;
  try{cena=JSON.parse(localStorage.getItem('kingRico.teste.cena'))||parque;}catch{}
  setTimeout(()=>cena.slice(1).forEach(src=>{new Image().src=src;}));
  Promise.all([...art.filter(src=>!doParque.test(src)).map(loadImage),loadImage(cena[0]).catch(()=>loadImage(parque[0])),`]);
// Fundos recompostos para a roda: o Parque Real (arte/parque), oito cenas da prévia, com luzes e recortes próprios (arte/fundos.py), e seis lugares novos (arte/fundos_novos.py). O que se mexe acompanha o lado em que está.
const LUGARES=['circus','egypt','paris','new-york','fuji','great-wall','taj-mahal','london','moscow'],cenas='assets/scenes/';
// storm, clock e gherkin-rain são só matéria da pintura do temporal (arte/chuva.py): não vão para o site.
for(const f of await readdir(path.join(aqui,'arte/cenas')))if(!/^roda-(storm|clock|gherkin-rain)\.webp$/.test(f))await cp(path.join(aqui,'arte/cenas',f),path.join(jogo,f.endsWith('.mjs')?P+(f==='luzes.mjs'?'place-lights.mjs':f):cenas+f));
for(const f of await readdir(path.join(aqui,'arte/minis')))await cp(path.join(aqui,'arte/minis',f),path.join(jogo,cenas+f));      // miniaturas do botão de fundo (minis.cjs)
const lugares=await readFile(path.join(jogo,P,'places.mjs'),'utf8'),antigas=LUGARES.map(id=>lugares.match(new RegExp(`/assets/scenes/royal-${id}-v\\d+\\.webp`))[0]);
await troca(P+'places.mjs',...LUGARES.map((id,i)=>[antigas[i],`/assets/scenes/roda-${id}.webp`]),...LUGARES.map((id,i)=>[antigas[i].replace('royal-','mini-'),`/assets/scenes/roda-mini-${id}.webp`]),
 // O próximo lugar espera já aberto na memória: ao viajar, ele aparece no mesmo toque.
 ['const ready=async src=>{const image=new Image();','let quente=[];\n const ready=async src=>{const image=new Image();quente.push(image);'],
 ['if(asked!==place)return;\n  if(!loaded)','if(asked!==place)return;\n  quente=[];\n  if(!loaded)'],['if(place!==shown)load(place);','if(place!==shown){quente=[];return load(place);}'],
 ["name:'Circo Real'","name:'Parque Real'"],                   // a primeira cena mudou de nome (dono, 27/12)
 [" let shown=PLACES[0],asked=PLACES[0];\n live(shown.id);",` // O jogo abre no lugar em que a pessoa parou: a tela de carregamento já esperou pela pintura dele (ui/loading.js), que fica guardada aqui, com o que se mexe nela.
 const CENA='kingRico.teste.cena',guarda=place=>{try{place===PLACES[0]?localStorage.removeItem(CENA):localStorage.setItem(CENA,JSON.stringify([place.art,...LIFE[place.id].art]));}catch{}};
 let guardada;try{guardada=JSON.parse(localStorage.getItem(CENA))?.[0];}catch{}
 let shown=PLACES.find(p=>p.art===guardada)||PLACES[0],asked=shown;guarda(shown);`],
 ['const loaded=place===PLACES[0]||await load(place);','const loaded=await load(place);'],
 [' async function show(place){',` // O endereço da imagem vai numa regra de estilo. Numa variável de CSS, como era, cada passo de qualquer animação fazia o navegador achar que a imagem tinha mudado e redesenhar o fundo inteiro, umas doze vezes por segundo.
 const regra=document.head.appendChild(document.createElement('style'));let emCima=shown.art;
 const pinta=(cima,baixo)=>{emCima=cima;regra.textContent=[['',baixo],['::before',cima]].map(([onde,arte])=>\`.park-circus-scene .park-circus-ambient.park-circus-ambient.park-circus-ambient\${onde}{background-image:url("\${arte}")!important}\`).join('');};
 if(shown!==PLACES[0]){pinta(shown.art,shown.art);scene.dataset.place=shown.id;}
 const abriu=shown;load(abriu).then(()=>{if(asked===abriu)live(abriu.id);});       // o que se mexe entra junto, macio, quando já chegou inteiro
 async function show(place){`],
 ["  ambient.style.setProperty('--kr-place-old',`url(\"${shown.art}\")`);\n  ambient.style.setProperty('--kr-place',`url(\"${place.art}\")`);","  pinta(place.art,emCima);guarda(place);"],
 // Depois de Moscou a viagem segue por seis lugares que a prévia não tem; a penúltima parada é a Lua e a última, o Espaço (dono, 26/12).
 ["mini:'/assets/scenes/roda-mini-moscow.webp'}];",`mini:'/assets/scenes/roda-mini-moscow.webp'},
 {id:'rio',name:'Rio de Janeiro',art:'/assets/scenes/roda-rio.webp',mini:'/assets/scenes/roda-mini-rio.webp'},
 {id:'mediterranean',name:'Mediterrâneo',art:'/assets/scenes/roda-mediterranean.webp',mini:'/assets/scenes/roda-mini-mediterranean.webp'},
 {id:'dubai',name:'Dubai',art:'/assets/scenes/roda-dubai.webp',mini:'/assets/scenes/roda-mini-dubai.webp'},
 {id:'sydney',name:'Sydney',art:'/assets/scenes/roda-sydney.webp',mini:'/assets/scenes/roda-mini-sydney.webp'},
 {id:'moon',name:'Lua',art:'/assets/scenes/roda-moon.webp',mini:'/assets/scenes/roda-mini-moon.webp'},
 {id:'space',name:'Espaço',art:'/assets/scenes/roda-space.webp',mini:'/assets/scenes/roda-mini-space.webp'}];`]);
await troca(P+'royal.css',[antigas[0],'/assets/scenes/roda-circus.webp']);
// O teste dos lugares cobra as mesmas regras, com os nomes daqui. O Fuji não tem folha de janelas acesas: no lugar do pagode está a Skytree.
await troca('tests/places.test.mjs',["art.replace('royal-','mini-')","art.replace('roda-','roda-mini-')"],["['fuji','moscow',","['moscow',"],["'life-lights-'+id","'roda-lights-'+id"]);
const vida=id=>id==='moscow'?'':`const esq=lado(tela,'${id}','e'),frame=lado(tela,'${id}','d');`;
await troca(P+'place-life.mjs',
 // Parque Real (dono, 27/12): a cena inteira é nova, uma pintura só (arte/parque), e o pouco que se mexe nela está em vida.mjs. Da prévia não sobra nada aqui.
 [(await readFile(path.join(jogo,P,'place-life.mjs'),'utf8')).match(/function circus\(frame\)\{[\s\S]*?\n\}\n/)[0],"function circus(tela){\n return parque({piece,forever},tela,PARQUE);\n}\n"],
 ["const W=863,H=1823;","import {GRUPOS} from './grupos.mjs';\nimport {PARQUE} from './parque.mjs';\nimport {parque,caravana,barcos,skytree,gatos,tsurus,peixes,muralha,cometa,rioDoTaj,nuvens,temporal,tempo,frenteDaCidade,rodaAcesa,pernasDaRoda,predio,janelasAcesas,francesa,luzinhas,neve,cupulas,relogio,estrelas} from './vida.mjs';\nconst W=863,H=1823;\nfunction lado(tela,id,k){const [s,ax,ay,dx,dy]=GRUPOS[id][k];return piece(tela,{x:0,y:0,w:0,h:0,css:`transform-origin:0 0;transform:translate(${dx-s*ax}px,${dy-s*ay}px) scale(${s});`});}\nfunction coberta(tela,id,art){const [x,y,a,b]=GRUPOS[id].cobre;piece(tela,{x,y,w:a-x,h:b-y,art});}"],
 ...[['egypt','egypt'],['paris','paris'],['fuji','fuji'],['greatWall','great-wall'],['tajMahal','taj-mahal'],['london','london'],['moscow','moscow']].map(([f,id])=>[`function ${f}(frame){`,`function ${f}(tela){\n ${vida(id)}`]),
 ["art:['/assets/scenes/life-horse.webp','/assets/scenes/life-carousel.webp','/assets/scenes/life-bulbs.webp','/assets/scenes/life-balloon.webp']","art:['/assets/scenes/roda-horse.webp','/assets/scenes/roda-carousel.webp','/assets/scenes/roda-sparks.webp','/assets/scenes/roda-cover-circus.webp']"],
 // Egito: a caravana atravessa a tela inteira, em vez de rodar sem fim no canto.
 [`// Uma caravana cruza a crista da duna: viajante e carga se revezam. O pé pisa por 20 px em 62% do passo,
 // e a volta tem seis passos certos: não escorrega na areia nem dá pulo na emenda.
 const step=2500,gap=20/.62*3;
 const sand=piece(frame,{x:40,y:186,w:200,h:90,css:'overflow:hidden;'});
 const train=piece(sand,{x:0,y:0,w:0,h:0});
 for(let k=0;k<5;k++)acted(piece(train,{x:198-gap*k,y:6,w:77.5,h:80,art:'/assets/scenes/life-caravan.webp'}),32,Array.from({length:16},(_,q)=>[k%2*16+(q+k%2*7)%16,step/16]));
 forever(train,[{transform:'translateX(0)'},{transform:\`translateX(\${gap*2}px)\`}],step*6);
 piece(frame,{x:40,y:176,w:200,h:114,art:'/assets/scenes/life-cover-egypt-v2.webp'});`,`caravana({piece,forever,acted},tela,'/assets/scenes/roda-caravan.webp',GRUPOS.egypt.crista);
 coberta(tela,'egypt','/assets/scenes/roda-cover-egypt.webp');`],["'/assets/scenes/life-caravan.webp'","'/assets/scenes/roda-caravan.webp'"],
 ['forever(piece(frame,{x:x-80,y:300','forever(piece(tela,{x:x-80,y:300'],['acted(piece(frame,{x:x-28,y:334','acted(piece(tela,{x:x-28,y:334'],
 // Paris sem moinho: ali fica o Arco do Triunfo.
 [`// As pás do moinho vermelho, longe, giram devagar; nas fachadas, as janelas acendem e apagam.
 forever(piece(frame,{x:94,y:182,w:112,h:112,art:'/assets/scenes/life-mill.webp'}),[{transform:'rotate(0deg)'},{transform:'rotate(360deg)'}],32000);`,`// Nas fachadas e nos prédios em volta do Arco, as janelas acendem e apagam; no vão dele, a bandeira balança.
 francesa({piece,forever},tela,'/assets/scenes/roda-france.webp');`],["art:['/assets/scenes/life-mill.webp',","art:['/assets/scenes/roda-france.webp',"],['#0000 60px,#000 260px,#000 716px,#0000 780px','#0000 270px,#000 386px,#000 651px,#0000 688px'],
 // Muralha: três monges treinam bem mais longe, as lanternas das casinhas respiram e o panda come bambu.
 ["acted(piece(frame,{x:465,y:102,w:40,h:48,art:'/assets/scenes/life-monk-v3.webp'}),19,KATA);","muralha({piece,forever},tela,GRUPOS['great-wall'],KATA,'/assets/scenes/life-monk-v3.webp','/assets/scenes/roda-panda.webp','/assets/scenes/roda-flag.webp');"],
 ["art:['/assets/scenes/life-monk-v3.webp']","art:['/assets/scenes/life-monk-v3.webp','/assets/scenes/roda-panda.webp','/assets/scenes/roda-flag.webp']"],['const flock=piece(frame,','const flock=piece(tela,'],
 // Taj: as lanternas sobem da margem do Ganges.
 ['[92,30,24,.1,96],[158,22,31,.62,96],[404,30,30,.4,-60],[436,20,38,.85,-60]','[78,20,24,.1,166],[226,24,31,.62,166],[604,27,30,.4,-60],[752,20,38,.85,166]'],['const lamp=piece(frame,','const lamp=piece(tela,'],
 // Taj Mahal: um cometa cruza o céu da esquerda, atrás das lanternas.
 [' // Lanternas de papel subindo na noite;'," cometa({piece,forever},tela,'/assets/scenes/roda-comet.webp');\n coberta(tela,'taj-mahal','/assets/scenes/roda-cover-taj-mahal.webp');\n rioDoTaj({piece,forever},tela,{barco:'/assets/scenes/roda-ganges-boat.webp',lamparina:'/assets/scenes/roda-ganges-diya.webp',chamas:'/assets/scenes/roda-ganges-diyas.webp'});\n // Lanternas de papel subindo na noite;"],["'taj-mahal':{build:tajMahal,art:[","'taj-mahal':{build:tajMahal,art:['/assets/scenes/roda-comet.webp','/assets/scenes/roda-cover-taj-mahal.webp','/assets/scenes/roda-ganges-boat.webp','/assets/scenes/roda-ganges-diya.webp','/assets/scenes/roda-ganges-diyas.webp',"],
 // Nova York: barquinhos no rio.
 ["const stop=windows(frame,'/assets/scenes/life-lights-new-york.webp'","barcos({piece,forever,acted},frame,'/assets/scenes/roda-boat.webp','/assets/scenes/roda-ferry.webp');\n const stop=windows(frame,'/assets/scenes/life-lights-new-york.webp'"],["art:['/assets/scenes/life-lights-new-york.webp']","art:['/assets/scenes/life-lights-new-york.webp','/assets/scenes/roda-boat.webp','/assets/scenes/roda-ferry.webp']"],
 // Fuji: fumaça sem a névoa que ficava cortada no céu azul, a Skytree acesa, tsurus, os dois maneki-neko acenando e um peixe ou outro no lago. Sem pagode, não há janela que acende.
 ["return windows(frame,'/assets/scenes/life-lights-fuji.webp',LIGHTS.fuji,3400,.65);",`skytree({piece,forever},tela,GRUPOS.fuji,'/assets/scenes/roda-skytree.webp');
 tsurus({piece,forever},tela,'/assets/scenes/roda-tsuru.webp');
 gatos({piece,forever},tela,GRUPOS.fuji,{e:'/assets/scenes/roda-aceno-e.webp',d:'/assets/scenes/roda-aceno-d.webp'});
 peixes({piece,forever,acted},tela,'/assets/scenes/roda-koi.webp');`],["art:['/assets/scenes/life-smoke.webp','/assets/scenes/life-lights-fuji.webp']","art:["+['smoke','skytree','tsuru','aceno-e','aceno-d','koi'].map(n=>`'/assets/scenes/roda-${n}.webp'`).join()+"]"],["h:88,art:'/assets/scenes/life-smoke.webp'","h:88,art:'/assets/scenes/roda-smoke.webp'"],
 // Londres: o relógio é o da prévia; a roda-gigante gira do mesmo jeito, com desenho próprio. De trás para a frente: o que é do sol (nuvens, roda, prédios, 30 St Mary Axe, janelas), a pintura do temporal, os ponteiros, as luzes da roda e a chuva.
 ["const esq=lado(tela,'london','e'),frame=lado(tela,'london','d');","const sol=piece(tela,{x:0,y:0,w:0,h:0}),[longe]=nuvens({piece,forever},sol,'/assets/scenes/roda-clouds.webp');\n const esq=lado(sol,'london','e');"],["const clock=piece(frame,","pernasDaRoda({piece},esq,'/assets/scenes/roda-stand.webp');\n predio({piece},sol,'/assets/scenes/roda-gherkin.webp');\n janelasAcesas({piece,forever},sol,['/assets/scenes/roda-windows-a.webp','/assets/scenes/roda-windows-b.webp','/assets/scenes/roda-windows-c.webp']);\n const chuvoso=temporal({piece,forever},tela,'/assets/scenes/roda-london-storm.webp');\n const frame=lado(tela,'london','d'),clock=piece(frame,"],["london:{build:london,art:[","london:{build:london,art:['/assets/scenes/roda-clouds.webp','/assets/scenes/roda-stand.webp','/assets/scenes/roda-gherkin.webp','/assets/scenes/roda-windows-a.webp','/assets/scenes/roda-windows-b.webp','/assets/scenes/roda-windows-c.webp',"],
 ["forever(hour,[{transform:'rotate(300deg)'},{transform:'rotate(660deg)'}],21600*12);","forever(hour,[{transform:'rotate(300deg)'},{transform:'rotate(660deg)'}],21600*12);\n const luzes=lado(tela,'london','e');\n rodaAcesa({piece,forever},luzes,'/assets/scenes/life-eye.webp',{neon:'/assets/scenes/roda-neon.webp',cabines:'/assets/scenes/roda-cabins.webp',pernas:'/assets/scenes/roda-legs.webp'});\n return tempo({piece},tela,{temporal:chuvoso,sol,longe,luzes});"],
 ['const air=piece(frame,{x:40,y:174,w:188,h:176','const air=piece(esq,{x:40,y:174,w:188,h:188'],
 ["piece(frame,{x:40,y:174,w:188,h:176,art:'/assets/scenes/life-cover-london.webp'})","frenteDaCidade({piece},sol,'/assets/scenes/roda-cover-london.webp')"],
 ...['paris','taj-mahal'].map(id=>[`windows(frame,'/assets/scenes/life-lights-${id}.webp'`,`windows(tela,'/assets/scenes/roda-lights-${id}.webp'`]),
 ['/assets/scenes/life-eye.webp','/assets/scenes/roda-eye.webp'],['/assets/scenes/life-lights-','/assets/scenes/roda-lights-'],['/assets/scenes/life-cover-egypt-v2.webp','/assets/scenes/roda-cover-egypt.webp'],['/assets/scenes/life-cover-','/assets/scenes/roda-cover-']);
for(const f of await readdir(path.join(jogo,cenas)))if(/^(mini-.*|royal-.*-v\d+|life-(lights|cover)-.*|life-(horse|carousel|bulbs|balloon|mill|caravan|eye|snow|bell))\.webp$/.test(f)&&(antigas.includes('/'+cenas+f)||/^(life|mini)-/.test(f)))await rm(path.join(jogo,cenas,f));
// Rio, Mediterrâneo, Dubai e Sydney: lugares que só o teste tem, com as próprias medidas.
const CUPULAS=['ouro','vermelha','azul','verde','laranja','turquesa','rosa'];
const feita=await readFile(path.join(jogo,P+'place-life.mjs'),'utf8'),sinos=feita.slice(feita.indexOf(' // Três sinos balançam'),feita.indexOf(' return stop;\n}\n\n// Fogos de verdade'));
await troca(P+'place-life.mjs',["import {GRUPOS} from './grupos.mjs';","import {GRUPOS} from './grupos.mjs';\nimport {NOVOS} from './novos.mjs';\nimport {novos} from './vida.mjs';\nObject.assign(GRUPOS,NOVOS);"],
 ["'/assets/scenes/roda-cover-moscow.webp']}};","'/assets/scenes/roda-cover-moscow.webp']},\n ...novos({piece,forever,coberta},NOVOS)};"],
 // Moscou: a catedral está no meio (dono, 25/12). Sai o campanário com os três sinos, e a neve da prévia, que pesava 18 MB, dá lugar à do teste.
 // As janelas entram por último: antes da neve, o navegador cria uma camada do tamanho da tela (12 MB) só para elas.
 [sinos,` for(const pinheiro of GRUPOS.moscow.natal)luzinhas({piece,forever},tela,pinheiro);          // um de cada vez: folha que vai de um ao outro pesa dez vezes mais\n const giro=cupulas({piece},tela,GRUPOS.moscow.cupulas,{${CUPULAS.map(n=>`${n}:'/assets/scenes/roda-cupula-${n}.webp'`)}});\n relogio({piece,forever},tela,[761,333.1]);\n estrelas({piece,forever},tela);\n const para=neve({piece},tela),janelas=windows(tela,'/assets/scenes/roda-lights-moscow.webp',LIGHTS.moscow,2600,.6),stop=()=>{janelas();giro();para();};\n`],
 ["art:['/assets/scenes/life-snow.webp','/assets/scenes/roda-lights-moscow.webp','/assets/scenes/life-bell.webp','/assets/scenes/roda-cover-moscow.webp']",`art:['/assets/scenes/roda-lights-moscow.webp',${CUPULAS.map(n=>`'/assets/scenes/roda-cupula-${n}.webp'`)}]`]);
// Cena que sai leva junto as próprias animações. Sem cancelar, as sem fim seguiam vivas a cada troca de lugar: em 40 trocas o jogo parado passava a dar 55% mais trabalho ao processador.
await troca(P+'place-life.mjs',['export function installLife(ambient){','const solta=cena=>{for(const a of cena.getAnimations({subtree:true}))a.cancel();cena.remove();};\nexport function installLife(ambient){'],
 ['old?.remove();','if(old)solta(old);'],['.finished.finally(()=>old.remove());','.finished.finally(()=>solta(old));']);
// Passaporte (dono, 26/12): três em linha valem um carimbo, os carimbos e as moedas abrem o próximo lugar, no lugar da meta de saldo. Regras em passaporte.cjs, tela em passaporte.mjs.
await cp(path.join(aqui,'passaporte.cjs'),path.join(jogo,'cloud/passaporte.cjs'));for(const f of ['passaporte.mjs','passaporte.css','carimbos.mjs'])await cp(path.join(aqui,f),path.join(jogo,P,f));
for(const f of ['roda-passaporte.webp','roda-capa-passaporte.webp'])await cp(path.join(aqui,'arte/passaporte',f),path.join(jogo,'assets/symbols',f));
await troca(P+'director.mjs',["import {STOCK} from './swap.mjs';","import {STOCK} from './swap.mjs';\nimport passe from '../../cloud/passaporte.cjs';"],
 ['mega:[130,190]};',`mega:[130,190],passaporte:passe.etapa(1).vao};
// A descida da onda também acaba por tempo, em giros. Antes ela só acabava se o saldo voltasse ao começo, e ele continuava subindo:
// depois do primeiro topo, uns quarenta giros, festa e MAX nunca mais apareciam. Para as festas de volta não inflarem o saldo, a descida paga prêmios menores, na mesma frequência.
export const DESCIDA=[120,180];`],
 ['desce:{nada:81,pequeno:14,medio:4,grande:1,seca:5}','desce:{nada:84,pequeno:15,medio:1,seca:5,alivio:{pequeno:1}}'],
 ['return weighted({pequeno:55,medio:38,grande:7},rng);','return weighted(MOOD[now].alivio||{pequeno:55,medio:38,grande:7},rng);'],
 ["return k==='festa'&&rng()<.25?'max':k; // Uma em cada quatro festas é MAX.",`if(k!=='festa')return k;
  // Uma em cada quatro festas é MAX, e depois de seis sem ele a próxima é certa.
  const max=(d.jejum=(d.jejum||0)+1)>6||rng()<.25;
  if(max)d.jejum=0;
  return max?'max':k;`],
 // A trinca de passaportes vem montada, como o MAX: solto, ele só enfeita, e nunca há três na grade.
 ['function candidate(p,park,data,rng,scene){',`function trinca(rng){
 const grid=engine.roll(rng);
 for(const i of engine.ALL_LINES[Math.min(7,Math.floor(rng()*8))])grid[i]=passe.PASSE;
 return grid;
}
function solta(x,rng){
 let quantos=[.06,.26].filter(p=>rng()<p).length;
 const livres=x.grid.flatMap((s,i)=>engine.CASH.includes(s)&&!x.res.cells.includes(i)?[i]:[]);
 while(quantos-->0&&livres.length)x.grid[livres.splice(Math.floor(rng()*livres.length),1)[0]]=passe.PASSE;
}
function candidate(p,park,data,rng,scene){`],
 ["const ready=scene==='max'?Array(9).fill(rng()<.5?10:2):null;\n return {x:parkRules.spin(p,state,data.bet,data.requestId,rng,{villain,ready,stock:true}),state};",
  "const ready=scene==='max'?Array(9).fill(rng()<.5?10:2):scene==='passaporte'?trinca(rng):null;\n const x=parkRules.spin(p,state,data.bet,data.requestId,rng,{villain,ready,stock:true});\n if(!villain&&!ready)solta(x,rng);\n return {x,state};"],
 ["if(scene==='bala'||scene==='escudo'){\n  if(scene==='bala'?!ammo||shield:!shield||ammo)return false;","if(scene==='bala'||scene==='escudo'||scene==='passaporte'){\n  if(scene==='passaporte'?ammo||shield||x.grid.includes(engine.SHOT):scene==='bala'?!ammo||shield:!shield||ammo)return false;"],
 ["if(EVERY[visit])d.next[visit]=between(EVERY[visit==='bala'&&x.peaches>=STOCK?'escudo':visit],rng);","if(EVERY[visit])d.next[visit]=between(visit==='passaporte'?passe.etapa(passe.jornada(park).lugar).vao:EVERY[visit==='bala'&&x.peaches>=STOCK?'escudo':visit],rng);"],
 [" d.last=balance-cost+x.winUnits-(x.tony?.stolenUnits||0);"," if(d.phase!=='desce')delete d.resta;\n else{d.resta??=between(DESCIDA,rng);if(--d.resta<0){d.phase='sobe';d.anchor=balance;delete d.resta;}}\n d.last=balance-cost+x.winUnits-(x.tony?.stolenUnits||0);"]);
await troca(P+'cascade.mjs',["import engine from '../../cloud/engine.cjs';","import engine from '../../cloud/engine.cjs';\nimport passe from '../../cloud/passaporte.cjs';"],
 ['armor=n?[]:trios(grid,engine.SHIELD);','armor=n?[]:trios(grid,engine.SHIELD),passes=n?[]:trios(grid,passe.PASSE);'],
 ['...armor.flat()])];','...armor.flat(),...passes.flat()])];'],['const step={ammo,armor,','const step={ammo,armor,...(passes.length?{passes}:{}),']);
await troca(P+'round.mjs',["import engine from '../../cloud/engine.cjs';","import engine from '../../cloud/engine.cjs';\nimport passe from '../../cloud/passaporte.cjs';"],
 // O lugar deixa de ser meta de saldo: é o do passaporte.
 [`// Nível por saldo, em centavos. Nunca desce.
const FIRST_UNLOCK=600000,LEVEL_STEP=100000;
export function updateLevel(park,balance){
 const reached=balance<FIRST_UNLOCK?1:2+Math.floor((balance-FIRST_UNLOCK)/LEVEL_STEP);
 park.coinLevel=Math.max(park.coinLevel||1,reached);
 park.nextLevelCoins=(FIRST_UNLOCK+(park.coinLevel-1)*LEVEL_STEP)/100;`,`export function updateLevel(park){
 park.coinLevel=passe.jornada(park).lugar;
 delete park.nextLevelCoins;`],
 ["if(!engine.BETS.includes(data.bet))fail('invalid-argument','Aposta inválida.');","if(!engine.BETS.includes(data.bet)||data.bet>passe.limite(park))fail('invalid-argument','Aposta inválida.');"],
 [' // Girar de novo deixa a troca anterior para trás.'," if(engine.ALL_LINES.some(l=>l.every(c=>outcome.grid[c]===passe.PASSE)))outcome.passaporte=passe.carimba(park,engine.units(data.bet));\n // Girar de novo deixa a troca anterior para trás."]);
await troca(P+'model.mjs',["import parkRules from '../../cloud/park.cjs';","import parkRules from '../../cloud/park.cjs';\nimport engine from '../../cloud/engine.cjs';\nimport passe from '../../cloud/passaporte.cjs';"],
 ['function prepare(park,p,{shields,shots,luck},stake){','function prepare(park,p,{shields,shots,luck,carimbos},stake){'],
 [' if(luck){park.spins=10-10/LUCK_GOAL;',` if(carimbos){
  const v=passe.jornada(park),onde=passe.agora(v),n=onde.vagas-1-onde.vaga;
  v.carimbos+=n;v.banco+=n*stake*passe.POR_CARIMBO; // a próxima trinca enche a página
 }
 if(luck){park.spins=10-10/LUCK_GOAL;`],
 ["  }else if(data.action==='swap'){",`  }else if(['pagina','viagem','volta'].includes(data.action)){
   if(!engine.BETS.includes(data.bet)||data.bet>passe.limite(park))fail('Aposta inválida.');
   const stake=engine.units(data.bet);
   if(data.action==='pagina')result={premio:passe.recebe(p,park,stake)};
   else if(data.action==='viagem')result={viagem:passe.viaja(p,park,stake)};
   else{ // só da aba Escolhas: visto pronto, com moedas para pagar, ou a volta do começo
    const v=data.do==='zero'?park.viagem=passe.novo():passe.jornada(park),e=passe.etapa(v.lugar);
    if(data.do==='pronta'){v.carimbos=Math.max(v.carimbos,e.carimbos);p.balanceUnits=Math.max(p.balanceUnits,e.preco*100+passe.SOBRA*stake);}
    result={};
   }
   p.revision++;
  }else if(data.action==='swap'){`]);
await troca('ui/park/reel-tape.js',['ORDER=[10,2,0,6,8,5,11,12,13,14]','ORDER=[10,2,0,6,8,5,9,11,12,13,14]'],['TRAVEL=[10,2,0,6,13,8,5,0,11,12,14]','TRAVEL=[10,2,0,6,13,8,5,9,0,11,12,14]']);
// Tela: contador na carteira, voo do carimbo, peça na fita e na tabela, atalhos da aba Escolhas.
await troca('cloud/engine.cjs',["'chest','','cape'","'chest','passe','cape'"]);
await troca('ui/park/reel-symbols.css',[':is([data-reel-symbol="10"],',':is([data-reel-symbol="9"],[data-reel-symbol="10"],'],
 ['.park-reels [data-reel-symbol="5"]{--reel-art:',`.park-reels [data-reel-symbol="9"]{--reel-art:url('/assets/symbols/roda-passaporte.webp');--reel-size:88.573840% 88.573840%;--reel-position:50.000000% 50.000000%;--reel-clip:5.713080% 5.713080% 5.713080% 5.713080%;}\n.park-reels [data-reel-symbol="5"]{--reel-art:`]);
await troca(P+'royal-ui.mjs',["import {installRoda} from './roda.mjs';","import {installRoda} from './roda.mjs';\nimport {installPasse} from './passaporte.mjs';"],
 [" const factor=document.createElement('div'),sure="," const passaporte=installPasse(fc,{cloud,scene,wallet,goal,pinta:paintPhase,aquece:places.warm});\n const factor=document.createElement('div'),sure="],
 ['function refresh(){\n  syncLevel();','function refresh(){\n  passaporte.sincroniza();'],
 ['const armor=s.armor||[],kept=[...s.ammo,...armor],','const armor=s.armor||[],passes=s.passes||[],kept=[...s.ammo,...armor,...passes],'],
 ["s.ammo.length?'+1 JOIA':'+1 ESCUDO'","s.ammo.length?'+1 JOIA':armor.length?'+1 ESCUDO':'+1 CARIMBO'"],
 ["const landed=Promise.all([s.ammo.length&&","const landed=Promise.all([passes.length&&passaporte.voa(cells[passes[0][1]],x.passaporte),\n    s.ammo.length&&"]);
await troca(P+'wallet-client.js',["Cloud.swap=spinId=>call({action:'swap',spinId,requestId:id()});","Cloud.swap=spinId=>call({action:'swap',spinId,requestId:id()});\n// Passaporte: prêmio da página, viagem e os atalhos da aba Escolhas.\nCloud.pagina=bet=>call({action:'pagina',bet,requestId:id()});\nCloud.viagem=bet=>call({action:'viagem',bet,requestId:id()});\nCloud.volta=(bet,faz)=>call({action:'volta',bet,do:faz,requestId:id()});"]);
await troca(P+'browser-wallet.mjs',[" lose:{grid:"," passe:{grid:trio(9)},'passe-pagina':{grid:trio(9),carimbos:'quase'},\n lose:{grid:"],
 ["['aula','full-clover','full-gem']","['aula','full-clover','full-gem','passe-pagina']"]);
await troca(P+'test-picker.mjs',[" ['Trinca',3,[['cape',"," ['Passaporte',3,[['passe','Ganhar carimbo',whole(passe)],['passe-pagina','Encher a página',whole(passe)]]],\n ['Trinca',3,[['cape',"],
 ["gem='/assets/symbols/roda-joia.webp';","gem='/assets/symbols/roda-joia.webp',passe='/assets/symbols/roda-passaporte.webp';"],
 // O passaporte vem primeiro e num grupo só: ganhar e encher pedem um giro; os dois últimos pulam a espera ou voltam ao começo.
 ["  // Fundo: a mesma escolha",`  const item=([id,label,art])=>button(label,get()===id,choose(id),art,'pic'),passaporte=globalThis.__fc?._passe;
  if(passaporte){
   const aviso=el('p',{className:'aviso',hidden:true}),faz=qual=>async()=>{try{await passaporte.teste(qual);close();}catch(e){aviso.textContent=e.message;aviso.hidden=false;}};
   aviso.setAttribute('role','status');
   group('Passaporte',3,...GROUPS.find(g=>g[0]==='Passaporte')[2].map(item),button('Viagem pronta',null,faz('pronta'),whole('/assets/scenes/roda-mini-egypt.webp'),'pic'),button('Volta do começo',null,faz('zero'),whole('/assets/scenes/roda-mini-circus.webp'),'pic'));
   list.lastChild.append(aviso);
  }
  // Fundo: a mesma escolha`],
 ["for(const [title,n,items]of GROUPS)group(title,n,...items.map(([id,label,art])=>button(label,get()===id,choose(id),art,'pic')));","for(const [title,n,items]of GROUPS)if(title!=='Passaporte')group(title,n,...items.map(item));"]);
// A maior aposta abre com os lugares: a tecla + para no limite e explica; a carteira recusa o que passar dele. Fechada, é a mesma tecla sem o sinal.
const tecla=await readFile(path.join(jogo,'assets/machine/bet-key-right-cap-v7.svg'),'utf8'),lisa=tecla.split('opacity=".5"/></g></g>\n');
if(lisa.length!==2)throw Error('A tecla + mudou de desenho.');
await writeFile(path.join(jogo,'assets/machine/roda-tecla-fechada.svg'),lisa[0]+'opacity=".5"/></g></g></svg>\n');
await troca('Fortune Circus.dc.html',['incBet = () => { if (!this.state.spinning && !this.state.feature) {','incBet = () => { if (!this.state.spinning && !this.state.feature && !this._passe?.teto()) {'],
 ['const next = cur === 0 ? 2 : Math.min(BETS.length - 1, cur + 1);','const next = cur === 0 ? 2 : Math.min(this._passe?.topo() ?? BETS.length - 1, cur + 1);']);
await troca('Fortune Circus.dc.html',["background-image: url('assets/symbols/roda-escudo.webp'); background-size: contain; background-repeat: no-repeat; background-position: 50% 50%;\"></div></div>\n      </div>","background-image: url('assets/symbols/roda-escudo.webp'); background-size: contain; background-repeat: no-repeat; background-position: 50% 50%;\"></div></div>\n        <div style=\"display: flex; flex-direction: column; align-items: center; gap: 5px; padding: 10px 4px 9px; border-radius: 14px; background: linear-gradient(180deg, rgba(255,255,255,.12), rgba(255,255,255,.04)); box-shadow: inset 0 0 0 1.5px rgba(255,210,87,.35);\"><div style=\"width: 54px; height: 54px; background-image: url('assets/symbols/roda-passaporte.webp'); background-size: contain; background-repeat: no-repeat; background-position: 50% 50%;\"></div></div>\n      </div>"]);
// O nível por saldo saiu: os testes cobram o lugar do passaporte. A fita decorativa ganhou uma peça, então cabe uma esmeralda a menos.
await troca('tests/preview-balance.test.mjs',['{...reply.park,coinLevel:before.coinLevel,nextLevelCoins:before.nextLevelCoins}','{...reply.park}'],['  // A fase só sobe com o saldo; todo o resto fica igual.\n  assert.ok(reply.park.coinLevel>=before.coinLevel);\n','']);
await troca('tests/reel-tape.test.cjs',['assert.equal(gems.length,6);','assert.ok(gems.length>=5);']);
await troca('tests/cascade.test.mjs',['assert.equal(receipt.park.coinLevel,Math.max(1,Math.floor(receipt.player.balance/1000)-4)); // Só o saldo abre fase.','assert.equal(receipt.park.coinLevel,1); // Saldo não abre lugar.'],
 ['assert.equal(unlock.park.coinLevel,2);','assert.equal(unlock.park.coinLevel,1);'],['assert.equal(unlock.park.nextLevelCoins,7000);','assert.equal(unlock.park.nextLevelCoins,undefined);'],
 ['(await setBalance(400000)).park.coinLevel,2)','(await setBalance(400000)).park.coinLevel,1)'],['.state().coinLevel,2)','.state().coinLevel,1)'],['(await setBalance(800000)).park.coinLevel,4)','(await setBalance(800000)).park.coinLevel,1)']);
await troca('tests/store.test.mjs',['a conta mostra o nível do saldo antes do primeiro giro, sem baixar depois nem mostrar o Good Luck','a conta mostra o lugar do passaporte antes do primeiro giro, sem mostrar o Good Luck'],['[8,13000,2,0]);','[1,undefined,2,0]);'],['assert.equal(rounds.view({...state,coinLevel:8},{balance:10}).coinLevel,8);','assert.equal(rounds.view({...state,viagem:{lugar:8,carimbos:0,banco:0}},{balance:10}).coinLevel,8);']);
await troca('tests/royal-trio.test.mjs',['kept=\\[\\.\\.\\.s\\.ammo,\\.\\.\\.armor\\]/','kept=\\[\\.\\.\\.s\\.ammo,\\.\\.\\.armor,\\.\\.\\.passes\\]/']);
// Aqui o primeiro toque em qualquer ponto da página abre a tela cheia, e não há service worker: os testes da casca acompanham.
await troca('tests/fullscreen.test.cjs',["selector.startsWith('.park-circus-stage')","selector==='body'"],["assert.equal(s.globalEvents.has('load'),true)","assert.equal(s.globalEvents.has('load'),false)"]);
await troca('tests/places.test.mjs',['size<15_000','size<28_000']); // a miniatura também é a foto do visto, em tela cheia
await cp(path.join(aqui,'passaporte.test.mjs'),path.join(jogo,'tests/passaporte.test.mjs'));
// Saldo e fundo escolhido próprios, para nunca se misturar com os da prévia.
await troca(P+'browser-wallet.mjs',["'kingRico.cascata.v1'","'kingRico.teste.slotNaRoleta.v1'"]);
// O fundo se escolhe só na aba Escolhas (dono, 26/12): o botão ao lado da engrenagem tapava o monumento.
await troca(P+'place-button.mjs',["'kingRico.fundo.v1'","'kingRico.teste.fundo.v1'"],[" scene.querySelector('.kr-hud-row').append(button);\n",'']);
await troca(P+'wallet-client.js',["'kingRico.cascata.pending'","'kingRico.teste.slotNaRoleta.pending'"]);
await troca('scripts/build-preview.mjs',["'V-'+git('rev-list','--count','--first-parent',versionBase+'..HEAD')","'TESTE'"],["badge.textContent='PRÉVIA · MOEDAS DE TESTE'","badge.className='tr-aviso';badge.textContent='TESTE · SLOT NA ROLETA · MOEDAS DE TESTE'"],["badge.style.cssText='position:fixed;bottom:0;left:0;right:0;background:#20152c;color:white;text-align:center;font:10px sans-serif;z-index:99999;pointer-events:none';",'']);
execFileSync(process.execPath,['scripts/build-preview.mjs'],{cwd:jogo,stdio:'inherit'});
// Caminhos relativos: o teste abre em qualquer pasta, sem ocupar endereço da prévia nem da oficial.
await rm(site,{recursive:true,force:true});await cp(path.join(jogo,'dist'),site,{recursive:true});
const fica=new Set(['assets','cloud','games','runtime','ui','support.js','King Rico.dc.html','KingRico.dc.html','Fortune Circus.dc.html']);
for(const nome of await readdir(site))if(!fica.has(nome))await rm(path.join(site,nome),{recursive:true,force:true});
await rm(path.join(site,'index.html'),{force:true});
await cp(path.join(site,'Fortune Circus.dc.html'),path.join(site,'index.html'));await rm(path.join(site,'Fortune Circus.dc.html'));
const pagina=await readFile(path.join(site,'index.html'),'utf8');
// O nome de cada fundo e de cada música leva o selo do próprio conteúdo: quem já abriu o teste não mistura arquivo antigo, guardado no celular, com código novo.
const selos={};
for(const pasta of [cenas,'assets/music/','assets/symbols/'])for(const f of await readdir(path.join(site,pasta)))if(/^roda-.*\.(webp|mp3)$/.test(f)){
 const fim=path.extname(f);selos[f]=f.slice(0,-fim.length)+'-'+createHash('sha1').update(await readFile(path.join(site,pasta,f))).digest('hex').slice(0,6)+fim;
 await rename(path.join(site,pasta,f),path.join(site,pasta,selos[f]));
}
// A folha de símbolos também: o nome dela aparece inteiro em todo lugar que a usa.
const folha='symbols-v7.webp',folhaNova='symbols-v7-'+createHash('sha1').update(await readFile(path.join(site,'assets',folha))).digest('hex').slice(0,6)+'.webp';
await rename(path.join(site,'assets',folha),path.join(site,'assets',folhaNova));await rm(path.join(site,'assets/symbols-v7.png'),{force:true});
for(const [antiga] of [BAU,ESCUDO,JOIA])for(const f of [antiga,antiga.replace('.webp','.png')])await rm(path.join(site,f),{force:true});      // ninguém mais pede
for(const e of await readdir(site,{recursive:true,withFileTypes:true})){
 // Fora do pacote: fontes que já entraram em cloud/client.js, mestres em PNG com versão WebP e textos.
 const inteiro=path.join(e.parentPath,e.name),nome=path.relative(site,inteiro);
 if(e.isFile()&&(/\.(md|LICENSE)$/.test(nome)||/^ui\/park\/(?!villain-dice-three).*\.js$/.test(nome)&&!pagina.includes(nome)||nome.endsWith('.png')&&await existe(inteiro.replace(/png$/,'webp')))){await rm(inteiro);continue;}
 if(!e.isFile()||!/\.(html|js|css)$/.test(e.name))continue;
 const f=path.join(e.parentPath,e.name),nivel=path.relative(site,e.parentPath).split(path.sep).filter(Boolean).length,volta=e.name.endsWith('.css')&&nivel?'../'.repeat(nivel):'./';
 const de=await readFile(f,'utf8');
 let para=de.replace(/(["'`(])\/(assets|ui|runtime|cloud|games)\//g,(_,q,d)=>q+volta+d+'/').replace(/(assets\/(?:scenes|music|symbols)\/)(roda-[a-z-]+\.(?:webp|mp3))/g,(tudo,p,n)=>selos[n]?p+selos[n]:tudo).replaceAll(folha,folhaNova);
 // import() resolve a partir do arquivo que chama, não da página.
 if(e.name==='client.js')para=para.replaceAll('"./ui/park/villain-dice-three.js','"'+'../'.repeat(nivel)+'ui/park/villain-dice-three.js');
 if(e.name==='index.html')para=para.replace(/<title>[^<]*<\/title>/,'').replace(/<head>/,'<head>\n<title>TESTE · King Rico: slot na roleta</title>\n<meta name="robots" content="noindex">\n<meta name="claude:search" content="Teste do King Rico: caça-níquel de 3 por 3 montado dentro de uma roleta dourada de multiplicadores, com fundo egípcio ao pôr do sol. Joga-se com moedas fictícias, tocando no botão roxo; escudos ficam à esquerda e joias de troca à direita.">');
 if(para!==de)await writeFile(f,para);
}
// O ?v= de cada arquivo sai do conteúdo final, já com os nomes novos dos fundos: quando só a arte muda, o celular também busca o código novo na hora.
for(const nome of (await readdir(site)).filter(n=>n.endsWith('.html'))){
 const f=path.join(site,nome),de=await readFile(f,'utf8'),versao=/(="\.\/([^"?]+)\?v=)[0-9a-f]+"/g,novo={};
 for(const [,,rota] of de.matchAll(versao))novo[rota]??=createHash('sha1').update(await readFile(path.join(site,decodeURI(rota)))).digest('hex').slice(0,12);
 await writeFile(f,de.replace(versao,(_,p,rota)=>p+novo[rota]+'"'));
}
console.log('Teste pronto em '+path.relative(raiz,site));
