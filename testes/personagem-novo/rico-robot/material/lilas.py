import cv2,numpy as np,glob
from PIL import Image,ImageDraw,ImageFont
from scipy import ndimage as nd
S='/tmp/claude-0/s/542196066524/scratchpad/mat/'
a=cv2.imread(S+'gema-2-corpo.png',-1);f=a[...,:3].astype(np.float32);B,G,R=f[...,0],f[...,1],f[...,2];y,x=np.mgrid[0:1264,0:1448]
# barriga = o roxo da própria pintura (azul acima do vermelho), fechada por um arco liso embaixo
m=((B>R*1.12)&(y>600)&(y<1100)&(x>410)&(x<1038)&(a[...,3]>127));m=nd.binary_opening(m,iterations=2);l,n=nd.label(m);m=l==(1+np.argmax(nd.sum(m,l,range(1,n+1))))
c,_=cv2.findContours(m.astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);c=max(c,key=cv2.contourArea);h=np.zeros(m.shape,np.uint8);cv2.fillPoly(h,[cv2.convexHull(c)],1);m=np.where(y>760,h>0,nd.binary_fill_holes(m)|((h>0)&(y>740)))
m=cv2.GaussianBlur(m.astype(np.float32),(0,0),6)>.5;k=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.6)[...,None]
L=cv2.cvtColor(a[...,:3],cv2.COLOR_BGR2GRAY).astype(np.float32)/255;t=np.clip((L-.10)/.66,0,1);esc=np.array([206,112,170.]);med=np.array([250,184,218.]);cla=np.array([255,250,253.]);q=np.where(t[...,None]<.5,esc+(med-esc)*(t[...,None]*2),med+(cla-med)*(t[...,None]*2-1))
b=a.copy();b[...,:3]=(f*(1-k)+q*k).clip(0,255);cv2.imwrite(S+'gemalilas-corpo.png',b);cv2.imwrite(S+'gemalilas-patas.png',cv2.imread(S+'gema-2-patas.png',-1))
F=lambda t:ImageFont.truetype(glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True)[0],t)
o=Image.new('RGB',(1100,760),(58,46,84));d=ImageDraw.Draw(o)
for i,(q,t) in enumerate((('gema-2','A. Barriga no roxo do botão'),('gemalilas','B. Barriga no lilás aprovado'))):
    g=Image.open(S+q+'-corpo.png').crop((190,15,1258,1240));g=g.resize((530,608),3);X=12+i*546;o.paste(g,(X,96),g);d.text((X+265,48),t,font=F(27),fill='white',anchor='mm')
o.save(S+'corpo.png')
