# fecha.py bruto.png acabado.png saida.png : vãos brancos, lascas soltas e disco aprovado do cetro; saída também em 640x640 no encaixe do jogo
import sys
from collections import deque
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from pathlib import Path
MESTRE=Path(__file__).resolve().parents[4]/'work/slot-na-roleta/site/assets/king-rico/violet-v4/happy.webp'   # depois de montar.mjs
br,en,sai=sys.argv[1:4]
b=np.array(Image.open(br).convert('RGB'));e=np.array(Image.open(en).convert('RGBA'));H,W=b.shape[:2]
claro=b.min(2)>228;vis=np.zeros((H,W),bool);furo=np.zeros((H,W),bool)
for y in range(395,640):
    for x in list(range(225,300))+list(range(545,600)):
        if claro[y,x] and not vis[y,x]:
            q=deque([(y,x)]);g=[];vis[y,x]=True
            while q:
                u,v=q.popleft();g.append((u,v))
                for i,j in ((u-1,v),(u+1,v),(u,v-1),(u,v+1)):
                    if 0<=i<H and 0<=j<W and claro[i,j] and not vis[i,j]:vis[i,j]=True;q.append((i,j))
            if 60<len(g)<6000 and abs(np.array(g)-(410,276)).mean(0).max()>12:
                n=np.array(g)
                # as unhas são creme, não branco
                if b[n[:,0],n[:,1]].min(1).mean()>244:furo[n[:,0],n[:,1]]=True;print('vão',len(g),n.mean(0).round())
f=np.array(Image.fromarray((furo*255).astype('uint8')).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(.8))).astype(float)/255
e[...,3]=(e[...,3]*(1-f)).astype('uint8')
# o triângulo branco entre a orelha e a bochecha é orelha: pinta na cor de sombra dela
pt=Image.new('L',(W,H),0);ImageDraw.Draw(pt).polygon([(272,401),(293,415),(262,415)],fill=255);pt=np.array(pt.filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.6))).astype(float)/255
for i,v in enumerate((108,42,130)):e[...,i]=(e[...,i]*(1-pt)+v*pt).astype('uint8')
# lascas de um ou dois pixels em volta: abre e fecha a silhueta
a=Image.fromarray(e[...,3]);ab=a.filter(ImageFilter.MinFilter(9)).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(.8));e[...,3]=np.minimum(e[...,3],np.array(ab))
z=Image.new('L',(W,H),255);dz=ImageDraw.Draw(z);dz.polygon([(482,146),(492,146),(492,170),(483,173)],fill=0);e[...,3]=np.minimum(e[...,3],np.array(z.filter(ImageFilter.GaussianBlur(.7))))
o=Image.fromarray(e)
m=Image.open(MESTRE).convert('RGBA')
d=m.crop((141-29,210-29,141+29,210+29)).resize((464,464),Image.LANCZOS);k=Image.new('L',(464,464),0);ImageDraw.Draw(k).ellipse((232-203,232-203,232+203,232+203),fill=255)
d.putalpha(k);t=76;d=d.resize((t,t),Image.LANCZOS);cx,cy=map(float,(sys.argv[4:6] or (210,305)));o.alpha_composite(d,(round(cx-t/2),round(cy-t/2)))
o.save(sai)
bb=o.getchannel('A').point(lambda v:255 if v>30 else 0).getbbox();c=o.crop(bb);k=606/c.height*1.0
c=c.resize((round(c.width*k),round(c.height*k)),Image.LANCZOS);J=Image.new('RGBA',(640,640),(0,0,0,0));print(bb,c.size)
E=416;x=round(320-(E-bb[0])*k);J.paste(c,(x,20));J.save(sai.replace('.png','-jogo.webp'),quality=92,alpha_quality=100)
