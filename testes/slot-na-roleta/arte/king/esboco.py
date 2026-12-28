"""King filhote: PROPOSTA parada, só para o dono comparar (28/12). Não está no jogo e não substitui a arte aprovada.

Pedido: "Consegue fazer o king rico mais no estilo do fortune tiger?". Da referência vieram só a proporção (cabeça maior que o corpo) e o carisma.
Ordem: esboco.py (colagem do King aprovado com a cabeça maior), ../parque/pinta.py com pedidos.json, "filhote", semente 1, 832x832, partindo do esboço (dá bruto.webp),
acaba.py (cor da pele igual à do mestre, corado leve, recorte) e fecha.py (vãos do fundo e o disco aprovado do cetro; dá filhote.webp).
O gerador copia a proporção da imagem de partida: pedir só por texto não encurtou o corpo.
"""
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from pathlib import Path
MESTRE=Path(__file__).resolve().parents[4]/'work/slot-na-roleta/site/assets/king-rico/violet-v4/happy.webp'   # depois de montar.mjs
U=2
m=Image.open(MESTRE).convert('RGBA').resize((640*U,640*U),Image.LANCZOS)
def corta(poly=None,elipses=(),im=m):
    k=Image.new('L',im.size,0);d=ImageDraw.Draw(k)
    if poly:d.polygon([(x*U,y*U) for x,y in poly],fill=255)
    for a,b,c,e in elipses:d.ellipse((a*U,b*U,c*U,e*U),fill=255)
    k=k.filter(ImageFilter.GaussianBlur(1.2));o=im.copy();o.putalpha(Image.fromarray((np.array(k).astype(float)*np.array(im.getchannel('A'))/255).astype('uint8')));return o
T=832;c=Image.new('RGBA',(T,T),(255,255,255,255))
def poe(im,caixa,sx,sy,px,py):
    p=im.crop(tuple(v*U for v in caixa));p=p.resize((round((caixa[2]-caixa[0])*sx),round((caixa[3]-caixa[1])*sy)),Image.LANCZOS);c.alpha_composite(p,(round(px),round(py)));return p
# corpo encurtado
corpo=m.copy();a=np.array(corpo);a[:300*U,:,3]=0;a[:,:172*U,3][:345*U]=0;corpo=Image.fromarray(a)
sx=1.14;y0=414
poe(corpo,(95,300,550,520),sx,.98,416-(322-95)*sx,y0);poe(corpo,(95,520,550,627),sx,.6,416-(322-95)*sx,y0+round(220*.98)-1)
# cabeça grande
h=1.62;hy=8
orelha=corta([(384,140),(392,95),(420,82),(470,86),(520,120),(556,180),(562,215),(530,250),(520,280),(480,300),(450,303),(425,280),(424,230),(405,200)])
oe=orelha.transpose(Image.FLIP_LEFT_RIGHT)
py=lambda y:hy+(y-20)*h
for o,cx in ((orelha,(384,80,564,315)),(oe,(640-564,80,640-384,315))):
    lado=1 if cx[0]>300 else -1
    e=1.38;w=(cx[2]-cx[0])*e;x=416+lado*(384-322)*h-(0 if lado>0 else w)-lado*14
    poe(o,cx,e,e,x,py(80)+26)
rosto=corta([(244,150),(262,133),(300,131),(345,131),(382,133),(396,150),(404,200),(426,225),(426,255),(408,285),(398,318),(370,329),(330,318),(300,308),(262,300),(240,280),(219,250),(219,222),(238,200),(240,160)])
R=rosto.crop((215*U,110*U,430*U,332*U));R1=R.crop((0,0,R.width,108*U)).resize((round(215*h),round(108*h)),Image.LANCZOS);R2=R.crop((0,108*U,R.width,R.height)).resize((round(215*h),round(114*h*.74)),Image.LANCZOS)
hw=1.07;F=Image.new('RGBA',(R1.width,R1.height+R2.height),(0,0,0,0));F.paste(R1,(0,0));F.paste(R2,(0,R1.height));F=F.resize((round(F.width*hw),F.height),Image.LANCZOS)
d=Image.new('RGBA',(T*2,T*2),(0,0,0,0));ImageDraw.Draw(d).ellipse([v*2 for v in (296,py(110)-4,536,py(110)+190)],fill=(163,92,205,255));c.alpha_composite(d.resize((T,T),Image.LANCZOS))
c.alpha_composite(F,(round(416-(322-215)*h*hw),round(py(110))))
coroa=corta([(262,130),(250,60),(300,15),(345,15),(395,60),(382,130),(345,136),(300,136)]);ch=1.12
poe(coroa,(240,15,400,138),ch,ch,416-(322-240)*ch,py(127)-(131-15)*ch)
# olhos maiores
for x0,x1 in ((262,306),(339,382)):
    q=1.38;cx=(x0+x1)/2;cy=190.5;olho=corta(elipses=[(x0,168,x1,213)]);w=(x1-x0)*h*q;H=45*h*q
    poe(olho,(x0,168,x1,213),h*q,h*q,416+(cx-322)*h*1.17-w/2,py(cy)-H/2+8)
# cetro
cet=np.array(m);r,g,b=[cet[...,i].astype(int) for i in range(3)];roxo=(b>g+25)&(r>g+15)&(b>90)
k=np.zeros(cet.shape[:2],bool);k[184*U:350*U,114*U:169*U]=True;yy,xx=np.mgrid[0:640*U,0:640*U];disco=((xx/U-141)**2+(yy/U-210)**2)<27**2;k&=(~roxo|disco)
cet[...,3]=np.where(k,cet[...,3],0);cet=Image.fromarray(cet).filter(ImageFilter.MedianFilter(3))
poe(cet,(112,184,172,350),sx,sx,416-(322-112)*sx,y0+50*.98-(350-184)*sx+2)
br=corta(elipses=[(295,307,349,361)]);bs=1.25;poe(br,(295,307,349,361),bs,bs,416-27*bs-4,y0+14)
tr=corta([(302,205),(340,205),(368,255),(378,285),(398,285),(405,300),(396,322),(370,330),(345,322),(326,290),(312,250)])
c.convert('RGB').save('esboco.png')
