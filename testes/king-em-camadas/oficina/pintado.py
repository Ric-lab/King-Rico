# As duas peças pintadas por gerador (FLUX.2 klein 4B, nesta máquina): o braço dobrado da mão na boca e o forro da capa aberta.
# Só elas vêm da pintura; a cor sai do King aprovado (tons do braço, das unhas e da capa dele). O resto do King não é tocado.
from pathlib import Path
import numpy as np, cv2, pickle
from PIL import Image
from scipy import ndimage as nd
from corta import S,N,curva,suave_
AQUI=Path(__file__).resolve().parent/'pintado'; lz=lambda c:c@np.float32([.3,.55,.15])

def tons(ref,z,Y,p0=2,p1=99,n=17,raio=7):
    """As cores que o desenho aprovado tem em `z`, da sombra à luz, para cada claridade Y."""
    y=lz(ref); f=np.linspace(np.percentile(y[z],p0),np.percentile(y[z],p1),n); c=[nd.gaussian_filter1d([np.median(ref[z&(np.abs(y-v)<raio)][:,k]) for v in f],1.) for k in range(3)]; return np.stack([np.interp(Y,f,q) for q in c],-1)
def nivela(y,z,ref,zr,pcs=(2,10,25,50,75,90,98)):
    """Leva a claridade da pintura para a do desenho aprovado, percentil por percentil."""
    a=np.percentile(y[z],pcs); b=np.percentile(ref[zr],pcs); return np.interp(y,np.r_[a[0]-60,a,a[-1]+60],np.r_[b[0]-22,b,b[-1]+18])
def cheia(pts,h,w,k=4):
    im=np.zeros((h*k,w*k),np.uint8); cv2.fillPoly(im,[np.round((np.float32(pts)+.5)*k*16-8).astype(np.int32)],255,cv2.LINE_AA,4); return cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def espalha(rgb,sei):
    """Fora de `sei`, a cor do vizinho mais perto, amaciada."""
    n=nd.distance_transform_edt(~sei,return_distances=False,return_indices=True); c=rgb[n[0],n[1]]; b=cv2.GaussianBlur(c,(0,0),3); return np.where(sei[...,None],rgb,b)

