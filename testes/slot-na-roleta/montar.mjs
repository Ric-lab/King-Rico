// TESTE · monta a prévia de 24/12/2026 (commit fixo) com o formato "slot dentro da roleta".
// Trabalha numa cópia em work/slot-na-roleta/: não escreve na prévia, na oficial nem em dist/.
//   node testes/slot-na-roleta/montar.mjs   ->   work/slot-na-roleta/site/
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile,writeFile,rm,mkdir,cp,access,readdir,rename} from 'node:fs/promises';
import path from 'node:path';
const BASE='bd7bcdd3a1ca8ad85805ef3962d8191b21cd01d1';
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
for(const f of ['roda.mjs','helice.mjs','vizinhas.mjs','aula.mjs','vida.mjs'])await cp(path.join(aqui,f),path.join(jogo,P,f));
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
for(const f of ['cabinet.css','spin-v7.css','motion.js','index.js','defense.js'])await troca('ui/park/'+f,ESCUDO);
await writeFile(path.join(jogo,P,'royal.css'),await readFile(path.join(jogo,P,'royal.css'),'utf8')+'\n'+await readFile(path.join(aqui,'roda.css'),'utf8'));
await troca(P+'royal-ui.mjs',["import styles from './royal.css';","import styles from './royal.css';\nimport {installRoda} from './roda.mjs';"],['stage.append(factor,sure);','stage.append(factor,sure);installRoda(stage,fc);'],
 // Tremor da explosão: a roda treme junto com a slot.
 ["{duration:460,easing:'ease-out',composite:'add'});","{duration:460,easing:'ease-out',composite:'add'});\n  stage.querySelector('.kr-wheel').animate(hits,{duration:460,easing:'ease-out',composite:'add'});"],
 // Troca sozinha também no giro automático: ela acontece antes do próximo giro.
 ['if(waiting&&!fc.cloudBusy()','if(waiting&&!fc.state.auto&&!fc.cloudBusy()'],
 ['begin:zero});',"begin:zero});\n const segue=fc.doSpin;fc.doSpin=(...a)=>{const x=waiting;if(fc.state.auto&&x&&x===fc._cloudSpin?.outcome&&!swap.busy){waiting=null;swap.offer(x.offer,true);if(swap.live)return;}return segue(...a);};"],
 ['toque nos rolos: o King troca duas peças vizinhas e faz','a joia troca sozinha duas peças vizinhas e faz'],
 // Endereço completo: a mesma variável é lida por folhas de estilo de pastas diferentes.
 [`'url("'+gem+'")'`,`'url("'+new URL(gem,document.baseURI)+'")'`]);
// Giro de fidget spinner (helice.mjs): muda só o que o olho vê enquanto a roda corre. O vão da parada continua sendo o do valor confirmado.
await troca(P+'royal-wheel.mjs',['export const POCKETS=',"import {aparente,borrao,freada,freando,vulto} from './helice.mjs';\nexport const POCKETS="],
 ['let angle=landing(0,1,0),at=0,','const nevoa=vulto(rotor);let solta=0,angle=landing(0,1,0),at=0,'],
 ['angle%=360;brake=null;raf=0;paint();','angle%=360;brake=null;raf=0;nevoa(0);paint();'],
 ['const u=Math.min(1,(now-brake.t)/brake.ms);\n   angle=brake.from+(brake.to-brake.from)*u*(2-u);paint();\n   if(u>=1)return rest();','const q=freando(brake,now);angle=q.angulo;nevoa(q.borrao);paint();\n   if(q.parou)return rest();'],
 ['speed=Math.min(SPEED,speed+dt*SPEED/220);angle+=speed*dt;paint();','speed=Math.min(SPEED,speed+dt*SPEED/220);angle+=aparente(solta+dt/2)*dt;solta+=dt;nevoa(borrao(solta));paint();'],
 ['const n=nearest(angle,x);index=n.index;\n  brake={t:fc.now(),from:angle,to:n.to,ms:2*(n.to-angle)/Math.max(.2,speed)};','brake=freada(angle,solta,fc.now(),meio=>nearest(meio,x));index=brake.index;'],
 ['brake=null;speed=raf?speed:0;','brake=null;speed=raf?speed:0;solta=0;']);
