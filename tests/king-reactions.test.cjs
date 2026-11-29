const {test}=require('node:test');
const assert=require('node:assert/strict');
const fs=require('node:fs');
const vm=require('node:vm');
const crypto=require('node:crypto');
function actor(file){
 const html=fs.readFileSync(file,'utf8');
 const source=html.match(/<script type="text\/x-dc"[^>]*>([\s\S]*?)<\/script>/)[1];
 const context={DCLogic:class{},React:{createRef:()=>({current:null})}};
 vm.runInNewContext(source+';globalThis.Actor=Component;',context);
 return {html,actor:new context.Actor()};
}
test('official source drawing family is intact; every player frame exists',()=>{
 const manifest=JSON.parse(fs.readFileSync('art-source/king-rico/official-animation-restoration/manifest.json'));
 for(const [name,sha]of Object.entries(manifest.sha256)) assert.equal(crypto.createHash('sha256').update(fs.readFileSync(name)).digest('hex'),sha,name);
 for(const file of ['KingRico.dc.html','King Rico.dc.html'])for(const m of actor(file).html.matchAll(/src="(assets\/king-rico\/[^\"]+)"/g))assert.ok(fs.existsSync(m[1]),m[1]);
});
test('official gaze changes the drawn head pose, and idle retains its coin sequence',()=>{
 for(const file of ['KingRico.dc.html','King Rico.dc.html']){
  const a=actor(file).actor;
  assert.equal(a.pose(0,.2,'root').f,'hope');
  assert.equal(a.pose(0,1.5,'root').f,'look');
  assert.equal(a.pose(0,3.4,'root').f,'hope');
  assert.equal(a.pose(.4,.4,'idle').f,'coinHold');
  assert.equal(a.pose(1.3,1.3,'idle').f,'coinToss');
  assert.equal(a.pose(2,2,'idle').f,'coinLook');
  assert.equal(a.pose(3.4,3.4,'idle').f,'coinLowerA');
 }
});
test('boarding restores official assets and the original pilot',()=>{
 const s=fs.readFileSync('ui/park/king-boarding.js','utf8');assert.match(s,/king-rico\/fw6/);assert.match(s,/king-pilot-side/);assert.doesNotMatch(s,/violet-v3/);
});
