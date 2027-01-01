// TESTE · monta a prévia de 26/12/2026 (commit fixo: a oficial de 25/12 mais a aba Escolhas) com o formato "slot dentro da roleta".
// Trabalha numa cópia em work/slot-na-roleta/: não escreve na prévia, na oficial nem em dist/.
//   node testes/slot-na-roleta/montar.mjs   ->   work/slot-na-roleta/site/
import {execFileSync} from 'node:child_process';
import {createHash} from 'node:crypto';
import {readFile,writeFile,rm,mkdir,cp,access,readdir,rename} from 'node:fs/promises';
import {REGRAS,EMPILHA} from './medalhoes.mjs';
import {ONDA_DO_SPIN,TROCAS} from './efeitos.mjs';
import path from 'node:path';
import {faltam} from './inteiro.mjs';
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
for(const f of ['roda.mjs','vaivem.mjs','vizinhas.mjs','vida.mjs','agua.mjs','zoom.mjs','sessao.mjs','festa.mjs','king-animado.mjs','rico-robot.mjs','rico-luz.mjs'])await cp(path.join(aqui,f),path.join(jogo,P,f));
// Uma música por lugar, no lugar da música única da base.
await cp(path.join(aqui,'musica.mjs'),path.join(jogo,'ui/park/circus-music.js'));
await cp(path.join(aqui,'musica/faixas'),path.join(jogo,'assets/music'),{recursive:true});
// As dez peças da slot com a mesma direção de arte (arte/simbolos.py e arte/padrao.py): quatro moram na folha da prévia, seis em arquivo próprio.
// Os vilões só trocam na fita e na tabela de prêmios: nas cenas em que eles atacam, a cabeça continua a do corpo.
await cp(path.join(aqui,'arte/symbols-v7.webp'),path.join(jogo,'assets/symbols-v7.webp'));
await cp(path.join(aqui,'arte/pecas'),path.join(jogo,'assets/symbols'),{recursive:true});
for(const n of ['ouro','rubi','numero'])await cp(path.join(aqui,`arte/luz/roda-luz-${n}.webp`),path.join(jogo,`assets/scenes/roda-luz-${n}.webp`));
const BAU=['assets/symbols/treasure-chest-red-v4.webp','assets/symbols/roda-bau.webp'],ESCUDO=['assets/symbols/shield-defense-blue-cross-v1.webp','assets/symbols/roda-escudo.webp'],JOIA=['assets/symbols/gem-swap-emerald-v1.webp','assets/symbols/roda-joia.webp'];
const VILOES=[['assets/tony/head.webp','assets/symbols/roda-tony.webp'],['assets/tucker/head.webp','assets/symbols/roda-tucker.webp'],['assets/ray/head-v1.webp','assets/symbols/roda-ray.webp']];
await troca('ui/park/reel-symbols.css',BAU,ESCUDO,...VILOES);await troca('ui/park/park.css',...VILOES);await troca('Fortune Circus.dc.html',BAU,ESCUDO,...VILOES);
await troca(P+'royal-art.mjs',ESCUDO,JOIA);await troca(P+'test-picker.mjs',BAU,ESCUDO,JOIA,...VILOES);await troca('ui/park/clover-free-spin.js',ESCUDO,JOIA);
await troca('ui/art-manifest.json',ESCUDO);
for(const f of ['cabinet.css','spin-v7.css','motion.js','index.js'])await troca('ui/park/'+f,ESCUDO);
// Botões de baixo e visor (dono, 29/12). Os desenhos são os que entraram direto no site, da V-108 à V-115, com o acabamento das joias da roleta: moram em arte/botoes, e roleta.css os encaixa.
const BOTOES=(await readdir(path.join(aqui,'arte/botoes'))).filter(f=>/^roda-.*\.svg$/.test(f));
for(const f of BOTOES)await cp(path.join(aqui,'arte/botoes',f),path.join(jogo,'assets/machine',f));
await troca('ui/art-manifest.json',...['spin-base-aaa-v1','spin-base-sure','spin-base-sure-on','spin-side-violet-v1','spin-cap-violet-v1',...['left','right'].flatMap(l=>['base','side'].map(p=>`bet-key-${l}-${p}-v7`)),'bet-key-left-cap-v7'].map(n=>[`    "assets/machine/${n}.svg",\n`,'']),
 ['"assets/machine/bet-key-right-cap-v7.svg"',BOTOES.map(f=>`"assets/machine/${f}"`).join(',\n    ')]);
await troca(P+'royal.css',['spin-base-sure.svg','roda-bt-trilho.svg'],['spin-base-sure-on.svg','roda-bt-trilho-on.svg'],["path('M53.5 157.9 Q138.5 170.28 223.5 157.9')","path('M53.5 159.55 Q138.5 169.85 223.5 159.55')"],
 ['.park-bet-step{top:calc(var(--kr-spin-top) + 44px)','.park-bet-step{top:calc(var(--kr-spin-top) + 38px)'],
 ['.park-bet-minus{left:28px!important;clip-path:polygon(-30px -20px,134px -20px,106px 140px,-30px 140px)}','.park-bet-minus{left:4px!important}'],
 ['.park-bet-plus{left:303px!important;clip-path:polygon(-12px -20px,152px -20px,152px 140px,16px 140px)}','.park-bet-plus{left:317px!important}']);
await writeFile(path.join(jogo,P,'royal.css'),(await Promise.all([path.join(jogo,P,'royal.css'),...['roda.css','festa.css'].map(f=>path.join(aqui,f))].map(f=>readFile(f,'utf8')))).join('\n'));
await troca(P+'royal-ui.mjs',["import styles from './royal.css';","import styles from './royal.css';\nimport {installRoda} from './roda.mjs';"],['stage.append(factor,sure);','stage.append(factor,sure);installRoda(stage,fc);'],
 // Tremor da explosão: a roda treme junto com a slot.
 ["{duration:460,easing:'ease-out',composite:'add'});","{duration:460,easing:'ease-out',composite:'add'});\n  stage.querySelector('.kr-wheel').animate(hits,{duration:460,easing:'ease-out',composite:'add'});"],
 // Endereço completo: a mesma variável é lida por folhas de estilo de pastas diferentes.
 [`'url("'+gem+'")'`,`'url("'+new URL(gem,document.baseURI)+'")'`],
 // Botãozinho do SURE WIN: bolinha lapidada em ouro, com a mesma luz das joias (V-108 e V-113).
 ['<linearGradient id="krThumb" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".42" stop-color="#fff5af"/><stop offset="1" stop-color="#ffb420"/></linearGradient>',`
   <linearGradient id="krThumb" x1=".23" y1="0" x2=".6" y2="1">
    <stop stop-color="#fffed0"/><stop offset=".38" stop-color="#ffdf39"/><stop offset="1" stop-color="#ff9800"/>
   </linearGradient>
   <linearGradient id="krThumbAro" x2=".32" y2="1">
    <stop stop-color="#ffed73"/><stop offset=".16" stop-color="#fffcc9"/><stop offset=".56" stop-color="#ffb300"/><stop offset="1" stop-color="#b04e03"/>
   </linearGradient>`],
 ['<ellipse cy="2.6" rx="13.6" ry="13" fill="#12022a" opacity=".5"/>','<ellipse cy="2" rx="14" ry="13.6" fill="#1b052d" opacity=".55"/>'],
 ['<circle r="13.6" fill="url(#krThumb)" stroke="#8b4506" stroke-width="1.6"/>',`<circle r="13.8" fill="url(#krThumbAro)" stroke="#8d3305" stroke-width="1.2"/>
   <path d="M0 -11.7L10.6 -5.9V5.9L0 11.7L-10.6 5.9V-5.9Z" fill="url(#krThumb)"/>
   <path d="M-13 0Q-11 -12 0 -13L-10.6 -5.9Z" fill="#ffffda"/>
   <path d="M0 11.7L10.6 5.9L13 0Q12 11 0 13Z" fill="#df6900"/>`],
 ['stroke="#802172" stroke-width="3.2"','stroke="#5d1257" stroke-width="3.35"']);
// Vai e vem da roda no giro (vaivem.mjs): muda só o caminho. O vão da parada continua sendo o do valor confirmado.
await troca(P+'royal-wheel.mjs',['export const POCKETS=',"import {FOLGA,solta,percurso,freada,freando,larga} from './vaivem.mjs';\nexport const POCKETS="],
 ['let angle=landing(0,1,0),at=0,','let sai=0,parte=0,angle=landing(0,1,0),at=0,'],
 ['const u=Math.min(1,(now-brake.t)/brake.ms);\n   angle=brake.from+(brake.to-brake.from)*u*(2-u);paint();\n   if(u>=1)return rest();','const q=freando(brake,now);angle=q.angulo;paint();\n   if(q.parou)return rest();'],
 ['speed=Math.min(SPEED,speed+dt*SPEED/220);angle+=speed*dt;paint();','speed=Math.min(SPEED,speed+dt*SPEED/220);angle=parte+percurso(now-sai);paint();'],
 ['const n=nearest(angle,x);index=n.index;\n  brake={t:fc.now(),from:angle,to:n.to,ms:2*(n.to-angle)/Math.max(.2,speed)};','const t=fc.now();brake=freada(brake?freando(brake,t):{angulo:parte+percurso(t-sai),v:solta(t-sai)},t,meio=>nearest(meio,x,FOLGA));index=brake.index;'],
 ['brake=null;speed=raf?speed:0;','brake=null;speed=raf?speed:0;sai=fc.now();parte=angle;larga(document.documentElement.dataset.king==="rico",performance.now());']);
