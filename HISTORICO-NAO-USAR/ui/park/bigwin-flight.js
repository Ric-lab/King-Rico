import economy from '../../cloud/prize-tier.cjs';
// Presentation of a committed result. No RNG, wallet mutations or extra reward.
import {BOARDING_FRAMES,SEAT,boardingAsset,boardingPose,celebrationPose,createBoardingActor,wave} from './king-boarding.js';
const PLANE='/assets/circus/bonus-plane.webp';
export function flightValue(amount,bet,progress){
 const p=Math.max(0,Math.min(1,progress)),multiple=Math.max(1,amount/bet);
 return {multiple:p===1?multiple:Math.pow(multiple,p),amount:p===1?amount:Math.min(amount,bet*Math.pow(multiple,p))};
}
export function flightAltitude(multiple,progress){return Math.max(0,Math.min(1,Math.log2(Math.max(5,multiple)/5)/Math.log2(20)))*Math.max(0,Math.min(1,progress));}
// One quadratic curve drives both the airplane heading and its visible trail.
export function flightCurve(width,height,startX,startY,progress){
 const p=Math.max(0,Math.min(1,progress)),ox=width*.04,oy=height*.84,ex=width*.76,ey=Math.max(210,height*.25),join=.6;
 const cx=(startX-(1-join)**2*ox-join**2*ex)/(2*(1-join)*join),cy=(startY-(1-join)**2*oy-join**2*ey)/(2*(1-join)*join);
 const t=join+(1-join)*(1-(1-p)**2),u=1-t,x=u*u*ox+2*u*t*cx+t*t*ex,y=u*u*oy+2*u*t*cy+t*t*ey;
 const angle=Math.atan2(u*(cy-oy)+t*(ey-cy),u*(cx-ox)+t*(ex-cx))*180/Math.PI;
 return {x,y,angle,path:`M ${ox} ${oy} Q ${ox+t*(cx-ox)} ${oy+t*(cy-oy)},${x} ${y}`,baseline:oy};
}
export function installBigWinFlight(fc){
 const nativePrize=fc.showPrize.bind(fc),nativeDismiss=fc.dismissWin.bind(fc),nativeSpin=fc.spin.bind(fc);
 for(const src of [PLANE,'/assets/circus/flight-scenery-atlas.webp','/assets/circus/flight-cloud-bank.webp',...BOARDING_FRAMES.map(boardingAsset)]){const image=new Image();image.src=src;image.decode?.().catch(()=>{});}
 fc.spin=()=>{if(!fc._parkBigWinFlight)nativeSpin();};
 fc.dismissWin=()=>{if(!fc._parkBigWinFlight)nativeDismiss();};
 fc.showPrize=(amount,title,then,chains,stake=fc.bet())=>{
  if(fc._parkBigWinFlight)return;
  const prizeTier=economy.tier(amount,stake);
  if(prizeTier.id==='regular')return nativePrize(amount,title,then,chains);
  const source=document.querySelector('.park-mascot [data-f="master"]');
  if(!source?.getBoundingClientRect().width)return nativePrize(amount,title,then,chains);
  const body=source.closest('[data-k=body]'),sourceRect=source.getBoundingClientRect(),previous=document.activeElement;
  const scene=document.createElement('div');scene.className='park-bigwin-flight';scene.dataset.phase='approach';
  scene.setAttribute('role','region');scene.setAttribute('aria-label','Voo do grande prêmio');
  scene.innerHTML=`<div class="park-bigwin-sky"><div class="park-flight-ground"></div><div class="park-flight-highsky"></div><div class="park-flight-space"><div class="park-flight-stars"></div></div><div class="park-flight-clouds"><i></i><i></i><i></i><i></i><i></i></div><div class="park-flight-clouds-near"><i></i><i></i></div></div><svg class="park-flight-trail" aria-hidden="true"><path class="park-flight-trail-area"></path><path class="park-flight-trail-line"></path></svg><div class="park-bigwin-plane"><div class="park-bigwin-propeller" aria-hidden="true"><i class="park-propeller-disc"></i><img class="park-propeller-rotor park-propeller-ghost" src="${PLANE}" alt=""><img class="park-propeller-rotor" src="${PLANE}" alt=""></div><img src="${PLANE}" alt="Avião do King Rico"><div class="park-bigwin-pilot" role="img" aria-label="King Rico pilotando" hidden></div><img class="park-bigwin-front" src="${PLANE}" alt=""></div><div class="park-bigwin-jumper" role="img" aria-label="King Rico pulando para o avião"></div><div class="park-bigwin-score" role="status"><span>${prizeTier.label}</span><b data-flight-amount></b></div>`;
  const inert=[...document.body.children].filter(e=>!e.matches('script,style')).map(e=>[e,e.inert]);inert.forEach(([e])=>e.inert=true);document.body.append(scene);
  const streaks=matchMedia('(prefers-reduced-motion: reduce)').matches?[]:Array.from({length:12},(_,k)=>{const s=document.createElement('i');s.style.cssText=`position:absolute;left:0;top:0;width:${k%3?2:3}px;height:${70+k%4*30}px;border-radius:3px;background:linear-gradient(transparent,rgba(255,255,255,.9),transparent);pointer-events:none;opacity:0;z-index:1`;scene.querySelector('.park-bigwin-sky').append(s);return s;});
  const plane=scene.querySelector('.park-bigwin-plane'),pilot=scene.querySelector('.park-bigwin-pilot'),jumper=scene.querySelector('.park-bigwin-jumper'),score=scene.querySelector('.park-bigwin-score');
  const amountNode=scene.querySelector('[data-flight-amount]'),trail=scene.querySelector('.park-flight-trail-line'),trailArea=scene.querySelector('.park-flight-trail-area');
  const showing=[...body.querySelectorAll('[data-rig-pose],[data-f]')].sort((a,b)=>Number(getComputedStyle(b).opacity)-Number(getComputedStyle(a).opacity))[0]?.dataset;
  const jumpActor=createBoardingActor(jumper,showing?.rigPose||showing?.f),pilotActor=createBoardingActor(pilot);
  jumper.style.cssText=`width:${sourceRect.width}px;height:${sourceRect.height}px;transform:translate(${sourceRect.x}px,${sourceRect.y}px)`;
  const width=innerWidth,height=innerHeight,size=Math.min(260,width*.62,height*.33),catchX=sourceRect.x+sourceRect.width/2,catchY=Math.min(height*.53,sourceRect.bottom+65),endX=width*.76,endY=Math.max(210,height*.25);
  const maximum=amount/stake,climbDuration=4400+flightAltitude(maximum,1)*1800,resultAt=2600+climbDuration,returnAt=resultAt+2100,endAt=returnAt+800;
  const reduced=matchMedia('(prefers-reduced-motion: reduce)').matches,speed=reduced ? .65 : 1;let jumped=false,airborne=false;
  let frame,elapsed=0,last=performance.now(),ended=false,rank=-1,jumpStart,slammed=false;
  fc._parkBigWinFlight=true;fc._afterWin=then;fc._afterWinChains=!!chains;
  clearInterval(fc.counter);fc.setState({showWin:true,winTitle:title,winBigText:null,displayWin:0,winSub:'',coins:false,shake:'none'});
  plane.style.width=size+'px';plane.style.height=size+'px';
  const mascot=source.closest('.park-mascot'),originalMascotVisibility=mascot.style.visibility;
  const originalVisibility=body.style.visibility;jumpActor.loaded.then(()=>{if(!ended)body.style.visibility='hidden';});
  scene.style.setProperty('--flight-amount-size',Math.min(96,width*.88/(('+'+fc.money(amount)).length*.55))+'px');
  function restore(){mascot.style.visibility=originalMascotVisibility;body.style.visibility=originalVisibility;inert.forEach(([e,v])=>e.inert=v);scene.remove();fc._parkBigWinFlight=false;if(previous?.isConnected)previous.focus({preventScroll:true});}
  function finish(){
   if(ended)return;ended=true;clearTimeout(safety);cancelAnimationFrame(frame);
   engine?.stop();engine=null;try{fc.sfxBank?.();}catch{}
   window.removeEventListener('pagehide',hide);
   restore();fc.setState({displayWin:amount});fc._parkPrizeOrigin=true;
   nativeDismiss();fc._parkPrizeOrigin=false;
  }
  // Independent of animation support, RAF throttling and image decoding.
  let engine=null;const safety=setTimeout(finish,20000);
  const lerp=(a,b,p)=>a+(b-a)*p,smooth=p=>p*p*(3-2*p),clamp=p=>Math.max(0,Math.min(1,p));
  const buzz=p=>{try{fc.buzz?fc.buzz(p):navigator.vibrate?.(p);}catch{}};
  const coinBurst=()=>{if(reduced)return;const sr=scene.getBoundingClientRect(),r=amountNode.getBoundingClientRect(),cx=r.left+r.width/2-sr.left,cy=r.top+r.height/2-sr.top;
   for(let i=0;i<16;i++){const c=document.createElement('img'),s=24+Math.random()*24,dx=(Math.random()-.5)*width,up=height*(.18+Math.random()*.26);c.src='/assets/symbols/sym-coin.webp';c.alt='';c.style.cssText=`position:absolute;left:${cx-s/2}px;top:${cy-s/2}px;width:${s}px;height:${s}px;z-index:3;pointer-events:none`;scene.append(c);
    c.animate([{transform:'translate(0,0) scale(.3)',opacity:0},{transform:`translate(${dx*.55}px,${-up}px) scale(1) rotate(${(Math.random()-.5)*360}deg)`,opacity:1,offset:.38},{transform:`translate(${dx}px,${height*.7}px) scale(.85) rotate(${(Math.random()-.5)*720}deg)`,opacity:.2}],{duration:1300+Math.random()*700,delay:i*30,easing:'cubic-bezier(.2,.65,.45,1)',fill:'both'}).onfinish=()=>c.remove();}};
  const place=(x,y,angle,scale)=>{plane.style.transform=`translate(${x-size*.515}px,${y-size*.42}px) rotate(${angle}deg) scale(${scale})`;};
  function tick(now){
   if(ended)return;
   const dt=Math.min(100,now-last);last=now;if(!document.hidden)elapsed+=dt/speed;
   const t=elapsed;let x,y,angle=-12,scale=1;
   if(t<1500){const p=smooth(t/1500);x=lerp(-size*.6,catchX,p);y=lerp(height*.89,catchY,p);
    const pose=celebrationPose(t),scale=lerp(1,1.12,smooth(clamp(t/450))),w=sourceRect.width*scale,h=sourceRect.height*scale;
    jumpStart={x:sourceRect.x-(w-sourceRect.width)/2,y:sourceRect.bottom-h-pose.lift*h,width:w,height:h};
    jumpActor.pose(pose.frame,pose.sx,pose.sy,dt/1000);scene.dataset.phase=t>=1250?'anticipating':'approach';
    jumper.style.cssText=`width:${w}px;height:${h}px;transform:translate(${jumpStart.x}px,${jumpStart.y}px)`;
   }
   else if(t<2600){x=catchX;y=catchY;angle=-8;
    const p=clamp((t-1500)/1100),pw=size*SEAT.size,ph=pw,a=-8*Math.PI/180,dx=catchX+(Math.cos(a)*SEAT.x-Math.sin(a)*SEAT.y)*size-pw/2,dy=catchY+(Math.sin(a)*SEAT.x+Math.cos(a)*SEAT.y)*size-ph/2;
    scene.dataset.phase='boarding';
    if(!jumped){jumped=true;try{fc.tone?.(330,.12,'triangle',.13);fc.tone?.(494,.14,'triangle',.11,.07);fc.bell?.(1318.5,.26,.07,.13);fc.bell?.(1760,.18,.04,.19);buzz([40,30,60]);}catch{}}
    const pose=boardingPose(p);
    const from=jumpStart||sourceRect,w=lerp(from.width,pw,p),h=lerp(from.height,ph,p),jx=lerp(from.x,dx,p),jy=lerp(from.y,dy,p)-Math.sin(p*Math.PI)*(reduced?20:72),turn=-8*p+Math.sin(p*Math.PI)*-14;
    // Na descida ele já está no avião: as pernas somem atrás da borda da cabine.
    const inside=p>.6;jumper.hidden=inside;pilot.hidden=!inside;
    if(inside){
     const ox=jx+w/2-dx-pw/2,oy=jy+h/2-dy-ph/2;
     pilotActor.pose(pose.frame,pose.sx,pose.sy,dt/1000);
     pilot.style.transformOrigin='50% 50%';pilot.style.transform=`translate(${Math.cos(a)*ox+Math.sin(a)*oy}px,${Math.cos(a)*oy-Math.sin(a)*ox}px) rotate(${turn+8}deg) scale(${w/pw})`;
    }else{
     jumpActor.pose(pose.frame,pose.sx,pose.sy,dt/1000);
     jumper.style.cssText=`width:${w}px;height:${h}px;transform:translate(${jx}px,${jy}px) rotate(${turn}deg)`;
    }
   }else{
    if(!airborne){airborne=true;try{fc.tone?.(98,.26,'sine',.3);fc.tone?.(147,.2,'triangle',.14,.02);fc.bell?.(392,.22,.07,.05);buzz([120,40,170]);}catch{}try{fc.hap('winMid');fc.sfxTakeoff?.();engine=fc.sfxEngine?.()||null;}catch{}}
    mascot.style.visibility='hidden';jumper.hidden=true;pilot.hidden=false;scene.classList.add('is-climbing');score.classList.add('is-visible');
    const settle=clamp((t-2600)/300),compression=Math.sin(settle*Math.PI);
    pilotActor.pose(t<resultAt?wave(t-2600):'cheer',1+.02*compression-.008*Math.sin(t*.0022),1-.03*compression+.012*Math.sin(t*.0022),dt/1000);
    const p=clamp((t-2600)/climbDuration),altitude=flightAltitude(maximum,p),pose=flightCurve(width,height,catchX,catchY,p);
    scale=lerp(1,.42,smooth(p));x=pose.x;y=pose.y;angle=Math.min(-14,lerp(-8,pose.angle,smooth(clamp((t-2600)/650))));if(p>=1)angle=-16;if(!reduced){const live=clamp((t-2600)/400);y+=Math.sin(t*.0055)*7*live;x+=Math.sin(t*.0031)*4*live;angle+=Math.sin(t*.0047)*2.6*live+(Math.random()-.5)*.8*live*(1-p);}
    if(!reduced){const a=angle*Math.PI/180,L=size*scale*.4,tx=x-Math.cos(a)*L,ty=y-Math.sin(a)*L,ox=0,oy=pose.baseline,D=Math.hypot(tx-ox,oy-ty),path=`M ${ox} ${oy} C ${ox+D*.05} ${oy-D*.45},${tx-Math.cos(a)*D*.42} ${ty-Math.sin(a)*D*.42},${tx} ${ty}`;trail.setAttribute('d',path);trailArea.setAttribute('d',`${path} L ${tx} ${oy} L ${ox} ${oy} Z`);} // rastro sobe da esquerda (íngreme no começo) e entra na cauda na direção do nariz — nunca por cima do avião
    scene.style.setProperty('--flight-high',String(clamp(altitude*2)));
    scene.style.setProperty('--flight-space',String(smooth(clamp((altitude-.45)/.4))));
    scene.style.setProperty('--flight-cloud-y',(p*height*3.4)+'px');scene.style.setProperty('--flight-star-y',(p*height*.45)+'px');
    scene.style.setProperty('--flight-near-y',(p*height*5.2)+'px');scene.style.setProperty('--flight-ground-x',(-(t-2600)*.32)+'px');scene.style.setProperty('--flight-ground-y',((1-(1-p)**2.2)*height*1.2)+'px');
    // Integrate the decreasing speed, so streaks never reverse or pop into view.
    streaks.forEach((s,k)=>{
     const travel=climbDuration*(p-.42*p*p)*(1+k%3*.28);
     const yy=(k*137+travel)%(height+180)-170;
     s.style.transform=`translate(${(k*97)%width}px,${yy}px)`;
     s.style.opacity=String(.31*(1-p)*smooth(clamp(p*8)));
    });
    scene.dataset.altitude=altitude>.72?'space':altitude>.3?'stratosphere':'sky';
    const phase=t>returnAt?'returning':p<1?'climbing':'result';
    if(scene.dataset.phase!==phase)scene.dataset.phase=phase;
    if(p>=1&&!slammed){slammed=true;try{fc.sfxWin?.(true);[523.25,659.25,783.99,1046.5].forEach((f,i)=>fc.bell(f,.7,.07,i*.04));fc.tone?.(130.81,.8,'triangle',.12);fc.tone?.(65.41,.8,'sine',.12);buzz([80,40,160]);}catch{}coinBurst();
    }
    const value=flightValue(amount,stake,1-Math.pow(1-p,1.8));const label='+'+fc.money(Math.round(value.amount*100)/100);if(amountNode.textContent!==label)amountNode.textContent=label;
    engine?.set(p);const n=Math.floor(p*16);if(n!==rank&&n<16){rank=n;try{const CH=[[261.63,329.63,392,523.25],[349.23,440,523.25,698.46],[392,493.88,587.33,783.99],[523.25,659.25,783.99,1046.5]],B=[130.81,174.61,196,261.63],c=Math.floor(n/4),f=CH[c][n%4];fc.pluck?.(f,.12,.38);fc.bell(f*2,.1,.01,.01);if(n%4===0){fc.tone?.(B[c],.6,'triangle',.09);CH[c].slice(0,3).forEach(q=>fc.tone?.(q/2,.75,'sine',.03));}}catch{}if(!reduced)amountNode.animate?.([{transform:'scale(1)'},{transform:'scale(1.14)'},{transform:'scale(1)'}],{duration:260,easing:'ease-out'});}
    if(t>returnAt){const p=smooth(clamp((t-returnAt)/800));x=lerp(endX,width+size,p);y=lerp(endY,-size*.5,p);angle=Math.atan2(-size*.5-endY,width+size-endX)*180/Math.PI;scene.style.opacity=String(1-p);}
    if(t>=endAt){finish();return;}
   }
   // O nariz sobe quase em pé; o King acompanha só uma parte, para o rosto não deitar.
   if(airborne){pilot.style.transformOrigin='50% 70%';pilot.style.transform=`rotate(${(-.4*(angle+8)).toFixed(2)}deg)`;}
   place(x,y,angle,scale);frame=requestAnimationFrame(tick);
  }
  scene.querySelector('.park-bigwin-plane>img').onerror=finish;
  function hide(){if(!ended){ended=true;clearTimeout(safety);cancelAnimationFrame(frame);engine?.stop();restore();}}
  window.addEventListener('pagehide',hide,{once:true});
  frame=requestAnimationFrame(tick);
 };
}
