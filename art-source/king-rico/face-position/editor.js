/* Fixed-source cutouts. Canvas clipping assembles the editor; it does not repaint
 * anatomy. Only the old attachment skin uses a separately generated clean plate. */
(()=>{'use strict';
const CONFIG=window.KING_FACE_CONFIG;
const W=1189,H=1323,KEY='kingRico.facePositions.v1';
const labels={mouth:'Boca',pair:'Presas',left:'Presa esquerda',right:'Presa direita'};
const shapes={
 left:{center:[472,415],path:'M420 378 Q426 368 440 383 Q470 415 501 388 Q519 370 525 385 Q529 422 503 447 Q472 466 443 451 Q417 431 420 401 Z'},
 right:{center:[727,415],path:'M675 384 Q680 372 692 386 Q725 414 750 385 Q762 369 771 380 Q778 406 760 435 Q739 461 710 456 Q676 450 674 417 Z'},
 mouth:{center:[602,487],path:'M488 430 Q521 434 544 454 L572 462 L579 500 Q537 498 508 477 Q485 456 488 430 Z M666 460 Q690 441 711 430 L728 434 L730 463 Q710 491 668 503 Z'}
};
const trunkPath='M553 346 Q603 322 655 347 Q674 379 669 425 L679 491 Q698 480 722 492 Q749 503 749 530 Q752 566 720 582 Q684 599 652 578 Q610 555 595 515 Q578 469 570 425 Z';
const paths=Object.fromEntries(Object.entries(shapes).map(([k,v])=>[k,new Path2D(v.path)]));
const trunk=new Path2D(trunkPath),canvas=document.querySelector('#art'),ctx=canvas.getContext('2d');
const smileStroke=new Path2D('M506 427 C516 445 535 456 560 465 M670 465 C686 453 697 438 700 426');
const $=s=>document.querySelector(s),clone=x=>structuredClone(x),zero=()=>({x:0,y:0,scale:1,angle:0});
let state={mouth:zero(),left:zero(),right:zero(),gap:0},selected='pair',full=false,comparing=false,ready=false,drag=null;
let source,clean,layers={},base,history=[];
let view={x:340,y:235,w:520,h:370};
const status=t=>$('#status').textContent=t,clamp=(x,a,b)=>Math.max(a,Math.min(b,x));
function offscreen(){const c=document.createElement('canvas');c.width=W;c.height=H;return c;}
function featherMask(path,amount=2){const c=offscreen(),x=c.getContext('2d');x.fillStyle='white';x.filter=`blur(${amount}px)`;x.fill(path);return c;}
function piece(image,path,feather=1){const c=offscreen(),x=c.getContext('2d');x.drawImage(image,0,0,W,H);x.globalCompositeOperation='destination-in';x.drawImage(featherMask(path,feather),0,0);return c;}
function stencil(name,raw,skin){
 const c=offscreen(),x=c.getContext('2d'),a=x.createImageData(W,H);
 if(name==='mouth'){x.strokeStyle='white';x.lineCap='round';x.lineWidth=10;x.filter='blur(1px)';x.stroke(smileStroke);const d=x.getImageData(0,0,W,H);for(let i=0;i<d.data.length;i+=4)if(raw[i]>raw[i+2]&&raw[i+1]>raw[i+2]-10)d.data[i+3]=0;x.putImageData(d,0,0);return c;}
 const bounds=name==='left'?[417,371,532,462]:name==='right'?[668,371,784,462]:[485,430,733,509];
 for(let y=bounds[1];y<bounds[3];y++)for(let xx=bounds[0];xx<bounds[2];xx++){
  const i=(y*W+xx)*4,r=raw[i],g=raw[i+1],b=raw[i+2];let opacity;
  if(name==='mouth'){
   if(!x.isPointInPath(paths.mouth,xx,y))continue;
   const delta=(skin[i]-r)*.25+(skin[i+1]-g)*.5+(skin[i+2]-b)*.25;
   opacity=clamp((delta-12)/22,0,1);
  }else opacity=Math.min(clamp((r-b+12)/12,0,1),clamp((g-b+20)/20,0,1),clamp((r-80)/40,0,1),clamp((g-65)/35,0,1));
  a.data[i]=a.data[i+1]=a.data[i+2]=255;a.data[i+3]=Math.round(255*opacity);
 }x.putImageData(a,0,0);return c;
}
function masked(image,mask){const c=offscreen(),x=c.getContext('2d');x.drawImage(image,0,0,W,H);x.globalCompositeOperation='destination-in';x.drawImage(mask,0,0);return c;}
function prepare(){
 base=offscreen();const b=base.getContext('2d');b.drawImage(source,0,0);
 const input=offscreen(),ic=input.getContext('2d',{willReadFrequently:true});ic.drawImage(source,0,0);const raw=ic.getImageData(0,0,W,H).data;ic.clearRect(0,0,W,H);ic.drawImage(clean,0,0);const skin=ic.getImageData(0,0,W,H).data;
 for(const name of ['mouth','left','right']){
  const mask=stencil(name,raw,skin),repair=offscreen(),rc=repair.getContext('2d');
  // Broad soft skin repair removes the former root shadow, not just ivory.
  rc.fillStyle=rc.strokeStyle='white';
  if(name==='mouth'){rc.filter='blur(5px)';rc.lineCap='round';rc.lineWidth=32;rc.stroke(smileStroke);}
  else{const [x,y]=shapes[name].center;rc.filter='blur(8px)';rc.beginPath();rc.ellipse(x,y,66,52,0,0,Math.PI*2);rc.fill();}
  b.drawImage(masked(clean,repair),0,0);layers[name]=masked(source,mask);
 }
 layers.trunk=piece(source,trunk,.7);
}
function isZero(){return !state.gap&&['mouth','left','right'].every(k=>Object.entries(zero()).every(([n,v])=>state[k][n]===v));}
function render(target,original=false){
 target.clearRect(0,0,W,H);
 if(original||isZero()){target.drawImage(source,0,0,W,H);return;}
 target.drawImage(base,0,0);
 for(const name of ['mouth','trunk','left','right']){
  if(name==='trunk'){target.drawImage(layers.trunk,0,0);continue;}
  const s=state[name],[cx,cy]=shapes[name].center,g=name==='left'?-state.gap:name==='right'?state.gap:0;
  target.save();target.translate(cx+s.x+g,cy+s.y);target.rotate(s.angle*Math.PI/180);target.scale(s.scale,s.scale);target.drawImage(layers[name],-cx,-cy);target.restore();
 }
 // Mouth stays behind the original trunk; ivory teeth remain on the foreground.
}
function updateView(){view=full?{x:0,y:0,w:W,h:H}:{x:340,y:235,w:520,h:370};canvas.width=full?W:1040;canvas.height=full?H:740;$('#zoom').textContent=full?'Aproximar rosto':'Ver corpo inteiro';}
function partPosition(name){
 if(name==='pair')return [(shapes.left.center[0]+state.left.x-state.gap+shapes.right.center[0]+state.right.x+state.gap)/2,(shapes.left.center[1]+state.left.y+shapes.right.center[1]+state.right.y)/2];
 const s=state[name];return [shapes[name].center[0]+s.x+(name==='left'?-state.gap:name==='right'?state.gap:0),shapes[name].center[1]+s.y];
}
function draw(){if(!ready)return;ctx.save();ctx.clearRect(0,0,canvas.width,canvas.height);ctx.scale(canvas.width/view.w,canvas.height/view.h);ctx.translate(-view.x,-view.y);render(ctx,comparing);ctx.restore();
 for(const el of document.querySelectorAll('.handle')){const [x,y]=partPosition(el.dataset.part);el.style.left=(x-view.x)/view.w*100+'%';el.style.top=(y-view.y)/view.h*100+'%';el.classList.toggle('selected',el.dataset.part===selected);}
 $('#handles').hidden=!$('#points').checked||comparing;
}
function active(){return selected==='pair'?['left','right']:[selected];}
function representative(){const ks=active();return Object.fromEntries(Object.keys(zero()).map(k=>[k,ks.reduce((a,n)=>a+state[n][k],0)/ks.length]));}
function sync(){const s=representative();$('#selected').textContent=labels[selected];$('#x').value=Math.round(s.x);$('#y').value=Math.round(s.y);$('#size').value=Math.round(s.scale*100);$('#size-value').textContent=Math.round(s.scale*100)+'%';$('#angle').value=Math.round(s.angle);$('#angle-value').textContent=Math.round(s.angle)+'°';$('#gap').value=state.gap;$('#gap-value').textContent=state.gap+' px';$('#gap').disabled=selected==='mouth';$('#undo').disabled=!history.length;document.querySelectorAll('[data-select]').forEach(e=>e.setAttribute('aria-pressed',String(e.dataset.select===selected)));draw();}
function select(name){selected=name;sync();}
function push(){history.push(clone(state));if(history.length>60)history.shift();}
function persist(){try{localStorage.setItem(KEY,JSON.stringify(documentData()));}catch{} }
function documentData(){return {schema:'king-rico-face-position-v1',sourceSha256:CONFIG.sourceSha256,sourcePath:CONFIG.sourcePath,cleanPlateSha256:CONFIG.cleanPlateSha256,canvas:[W,H],coordinates:'source pixels; positive x right, positive y down',positions:clone(state)};}
function handles(){const separate=$('#separate').checked;$('.twins').hidden=!separate;$('#handles').replaceChildren();
 for(const name of separate?['mouth','left','right']:['mouth','pair']){
  const e=document.createElement('button');e.type='button';e.className='handle';e.dataset.part=name;e.setAttribute('aria-label','Mover '+labels[name]);e.innerHTML=`↕<span>${labels[name]}</span>`;
  e.onpointerdown=ev=>{if(!ready||comparing)return;ev.preventDefault();select(name);push();drag={id:ev.pointerId,x:ev.clientX,y:ev.clientY,before:clone(state),keys:active()};e.setPointerCapture(ev.pointerId);};
  e.onpointermove=ev=>{if(!drag||drag.id!==ev.pointerId)return;const r=canvas.getBoundingClientRect(),dx=(ev.clientX-drag.x)/r.width*view.w,dy=(ev.clientY-drag.y)/r.height*view.h;for(const k of drag.keys){state[k].x=clamp(Math.round(drag.before[k].x+dx),-130,130);state[k].y=clamp(Math.round(drag.before[k].y+dy),-100,100);}sync();};
  e.onpointerup=()=>{if(drag){drag=null;persist();status('Posição ajustada.');}};
  e.onpointercancel=()=>{if(drag){state=drag.before;history.pop();drag=null;sync();status('Arrasto cancelado.');}};
  e.onlostpointercapture=()=>{if(drag){drag=null;persist();}};
  e.onkeydown=ev=>{const keys={ArrowLeft:[-1,0],ArrowRight:[1,0],ArrowUp:[0,-1],ArrowDown:[0,1]};if(!keys[ev.key])return;ev.preventDefault();select(name);push();const [dx,dy]=keys[ev.key],step=ev.shiftKey?5:1;for(const k of active()){state[k].x=clamp(state[k].x+dx*step,-130,130);state[k].y=clamp(state[k].y+dy*step,-100,100);}persist();sync();};
  $('#handles').append(e);
 }if(!separate&&['left','right'].includes(selected))selected='pair';sync();}
function applyValue(key,value){if(!Number.isFinite(value))return;const ranges={x:[-130,130],y:[-100,100],scale:[.7,1.3],angle:[-25,25]};for(const k of active())state[k][key]=clamp(value,...ranges[key]);}
for(const e of document.querySelectorAll('[data-select]'))e.onclick=()=>select(e.dataset.select);
$('#separate').onchange=handles;$('#points').onchange=draw;
for(const [id,key,mult] of [['x','x',1],['y','y',1],['size','scale',.01],['angle','angle',1]]){
 const e=$('#'+id);e.onfocus=push;e.oninput=()=>{if(e.value===''||!e.validity.valid)return;applyValue(key,Number(e.value)*mult);sync();persist();};
}
$('#gap').onfocus=push;$('#gap').oninput=e=>{state.gap=Number(e.target.value);sync();persist();};
$('#zoom').onclick=()=>{full=!full;updateView();sync();};$('#compare').onclick=()=>{comparing=!comparing;$('#compare').setAttribute('aria-pressed',String(comparing));$('#compare').textContent=comparing?'Voltar ao ajuste':'Ver original';draw();};
$('#undo').onclick=()=>{if(history.length){state=history.pop();persist();sync();}};
$('#reset').onclick=()=>{push();state={mouth:zero(),left:zero(),right:zero(),gap:0};comparing=false;$('#compare').setAttribute('aria-pressed','false');$('#compare').textContent='Ver original';persist();sync();status('Posições originais restauradas.');};
function download(blob,name){const a=document.createElement('a'),url=URL.createObjectURL(blob);a.href=url;a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(url),10000);}
$('#save').onclick=()=>{persist();download(new Blob([JSON.stringify(documentData(),null,2)],{type:'application/json'}),'king-rico-boca-presas.json');status('Ajuste salvo e arquivo baixado.');};
$('#png').onclick=()=>{const c=offscreen();render(c.getContext('2d'));c.toBlob(b=>{if(b){download(b,'king-rico-boca-presas.png');status('PNG transparente baixado, sem controles.');}},'image/png');};
$('#copy').onclick=async()=>{try{await navigator.clipboard.writeText(JSON.stringify(documentData(),null,2));status('Valores copiados. Pode colar na conversa.');}catch{status('Não foi possível copiar. Use Salvar ajuste.');}};
function loadData(d){
 if(d?.schema!=='king-rico-face-position-v1'||d.sourceSha256!==CONFIG.sourceSha256||d.cleanPlateSha256!==CONFIG.cleanPlateSha256)throw Error('Este arquivo usa outra arte.');
 const v=d.positions;if(!v||Object.keys(v).sort().join(',')!=='gap,left,mouth,right')throw Error('Ajuste inválido.');
 if(!Number.isFinite(v.gap)||Math.abs(v.gap)>75)throw Error('Afastamento inválido.');
 for(const k of ['mouth','left','right']){if(!v[k]||Object.keys(v[k]).sort().join(',')!=='angle,scale,x,y')throw Error('Peça inválida.');for(const [n,[min,max]] of Object.entries({x:[-130,130],y:[-100,100],scale:[.7,1.3],angle:[-25,25]}))if(!Number.isFinite(v[k][n])||v[k][n]<min||v[k][n]>max)throw Error('Valor fora do limite.');}
 push();state=clone(v);persist();sync();
}
$('#open').onclick=()=>$('#file').click();$('#file').onchange=async e=>{const f=e.target.files[0];if(!f)return;try{if(f.size>20000)throw Error('Arquivo grande demais.');loadData(JSON.parse(await f.text()));status('Ajuste importado.');}catch(err){status(err.message);}e.target.value='';};
async function load(url){const im=new Image();im.src=url;await im.decode();if(im.naturalWidth!==W||im.naturalHeight!==H)throw Error('Dimensões da arte diferentes.');return im;}
Promise.all([load(CONFIG.sourceURL),load(CONFIG.cleanURL)]).then(images=>{
 [source,clean]=images;prepare();ready=true;updateView();handles();for(const id of ['save','png','copy','open'])$('#'+id).disabled=false;
 try{const saved=JSON.parse(localStorage.getItem(KEY));if(saved){loadData(saved);history=[];sync();status('Último ajuste deste aparelho restaurado.');}else status('Arraste Boca ou Presas para posicionar.');}catch{status('Arraste Boca ou Presas para posicionar.');}
 window.faceEditor={get state(){return clone(state)},get ready(){return ready},exportData:documentData,loadData,render,source};
}).catch(err=>status('Não foi possível abrir a arte: '+err.message));
})();
