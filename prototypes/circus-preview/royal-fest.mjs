// Festa do MEGA e do MAX: fogos em volta da máquina e chuva de moedas na tela inteira, num desenho só (canvas) por cima do jogo.
// Só enfeite: nada aqui conta moeda. O letreiro fica na frente.
const SHEET='/assets/symbols/coin-spin-v1.webp',FRAMES=24,COLS=6,CELL=128,LAST=2700;
const FIRE=['#ffd21f','#ff3f9e','#27c4ff','#8b45ff','#3ddc84','#ff7a1a'];
// Onde e quando cada fogo abre: fração da largura, altura a partir do meio da máquina (em larguras) e tempo.
const BURSTS=[[.14,-.62,120],[.86,-.66,240],[.08,.1,420],[.93,.04,560],[.24,-.8,820],[.78,-.78,980],[.1,-.3,1240],[.9,-.34,1400]];

export function installFest(reduced){
 const sheet=new Image();sheet.src=SHEET;
 const glows=new Map();
 // A faísca pronta: borrar em cada quadro travaria celular simples.
 function glow(color){
  if(!glows.has(color)){
   const c=document.createElement('canvas');c.width=c.height=32;const x=c.getContext('2d'),g=x.createRadialGradient(16,16,0,16,16,16);
   g.addColorStop(0,'#fff');g.addColorStop(.3,'#fff6c8');g.addColorStop(.5,color);g.addColorStop(1,color+'00');x.fillStyle=g;x.fillRect(0,0,32,32);glows.set(color,c);
  }
  return glows.get(color);
 }
 // power: 1 no MEGA; no MAX, mais fogos e mais moedas, por mais tempo.
 return function fest(stand,power=1,now=()=>performance.now()){
  if(reduced())return;
  const W=innerWidth,H=innerHeight,m=stand.getBoundingClientRect(),cy=m.y+m.height/2,d=Math.min(1.5,devicePixelRatio||1),unit=Math.min(W,H*.6)/412;
  const canvas=document.createElement('canvas'),x=canvas.getContext('2d');
  canvas.className='kr-fest';canvas.width=W*d;canvas.height=H*d;canvas.setAttribute('aria-hidden','true');document.body.append(canvas);
  const last=LAST*(power>1?1.2:1),fires=power>1?[...BURSTS,...BURSTS.slice(0,5).map(([a,b,at])=>[1-a,b+.12,at+1500])]:BURSTS;
  const sparks=fires.flatMap(([fx,fy,at],b)=>Array.from({length:20},(_,k)=>{
   const a=k*Math.PI/10+Math.random()*.2,v=(k%2?.17:.115)*(.85+Math.random()*.3)*unit;
   return {x:fx*W,y:Math.max(H*.09,cy+fy*W),vx:Math.cos(a)*v,vy:Math.sin(a)*v,at,life:760+Math.random()*240,size:(k%2?15:20)*unit,art:glow(FIRE[(b+(k%2)*2)%FIRE.length])};
  }));
  const coins=Array.from({length:Math.round(30*power)},(_,k)=>({x:(k*.618%1)*W,at:180+k*46,v:(.34+Math.random()*.16)*unit,size:(34+Math.random()*26)*unit,turn:Math.random()*FRAMES,spin:.016+Math.random()*.014,sway:(Math.random()-.5)*50*unit,tilt:Math.random()*6}));
  const start=now();
  (function frame(){
   const t=now()-start;
   if(t>last){canvas.remove();return;}
   x.setTransform(1,0,0,1,0,0);x.clearRect(0,0,canvas.width,canvas.height);
   if(sheet.naturalWidth)for(const c of coins){
    const u=t-c.at;if(u<0)continue;
    const y=-c.size+c.v*u+.00042*unit*u*u;if(y>H+c.size)continue;
    const f=Math.floor(c.turn+u*c.spin)%FRAMES,s=c.size*d;
    x.setTransform(1,0,0,1,(c.x+Math.sin(u/420)*c.sway)*d,y*d);x.rotate(c.tilt+u*.0012);
    x.drawImage(sheet,f%COLS*CELL,Math.floor(f/COLS)*CELL,CELL,CELL,-s/2,-s/2,s,s);
   }
   x.setTransform(d,0,0,d,0,0);
   for(const p of sparks){
    const u=t-p.at;if(u<0||u>p.life)continue;
    const k=u/p.life,go=520*(1-Math.exp(-u/300)),s=p.size*(1-k*.75);
    x.globalAlpha=Math.min(1,(1-k)*1.7);
    // Rabicho: a mesma faísca, menor, um pouco atrás.
    for(const back of [0,46,92]){
     const g=520*(1-Math.exp(-Math.max(0,u-back)/300)),q=s*(1-back/150),v=Math.max(0,u-back);
     x.drawImage(p.art,p.x+p.vx*g-q/2,p.y+p.vy*g+.00006*unit*v*v-q/2,q,q);
    }
   }
   x.globalAlpha=1;requestAnimationFrame(frame);
  })();
 };
}
