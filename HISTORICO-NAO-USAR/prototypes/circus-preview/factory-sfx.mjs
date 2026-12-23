// Original impact sounds routed through the Circus effects bus.
export function createFactorySfx(fc){
 const ok=()=>{try{return !document.hidden&&!!(fc?.gate?.()&&fc.ac?.()&&fc.out?.());}catch{return false;}};
 const tone=(f1,f2,dur,type,vol,when=0)=>{
  const ac=fc.ac(),out=fc.out(),t=ac.currentTime+when;
  const o=ac.createOscillator(),g=ac.createGain();
  o.type=type;o.frequency.setValueAtTime(f1,t);
  if(f2&&f2!==f1)o.frequency.exponentialRampToValueAtTime(f2,t+dur);
  g.gain.setValueAtTime(.0001,t);
  g.gain.exponentialRampToValueAtTime(vol,t+.008);
  g.gain.exponentialRampToValueAtTime(.0001,t+dur);
  o.connect(g);g.connect(out);o.start(t);o.stop(t+dur+.03);
 };
 const hiss=(f1,f2,q,vol,dur,when=0)=>{
  const ac=fc.ac(),out=fc.out(),t=ac.currentTime+when;
  const s=ac.createBufferSource();s.buffer=fc.noise(ac);
  const b=ac.createBiquadFilter();b.type='bandpass';b.Q.value=q;
  b.frequency.setValueAtTime(f1,t);
  if(f2&&f2!==f1)b.frequency.exponentialRampToValueAtTime(f2,t+dur);
  const g=ac.createGain();
  g.gain.setValueAtTime(.0001,t);
  g.gain.exponentialRampToValueAtTime(vol,t+.006);
  g.gain.exponentialRampToValueAtTime(.0001,t+dur);
  s.connect(b);b.connect(g);g.connect(out);s.start(t);s.stop(t+dur+.03);
 };
 const run=fn=>(...a)=>{if(!ok())return;try{fn(...a);}catch{/* never block gameplay */}};
 // Small reusable impulse responses. Each contact excites a different set
 // of resonances and a burst of grit. Render once, vary the strikes on replay.
 const samples=new Map();
 function strike(kind,rate=1,volume=1,delay=0){
  const ac=fc.ac(),source=ac.createBufferSource(),gain=ac.createGain();
  if(!samples.has(kind)){
   // duration, noise colour, attack texture, modes [Hz, decay in ms, weight]
   const [length,cut,grit,modes]={
    latch:[.083,.52,.32,[[210,17,.53],[458,13,.45],[992,9,.32],[2650,5,.17]]],
    stone:[.119,.52,1.1,[[293,14,.34],[528,9,.21],[851,12,.19],[1844,8,.14]]],
    silver:[.29,.95,.23,[[895,25,.26],[1866,48,.29],[2889,67,.25],[4227,39,.16],[6410,19,.095]]],
    scoop:[.24,.16,.68,[[128,44,.25],[397,25,.16],[729,15,.14]]],
    chime:[.45,.9,.12,[[1046.5,103,.44],[2096,65,.15],[3088,49,.19],[4936,28,.12]]]
   }[kind];
   const hz=24000,buffer=ac.createBuffer(1,Math.ceil(length*hz),hz),out=buffer.getChannelData(0);
   let low=0,seed=173;
   for(let i=0;i<out.length;i++){
    const t=i/hz;
    seed=seed*16807%2147483647;
    low+=cut*(seed/1073741824-1-low);
    const rasp=kind==='scoop' ? Math.sin(Math.PI*t/length)*(.7+.3*Math.cos(t*179)) : Math.exp(-t*(kind==='stone'?84:155));
    let value=low*grit*rasp;
    for(const [f,ms,w] of modes)value+=w*Math.sin(2*Math.PI*f*t)*Math.exp(-1000*t/ms);
    out[i]=value*Math.min(1,t*2400,(length-t)*300);
   }
   // Early reflections inside the metal tray, baked into the same buffer.
   for(const [ms,level] of [[13,.13],[23,.086],[38,.04]]){
    const lag=Math.round(ms*hz);
    for(let i=out.length-1;i>=lag;i--)out[i]+=out[i-lag]*level;
   }
   samples.set(kind,buffer);
  }
  source.buffer=samples.get(kind);
  source.playbackRate.value=rate;
  gain.gain.value=volume;
  source.connect(gain);gain.connect(fc.out());source.start(ac.currentTime+delay);
 }
 let variant=0;
 const vary=()=>[1,.961,1.034,.982,1.016][variant++%5];
 return {
  drop:run((n=1)=>{
   strike('latch',(.93+n*.044)*vary(),.16);
   strike('stone',1.44,.048,.026);
  }),
  scoop:run(()=>strike('scoop',vary(),.088)),
  rock:run(i=>{
   const rate=vary()*(.88+.058*i);
   strike('stone',rate,.128);
   strike('stone',rate*1.47,.056,.035+i*.003);
   strike('stone',rate*.78,.034,.082);
  }),
  steel:run(i=>{
   strike('silver',vary()*(.95+i*.022),.102);
   strike('silver',1.37,.035,.046);
  }),
  machine:run((route=1)=>{
   if(route===1){strike('latch',.72,.12);strike('stone',.87,.094,.034);strike('latch',.91,.073,.077);}
   else if(route===2){tone(250,640,.11,'sine',.055);tone(340,780,.08,'triangle',.025,.02);}
   else if(route===3){tone(480,1180,.12,'sine',.045);hiss(1800,3600,2.2,.028,.11);}
   else if(route===4){[1318,1568,2093].forEach((f,i)=>tone(f,f,.045,'sine',.034,i*.045));}
   else if(route===5){tone(340,520,.055,'triangle',.045);tone(680,540,.04,'sine',.028,.05);}
   else{hiss(530,165,1.2,.064,.32);tone(164,81,.21,'triangle',.038);}
  }),
  quench:run(()=>{
   hiss(4600,1550,.8,.045,.34);
  }),
  collect:run((produced=1)=>{
   strike('latch',.74,.115);
   strike('silver',.78,.105,.009);
   strike('chime',1,.128,.034);
   strike('chime',1.5,.092,.105);
   if(produced>=3)strike('chime',2,.062,.177);
  }),
  // Punchy low shake thud + metallic coin burst
  shake:run(()=>{
   tone(138,58,.13,'triangle',.12);
   hiss(650,240,1.1,.055,.11);
   [1760,2093,2637].forEach((f,i)=>tone(f,f*1.04,.05,'sine',.038,.03+i*.035));
  }),
  upgrade:run(()=>{
   [523.25,659.25,1046.5].forEach((f,i)=>tone(f,f,.12,'sine',.055,i*.055));
  }),
  stageUp:run(()=>{
   [523.25,659.25,783.99,1046.5].forEach((f,i)=>tone(f,f,.18,'sine',.065,i*.085));
   tone(2093,2637,.16,'sine',.03,.28);
  }),
 };
}