# ---------- braço da mão na boca ----------
BX,BY=500,380   # canto do recorte na pintura
BRACO=[(538,437),(539,446),(543,453),(545,464),(547,480),(551,496),(558,512),(567,526),(576,541),(585,558),(595,576),(607,592),(620,606),(633,619),(646,629.5),(661,636.5),(676,640.5),(692,641),(706,639),(719,634),(732,624.5),(742,611),(748.5,596),(751.5,578),(751.5,560),(749.5,541),(746,522),(741,506),(735,495),(727,486),(717,480),(707,477),(695,479),(683,485),(672,493),(664,499),(655,491),(648,482),(646,470),(648,456),(649,446),(647,434),(642,425),(636,419),(628,416),(618,411),(606,409),(594,409),(586,411),(577,409),(567,411),(559,416),(554,425),(547,426),(541,431)]
ESCALA,LUGAR=.567,(482,284)   # tamanho e lugar no desenho: a beirada de fora do ombro em x, o alto das unhas em y
DOBRA_=[(664,499),(677,506),(690,513),(702,521),(712,530),(720,540),(726,552)]   # onde o antebraço encosta no braço de cima
def braco(C):
    im=np.asarray(Image.open(AQUI/'braco-unha.webp').convert('RGB')).astype(np.float32); h,w=im.shape[:2]; q=curva(BRACO)-[BX,BY]; yy,xx=np.mgrid[0:h,0:w].astype(np.float32)
    # a beirada vai para onde o azul da pele cai de verdade (menos nas unhas, onde vale o traço)
    az=cv2.GaussianBlur(im,(0,0),.6)[...,2]; tg=np.roll(q,-2,0)-np.roll(q,2,0); n=np.stack([-tg[:,1],tg[:,0]],-1)/np.maximum(np.hypot(*tg.T),1e-3)[:,None]; m=cheia(q,h,w)>.5
    if np.mean([m[int(y+4*b),int(x+4*a)] for (x,y),(a,b) in zip(q,n)])<.5: n=-n
    ts=np.arange(-2,5.01,.25); am=np.stack([nd.map_coordinates(az,[q[:,1]+t*n[:,1],q[:,0]+t*n[:,0]],order=1) for t in ts],-1); g=np.gradient(am,axis=1); k=g.argmax(1); f=np.clip((g.max(1)-3)/6,0,1)*((q[:,1]>420-BY)&~((q[:,0]<560-BX)&(q[:,1]<456-BY))); d=ts[k]; s=lambda v:nd.gaussian_filter1d(v,4,mode='wrap'); d=(s(d*f)/np.maximum(s(f),.05)*np.clip(s(f)*2,0,1)).clip(-1.5,4); q=q+n*(d+.5)[:,None]
    al=cheia(q,h,w); m=al>.5; dentro=nd.distance_transform_edt(m)
    unha=(im[...,0]>im[...,2]*1.0)&(im[...,1]>im[...,2]*.78)&(lz(im)>95)&m&(yy<462-BY); unha=nd.binary_fill_holes(nd.binary_opening(unha,iterations=1)); l,c=nd.label(unha); unha=np.isin(l,[i+1 for i in range(c) if (l==i+1).sum()>200]); pele=m&~nd.binary_dilation(unha,iterations=2)&(dentro>2)
    # cores do King aprovado
    cai,ac=C['caido']; erg,ae=C['erguido']; yy2,xx2=np.mgrid[0:N,0:N]; er=nd.binary_erosion(ae>.9,iterations=5); nail=lambda c:(c[...,0]>c[...,2]*1.0)&(c[...,1]>c[...,2]*.80)&(lz(c)>110); pr=er&~nd.binary_dilation(nail(erg),iterations=4); ur=nd.binary_erosion(er&nail(erg),iterations=2)
    y=lz(im); P=tons(erg,pr,nivela(y,pele,lz(erg),pr)); U=tons(erg,ur,nivela(y,nd.binary_erosion(unha,iterations=1),lz(erg),ur)); u=cv2.GaussianBlur(unha.astype(np.float32),(0,0),.7)[...,None]; cor=P*(1-u)+U*u
    # o ombro continua para cima, por baixo da gola, e a gola deixa sombra nele
    topo=cheia(curva([(640,506),(646,492),(656,479),(670,469),(688,463),(706,462),(722,467),(733,478),(740,492),(744.5,508),(746.5,524),(738,536),(700,530),(664,520)])-[BX,BY],h,w); tudo=np.maximum(al,topo*(yy<524-BY)); perto=(xx>664-BX)&(yy<512-BY); cor=espalha(cor,np.where(perto,dentro>6,dentro>1.6)); a=tudo
    alto=np.float32([(640,500),(664,499),(672,493),(683,485),(695,479),(707,477),(717,480),(727,486),(735,495),(741,506),(744,516)])-[BX,BY]; risco=np.zeros((h*4,w*4),np.uint8); cv2.polylines(risco,[np.round((alto+.5)*4).astype(np.int32)],False,255,1); d=cv2.resize(nd.distance_transform_edt(risco==0).astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)/4
    acima=cheia(np.concatenate([alto,np.float32([(760,516),(760,440),(620,440),(620,500)])-[BX,BY]]),h,w)>.5; so=np.where(acima,1,np.exp(-(d/9)**2))*(1-np.clip(al*cheia(np.concatenate([np.float32(DOBRA_)-[BX,BY],np.float32([(726,700),(500,700),(500,390),(664,390)])-[BX,BY]]),h,w),0,1)); so=(cv2.GaussianBlur(so.astype(np.float32),(0,0),1.2)*suave_((xx+BX-664)/40))[...,None]; cor=cor*(1-.55*so)+np.float32([26,4,30])*.55*so
    # a parte da frente (mão e antebraço), que passa por cima da gola: acaba na dobra do braço e some aos poucos no antebraço
    p=np.float32(DOBRA_)-[BX,BY]; frente=cheia(np.concatenate([p,np.float32([(726,700),(500,700),(500,390),(664,390),(664,499)])-[BX,BY]]),h,w); ax,ay=(690-BX,590-BY),(590-BX,440-BY); L=np.hypot(ay[0]-ax[0],ay[1]-ax[1]); sd=((xx-ax[0])*(ay[0]-ax[0])+(yy-ax[1])*(ay[1]-ax[1]))/L
    af=al*frente*suave_((sd-26)/34); return cor.clip(0,255).astype(np.float32),a.astype(np.float32),af.astype(np.float32)

# ---------- forro da capa aberta ----------
FX,FY=640,440   # canto do recorte na pintura
# contorno do pano na pintura: por baixo do braço, a barra dourada (por dentro), a barra de baixo e o lado da barriga
F_CIMA=[(680,574),(711,561),(743,545),(771,518),(791,489),(821,477),(855,471),(888,468)]
F_FORA=[(888,468),(888,500),(891,530),(898,560),(905,590),(911,620),(913,645),(912,664)]
F_BAIXO=[(664,871),(700,854),(745,834),(781,806),(836,764),(864,738),(897,699),(912,664)]
F_DENTRO=[(680,574),(683,600),(689,625),(690,660),(685,700),(676,740),(674,780),(670,820),(664,871)]
B_FORA=[(664,885),(686,880),(720,868),(765,846),(805,818),(850,782),(884,750),(915,712),(934,672)]   # beirada de fora da barra de baixo
def anda_(P,n):
    P=np.float32(P); d=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]; t=np.linspace(0,d[-1],n); q=np.stack([np.interp(t,d,P[:,k]) for k in (0,1)],1); return np.stack([nd.gaussian_filter1d(q[:,k],n/40,mode='nearest') for k in (0,1)],1)
