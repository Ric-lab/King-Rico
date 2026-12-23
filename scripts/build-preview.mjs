// Rebuild the visual preview entirely from this checkout; no Firebase connection.
import {readFile,writeFile,mkdir,readdir,cp} from 'node:fs/promises';
import {createHash} from 'node:crypto';
import {execFileSync} from 'node:child_process';
import path from 'node:path';
import {build,transform} from 'esbuild';
import {relocatePreview} from './preview-base.mjs';
const root=path.resolve(import.meta.dirname,'..');process.chdir(root);
execFileSync(process.execPath,['scripts/build.mjs','--emulator','--preview'],{stdio:'inherit'});
await mkdir('work',{recursive:true});
const native=await readFile('ui/park/index.js','utf8');
const imports=[...native.matchAll(/^import .*;$/gm)].map(m=>m[0].replace(/from '([^']+)'/,(_,p)=>'from '+JSON.stringify(path.resolve('ui/park',p))));
// Count commits on the preview branch only. Rebuilding a SHA keeps its version.
const versionBase='1786cd42968b20c1ee94bdb5ea774ef154661d63';
const git=(...args)=>execFileSync('git',args,{encoding:'utf8'}).trim();
const version='V-'+git('rev-list','--count','--first-parent',versionBase+'..HEAD');
console.log('Prévia '+version);
if(process.env.GITHUB_STEP_SUMMARY)await writeFile(process.env.GITHUB_STEP_SUMMARY,'\nPrévia **'+version+'**\n',{flag:'a'});
const prefix='window.KingRicoPreviewVersion='+JSON.stringify(version)+';\n'+await readFile('prototypes/circus-preview/wallet-client.js','utf8');
let body=native.slice(native.indexOf('function toast('));
body=body.replace('function boot(){',`call({action:'state'}).then(r=>readyResolve(r.player)).catch(e=>{Cloud.error(e);readyResolve(null);});\nfunction boot(){const badge=document.createElement('span');badge.textContent='PRÉVIA · MOEDAS DE TESTE';badge.style.cssText='position:fixed;bottom:0;left:0;right:0;background:#20152c;color:white;text-align:center;font:10px sans-serif;z-index:99999;pointer-events:none';document.body.append(badge);`);
await writeFile('work/preview-entry.mjs',`import '../prototypes/circus-preview/browser-wallet.mjs';\n${imports.join('\n')}\n${prefix}\nObject.defineProperty(Cloud,'park',{get:()=>state});\nconst game=document.querySelector('meta[name="king-rico-game"]')?.content;Cloud.parkMode=['clown','penalty','flying','fingo','bounce'].includes(game);\n${body}`);
// CSS-only pushes skip the browser suite, so a syntax slip must stop the build here.
const royalCss=await transform(await readFile('prototypes/circus-preview/royal.css','utf8'),{loader:'css',sourcefile:'royal.css'});
if(royalCss.warnings.length)throw Error('royal.css: '+royalCss.warnings.map(w=>`linha ${w.location?.line}: ${w.text}`).join(' · '));
await build({entryPoints:['work/preview-entry.mjs'],outfile:'dist/cloud/client.js',bundle:true,format:'iife',minify:true,loader:{'.css':'text'},alias:{'node:crypto':path.join(root,'prototypes/circus-preview/crypto-browser.mjs')}});
await writeFile('dist/cloud/firebase-config.js','window.KING_RICO_FIREBASE={enabled:false};\n');
// Share fullscreen behavior; preview still never installs/registers a worker.
const appShell='window.KING_RICO_PREVIEW_APP=true;\n'+await readFile('ui/app-shell.js','utf8');
await writeFile('dist/ui/app-shell.js',appShell);
const appShellRevision=createHash('sha256').update(appShell).digest('hex').slice(0,12);
// The preview client above already includes the native park UI. Loading the
// production bundle too creates competing controllers, duplicate charge animations and
// bonus handlers that call unavailable production wallet methods.
for(const name of await readdir('dist'))if(name.endsWith('.html')){
 const file=path.join('dist',name),html=await readFile(file,'utf8');
 let updated=html.replace(/<script\b[^>]*\bsrc=["'][^"']*ui\/park\/client\.js(?:\?[^"']*)?["'][^>]*>\s*<\/script>/g,'');
 updated=updated.replace('src="/ui/app-shell.js"',`src="/ui/app-shell.js?v=${appShellRevision}"`);
 // Pages may cache scripts and styles for minutes; tie changed preview assets to their bytes.
 for(const [,url] of updated.matchAll(/(?:src|from|href)="(\.\/[^"?]+\.(?:js|css))"/g)){
  const revision=createHash('sha256').update(await readFile(path.join('dist',url))).digest('hex').slice(0,12);
  updated=updated.replaceAll('="'+url+'"','="'+url+'?v='+revision+'"');
 }
 await writeFile(file,updated);
}

const routes=JSON.parse(await readFile('site/routes.json','utf8'));
const portrait=await readFile('prototypes/circus-preview/portrait.html','utf8');
// Resolve clean routes in a plain static server, including navigation between games.
for(const route of [...routes,{path:'/home',file:'Fortune Circus.dc.html'}]){
 const dir=path.join('dist',route.path.slice(1));await mkdir(dir,{recursive:true});
 await writeFile(path.join(dir,'index.html'),route.file==='Fortune Circus.dc.html'?portrait:'<script>location.replace('+JSON.stringify('/'+encodeURIComponent(route.file))+'+location.search+location.hash)</script>');
}
// Link ÚNICO de teste do dono: /Preview (sempre o Circus, sempre a versão mais nova, sem ?v=).
await mkdir('dist/Preview',{recursive:true});
await writeFile('dist/Preview/index.html',portrait);
await mkdir('dist/todo',{recursive:true});
await writeFile('dist/todo/index.html',await readFile('site/todo/index.html','utf8'));
await writeFile('dist/todo/todo.json',await readFile('docs/todo.json','utf8'));
await cp('site/chat','dist/chat',{recursive:true});
// Standalone source-preserving pose editor; preview only, no game code or production build change.
execFileSync('python3',['scripts/characters/package-king-rico-2d.py','--output','dist/king-rico-2d/index.html'],{stdio:'inherit'});
execFileSync('python3',['scripts/characters/package-king-rico-face.py','--output','dist/king-rico-2d/rosto/index.html'],{stdio:'inherit'});
await cp('antigravity-edition','dist/Axo-Treasure',{recursive:true});
const previewBase=process.argv.find(a=>a.startsWith('--base='))?.slice(7)||'';
await relocatePreview('dist',previewBase);
// Preview app installs always launch /Preview/ (latest cascade mode + cache-busting).
const manifestFile='dist/manifest.webmanifest';
const manifest=JSON.parse(await readFile(manifestFile,'utf8'));
const basePrefix=previewBase.replace(/\/$/,'');
manifest.start_url=`${basePrefix}/Preview/?source=app`;
manifest.id=`${basePrefix}/Preview/`;
manifest.scope=`${basePrefix}/`;
await writeFile(manifestFile,JSON.stringify(manifest,null,2)+'\n');
console.log('Local preview ready in dist/; use a static server on port 4178.');
