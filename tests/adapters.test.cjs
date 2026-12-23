const test=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const path=require('node:path');
function component(file,cloud,random=Math.random){
 const source=fs.readFileSync(path.join(__dirname,'..',file),'utf8');
 const script=source.match(/<script[^>]*data-dc-script[^>]*>([\s\S]*?)<\/script>/)[1];
 const frames=[],timers=[],cancelled=new Set();let now=100,frameId=0;
 class Base{
  constructor(){this.props={startingBalance:1000,defaultBet:10};}
  setState(update,callback){this.state={...this.state,...(typeof update==='function'?update(this.state):update)};callback?.();}
 }
 const context={DCLogic:Base,React:{createRef:()=>({current:null})},Image:class {},window:{KingRicoCloud:cloud},navigator:{},
  Math:Object.assign(Object.create(Math),{random}),console,Date,crypto:require('node:crypto'),performance:{now:()=>now},
  requestAnimationFrame:fn=>{const id=++frameId;frames.push({id,fn});return id;},cancelAnimationFrame:id=>cancelled.add(id),
  setTimeout:(fn,ms)=>(timers.push({fn,ms}),timers.length),clearTimeout:()=>{},setInterval:()=>0,clearInterval:()=>{}};
 const Class=vm.runInNewContext(script+'\nComponent;',context),instance=new Class();
 return {instance,context,frame:(at=10000)=>{now=at;while(frames.length){const f=frames.shift();if(!cancelled.has(f.id)){f.fn();break;}}},timers:()=>{let count=0;while(timers.length && ++count<1000)timers.shift().fn();assert.ok(count<1000);},settle:()=>{
   let count=0;
   while((timers.length||frames.length)&&++count<1000){
     while(timers.length)timers.shift().fn();
     now+=500;
     if(frames.length){const f=frames.shift();if(!cancelled.has(f.id))f.fn();}
   }
   assert.ok(count<1000,'Animation did not settle');
 }};
}


