import {createWorkshop} from './scene.mjs'
import {layouts} from './motion.mjs'
import {createFactorySfx} from '../factory-sfx.mjs'
const $=id=>document.getElementById(id)
const colors=['#ff374d','#ffce19','#269aff','#26e477'],names=['Quadrado vermelho','Linha amarela','Canto azul','T verde']
const cells=[[0,1,3,4],[0,1,2],[0,3,4],[0,1,2,4]]
$('inventory').innerHTML=cells.map((set,k)=>'<span aria-label="'+names[k]+'"><svg viewBox="0 0 48 36">'+set.map(n=>{
 const x=n%3*15+1,y=Math.floor(n/3)*15+2
 return '<rect x="'+x+'" y="'+(y+3)+'" width="16" height="16" rx="3" fill="'+colors[k]+'" opacity=".52"/><rect x="'+x+'" y="'+y+'" width="16" height="15" rx="3" fill="'+colors[k]+'"/><circle cx="'+(x+8)+'" cy="'+(y+7)+'" r="4" fill="#fff6" stroke="#0003"/>'
}).join('')+'</svg><strong></strong></span>').join('')
for(let i=0;i<12;i++)$('wheel').innerHTML+='<g transform="rotate('+30*i+')"><path d="M0 0V70" stroke="#ffd87a" stroke-width="4"/><rect x="-10" y="61" rx="5" width="20" height="20" fill="'+colors[i%4]+'" stroke="white" stroke-width="2"/></g>'
let ac,noise,sound=true,draw
const sfx=createFactorySfx({gate:()=>sound,ac:()=>ac,out:()=>ac.destination,noise:()=>noise})
function audio(){
 if(!window.AudioContext||!sound)return
 if(!ac){ac=new AudioContext();noise=ac.createBuffer(1,ac.sampleRate,ac.sampleRate);const a=noise.getChannelData(0);for(let i=0;i<a.length;i++)a[i]=Math.random()*2-1}
 ac.resume()
}
$('sound').onclick=()=>{sound=!sound;$('sound').textContent=sound?'Som':'Mudo';audio()}
const key='kr-preview-marbles-1'
let s={route:0,path:0,first:0,arm:0,q:0,clean:0,bar:0,oven:false,stock:[0,0,0,0],built:false,rows:[0,0,0],batch:[],turn:0,iron:0}
try{Object.assign(s,JSON.parse(localStorage.getItem(key)))}catch{}
if(!s.mineSeen){s.route=0;s.path=0;s.mineSeen=true}
s.cargo??=[]
$('mine').disabled=true
const routes=[...layouts.map(l=>l[0]),'Circuito']
$('route').innerHTML=routes.map((name,i)=>'<option value="'+i+'">Fase '+(i+1)+' · '+name+'</option>').join('')
$('route').value=s.route
$('route').onchange=()=>{s.route=Number($('route').value);if(!s.feed&&!s.rows.some(Boolean)&&!s.arm)s.path=s.route%9;update()}
for(const [id,d] of [['prev',-1],['next',1]])$(id).onclick=()=>{$('route').value=(s.route+d+routes.length)%routes.length;$('route').onchange()}
function update(){
 try{localStorage.setItem(key,JSON.stringify(s))}catch{}
 $('ore').textContent=s.q+Number(!!s.rows[0])
 $('clean').textContent=s.clean+'/12'
 $('bars').textContent=s.bar+'/4'
 $('total').textContent=s.stock.reduce((a,b)=>a+b)
 document.querySelectorAll('strong').forEach((el,i)=>el.textContent=s.stock[i])
 const missing=names.filter((_,i)=>!s.stock[i])
 $('build').disabled=!!missing.length
 $('build').hidden=s.built
 $('wheel').classList.toggle('live',s.built)
 $('park').classList.toggle('gold',!missing.length||s.built)
 $('park').textContent=s.built?'Ver atração':'Roda '+(4-missing.length)+'/4'
 $('need').textContent=s.built?'Atração liberada!':missing.length?'Falta uma de cada · '+missing.join(', '):'Construir com uma peça de cada cor?'
}
$('park').onclick=()=>$('ride').showModal()
$('back').onclick=()=>$('ride').close()
$('build').onclick=()=>{
 if(s.built||s.stock.some(n=>n<1))return
 s.stock=s.stock.map(n=>n-1);s.built=true;audio();sfx.stageUp();update()
}
let auto=!matchMedia('(prefers-reduced-motion: reduce)').matches
function showAuto(){
 $('auto').setAttribute('aria-pressed',String(auto))
 $('auto').textContent=auto?'Auto ✓':'Auto'
}
$('auto').onclick=()=>{auto=!auto;audio();showAuto()}
showAuto()
let lastDraw=0,start=null,last=0,prev=0
function add(){
 if(!draw)return
 audio();s.q++;sfx.drop(1);update()
 $('hint').textContent='Garra • 2 limpos por viagem · 4 barras por peça'
}
$('mine').onclick=$('machine').onclick=add
function tick(now){
 requestAnimationFrame(tick)
 if(document.hidden||$('ride').open||now-last<32)return
 last=now
 if(auto&&!s.q&&start===null&&s.clean<9)s.q=1
 const busy=s.arm||s.clean>=2||s.q||s.rows.some(Boolean)||s.bar===4||s.oven||s.batch.length
 if(!busy&&lastDraw&&now-lastDraw<150)return
 lastDraw=now
 if(start===null&&busy){start=now;s.path=s.route===9?[0,2,1,4,3,5,6,7,8][Math.floor(s.turn/32)%9]:s.route;s.feed=!!s.q&&s.clean+Number(!!s.rows[0])+Number(!!s.rows[1])<12}
 const t=start===null?0:Math.min(1,(now-start)/810)
 const crosses=time=>prev<time&&t>=time
 if(s.feed&&crosses(s.path===0?.82:.86))sfx.rock(1)
 if(s.rows[0]&&crosses(s.path===0?.81:.91))sfx.machine(1)
 if(s.rows[1]&&crosses(s.path===0?.57:.76))sfx.machine([1,3,2,5,4,1,2,3,6][s.path])
 if(s.rows[2]&&crosses(.32))sfx.quench()
 if(s.oven&&crosses(.54))sfx.steel(1)
 draw(t,s,s.feed?4:0,0,6)
 prev=t
 if(t<1)return
 if(s.cargo.length===4)s.cargo=[]
 const delivered=s.batch[0]
 if(s.batch.length){
  const k=s.batch[0];s.stock[k]++;s.cargo.push(k);sfx.collect(1)
  document.querySelectorAll('#inventory span')[k].animate([{transform:'scale(1.3)',background:'#9962fa'},{}],450)
 }
 if(s.rows[1])s.clean++
 const forge=s.arm===3
 if(s.arm===1){s.first=(s.first+2)%4;s.clean-=2;sfx.steel(1)}
 if(s.arm)s.arm=s.arm===4?0:s.arm+1
 if(!s.arm&&s.clean>=2)s.arm=1
 if(forge)sfx.machine(6)
 s.batch=s.oven?[crypto.getRandomValues(new Uint8Array(1))[0]%4]:[]
 s.oven=s.bar===4
 if(s.oven)s.bar=0
 if(s.rows[2])s.bar++
 s.rows=[s.feed?4:0,s.rows[0],forge?4:0]
 if(s.feed)s.q--;s.feed=false
 if(delivered!=null)$('hint').textContent='+1 • '+names[delivered]
 else if(s.batch.length)$('hint').textContent='Pintando a peça…'
 else if(s.oven)$('hint').textContent='Forno • moldando 4 barras'
 else if(forge)$('hint').textContent='Fundição • 2 minérios limpos'
 else if(s.arm)$('hint').textContent=['','Garra • pegando 2 minérios','Garra • levando o par','Garra • soltando na lava','Garra • retornando'][s.arm]
 else if(s.clean===1)$('hint').textContent='Falta 1 minério limpo para fundir'
 else if(s.bar&&!s.rows.some(Boolean))$('hint').textContent=s.bar===4?'4 barras • forno pronto':'Faltam '+(4-s.bar)+' barras para o forno'
 else if(!s.batch.length&&!s.rows.some(Boolean)&&!s.q&&!s.bar&&!s.clean&&!s.oven)$('hint').textContent='Toque para extrair minério'
 s.turn++;start=null;prev=0;update()
}
update()
createWorkshop($('machine'),new AbortController().signal).catch(async()=>{
 const {fallback}=await import('./flat.mjs')
 return fallback($('machine'))
}).then(d=>{
 draw=d;$('mine').disabled=false;$('hint').textContent='Garra • 2 limpos por viagem · 4 barras por peça';requestAnimationFrame(tick)
}).catch(()=>{$('hint').textContent='Abra no Chrome com WebGL ativado'})
