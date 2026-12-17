// Música de fundo do Fortune Circus: tema alegre e saltitante de parque/circo (128 BPM, 4/4 com swing leve).
// Só som (Web Audio, sem arquivo): não muda tempo, saldo, animação nem regra. Volume próprio no menu (OFF/50%/100%),
// salvo só neste aparelho. Usa o mesmo AudioContext do jogo (fc._ac), pausando junto com menu/tabela/aba escondida.
const KEY='fortuneCircus.music.v1',LEVELS=[0,.12,.24],BPM=128,STEP=60/BPM/2,SWING=.07;
const hz=m=>440*Math.pow(2,(m-69)/12);
// 16 compassos em Dó maior (A + B alegres e cativantes, estilo parque ensolarado / Royal Match).
const CHORDS=[
 [60,64,67],[62,67,71],[60,64,69],[60,65,69],
 [60,64,67],[62,67,71],[60,65,69],[62,65,67],
 [60,65,69],[62,67,71],[64,67,71],[60,64,69],
 [62,65,69],[62,67,71],[60,64,67],[62,65,67]
];
// Baixo saltitante: [nota tempo 1, nota tempo 3, passagem no "e" do 4]
const BASS=[
 [48,55,52],[43,50,47],[45,52,48],[41,48,45],
 [48,55,52],[43,50,47],[41,48,43],[43,50,55],
 [41,48,45],[43,50,47],[40,47,43],[45,52,48],
 [50,45,48],[43,50,47],[48,55,52],[43,50,55]
];
// Melodia principal (marimba suave): pares [step 0..7 em colcheias, nota MIDI, duração em steps]
const MEL=[
 [[0,72,1],[1,76,1],[2,79,1.5],[4,81,1],[5,79,1],[6,76,1.5]],
 [[0,74,1],[1,79,1],[2,83,1.5],[4,79,1.5],[6,74,1.5]],
 [[0,76,1],[1,79,1],[2,81,1.5],[4,84,1],[5,81,1],[6,79,1.5]],
 [[0,77,1.5],[2,76,1],[3,74,1],[4,72,2],[6,74,1.5]],
 [[0,76,1],[1,79,1],[2,84,1.5],[4,83,1],[5,81,1],[6,79,1.5]],
 [[0,74,1],[1,77,1],[2,79,1.5],[4,83,1.5],[6,79,1.5]],
 [[0,77,1],[1,81,1],[2,84,1.5],[4,81,1],[5,79,1],[6,77,1.5]],
 [[0,79,2],[3,76,1],[4,74,2],[6,79,1.5]],
 // Seção B (levanta a energia e volta pro refrão)
 [[0,81,1],[1,84,1],[2,86,1.5],[4,84,1],[5,81,1],[6,77,1.5]],
 [[0,79,1],[1,83,1],[2,86,1.5],[4,83,1.5],[6,79,1.5]],
 [[0,79,1],[1,83,1],[2,88,1.5],[4,86,1],[5,83,1],[6,79,1.5]],
 [[0,81,1.5],[2,79,1],[3,76,1],[4,72,2],[6,76,1.5]],
 [[0,74,1],[1,77,1],[2,81,1.5],[4,79,1],[5,77,1],[6,74,1.5]],
 [[0,79,1],[1,83,1],[2,86,1.5],[4,88,1.5],[6,86,1.5]],
 [[0,84,2],[2,79,1],[3,81,1],[4,84,2],[6,79,1.5]],
 [[0,83,1.5],[2,79,1],[3,74,1],[4,79,1.5],[6,79,1]]
];

