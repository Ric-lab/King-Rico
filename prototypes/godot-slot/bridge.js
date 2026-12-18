// Only loaded by /Godot/. A single pausable clock drives sound and visuals.
(() => {
 const canvas=document.createElement('canvas'), cover=document.createElement('div');
 canvas.id='rico-godot';
 canvas.width=780;canvas.height=768;
 canvas.style.cssText='position:absolute;left:32.333px;top:283.5px;width:390px!important;height:384px!important;pointer-events:none!important;z-index:1;opacity:0';
 cover.style.cssText='position:fixed;inset:0;z-index:2147483647;display:grid;place-content:center;justify-items:center;gap:14px;background:radial-gradient(ellipse at 50% 40%,#288fea,#163b93 62%,#221655);font:bold 16px system-ui;color:white';
 cover.innerHTML='<img width="165" src="./assets/king-rico/violet-v3/master.webp" alt="King Rico"><strong>KING RICO · GODOT</strong><progress style="accent-color:#ffc441;width:175px"></progress><small>Preparando os rolos…</small>';
 document.body.append(canvas,cover);
 let ready=false,serial=0,active=null;
 window.ricoId=-1;
 window.ricoReady=()=>{ready=true;cover.remove()};
 function fail(e){
  console.error(e);
  ready=false;
  cover.innerHTML='<strong>Não foi possível abrir o Godot</strong><a style="color:white" href="./Godot/">Tentar novamente</a><a style="color:white" href="./Preview/">Abrir prévia clássica</a>';
  document.body.append(cover);
 }
 canvas.addEventListener('webglcontextlost',()=>fail('WebGL interrompido'));
 const engine=new Engine({canvas,canvasResizePolicy:0,focusCanvas:false,executable:'index',onProgress:(n,m)=>{
  const bar=cover.querySelector('progress');if(m&&bar)bar.value=n/m;
 }});
 Promise.all([engine.init('./Godot/index'),engine.preloadFile('./Godot/index.pck','index.pck')]).then(()=>engine.start({args:['--main-pack','index.pck']})).catch(fail);
 window.ricoTime=()=>active?active.game.now()-active.r.t0:-1;
 function stop(){
  if(!active)return;
  window.ricoId=-1;
  canvas.style.opacity=0;
  for(const n of active.nodes)delete n.dataset.physicalMoving;
  active=null;
 }
 window.ricoStep=(id,col,tile,p,v,phase)=>{
  if(id!==window.ricoId||!active)return;
  const {game,r}=active,c=r.cells[col];
  if(!c)return;
  if(!active.visible){
   active.visible=true;
   active.nodes.forEach(n=>n.dataset.physicalMoving='true');
   canvas.style.opacity=1;
  }
  if(tile&&!c.tile){c.tile=true;c.onTile?.()}
  const w=game._whirr;
  if(w&&!game._paused&&v>1&&Math.floor(p/384)>w.tooth){
   w.tooth=Math.floor(p/384);
   game.burst(w.tooth%2?1080:860,1.6,.021,.057);
  }
  if(phase!==0&&c.suspense&&!c.teased){c.teased=true;c.onTease?.()}
  if(phase>=1&&!c.hit){c.hit=true;c.onImpact?.()}
  if(phase===2){
   delete r.cells[col];c.onDone?.();
   if(!Object.keys(r.cells).length)game.reelsHalt();
  }
 };
 window.ricoRun=(game,r)=>{
  if(!ready||game.state.feature)return false;
  if(active)return true;
  const cols=Object.values(r.cells);
  if(cols.length!==3||!cols.every(c=>c?.quick||c?.suspense))return false;
  const host=document.querySelector('.park-circus-stage .park-reels');
  if(!host)return false;
  const nodes=[...host.querySelectorAll('[data-sym]')].map(n=>n.parentElement);
  if(nodes.length!==9)return false;
  const sx=parseFloat(getComputedStyle(nodes[0].querySelector('[data-sym]')).scale)||1;
  const plan=cols.map((c,column)=>{
   const list=KingRicoReelTape.plan({column,from:r.from,target:r.target,stop:c.pf,seed:Math.floor(r.t0)});
   const {delay,s,D,ps,pf,overshoot,settle}=c;
   return {suspense:c.suspense,pe:c.pe,H:c.H,L:c.L,S2:c.S2,vT:c.vT,bounce:240*r.spT,delay,s,D,ps,pf,overshoot,settle,first:list[0].index,items:list.map(t=>t.symbol)};
  });
  host.append(canvas);
  active={r,game,nodes};
  window.ricoPlan=JSON.stringify({cols:plan,v:r.v0,a:r.A,sx});
  window.ricoId=++serial;
  return true;
 };
 window.ricoStop=stop;
})();
