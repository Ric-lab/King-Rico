import { mkdir, readFile, writeFile, copyFile, cp, rm } from 'node:fs/promises';
import { createHash } from 'node:crypto';
import path from 'node:path';
import vm from 'node:vm';
import {previewAsset} from './preview-assets.mjs';
import { build } from 'esbuild';

const root = path.resolve(import.meta.dirname, '..');
process.chdir(root);
const emulator = process.argv.includes('--emulator');
const production = process.argv.includes('--production');
if (emulator && production) throw new Error('Choose production or emulator build');
const destination = path.join(root, 'dist');
const routes = JSON.parse(await readFile('site/routes.json','utf8'));
const artManifest=JSON.parse(await readFile('ui/art-manifest.json','utf8'));
await rm(destination, { recursive:true, force:true });
await mkdir(destination, {recursive:true});
await mkdir('runtime',{recursive:true});
const runtime = await readFile('support.js','utf8');
const packages = {
  'react.js':['REACT','react/umd/react.production.min.js'],
  'react-dom.js':['REACT_DOM','react-dom/umd/react-dom.production.min.js'],
  'babel.js':['BABEL','@babel/standalone/babel.min.js']
};
const tags=[];
for (const [name,[key,relative]] of Object.entries(packages)) {
  const data=await readFile(`node_modules/${relative}`);
  const expected=runtime.match(new RegExp(`var ${key}_SRI = "([^"]+)"`))?.[1];
  const actual='sha384-'+createHash('sha384').update(data).digest('base64');
  if (!expected || actual!==expected) throw new Error(`Repository SRI mismatch for ${name}`);
  await writeFile(`runtime/${name}`,data);
  tags.push(`<script defer src="./runtime/${name}" integrity="${expected}" crossorigin="anonymous"></script>`);
}
await build({entryPoints:['cloud/client-src.js'],outfile:'cloud/client.js',bundle:true,format:'iife',target:'es2022',minify:true});
await build({entryPoints:['cloud/fingo-card.cjs'],outfile:'runtime/fingo-card.js',bundle:true,format:'iife',globalName:'KingRicoFingoCard',target:'es2022',minify:true});
await build({entryPoints:['games/fingo/playback.cjs'],outfile:'runtime/fingo-physics.js',bundle:true,format:'iife',globalName:'KingRicoFingoPhysics',target:'es2022',minify:true});
await build({entryPoints:['games/fingo/layout.cjs'],outfile:'runtime/fingo-layout.js',bundle:true,format:'iife',globalName:'KingRicoFingoLayout',target:'es2022',minify:true});
// Pin the Fingo physics/renderer in the lockfile and serve them with the game.
for(const [source,name] of [['matter-js/build/matter.min.js','matter.min.js'],['three/build/three.module.js','three.module.js'],['three/build/three.core.js','three.core.js'],['matter-js/LICENSE','matter.LICENSE'],['three/LICENSE','three.LICENSE']])
  await copyFile('node_modules/'+source,'runtime/'+name);
let config;
if(emulator) config='window.KING_RICO_FIREBASE = '+JSON.stringify({enabled:true,
  firebase:{apiKey:'demo-key',authDomain:'demo-king-rico.firebaseapp.com',projectId:'demo-king-rico',appId:'demo-app'},
  emulators:{host:'127.0.0.1'}})+';\n';
