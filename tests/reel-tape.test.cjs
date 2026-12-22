const test=require('node:test'),assert=require('node:assert/strict'),vm=require('node:vm'),fs=require('node:fs');
const context={window:{}};vm.runInNewContext(fs.readFileSync(require.resolve('../ui/park/reel-tape.js'),'utf8'),context);const {plan,PITCH}=context.window.KingRicoReelTape;
test('a reel tape lands three arbitrary committed symbols without changing identities between rows',()=>{
 const from=[0,1,2,3,4,5,6,7,8],target=[7,9,10,1,2,3,8,0,6],stop=128*14;
 for(let column=0;column<3;column++){
  const tape=plan({column,from,target,stop,seed:17}),anchor=-stop/PITCH;
  assert.deepEqual(Array.from(tape.filter(x=>x.index>=0&&x.index<3),x=>x.symbol),[from[column],from[column+3],from[column+6]]);
  const final=tape.filter(x=>x.index>=anchor&&x.index<anchor+3);
  assert.deepEqual(Array.from(final,x=>x.symbol),[target[column],target[column+3],target[column+6]]);
  assert.deepEqual(Array.from(final,x=>x.index*PITCH+stop),[0,128,256]);
  for(const symbol of tape){assert.ok(Object.isFrozen(symbol));const first=symbol.symbol;
   for(const phase of [0,128,1024,stop]){const screen=symbol.index*PITCH+phase;assert.equal(symbol.symbol,first);assert.equal((screen-phase)/PITCH,symbol.index);}
   if(symbol.symbol===10)assert.equal(symbol.ticket,true);
  }
 }
});
test('special-round tape preserves held positions and empty outcomes',()=>{
 const from=[2,-1,-1,2,-1,-1,2,-1,-1],target=[2,-1,2,2,-1,-1,2,2,-1],stop=128*6;
 for(let column=0;column<3;column++){
  const tape=plan({column,from,target,stop}),anchor=-6;
  assert.deepEqual(Array.from(tape.filter(x=>x.index>=anchor&&x.index<anchor+3),x=>x.symbol),[target[column],target[column+3],target[column+6]]);
 }
});

test('moving tape includes all villains without the removed controller without altering the saved starting or landing symbols',()=>{
 const from=[0,1,2,3,4,5,6,7,8],target=[8,7,6,5,4,3,2,1,0];
 for(let seed=0;seed<30;seed++)for(let column=0;column<3;column++){
  const tape=plan({column,from,target,stop:128*28,seed});
  const transient=tape.filter(x=>x.index<-2&&x.index>-25);
  assert.ok(!transient.some(x=>x.symbol===15));
  for(const villain of[12,13,14])assert.ok(transient.some(x=>x.symbol===villain));
  assert.deepEqual(Array.from(tape.filter(x=>x.index>=-28&&x.index<-25),x=>x.symbol),[target[column],target[column+3],target[column+6]]);
 }
});

test('half-symbol previews preserve their identities when the tape lands',()=>{
 const {neighbor,HEIGHT}=context.window.KingRicoReelTape;
 assert.equal(HEIGHT,512);
 assert.notEqual(neighbor(7,-1),-1); // legacy initial artwork still has a visible preview
 assert.equal(neighbor(-1,1),-1);
 const from=[10,2,0,6,8,5,11,12,13],target=[14,15,10,2,0,6,8,5,11];
 for(let column=0;column<3;column++){
  const tape=plan({column,from,target,stop:128*14});
  const symbol=i=>tape.find(x=>x.index===i).symbol;
  assert.equal(symbol(-1),neighbor(from[column],-1));
  assert.equal(symbol(3),neighbor(from[column+6],1));
  assert.equal(symbol(-15),neighbor(target[column],-1));
  assert.equal(symbol(-11),neighbor(target[column+6],1));
 }
});

test('vertical motion blur grows with tape speed and fully clears for a settled result',()=>{
 const {motionBlur}=context.window.KingRicoReelTape;
 assert.equal(motionBlur(0),0);assert.equal(motionBlur(.2),0);
 assert.ok(motionBlur(3.35)>7 && motionBlur(3.35)<9);assert.ok(motionBlur(1)<motionBlur(3.35));
 assert.equal(motionBlur(-3.35),motionBlur(3.35));assert.equal(motionBlur(100),9);
});

test('partial spins clip the tape to moving cells and preserve held rows and their previews',()=>{
 const {movingWindows}=context.window.KingRicoReelTape;
 const windows=cells=>Array.from(movingWindows(0,cells),x=>Array.from(x));
 assert.deepEqual(windows([0,3,6]),[[0,512]]);
 assert.deepEqual(windows([3]),[[192,320]]);
 assert.deepEqual(windows([0]),[[0,192]]);
 assert.deepEqual(windows([6]),[[320,512]]);
 assert.deepEqual(windows([0,6]),[[0,192],[320,512]]);
 assert.deepEqual(windows([3,6]),[[192,512]]);
 assert.deepEqual(windows([0,3]),[[0,320]]);
 assert.deepEqual(windows([]),[]);
});

test('only diamond and Tiger retain detail during a spin',()=>{
 const {FOCUS}=context.window.KingRicoReelTape;
 assert.deepEqual([...FOCUS],[0,12]);
 assert.ok(Object.isFrozen(FOCUS));
});

test('blue landmarks are separated during decorative travel',()=>{
 const from=Array(9).fill(2);
 for(let seed=0;seed<11;seed++)for(let column=0;column<3;column++){
  const gems=plan({column,from,target:from,stop:128*38,seed}).filter(x=>x.index<-1&&x.index>-35&&x.symbol===0);
  assert.equal(gems.length,6);
  for(let i=1;i<gems.length;i++)assert.ok([5,6].includes(gems[i].index-gems[i-1].index));
 }
});

test('reel projection grows with speed and returns to zero on landing',()=>{
 const {bowAmount}=context.window.KingRicoReelTape;
 assert.equal(bowAmount(0),0);
 assert.ok(bowAmount(1)<bowAmount(2)&&bowAmount(2)<bowAmount(3));
 assert.equal(bowAmount(-2),bowAmount(2));
 assert.equal(bowAmount(9),1);
});
