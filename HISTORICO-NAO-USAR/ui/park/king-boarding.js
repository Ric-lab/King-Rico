// Adapted from KingRico.dc.html's cheer: drawn poses, 110ms opaque dissolve,
// feet anchored at 97%, and the same exponential transform smoothing (22/s).
// É o mesmo boneco do alto da slot: mesmas poses e mesmo cajado, montados por king-rig.js.
import {createKingRig} from './king-rig.js';
export const BOARDING_FRAMES=['master','cheerRise','cheer','cheerFall','land','happy'];
export const PILOT='happy';
// Dentro da cabine ele acena até o fim do voo.
export const wave=milliseconds=>milliseconds%1500<950?'cheer':'cheerRise';
// Lugar do King no quadrado do avião: metade do corpo atrás da borda da cabine.
export const SEAT={size:.62,x:.005,y:-.15};
export function celebrationPose(milliseconds){
 const p=(milliseconds%1250)/1250;
 if(p<.15)return {frame:'land',lift:0,sx:1.015,sy:.98};
 if(p<.64){const a=(p-.15)/.49;return {frame:a<.22?'cheerRise':a<.7?'cheer':'cheerFall',lift:.14*Math.sin(a*Math.PI),sx:1,sy:1};}
 if(p<.78){const squash=Math.sin((p-.64)/.14*Math.PI);return {frame:'land',lift:0,sx:1+.02*squash,sy:1-.03*squash};}
 return {frame:'happy',lift:.025*Math.sin((p-.78)/.22*Math.PI),sx:1,sy:1};
}
export const boardingAsset=frame=>`/assets/king-rico/violet-v3/${frame}.webp`;
export function boardingPose(progress){
 const p=Math.max(-1,Math.min(1,progress));
 if(p<0)return {frame:'land',sx:1.015,sy:.98};
 if(p<.2)return {frame:'cheerRise',sx:.96+.04*p/.2,sy:1.04-.04*p/.2};
 if(p<.56)return {frame:'cheer',sx:1,sy:1};
 if(p<.84)return {frame:'cheerFall',sx:1,sy:1};
 const compression=Math.sin((p-.84)/.16*Math.PI);
 return {frame:PILOT,sx:1+.02*compression,sy:1-.03*compression};
}
export function createBoardingActor(host,first='master'){
 const body=document.createElement('div');body.className='park-king-actor';host.append(body);
 const frames={};let current=null,shown=null,sx=1,sy=1;
 for(const frame of new Set([...BOARDING_FRAMES,first])){
  const image=new Image();image.src=boardingAsset(frame);image.alt='';image.dataset.f=frame;
  image.style.opacity='0';body.append(image);frames[frame]=image;image.decode?.().catch(()=>{});
 }
 const rig=createKingRig(body,frames);
 host.style.opacity='0';rig.loaded.then(()=>{host.style.opacity='';});
 function pose(frame,x=1,y=1,dt=.016){
  // O desenho com o cajado fica pronto logo depois das imagens: troca no lugar, sem esperar outra pose.
  const next=rig.frame(frames[frame]?frame:'master');
  if(next!==shown){
   for(const layer of body.children)if(layer!==next&&layer!==shown){layer.style.transition='none';layer.style.opacity='0';layer.style.zIndex='0';}
   next.style.transition='none';next.style.opacity='1';next.style.zIndex='1';
   if(shown){shown.style.zIndex='2';shown.style.transition=frame===current?'none':'opacity 110ms ease-out';void shown.offsetWidth;shown.style.opacity='0';}
   shown=next;
  }
  if(frame!==current){current=frame;host.dataset.pose=frame;}
  const smoothing=1-Math.exp(-Math.min(.05,dt)*22);sx+=(x-sx)*smoothing;sy+=(y-sy)*smoothing;
  body.style.transform=`scale(${sx},${sy})`;
 }
 pose(first);return {pose,loaded:rig.loaded};
}
