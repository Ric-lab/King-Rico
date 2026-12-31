"""King com toque de pelúcia: três graus, só para o dono escolher (28/12/2026). Não está no jogo.

Pedido: "o que temos atualmente mas mais como um bicho de pelúcia tipo um leve toque de pelúcia nele".
O King aprovado continua por baixo (rosto, olhos, coroa, capa, cetro, cor); da pintura vem só o pelo.
1. python veste.py ref                      -> ref.png, a pose aprovada em fundo branco (depois de montar.mjs)
2. ../parque/pinta.py textos e pinta, 896x896, semente 1, partindo de ref.png: "veludo", "pelucia" e "costura" de pedidos.json
3. python veste.py pintura.png força raio cor saida.png   (sai também o .webp 640x640 no encaixe do jogo)
   opção 1: veludo .5 5 0 | opção 2: pelucia 1.05 8 .1 | opção 3: costura 1.05 10 .1
força = quanto do pelo aparece; raio = até que tamanho de detalhe vem da pintura; cor = quanto da cor larga vem da pintura.
A ponta da tromba, o trevo e a beira dos pés têm trato próprio, medido nesta pose (happy): conferir de novo em cada pose.
"""
import sys
import cv2
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from pathlib import Path
MESTRE=Path(__file__).resolve().parents[4]/'work/slot-na-roleta/site/assets/king-rico/violet-v4/happy.webp'
if sys.argv[1]=='ref':
    m=Image.open(MESTRE).convert('RGBA');b=m.crop(m.getchannel('A').point(lambda v:255 if v>30 else 0).getbbox());b=b.resize((round(b.width*840/b.height),840),Image.LANCZOS)
    w=Image.new('RGBA',(896,896),(255,)*4);w.alpha_composite(b,((896-b.width)//2,28));w.convert('RGB').save('ref.png');sys.exit()
pint,forca,raio,cor,sai=sys.argv[1],float(sys.argv[2]),float(sys.argv[3]),float(sys.argv[4]),sys.argv[5]
def lab(c):
    c=c/255.;c=np.where(c>.04045,((c+.055)/1.055)**2.4,c/12.92);l=np.cbrt(np.clip(c@np.array([[.4122214708,.5363325363,.0514459929],[.2119034982,.6806995451,.1073969566],[.0883024619,.2817188376,.6299787005]]).T,0,None))
    return l@np.array([[.2104542553,.793617785,-.0040720468],[1.9779984951,-2.428592205,.4505937099],[.0259040371,.7827717662,-.808675766]]).T
def rgb(L):
    m=L@np.array([[1,.3963377774,.2158037573],[1,-.1055613458,-.0638541728],[1,-.0894841775,-1.291485548]]).T;c=np.clip(m**3@np.array([[4.0767416621,-3.3077115913,.2309699292],[-1.2684380046,2.6097574011,-.3413193965],[-.0041960863,-.7034186147,1.707614701]]).T,0,1)
    return np.where(c>.0031308,1.055*c**(1/2.4)-.055,12.92*c)*255
T=896
m=Image.open(MESTRE).convert('RGBA');b=m.crop(m.getchannel('A').point(lambda v:255 if v>30 else 0).getbbox());k=840/b.height;b=b.resize((round(b.width*k),840),Image.LANCZOS)
o=Image.new('RGBA',(T,T),(0,0,0,0));o.alpha_composite(b,((T-b.width)//2,28));o=np.array(o).astype(float);oa=o[...,3]/255
O=np.array(Image.open('ref.png').convert('RGB')).astype(float);P=np.array(Image.open(pint).convert('RGB').resize((T,T))).astype(float)
# alinha a pintura ao desenho
g=lambda x:cv2.GaussianBlur(cv2.cvtColor(x.astype('uint8'),cv2.COLOR_RGB2GRAY),(0,0),5)
d=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM);f=d.calc(g(O),g(P),None);f=np.dstack([cv2.GaussianBlur(f[...,i],(0,0),34) for i in (0,1)]);f=np.clip(f,-10,10)
yy,xx=np.mgrid[0:T,0:T].astype('float32');P=cv2.remap(P.astype('float32'),xx+f[...,0].astype('float32'),yy+f[...,1].astype('float32'),cv2.INTER_CUBIC,borderValue=(255,255,255));P=np.clip(P,0,255).astype(float)
print('desvio médio',np.abs(f).mean().round(2),'máximo',np.abs(f).max().round(1))
LO,LP=lab(O),lab(P);hue=lambda L:np.degrees(np.arctan2(L[...,2],L[...,1]))%360;cr=lambda L:np.hypot(L[...,1],L[...,2])
roxo=lambda L:(hue(L)>285)&(hue(L)<345)&(cr(L)>.05)
verm=lambda L:((hue(L)>10)&(hue(L)<38))&(cr(L)>.09)
limpa=lambda x,n:nd.binary_opening(nd.binary_closing(x,iterations=2),iterations=n)
po,pp=limpa(roxo(LO)&(oa>.5),2),limpa(roxo(LP),2)
pele=nd.binary_fill_holes(po)&po&pp
macio=lambda x,s:np.clip(cv2.GaussianBlur(x.astype('float32'),(0,0),s),0,1)
mp=np.clip(macio(nd.binary_erosion(pele,iterations=2),2)*1.0,0,1)
# a ponta da tromba da pintura não tem o furo: ali entra só o fio curtinho
yy2,xx2=np.mgrid[0:T,0:T];ponta=np.clip(1.6-np.hypot(xx2-541,yy2-421)/30,0,1);mp=mp*(1-.8*ponta)
mv=macio(nd.binary_erosion(limpa(verm(LO)&(oa>.5),2)&limpa(verm(LP),2),iterations=2),2)*.7
def detalhe(L,M,s):
    # borrão só dentro da máscara, para a beira não virar risco
    w=M.astype('float32')+1e-4;return np.dstack([cv2.GaussianBlur((L[...,i]*w).astype('float32'),(0,0),s)/cv2.GaussianBlur(w,(0,0),s) for i in range(3)])
R=LO.copy()
bO,bP=detalhe(LO,pele,raio),detalhe(LP,pele,raio)
fio=LP-bP
# em volta do trevo o fio é contido, para a beira do desenho de baixo não aparecer dobrada
tv=np.clip(1.5-np.maximum(np.abs(xx-452)/72,np.abs(yy-580)/70)*1.0,0,1)[...,None];fio=fio*(1-tv)+np.clip(LP-detalhe(LP,pele,1.6),-.03,.03)*tv
alvo=bO+(LO-bO)*(1-min(1,forca)*.75*(1-tv))+fio*forca          # o traço largo é do King; o pelo é da pintura
alvo+=(bP-bO)*cor*np.array([1,.5,.5])
R=R*(1-mp[...,None])+alvo*mp[...,None]
v=verm(LO)&(oa>.5);bv,bw=detalhe(LO,v,6),detalhe(LP,verm(LP),6);R=R*(1-mv[...,None])+(LO+(LP-bw)*forca)*mv[...,None]
# beira de pelo: onde a pele encosta no fundo, a silhueta vem da pintura
base=np.median(P[...,1][pele]);ap=np.clip((250-P[...,1])/(250-base*1.15),0,1)
longe,ix=nd.distance_transform_edt(~nd.binary_erosion(po,iterations=3),return_indices=True)
outro=nd.binary_dilation((oa>.5)&~nd.binary_dilation(po,iterations=2),iterations=5)
fr=np.clip(1-(longe-9)/3,0,1)*(1-macio(outro,1.5));fr=np.where(nd.binary_dilation(oa>.5,iterations=9),fr,0)
fr=fr*np.clip((818-yy)/12,0,1)   # nos pés vale a beira de sempre, sem a sombra do chão da pintura
corf=R[ix[0],ix[1]];foraP=(oa<.98)
al=oa*(1-fr)+np.clip(ap,0,1)*fr
al=np.where(nd.binary_erosion(oa>.5,iterations=7),oa,al)
R=np.where(((oa<.97)&(fr>0))[...,None],corf,R)
ext=cv2.GaussianBlur((oa<.97).astype('float32'),(0,0),1.2)*(fr>0);R=R*(1-ext[...,None])+corf*ext[...,None]
out=np.dstack([np.clip(rgb(R),0,255),np.clip(al,0,1)*255]).round().astype('uint8');Image.fromarray(out,'RGBA').save(sai)

# também no encaixe do jogo, 640x640
q=606/840;j=Image.fromarray(out,'RGBA').resize((round(T*q),)*2,Image.LANCZOS);J=Image.new('RGBA',(660,660),(0,0,0,0));J.alpha_composite(j,(5,10));J.crop((10,10,650,650)).save(sai.replace('.png','.webp'),quality=92,alpha_quality=100)
