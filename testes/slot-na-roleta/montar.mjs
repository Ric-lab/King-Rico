// TESTE · monta a V-109 (commit fixo) com o formato "slot dentro da roleta".
// Trabalha numa cópia em work/slot-na-roleta/: não escreve na prévia, na oficial nem em dist/.
//   node testes/slot-na-roleta/montar.mjs   ->   work/slot-na-roleta/site/
import {execFileSync} from 'node:child_process';
import {readFile,writeFile,rm,mkdir,cp,access,readdir} from 'node:fs/promises';
import path from 'node:path';
const V109='2737aeb35f9a849559b554d5d653afa17b05d20d';
const aqui=import.meta.dirname,raiz=path.resolve(aqui,'../..'),obra=path.join(raiz,'work/slot-na-roleta'),jogo=path.join(obra,'jogo'),site=path.join(obra,'site');
const git=(...a)=>execFileSync('git',a,{cwd:raiz,encoding:'utf8',maxBuffer:1<<28});
const existe=f=>access(f).then(()=>true,()=>false);
try{git('cat-file','-e',V109);}catch{git('fetch','origin','preview');}
await mkdir(jogo,{recursive:true});
for(const nome of await readdir(jogo))if(nome!=='node_modules')await rm(path.join(jogo,nome),{recursive:true,force:true});
execFileSync('tar',['-x','-C',jogo],{input:execFileSync('git',['archive',V109],{cwd:raiz,maxBuffer:1<<30})});
if(!await existe(path.join(jogo,'node_modules')))execFileSync('npm',['ci','--ignore-scripts','--no-audit','--no-fund'],{cwd:jogo,stdio:'inherit'});
// Cada troca tem de achar o texto exato da V-109: se não achar, para aqui em vez de montar algo errado.
async function troca(arquivo,...pares){
 const f=path.join(jogo,arquivo);let t=await readFile(f,'utf8');
 for(const [de,para] of pares){if(t.split(de).length<2)throw Error(`${arquivo}: não achei "${de}"`);t=t.replaceAll(de,para);}
 await writeFile(f,t);
}
const P='prototypes/circus-preview/';
for(const f of ['roda.mjs','vizinhas.mjs','aula.mjs'])await cp(path.join(aqui,f),path.join(jogo,P,f));
await cp(path.join(aqui,'arte/cena.webp'),path.join(jogo,'assets/scenes/teste-roda.webp'));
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
// Ordem dos vãos da imagem do dono. É só desenho: quem escolhe o multiplicador continua sendo a rodada.
await troca(P+'royal-wheel.mjs',['POCKETS=[10,1,2,1,5,1,2,1,5,1,2,1]','POCKETS=[1,2,5,10,1,2,5,10,1,2,5,10]'],['angle=landing(0,1,0)','angle=landing(0,0,0)'],['brake=null,index=1','brake=null,index=0']);
// Sem o King em cena, a joia da troca acende no rubi do ponteiro e o facho desce dali.
await troca(P+'royal-swap.mjs',["const r=(stage.querySelector('.park-mascot [data-k=body]')||stage.querySelector('.park-mascot')).getBoundingClientRect();return [r.x+r.width*HEAD[0],r.y+r.height*HEAD[1]];","const r=stage.querySelector('.park-wheel-pointer').getBoundingClientRect();return [r.x+r.width/2,r.y+r.height*.4];"],
 // Troca automática (dono): as duas peças se mostram e a joia age sozinha. Tocar nelas só adianta.
 ['let live=null,busy=false;','let live=null,busy=false,forced=false,timer=0;'],['fc.state.feature||fc.state.auto||','fc.state.feature||fc.state.auto&&!forced||'],
 ['function offer(o){\n  hide();','function offer(o,force=false){\n  hide();forced=force;'],
 ["record(fc,'swap:offer',{cells:[o.a,o.b]});","record(fc,'swap:offer',{cells:[o.a,o.b]});\n  const go=()=>{if(live!==me||busy)return;if(blocked())timer=setTimeout(go,300);else use();};const aula=fc._cloudSpin?.outcome?.aula;if(aula)window.KingRicoAula?.mostra(aula);clearTimeout(timer);timer=setTimeout(go,950+(aula?window.KingRicoAula.ler:0));"],
 ["record(fc,'swap:land');","record(fc,'swap:land');window.KingRicoAula?.some(700);"],
 ['setTimeout(()=>layer.remove(),320);live=null;busy=false;','setTimeout(()=>layer.remove(),320);live=null;busy=forced=false;'],
 ['Usar uma joia: o King troca duas peças vizinhas','A joia vai trocar estas duas peças. Toque para adiantar'],
 // O facho desce do ponteiro, no meio, em vez de vir da mão do King, à esquerda.
 ["{rotate:'188deg',opacity:0},{rotate:'176deg',opacity:1,offset:.12},{rotate:'126deg',opacity:1,offset:.78},{rotate:'112deg',opacity:0}","{rotate:'222deg',opacity:0},{rotate:'210deg',opacity:1,offset:.12},{rotate:'150deg',opacity:1,offset:.78},{rotate:'138deg',opacity:0}"]);
