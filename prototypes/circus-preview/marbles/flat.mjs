// Same inventory and clock as the WebGL view, including the two-ball transfer.
export function fallback(host){
 const canvas=document.createElement('canvas')
 canvas.width=720;canvas.height=840;canvas.style.objectFit='contain'
 host.replaceChildren(canvas)
 const c=canvas.getContext('2d')
 c.scale(2,2)
 function box(x,y,w,h,fill){
  c.beginPath();c.roundRect(x,y,w,h,Math.min(9,h/2))
  c.fillStyle=fill;c.fill()
 }
 const palette=['#ff294f','#ffc51b','#04aaff','#28e771']
 function ball(x,y,i){
  const g=c.createRadialGradient(x-4,y-5,1,x,y,11)
  g.addColorStop(0,'white');g.addColorStop(.38,palette[i%4]);g.addColorStop(1,'#320546')
  box(x-10,y-10,20,20,g)
 }
 return(t,s,feed)=>{
  c.clearRect(0,0,360,420)
  const gold='#ffb52c',dark='#160e38'
  for(const [x,y,w] of [[16,87,105],[20,186,108],[207,240,132],[126,326,122],[225,387,118]]){
   box(x,y,w,22,dark);box(x,y,w,8,gold)
  }
  box(34,12,44,31,gold);box(40,19,32,24,dark)
  if(feed)ball(56,36+t*t*40,0)
  if(s.rows[0])ball(56+29*t,76+99*t*t,1)
  for(let j=0;j<5;j++)box(24+j*20,155,17,29,j%2?gold:'#8eb8f9')
  const jump=[12,38,67,25,0,22,96,55,14][s.path]
  if(s.rows[1])ball(112+107*t,167+58*t-jump*Math.abs(Math.sin(t*Math.PI*(s.path===2?2:1))),s.first+s.clean)
  for(let j=0;j<s.clean;j++)ball(219+j%6*21,228-21*Math.floor(j/6),s.first+j)
  const progress=[0,0,t,1,1-t][s.arm],x=230-progress*44
  const y=[138,138+57*t,195-57*t,138,138][s.arm]
  box(173,62,93,12,gold);box(x-3,73,6,y-70,'#9c88ce');box(x-27,y,54,12,gold)
  for(const sign of [-1,1])box(x+sign*25-4,y,8,37,gold)
  if(s.arm===2||s.arm===3)for(let j=0;j<2;j++)ball(x-11+j*22,y+30+(s.arm===3?136*t*t:0),s.first+2+j)
  box(137,293,98,30,'#ff5310');box(144,298,84,12,'#ffdf34')
  for(let i=0;i<s.bar;i++)box(30+i*22,314,19,12,'#d1eeff')
  if(s.rows[2])box(168-(138-s.bar*22)*t,312-27*Math.sin(t*Math.PI),19,12,'#d1eeff')
  box(104,348,89,57,gold);box(114,357,69,43,s.oven?'#ff5633':dark)
  for(let i=0;i<4;i++)box(233+i*25,342,22,16,palette[i])
  if(s.batch.length)box(158+147*t,366,28,21,t<.5?'#fff6d3':palette[s.batch[0]])
 }
}
