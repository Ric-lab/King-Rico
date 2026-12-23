const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
function actor(file){
 const html=fs.readFileSync(file,'utf8');
 const source=html.match(/<script type="text\/x-dc"[^>]*>([\s\S]*?)<\/script>/)[1];
 const context={DCLogic:class{},React:{createRef:()=>({current:null})}};
 vm.runInNewContext(source+';globalThis.Actor=Component;',context);
 return {html,source,actor:new context.Actor()};
}
const a=actor('KingRico.dc.html');
test('both existing character consumers use the same approved-v3 player',()=>{
 assert.equal(a.source,actor('King Rico.dc.html').source);
 for(const match of a.html.matchAll(/src="(assets\/king-rico\/[^\"]+)"/g))assert.ok(fs.existsSync(match[1]),match[1]);
 assert.ok(!a.source.includes('setTimeout'));
});
test('idle is still, with two natural blinks then a wink; spin owns gaze for any duration',()=>{
 const q=(u,m='idle')=>a.actor.pose(u,u,m);
 assert.equal(q(0).f,'master');assert.equal(q(4.6).f,'blink');
 assert.equal(q(9.4).f,'blink');assert.equal(q(14.2).f,'wink');
 for(const u of [0,1,3,15,60]){assert.equal(q(u,'root').f,'look');assert.equal(q(u).y,0);}
 assert.equal(q(.1,'sad').f,'sad');assert.equal(q(.6,'sad').f,'master');
 assert.equal(q(15,'surprise').f,'surprised');
});
test('flight and daily gift show the same King as the slot, with the long emerald staff',()=>{
 const boarding=fs.readFileSync('ui/park/king-boarding.js','utf8');
 assert.match(boarding,/assets\/king-rico\/violet-v3/);assert.doesNotMatch(boarding,/fw6|happy2/);
 assert.match(boarding,/createKingRig/);assert.doesNotMatch(boarding,/pilotSide/);
 const gift=fs.readFileSync('ui/park/daily-reward.js','utf8');
 assert.match(gift,/kingPortrait/);assert.doesNotMatch(gift,/king-rico\//);
});
test('King follows each stop, nods on impact and settles after a single salute',()=>{
 const king=actor('KingRico.dc.html').actor;
 const watch=t=>king.pose(t,t,'root');
 assert.ok(watch(1).r<0);
 king._stop={column:0,at:1000};
 assert.equal(watch(1.1).r,0);
 assert.ok(watch(1.1).y>watch(1.25).y+3);
 king._stop={column:1,at:1300};
 assert.ok(watch(1.4).r>0);
 const win=t=>king.pose(t,t,'happy').f;
 assert.deepEqual([.15,.3,.48,.6,1.6].map(win),['cheerRise','cheer','cheerFall','happy','happy']);
});
