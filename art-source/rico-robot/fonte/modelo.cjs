const fs=require('fs'),p=require('./pontos.json')
const {PI:pi,sin,cos,sqrt,asin,abs,min,max,pow,hypot}=Math
const mesh=[],mix=(a,b,t)=>a+(b-a)*t, at=(ar,k)=>{k=min(ar.length-1.0000001,max(0,k));let i=Math.floor(k);return ar[i].map((v,j)=>mix(v,ar[i+1][j],k-i))};
function herm(ar,x){
 let m=ar.length-1,i=0;while(i<m-1&&x>ar[i+1][0])i++;
 let [a,b,c]=(ar[i]),[e,f,g]=ar[i+1],s=e-a,t=min(1,max(0,(x-a)/s));
 return (2*t**3-3*t*t+1)*b+(t**3-2*t*t+t)*s*c+(3*t*t-2*t**3)*f+(t**3-t*t)*s*g
}
const shapes={};
function surface(name,n,k,fn){
 let xyz=[],uv=[],idx=[],color=[];
 for(let i=0;i<=n;i++)for(let j=0;j<=k;j++){
  let [x,y,z,u,v,shade=1]=fn(i/n,j*2*pi/k,i,j)
  color.push(shade,shade,shade);xyz.push(x/1000,(620-y-(name.startsWith("Cabeça")?0:28))/1000,z/1000);uv.push((u+.5)/1448,(v+.5)/1086)
  let h=i*(k+1)+j;if(i&&j)idx.push(h-k-2,h-1,h,h-k-2,h,h-k-1)
 }
 if(![...xyz,...uv].every(isFinite))throw Error(name)
 let geo=shapes[name]||={name,color:[],xyz:[],uv:[],idx:[]};let off=geo.xyz.length/3
 geo.color=geo.color.concat(color);geo.xyz=geo.xyz.concat(xyz);geo.uv=geo.uv.concat(uv);geo.idx=geo.idx.concat(idx.map(v=>v+off))
}
const ka=40.96*pi/180,S=167,h=199,R=(h*h+67*67)/134-S, b=asin(h/(R+S)),cy=550-R-S+(R+S)*cos(b),l0=b*R,l1=l0+(b+ka)*S,l2=l1+(410-h-S*sin(ka))/cos(ka)
const arc=d=>{
 if(d<=l0)return [R*sin(d/R),550-R+R*cos(d/R),-d/R]
 if(d<=l1){let a=-b+(d-l0)/S;return [h+S*sin(a),cy+S-S*cos(a),a]}
 // O fim do antebraço curva suavemente para baixo, com raio transversal constante.
 const start=l2-74
 if(d>start){
   const r=(l2-start)/(60*pi/180-ka),theta=ka+(d-start)/r
   const [bx,by]=arc(start)
   return [bx+r*(sin(theta)-sin(ka)),by+r*(cos(ka)-cos(theta)),theta]
 }
 return [h+S*sin(ka)+(d-l1)*cos(ka),cy+S-S*cos(ka)+(d-l1)*sin(ka),ka]
}
const L=l2,tip=arc(L);console.log('ombro, base do punho',cy,tip)
function faixas(u){
 return herm([[0,0,1],[l0,143,.98],[l0+b*S,221,.7],[l1,298,.87],[L,389,.68]],u)
}
const N=112
surface('Peito e braços',600,N,(t,f)=>{
 let s=t<.5?-1:1,d=abs(2*t-1)*L,[x,y,a]=arc(d),q=cos(f);
 let [,,w,x1,y1,x2,y2]=at(p.eixo,719+s*faixas(d)-302),k=.5+q*(.5-2.6/w)

 let dx=faixas(d),blend=min(1,max(0,(dx-130)/28))*min(1,max(0,(346-dx)/34))
 if(blend>0){
  let u=718+s*herm([[130,159,1.2],[169,191,.46],[221,210,.32],[285,237,.56],[328,270,.73],[346,283,.6]],dx)
  let v0=0;for(let j=-4;j<=4;j++)v0+=p.gtop[Math.round(u)+j]/9;
  x2=mix(x2,u,blend);y2=mix(y2,v0-1,blend)
 }

 // Sulco sob a cabeça. A face frontal e a borda de trás convergem no ombro.
 let X=x+90*sin(a)*q,Y=y-90*cos(a)*q+28,Z=90*sin(f),u=mix(x2,x1,k),v=mix(y2,y1,k)
 let shade=1
 if(X<245.01 && q>0){
   const xx=Math.abs(X)
   const outer=xx<=(R-90)*sin(b)?578-R+sqrt((R-90)**2-xx*xx):cy+S+28-sqrt((S+90)**2-(xx-h)**2)
   // A curva da frente é o próprio contorno do tubo de raio 90.
   const front=outer
   // A curva e a inclinação se unem com a mesma curvatura nos dois extremos.
   const joinC2=(p,a,b)=>{
     const len=b[0]-a[0],t=(p-a[0])/len,s=1-t
     const v0=a[1],v1=v0+a[2]*len/5,v2=2*v1-v0+a[3]*len*len/20
     const v5=b[1],v4=v5-b[2]*len/5,v3=2*v4-v5+b[3]*len*len/20
     return v0*s**5+5*v1*s**4*t+10*v2*s**3*t*t+10*v3*s*s*t**3+5*v4*s*t**4+v5*t**5
   }
   const radius=221,l=85,h0=sqrt(radius**2-l**2),h1=sqrt(257**2-46**2)
   const root=[l,460.15-radius+h0,-l/h0,-(radius**2)/h0**3]
   const crest=[185,419.5,0,.003]
   const end=[245,678-h1,46/h1,257**2/h1**3]
   const back=xx<l?460.15-radius+sqrt(radius**2-xx**2):xx<185?joinC2(xx,root,crest):xx<245?joinC2(xx,crest,end):outer
   const gap=Math.max(0,front-back)
   const dist=Math.max(0,Y-outer)
   const fall=q*q*(3-2*q)*Math.min(1,Math.max(0,(113-dist)/28))
   Y-=(outer-back)*fall
   const depth=Math.max(0,Y-back)
   const fade=herm([[0,1,0],[85,.88,-.0035],[144,.42,-.010],[205,0,0]],xx)
   const rim=depth/(12+16*Math.exp(-((xx/70)**2)))
   const g=(u,h,w)=>Math.exp(-(((u-h)/w)**2))
   let glow=1+.18*g(rim,0,.22)-.43*g(rim,.52,.47)-.19*g(rim,.39,.76)+.11*g(rim,1.16,.45)
   let soft=.43*g(xx,0,123)*g(depth,10,33)
   shade=mix(1,glow*(1-soft),fade*fall)
   let recess=24*g(rim,.54,.28)+22*g(rim,0,.8)
   Z-=fall*fade*recess
 }
 return [s*X,Y-28,Z,u,v,shade]

})
let [X,Y,A]=tip,ox=X+90*sin(A),oy=Y-90*cos(A),ix=X-90*sin(A),iy=Y+90*cos(A)
console.log([ox,oy,ix,iy])
function spline(pts,t){
 let q=t*(pts.length-1),i=min(Math.floor(q),pts.length-2),a=pts[max(0,i-1)],b=pts[i],c=pts[i+1],d=pts[min(pts.length-1,i+2)],u=q-i
 return a.map((v,j)=>.5*(2*b[j]+(c[j]-v)*u+(2*v-5*b[j]+4*c[j]-d[j])*u*u+(3*b[j]-3*c[j]+d[j]-v)*u**3))
}
for(let sign of [-1,1]){
 let [,,w,x1,y1,x2,y2]=at(p.eixo,719+sign*389-302),k=2.6/w
 let topUV=[mix(x1,x2,k),mix(y1,y2,k)],botUV=[mix(x2,x1,k),mix(y2,y1,k)]
 // The thumb root and the rounded tip use separate rails along the hand.
 // Palma e polegar compartilham a mesma superfície.
 let outer=[[ox,oy],[494,604],[506,631],[515,659],[520,685],[519,710],[512,735],[499,757],[480,774],[457,784],[431,787]]
 let inner=[[ix,iy],[327,679],[325,694],[324.57,709],[328.45,725],[341,737.5],[359,736],[366,754],[382,771],[406,783],[431,787]]
 let right=sign>0
 let ou=right?[topUV,[1200,599],[1213,623],[1220,646],[1224,671],[1222,699],[1216,720],[1203,738],[1184,753],[1165,760],[1141,763]]:[topUV,[238,594],[226,616],[218,643],[214,667],[215,699],[222,719],[234,738],[250,750],[270,758],[294,761]]
 let inn=right?[botUV,[1038,682],[1039,694],[1045,705],[1055,714],[1067,715],[1079,714],[1087,734],[1100,749],[1119,759],[1141,763]]:[botUV,[394,674],[395,686],[390,702],[382,709],[372,711],[355,707],[345,738],[330,751],[314,758],[294,761]]
 surface('Peito e braços',140,N,(t,f)=>{
  let [x1,y1]=spline(outer,t),[x2,y2]=spline(inner,t),[u1,v1]=spline(ou,t),[u2,v2]=spline(inn,t)
  let q=(1+cos(f))*.5
  return [sign*mix(x2,x1,q),mix(y2,y1,q),hypot(x2-x1,y2-y1)*.5*sin(f),mix(u2,u1,q),mix(v2,v1,q)]
 })
}
// Cabeça esférica, com o cristal e as feições centrados separadamente.
surface('Cabeça flutuante',256,224,(t,f)=>{
 const a=pi*t,x=220*sin(a)*cos(f),y=224-220*cos(a),z=220*sin(a)*sin(f)
 const radius=hypot(x,y-224)
 const mask=herm([[0,1,0],[164,1,0],[217,0,0]],radius)
 const detail=herm([[0,1,0],[76,1,0],[136,0,0]],radius)
 let dy=(y-224)*208/220
 let yy=dy+mask*(7.5-7*detail)
 let v=213+205.5*yy/208,[le,ri]=at(p.cabeca,v-6)
 let xx=x*234/220+mask*(3.5+detail*(2.75+herm([[-4,0,0],[42,1.25,0]],dy))-.03*x)
 let u=mix(le+1,ri-1,.5+.5*xx/(234*sqrt(max(1e-7,1-(yy/208)**2))))
 return [x,y,z+Math.sign(z)*max(0,1-(x/157)**2-((y-224)/157)**2)**1.8*23,u,v]
})
const hip=1034,artR=S-90,half=310,join=h+artR*sin(ka),jTop=cy+S-artR*cos(ka),jArc=(R+90)*sin(b);
let arcTop=x=>x<jArc?550-R+sqrt((R+90)**2-x*x):cy+S-sqrt(artR**2-(x-h)**2)
let low=x=>hip-222+222*sqrt(max(0,1-(x/half)**2))
function high(x) {
 if(x<=join)return arcTop(x)
 let a=0,b=1,y,k;
 for(let i=0;i<24;i++){
  let t=(a+b)/2,s=1-t
  k=join*s**3+3*(join+36)*t*s*s+3*half*t*t*s+half*t**3
  y=jTop*s**3+3*(jTop+36*Math.tan(ka))*t*s*s+3*686*t*t*s+812*t**3
  if(k<x)a=t;else b=t
 }
 return y
}
let gtop=[[0,610,0],[65,603,-.2],[113,586,-.6],[170,550,-.55],[202,539,0],[226,543,.4],[249,558,.91],[277,596,1.75],[293,629,2.5],[304,672,5],[307,701,9]]
let gbot=[[0,944,0],[65,939,-.18],[115,929,-.26],[160,915,-.39],[205,887,-.66],[241,857,-.97],[267,833,-1.3],[288,798,-2.15],[302,756,-4.1],[307,701,-10]]
surface('Barriga e pelve',440,152,(t,f)=>{
 let q=pi*(t-.5),x=half*sin(q),v=abs(x),k=(cos(f)+1)*.5
 let top=high(v)-.7*cos(q),y=mix(low(v),top,k)
 let tx=herm([[0,0,.96],[150,148,1],[199,201,1],[251,250,.96],[288,287,.96],[310,307,.88]],v)
 let u=715+Math.sign(x)*tx
 let ty0=herm(gtop,tx),ty1=herm(gbot,tx)
 return [x,y,-23+sin(f)*178*cos(q),u,mix(ty1,ty0,k),1-.18*Math.exp(-Math.max(y-high(v),0)/7)]
})
for(let sign of [-1,1]){
 let xLeg=[[0,167,0],[1,167,0]]
 let edge=[[0,1,0],[.085,111,140],[.15,120,36],[.29,122,12],[.47,123,12],[.56,121,-40],[.665,118,0],[.73,120,60],[.82,130,40],[.89,130,-54],[.96,120,-262],[1,96,-940]]
 let ctr=[[0,165,0],[.15,165,-56],[.29,159,-36],[.47,154,-20],[.56,155,35],[.665,158,30],[.83,167,0],[1,167,0]]
 let sourceLeg=sign<0?p.leg0:p.leg1
 surface(sign<0?'Perna esquerda na tela':'Perna direita na tela',200,N,(t,f)=>{
  let y=861+316*t,rad=herm(edge,t),mx=herm(ctr,t),x=mx+rad*cos(f)
  let alter=21*Math.exp(-(((y-1029)/14)**2))*(1-cos(f))*.5; x-=alter; let z=-125+35*t+sin(f)*rad*.87
  let v=herm([[0,840,225],[.32,916,235],[.57,963,211],[.83,1019,252],[1,1066,215]],t)
  let [l,r]=at(sourceLeg,v-835)
  let out=sign<0?l:r,ins=sign<0?r:l
  let blend=min(1,max(0,(v-955)/22));blend=blend*blend*(3-2*blend)
  ins=mix(sign<0?667:754,ins,blend)
  out=mix(sign<0?456:965,out,blend)
  let u=mix(ins+sign*5,out-sign*5,(cos(f)+1)/2)
  let minV=herm(gbot,min(307,abs(u-715)))+12
  v=min(1066,.5*(v+minV+hypot(v-minV,10)))
  let from=max(0,y-low(x)),shade=1-.43*Math.exp(-from/18)
  return [x*sign,y,z,u,v,shade]
 })
}
for(let a of Object.values(shapes))console.log(a.name,a.xyz.length/3)
fs.writeFileSync(__dirname+'/parts.json',JSON.stringify(Object.values(shapes)))