await troca(P+'royal-swap.mjs',// Troca automática (dono): as duas peças se mostram e a joia age sozinha. Tocar nelas só adianta.
 ['let live=null,busy=false;','let live=null,busy=false,forced=false,timer=0;'],['fc.state.feature||fc.state.auto||','fc.state.feature||fc.state.auto&&!forced||'],
 ['function offer(o){\n  hide();','function offer(o,force=false){\n  hide();forced=force;'],
 ["record(fc,'swap:offer',{cells:[o.a,o.b]});","record(fc,'swap:offer',{cells:[o.a,o.b]});\n  const go=()=>{if(live!==me||busy)return;if(blocked())timer=setTimeout(go,300);else use();};const aula=fc._cloudSpin?.outcome?.aula;if(aula)window.KingRicoAula?.mostra(aula);clearTimeout(timer);timer=setTimeout(go,950+(aula?window.KingRicoAula.ler:0));"],
 ["record(fc,'swap:land');","record(fc,'swap:land');window.KingRicoAula?.some();"],
 ['setTimeout(()=>layer.remove(),320);live=null;busy=false;','setTimeout(()=>layer.remove(),320);live=null;busy=forced=false;'],
 ['Usar uma joia: o King troca duas peças vizinhas','A joia vai trocar estas duas peças. Toque para adiantar']);
// Escudo e joia voam maiores e pousam no tamanho da vaga; o escudo da defesa sai da vaga nesse mesmo tamanho.
await troca('ui/park/motion.js',['scale(${(1.15-.55*e).toFixed(2)})','scale(${(1.4-.99*e).toFixed(2)})'],['translate(${tx-H}px,${ty-H}px) scale(.6)','translate(${tx-H}px,${ty-H}px) scale(.41)']);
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
await troca(P+'royal-trio.mjs',
 ["const core=piece('kr-core',meet,layer)","const pontas=(window.KingRicoVizinhas?.alvos()||[]).map(v=>{const light=halo(v.peca,null,true),own=numbers(getComputedStyle(v.peca).scale);light.style.cssText+=`;left:${v.x-PAD}px;top:${v.y-PAD}px;scale:${own[0]*v.k} ${own[1]*v.k};visibility:hidden`;layer.append(light);return {light,at:[v.x+v.w/2,v.y+v.h/2]};});\n   const core=piece('kr-core',meet,layer)"],
 ["cells.forEach(cell=>cell.classList.add('kr-out'));","cells.forEach(cell=>cell.classList.add('kr-out'));window.KingRicoVizinhas?.estoura();"],
 ["for(const {i,light} of others){\n    const at=middle(i),","for(const {i,light,at=middle(i)} of [...others,...pontas]){\n    const "]);
// Brilho e cometas da moldura: agora correm um círculo.
await troca('Fortune Circus.dc.html',['const r = 6, X = PAD + 1','const r = frame.width / 2 - 1, X = PAD + 1'],
 ['K(CX + 30, B, .04, 1), K(R, B, o1, 1), K(R, T, o2, 1), K(CX + 8, T, .97, 1)','...volta(.04, .97)'],
 ['K(R - 6, B + 6, f(lead), 1),\n        K(R, B, f(lead) + (1 - f(lead)) * o1 * .15, 1), K(R, T, f(lead) + (1 - f(lead)) * o2, 1), K(CX + 8, T, .97, 1)','...volta(f(lead), .97)'],
 ["opacity: op });\n      if (late)","opacity: op }), volta = (a, b) => Array.from({ length: 13 }, (_, n) => { const g = Math.PI * (.04 + .94 * n / 12); return K(CX + s1 * Math.sin(g), (T + B) / 2 + s1 * Math.cos(g), a + (b - a) * n / 12, 1); });\n      if (late)"]);
// Na aula do escudo, a frase aparece com o Tony na tela e o escudo só sai depois de dar tempo de ler.
await troca('ui/park/defense.js',["document.body.append(scene);","document.body.append(scene);const espera=o.aula?window.KingRicoAula?.ler||0:0;if(espera)window.KingRicoAula.mostra(o.aula);"],['delay:500,','delay:500+espera,'],['later(impact,reduced?800:1600);later(finish,reduced?1250:2150);','later(impact,(reduced?800:1600)+espera);later(finish,(reduced?1250:2150)+espera);'],["scene.remove();","scene.remove();window.KingRicoAula?.some();"],
 ['scale(${.6+.55*Math.sin(t*Math.PI/2)})','scale(${.36+.94*Math.sin(t*Math.PI/2)})']);
