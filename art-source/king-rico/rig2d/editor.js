import {KingRico2D,rigDefinition} from './rig.js';
const ART_URL='approved-master-v2.png';
const SOURCE_SHA='a1f293d49232a87126776bc66463eae1f596dd35b312871b1ea83a1a6d0fe3be';
const $=s=>document.querySelector(s), status=$('#status');
const LIMITS={head:[-4,4],earL:[-3,3],earR:[-3,3],armL:[-5,5],armR:[-5,5],capeL:[-4,4],capeR:[-4,4],x:[-.05,.05],y:[-.08,.025],rotation:[-10,10],scale:[.85,1.12]};
const DEFAULT=Object.fromEntries(Object.keys(LIMITS).map(k=>[k,k==='scale'?1:0]));
const EDITOR_PARTS={head:{label:'Cabeça',tip:[.53,.16]},earL:{label:'Orelha esquerda',tip:[.29,.23]},earR:{label:'Orelha direita',tip:[.80,.23]},armL:{label:'Braço e cetro',tip:[.18,.49]},armR:{label:'Braço direito',tip:[.85,.65]},capeL:{label:'Capa esquerda',tip:[.24,.84]},capeR:{label:'Capa direita',tip:[.85,.84]},body:{label:'Corpo',tip:[.53,.63]}};
const copy=x=>({...x}),same=(a,b)=>Object.keys(DEFAULT).every(k=>Math.abs(a[k]-b[k])<1e-8);
let rig,selected='head',undo=[],redo=[],committed=copy(DEFAULT),drag=null,saved=[],storageAvailable=true;
const KEY='king-rico-2d-poses-v1';
function notify(text){status.textContent=text;}
function fileData(pose,name='Minha pose'){return {schema:'king-rico-pose-v1',sourceSha256:SOURCE_SHA,name,pose:copy(pose)};}
function validate(data){
 if(!data||data.schema!=='king-rico-pose-v1'||data.sourceSha256!==SOURCE_SHA)throw Error('Este arquivo não pertence à arte aprovada atual.');
 if(!data.pose||typeof data.pose!=='object'||Array.isArray(data.pose))throw Error('Arquivo de pose inválido.');
 const keys=Object.keys(data.pose);if(keys.length!==Object.keys(DEFAULT).length||keys.some(k=>!Object.hasOwn(DEFAULT,k)))throw Error('Controles do arquivo inválidos.');
 for(const [key,[low,high]] of Object.entries(LIMITS)){const value=data.pose[key];if(typeof value!=='number'||!Number.isFinite(value)||value<low||value>high)throw Error('Valor fora do limite: '+key);}
 return copy(data.pose);
}
function stop(){rig.stop();rig.setMode('still');$('#animate').setAttribute('aria-pressed','false');$('#animate').textContent='▶ Ver em movimento';$('#handles').hidden=!$('#show-handles').checked;}
function sync(){
 const key=selected==='body'?'rotation':selected,values=LIMITS[key];$('#selected-name').textContent=EDITOR_PARTS[selected].label;$('#angle').min=values[0];$('#angle').max=values[1];$('#angle').value=rig.manual[key];$('#angle').setAttribute('aria-label','Ângulo: '+EDITOR_PARTS[selected].label);$('#selected-value').textContent=rig.manual[key].toFixed(1)+'°';
 document.querySelectorAll('[data-part]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.part===selected)));
 document.querySelectorAll('[data-root]').forEach(i=>i.value=rig.manual[i.dataset.root]);$('#undo').disabled=!undo.length;$('#redo').disabled=!redo.length;
 for(const [name,part] of Object.entries(EDITOR_PARTS)){const p=rig.project(...part.tip),b=document.querySelector('.handle[data-part="'+name+'"]');b.style.left=(p[0]*100)+'%';b.style.top=(p[1]*100)+'%';}
}
function commit(){if(!same(rig.manual,committed)){undo.push(copy(committed));if(undo.length>60)undo.shift();redo=[];committed=copy(rig.manual);}sync();}
function apply(change,allowLimit=true){
 stop();const old=copy(rig.manual),desired={...old,...change};
 for(const [k,value] of Object.entries(desired)){const [lo,hi]=LIMITS[k];desired[k]=Math.max(lo,Math.min(hi,value));}
 let exact=rig.setManual(desired);
 if(!exact&&allowLimit){for(let t=.5;t>=1/128;t/=2){const mid=Object.fromEntries(Object.keys(DEFAULT).map(k=>[k,old[k]+(desired[k]-old[k])*t]));if(rig.setManual(mid))break;}}
 notify(exact?'Pose ajustada.':'Limite da arte: movimento reduzido para evitar distorção.');sync();return exact;
}
function choose(name){selected=name;sync();}
function download(name,href){const a=document.createElement('a');a.href=href;a.download=name;document.body.append(a);a.click();a.remove();}
function downloadJSON(data){const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:'application/json'}));download('king-rico-pose.json',url);setTimeout(()=>URL.revokeObjectURL(url),1000);}
function renderSaved(){
 $('#saved-section').hidden=!saved.length;$('#saved').replaceChildren();
 saved.forEach((data,i)=>{const group=document.createElement('div');group.className='saved-pose';const button=document.createElement('button');button.textContent=data.name||'Pose '+(i+1);button.onclick=()=>{try{const pose=validate(data);if(!apply(pose,false))throw Error('Esta pose deforma a imagem.');commit();notify('Pose carregada.');}catch(e){notify(e.message);}};const remove=document.createElement('button');remove.textContent='×';remove.setAttribute('aria-label','Excluir '+button.textContent);remove.onclick=()=>{saved.splice(i,1);persist();renderSaved();};group.append(button,remove);$('#saved').append(group);});
}
function persist(){try{localStorage.setItem(KEY,JSON.stringify(saved));}catch{storageAvailable=false;notify('O navegador não permitiu guardar no aparelho. Baixe o arquivo da pose.');}}
function screenUV(event){const r=$('#character').getBoundingClientRect(),p=rig.padding;return {x:((event.clientX-r.left)/r.width-p)/(1-2*p),y:((event.clientY-r.top)/r.height-p)/(1-2*p)};}
function inverseRoot(point,pose){const x=(point.x-.53-pose.x)/pose.scale,y=(point.y-.93-pose.y)/pose.scale,a=-pose.rotation*Math.PI/180;return [x*Math.cos(a)-y*Math.sin(a)+.53,x*Math.sin(a)+y*Math.cos(a)+.93];}
try{
 rig=new KingRico2D($('#character'));window.kingRig=rig;window.kingPoseEditor={validate,fileData,get pose(){return copy(rig.manual);},get sourceSha256(){return SOURCE_SHA;}};
 rig.padding=.10;await rig.load(ART_URL);rig.setMode('still');
 for(const [name,part] of Object.entries(EDITOR_PARTS)){
  const tab=document.createElement('button');tab.textContent=part.label;tab.dataset.part=name;tab.onclick=()=>choose(name);$('#parts').append(tab);
  const handle=document.createElement('button');handle.className='handle';handle.dataset.part=name;handle.setAttribute('aria-label','Mover '+part.label);handle.title=part.label;handle.onclick=()=>choose(name);
  handle.onpointerdown=event=>{event.preventDefault();stop();choose(name);const start=screenUV(event),pose=copy(rig.manual),p=inverseRoot(start,pose),pivot=name==='body'?null:rigDefinition.parts[name].pivot;drag={name,id:event.pointerId,start,pose,startAngle:pivot?Math.atan2(p[1]-pivot[1],p[0]-pivot[0]):0};try{handle.setPointerCapture(event.pointerId);}catch{}};
  handle.onpointermove=event=>{if(!drag||event.pointerId!==drag.id)return;const p=screenUV(event);if(drag.name==='body'){apply({x:drag.pose.x+p.x-drag.start.x,y:drag.pose.y+p.y-drag.start.y});}else{const uv=inverseRoot(p,drag.pose),pivot=rigDefinition.parts[drag.name].pivot;let delta=Math.atan2(uv[1]-pivot[1],uv[0]-pivot[0])-drag.startAngle;delta=Math.atan2(Math.sin(delta),Math.cos(delta));apply({[drag.name]:drag.pose[drag.name]+delta*180/Math.PI});}};
  handle.onpointerup=event=>{if(!drag||event.pointerId!==drag.id)return;drag=null;commit();};
  handle.onpointercancel=()=>{if(drag){rig.setManual(drag.pose);drag=null;sync();notify('Movimento cancelado.');}};
  handle.onlostpointercapture=()=>{if(drag){drag=null;commit();}};
  handle.onkeydown=event=>{if(!['ArrowLeft','ArrowRight','ArrowUp','ArrowDown'].includes(event.key))return;event.preventDefault();choose(name);const key=name==='body'?'rotation':name;apply({[key]:rig.manual[key]+(['ArrowLeft','ArrowDown'].includes(event.key)?-.25:.25)});commit();};
  $('#handles').append(handle);
 }
 $('#angle').oninput=event=>apply({[selected==='body'?'rotation':selected]:+event.target.value});$('#angle').onchange=commit;
 document.querySelectorAll('[data-root]').forEach(input=>{input.oninput=()=>apply({[input.dataset.root]:+input.value});input.onchange=commit;});
 $('#undo').onclick=()=>{if(!undo.length)return;stop();redo.push(copy(rig.manual));rig.setManual(undo.pop());committed=copy(rig.manual);sync();notify('Alteração desfeita.');};
 $('#redo').onclick=()=>{if(!redo.length)return;stop();undo.push(copy(rig.manual));rig.setManual(redo.pop());committed=copy(rig.manual);sync();notify('Alteração refeita.');};
 $('#reset').onclick=()=>{apply(DEFAULT);commit();notify('Pose original restaurada.');};
 $('#show-handles').onchange=()=>$('#handles').hidden=!$('#show-handles').checked;
 $('#animate').onclick=()=>{if(rig.running){stop();sync();}else{rig.setMode('idle');rig.start();$('#handles').hidden=true;$('#animate').setAttribute('aria-pressed','true');$('#animate').textContent='❚❚ Parar movimento';notify('Prévia suave da pose. Arraste um controle para editar.');}};
 $('#png').onclick=()=>{try{stop();rig.draw(0);download('king-rico-pose.png',rig.canvas.toDataURL('image/png'));notify('PNG com fundo transparente pronto para baixar.');}catch{notify('Não foi possível exportar. Tente reabrir no Chrome atualizado.');}};
 $('#save').onclick=()=>{commit();const data=fileData(rig.manual,'Pose '+(saved.length+1));saved.unshift(data);saved=saved.slice(0,20);persist();renderSaved();downloadJSON(data);if(storageAvailable)notify('Pose guardada neste aparelho e pronta para baixar.');};
 $('#import').onclick=()=>$('#pose-file').click();
 $('#pose-file').onchange=async event=>{const file=event.target.files[0];if(!file)return;try{if(file.size>32768)throw Error('Arquivo grande demais para ser uma pose.');const data=JSON.parse(await file.text()),pose=validate(data);if(!apply(pose,false))throw Error('Esta pose ultrapassa o limite da imagem.');commit();notify('Pose importada.');}catch(e){notify(e.message);}finally{event.target.value='';}};
 try{const stored=JSON.parse(localStorage.getItem(KEY)||'[]');saved=Array.isArray(stored)?stored.slice(0,20).filter(x=>{try{validate(x);return true;}catch{return false;}}):[];}catch{saved=[];}
 renderSaved();sync();['png','save','import'].forEach(id=>$('#'+id).disabled=false);notify('Pronto. Arraste os pontos ou use o controle de ângulo.');
 window.addEventListener('pagehide',event=>{if(event.persisted)rig.stop();else rig.dispose();});
}catch(e){notify('Não foi possível iniciar: '+e.message);$('#fallback').hidden=false;$('#handles').hidden=true;const image=new Image();image.src=ART_URL;image.alt='King Rico — referência aprovada';image.style.width='100%';$('#character').replaceWith(image);}