else {
  const files=production ? ['cloud/firebase-config.production.js'] :
    ['cloud/firebase-config.js','cloud/firebase-config.production.js','cloud/firebase-config.example.js'];
  for (const file of files) {
    try { config=await readFile(file,'utf8'); break; }
    catch(error) { if(error.code!=='ENOENT') throw error; }
  }
  if (!config) throw new Error('Firebase Web configuration is missing');
  // A production build must never carry emulator routing.
  const sandbox={window:{}};vm.runInNewContext(config,sandbox,{timeout:1000});
  const settings=sandbox.window.KING_RICO_FIREBASE;
  if(!settings || typeof settings.enabled !== 'boolean') throw new Error('Invalid Firebase web configuration');
  if(settings.emulators) throw new Error('Remove emulator configuration before a production build');
  if(production && (!settings.enabled || settings.firebase?.projectId!=='king-rico'))
    throw new Error('Production deployment must target the enabled king-rico project');
  if(settings.enabled && ['apiKey','authDomain','projectId','appId'].some(key=>!settings.firebase?.[key]))
    throw new Error('Complete the public Firebase web configuration before enabling cloud mode');
}
await mkdir(path.join(destination,'cloud'),{recursive:true});
await writeFile(path.join(destination,'cloud/firebase-config.js'),config);
// Keep source-page development usable; the real config is a local ignored file.
try { await readFile('cloud/firebase-config.js'); }
catch(error) {
  if(error.code!=='ENOENT') throw error;
  if(emulator) await copyFile('cloud/firebase-config.example.js','cloud/firebase-config.js');
  else await writeFile('cloud/firebase-config.js',config);
}
await copyFile('cloud/client.js',path.join(destination,'cloud/client.js'));
await cp('runtime',path.join(destination,'runtime'),{recursive:true});
await cp('ui',path.join(destination,'ui'),{recursive:true});
// Park guardado fora da prévia. Restaurar: branch arquivo/parque-web-v40.
if(!process.argv.includes('--preview')) {
  await import('../prototypes/circus-preview/factory-assets.mjs');
  await build({entryPoints:['prototypes/circus-preview/factory-three.mjs'],outfile:'dist/ui/park/factory-three.js',bundle:true,format:'esm',target:'es2022',minify:true,plugins:[{name:'factory-shared-three',setup(b){b.onResolve({filter:/^three$/},()=>({path:'../../runtime/three.module.js',external:true}));}}]});
  const spinStyle='dist/ui/park/spin-v7.css';
  await writeFile(spinStyle,await readFile(spinStyle,'utf8')+'\n'+await readFile('prototypes/circus-preview/destinations.css','utf8'));
}
if(!process.argv.includes('--preview')) {
  const portrait=(await readFile('prototypes/circus-preview/portrait.html','utf8'))
    .replace(' · Prévia','').replace(/^if.*Preview.*$/m,'');
  await writeFile(path.join(destination,'portrait.html'),portrait);
}
if(production) {
  const menuFile=path.join(destination,'ui/menu.js');
  const menu=(await readFile(menuFile,'utf8')).replace(/^\s*window\.KingRicoPreviewPicker && h\('button'.*\n/m,'');
  if(menu.includes('KingRicoPreviewPicker')) throw new Error('Preview selector must not ship in production');
  await writeFile(menuFile,menu);
}
await build({entryPoints:['games/villain-dice/scene.js'],outfile:path.join(destination,'ui/park/villain-dice-three.js'),bundle:true,format:'esm',target:'es2022',minify:true,plugins:[{name:'dice-shared-three',setup(b){b.onResolve({filter:/^three$/},()=>({path:'../../runtime/three.module.js',external:true}));}}]});
await build({entryPoints:['ui/park/index.js'],outfile:path.join(destination,'ui/park/client.js'),bundle:true,format:'iife',target:'es2022',minify:true});
await build({entryPoints:['ui/park/home.js'],outfile:path.join(destination,'ui/park/home.js'),bundle:true,format:'iife',target:'es2022',minify:true});
// The DC loader has no CommonJS dependency resolver; bundle the preview's shared components.
await build({entryPoints:['ui/bridge-game.js'],outfile:path.join(destination,'ui/bridge-game.js'),bundle:true,format:'cjs',target:'es2022',minify:true});
const preview=process.argv.includes('--preview') && emulator;
await cp('assets',path.join(destination,'assets'),{recursive:true,filter:src=>{
  const file=path.relative(root,src).split(path.sep).join('/');
  if(['assets/king-rico/model-sheet','assets/symbols/drafts'].includes(file))return false;
  return !preview || previewAsset(file);
}});
await mkdir(path.join(destination,'games/race'),{recursive:true});
await copyFile('games/race/style.css',path.join(destination,'games/race/style.css'));
await build({entryPoints:['games/race/game.js'],outfile:path.join(destination,'games/race/game.js'),bundle:true,format:'esm',target:'es2022',minify:true,plugins:[{name:'shared-three',setup(b){b.onResolve({filter:/^three$/},()=>({path:'three',external:true}));}}]});
await build({entryPoints:['games/race/physics-worker.js'],outfile:path.join(destination,'games/race/physics-worker.js'),bundle:true,format:'esm',target:'es2022',minify:true,plugins:[{name:'cannon-browser',setup(b){b.onResolve({filter:/^cannon-es$/},()=>({path:path.join(root,'node_modules/cannon-es/dist/cannon-es.js')}));}}]});
await mkdir(path.join(destination,'games/claw'),{recursive:true});
await copyFile('games/claw/style.css',path.join(destination,'games/claw/style.css'));
await build({entryPoints:['games/claw/game.js'],outfile:path.join(destination,'games/claw/game.js'),bundle:true,format:'esm',target:'es2022',minify:true,plugins:[{name:'shared-three',setup(b){b.onResolve({filter:/^three$/},()=>({path:'three',external:true}));}}]});
await mkdir(path.join(destination,'games/fortune21'),{recursive:true});
await copyFile('games/fortune21/style.css',path.join(destination,'games/fortune21/style.css'));
await build({entryPoints:['games/fortune21/game.js'],outfile:path.join(destination,'games/fortune21/game.js'),bundle:true,format:'esm',target:'es2022',minify:true});
for(const file of ['support.js','penalty3d.js','clownball.js','bounce3d.js','KingRico.dc.html','King Rico.dc.html','index.html','version.json','manifest.webmanifest','sw.js'])
  await copyFile(file,path.join(destination,file));
// The authoring tool can regenerate a packed game.html. Hosting always loads the
// current source game so that Firebase login and wallet adapters remain active.
await writeFile(path.join(destination,'game.html'),`<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><title>Fortune Circus</title>
<script>location.replace("/circus"+location.search+location.hash);</script>
</head><body><a href="/circus">Abrir Fortune Circus</a></body></html>\n`);
const loadingMarkup=await readFile('ui/loading.html','utf8');
const loadingStyles=await readFile('ui/loading.css','utf8');
const loadingPreview=(await readFile('assets/brand/loading-king-rico-preview.webp')).toString('base64');
for(const {file,game,title,archived} of routes) {
  if(archived){await writeFile(path.join(destination,file),'<!doctype html><meta charset="utf-8"><script>location.replace("/circus"+location.search+location.hash)</script><a href="/circus">Fortune Circus</a>');continue;}

  const source=(await readFile(file,'utf8')).replace(/<script\b[^>]*src=["']\.\/cloud\/(?:firebase-config|client)\.js["'][^>]*>\s*<\/script>\s*/g,'');
  if (!source.includes('<head>')) throw new Error(`Missing HTML head in ${file}`);
  const cloudTags='<script defer src="./cloud/firebase-config.js"></script>\n<script defer src="./cloud/client.js"></script>';
  // Content-version stylesheet URLs so a cached old theme cannot override a new release.
  const bannerTags='<link rel="stylesheet" href="./ui/banner.css">\n<script defer src="./ui/banner.js"></script>\n<script defer src="./ui/interface.js"></script>\n<script defer src="./ui/wallet.js"></script>';
  const appTags=`<title>${title}</title>
<style>x-dc{display:none!important}</style>
<meta name="king-rico-game" content="${game}">
<meta name="theme-color" content="#250626">
<meta name="application-name" content="Fortune Circus">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-title" content="Fortune Circus">
<meta name="apple-mobile-web-app-status-bar-style" content="black-translucent">
<link rel="manifest" href="/manifest.webmanifest">
<link rel="icon" type="image/png" href="/assets/app/icon-v2-192.png">
<link rel="apple-touch-icon" href="/assets/app/apple-touch-icon-v2.png">
<link rel="preload" as="image" href="/assets/brand/loading-king-rico.webp" fetchpriority="high">
<style data-kr-loading-style>${loadingStyles}
.kr-boot-scene{background-image:url('data:image/webp;base64,${loadingPreview}');background-size:cover;background-position:center}
</style>
<script defer src="./ui/loading.js"></script>
<script defer src="/ui/app-shell.js"></script>`;
  const parkTags=['home','circus','clown','penalty','flying','fingo','bounce'].includes(game)?'<link rel="stylesheet" href="./ui/park/park.css"><link rel="stylesheet" href="./ui/park/daily-reward.css"><link rel="stylesheet" href="./ui/park/bigwin-flight.css"><script defer src="./ui/park/client.js"></script>':'';
  const cabinetTag=['home','circus'].includes(game)?'<link rel="stylesheet" href="./ui/park/cabinet.css">':'';
  // support.js only transforms JSX/TSX imports. Plain JS routes need no compiler.
  const routeTags=/\.[jt]sx\b/i.test(source)?tags:tags.filter(tag=>!tag.includes('/runtime/babel.js'));
  let html=source.replace(/<title>[^<]*<\/title>/g,'').replace('<head>','<head>\n'+appTags+'\n'+bannerTags+'\n'+routeTags.join('\n')+'\n'+cloudTags+'\n'+parkTags+'\n'+cabinetTag);
  if(['home','circus'].includes(game))html=html.replace('<head>','<head>\n<script defer src="./runtime/fingo-layout.js"></script>');
  // The illustrated loading screen can paint while the large runtime downloads.
  // Deferred scripts retain their document order: React/Babel, cloud, then DC support.
  html=html.replace('<script src="./support.js">','<script defer src="./support.js">')
    .replace('<script src="./runtime/matter.min.js">','<script defer src="./runtime/matter.min.js">')
    .replace(/<body\b[^>]*>/,match=>match+'\n'+loadingMarkup);
  // Only navigation links change; DC component imports retain their source filenames.
  html=html.replace(/href="([^"?#]+)([?#][^"]*)?"/g,(match,target,suffix='')=>{
    const route=routes.find(entry=>entry.file===decodeURI(target.replace(/^\.\//,'')));
    return route ? `href="${route.path}${suffix}"` : match;
  });
  const styles=[...html.matchAll(/href="(\.\/[^"?]+\.css)"/g)];
  for(const [,href] of styles){
    const bytes=await readFile(path.join(destination,href));
    const revision=createHash('sha256').update(bytes).digest('hex').slice(0,12);
    html=html.replaceAll(`href="${href}"`,`href="${href}?v=${revision}"`);
  }
  // Existing installations may still have the old board art cached for an hour.
  // Couple each Fingo image URL to its bytes so a new page cannot mix releases.
  if(game==='fingo') {
    const images=[...new Set([...html.matchAll(/assets\/fingo\/[\w.-]+\.(?:webp|png)/g)].map(m=>m[0]))];
    for(const image of images) {
      const revision=createHash('sha256').update(await readFile(path.join(destination,image))).digest('hex').slice(0,12);
      html=html.replaceAll(image,`${image}?v=${revision}`);
    }
    const wild=(await readFile('assets/symbols/sym-wild-s.webp')).toString('base64');
    html=html.replace('data-fingo-free-icon="" src="assets/symbols/sym-wild-s.webp"',`data-fingo-free-icon="" src="data:image/webp;base64,${wild}"`);
  }
  const art=[...new Set([...(artManifest.common||[]),...(artManifest[game]||[]),...(game==='circus'?artManifest.home:[])])];
  for(const asset of art)await accessAsset(asset);
  const urls=await Promise.all(art.map(async asset=>game==='fingo'&&asset.startsWith('assets/fingo/')?asset+'?v='+createHash('sha256').update(await readFile(asset)).digest('hex').slice(0,12):asset));
  html=html.replace('<head>','<head>\n<script id="kr-essential-art" type="application/json">'+JSON.stringify(urls)+'</script>');
  await writeFile(path.join(destination,file),html);
}
async function accessAsset(asset){await readFile(path.join(destination,asset.split('?')[0]));}
console.log(`Built ${emulator?'local emulator':'production'} web app in dist/`);