// Tela cheia no primeiro toque, onde quer que ele caia (o presente do dia vem antes da slot), e não só em Android.
await troca('ui/app-shell.js',["/Android/i.test(navigator.userAgent) && ",''],["closest?.('.park-circus-stage,.park-wheel-scene')","closest?.('body')"],['a,[role="dialog"],.kr-hud-row,.kr-menu-button','a,.kr-menu-button,.tr-tela-cheia']);
// Começa com 5 escudos e 5 joias, para aprender a jogar (dono). Uma vez por jogador: depois é gastar e ganhar.
await troca(P+'model.mjs',["records.get(ref).balanceUnits=saved.initialBalanceUnits??500000;}","records.get(ref).balanceUnits=saved.initialBalanceUnits??500000;}\n  if(!park.comecoCheio){park.comecoCheio=true;prepare(park,records.get(ref),{shields:5,shots:5},1000);}"],
 // Dois giros de aprendizado (dono): aula.mjs.
 ["import {createGameStore","import {proximaAula} from './aula.mjs';\nimport {createGameStore"],
 ["({result}=playSpin(p,park,data,rng,prepare));","const licao=proximaAula(park,p,data);({result}=playSpin(p,park,licao?{...data,force:licao}:data,rng,prepare));if(licao)result.outcome.aula=park.aula;"]);
// Fundos recompostos para a roda (arte/fundos.py): as nove cenas da prévia, com luzes e recortes próprios, e quatro lugares novos (arte/fundos_novos.py). O que se mexe acompanha o lado em que está.
const LUGARES=['circus','egypt','paris','new-york','fuji','great-wall','taj-mahal','london','moscow'],cenas='assets/scenes/';
// storm, clock e gherkin-rain são só matéria da pintura do temporal (arte/chuva.py): não vão para o site.
for(const f of await readdir(path.join(aqui,'arte/cenas')))if(!/^roda-(storm|clock|gherkin-rain)\.webp$/.test(f))await cp(path.join(aqui,'arte/cenas',f),path.join(jogo,f.endsWith('.mjs')?P+(f==='luzes.mjs'?'place-lights.mjs':f):cenas+f));
const lugares=await readFile(path.join(jogo,P,'places.mjs'),'utf8'),antigas=LUGARES.map(id=>lugares.match(new RegExp(`/assets/scenes/royal-${id}-v\\d+\\.webp`))[0]);
await troca(P+'places.mjs',...LUGARES.map((id,i)=>[antigas[i],`/assets/scenes/roda-${id}.webp`]),
 // Depois de Moscou a viagem segue por quatro lugares que a prévia não tem.
 ["art:'/assets/scenes/roda-moscow.webp'}];",`art:'/assets/scenes/roda-moscow.webp'},
 {id:'rio',name:'Rio de Janeiro',art:'/assets/scenes/roda-rio.webp'},
 {id:'mediterranean',name:'Mediterrâneo',art:'/assets/scenes/roda-mediterranean.webp'},
 {id:'dubai',name:'Dubai',art:'/assets/scenes/roda-dubai.webp'},
 {id:'sydney',name:'Sydney',art:'/assets/scenes/roda-sydney.webp'}];`]);