test('Circus uses the committed grid and debit even when local balance differs',async()=>{
 const outcome={grid:[1,2,3,4,5,6,7,8,0],res:{win:0,cells:[],lines:[],full:false,peach:[]},feature:null};
 let request,payout;
 const cloud={enabled:true,spin:async(...args)=>(request=args,{balanceBefore:500,balanceDebited:490,outcome}),settings:()=>{},error:()=>{throw Error('Unexpected error');}};
 const {instance:g}=component('Fortune Circus.dc.html',cloud,()=>{throw Error('Client randomness must not choose the grid');});
 g.state.balance=1000;g.spinFx=()=>{};g.danceClear=()=>{};g.startWhirr=()=>{};g.sfxWhoosh=()=>{};
 g.reelsStart=()=>{};g.later=fn=>{payout=fn;};
 g.reelStop=(i,time,options)=>{options.onTile();options.onDone();};g.stopWhirr=()=>{};
 g.payout=res=>assert.equal(res,outcome.res);
 await g.doSpin();assert.deepEqual(request,['circus',10]);
 assert.equal(g.state.balance,490);assert.deepEqual(Array.from(g.state.grid),outcome.grid);
 payout();
});
test('Circus refuses offline spins without drawing locally or debiting coins',async()=>{
 let errors=0;
 const cloud={enabled:true,spin:async()=>{throw Error('network');},error:()=>errors++};
 const {instance:g}=component('Fortune Circus.dc.html',cloud,()=>{throw Error('No local fallback');});
 g.state.balance=1000;await g.doSpin();
 assert.equal(g.state.balance,1000);assert.equal(g.state.spinning,false);assert.equal(errors,1);
});
test('Circus special rounds render the serialized committed plan without choosing new symbols',()=>{
 const result=[6,3,0,7,4,1,8,5,2].map(i=>({i,v:i===6?2:-1}));
 const plan={sym:2,rounds:[{result}]};
 const {instance:g}=component('Fortune Circus.dc.html',{enabled:true},()=>{throw Error('No local special-round lottery');});
 g._cloudSpin={outcome:{feature:plan}};g._cloudFeatureRound=0;g.state.feature={sym:2,round:0};
 g.startWhirr=()=>{};g.reelsStart=()=>{};g.later=()=>{};
 g.reelStop=(i,time,options)=>{options.onTile();options.onDone();};
 g.respin(2,10);
 assert.equal(g._cloudFeatureRound,1);assert.equal(g.state.grid[6],2);
 assert.deepEqual(Array.from(g.state.locked),[6]);
 assert.ok(Array.from(g.state.grid).every((value,i)=>value===(i===6?2:-1)));
});
test('Circus uses the saved average stake for the bonus animation and its minimum prize',()=>{
 const plan={bet:200.8,res:{win:2008,cells:[],lines:[],full:false}};
 const {instance:g}=component('Fortune Circus.dc.html',{enabled:true});
 g._cloudSpin={outcome:{feature:plan}};
 for(const method of ['save','sfxWin','sfxCoins','hap','featBanner','lightsLevel','kingSet'])g[method]=()=>{};
 let shownBet;g.startFeature=bet=>shownBet=bet;g.later=fn=>fn();
 g.startPeachFeature(1000);assert.equal(shownBet,200.8);
 g.later=()=>{};g.lineLabels=()=>[];g.endFeature(1000);
 assert.equal(g.state.winAmount,2008);assert.equal(plan.res.win,2008);
});
test('Circus recharges the cloud wallet once without reusing the already claimed daily gift',async()=>{
 let finish,calls=0;
 const cloud={enabled:true,recharge:()=>{calls++;return new Promise(resolve=>{finish=resolve;});},
  bonus:()=>{throw Error('Recharge must not use the daily gift');},error:()=>{throw Error('Unexpected error');}};
 const {instance:g}=component('Fortune Circus.dc.html',cloud);g.cloudBusy=()=>false;g.state.balance=0;
 const first=g.recharge(),second=g.recharge();assert.equal(calls,1);
 finish({amount:1000,player:{balance:1000}});await Promise.all([first,second]);
 assert.equal(g.state.balance,1000);assert.equal(g._recharging,false);assert.equal(g.state.auto,false);
});
test('Circus does not mint local coins if the cloud recharge fails',async()=>{
 let errors=0;
 const cloud={enabled:true,recharge:async()=>{throw Error('Offline');},error:()=>errors++};
 const {instance:g}=component('Fortune Circus.dc.html',cloud);g.cloudBusy=()=>false;g.state.balance=0;
 await g.recharge();assert.equal(g.state.balance,0);assert.equal(g._recharging,false);assert.equal(errors,1);
});
test('Circus coin arrivals keep whole prizes whole and preserve real fractional prizes',()=>{
 for(const amount of [1,100,33.3]){
  const {instance:g,context,frame}=component('Fortune Circus.dc.html',{enabled:false});
  const pending=[],setState=g.setState.bind(g);
  g.setState=(update,done)=>{if(typeof update==='object'&&'balPending'in update)pending.push(update.balPending);setState(update,done);};
  context.document={querySelector:()=>null,createElement:()=>({style:{},animate:()=>({})})};
  g.fxRef.current={appendChild(){},getBoundingClientRect:()=>({x:0,y:0,width:453,height:802})};g._cf={ready:true,max:14,fit(){},draw(){}};g.syncCeleb=()=>{};g.bell=()=>{};g.later=()=>{};
  g.coinFly(amount,()=>{});frame();
  assert.ok(pending.length>1);assert.equal(pending.at(-1),0);assert.ok(pending[0]<amount);
  assert.ok(pending.every(n=>n>=0&&n<=amount));
  if(Number.isInteger(amount))assert.ok(pending.every(Number.isInteger));
  else assert.ok(pending.some(n=>!Number.isInteger(n)));
 }
});
test('Circus reveals and stops whole columns, then settles the committed result once',async()=>{
 const outcome={grid:[1,2,3,4,5,6,7,8,0],res:{win:0,cells:[],lines:[],full:false,peach:[]},feature:null};
 const {instance:g}=component('Fortune Circus.dc.html',{enabled:true,spin:async()=>({balanceBefore:500,balanceDebited:490,outcome})},()=>{throw Error('Animation must not draw another grid');});
 const scheduled=[],settlements=[],notes=[];
 for(const method of ['spinFx','danceClear','startWhirr','sfxWhoosh','stopWhirr','burst','hap'])g[method]=()=>{};
 g.reelLatch=note=>notes.push(note);g.reelsStart=()=>{};
 g.reelStop=(cell,time,callbacks)=>scheduled.push({cell,time,callbacks});
 g.later=(fn,ms)=>{if(ms===65)settlements.push(fn);};
 let paid=0;g.payout=(res,bet)=>{assert.equal(res,outcome.res);assert.equal(bet,10);paid++;};
 await g.doSpin();assert.equal(scheduled.length,3);
 const groups=[0,1,2].map(c=>scheduled.filter(x=>x.cell%3===c));
 assert.deepEqual(groups.map(a=>new Set(a.map(x=>x.time)).size),[1,1,1]);
 assert.ok(groups[0][0].time<groups[1][0].time&&groups[1][0].time<groups[2][0].time);
 for(let col=0;col<3;col++){
  const group=groups[col],members=[col,col+3,col+6];
  group[0].callbacks.onTile();
  for(const cell of members)assert.equal(g.state.grid[cell],outcome.grid[cell]);
  for(const x of group)x.callbacks.onImpact();
  group[0].callbacks.onDone();
  assert.ok(members.every(i=>!g.state.spinCells.includes(i)));
  for(const x of group)x.callbacks.onDone(); // Repeated completion cannot settle twice.
  assert.equal(settlements.length,col===2?1:0);
 }
 assert.equal(notes.length,3);assert.ok(notes[0]<notes[1]&&notes[1]<notes[2]);
 assert.deepEqual(Array.from(g.state.grid),outcome.grid);assert.equal(g.state.balance,490);
 settlements[0]();assert.equal(paid,1);
});