// Letreiros SUPER, MEGA e MAX e o número que salta da roda medem-se pela casa. Na oficial a janela tem 3 casas de largura; aqui o círculo tem 4,3.
// Vezes 1,3 eles voltam a tomar a janela inteira, com os raios terminando no aro.
await troca(P+'royal-sign.mjs',['font-size:${m.width}px','font-size:${m.width*1.3}px']);
await troca(P+'royal-wheel.mjs',['big=m.width/95','big=m.width*1.3/95']);
// Cores da roda (V-78, publicada direto no site em 27/12 com a paleta que o dono aprovou): magenta no ×1 e azul no ×2; o ×5 virou ametista e o ×10, verde-água, na V-93 e na V-94. As casas facetadas (disco.txt) são da V-97 e o aro de ouro, da V-92 à V-95, também direto no site; os números estão em roda.css.
await troca(P+'royal-wheel.mjs',
 ["1:['#1226c4','#1a6bff','#3fd0ff'],2:['#6a07c9','#b31cff','#ff7bff'],5:['#c4004f','#ff1268','#ff7a9a'],10:['#f04a00','#ff9200','#ffe23d']","1:['#a30550','#eb2176','#ff709b'],2:['#154a9d','#258ee3','#99dcff'],5:['#470483','#9524e2','#e899ff'],10:['#004853','#04c3ad','#9affed']"],
 [(await readFile(path.join(jogo,P,'royal-wheel.mjs'),'utf8')).match(/function disc\(\)\{[\s\S]*?\n\}\n/)[0],await readFile(path.join(aqui,'disco.txt'),'utf8')],
 ['disc()+','disc(rotor)+']);
await troca(P+'royal.css',['inset:0;box-shadow:0 0 0 2px #792e10,0 5px 15px #33082288;\n background:linear-gradient(105deg,#b3600a,#ffdf65 18%,#fffbc2 32%,#ffb52e 48%,#fff5a0 70%,#b76008)}','inset:0}'],['--boost:#d00850','--boost:#470483'],['--boost:#e8640a','--boost:#004853'],
 // O tamanho das peças é todo de roda.css; o bloco da prévia sai para não disputar com ele.
 [(await readFile(path.join(jogo,P,'royal.css'),'utf8')).match(/ \/\* Tamanho das artes: --kr-big[\s\S]*?var\(--kr-big,1\)\)!important\}\n/)[0],'']);
