import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile,access} from 'node:fs/promises';
import {spawnSync} from 'node:child_process';
import path from 'node:path';
test('production publishes only Circus and safe redirects for the old addresses',async()=>{
 const r=spawnSync(process.execPath,['scripts/build.mjs','--production'],{encoding:'utf8'});assert.equal(r.status,0,r.stderr);
 const routes=JSON.parse(await readFile('site/routes.json','utf8'));
 assert.deepEqual(routes.filter(r=>!r.archived).map(r=>r.path),['/circus']);
 for(const route of routes){const html=await readFile(path.join('dist',route.file),'utf8');
  if(route.archived){assert.match(html,/location.replace\("\/circus"/);assert.doesNotMatch(html,/data-game=|data-spin-btn|parkEntry/);continue;}
  await access(route.file);
  assert.match(html,new RegExp('content="'+route.game+'"'));assert.equal([...html.matchAll(/id="kr-boot-screen"/g)].length,1);
  assert.equal([...html.matchAll(/src="\.\/cloud\/client.js"/g)].length,1);
  for(const match of html.matchAll(/<(?:script|x-import)\b[^>]*\b(?:src|from)="(\.\/[^"?#]+)"/g))await access(path.join('dist',match[1]));
 }
 for(const file of ['runtime/three.module.js','runtime/three.core.js','assets/symbols/shield-defense-blue-cross-v1.webp','assets/tony/head.webp','assets/tucker/head.webp','assets/ray/head-v1.webp'])await access('dist/'+file);
 assert.equal(await readFile('dist/cloud/firebase-config.js','utf8'),await readFile('cloud/firebase-config.production.js','utf8'));
 for(const file of ['dist/ui/park/client.js','dist/cloud/client.js','dist/Fortune Circus.dc.html']) {
  assert.doesNotMatch(await readFile(file,'utf8'),/mobile-preview|mock-wallet|test-wallet|data-preview-preset|Trevos cheios|PRÉVIA · MOEDAS DE TESTE|testFill/,'Production must never include preview controls or local balance');
 }
 await assert.rejects(access('dist/prototypes/circus-preview/browser-wallet.mjs'));
 assert.doesNotMatch(await readFile('dist/ui/menu.js','utf8'),/KingRicoPreviewPicker|Prévia: escolher próximos giros/);
 assert.doesNotMatch(await readFile('dist/cloud/firebase-config.js','utf8'),/emulators|demo-king-rico/);
 const manifest=JSON.parse(await readFile('dist/manifest.webmanifest','utf8'));assert.equal(manifest.start_url.split('?')[0],'/circus');for(const icon of manifest.icons)await access(path.join('dist',icon.src));
 assert.deepEqual(manifest.icons.map(icon=>icon.purpose),['any','any','maskable'],'A capa do celular usa o ícone inteiro; o recorte redondo tem arquivo próprio');
 for(const [,src] of (await readFile('dist/Fortune Circus.dc.html','utf8')).matchAll(/<link rel="(?:icon|apple-touch-icon)"[^>]*href="([^"]+)"/g))await access(path.join('dist',src));
 const hosting=JSON.parse(await readFile('firebase.json','utf8')).hosting;
 for(const route of routes)assert.ok(hosting.rewrites.some(r=>r.source===route.path&&r.destination===(route.game==='circus'?'/portrait.html':'/'+route.file)));
 const portrait=await readFile('dist/portrait.html','utf8');
 assert.match(portrait,/Fortune%20Circus.dc.html/);
 assert.doesNotMatch(portrait,/Prévia|Preview/);
 // O que é antigo fica em HISTORICO-NAO-USAR/ e não pode voltar ao site.
 for(const file of ['HISTORICO-NAO-USAR','ui/park/factory-three.js','ui/park/home.js','penalty3d.js','bounce3d.js','games','king-rico-2d','assets/king-rico/fw6','assets/models'])await assert.rejects(access('dist/'+file),file);
});