export function installCircusMusic(fc){
 if(fc._music)return;
 let lvl=1;try{const v=Number(localStorage.getItem(KEY));if(localStorage.getItem(KEY)!==null&&[0,1,2].includes(v))lvl=v;}catch{}
 let bus=null,lp=null,timer=0,next=0,bar=0,loop=0,duck=false,rolling=false,noise=null;
 const ctx=()=>{
  try{
   if(!fc._ac){const C=window.AudioContext||window.webkitAudioContext;if(!C)return null;fc._ac=new C();}
   return fc._ac;
  }catch{return null;}
 };
 const target=()=>LEVELS[lvl]*(duck ? .28 : rolling ? .52 : 1)*(document.hidden?0:1);
 const ensureBus=ac=>{
  if(bus&&bus.context===ac)return bus;
  lp=ac.createBiquadFilter();lp.type='lowpass';lp.frequency.value=3200;lp.Q.value=.4;
  bus=ac.createGain();bus.gain.value=.0001;lp.connect(bus);bus.connect(ac.destination);
  return bus;
 };
 const getNoise=ac=>{
  if(!noise||noise.sampleRate!==ac.sampleRate){
   noise=ac.createBuffer(1,Math.floor(ac.sampleRate*.2),ac.sampleRate);
   const ch=noise.getChannelData(0);for(let i=0;i<ch.length;i++)ch[i]=Math.random()*2-1;
  }
  return noise;
 };
 const env=(g,t,peak,att,dec)=>{g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(peak,t+att);g.gain.exponentialRampToValueAtTime(.0001,t+att+dec);};
 // Marimba com ataque suave e segundo harmônico curto.
 const marimba=(ac,m,t,v,len)=>{
  const f=hz(m);
  [[1,1,Math.min(.42,len*1.1)],[2,.13,Math.min(.14,len*.45)]].forEach(([k,a,d])=>{
   const o=ac.createOscillator(),g=ac.createGain();o.type=k===1?'triangle':'sine';o.frequency.value=f*k;
   env(g,t,v*a,.009,d);o.connect(g);g.connect(lp);o.start(t);o.stop(t+d+.04);
  });
 };
 // Sininho / flauta alegre para dobrar o refrão (dá sensação de parque festivo).
 const chime=(ac,m,t,v,len)=>{
  const f=hz(m),o=ac.createOscillator(),g=ac.createGain();o.type='sine';o.frequency.value=f;
  env(g,t,v,.006,Math.min(.5,len*1.2));o.connect(g);g.connect(lp);o.start(t);o.stop(t+Math.min(.55,len*1.3));
 };
 // Acorde ukulele/banjo leve no contratempo.
 const strum=(ac,notes,t,v)=>{
  notes.forEach((m,idx)=>{
   const at=t+idx*.011,o=ac.createOscillator(),g=ac.createGain();o.type='triangle';o.frequency.value=hz(m);
   env(g,at,v,.005,.15);o.connect(g);g.connect(lp);o.start(at);o.stop(at+.19);
  });
 };
 // Baixo saltitante (pizzicato quente).
 const bass=(ac,m,t,v,d=.26)=>{
  const f=hz(m),o=ac.createOscillator(),o2=ac.createOscillator(),g=ac.createGain(),g2=ac.createGain();
  o.type='triangle';o2.type='sine';o.frequency.value=f;o2.frequency.value=f*2;
  g2.gain.value=.25;o2.connect(g2);g2.connect(g);o.connect(g);g.connect(lp);
  env(g,t,v,.006,d);o.start(t);o2.start(t);o.stop(t+d+.04);o2.stop(t+d+.04);
 };
 // Bumbo fofo de desenho animado.
 const kick=(ac,t,v)=>{
  const o=ac.createOscillator(),g=ac.createGain();o.type='sine';
  o.frequency.setValueAtTime(125,t);o.frequency.exponentialRampToValueAtTime(48,t+.085);
  env(g,t,v,.003,.11);o.connect(g);g.connect(lp);o.start(t);o.stop(t+.14);
 };
 // Rimshot / bloco de madeira alegre nos tempos 2 e 4.
 const rim=(ac,t,v)=>{
  const o=ac.createOscillator(),g=ac.createGain();o.type='triangle';
  o.frequency.setValueAtTime(840,t);o.frequency.exponentialRampToValueAtTime(520,t+.025);
  env(g,t,v,.002,.04);o.connect(g);g.connect(lp);o.start(t);o.stop(t+.06);
 };
 // Chocalho leve com swing.
 const hat=(ac,t,v)=>{
  const s=ac.createBufferSource(),f=ac.createBiquadFilter(),g=ac.createGain();
  s.buffer=getNoise(ac);f.type='highpass';f.frequency.value=7200;
  env(g,t,v,.003,.038);s.connect(f);f.connect(g);g.connect(lp);s.start(t);s.stop(t+.06);
 };
 const stepAt=(t,s)=>t+s*STEP+(s%2===1?STEP*SWING:0);
 const playBar=(ac,t)=>{
  const i=bar%16,bright=loop%2===1;
  const [b1,b2,b3]=BASS[i];
  // Groove alegre em 4/4: bumbo em 1 e 3 (e contratempo no compasso par), rimshot em 2 e 4.
  kick(ac,stepAt(t,0),.34);kick(ac,stepAt(t,4),.30);
  if(i%2===1)kick(ac,stepAt(t,7),.16);
  rim(ac,stepAt(t,2),.14);rim(ac,stepAt(t,6),.14);
  if(i%8===7){rim(ac,stepAt(t,5),.1);rim(ac,stepAt(t,7),.15);}
  for(let s=0;s<8;s++)hat(ac,stepAt(t,s),s%2===0?.045:.075);
  // Baixo saltitante + acordes no contratempo.
  bass(ac,b1,stepAt(t,0),.38,.24);bass(ac,b2,stepAt(t,4),.34,.22);bass(ac,b3,stepAt(t,7),.24,.15);
  strum(ac,CHORDS[i],stepAt(t,2),.095);strum(ac,CHORDS[i],stepAt(t,6),.095);
  // Marimba uma oitava abaixo. Sininho discreto só nos acentos.
  MEL[i].forEach(([s,m,d])=>{
   const at=stepAt(t,s),len=d*STEP;
   marimba(ac,m-12,at,.29,len);
   if((bright||i>=8)&&s===0)chime(ac,m,at,.042,len);
  });
 };
 const BAR=STEP*8;
 const tick=()=>{
  const ac=fc._ac;if(!ac||!lvl||!bus||ac.state!=='running'||document.hidden)return;
  const now=ac.currentTime;if(next<now)next=now+.06;
  while(next<now+.45){playBar(ac,next);next+=BAR;bar++;if(bar%16===0)loop++;}
 };
 const level=(ramp=.35)=>{const ac=fc._ac;if(!ac||!bus)return;const t=ac.currentTime;bus.gain.cancelScheduledValues(t);bus.gain.setTargetAtTime(Math.max(.0001,target()),t,ramp/3);};
 const start=()=>{
  if(!lvl)return;const ac=ctx();if(!ac)return;ensureBus(ac);
  if(ac.state==='suspended'&&!fc._paused)ac.resume().catch(()=>{});
  level(.6);if(!timer)timer=setInterval(tick,80);tick();
 };
 const stop=()=>{level(.22);if(timer){clearInterval(timer);timer=0;}next=0;};
 const unlock=()=>{start();if(fc._ac&&fc._ac.state==='running'){removeEventListener('pointerdown',unlock,true);removeEventListener('keydown',unlock,true);}};
 addEventListener('pointerdown',unlock,true);addEventListener('keydown',unlock,true);
 document.addEventListener('visibilitychange',()=>{level(.15);if(!document.hidden&&lvl)start();});
 const resume=fc.resumeGame.bind(fc);
 fc.resumeGame=(...a)=>{const r=resume(...a);if(lvl&&fc._ac&&fc._ac.state==='suspended'&&!fc._paused)fc._ac.resume().catch(()=>{});return r;};
 const setLevel=v=>{
  lvl=v;try{localStorage.setItem(KEY,String(v));}catch{}
  if(v)start();else stop();level(.25);
  try{fc.setState({hint:v===0?'Música desligada':'Música '+(v===1?'50%':'100%')});}catch{}
 };
 const original=fc.renderVals.bind(fc);
 fc.renderVals=(...args)=>{const vals=original(...args);if(vals&&vals.menuProps)vals.menuProps={...vals.menuProps,musLvl:lvl,onMus:setLevel};return vals;};
 fc._music={setLevel,setRolling(on){rolling=on;level(on ? .14 : .65);},get level(){return lvl;},duck(on){duck=!!on;level(on?.22:.8);}};
 fc.musicDuck=on=>fc._music.duck(on);
 try{fc.forceUpdate?.();}catch{}
 start();
}
