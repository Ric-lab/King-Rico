import test from 'node:test';
import assert from 'node:assert/strict';
import {readFile,access} from 'node:fs/promises';
import {spawnSync} from 'node:child_process';
import path from 'node:path';
test('production publishes Circus, the controller Penalty route and safe archive redirects',async()=>{
 const r=spawnSync(process.execPath,['scripts/build.mjs','--production'],{encoding:'utf8'});assert.equal(r.status,0,r.stderr);
 const routes=JSON.parse(await readFile('site/routes.json','utf8'));
 assert.deepEqual(routes.filter(r=>!r.archived).map(r=>r.path),['/circus','/penalty']);
 for(const route of routes){const html=await readFile(path.join('dist',route.file),'utf8');await access(route.file);
  if(route.archived){assert.match(html,/location.replace\("\/circus"/);assert.doesNotMatch(html,/data-game=|data-spin-btn|parkEntry/);continue;}
  assert.match(html,new RegExp('content="'+route.game+'"'));assert.equal([...html.matchAll(/id="kr-boot-screen"/g)].length,1);
  assert.equal([...html.matchAll(/src="\.\/cloud\/client.js"/g)].length,1);
  for(const match of html.matchAll(/<(?:script|x-import)\b[^>]*\b(?:src|from)="(\.\/[^"?#]+)"/g))await access(path.join('dist',match[1]));
 }
 for(const file of ['runtime/three.module.js','runtime/three.core.js','assets/symbols/sym-scepter.png','ui/park/controller-reserved.svg','assets/symbols/shield-defense-rainbow-gold-v1.webp','assets/tony/head.webp','assets/tucker/head.webp','assets/ray/head-v1.webp'])await access('dist/'+file);
 assert.equal(await readFile('dist/cloud/firebase-config.js','utf8'),await readFile('cloud/firebase-config.production.js','utf8'));
 for(const file of ['dist/ui/park/client.js','dist/cloud/client.js','dist/Fortune Circus.dc.html']) {
  assert.doesNotMatch(await readFile(file,'utf8'),/mobile-preview|mock-wallet|test-wallet|data-preview-preset|Trevos cheios|PRÉVIA · MOEDAS DE TESTE|testFill/,'Production must never include preview controls or local balance');
 }
 await assert.rejects(access('dist/prototypes/circus-preview/browser-wallet.mjs'));
 assert.doesNotMatch(await readFile('dist/ui/menu.js','utf8'),/KingRicoPreviewPicker|Prévia: escolher próximos giros/);
 assert.doesNotMatch(await readFile('dist/cloud/firebase-config.js','utf8'),/emulators|demo-king-rico/);
 const manifest=JSON.parse(await readFile('dist/manifest.webmanifest','utf8'));assert.equal(manifest.start_url.split('?')[0],'/circus');for(const icon of manifest.icons)await access(path.join('dist',icon.src));
 const hosting=JSON.parse(await readFile('firebase.json','utf8')).hosting;
 for(const route of routes)assert.ok(hosting.rewrites.some(r=>r.source===route.path&&r.destination===(route.game==='circus'?'/portrait.html':'/'+route.file)));
 const portrait=await readFile('dist/portrait.html','utf8');
 assert.match(portrait,/Fortune%20Circus.dc.html/);
 assert.doesNotMatch(portrait,/Prévia|Preview/);
 for(const file of ['factory-three.js','forge-kit.glb'])await access('dist/ui/park/'+file);
 // Archived game art/models and their original sources remain available for recovery.
 for(const file of ['Fortune Fingo.dc.html','Fortune Penalty.dc.html','Fortune Flying Clown.dc.html','Fortune Bounce.dc.html'])await access(file);
 for(const file of ['assets/fingo/bet-panel.webp','assets/models/happeach-toy.glb','assets/models/king-rico-toy.glb','penalty3d.js','bounce3d.js'])await access('dist/'+file);
});
