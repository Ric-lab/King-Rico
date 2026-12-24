// Moeda da slot: arte girada no Blender (art-source/king-rico-coin), voo rápido e som de metal.
// O pagamento continua no jogo; aqui só mudam o desenho, o tempo e o som do voo.
const COIN='/assets/symbols/coin-spin-v1.webp',FRAMES=24,COLS=6,CELL=128;

// Metal batendo: parciais inarmônicas, cada uma some no seu tempo, com um estalo curto no ataque.
const PARTIALS=[[1,1,.20],[1.503,.5,.15],[2.27,.42,.11],[3.11,.26,.07],[4.36,.16,.045]];
export function ping(rate,hz,{seconds=.32,ring=1,gain=1}={}){
 const n=Math.floor(rate*seconds),out=new Float32Array(n);
 for(const [ratio,level,decay] of PARTIALS)for(const drift of [-.0016,.0016]){
  const w=2*Math.PI*hz*ratio*(1+drift)/rate,k=1/(rate*decay*ring);
  if(hz*ratio*(1+drift)<rate*.45)for(let i=0;i<n;i++)out[i]+=.5*level*Math.sin(w*i)*Math.exp(-i*k);
 }
 for(let i=0;i<rate*.004;i++)out[i]+=(Math.random()*2-1)*.5*(1-i/(rate*.004));
 let peak=0;for(const v of out)peak=Math.max(peak,Math.abs(v));
 const fade=rate*.03,attack=rate*.0008;
 for(let i=0;i<n;i++)out[i]*=gain/peak*Math.min(1,i/attack,(n-i)/fade);
 return out;
}
// Escala pentatônica: qualquer sobreposição continua afinada com a música.
export const NOTES=[1568,1760,2093,2349,2637,3136];

