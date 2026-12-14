// Música de fundo do Fortune Circus: valsa de carrossel gerada ao vivo (Web Audio, sem arquivo).
// Só som: não muda tempo, saldo, animação nem regra. Tem volume próprio no menu (Música OFF/50%/100%),
// separado dos efeitos, e fica salvo só neste aparelho (não mexe nas configurações da nuvem).
// Usa o mesmo AudioContext do jogo (fc._ac), então pausa junto quando o jogo pausa (menu, tabela, aba escondida).
const KEY='fortuneCircus.music.v1',LEVELS=[0,.14,.27],BPM=108,BEAT=60/BPM,BAR=BEAT*3;
const hz=m=>440*Math.pow(2,(m-69)/12);
// Harmonia de 16 compassos em Fá maior (valsa de circo clássica).
const F=[53,57,60],C7=[52,55,58],F7=[51,57,60],Bb=[53,58,62];
const HARM=[F,F,C7,C7,C7,C7,F,F,F,F7,Bb,Bb,F,C7,F,F];
const BASS=[[41,48],[41,48],[48,43],[48,43],[48,43],[48,43],[41,48],[41,48],[41,48],[41,48],[46,41],[46,41],[41,48],[48,43],[41,48],[41,41]];
// Melodia: [tempo em batidas, nota MIDI, duração em batidas]
const MEL=[
 [[0,72,1],[1,69,1],[2,72,1]],[[0,77,2],[2,76,1]],[[0,74,1],[1,70,1],[2,74,1]],[[0,76,3]],
 [[0,72,1],[1,67,1],[2,72,1]],[[0,76,1],[1,74,1],[2,72,1]],[[0,69,1],[1,72,1],[2,69,1]],[[0,65,3]],
 [[0,69,1],[1,72,1],[2,77,1]],[[0,75,2],[2,74,1]],[[0,74,1],[1,70,1],[2,74,1]],[[0,77,3]],
 [[0,72,1],[1,77,1],[2,76,1]],[[0,74,1],[1,72,1],[2,70,1]],[[0,69,1.5],[1.5,67,.5],[2,69,1]],[[0,65,2]]
];
// Contracanto discreto para a volta sem melodia (respiro, evita cansar o ouvido).
const COUNTER=[[[0,60,3]],[],[[0,58,3]],[],[[0,58,3]],[],[[0,57,3]],[],[[0,57,3]],[],[[0,58,3]],[],[[0,60,3]],[[0,58,3]],[[0,57,3]],[]];