// Escudo e joia voam maiores e pousam no tamanho da vaga; o escudo da defesa sai da vaga nesse mesmo tamanho.
await troca('ui/park/motion.js',['scale(${(1.15-.55*e).toFixed(2)})','scale(${(1.4-.99*e).toFixed(2)})'],['translate(${tx-H}px,${ty-H}px) scale(.6)','translate(${tx-H}px,${ty-H}px) scale(.41)']);
// Respingos do prêmio nas casas da slot aberta.
await troca('ui/park/circus-aaa-fx.js',['return { x: 78 + col * 148, y: 260 + row * 134 };','return { x: 120 + col * 106.5, y: 346 + row * 88 };']);
// Peças das pontas da fita: quem escolhe é vizinhas.mjs. O recorte do giro parcial acompanha o círculo, mais alto e mais largo que a janela antiga.
await troca('ui/park/reel-tape.js',
 ['symbol=neighbor(from[column],-1)','symbol=root.KingRicoVizinhas?.sai(column,0)??neighbor(from[column],-1)'],
 ['symbol=neighbor(from[column+6],1)','symbol=root.KingRicoVizinhas?.sai(column,1)??neighbor(from[column+6],1)'],
 ['symbol=neighbor(target[column],-1)','symbol=root.KingRicoVizinhas?.chega(column,0,target)??neighbor(target[column],-1)'],
 ['symbol=neighbor(target[column+6],1)','symbol=root.KingRicoVizinhas?.chega(column,1,target)??neighbor(target[column+6],1)'],
 // A fita já nasce no lugar: sem isto, o primeiro quadro do giro a mostrava meia casa acima.
 ["view.append(film);host.append(view,detail,tiger);","tiger.style.transform=detail.style.transform=film.style.transform='translate3d(0,64px,0)';view.append(film);host.append(view,detail,tiger);"],
 ["tile.append(art);","const fim=-Math.round(stop/PITCH);if(item.index===-1||item.index===fim-1)root.KingRicoVizinhas?.poe(tile,art,column,0);if(item.index===3||item.index===fim+3)root.KingRicoVizinhas?.poe(tile,art,column,1);\n     tile.append(art);"],
 ["'M0 '+(top===0?0:top+4)+'H126V'+(bottom===HEIGHT?HEIGHT:bottom-4)+'H0Z'","'M-30 '+(top===0?-30:top+4)+'H156V'+(bottom===HEIGHT?HEIGHT+30:bottom-4)+'H-30Z'"]);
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
await troca('ui/park/defense.js',["document.body.append(scene);","document.body.append(scene);const espera=o.aula?window.KingRicoAula?.ler||0:0;if(espera)window.KingRicoAula.mostra(o.aula);"],['delay:500,','delay:500+espera,'],['later(impact,reduced?800:1600);later(finish,reduced?1250:2150);','later(impact,(reduced?800:1600)+espera);later(finish,(reduced?1250:2150)+espera);'],["scene.remove();","scene.remove();window.KingRicoAula?.some(700);"],
 ['scale(${.6+.55*Math.sin(t*Math.PI/2)})','scale(${.36+.94*Math.sin(t*Math.PI/2)})']);