export function installCoins(fc,from,reduced){
 const sheet=new Image();sheet.src=COIN;
 const buffers=new Map();let lastPing=0;
 function buffer(ac,key,make){
  if(!buffers.has(key)){const data=make(ac.sampleRate),b=ac.createBuffer(1,data.length,ac.sampleRate);b.copyToChannel(data,0);buffers.set(key,b);}
  return buffers.get(key);
 }
 function play(key,make,volume,delay=0,rate=1){
  try{
   const ac=fc.ac(),out=fc.out();if(!ac||!fc.gate())return;
   const source=ac.createBufferSource(),gain=ac.createGain();
   source.buffer=buffer(ac,key,make);gain.gain.value=volume;source.playbackRate.value=rate;
   source.connect(gain);gain.connect(out);source.start(ac.currentTime+delay);
  }catch{}
 }
 const coin=(i,volume,delay)=>play('p'+i,r=>ping(r,NOTES[i]),volume,delay);
 const chime=(i,volume,delay)=>play('c'+i,r=>ping(r,NOTES[i],{seconds:.95,ring:3.4}),volume,delay);
 // Sopro que sobe junto com as moedas.
 const whoosh=r=>{
  const n=Math.floor(r*.38),o=new Float32Array(n);let low=0,band=0;
  for(let i=0;i<n;i++){const u=i/n,f=2*Math.sin(Math.PI*(500+3600*u*u)/r);low+=f*band;band+=f*((Math.random()*2-1)-low-.7*band);o[i]=band*Math.sin(Math.PI*Math.sqrt(u))*.5;}
  return o;
 };
 // Impacto curto e grave, com corpo no alto-falante do celular (queda de 330 para 150 Hz).
 const thump=r=>{const n=Math.floor(r*.2),o=new Float32Array(n);let a=0;for(let i=0;i<n;i++){const t=i/r;a+=2*Math.PI*(150+180*Math.exp(-t*38))/r;o[i]=(Math.sin(a)+.3*Math.sin(2*a))*Math.exp(-t*21)*Math.min(1,i/40)*Math.min(1,(n-i)/400);}return o;};

 // Trinca: corrida de sinos agudos e, logo depois, a pancada grave que dá o peso.
 const BELLS=[784,1047,1319,1568],STEPS=[1,9/8,5/4,3/2,5/3,2];
 const bell=i=>r=>ping(r,BELLS[i],{seconds:.7,ring:2.6});
 const boom=r=>{const n=Math.floor(r*.42),o=new Float32Array(n);let a=0;for(let i=0;i<n;i++){const t=i/r;a+=2*Math.PI*(74+170*Math.exp(-t*26))/r;o[i]=(Math.sin(a)+.45*Math.sin(2*a)+.22*Math.sin(3*a))*.7*Math.exp(-t*9)*Math.min(1,i/60)*Math.min(1,(n-i)/900);}return o;};

 // Explosão: a carga sobe por 0,6 s e a pancada tem estalo, corpo no alto-falante do celular e cauda que se apaga.
 const charge=r=>{const n=Math.floor(r*.62),o=new Float32Array(n);let a=0,b=0;for(let i=0;i<n;i++){const u=i/n,trem=.72+.28*Math.sin(2*Math.PI*(9+17*u)*i/r);a+=2*Math.PI*(210+900*u*u)/r;b+=2*Math.PI*(316+1350*u*u)/r;o[i]=(Math.sin(a)+.5*Math.sin(b)+.18*Math.sin(2*a))*.42*trem*u*Math.min(1,(n-i)/160);}return o;};
 const blast=r=>{
  const n=Math.floor(r*1.05),o=new Float32Array(n);let a=0,low=0,mid=0,peak=0;
  for(let i=0;i<n;i++){
   const t=i/r,air=Math.random()*2-1;
   low+=(air-low)*Math.min(1,2*Math.PI*(320+5200*Math.exp(-t*9))/r);mid+=(low-mid)*.55;
   a+=2*Math.PI*(62+210*Math.exp(-t*17))/r;
   o[i]=(Math.sin(a)+.55*Math.sin(2*a)+.3*Math.sin(3*a))*1.1*Math.exp(-t*6.5)+mid*2.2*Math.exp(-t*4.6)+air*.7*Math.exp(-t*70);
   o[i]=Math.tanh(o[i]*1.3);peak=Math.max(peak,Math.abs(o[i]));
  }
  for(let i=0;i<n;i++)o[i]*=Math.min(1,i/20)*Math.min(1,(n-i)/2400)/peak;
  return o;
 };

 fc._coinFrom=from;
 fc._coinPace={
  // O jorro inteiro sai em até meio segundo, sejam 14 ou 32 moedas.
  gap:n=>Math.min(34,500/n),burst:190,flight:430,spread:.85,reach:1.35,
  start(){lastPing=0;play('w',whoosh,.09);coin(1,.05,.02);coin(3,.045,.075);},
  land(k,n){
   if(k===n){[0,2,4].forEach((i,j)=>chime(i,.085,j*.032));play('t',thump,.12);fc.hap?.('tap');return;}
   // Moedas demais juntas viram chiado: no máximo uma batida a cada 42 ms.
   const now=performance.now();if(now-lastPing<42)return;lastPing=now;
   coin(Math.min(5,Math.floor(k/n*6)),.075+.02*Math.random());
  }
 };
 const plain=fc.coinCanvas.bind(fc);
 fc.coinCanvas=layer=>{
  const base=plain(layer);if(!base)return base;
  const canvas=layer.querySelector('canvas[data-coin-flight]'),x=canvas.getContext('2d'),before=new Map();
  return {...base,draw(list){
   if(!sheet.naturalWidth)return base.draw(list);
   if(!list.length){before.clear();canvas.style.display='none';return;}
   canvas.style.display='block';
   const d=canvas._d||1;x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,canvas.width,canvas.height);
   for(const c of list){
    if(c.rad<1)continue;
    const turn=c.ry/Math.PI*FRAMES,f=((Math.floor(turn)%FRAMES)+FRAMES)%FRAMES,size=c.rad*2.9;
    const old=before.get(c.id),vx=old?c.x-old.x:0,vy=old?c.y-old.y:0,speed=Math.hypot(vx,vy);
    before.set(c.id,{x:c.x,y:c.y});
    const stamp=(px,py,s,alpha)=>{x.globalAlpha=alpha;x.setTransform(d,0,0,d,px*d,py*d);x.rotate(c.rz);x.drawImage(sheet,f%COLS*CELL,Math.floor(f/COLS)*CELL,CELL,CELL,-s/2,-s/2,s,s);};
    // Rastro só quando corre, na direção do voo.
    if(speed>5&&!reduced()){
     const reach=Math.min(speed,size*.6)/speed;
     for(let k=2;k;k--)stamp(c.x-vx*reach*k/2,c.y-vy*reach*k/2,size*(1-.1*k),.3-.1*k);
    }
    stamp(c.x,c.y,size,1);
   }
   x.globalAlpha=1;x.setTransform(d,0,0,d,0,0);
  }};
 };
 // O jogo pode ter preparado a moeda antiga antes desta tela.
 if(fc._cf){fc.fxRef.current?.querySelector('canvas[data-coin-flight]')?.remove();fc._cf=null;}
 // Prepara um som por vez durante os giros, para o primeiro prêmio não engasgar.
 const parts=[['g',boom],['k',charge],['x',blast],...BELLS.map((hz,i)=>['b'+i,bell(i)]),['w',whoosh],['t',thump],...NOTES.map((hz,i)=>['p'+i,r=>ping(r,hz)]),...[0,2,4].map(i=>['c'+i,r=>ping(r,NOTES[i],{seconds:.95,ring:3.4})])];
 let warming=false;
 function warm(){
  warming=false;const ac=parts.length&&fc.gate()&&fc.ac();if(!ac)return;
  buffer(ac,...parts.shift());warming=true;setTimeout(warm,60);
 }
 function trio(depth){
  const rate=STEPS[Math.min(STEPS.length,depth)-1];
  BELLS.forEach((hz,i)=>play('b'+i,bell(i),.07+.012*i,i*.034,rate));
  play('g',boom,.24,.12);setTimeout(()=>fc.hap?.('tap'),120);
 }
 // Devolve o som da pancada, para ela bater junto com o clarão.
 // No MEGA e no MAX a carga é mais longa e grave, e uma segunda pancada vem junto do segundo clarão.
 function explosion(times=2){
  const grand=times>=5;
  play('k',charge,grand?.14:.12,0,grand?.56:1);fc.hap?.('tap');
  return ()=>{play('x',blast,.34);if(grand)play('x',blast,.3,.25,.78);if(times===10)play('x',blast,.32,.55,.62);fc.hap?.('winBig');};
 }
 // Uma nota por letra, subindo, e um acorde quando o ×N aparece. Tempos de SIGN em royal-sign.mjs.
 function sign({first,letter,number,word},times=2){
  word.forEach((_,k)=>coin(Math.min(5,k),.13,(first+k*letter+140)/1e3));
  const grand=times>=5,at=(number+130)/1e3;
  BELLS.forEach((hz,i)=>play('b'+i,bell(i),.085,at+i*.014,grand?5/4:9/8));play('g',boom,grand?.26:.2,at+.02);
  if(!grand)return;
  // Fanfarra de sinos e moedas caindo, enquanto a chuva passa.
  BELLS.forEach((hz,i)=>play('b'+i,bell(i),.07,at+.42+i*.09,3/2));[0,2,4].forEach((i,j)=>chime(i,.07,at+.8+j*.06));
  for(let k=0;k<14;k++)coin(Math.floor(Math.random()*6),.03+.02*Math.random(),.5+k*.13);
 }
 // Multiplicador: sobe tocando, bate no palco e assobia no mergulho.
 function multiplier(x){
  const rate={2:1,5:9/8,10:5/4}[x]||1;
  BELLS.forEach((hz,i)=>play('b'+i,bell(i),.07,i*.06,rate));
  play('g',boom,x===10?.26:.2,.21);if(x===10)[0,2,4].forEach((i,j)=>chime(i,.06,.3+j*.05));
  return ()=>play('w',whoosh,.13);
 }
 return {trio,explosion,sign,
  // Troca com a joia: convite baixinho, a joia subindo, o cetro disparando e as peças batendo no lugar.
  offer(){coin(2,.045);coin(4,.045,.09);},
  swap(){play('w',whoosh,.1);[0,2,3].forEach((i,k)=>coin(i,.07,k*.1));},
  // O raio do King: agudo na joia do cetro, um tom mais cheio na da coroa.
  cast(rate=3/2){BELLS.forEach((hz,i)=>play('b'+i,bell(i),.06,i*.03,rate));play('w',whoosh,.16,.02,1.35);[0,2,4].forEach((i,j)=>chime(i,.05,.1+j*.05));},
  land(){play('t',thump,.22);coin(4,.07);},
  dive:()=>play('w',whoosh,.13),multiplier,warm(){if(!warming)warm();},hit(multiplied){play('t',thump,multiplied?.2:.12);if(multiplied)chime(2,.07);}};
}