await troca(P+'royal.css',[antigas[0],'/assets/scenes/roda-circus.webp']);
const vida=id=>id==='moscow'?'':`const esq=lado(tela,'${id}','e'),frame=lado(tela,'${id}','d');`;
await troca(P+'place-life.mjs',["const W=863,H=1823;","import {GRUPOS} from './grupos.mjs';\nimport {trem,caravana,barcos,skytree,gatos,tsurus,peixes,muralha,cometa,rioDoTaj,nuvens,temporal,tempo,frenteDaCidade,rodaAcesa,pernasDaRoda,predio,janelasAcesas,francesa,luzinhas,neve,cupulas,relogio,estrelas} from './vida.mjs';\nconst W=863,H=1823;\nfunction lado(tela,id,k){const [s,ax,ay,dx,dy]=GRUPOS[id][k];return piece(tela,{x:0,y:0,w:0,h:0,css:`transform-origin:0 0;transform:translate(${dx-s*ax}px,${dy-s*ay}px) scale(${s});`});}\nfunction coberta(tela,id,art){const [x,y,a,b]=GRUPOS[id].cobre;piece(tela,{x,y,w:a-x,h:b-y,art});}"],
 ...[['circus','circus'],['egypt','egypt'],['paris','paris'],['fuji','fuji'],['greatWall','great-wall'],['tajMahal','taj-mahal'],['london','london'],['moscow','moscow']].map(([f,id])=>[`function ${f}(frame){`,`function ${f}(tela){\n ${vida(id)}`]),
 // Carrossel maior: cavalos redesenhados no tamanho novo, em duas filas de 24 para a folha caber na placa de vídeo de celular antigo.
 ['/assets/scenes/life-horse.webp','/assets/scenes/roda-horse.webp'],['/assets/scenes/life-carousel.webp','/assets/scenes/roda-carousel.webp'],
 ['acted(horse,48,Array.from({length:48},(_,q)=>[(48-q)%48,time/48]),{delay:delay-time/96});',"horse.style.backgroundSize='2400% 200%';\n  forever(horse,Array.from({length:49},(_,q)=>{const k=(48-q)%48;return {backgroundPosition:`${(k%24/23*100).toFixed(4)}% ${k>23?100:0}%`,offset:q/48,easing:'steps(1,end)'};}),time,{delay:delay-time/96});"],
 ['const balloon=piece(frame,','const balloon=piece(esq,'],
 // Circo: o trem da montanha-russa passa atrás da coluna e da tenda.
 [' // Carrossel: seis cavalos dão a volta'," trem({piece,forever},tela,'/assets/scenes/roda-train.webp',GRUPOS.circus);\n coberta(tela,'circus','/assets/scenes/roda-cover-circus.webp');\n // Carrossel: seis cavalos dão a volta"],
 ["'/assets/scenes/life-bulbs.webp','/assets/scenes/life-balloon.webp']","'/assets/scenes/life-bulbs.webp','/assets/scenes/life-balloon.webp','/assets/scenes/roda-train.webp','/assets/scenes/roda-cover-circus.webp']"],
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
for(const f of await readdir(path.join(jogo,cenas)))if(/^(royal-.*-v\d+|life-(lights|cover)-.*|life-(horse|carousel|mill|caravan|eye|snow|bell))\.webp$/.test(f)&&(antigas.includes('/'+cenas+f)||f.startsWith('life-')))await rm(path.join(jogo,cenas,f));
// Rio, Mediterrâneo, Dubai e Sydney: lugares que só o teste tem, com as próprias medidas.
const CUPULAS=['ouro','vermelha','azul','verde','laranja','turquesa','rosa'];
const feita=await readFile(path.join(jogo,P+'place-life.mjs'),'utf8'),sinos=feita.slice(feita.indexOf(' // Três sinos balançam'),feita.indexOf(' return stop;\n}\n\n// Fogos de verdade'));
await troca(P+'place-life.mjs',["import {GRUPOS} from './grupos.mjs';","import {GRUPOS} from './grupos.mjs';\nimport {NOVOS} from './novos.mjs';\nimport {novos} from './vida.mjs';\nObject.assign(GRUPOS,NOVOS);"],
 ["'/assets/scenes/roda-cover-moscow.webp']}};","'/assets/scenes/roda-cover-moscow.webp']},\n ...novos({piece,forever,coberta},NOVOS)};"],
 // Moscou: a catedral está no meio (dono, 25/12). Sai o campanário com os três sinos, e a neve da prévia, que pesava 18 MB, dá lugar à do teste.
 // As janelas entram por último: antes da neve, o navegador cria uma camada do tamanho da tela (12 MB) só para elas.
 [sinos,` for(const pinheiro of GRUPOS.moscow.natal)luzinhas({piece,forever},tela,pinheiro);          // um de cada vez: folha que vai de um ao outro pesa dez vezes mais\n const giro=cupulas({piece},tela,GRUPOS.moscow.cupulas,{${CUPULAS.map(n=>`${n}:'/assets/scenes/roda-cupula-${n}.webp'`)}});\n relogio({piece,forever},tela,[761,333.1]);\n estrelas({piece,forever},tela);\n const para=neve({piece},tela),janelas=windows(tela,'/assets/scenes/roda-lights-moscow.webp',LIGHTS.moscow,2600,.6),stop=()=>{janelas();giro();para();};\n`],
 ["art:['/assets/scenes/life-snow.webp','/assets/scenes/roda-lights-moscow.webp','/assets/scenes/life-bell.webp','/assets/scenes/roda-cover-moscow.webp']",`art:['/assets/scenes/roda-lights-moscow.webp',${CUPULAS.map(n=>`'/assets/scenes/roda-cupula-${n}.webp'`)}]`]);
// Saldo de teste próprio, para nunca se misturar com o da prévia.
// No 🎯, "Aulas do começo" enche os contadores e repete os dois giros.
await troca(P+'test-picker.mjs',["const GROUPS=[","const GROUPS=[\n ['Aprendizado',1,[['aula','Aulas do começo',whole(gem)]]],"]);
await troca(P+'browser-wallet.mjs',["const model=createPreview(saved||{});","if(spin&&mode==='aula'&&saved?.park){saved.park.aula=0;delete saved.park.comecoCheio;}\n const model=createPreview(saved||{});"],["if(spin&&(mode==='full-clover'","if(spin&&(mode==='aula'||mode==='full-clover'"],["'kingRico.cascata.v1'","'kingRico.teste.slotNaRoleta.v1'"]);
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
