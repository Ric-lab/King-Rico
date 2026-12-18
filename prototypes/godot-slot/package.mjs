import {mkdir,readFile,writeFile,copyFile} from 'node:fs/promises';
import {execFileSync} from 'node:child_process';
const dir='prototypes/godot-slot', out='dist/Godot';
await mkdir(out,{recursive:true});
for(const suffix of ['js','wasm','audio.worklet.js','audio.position.worklet.js']){
 const bytes=execFileSync('unzip',['-p',dir+'/web/web_nothreads_release.zip','godot.'+suffix],{maxBuffer:50000000});
 await writeFile(out+'/index.'+suffix,bytes);
}
for(const file of ['index.pck','LICENSE.txt'])await copyFile(dir+'/web/'+file,out+'/'+file);
await copyFile(dir+'/bridge.js',out+'/bridge.js');
const client=await readFile('dist/cloud/client.js','utf8');
const key='kingRico.parque.mobile-preview.v1';
if(!client.includes(key))throw Error('Godot wallet isolation');
await writeFile(out+'/wallet.js',client.replaceAll(key,'kingRico.parque.godot.v1').replace('MOEDAS DE TESTE','GODOT · MOEDAS DE TESTE'));
let html=await readFile('dist/Fortune Circus.dc.html','utf8');
function patch(from,to){
 if(!html.includes(from))throw Error('Godot bridge: '+from);
 html=html.replace(from,to);
}
patch('<head>','<head><base href="../"><script defer src="./Godot/index.js"></script><script defer src="./Godot/bridge.js"></script>');
patch('./cloud/client.js','./Godot/wallet.js');
patch('reelsHalt() {','reelsHalt() { window.ricoStop?.();');
patch('const elapsed = this.now() - R.t0','if(window.ricoRun?.(this,R))return; const elapsed = this.now() - R.t0');
patch('if(container&&window.KingRicoReelTape){','if(container&&window.KingRicoReelTape&&this.state.feature){');
await writeFile(out+'/index.html',html);
