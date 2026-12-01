const {test}=require('node:test');
const assert=require('node:assert/strict');
const vm=require('node:vm');
const fs=require('node:fs');
function shell({android=true,mode='browser',reject=false,preview=false}={}){
 const events=new Map(),media=new Map(),globalEvents=new Map();let requests=[];
 const document={fullscreenEnabled:true,fullscreenElement:null,documentElement:{requestFullscreen(options){requests.push(options);if(reject)return Promise.reject(Error('denied'));document.fullscreenElement={};return Promise.resolve();}},addEventListener:(k,f)=>events.set(k,f),removeEventListener:(k,f)=>{if(events.get(k)===f)events.delete(k);},exitFullscreen:async()=>{document.fullscreenElement=null;}};
 const ctx={document,window:{KING_RICO_PREVIEW_APP:preview},navigator:{userAgent:android?'Android Chrome':'Desktop Chrome',maxTouchPoints:android?5:0,serviceWorker:{register:async()=>({})}},matchMedia:q=>{const v={matches:q===`(display-mode: ${mode})`,addEventListener:()=>{}};media.set(q,v);return v;},addEventListener:(k,f)=>globalEvents.set(k,f)};
 vm.runInNewContext(fs.readFileSync('ui/app-shell.js','utf8'),ctx);
 return {app:ctx.window.KingRicoApp,document,requests,events,globalEvents,media,click:(inside=true,trusted=true,chrome=false)=>events.get('click')?.({isTrusted:trusted,target:{closest:selector=>selector.startsWith('.park-circus-stage')?(inside?{}:null):(chrome?{}:null)}})};
}
test('installed app requests fullscreen and retains standalone fallback',()=>{
 const m=JSON.parse(fs.readFileSync('manifest.webmanifest'));assert.equal(m.display,'fullscreen');assert.deepEqual(m.display_override,['fullscreen','standalone']);
 assert.equal(shell({mode:'fullscreen'}).app.snapshot().installed,true);
 const web=shell();web.document.fullscreenElement={};assert.equal(web.app.snapshot().installed,false);
});
test('Android requires a real game click; login/menu and synthetic clicks do not consume the attempt',async()=>{
 const s=shell();s.click(false);s.click(true,false);s.click(true,true,true);assert.equal(s.requests.length,0);s.click();await Promise.resolve();
 assert.equal(s.requests.length,1);assert.equal(s.requests[0].navigationUI,'hide');
 await s.app.toggleFullscreen();s.click();assert.equal(s.requests.length,1);assert.equal(s.document.fullscreenElement,null);
 assert.equal(shell({android:false}).events.has('click'),false);
});
test('old standalone apps can enter fullscreen, manifest fullscreen needs no gesture',async()=>{
 const old=shell({mode:'standalone'});assert.equal(old.app.snapshot().installed,true);await old.app.toggleFullscreen();assert.equal(old.requests.length,1);old.media.get('(display-mode: standalone)').matches=false;assert.equal(old.app.snapshot().installed,true);
 const full=shell({mode:'fullscreen'});assert.equal(full.events.has('click'),false);assert.equal(full.app.snapshot().displayFullscreen,true);
});
test('rejection does not loop, throw, or remove the explicit retry control',async()=>{
 const s=shell({reject:true});s.click();await new Promise(r=>setImmediate(r));s.click();assert.equal(s.requests.length,1);
 assert.match(await s.app.toggleFullscreen(),/Não foi possível/);assert.equal(s.requests.length,2);
});

test('preview keeps fullscreen but disables installation',async()=>{
 const s=shell({preview:true});assert.equal(s.app.snapshot().canInstall,false);assert.equal(s.globalEvents.has('load'),false);s.click();assert.equal(s.requests.length,1);assert.match(await s.app.install(),/jogo oficial/);
});