export function installCircusMusic(fc){
 if(fc._music)return;
 let lvl=1;try{const v=Number(localStorage.getItem(KEY));if(localStorage.getItem(KEY)!==null&&[0,1,2].includes(v))lvl=v;}catch{}
 let bus=null,lp=null,timer=0,next=0,bar=0,loop=0,duck=false,noise=null;
 const ctx=()=>{
  try{
   if(!fc._ac){const C=window.AudioContext||window.webkitAudioContext;if(!C)return null;fc._ac=new C();}
   return fc._ac;
  }catch{return null;}
 };
 const target=()=>LEVELS[lvl]*(duck?.35:1)*(document.hidden?0:1);
 const ensureBus=ac=>{
  if(bus&&bus.context===ac)return bus;
  lp=ac.createBiquadFilter();lp.type='lowpass';lp.frequency.value=5200;lp.Q.value=.3;
  bus=ac.createGain();bus.gain.value=.0001;lp.connect(bus);bus.connect(ac.destination);
  return bus;
 };
 const env=(ac,g,t,peak,att,dec)=>{g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(peak,t+att);g.gain.exponentialRampToValueAtTime(.0001,t+att+dec);};
 // Caixinha de música: fundamental + parciais inarmônicos curtos.
 const box=(ac,m,t,v,len)=>{[[1,1,len],[3,.18,len*.35],[4.2,.07,len*.2]].forEach(([k,a,d])=>{
  const o=ac.createOscillator(),g=ac.createGain();o.type='sine';o.frequency.value=hz(m)*k;env(ac,g,t,v*a,.006,d);o.connect(g);g.connect(lp);o.start(t);o.stop(t+d+.05);});};
 // Calíope (órgão de circo) macio: triângulo com vibrato leve.
 const calliope=(ac,m,t,v,len)=>{const o=ac.createOscillator(),o2=ac.createOscillator(),vib=ac.createOscillator(),vg=ac.createGain(),g=ac.createGain(),g2=ac.createGain();
  o.type='triangle';o2.type='sine';o.frequency.value=hz(m);o2.frequency.value=hz(m)*2;vib.frequency.value=5.4;vg.gain.value=hz(m)*.006;vib.connect(vg);vg.connect(o.frequency);vg.connect(o2.frequency);
  g2.gain.value=.22;o2.connect(g2);g2.connect(g);o.connect(g);g.connect(lp);
  g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(v,t+.03);g.gain.setValueAtTime(v,t+Math.max(.04,len-.08));g.gain.exponentialRampToValueAtTime(.0001,t+len+.12);
  [o,o2,vib].forEach(x=>{x.start(t);x.stop(t+len+.2);});};
 const pah=(ac,notes,t,v)=>notes.forEach(m=>{const o=ac.createOscillator(),g=ac.createGain();o.type='triangle';o.frequency.value=hz(m);env(ac,g,t,v,.008,.2);o.connect(g);g.connect(lp);o.start(t);o.stop(t+.26);});
 const oom=(ac,m,t,v)=>{const o=ac.createOscillator(),o2=ac.createOscillator(),g=ac.createGain(),g2=ac.createGain();o.type='triangle';o2.type='sine';o.frequency.value=hz(m);o2.frequency.value=hz(m)*2;
  g2.gain.value=.35;o2.connect(g2);g2.connect(g);o.connect(g);g.connect(lp);env(ac,g,t,v,.01,.42);[o,o2].forEach(x=>{x.start(t);x.stop(t+.5);});};
 const shaker=(ac,t,v)=>{
  if(!noise||noise.sampleRate!==ac.sampleRate){noise=ac.createBuffer(1,Math.floor(ac.sampleRate*.2),ac.sampleRate);const ch=noise.getChannelData(0);for(let i=0;i<ch.length;i++)ch[i]=Math.random()*2-1;}
  const s=ac.createBufferSource(),f=ac.createBiquadFilter(),g=ac.createGain();s.buffer=noise;f.type='highpass';f.frequency.value=6500;env(ac,g,t,v,.004,.05);s.connect(f);f.connect(g);g.connect(lp);s.start(t);s.stop(t+.08);
 };
 const playBar=(ac,t)=>{
  const i=bar%16,mode=loop%4;
  const [r,fifth]=BASS[i];oom(ac,i%2?fifth:r,t,.5);
  pah(ac,HARM[i],t+BEAT,.12);pah(ac,HARM[i],t+BEAT*2,.1);
  shaker(ac,t+BEAT,.05);shaker(ac,t+BEAT*2,.04);if(i%4===3)shaker(ac,t+BEAT*2.5,.03);
  if(mode===2){COUNTER[i].forEach(([b,m,d])=>calliope(ac,m,t+b*BEAT,.1,d*BEAT));return;}
  MEL[i].forEach(([b,m,d])=>{
   const at=t+b*BEAT,len=d*BEAT;
   if(mode===0)box(ac,m,at,.3,Math.max(.6,len*1.2));
   else if(mode===1)calliope(ac,m,at,.16,len*.92);
   else box(ac,m+12,at,.2,Math.max(.5,len));
  });
 };
 const tick=()=>{
  const ac=fc._ac;if(!ac||!lvl||!bus||ac.state!=='running'||document.hidden)return;
  const now=ac.currentTime;if(next<now)next=now+.08;
  while(next<now+.5){playBar(ac,next);next+=BAR;bar++;if(bar%16===0)loop++;}
 };
 const level=(ramp=.4)=>{const ac=fc._ac;if(!ac||!bus)return;const t=ac.currentTime;bus.gain.cancelScheduledValues(t);bus.gain.setTargetAtTime(Math.max(.0001,target()),t,ramp/3);};
 const start=()=>{
  if(!lvl)return;const ac=ctx();if(!ac)return;ensureBus(ac);
  if(ac.state==='suspended'&&!fc._paused)ac.resume().catch(()=>{});
  level(.8);if(!timer)timer=setInterval(tick,90);tick();
 };
 const stop=()=>{level(.25);if(timer){clearInterval(timer);timer=0;}next=0;};
 // Navegadores só liberam áudio depois de um toque: começa no primeiro toque ou tecla.
 const unlock=()=>{start();if(fc._ac&&fc._ac.state==='running'){removeEventListener('pointerdown',unlock,true);removeEventListener('keydown',unlock,true);}};
 addEventListener('pointerdown',unlock,true);addEventListener('keydown',unlock,true);
 document.addEventListener('visibilitychange',()=>{level(.15);if(!document.hidden&&lvl)start();});
 // O jogo só retoma o áudio quando os efeitos estão ligados; a música retoma sozinha também.
 const resume=fc.resumeGame.bind(fc);
 fc.resumeGame=(...a)=>{const r=resume(...a);if(lvl&&fc._ac&&fc._ac.state==='suspended'&&!fc._paused)fc._ac.resume().catch(()=>{});return r;};
 const setLevel=v=>{
  lvl=v;try{localStorage.setItem(KEY,String(v));}catch{}
  if(v)start();else stop();level(.3);
  try{fc.setState({hint:v===0?'Música desligada':'Música '+(v===1?'50%':'100%')});}catch{}
 };
 const original=fc.renderVals.bind(fc);
 fc.renderVals=(...args)=>{const vals=original(...args);if(vals&&vals.menuProps)vals.menuProps={...vals.menuProps,musLvl:lvl,onMus:setLevel};return vals;};
 fc._music={setLevel,get level(){return lvl;},duck(on){duck=!!on;level(on?.25:.9);}};
 fc.musicDuck=on=>fc._music.duck(on);
 try{fc.forceUpdate?.();}catch{}
 start();
}