def coons(cima,fora,baixo,dentro,h,w):
    u=np.linspace(0,1,w)[None,:,None]; v=np.linspace(0,1,h)[:,None,None]; c,f,b,d=anda_(cima,w)[None],anda_(fora,h)[:,None],anda_(baixo,w)[None],anda_(dentro,h)[:,None]
    return ((1-v)*c+v*b+(1-u)*d+u*f-((1-u)*(1-v)*d[:1]+u*(1-v)*f[:1]+(1-u)*v*d[-1:]+u*v*f[-1:])).astype(np.float32)
FW,FH,FB=104,212,14   # largura, altura e, dentro dela, a barra dourada de baixo
def forro(C):
    im=np.asarray(Image.open(AQUI/'forro-aberto.webp').convert('RGB')).astype(np.float32); pega=lambda m:cv2.remap(im,m[...,0]-FX,m[...,1]-FY,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
    k=3; T=pega(coons(F_CIMA,F_FORA,F_BAIXO,F_DENTRO,(FH-FB)*k,FW*k)); r,g,b=T[...,0],T[...,1],T[...,2]; bom=(r>b*1.5)&(g<r*.32+6)&~((r<34)&(b>r*.8)); bom=nd.binary_erosion(nd.binary_opening(bom,iterations=2),iterations=5,border_value=1)
    y=cv2.GaussianBlur(lz(espalha(T,bom)),(0,0),2.2); pano,pa=C['capaD']; fo,fa=C['forroD']; yy,xx=np.mgrid[0:N,0:N]; z1=(fa>.95)&(yy>760)&(yy<1120)&(fo[...,0]>fo[...,2]*1.8); z2=nd.binary_erosion((pa>.95)&(yy>800)&(yy<1100)&(pano[...,0]>pano[...,1]*4),iterations=4)
    ref=np.concatenate([fo[z1],pano[z2]]); yr=lz(ref); f=np.linspace(np.percentile(yr,2),np.percentile(yr,85),15); pal=np.stack([nd.gaussian_filter1d([np.median(ref[np.abs(yr-v)<4][:,c]) for v in f],1.) for c in range(3)],-1)
    q=np.clip((y-np.percentile(y,3))/(np.percentile(y,98)-np.percentile(y,3)),0,1); u=np.linspace(0,1,T.shape[1])[None]; v=np.linspace(0,1,T.shape[0])[:,None]; luz=(.10+.90*q**.80)*(.50+.50*suave_(v/.26))*(.55+.45*suave_((u-.12)/.40)); Y=f[0]+(f[-1]-f[0])*luz; cor=np.stack([np.interp(Y,f,pal[:,c]) for c in range(3)],-1)
    # barra de baixo: o mesmo ouro da capa aprovada
    H=pega(coons(F_BAIXO,[(912,664),(934,672)],B_FORA,[(664,871),(664,885)],FB*k,FW*k)); zo=(pa>.95)&(yy>900)&(yy<1120)&(pano[...,0]>150)&(pano[...,1]>80)&(pano[...,2]<90); yh=lz(H); ouro=tons(pano,zo,np.interp(yh,np.percentile(yh,[2,25,50,75,98]),np.percentile(lz(pano)[zo],[4,25,50,75,96])),raio=9); ouro=ouro*(.62+.38*suave_((u[...,None]-.10)/.45)); tudo=np.concatenate([cor,ouro],0)
    j=(FH-FB)*k; tudo[j-3:j]*=np.float32([.75,.6,.5])[:,None,None]; print('forro: faixa de claridade',f[0].round(1),f[-1].round(1)); return cv2.resize(tudo.astype(np.float32),(FW,FH),interpolation=cv2.INTER_AREA).clip(0,255)

if __name__=='__main__':
    C,_=pickle.load(open(S/'camadas.pkl','rb')); cor,a,af=braco(C); fo=forro(C); np.savez(S/'pintado.npz',cor=cor,a=a,af=af,forro=fo,escala=ESCALA,canto=np.float32([LUGAR[0]+(BX-752)*ESCALA,LUGAR[1]+(BY-409)*ESCALA])); Image.fromarray(np.concatenate([cv2.resize(fo,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC),cv2.resize(np.concatenate([c*q[...,None]+np.float32([120,150,190])*(1-q[...,None]) for c,q in ((lambda p:(p[0][940:1230,800:1110],p[1][940:1230,800:1110]))(C[n]) for n in ('capaD','forroD'))],0),(424,848),interpolation=cv2.INTER_AREA)],1).clip(0,255).astype(np.uint8)).save(S/'v-forro.png')
    f=np.float32([120,150,190]); v=[cor*a[...,None]+f*(1-a[...,None]),cor*af[...,None]+f*(1-af[...,None])]; e,ae=C['erguido']; e=e*ae[...,None]+f*(1-ae[...,None]); e=cv2.resize(e[420:780,780:1080],None,fx=1.0,fy=1.0)
    h=max(v[0].shape[0]*3,e.shape[0]*2); t=[cv2.resize(x,None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC) for x in v]+[cv2.resize(e,None,fx=1.9,fy=1.9)]; t=[np.pad(x,((0,h-x.shape[0]),(0,0),(0,0))) for x in t]; Image.fromarray(np.concatenate(t,1).clip(0,255).astype(np.uint8)).save(S/'v-braco.png')