test('Circus respins skip a fully locked column and keep the other column stops atomic',()=>{
 const result=[1,4,7,2,5,8].map(i=>({i,v:i===7?2:-1}));
 const {instance:g}=component('Fortune Circus.dc.html',{enabled:true},()=>{throw Error('No local special-round draw');});
 g._cloudSpin={outcome:{feature:{sym:2,rounds:[{result}]}}};g._cloudFeatureRound=0;
 g.state.feature={sym:2,round:0};g.state.locked=[0,3,6];g.state.grid=[2,-1,-1,2,-1,-1,2,-1,-1];
 const scheduled=[],finish=[];g.startWhirr=()=>{};g.reelsStart=()=>{};g.hap=()=>{};
 g.reelStop=(cell,time,callbacks)=>scheduled.push({cell,time,callbacks});g.later=(fn,ms)=>{if(ms===260)finish.push(fn);};
 g.respin(2,10);assert.equal(scheduled.length,2);assert.ok(scheduled.every(x=>x.cell%3!==0));
 const first=scheduled.filter(x=>x.cell%3===1),last=scheduled.filter(x=>x.cell%3===2);
 assert.equal(new Set(first.map(x=>x.time)).size,1);assert.equal(new Set(last.map(x=>x.time)).size,1);assert.ok(first[0].time<last[0].time);
 first[0].callbacks.onTile();first.forEach(x=>x.callbacks.onDone());
 assert.deepEqual(Array.from(g.state.locked),[0,3,6,7]);assert.deepEqual(Array.from(g.state.spinCells).sort(),[2,5,8]);
 last[0].callbacks.onTile();last.forEach(x=>x.callbacks.onDone());
 assert.deepEqual(Array.from(g.state.grid),[2,-1,-1,2,-1,-1,2,2,-1]);assert.equal(finish.length,1);
});

