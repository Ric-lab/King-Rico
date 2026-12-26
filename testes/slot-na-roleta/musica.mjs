// Música de fundo do teste: uma por lugar, tocada por instrumentos gravados (partituras em musica/). Entra no lugar de ui/park/circus-music.js só nesta cópia.
// O trato com o jogo é o mesmo: a linha "Música" do menu (OFF/50%/100%), o volume guardado no aparelho, a baixada no giro e nos dados, e o AudioContext
// do jogo (fc._ac), que pausa junto com menu e tabela. Só o arquivo do lugar que está na tela é baixado e fica na memória.
const KEY='fortuneCircus.music.v1',LEVELS=[0,.05,.1];
// Cada arquivo traz .4 s da própria volta antes e depois do miolo: repetindo por dentro dessas sobras, a emenda cai em som igual, com ou sem o silêncio que o MP3 põe na ponta.
const SOBRA=.4,volta=(bpm,compassos,tempos)=>compassos*tempos*60/bpm;
export const MUSICAS={
 circus:['/assets/music/roda-circus.mp3',volta(128,32,4)],
 egypt:['/assets/music/roda-egypt.mp3',volta(100,24,4)],
 paris:['/assets/music/roda-paris.mp3',volta(168,48,3)],
 'new-york':['/assets/music/roda-new-york.mp3',volta(144,32,4)],
 fuji:['/assets/music/roda-fuji.mp3',volta(96,24,4)],
 'great-wall':['/assets/music/roda-great-wall.mp3',volta(112,24,4)],
 'taj-mahal':['/assets/music/roda-taj-mahal.mp3',volta(104,24,4)],
 london:['/assets/music/roda-london.mp3',volta(112,24,4)],
 moscow:['/assets/music/roda-moscow.mp3',volta(138,32,4)],
 rio:['/assets/music/roda-rio.mp3',volta(116,28,4)],
 mediterranean:['/assets/music/roda-mediterranean.mp3',volta(138,32,4)],
 dubai:['/assets/music/roda-dubai.mp3',volta(108,24,4)],
 sydney:['/assets/music/roda-sydney.mp3',volta(112,24,4)],
 moon:['/assets/music/roda-moon.mp3',volta(207,24,9)],
 space:['/assets/music/roda-space.mp3',volta(118,30,4)]
};
export function installCircusMusic(fc){
 if(fc._music)return;
 let lvl=1;try{const v=Number(localStorage.getItem(KEY));if(localStorage.getItem(KEY)!==null&&[0,1,2].includes(v))lvl=v;}catch{}
 let bus=null,duck=false,rolling=false,quer='',atual=null,guardada=null;
 const ctx=()=>{
  try{
   if(!fc._ac){const C=window.AudioContext||window.webkitAudioContext;if(!C)return null;fc._ac=new C();}
   return fc._ac;
  }catch{return null;}
 };
 const target=()=>LEVELS[lvl]*(duck?.28:rolling?.52:1)*(document.hidden?0:1);
 const level=(ramp=.35)=>{const ac=fc._ac;if(!ac||!bus)return;const t=ac.currentTime;bus.gain.cancelScheduledValues(t);bus.gain.setTargetAtTime(Math.max(.0001,target()),t,ramp/3);};
 // O lugar que está na tela ou, enquanto nada foi trocado, o escolhido: quem abre o jogo fora do circo não baixa a música do circo antes.
 const lugar=()=>{const id=document.querySelector('.park-circus-scene')?.dataset.place||fc._fundos?.atual().id;return id&&(MUSICAS[id]?id:'circus');};
 const abre=async(ac,id)=>{
  const r=await fetch(MUSICAS[id][0],{priority:'low'});if(!r.ok)throw Error('música '+r.status);
  const dados=await r.arrayBuffer();return new Promise((ok,nao)=>ac.decodeAudioData(dados,ok,nao));
 };
 const entra=(ac,id,som,onde,s)=>{
  const src=ac.createBufferSource(),ganho=ac.createGain(),dura=MUSICAS[id][1],t=ac.currentTime;
  src.buffer=som;src.loop=true;src.loopStart=SOBRA/2;src.loopEnd=SOBRA/2+dura;
  ganho.gain.setValueAtTime(0,t);ganho.gain.linearRampToValueAtTime(1,t+s);src.connect(ganho);ganho.connect(bus);
  const ponto=SOBRA+onde%dura;src.start(0,ponto<src.loopEnd?ponto:ponto-dura);
  return{id,som,src,ganho,t,onde};
 };
 const sai=(m,s)=>{
  if(!m)return;const t=m.src.context.currentTime;
  m.ganho.gain.cancelScheduledValues(t);m.ganho.gain.setTargetAtTime(0,t,s/4);try{m.src.stop(t+s*1.5);}catch{}
 };
 // A nova só entra quando já baixou; até lá, a do lugar anterior continua.
 const troca=async()=>{
  const ac=fc._ac,id=lugar();
  if(!ac||!bus||!lvl||document.hidden||id===quer)return;
  if(!id){setTimeout(troca,250);return;}                    // o jogo ainda está montando a tela
  quer=id;if(atual?.id===id)return;
  try{
   const som=guardada?.id===id?guardada.som:await abre(ac,id),onde=guardada?.id===id?guardada.onde:0;
   if(quer!==id||fc._ac!==ac)return;
   sai(atual,1.1);atual=entra(ac,id,som,onde,atual?.6:.25);guardada=null;
  }catch{if(quer===id){quer=atual?.id||'';setTimeout(troca,15000);}}
 };
 const start=()=>{
  if(!lvl)return;const ac=ctx();if(!ac)return;
  if(!bus||bus.context!==ac){bus=ac.createGain();bus.gain.value=.0001;bus.connect(ac.destination);atual=guardada=null;quer='';}
  if(ac.state!=='running'&&!fc._paused)ac.resume().catch(()=>{});
  level(.6);troca();
 };
 const stop=()=>{level(.22);sai(atual,.3);atual=guardada=null;quer='';};
 // Aba escondida: a música para no ponto em que estava e volta dali.
 const some=()=>{
  level(.15);
  if(atual){const m=atual;guardada={id:m.id,som:m.som,onde:m.onde+m.src.context.currentTime-m.t};sai(m,.3);atual=null;}
  quer='';
 };
 // O celular só libera som num toque, e pode tomar de volta (ligação, tela apagada): todo toque confere.
 const unlock=()=>{if(lvl&&fc._ac?.state!=='running')start();};
 addEventListener('pointerdown',unlock,true);addEventListener('keydown',unlock,true);
 document.addEventListener('visibilitychange',()=>document.hidden?some():lvl&&start());
 new MutationObserver(troca).observe(document.documentElement,{subtree:true,attributes:true,attributeFilter:['data-place']});
 const resume=fc.resumeGame.bind(fc);
 fc.resumeGame=(...a)=>{const r=resume(...a);if(lvl&&fc._ac&&fc._ac.state==='suspended'&&!fc._paused)fc._ac.resume().catch(()=>{});return r;};
 const setLevel=v=>{
  lvl=v;try{localStorage.setItem(KEY,String(v));}catch{}
  if(v)start();else stop();level(.25);
  try{fc.setState({hint:v===0?'Música desligada':'Música '+(v===1?'50%':'100%')});}catch{}
 };
 const original=fc.renderVals.bind(fc);
 fc.renderVals=(...args)=>{const vals=original(...args);if(vals&&vals.menuProps)vals.menuProps={...vals.menuProps,musLvl:lvl,onMus:setLevel};return vals;};
 fc._music={setLevel,setRolling(on){rolling=on;level(on?.14:.65);},get level(){return lvl;},duck(on){duck=!!on;level(on?.22:.8);},get tocando(){return atual?.id||'';}};
 fc.musicDuck=on=>fc._music.duck(on);
 try{fc.forceUpdate?.();}catch{}
 start();
}