// Roda da V-97 (publicada direto no site em 28/12): faixa mais estreita, casas presas ao disco e brilho só na casa sorteada, recortado pelo desenho dela.
// Saem da prévia o salto, o ouro que passa e os raios do número sorteado: na V-105 eles voltaram, na medida da casa larga, em roda.css.
const royal=await readFile(path.join(jogo,P,'royal.css'),'utf8'),trecho=(...r)=>r.map(x=>{const a=royal.match(x);if(!a)throw Error('royal.css: não achei '+x);return a[0];});
// O visor da base (moldura, janela rosa e algarismos em imagem) saiu na V-115: o novo é uma joia, em roleta.css.
await troca(P+'royal.css',...trecho(/\/\* Uma única moldura[\s\S]*?\n\.kr-factor output>i:before\{.*\n/).map(t=>[t,'']));
await troca(P+'royal.css',...trecho(/ \/\* Número sorteado: salta, vira ouro[\s\S]*? @keyframes krWheelWin\{.*\n/,/ \.kr-wheel \.park-wheel>span:before,\.kr-wheel \.park-wheel:after\{display:none\}\n/).map(t=>[t,'']),
 ['.kr-wheel .park-wheel-machine{left:226.5px;','.kr-wheel .park-wheel-machine{'],['calc(var(--kr-rim) - 8.6px)','calc(var(--kr-rim) - 4px)'],['left:8.6px;top:8.6px;','left:4px;top:4px;'],
 ['top:calc(var(--kr-disc)*-.835 - .52em);width:84px;text-align:center;font-size:44px;-webkit-text-stroke:5px #361043;paint-order:stroke;color:#fff9d6;text-shadow:0 2px #ffaf27,0 4px #460d22}','width:84px;text-align:center;paint-order:stroke}'],
 // O clarão atrás do número que voa: do tamanho de antes da V-97, que o tinha cortado para menos da metade, e aceso o voo inteiro.
 ['width:420px;height:420px;margin:-210px;','width:560px;height:560px;margin:-280px;'],
 [trecho(/  background:radial-gradient\(closest-side,#fffdf0 22%[\s\S]*?\.park-wheel-pointer\)\{animation:none!important\}\}\n/)[0],`  background:url('/assets/scenes/roda-luz-numero.webp') center/100% 100% no-repeat}
`]);
await troca(P+'royal-wheel.mjs',['{transform:p(a,.25)},{transform:p(m,big*1.18),offset:.72},{transform:p(m,big)}','{transform:p(a,a.height/118),opacity:0},{transform:p(m,big*1.18),opacity:1,offset:.72},{transform:p(m,big)}'],
 // O salto do número sorteado também voltou a ser o de antes da V-99, que o tinha deixado menor e sem salto (dono, 28/12: "antes era top os efeitos de zoom").
 ["300,'ease-out');\n     await step(","300,'ease-out');\n     n.classList.add('tr-centro');\n     await step("],["HOLD[x],'ease-in-out');\n","HOLD[x],'ease-in-out');\n     n.classList.remove('tr-centro');\n"]);
// O King na câmera (zoom.mjs): o jogo avisa cada momento da rodada. Nenhuma espera, conta ou sorteio muda.
await troca(P+'royal-ui.mjs',["stage.classList.add('kr-trio-zoom');","stage.classList.add('kr-trio-zoom');fc._zoom?.trinca(depth);"],
 ['boom();lamps();quake();','boom();lamps();quake();fc._zoom?.estouro(times);'],
 ['struck=cash=true;coins.hit(multiplied);lamps();','struck=cash=true;coins.hit(multiplied);lamps();fc._zoom?.total(multiplied?fc._cloudSpin?.outcome?.cascade?.spinX:1);']);
// Animação sem fim continua viva fora da tela e segura a cena inteira na memória: ela é encerrada antes de a cena sair.
const SOLTA='layer.remove=()=>{for(const a of layer.getAnimations({subtree:true}))if(a.effect.getTiming().iterations===Infinity)a.cancel();Element.prototype.remove.call(layer);};';
await troca(P+'royal-power.mjs',["fit();front.append(layer);coins.offer();","fit();front.append(layer);fc._zoom?.poder(true);coins.offer();"],
 ['off(){live=false;','off(){live=false;fc._zoom?.poder(false);'],["layer.className='kr-trio kr-power';","layer.className='kr-trio kr-power';"+SOLTA],
 ["await later(CROSS);\n  coins.land();","await later(CROSS);\n  fc._zoom?.poder(false);fc._zoom?.pousa();coins.land();"]);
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
for(const f of await readdir(path.join(aqui,'arte/cenas')))await cp(path.join(aqui,'arte/cenas',f),path.join(jogo,f.endsWith('.mjs')?P+(f==='luzes.mjs'?'place-lights.mjs':f):cenas+f));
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
await troca('tests/places.test.mjs',["art.replace('royal-','mini-')","art.replace('roda-','roda-mini-')"],["['fuji','moscow','new-york','paris',","['moscow',"],["'life-lights-'+id","'roda-lights-'+id"]);
const vida=id=>id==='moscow'?'':`const esq=lado(tela,'${id}','e'),frame=lado(tela,'${id}','d');`;
await troca(P+'place-life.mjs',
 // Parque Real (dono, 27/12): a cena inteira é nova, uma pintura só (arte/parque), e o pouco que se mexe nela está em vida.mjs. Da prévia não sobra nada aqui.
 [(await readFile(path.join(jogo,P,'place-life.mjs'),'utf8')).match(/function circus\(frame\)\{[\s\S]*?\n\}\n/)[0],"function circus(tela){\n return parque({piece,forever},tela,PARQUE);\n}\n"],
 ["const W=863,H=1823;","import {GRUPOS} from './grupos.mjs';\nimport {PARQUE} from './parque.mjs';\nimport {LONDRES} from './londres.mjs';\nimport {NOVA_YORK} from './nova-york.mjs';\nimport {EGITO} from './egito.mjs';\nimport {PARIS} from './paris.mjs';\nimport {parque,egito,novaYork,skytree,gatos,tsurus,peixes,tira,muralha,cometa,rioDoTaj,londres,parisDoDia,luzinhas,neve,cupulas,relogio,estrelas} from './vida.mjs';\nconst W=863,H=1823;\nfunction lado(tela,id,k){const [s,ax,ay,dx,dy]=GRUPOS[id][k];return piece(tela,{x:0,y:0,w:0,h:0,css:`transform-origin:0 0;transform:translate(${dx-s*ax}px,${dy-s*ay}px) scale(${s});`});}\nfunction coberta(tela,id,art){const [x,y,a,b]=GRUPOS[id].cobre;piece(tela,{x,y,w:a-x,h:b-y,art});}"],
 ...[['fuji','fuji'],['greatWall','great-wall'],['tajMahal','taj-mahal'],['moscow','moscow']].map(([f,id])=>[`function ${f}(frame){`,`function ${f}(tela){\n ${vida(id)}`]),
 ["art:['/assets/scenes/life-horse.webp','/assets/scenes/life-carousel.webp','/assets/scenes/life-bulbs.webp','/assets/scenes/life-balloon.webp']","art:['/assets/scenes/roda-horse.webp','/assets/scenes/roda-carousel.webp','/assets/scenes/roda-sparks.webp','/assets/scenes/roda-waterfall.webp','/assets/scenes/roda-cover-circus.webp']"],
 // Egito (dono, 29/12: "refazer o egito aos moldes de londres e nova york"): a cena inteira está em vida.mjs, sobre a pintura de arte/egito.
 [(await readFile(path.join(jogo,P,'place-life.mjs'),'utf8')).match(/function egypt\(frame\)\{[\s\S]*?\n\}\n/)[0],"function egypt(tela){\n return egito({piece,forever,acted},tela,EGITO);\n}\n"],
 [(await readFile(path.join(jogo,P,'place-life.mjs'),'utf8')).match(/egypt:\{build:egypt,art:\[.*?\]\}/)[0],"egypt:{build:egypt,art:['/assets/scenes/roda-clouds.webp','/assets/scenes/roda-cover-egypt.webp','/assets/scenes/roda-caravan.webp','/assets/scenes/life-flame.webp']}"],
 // Paris (dono, 30/12: "Precisa fazer paris com o estilo de londres, nova york"): a cena inteira está em vida.mjs, sobre a pintura de arte/paris.
 [(await readFile(path.join(jogo,P,'place-life.mjs'),'utf8')).match(/function paris\(frame\)\{[\s\S]*?\n\}\n/)[0],"function paris(tela){\n return parisDoDia({piece,forever},tela,PARIS);\n}\n"],
 [(await readFile(path.join(jogo,P,'place-life.mjs'),'utf8')).match(/paris:\{build:paris,art:\[.*?\]\}/)[0],"paris:{build:paris,art:['/assets/scenes/roda-clouds.webp','/assets/scenes/roda-cover-paris.webp','/assets/scenes/roda-france.webp','/assets/scenes/roda-cars.webp','/assets/scenes/roda-lamp-hours.webp']}"],
 // Muralha: três monges treinam bem mais longe, as lanternas das casinhas respiram e o panda come bambu.
 ["acted(piece(frame,{x:465,y:102,w:40,h:48,art:'/assets/scenes/life-monk-v3.webp'}),19,KATA);","muralha({piece,forever},tela,GRUPOS['great-wall'],KATA,'/assets/scenes/life-monk-v3.webp','/assets/scenes/roda-panda.webp','/assets/scenes/roda-flag.webp');"],
 ["art:['/assets/scenes/life-monk-v3.webp']","art:['/assets/scenes/life-monk-v3.webp','/assets/scenes/roda-panda.webp','/assets/scenes/roda-flag.webp']"],['const flock=piece(frame,','const flock=piece(tela,'],
 // Taj: as lanternas sobem da margem do Ganges.
 ['[92,30,24,.1,96],[158,22,31,.62,96],[404,30,30,.4,-60],[436,20,38,.85,-60]','[78,20,24,.1,166],[226,24,31,.62,166],[604,27,30,.4,-60],[752,20,38,.85,166]'],['const lamp=piece(frame,','const lamp=piece(tela,'],
 // Taj Mahal: um cometa cruza o céu da esquerda, atrás das lanternas.
 [' // Lanternas de papel subindo na noite;'," cometa({piece,forever},tela,'/assets/scenes/roda-comet.webp');\n coberta(tela,'taj-mahal','/assets/scenes/roda-cover-taj-mahal.webp');\n rioDoTaj({piece,forever},tela,{barco:'/assets/scenes/roda-ganges-boat.webp',lamparina:'/assets/scenes/roda-ganges-diya.webp',chamas:'/assets/scenes/roda-ganges-diyas.webp'});\n // Lanternas de papel subindo na noite;"],["'taj-mahal':{build:tajMahal,art:[","'taj-mahal':{build:tajMahal,art:['/assets/scenes/roda-comet.webp','/assets/scenes/roda-agua-taj-mahal.webp','/assets/scenes/roda-cover-taj-mahal.webp','/assets/scenes/roda-ganges-boat.webp','/assets/scenes/roda-ganges-diya.webp','/assets/scenes/roda-ganges-diyas.webp',"],
 // Nova York (dono, 28/12: "Faça nova york assim como fez Londres"): o porto pintado de arte/nova-york, com o dia inteiro, está em vida.mjs. Os fogos da prévia continuam, e agora esperam a noite.
 ["const stop=windows(frame,'/assets/scenes/life-lights-new-york.webp',LIGHTS['new-york'],1500,.62);","let fogos=false;\n const stop=novaYork({piece,forever},frame,NOVA_YORK,(t,noite)=>{fogos=noite&&t>54500&&t<62500;});"],
 ["if(now>=next){shoot(now);next=now+2300+Math.random()*900;}\n  if(shots.length||dirty){","if(fogos&&now>=next){shoot(now);next=now+2300+Math.random()*900;}\n  canvas.style.display=shots.length||dirty?'':'none';                 // sem fogos, a tela deles não pesa\n  if(shots.length||dirty){"],
 ["if(still()){shoot(-RISE-700);shoot(-RISE-700);paint(0);}\n else raf=requestAnimationFrame(tick);","if(!still())raf=requestAnimationFrame(tick);"],
 ["art:['/assets/scenes/life-lights-new-york.webp']","art:['/assets/scenes/roda-clouds.webp','/assets/scenes/roda-cover-new-york.webp','/assets/scenes/roda-boat.webp','/assets/scenes/roda-ferry.webp']"],
 // Fuji: fumaça sem a névoa que ficava cortada no céu azul, a Skytree acesa, tsurus, os dois maneki-neko acenando e um peixe ou outro no lago. Sem pagode, não há janela que acende.
 ["return windows(frame,'/assets/scenes/life-lights-fuji.webp',LIGHTS.fuji,3400,.65);",`tira({piece,forever},tela,'fuji');
 skytree({piece,forever},tela,GRUPOS.fuji,'/assets/scenes/roda-skytree.webp');
 tsurus({piece,forever},tela,'/assets/scenes/roda-tsuru.webp');
 gatos({piece,forever},tela,GRUPOS.fuji,{e:'/assets/scenes/roda-aceno-e.webp',d:'/assets/scenes/roda-aceno-d.webp'});
 peixes({piece,forever,acted},tela,'/assets/scenes/roda-koi.webp');`],["art:['/assets/scenes/life-smoke.webp','/assets/scenes/life-lights-fuji.webp']","art:["+['agua-fuji','smoke','skytree','tsuru','aceno-e','aceno-d','koi'].map(n=>`'/assets/scenes/roda-${n}.webp'`).join()+"]"],["h:88,art:'/assets/scenes/life-smoke.webp'","h:88,art:'/assets/scenes/roda-smoke.webp'"],
 // Londres (dono, 27/12: "faça Londres com imagem"): da prévia ficam o passo do relógio e a volta da roda-gigante; a cena inteira está em vida.mjs, sobre a pintura de arte/londres.
 [(await readFile(path.join(jogo,P,'place-life.mjs'),'utf8')).match(/function london\(frame\)\{[\s\S]*?\n\}\n/)[0],"function london(tela){\n return londres({piece,forever},tela,LONDRES);\n}\n"],
 ["london:{build:london,art:['/assets/scenes/life-eye.webp','/assets/scenes/life-cover-london.webp']}","london:{build:london,art:['/assets/scenes/roda-clouds.webp','/assets/scenes/roda-cover-london.webp','/assets/scenes/roda-eye.webp']}"],
 ...['taj-mahal'].map(id=>[`windows(frame,'/assets/scenes/life-lights-${id}.webp'`,`windows(tela,'/assets/scenes/roda-lights-${id}.webp'`]),
 ['/assets/scenes/life-lights-','/assets/scenes/roda-lights-'],['/assets/scenes/life-cover-','/assets/scenes/roda-cover-']);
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
// As janelas de Paris e de Moscou que descem com o pilar até o terceiro aro (arte/luz/chao.py) trazem um número a mais: quanto cada uma esticou.
await troca(P+'place-life.mjs',['list.map(([u,v,lw,lh,x,y])=>piece(frame,{x,y,w:lw,h:lh,art,css:`','list.map(([u,v,lw,lh,x,y,s])=>piece(frame,{x,y,w:lw,h:lh,art,css:`${s?`transform-origin:0 0;transform:scaleY(${s});`:""}']);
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
// O que entrou direto no site montado em 27/12, da V-60 à V-63, trazido para a fonte: sem isto a próxima montagem apagaria. roleta.css é o arquivo do site, sem mudança, e continua ligado no mesmo ponto da página.
await cp(path.join(aqui,'roleta.css'),path.join(jogo,'ui/park/roleta.css'));
await troca('Fortune Circus.dc.html',['<link rel="stylesheet" href="./ui/park/reel-symbols.css">','<link rel="stylesheet" href="./ui/park/reel-symbols.css">\n<link rel="stylesheet" href="./ui/park/roleta.css">'],
 // A 60 quadros por segundo o último trecho da chegada pode cair entre dois quadros: a batida sai mesmo assim.
 [' if (!c.hit && u > 0.985) { c.hit = true; c.onImpact && c.onImpact(); } }',' }'],
 ['Math.sin(Math.PI * u) * (1 - u); v = 0; }\n          else { p = c.pf; v = 0; land = true; }\n        } else\n        if (t < e1)','Math.sin(Math.PI * u) * (1 - u); v = 0; }\n          else { p = c.pf; v = 0; land = true; }\n          if (!c.hit && t > e1 + .985 * c.S2) { c.hit = true; c.onImpact?.(); }\n        } else\n        if (t < e1)'],
 ["details:'Gire os símbolos e veja os prêmios na tabela. Guarde 5 joias para abrir o bônus.',","receipt:s.menu ? this.lastSpinSummary() : null,\n        details:'Três joias em linha guardam uma joia. Se houver uma troca que forme trinca, o jogo usa uma joia para trocar duas peças vizinhas, no máximo uma vez por giro. Com 5 joias guardadas, outra trinca de joias dá um giro grátis.',"],
 // A troca com joia põe no lugar de _cloudSpin um recibo de custo zero: o débito do giro fica guardado à parte.
 ["catch (e) { this.setState({ spinning: false, auto: false }); cloud.error(e); return; }\n    finally { this._cloudRequest = false; }","catch (e) { this.setState({ spinning: false, auto: false }); cloud.error(e); return; }\n    finally { this._cloudRequest = false; }\n    this._spinDebit = { before: cloudResult.balanceBefore, debited: cloudResult.balanceDebited };"],
 ['  lineLabels(res, bet, grid) {',`  lastSpinSummary() {
    if (!this._spinDebit || this.cloudBusy() || this.state.balPending) return null;
    const { before, debited } = this._spinDebit, final = this._cloudSpin?.baseBalance;
    if (![before, debited, final].every(Number.isFinite)) return null;
    const start = Math.round(before * 100), paid = Math.round(debited * 100), end = Math.round(final * 100);
    return { cost: (start - paid) / 100, change: (end - start) / 100 };
  }
  lineLabels(res, bet, grid) {`]);
await troca('ui/menu.js',["    .kr-menu-progress{",`    .kr-menu-receipt{margin:8px 18px 12px;padding:12px 14px;border-radius:14px;background:#1b0739;border:1px solid #ffd25770}
    .kr-menu-receipt h3{font-size:17px;line-height:1.25;color:#ffdf86;margin:0 0 7px}
    .kr-menu-receipt div{display:flex;justify-content:space-between;gap:6px;flex-wrap:wrap;font-size:16px;line-height:1.4;font-variant-numeric:tabular-nums}
    .kr-menu-receipt strong{color:#fff}
    .kr-menu-progress{`],
 ['screen,details,sfxLvl=2','screen,details,receipt,sfxLvl=2'],
 ['  const [player,setPlayer]=React.useState(cloud?.player);',"  const localPreview=cloud?.uid==='park-preview';\n  const [player,setPlayer]=React.useState(cloud?.player);"],
 ["      h('p',{className:'kr-menu-screen'},screen),",`      h('p',{className:'kr-menu-screen'},screen),
      receipt && h('section',{className:'kr-menu-receipt','aria-label':'Último giro'},
        h('h3',null,'Último giro em moedas'),
        h('div',null,'Custo',h('strong',null,receipt.cost.toLocaleString('pt-BR'))),
        h('div',null,'Variação do saldo',h('strong',null,receipt.change.toLocaleString('pt-BR',{signDisplay:'exceptZero'})))),`],
 ["        h('p',null,cloud?.enabled\n","        localPreview && h('p',null,'Sure Win custa 5 vezes a aposta e garante uma trinca. O prêmio pode ser menor que o custo.'),\n        h('p',null,cloud?.enabled && !localPreview\n"]);
// Contado o prêmio, uma luz dourada corre as doze casas no sentido horário e volta à sorteada (V-115). A luz é uma face de ouro presa a cada casa: só a opacidade dela muda, a casa não se mexe.
// Com embalo (dono, 29/12: "aumente o destaque dos números da roleta quando o embalo estiver alto") a mesma luz vira corrida: morno, os números pulam quando ela passa; quente, duas luzes e duas voltas; no topo, três luzes.
// Cada número pula dentro da própria casa. Quem se mexe é o número: a casa gira por transform, e animar transform nela juntava as doze no alto da roda (da V-97 à V-114).
await troca(P+'royal-wheel.mjs',[" const clear=()=>pockets.forEach(p=>p.classList.remove('is-winning','is-drawn','is-calm'));",` const luzes=pockets.map(casa=>{const luz=document.createElement('i');luz.className='kr-luz-casa';luz.setAttribute('aria-hidden','true');casa.append(luz);return luz;}),pulsos=new Set();
 function apagarVolta(){for(const pulso of pulsos)pulso.cancel();pulsos.clear();}
 function volta(v=0){
  if(reduced()||raf)return;
  if(!pockets[index].classList.contains('is-drawn'))destacar();
  apagarVolta();
  const total=luzes.length,juntas=v>.75?3:v>.4?2:1,voltas=v>.4?2:1,passos=total*voltas,alto=v>.15?1.14+.2*v:0;
  const toca=(peca,quadros,tempo)=>{const pulso=peca.animate(quadros,tempo);pulsos.add(pulso);pulso.onfinish=()=>pulsos.delete(pulso);};
  for(let passo=0;passo<=passos;passo++){
   // Avança em sentido horário, com uma leve desaceleração na chegada, que é sempre uma luz só, na casa sorteada.
   const chegada=passo===passos,fase=passo/passos,delay=930*voltas*fase*(.82+.18*fase);
   for(let k=0;k<(chegada?1:juntas);k++){
    const casa=(index+passo+k*total/juntas)%total;
    toca(luzes[casa],[{opacity:0},{opacity:1,offset:chegada?.16:.26},{opacity:1,offset:chegada?.34:.41},{opacity:chegada?.78:.44,offset:.65},{opacity:0}],{delay,duration:chegada?360:196});
    if(alto&&casa!==index)toca(pockets[casa].firstElementChild,[{transform:'scale(1)'},{transform:'scale('+alto+')',offset:.38},{transform:'scale(.97)',offset:.74},{transform:'scale(1)'}],{delay,duration:280,easing:'ease-in-out'});
   }
  }
 }
 const clear=()=>{apagarVolta();pockets.forEach(p=>p.classList.remove('is-winning','is-drawn','is-calm'));};`]);
// A roda para na casa sorteada, mas a casa só acende depois da última trinca.
await troca(P+'royal-wheel.mjs',["if(drawn){clear();pockets[index].classList.add('is-drawn');lit=performance.now();}","if(drawn&&!stage.classList.contains('tr-apurando'))destacar();"],
 [' rest(false);\n return {\n  start(){\n   clear();if(reduced())return;',` function destacar(){clear();pockets[index].classList.add('is-drawn');lit=performance.now();}
 async function revelar(){
  if(!stage.classList.contains('tr-apurando'))return;
  stage.classList.remove('tr-apurando','tr-foco');destacar();
  if(reduced())return;
  await pockets[index].getAnimations({subtree:true}).find(anim=>anim.animationName==='trReflexo')?.finished.catch(()=>{});
 }
 rest(false);
 return {
  volta,
  revelar,
  start(){
   clear();stage.classList.remove('tr-foco');stage.classList.add('tr-apurando');if(reduced())return;`]);
// Sem o tremor da máquina: com a slot ampliada até o fim, ele brigava com o recuo da janela. Na trinca, a peça e a etiqueta crescem só até onde cabem no círculo.
await troca(P+'royal-ui.mjs',['boom();lamps();quake();','boom();lamps();'],['setTimeout(()=>{lamps();quake();},at)','setTimeout(lamps,at)'],['c.animate([{scale:0},{scale:1.5,offset:.6}','c.animate([{scale:0},{scale:1.12,offset:.6}'],
 ["  if(!won.units)return display('Prêmio','0');\n","  await wheel.revelar();\n  if(!won.units)return display('Prêmio','0');\n"],
 ['if(!r||!r.steps.length&&!x.offer){\n','if(!r||!r.steps.length&&!x.offer){\n   stopped.then(wheel.revelar);\n'],
 ['stopped.then(()=>play(x,won)).catch(console.error)','stopped.then(()=>play(x,won)).catch(e=>{console.error(e);return wheel.revelar();})']);
// Plaquinha ×N no pé da peça (festa.css): a cópia por cima do medalhão usa o mesmo ponto. Ao nascer ou subir de valor ela salta grande no meio da casa vazia e desce para o pé quando a peça nova chega.
await troca(P+'royal-trio.mjs',["piece('kr-tag',[cell.offsetLeft+cell.offsetWidth,cell.offsetTop,i%3],layer)","piece('kr-tag',[cell.offsetLeft+cell.offsetWidth/2,cell.offsetTop+cell.offsetHeight/2+41,i%3],layer)"]);
await troca(P+'royal-ui.mjs',["    if(s.blast&&!reduced())c.animate([{scale:0},{scale:1.12,offset:.6},{scale:1}],{pseudoElement:'::after',duration:300,delay:i*28,fill:'backwards',easing:'ease-out'});",
 "    if(reduced())continue;\n    if(s.blast)c.animate([{scale:0},{scale:'1.1 1.2',offset:.6},{scale:'.9145 1'}],{pseudoElement:'::after',duration:300,delay:i*28,fill:'backwards',easing:'ease-out'});\n    else c.animate([{scale:0,translate:'0 -41px'},{scale:'1.75 1.91',translate:'0 -41px',offset:.34,easing:'ease-in-out'},{scale:'1.6 1.75',translate:'0 -41px',offset:.62,easing:'cubic-bezier(.5,0,.3,1)'},{scale:'.9145 1',translate:'0 0'}],{pseudoElement:'::after',duration:Math.max(520,700*pace),delay:150*pace+s.cells.indexOf(i)*40,fill:'backwards',easing:'cubic-bezier(.2,.9,.3,1.3)'});"]);
await troca(P+'royal-trio.mjs',['export function installTrio({cells,reduced}){',"// Nos quatro cantos, a peça premiada também precisa caber no círculo.\nconst impulso=i=>[0,2,6,8].includes(i)?'scale(1.05)':'scale(1.12)';\nexport function installTrio({cells,reduced}){"],["{transform:'scale(1.12)',offset:.4}",'{transform:impulso(part.i),offset:.4}'],["{transform:'scale(1.12)',offset:.3}",'{transform:impulso(i),offset:.3}']);
// V-100 e V-101, direto no site em 28/12 (conta do dono): medalhões da trinca, da troca e da defesa, e aviso dos vilões que deixa o rosto livre.
await troca(P+'royal.css',...REGRAS);
await troca(P+'royal-trio.mjs',["export function installTrio(",EMPILHA+"\nexport function installTrio("],["layer.className='kr-trio';","layer.className='kr-trio'+krStacked(winners);"]);
await troca(P+'royal-power.mjs',["export function installPower(",EMPILHA+"\nexport function installPower("],["layer.className='kr-trio kr-power';","layer.className='kr-trio kr-power'+krStacked(list);"]);
await cp(path.join(aqui,'avisos.js'),path.join(jogo,'ui/park/avisos.js'));
for(const [f,b,rx] of [['tucker','b','45'],['ray','b','45'],['defense','r','44']])await troca(`ui/park/${f}.js`,
 [`svg.innerHTML=\`<polyline points="\${boxes.map(${b}=>\`\${${b}.x+${b}.width/2},\${${b}.y+${b}.height/2}\`).join(' ')}"/>\`+boxes.map(${b}=>\`<ellipse cx="\${${b}.x+${b}.width/2}" cy="\${${b}.y+${b}.height/2}" rx="\${${b}.width*.${rx}}" ry="\${${b}.height*.43}"/>\`).join('')`,'avisa(svg,boxes)']);
await troca('ui/park/tony.js',["const points=boxes.map(r=>[r.x+r.width/2,r.y+r.height/2]),svg=","const svg="],
 [`svg.innerHTML=\`<polyline points="\${points.map(p=>p.join(',')).join(' ')}"/>\`+boxes.map((r,i)=>\`<ellipse cx="\${points[i][0]}" cy="\${points[i][1]}" rx="\${r.width*.45}" ry="\${r.height*.43}"/>\`).join('')`,'avisa(svg,boxes)']);
for(const f of ['tony','tucker','ray','defense']){const t=path.join(jogo,`ui/park/${f}.js`);await writeFile(t,"import {avisa} from './avisos.js';\n"+await readFile(t,'utf8'));}
await troca('ui/park/park.css',[".park-tony-lines polyline{fill:none;stroke:#ed3041;stroke-width:3;stroke-linecap:round;stroke-linejoin:round;filter:drop-shadow(0 0 3px #ffb3a5)}\n.park-tony-lines ellipse{fill:#ff354410;stroke:#e82839;stroke-width:3;filter:drop-shadow(0 0 3px #ffb3a5)}\n",""],
 ["height:100%;fill:none;stroke:#ff3c50;stroke-width:4;filter:drop-shadow(0 0 6px #ff223388);transition:opacity .18s}","height:100%;filter:drop-shadow(0 1px 3px #b0003d80);transition:opacity .18s}"]);
// Contexto da sessão (dono, 27/12): festa do tamanho do prêmio, suspense, King pela sequência, embalo e ritmo. Contas em sessao.mjs, tela em festa.mjs. Nada aqui chega perto do sorteio.
const royalUi=await readFile(path.join(jogo,P,'royal-ui.mjs'),'utf8');
await troca(P+'royal-ui.mjs',["import {installPasse} from './passaporte.mjs';","import {installPasse} from './passaporte.mjs';\nimport {installFesta} from './festa.mjs';"],
 ['  strike(x.cascade.spinX>1);\n }',"  festa.total(won.units,won.custo,x.cascade.spinX>1,won.mega);\n  if(!festa.quieta())wheel.volta(fc._vigor);\n }"],
 // Visor em joia (V-115): o número é texto, na letra do jogo. O tamanho reserva a margem das duas facetas, inclusive no salto do total.
 [royalUi.match(/ const DIGITS=[\s\S]*?\n display\('Prêmio','0'\);\n/)[0],` function display(title,amount){
  right.setAttribute('aria-label',title);right.textContent=amount;
  const largura=Array.from(amount).reduce((s,c)=>s+('., '.includes(c)?.29:.64),0);
  right.style.fontSize=Math.min(44,132/largura)+'px';
  factor.toggleAttribute('data-win',amount!=='0');
 }
 display('Prêmio','0');
`],
 ['const boom=coins.explosion(times),grand=times>=5;','const boom=coins.explosion(times),grand=times>=5;fc._mega||=grand;'],
 ['const won={steps:0,','fc._mega=false;const won={custo:festa.custo(),get mega(){return fc._mega;},steps:0,'],
 ['if(won.steps)fc._payLead=0;','fc._payLead=festa.fecha(won);if(!won.steps)fc._payLead=undefined;'],
 ['const pace=fc.state.turbo ? .58 : 1;','const pace=fc._sessao.ritmo().cena;'],
 [' const flash=fc.lightsFlash.bind(fc),',` fc._mostraTotal=u=>display(u?'TOTAL':'Prêmio',u?money(u/100):'0');fc._voltaDeLuz=wheel.volta;
 const festa=installFesta(fc,{stage,strike,calada:()=>{struck=cash=true;},sunburst,fest,coins,cells,right,reduced});
 const flash=fc.lightsFlash.bind(fc),`]);
await troca('Fortune Circus.dc.html',
 // Suspense: a grade já está confirmada; daqui sai só como a última fita chega.
 ['const anticipate = LINES.slice(0,5).some(','this._festa?.comeca(); const cena = this._festa?.gira(target), anticipate = this._festa ? !!cena : LINES.slice(0,5).some('],
 ["const suspense = k === columns.length - 1 && anticipate ? (this.state.auto ? 'big' : 'soft') : false;","const suspense = k === columns.length - 1 && anticipate ? (cena ? this._festa.parada() : this.state.auto ? 'big' : 'soft') : false;"],
 ['(this.state.turbo ? 1190 : 1810) + k * 305, {\n        suspense,','(this._sessao ? this._sessao.ritmo().primeira + k * this._sessao.ritmo().passo : (this.state.turbo ? 1190 : 1810) + k * 305), {\n        suspense, ...(suspense && cena ? this._festa.tempos() : {}),'],
 ["if (suspense === 'big') { this.sfxAntic(); this.hap('tease'); }","if (suspense === 'big' && !cena) { this.sfxAntic(); this.hap('tease'); }"],
 ['if (k === 1 && anticipate) this.later(() => this.sfxAntic(), 40);','if (k === 1 && anticipate) this.later(() => this._festa ? this._festa.suspense() : this.sfxAntic(), 40);'],
 ['this.later(() => this.payout(cloudResult.outcome.res, bet), 65);','this.later(() => { this._festa?.limpa(); this.payout(cloudResult.outcome.res, bet); }, 65);'],
 // Festa e King: o tamanho vem do prêmio em relação ao que o giro custou, e o humor vem da sequência.
 ["this.kingSet(res.win >= bet * 20 ? 'cheer' : res.win > 0 || hasSpecial ? 'happy' : 'sad');\n    const big = res.win >= bet * 20, got","const big = this._festa ? this._festa.grande(res.win, bet) : res.win >= bet * 20;\n    this.kingSet(this._festa ? this._festa.rei(res.win, bet, hasSpecial) : big ? 'cheer' : res.win > 0 || hasSpecial ? 'happy' : 'sad');\n    const got"],
 ["if (res.win > 0) { if(!got)this.sfxWin(big); if (big&&!got) this.sfxCoins();","if (res.win > 0 && !this._festa?.quieta()) { if(!got)this.sfxWin(big); if (big&&!got) this.sfxCoins();"],
 ["['happy','cheer'].includes(this.state.kingMood)","['happy','cheer','dance'].includes(this.state.kingMood)"],
 // Embalo: só a quantidade de moedas desenhadas; o valor que elas levam é o mesmo. O teto da prévia (32) sobe para o de festa.mjs.
 ['const n = Math.min(P.max, amount >= bet * 12 ? 32 : amount >= bet * 4 ? 22 : 14);','const n = Math.min(this._festa?.TETO ?? P.max, Math.round((amount >= bet * 12 ? 32 : amount >= bet * 4 ? 22 : 14) * (this._festa?.moedas() ?? 1)));'],
 // Ritmo: os números do rápido são os de sempre.
 ['const turbo = !!this.state.turbo, spT = turbo ? 0.6 : 1;','const turbo = !!this.state.turbo, q = this._sessao?.ritmo(), spT = q ? q.giro : turbo ? 0.6 : 1;'],
 ['v0: 3.35 * (turbo ? 1.35 : 1), A: turbo ? 115 : 155','v0: 3.35 * (q ? q.v : turbo ? 1.35 : 1), A: q ? q.A : turbo ? 115 : 155'],
 ['this.doSpin(); }, 600);','this.doSpin(); }, this._sessao?.ritmo().vao ?? 600);'],
 ['this._spinQueued = false; this.setState({ queued: false }); this.doSpin(); }, 280);','this._spinQueued = false; this.setState({ queued: false }); this.doSpin(); }, Math.max(280, this._sessao?.falta() ?? 0));']);
// King: reações novas com as poses que ele já tem. A sequência só regula a força do movimento; parado, ele continua parado. Com o embalo no topo ele ginga entre um giro e outro (tom.ginga, em festa.mjs).
for(const f of ['KingRico.dc.html','King Rico.dc.html'])await troca(f,
 // Com o embalo alto a comemoração tem dois pulos inteiros (tom.bis): a festa acaba quando as moedas pousam, e cortava o segundo. Um giro novo interrompe na hora.
 ['play(m) { this._stop = null; this._active = m; this.mt = performance.now(); }',`play(m) {
    if (m === 'idle' && this._api?.tom.bis && ['cheer','dance'].includes(this._active) && performance.now() - this.mt < 2450) { this._bis = true; return; }
    this._bis = false; this._stop = null; this._active = m; this.mt = performance.now();
  }`],
 ["const stage = this.rStage.current; if (!stage || !this._frames) return;","const stage = this.rStage.current; if (!stage || !this._frames) return;\n    if (this._bis && now - this.mt >= 2500) this.play('idle');"],
 ['this._api = { play:','this._api = { tom: { forca: 1, sorri: false, ginga: 0, bis: false }, play:'],
 ["let f = 'master', y = 0, r = 0, sx = 1, sy = 1;\n    if (m === 'idle') {","let f = 'master', y = 0, r = 0, sx = 1, sy = 1;\n    if (m === 'idle') {\n      if (this._api?.tom.sorri) f = 'happy';\n      if (this._api?.tom.ginga) { const h = Math.min(1, u / .8), w = Math.sin(u * 3.1); r = 1.7 * h * w; y = -2.8 * h * Math.abs(w); }"],
 ["    } else if (m === 'sad') {",`    } else if (m === 'espera') {
      // Expectativa: inclina para a slot, acompanha de um lado ao outro e volta.
      if (u >= 1.5) return this.pose(t, u - 1.5, 'idle');
      const h = Math.sin(u / 1.5 * Math.PI);
      f = u < 1.34 ? 'look' : 'master'; y = 6 * h; r = 2.4 * h * Math.sin(u * 3.6); sx = 1 + .014 * h; sy = 1 - .016 * h;
    } else if (m === 'torce') {
      // Torcida: olha para a slot, dá dois pulinhos de punho erguido e pisca.
      if (u >= 2.1) return this.pose(t, u - 2.1, 'idle');
      if (u < .5) { const h = Math.sin(u / .5 * Math.PI / 2); f = 'look'; y = 6 * h; sy = 1 - .02 * h; sx = 1 + .016 * h; }
      else if (u < 1.5) { const p = (u - .5) % .5 / .5, arc = Math.sin(Math.min(1, p / .72) * Math.PI); f = p < .8 ? 'cheerRise' : 'happy'; y = 3 - 17 * arc; r = (u < 1 ? -1.6 : 1.6) * arc; sx = 1 - .016 * arc; sy = 1 + .02 * arc; }
      else f = u < 1.86 ? 'wink' : 'happy';
    } else if (m === 'pisca') {
      // Devolveu parte: acena de leve e pisca, sem pular.
      if (u >= 1.1) return this.pose(t, u - 1.1, 'idle');
      const h = Math.sin(Math.min(1, u / .5) * Math.PI);
      f = u > .16 && u < .62 ? 'wink' : 'master'; y = 4 * h; r = 1.2 * h; sy = 1 - .014 * h; sx = 1 + .012 * h;
    } else if (m === 'assente') {
      // Devolveu parte, depois de prêmio: aprova duas vezes com a cabeça, sem o sorriso aberto da vitória.
      if (u >= 1.15) return this.pose(t, u - 1.15, 'idle');
      const h = u < .9 ? Math.abs(Math.sin(u / .45 * Math.PI)) : 0;
      f = u > .38 && u < .52 ? 'blink' : 'master'; y = 6 * h; sy = 1 - .016 * h; sx = 1 + .013 * h;
    } else if (m === 'olha') {
      // Olha para a slot, demora um pouco e pisca.
      if (u >= 1.4) return this.pose(t, u - 1.4, 'idle');
      const h = Math.sin(Math.min(1, u / .95) * Math.PI);
      f = u < .95 ? 'look' : u < 1.32 ? 'wink' : 'master'; y = 5 * h; r = -2.2 * h; sy = 1 - .014 * h; sx = 1 + .012 * h;
    } else if (m === 'ombro') {
      // Primeiro giro sem prêmio: dá de ombros, fecha os olhos um instante e volta.
      if (u >= .95) return this.pose(t, u - .95, 'idle');
      const h = Math.sin(Math.min(1, u / .7) * Math.PI);
      f = u > .20 && u < .46 ? 'blink' : 'master'; y = -7 * h; r = 1.6 * h; sy = 1 + .018 * h; sx = 1 - .012 * h;
    } else if (m === 'nega') {
      // Primeiro giro sem prêmio: balança a cabeça de um lado ao outro e termina com uma piscada.
      if (u >= 1.2) return this.pose(t, u - 1.2, 'idle');
      const h = Math.sin(Math.min(1, u / .8) * Math.PI);
      f = u < .72 ? 'sad' : u < 1.08 ? 'wink' : 'master'; y = 4 * h; r = 2.6 * h * Math.sin(u / .8 * Math.PI * 4); sy = 1 - .01 * h;
    } else if (m === 'anima') {
      // Sem prêmio: olha para a slot e dá um pulinho de punho erguido, para o próximo.
      if (u >= 1.35) return this.pose(t, u - 1.35, 'idle');
      if (u < .42) { const h = Math.sin(u / .42 * Math.PI / 2); f = 'look'; y = 5 * h; sy = 1 - .018 * h; sx = 1 + .014 * h; }
      else if (u < .92) { const p = (u - .42) / .5, arc = Math.sin(Math.min(1, p / .74) * Math.PI); f = p < .8 ? 'cheerRise' : 'happy'; y = 3 - 14 * arc; r = 1.4 * arc; sx = 1 - .014 * arc; sy = 1 + .018 * arc; }
      else f = u < 1.22 ? 'wink' : 'master';
    } else if (m === 'sad') {`],
 ["    return {f,y,r,sx,sy};","    if (m === 'dance') r += 3.4 * Math.sin(u * 5);\n    return {f,y,r,sx,sy};"],
 ["q = this.pose(now/1000,u,m);","q = this.pose(now/1000,u,m), forca = this._api.tom.forca; q.y *= forca; q.r *= forca;"]);
await troca('ui/menu.js',["  const panel=React.useRef(null);","  const [,pinta]=React.useState(0),passo=window.KingRicoRitmo;\n  const panel=React.useRef(null);"],
 ['const levels=(label,icon,value,change)=>','const levels=(label,icon,value,change,nomes=[\'OFF\',\'50%\',\'100%\'])=>'],["...['OFF','50%','100%'].map(","...nomes.map("],
 ["        onMus && levels('Música'","        passo && levels('Ritmo','»',passo.valor(),i=>{passo.muda(i);pinta(n=>n+1);},passo.nomes),\n        onMus && levels('Música'"]);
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
 ["for(const [title,n,items]of GROUPS)group(title,n,...items.map(([id,label,art])=>button(label,get()===id,choose(id),art,'pic')));",`for(const [title,n,items]of GROUPS)if(title!=='Passaporte')group(title,n,...items.map(item));
  // Contexto da sessão: ver cada nível sem esperar a sorte. A festa daqui não paga nem gasta moeda; o suspense gira uma vez.
  const demo=globalThis.__fc?._festa?.demo;
  if(demo){
   const faz=f=>()=>{if(busy())return;close();f();},linha=(titulo,n,faixa)=>group(titulo,n,...faixa.map(([nome,f])=>button(nome,null,faz(f))));
   linha('Festa do prêmio (só a animação)',2,[['Devolveu parte',()=>demo.festa('parte')],['A partir de 1 aposta',()=>demo.festa('normal')],['A partir de 3',()=>demo.festa('maior')],['A partir de 10',()=>demo.festa('maxima')]]);
   linha('Suspense no próximo giro',4,[['Estrelas',()=>demo.suspense('estrelas')],['Traço',()=>demo.suspense('traco')],['Pulsa',()=>demo.suspense('pulsa')],['Lupa',()=>demo.suspense('lupa')],['Vilão',()=>demo.suspense(['estrelas','traco','pulsa','lupa'][Math.random()*4|0],true)]]);
   linha('Embalo',4,[['Frio',()=>demo.embalo(0)],['Morno',()=>demo.embalo(.4)],['Quente',()=>demo.embalo(.6)],['No topo',()=>demo.embalo(1)]]);
   linha('Volta ao jogo',1,[['Chegar agora: o King recebe',()=>demo.volta()]]);
  }`]);
// A maior aposta abre com os lugares: a tecla + para no limite e explica; a carteira recusa o que passar dele. Fechada, é o mesmo vidro apagado, sem o sinal (roleta.css).
await troca('Fortune Circus.dc.html',['incBet = () => { if (!this.state.spinning && !this.state.feature) {','incBet = () => { if (!this.state.spinning && !this.state.feature && !this._passe?.teto()) {'],
 ['const next = cur === 0 ? 2 : Math.min(BETS.length - 1, cur + 1);','const next = cur === 0 ? 2 : Math.min(this._passe?.topo() ?? BETS.length - 1, cur + 1);']);
await troca('Fortune Circus.dc.html',["background-image: url('assets/symbols/roda-escudo.webp'); background-size: contain; background-repeat: no-repeat; background-position: 50% 50%;\"></div></div>\n      </div>","background-image: url('assets/symbols/roda-escudo.webp'); background-size: contain; background-repeat: no-repeat; background-position: 50% 50%;\"></div></div>\n        <div style=\"display: flex; flex-direction: column; align-items: center; gap: 5px; padding: 10px 4px 9px; border-radius: 14px; background: linear-gradient(180deg, rgba(255,255,255,.12), rgba(255,255,255,.04)); box-shadow: inset 0 0 0 1.5px rgba(255,210,87,.35);\"><div style=\"width: 54px; height: 54px; background-image: url('assets/symbols/roda-passaporte.webp'); background-size: contain; background-repeat: no-repeat; background-position: 50% 50%;\"></div></div>\n      </div>"]);
// O nível por saldo saiu: os testes cobram o lugar do passaporte. A fita decorativa ganhou uma peça, então cabe uma esmeralda a menos.
await troca('tests/preview-balance.test.mjs',['{...reply.park,coinLevel:before.coinLevel,nextLevelCoins:before.nextLevelCoins}','{...reply.park}'],['  // A fase só sobe com o saldo; todo o resto fica igual.\n  assert.ok(reply.park.coinLevel>=before.coinLevel);\n','']);
// O saldo agora anda uma vez por quadro (desempenho.patch): o teste passa pelos quadros do voo, em vez de pular direto para o fim.
await troca('tests/adapters.test.cjs',['  g.coinFly(amount,()=>{});frame();\n  assert.ok(pending.length>1)','  g.coinFly(amount,()=>{});for(let t=100;t<4000;t+=16)frame(t);\n  assert.ok(pending.length>1)']);
await troca('tests/reel-tape.test.cjs',['assert.equal(gems.length,6);','assert.ok(gems.length>=5);']);
await troca('tests/cascade.test.mjs',['assert.equal(receipt.park.coinLevel,Math.max(1,Math.floor(receipt.player.balance/1000)-4)); // Só o saldo abre fase.','assert.equal(receipt.park.coinLevel,1); // Saldo não abre lugar.'],
 ['assert.equal(unlock.park.coinLevel,2);','assert.equal(unlock.park.coinLevel,1);'],['assert.equal(unlock.park.nextLevelCoins,7000);','assert.equal(unlock.park.nextLevelCoins,undefined);'],
 ['(await setBalance(400000)).park.coinLevel,2)','(await setBalance(400000)).park.coinLevel,1)'],['.state().coinLevel,2)','.state().coinLevel,1)'],['(await setBalance(800000)).park.coinLevel,4)','(await setBalance(800000)).park.coinLevel,1)']);
await troca('tests/store.test.mjs',['a conta mostra o nível do saldo antes do primeiro giro, sem baixar depois nem mostrar o Good Luck','a conta mostra o lugar do passaporte antes do primeiro giro, sem mostrar o Good Luck'],['[8,13000,2,0]);','[1,undefined,2,0]);'],['assert.equal(rounds.view({...state,coinLevel:8},{balance:10}).coinLevel,8);','assert.equal(rounds.view({...state,viagem:{lugar:8,carimbos:0,banco:0}},{balance:10}).coinLevel,8);']);
await troca('tests/royal-trio.test.mjs',['kept=\\[\\.\\.\\.s\\.ammo,\\.\\.\\.armor\\]/','kept=\\[\\.\\.\\.s\\.ammo,\\.\\.\\.armor,\\.\\.\\.passes\\]/']);
// Aqui o primeiro toque em qualquer ponto da página abre a tela cheia, e não há service worker: os testes da casca acompanham.
await troca('tests/fullscreen.test.cjs',["selector.startsWith('.park-circus-stage')","selector==='body'"],["assert.equal(s.globalEvents.has('load'),true)","assert.equal(s.globalEvents.has('load'),false)"]);
await troca('tests/places.test.mjs',['size<15_000','size<28_000']); // a miniatura também é a foto do visto, em tela cheia
// Presente do dia (dono, 29/12): cresce a cada dia seguido, recomeça se faltar um dia, e o valor de amanhã fica em segredo. A conta e o valor moram em presente.mjs.
// Na base, abrir a página apagava a sequência, e o teste mostrava sempre o primeiro dia.
await cp(path.join(aqui,'presente.mjs'),path.join(jogo,P,'presente.mjs'));
await troca(P+'model.mjs',["import passe from '../../cloud/passaporte.cjs';","import passe from '../../cloud/passaporte.cjs';\nimport * as presente from './presente.mjs';"],
 ["  // Preview only: every page load offers a fresh scratch card and test credit.\n  // The production store/calendar remain unchanged; repeated claims within the\n  // same visit still use the normal saved daily guard and immutable receipt.\n  if(data.action==='state'){records.get(ref).bonus={day:null,dayIndex:-1,streak:0};return envelope();}","  const hoje=engine.dayKey(clock());\n  if(data.action==='state'){const p=records.get(ref);p.bonus=presente.confere(p.bonus,hoje);return envelope();}"],
 ["  }else if(['settings','recharge','bonus'].includes(data.action))","  }else if(data.action==='bonus'){\n   result=presente.recebe(p,hoje);if(result.amount)p.revision++;\n  }else if(data.action==='presente'){ // só da aba Escolhas: deixa pronto o presente do dia pedido\n   p.bonus=presente.prepara(data.dia,hoje);p.revision++;result={};\n  }else if(['settings','recharge'].includes(data.action))"]);
await troca(P+'wallet-client.js',["Cloud.bonus=()=>","// Presente do dia: o da aba Escolhas só prepara a data; quem credita é o de sempre.\nCloud.presente=dia=>call({action:'presente',dia,requestId:id()});\nCloud.bonus=()=>"]);
const presenteBase=await readFile(path.join(jogo,'ui/park/daily-reward.js'),'utf8'),contaBase=presenteBase.slice(presenteBase.indexOf('export function dailyGift'),presenteBase.indexOf('// Cosmetic layout only'));
await troca('ui/park/daily-reward.js',[contaBase,"export function dailyGift(player, dayKey) {\n const key=String(dayKey);\n return player?.bonus?deHoje(player.bonus,`${key.slice(0,4)}-${key.slice(4,6)}-${key.slice(6)}`):null;\n}\n\n"],
 ['// Scratch is presentation only.',"import {deHoje} from '../../prototypes/circus-preview/presente.mjs';\n// Scratch is presentation only."],
 ['Dia ${gift.day} de 7</p>','Dia ${gift.day}</p>']);
// O dia pode virar com o jogo aberto, e no celular a página fica guardada de um dia para o outro: o presente também aparece aí, com a tela parada. Sem isso a pessoa perderia a sequência sem saber.
await troca('ui/park/index.js',["const daily=openDailyReward(Cloud).catch(e=>Cloud.error(e));","const daily=openDailyReward(Cloud).catch(e=>Cloud.error(e));\n window.KingRicoPark.presente=()=>openDailyReward(Cloud).catch(e=>Cloud.error(e));\n const virou=()=>{if(!document.hidden&&!Cloud.dailyRewardActive&&window.__fc?._passe?.livre())window.KingRicoPark.presente();};\n document.addEventListener('visibilitychange',()=>setTimeout(virou,900));setInterval(virou,15000);"]);
await troca(P+'test-picker.mjs',["  // Fundo: a mesma escolha",`  const abre=globalThis.KingRicoPark?.presente;
  if(abre){
   const aviso=el('p',{className:'aviso',hidden:true}),dia=n=>async()=>{
    if(busy()||globalThis.__fc?.state.auto){aviso.textContent='Conclua a jogada antes.';aviso.hidden=false;return;}
    try{await globalThis.KingRicoCloud.presente(n);close();abre();}catch(e){aviso.textContent=e.message;aviso.hidden=false;}};
   aviso.setAttribute('role','status');
   group('Presente do dia',4,...[['1º dia',1],['3º dia',3],['7º dia',7],['Faltou',0]].map(([nome,n])=>button(nome,null,dia(n))));
   list.lastChild.append(aviso);
  }
  // Fundo: a mesma escolha`]);
for(const f of ['passaporte.test.mjs','sessao.test.mjs','daily-reward.test.mjs','efeitos.test.mjs','king-animado.test.mjs','rico-robot.test.mjs'])await cp(path.join(aqui,f),path.join(jogo,'tests',f));
// Saldo e fundo escolhido próprios, para nunca se misturar com os da prévia.
await troca(P+'browser-wallet.mjs',["'kingRico.cascata.v1'","'kingRico.teste.slotNaRoleta.v1'"]);
// O fundo se escolhe só na aba Escolhas (dono, 26/12): o botão ao lado da engrenagem tapava o monumento.
await troca(P+'place-button.mjs',["'kingRico.fundo.v1'","'kingRico.teste.fundo.v1'"],[" scene.querySelector('.kr-hud-row').append(button);\n",'']);
await troca(P+'wallet-client.js',["'kingRico.cascata.pending'","'kingRico.teste.slotNaRoleta.pending'"]);
// O número no menu é o da publicação, contado desde a primeira (dono, 27/12): a linha do alto de VERSOES.md.
const versoes=[...(await readFile(path.join(aqui,'VERSOES.md'),'utf8')).matchAll(/^- V-(\d+) · /gm)].map(m=>+m[1]);
if(!versoes.length||versoes.some((v,i)=>v!==versoes.length-i))throw Error('VERSOES.md: a conta tem buraco');
await troca('scripts/build-preview.mjs',["'V-'+git('rev-list','--count','--first-parent',versionBase+'..HEAD')",`'TESTE V-${versoes[0]}'`],["badge.textContent='PRÉVIA · MOEDAS DE TESTE'","badge.className='tr-aviso';badge.textContent='TESTE · SLOT NA ROLETA · MOEDAS DE TESTE'"],["badge.style.cssText='position:fixed;bottom:0;left:0;right:0;background:#20152c;color:white;text-align:center;font:10px sans-serif;z-index:99999;pointer-events:none';",'']);
// Desempenho (V-107, publicada direto no site em 29/12): só as peças à vista ficam na fita, a tela não é medida a cada partícula, os sons se preparam nos intervalos e o saldo se atualiza uma vez por quadro.
// É código do jogo inteiro, não só do teste: por isso mora num arquivo de diferenças, aplicado por último e sem tolerância. Se a base mudar, a montagem para aqui.
execFileSync('patch',['-s','-p1','--fuzz=0','--no-backup-if-mismatch','-d',jogo,'-i',path.join(aqui,'desempenho.patch')],{stdio:'inherit'});
// Regras dos efeitos (dono, 29/12): o que não dizia nada, repetia outro ou apontava para o lugar errado sai daqui. Ver efeitos.mjs.
const toque=await readFile(path.join(jogo,'Fortune Circus.dc.html'),'utf8'),onda=toque.slice(toque.indexOf('  spinFx(late) {'),toque.indexOf('  /* ---------- luzes do cenário'));
if(!onda.includes('P.wave.animate'))throw Error('spinFx: não achei a onda da base');
await troca('Fortune Circus.dc.html',[onda,ONDA_DO_SPIN]);
for(const [arquivo,pares] of Object.entries(TROCAS))await troca(arquivo,...pares);
// King animado (dono, 30/12: "Sim, coloca o king animado no teste da roleta"): o desenho aprovado em peças, de testes/king-em-camadas. Uma folha de 144 KB no lugar das 12 imagens, que só baixam para quem escolhe o King de antes na aba Escolhas.
// O humor continua saindo de KingRico.dc.html; com o motor ligado (king-animado.mjs), ele repassa cada chamada e deixa o desenho por conta do canvas.
const camadas=path.join(aqui,'../king-em-camadas');
await cp(path.join(camadas,'king-camadas.mjs'),path.join(jogo,P,'king-camadas.mjs'));await cp(path.join(camadas,'king-atlas.webp'),path.join(jogo,cenas,'roda-king.webp'));
await writeFile(path.join(jogo,P,'king-pecas.mjs'),'export default '+await readFile(path.join(camadas,'king.json'),'utf8'));
// Rico Robot (dono, 01/01/2027: "ajuste isso e ponha ele no jogo"): o boneco de pelúcia dele em peças (arte/rico/pecas.py), movido por rico-robot.mjs. É ele quem abre; os dois King ficam na aba Escolhas.
for(const [de,para] of [['rico-robot.webp','roda-rico-robot.webp'],['rico-cristal.webp','roda-rico-cristal.webp'],['rico-volume.webp','roda-rico-volume.webp']])await cp(path.join(aqui,'arte/rico',de),path.join(jogo,cenas,para));
await writeFile(path.join(jogo,P,'rico-pecas.mjs'),'export default '+await readFile(path.join(aqui,'arte/rico/rico-robot.json'),'utf8'));
for(const f of ['KingRico.dc.html','King Rico.dc.html'])await troca(f,
 // Escondida, a imagem não baixa.
 ['<img data-f=','<img loading="lazy" data-f='],['img.decode?.().catch(() => {});',"if (document.documentElement.dataset.king === 'antes') img.decode?.().catch(() => {});"],
 ['this._api = { tom:','this._api = { motor: null, humor: () => this.mood(), tom:'],['reelStop: column => {','reelStop: column => {\n      this._api.motor?.reelStop(column);'],
 ['window.KingRico = this._api;',"window.KingRico = this._api; window.dispatchEvent(new Event('king-rico'));"],['play(m) {\n','play(m) {\n    this._api?.motor?.play(m);\n'],
 ["if (this._bis && now - this.mt >= 2500) this.play('idle');\n","if (this._bis && now - this.mt >= 2500) this.play('idle');\n    if (this._api.motor) { const m = this.mood(); if (stage.dataset.kingReaction !== m) stage.dataset.kingReaction = m; return this._api.motor.quadro(now); }\n"]);
await troca('ui/art-manifest.json',['    "assets/king-rico/violet-v4/blink.webp",','    "assets/scenes/roda-rico-robot.webp",\n    "assets/scenes/roda-rico-cristal.webp",\n    "assets/scenes/roda-rico-volume.webp",\n    "assets/scenes/roda-king.webp",\n    "assets/king-rico/violet-v4/blink.webp",']);
await troca('ui/loading.js',["  const art=JSON.parse(document.getElementById('kr-essential-art')?.textContent||'[]');\n",`  // Rico Robot, King animado ou o de antes (aba Escolhas): só as imagens do escolhido seguram a abertura. Com menos movimento ligado no aparelho, no lugar do King animado entra o de antes.
  const raiz=document.documentElement;let rei='rico',reiDesde=0;
  try{const q=localStorage.getItem('kingRico.teste.personagem');if(q==='antes'||q==='animado')rei=q;}catch{}
  if(rei==='animado'&&matchMedia('(prefers-reduced-motion: reduce)').matches)rei='antes';raiz.dataset.king=rei;
  // Esta regra entra já aqui: o estilo do jogo pode chegar depois do King, e as imagens do de antes, à vista, baixariam à toa.
  document.head.insertAdjacentHTML('beforeend','<style>:is([data-king=animado],[data-king=rico]) [data-king-player] [data-k=body]{display:none}</style>');
  const doOutro={rico:/\\/king-rico\\/violet-v4\\/|\\/roda-king\\b/,animado:/\\/king-rico\\/violet-v4\\/|\\/roda-rico-/,antes:/\\/roda-(king|rico)\\b/}[rei],art=JSON.parse(document.getElementById('kr-essential-art')?.textContent||'[]').filter(src=>!doOutro.test(src));
`],["    if(game==='circus'&&!mounted?.state?.ready)return;\n",`    if(game==='circus'&&!mounted?.state?.ready)return;
    // O King aparece junto com a tela: o animado já ligado, ou as imagens do de antes prontas. Em internet lenta ele chegava depois dela. A tela não espera por ele mais que quatro segundos.
    const poses=game==='circus'&&!window.KingRico?.motor&&[...document.querySelectorAll('[data-king-player] [data-f]')];
    if(poses&&!(poses.length&&poses.every(n=>n.complete))&&(reiDesde||=Date.now())+4000>Date.now())return;
`]);
// Os raios verde e azul saem da joia do cajado e da coroa, que nele se mexem.
await troca(P+'royal-beam.mjs',[' function spot(tone){\n',' function spot(tone){\n  const viva=globalThis.KingRico?.motor?.joia(tone);if(viva)return viva;\n']);
await troca(P+'test-picker.mjs',["  const item=([id,label,art])=>",`  const king=globalThis.KingRicoAnimado;
  if(king){
   const aviso=el('p',{className:'aviso',hidden:true});aviso.setAttribute('role','status');
   group('Personagem',3,...[['rico','Rico Robot'],['animado','King animado'],['antes','King de antes']].map(([id,nome])=>button(nome,king.qual()===id,async()=>{const texto=await king.escolhe(id);if(!texto)return close();aviso.textContent=texto;aviso.hidden=false;})));
   list.lastChild.append(aviso);
   if(king.qual()==='rico')group('Cores do Rico Robot (só para ver)',3,...[['Esmeralda','tap','verde'],['Escudo','tap','azul'],['Vilão','surprise','vermelho'],['Prêmio','cheer','dourado'],['Carimbo','happy','branco'],['Festa','dance','dourado']].map(([nome,humor,cor])=>button(nome,null,()=>{if(busy())return;close();king.mostra(humor,cor);})));
  }
  const item=([id,label,art])=>`]);
// Cada momento diz a cor: carimbo branco, escudo azul, joia verde, prêmio dourado.
await troca(P+'royal-ui.mjs',['fc._zoom?.trinca(depth);',"fc._zoom?.trinca(depth,passes.length?'branco':armor.length?'azul':s.ammo.length?'verde':'dourado');"]);
await troca(P+'royal-power.mjs',['fc._zoom?.poder(true);','fc._zoom?.poder(true,tone);']);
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
for(const pasta of [cenas,'assets/music/','assets/symbols/','assets/machine/'])for(const f of await readdir(path.join(site,pasta)))if(/^roda-.*\.(webp|mp3|svg)$/.test(f)){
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
 let para=de.replace(/(["'`(])\/(assets|ui|runtime|cloud|games)\//g,(_,q,d)=>q+volta+d+'/').replace(/(assets\/(?:scenes|music|symbols|machine)\/)(roda-[a-z-]+\.(?:webp|mp3|svg))/g,(tudo,p,n)=>selos[n]?p+selos[n]:tudo).replaceAll(folha,folhaNova);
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
const falta=await faltam(site);if(falta.length)throw Error('O site pede arquivo que não existe:\n'+falta.join('\n'));
console.log('Teste pronto em '+path.relative(raiz,site));