test('Circus freezes the reel clock exactly while the menu is open',()=>{
 const {instance:g,context}=component('Fortune Circus.dc.html',{});
 let clock=1000;context.performance.now=()=>clock++;
 g._pausedMs=100;g._paused=true;g._pauseAt=500;
 assert.equal(g.now(),400);assert.equal(g.now(),400);
 g._paused=false;assert.equal(g.now(),900);assert.equal(g.now(),901);
});

test('Circus samples its physical reels immediately when the menu pauses the clock',()=>{
 const {instance:g,context}=component('Fortune Circus.dc.html',{});
 context.document={querySelectorAll:()=>[],getAnimations:()=>[]};
 const samples=[];g._rs={};g.reelsFrame=()=>samples.push(g.now());g._pausedMs=10;
 g.pauseGame();assert.equal(samples.length,1);assert.equal(samples[0],g._pauseAt-10);
 g.pauseGame();assert.equal(samples.length,1);
});

test('Circus spin, auto and turbo use the same press and release audio graph',()=>{
 const {instance:g}=component('Fortune Circus.dc.html',{},()=>.5);
 function sound(down,kind){
  const graph=[];
  const param=()=>({value:0,setValueAtTime(v){this.value=v;},exponentialRampToValueAtTime(v){this.end=v;}});
  const node=type=>{const n={node:type,frequency:param(),gain:param(),Q:param(),playbackRate:param(),connect(){},start(){},stop(){}};graph.push(n);return n;};
  const ac={currentTime:1,sampleRate:44100,createBuffer:(_,len)=>({sampleRate:44100,getChannelData:()=>new Float32Array(len)}),createBufferSource:()=>node('noise'),createBiquadFilter:()=>node('filter'),createGain:()=>node('gain'),createOscillator:()=>node('oscillator')};
  g.ac=()=>ac;g.out=()=>({});g.click(down,kind);
  return JSON.stringify(graph,(key,value)=>typeof value==='function'||key==='buffer'?undefined:value);
 }
 for(const down of [true,false]){
  const spin=sound(down,'spin');assert.notEqual(spin,'[]');
  assert.equal(spin,sound(down,'auto'));assert.equal(spin,sound(down,'turbo'));
 }
 assert.notEqual(sound(true,'spin'),sound(false,'spin'),'Press and release retain their distinct sounds');
});

test('Circus column stops have a distinct settling echo and respect haptic preferences without audio',()=>{
 const {instance:g,context}=component('Fortune Circus.dc.html',{}),calls=[];
 context.navigator.vibrate=p=>calls.push(Array.from(p));
 g.state.vibrate=true;g.state.vibLvl=2;
 g.pluck=g.burst=()=>{throw Error('Haptics must not add audio');};
 g.hap('reelStop');g.hap('reelStop');g.hap('lastStop');
 assert.equal(calls.length,3);
 assert.deepEqual(calls,[[34,18,16],[34,18,16],[48,22,28]]);
 g.state.vibLvl=1;g.hap('reelStop');assert.deepEqual(calls.at(-1),[17,25,15]);
 const n=calls.length;g.state.vibLvl=0;g.hap('lastStop');
 g.state.vibLvl=2;g.state.vibrate=false;g.hap('reelStop');
 g.state.vibrate=true;
 for(const mode of ['auto','feature']){g.state[mode]=true;g.hap('reelStop');g.hap('lastStop');g.state[mode]=false;}
 assert.equal(calls.length,n);
});

test('Circus spin press fires one firm haptic immediately and respects off and busy state',()=>{
 const {instance:g,context}=component('Fortune Circus.dc.html',{}),calls=[];
 context.navigator.vibrate=p=>calls.push(p);
 g.state.vibrate=true;g.state.vibLvl=2;g.isCeleb=()=>false;g.click=()=>{};
 g.pressSpin();assert.deepEqual(calls,[40]);assert.equal(g._spinTouchHeld,true);
 g.pressUp();assert.equal(calls.length,1,'A quick release must not duplicate the press');
 g.state.spinning=true;g.pressSpin();assert.equal(calls.length,1);
 g.state.spinning=false;g.state.vibLvl=0;g.pressSpin();assert.equal(calls.length,1);
});