// Tela cheia no primeiro toque, onde quer que ele caia (o presente do dia vem antes da slot), e não só em Android.
await troca('ui/app-shell.js',["/Android/i.test(navigator.userAgent) && ",''],["closest?.('.park-circus-stage,.park-wheel-scene')","closest?.('body')"],['a,[role="dialog"],.kr-hud-row,.kr-menu-button','a,.kr-menu-button,.tr-tela-cheia']);
// Começa com 5 escudos e 5 joias, para aprender a jogar (dono). Uma vez por jogador: depois é gastar e ganhar.
await troca(P+'model.mjs',["records.get(ref).balanceUnits=saved.initialBalanceUnits??500000;}","records.get(ref).balanceUnits=saved.initialBalanceUnits??500000;}\n  if(!park.comecoCheio){park.comecoCheio=true;prepare(park,records.get(ref),{shields:5,shots:5},1000);}"],
 // Dois giros de aprendizado (dono): aula.mjs.
 ["import {directRound,","import {proximaAula} from './aula.mjs';\nimport {directRound,"],
 ["const base=parkRules.spinCost(park,data.bet),","const licao=proximaAula(park,p,data);if(licao)data={...data,force:licao};\n   const base=parkRules.spinCost(park,data.bet),"],
 ["p.settings.slotBetIdx=engine.BETS.indexOf(data.bet);","if(licao)outcome.aula=park.aula;\n   p.settings.slotBetIdx=engine.BETS.indexOf(data.bet);"]);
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
for(const e of await readdir(site,{recursive:true,withFileTypes:true})){
 // Fora do pacote: fontes que já entraram em cloud/client.js, mestres em PNG com versão WebP e textos.
 const inteiro=path.join(e.parentPath,e.name),nome=path.relative(site,inteiro);
 if(e.isFile()&&(/\.(md|LICENSE)$/.test(nome)||/^ui\/park\/(?!villain-dice-three).*\.js$/.test(nome)&&!pagina.includes(nome)||nome.endsWith('.png')&&await existe(inteiro.replace(/png$/,'webp')))){await rm(inteiro);continue;}
 if(!e.isFile()||!/\.(html|js|css)$/.test(e.name))continue;
 const f=path.join(e.parentPath,e.name),nivel=path.relative(site,e.parentPath).split(path.sep).filter(Boolean).length,volta=e.name.endsWith('.css')&&nivel?'../'.repeat(nivel):'./';
 const de=await readFile(f,'utf8');
 let para=de.replace(/(["'`(])\/(assets|ui|runtime|cloud|games)\//g,(_,q,d)=>q+volta+d+'/');
 // import() resolve a partir do arquivo que chama, não da página.
 if(e.name==='client.js')para=para.replaceAll('"./ui/park/villain-dice-three.js','"'+'../'.repeat(nivel)+'ui/park/villain-dice-three.js');
 if(e.name==='index.html')para=para.replace(/<title>[^<]*<\/title>/,'').replace(/<head>/,'<head>\n<title>TESTE · King Rico: slot na roleta</title>\n<meta name="robots" content="noindex">\n<meta name="claude:search" content="Teste do King Rico: caça-níquel de 3 por 3 montado dentro de uma roleta dourada de multiplicadores, com fundo egípcio ao pôr do sol. Joga-se com moedas fictícias, tocando no botão roxo; escudos ficam à esquerda e joias de troca à direita.">');
 if(para!==de)await writeFile(f,para);
}
console.log('Teste pronto em '+path.relative(raiz,site));
