// Web Audio SFX for the Factory 3D, calibrated from Coins Clicker & Coin Station acoustics.
// Routes through the Circus audio bus (fc.out) and respects SFX volume / mute.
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
 const penta=[523.25,659.25,783.99,880,1046.5];
 return {
  // Tactile thump (180-220Hz) + bright coin-clink shimmer (2.6-4.2kHz)
  drop:run((n=1)=>{
   const idx=Math.max(0,Math.min(4,n-1));
   tone(215+idx*16,115,.048,'triangle',.09);
   tone(penta[idx],penta[idx]*1.01,.075,'sine',.055,.006);
   tone(2637+idx*340,4186,.032,'sine',.03,.004);
  }),
  rock:run(i=>{
   tone(164+i*9,82,.069,'triangle',.067);
   hiss(1650+i*95,480,1.3,.054,.065);
   hiss(1150,640,2,.024,.04,.051);
  }),
  steel:run(i=>{
   const f=1175+i*63;
   tone(f,f*.997,.14,'sine',.031);
   tone(f*2.71,f*2.69,.065,'sine',.014);
   hiss(4300,2600,1.6,.024,.03);
  }),
  machine:run((route=1)=>{
   if(route===1){tone(155,92,.06,'triangle',.05);hiss(900,420,1.6,.024,.055);}
   else if(route===2){tone(250,640,.11,'sine',.055);tone(340,780,.08,'triangle',.025,.02);}
   else if(route===3){tone(480,1180,.12,'sine',.045);hiss(1800,3600,2.2,.028,.11);}
   else if(route===4){[1318,1568,2093].forEach((f,i)=>tone(f,f,.045,'sine',.034,i*.045));}
   else if(route===5){tone(340,520,.055,'triangle',.045);tone(680,540,.04,'sine',.028,.05);}
   else{hiss(2400,4400,1.4,.04,.11);tone(780,1120,.06,'sine',.022,.02);}
  }),
  // Rising pentatonic coin-chime cascade on bar collection
  collect:run((produced=1)=>{
   const notes=Math.min(4,Math.max(1,produced));
   const seq=[659.25,880,1046.5,1318.5,1760];
   for(let i=0;i<notes;i++)tone(seq[i],seq[i],.11,'sine',.052,i*.048);
   tone(3136,3136,.07,'sine',.024,notes*.042);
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
