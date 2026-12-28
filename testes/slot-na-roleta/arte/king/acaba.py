# acaba.py entrada.png saida: cor da pele igual à do mestre, corado leve, disco do cetro aprovado e recorte do fundo
import sys
from collections import deque
from PIL import Image, ImageFilter
import numpy as np
from pathlib import Path
MESTRE=Path(__file__).resolve().parents[4]/'work/slot-na-roleta/site/assets/king-rico/violet-v4/happy.webp'   # depois de montar.mjs
en,sai=sys.argv[1:3]
def lab(rgb):
    c=rgb/255.;c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92);M=np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]])
    l=np.cbrt(c@M.T);return l@np.array([[.2104542553,.793617785,-.0040720468],[1.9779984951,-2.428592205,.4505937099],[.0259040371,.7827717662,-.808675766]]).T
def rgb(L):
    m=L@np.array([[1,.3963377774,.2158037573],[1,-.1055613458,-.0638541728],[1,-.0894841775,-1.291485548]]).T;c=m**3@np.array([[4.0767416621,-3.3077115913,.2309699292],[-1.2684380046,2.6097574011,-.3413193965],[-.0041960863,-.7034186147,1.707614701]]).T
    c=np.clip(c,0,1);return np.clip(np.where(c>.0031308,1.055*c**(1/2.4)-.055,12.92*c)*255,0,255)
m=Image.open(MESTRE).convert('RGBA')
a=np.array(m).astype(float);A=lab(a[230*1:520,215:430,:3].reshape(-1,3));A=np.array(A)
hue=lambda L:np.degrees(np.arctan2(L[...,2],L[...,1]))%360
cr=lambda L:np.hypot(L[...,1],L[...,2])
pele=lambda L:(hue(L)>285)&(hue(L)<345)&(cr(L)>.09)&(L[...,0]>.35)&(L[...,0]<.75)
ref=A[(a[230:520,215:430,3].reshape(-1)>250)&pele(A)]
im=Image.open(en).convert('RGB');b=np.array(im).astype(float);B=lab(b);h=hue(B);c=cr(B)
p=B[480:620,310:530].reshape(-1,3);p=p[(hue(p)>285)&(hue(p)<350)&(cr(p)>.09)]
mr,mp=[(np.median(hue(x)),np.median(cr(x)),np.median(x[:,0])) for x in (ref,p)];print('mestre',np.round(mr,3),'novo',np.round(mp,3))
dh=mr[0]-mp[0]
# peso: cheio no roxo, zero no vermelho e no azul
def rampa(x,a0,a1,b1,b0):return np.clip(np.minimum((x-a0)/(a1-a0),(b0-x)/(b0-b1)),0,1)
w=rampa(h,280,292,350,366)*np.clip((c-.02)/.04,0,1)
h2=np.where(h<90,h+360,h);w=np.maximum(w,rampa(h2,280,292,350,366)*np.clip((c-.02)/.04,0,1))
# corado: nas bochechas, o vermelho vira roxo com um pouco de rosa
yy,xx=np.mgrid[0:b.shape[0],0:b.shape[1]]
boch=np.zeros(h.shape)
for cx,cy in ((290,352),(545,352)):boch=np.maximum(boch,np.clip(1.25-np.hypot((xx-cx)/62,(yy-cy)/48),0,1)*1.6)
boch=np.clip(boch,0,1);verm=((h2>345)&(h2<400)&(c>.05));k=boch*np.clip((h2-335)/15,0,1)*(h2<400)*(c>.05)
nh=np.where(k>0,h2+(mp[0]+16-h2)*k*.8,h2);w=np.maximum(w,k)
nh=nh+dh*w;nc=c*(1+(mr[1]/mp[1]-1)*w);nl=B[...,0]*(1+(mr[2]/mp[2]-1)*w*.8)
N=np.stack([nl,nc*np.cos(np.radians(nh)),nc*np.sin(np.radians(nh))],-1);o=rgb(N)
# recorte: fundo branco ligado à borda
claro=(b.min(2)>236);H,W=claro.shape;f=np.zeros((H,W),bool);q=deque([(0,x) for x in range(W)]+[(H-1,x) for x in range(W)]+[(y,0) for y in range(H)]+[(y,W-1) for y in range(H)])
while q:
    y,x=q.popleft()
    if f[y,x] or not claro[y,x]:continue
    f[y,x]=True
    for u,v in ((y-1,x),(y+1,x),(y,x-1),(y,x+1)):
        if 0<=u<H and 0<=v<W and not f[u,v]:q.append((u,v))
al=Image.fromarray((~f*255).astype('uint8')).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(.9))
r=Image.fromarray(np.dstack([o,np.array(al)]).astype('uint8'),'RGBA')
r.save(sai+'.png')
