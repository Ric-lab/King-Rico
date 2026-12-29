"""Botões de baixo (−, SPIN e +) em vidro e ouro: da pintura às peças soltas que o jogo afunda.

    python -B testes/slot-na-roleta/arte/botoes/receita.py                      corta pintura.webp em roda-bt-*.webp
    python -B testes/slot-na-roleta/arte/botoes/receita.py nova saida.png       antes de cortar, assenta uma pintura nova em cima dos contornos do jogo

A pintura saiu do gerador que roda na própria máquina (arte/parque/pinta.py), a partir de esboco.webp e do texto em pedido.json.
O esboço é a tela do jogo sem número, sinais e letras, de (8,622) a (382,834,5) pontos na tela de 390x844. O gerador desvia alguns pontos:
"nova" desfaz o desvio, porque o pulso, o risco do automático e o recorte do SPIN seguem o contorno que já existia no jogo.
A pintura em uso é a semente 1, feita de um esboço com o fundo do encaixe do SPIN três pontos mais baixo; ele foi subido depois, para o número caber inteiro no escuro. O esboço guardado já está na altura certa.
O − e o + são luz acesa dentro do vidro (com_luz). Número da aposta e letras do SURE WIN não entram aqui: são a mesma luz, viva e nítida, em botoes.css e montar.mjs.
"""
import os,re,sys
import cv2,numpy as np
from PIL import Image
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import distance_transform_edt,gaussian_filter1d
from scipy.spatial import ConvexHull
AQUI=os.path.dirname(os.path.abspath(__file__));K=1408/374;O=np.array([8,622])          # pontos da pintura por ponto da tela, e o canto dela
P=lambda q:(np.asarray(q,float)-O)*K
# ---- contornos, em pontos da tela de 390
TAMPA='M138 3 Q177 3 205 8 Q223 10 229 27 L248 83 Q251 92 237 95 Q139 111 40 96 Q26 94 28 84 L48 26 Q53 10 72 8 Q107 3 138 3Z'
LADO='M28 84Q26 94 40 96Q139 111 237 95Q251 92 248 83L253 130Q139 149 25 131Z'
CASCO='M35 78Q138 60 242 78L260 121Q262 130 269 152L275 171Q278 183 265 185Q139 201 12 185Q0 183 2 171L8 152Q15 130 17 121Z'
TRILHO='M53.5 144.05Q138.5 154.35 223.5 144.05A15.5 15.5 0 0 1 223.5 175.05Q138.5 185.35 53.5 175.05A15.5 15.5 0 0 1 53.5 144.05Z'
def pontos(d,n=24):
    t=re.findall(r'[MLQAZ]|-?\d+\.?\d*',d);i=0;p=[];c=None;cur=(0,0)
    while i<len(t):
        if t[i] in 'MLQAZ':c=t[i];i+=1
        if c=='Z':break
        if c in 'ML':cur=(float(t[i]),float(t[i+1]));i+=2;p.append(cur);c='L' if c=='M' else c
        elif c=='Q':
            a=cur;b=(float(t[i]),float(t[i+1]));e=(float(t[i+2]),float(t[i+3]));i+=4
            for k in range(1,n+1):u=k/n;p.append(tuple((1-u)**2*a[j]+2*u*(1-u)*b[j]+u*u*e[j] for j in (0,1)))
            cur=e
        else:
            r=float(t[i]);e=(float(t[i+5]),float(t[i+6]));i+=7;cx,cy=(cur[0]+e[0])/2,(cur[1]+e[1])/2;a0=np.arctan2(cur[1]-cy,cur[0]-cx)
            for k in range(1,n+1):a=a0+np.pi*k/n;p.append((cx+r*np.cos(a),cy+r*np.sin(a)))
            cur=e
    return np.array(p)
KX,KY=181.05/277,126.5/195      # caixa do SPIN na tela: 104,98 x 655,12, com 181,05 de largura; a tampa e o lado começam 6 unidades acima da base
def do_spin(d,dy=0):q=pontos(d);return np.stack([104.98+q[:,0]*KX,655.12+(q[:,1]+dy)*KY],1)
tampa=do_spin(TAMPA,-6);lado=do_spin(LADO,-6);casco=do_spin(CASCO);trilho=do_spin(TRILHO)
def elipse(cx,cy,rx,ry,n=720):a=np.linspace(0,2*np.pi,n,endpoint=False);return np.stack([cx+rx*np.cos(a),cy+ry*np.sin(a)],1)
def envolve(*es):p=np.vstack([elipse(*e) for e in es]);return p[ConvexHull(p).vertices]
aro=lambda cx:envolve((cx,744,45,17),(cx,718,43,31));vidro=lambda cx:envolve((cx,707,35.3,25.6),(cx,720.3,35.3,22.2))
# ---- achar na pintura a beira de cada peça
def igual(p,n=360,fechado=True):
    q=np.vstack([p,p[:1]]) if fechado else p;d=np.r_[0,np.cumsum(np.hypot(*np.diff(q,axis=0).T))];s=np.linspace(0,d[-1],n,endpoint=not fechado)
    return np.stack([np.interp(s,d,q[:,i]) for i in (0,1)],1)
def normal(p,fechado=True):
    t=np.roll(p,-1,0)-np.roll(p,1,0) if fechado else np.gradient(p,axis=0);t/=np.maximum(np.hypot(*t.T)[:,None],1e-6);n=np.stack([t[:,1],-t[:,0]],1)
    return n if np.sum(p[:,0]*np.roll(p[:,1],-1)-np.roll(p[:,0],-1)*p[:,1])>0 else -n      # para fora
def acha(img,p,alcance,liso=3.2,fechado=True):   # o caminho mais forte e mais liso ao longo do contorno
    lab=cv2.GaussianBlur(cv2.cvtColor(img,cv2.COLOR_RGB2LAB).astype(np.float32),(0,0),1.2);n=normal(p,fechado);r=np.arange(-alcance-2,alcance+3);xy=(p[:,None]+n[:,None]*r[None,:,None]).astype(np.float32)
    m=np.stack([cv2.remap(lab[...,i],xy[...,0],xy[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE) for i in range(3)],-1)
    g=np.sqrt((((m[:,3:-1]-m[:,1:-3])*[1,1.4,1.4])**2).sum(-1));g=g/(g.max(1,keepdims=True)*.5+g.max()*.18);N,Q=g.shape;D=np.arange(Q);pen=liso*np.abs(D[:,None]-D[None])*.35
    G=np.vstack([g]*(2 if fechado else 1));soma=G[0].copy();vem=np.zeros(G.shape,int)
    for i in range(1,len(G)):t=soma[None]-pen;vem[i]=t.argmax(1);soma=G[i]+t.max(1)
    j=np.zeros(len(G),int);j[-1]=soma.argmax()
    for i in range(len(G)-1,0,-1):j[i-1]=vem[i,j[i]]
    o=np.roll(j[N//2:N//2+N],N//2) if fechado else j;return gaussian_filter1d((o-alcance).astype(float),2.5,mode='wrap' if fechado else 'nearest')
def ondas(o,peso,h,fechado,lim=1.2):   # desvio liso, em poucas ondas, que não se deixa levar por um degrau falso
    n=len(o);t=np.arange(n)/n;A=np.stack([np.ones(n)]+[f(2*np.pi*k*t) for k in range(1,h+1) for f in (np.cos,np.sin)],1) if fechado else np.stack([(2*t-1)**k for k in range(h+1)],1);w=peso.copy()
    for _ in range(40):c=np.linalg.lstsq(A*np.sqrt(w)[:,None],o*np.sqrt(w),rcond=None)[0];w=peso/(1+(np.abs(o-A@c)/lim)**2)
    return A@c
def beira(img,ref,alcance,h=4,fechado=True,desl=0,peso=None):
    r=igual(P(ref),360,fechado);n=normal(r,fechado);o=acha(img,r+n*desl,alcance,fechado=fechado)+desl;return r,r+n*ondas(o,np.ones(360) if peso is None else peso(r),h,fechado)[:,None]
# ---- pintura nova: primeiro uma curva só para a imagem toda, comparando beiras com o esboço; depois cada contorno do SPIN no lugar exato
def assenta(ref,pin):
    H,W=ref.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(np.float32);base=lambda x,y:(lambda u,v:np.stack([np.ones_like(u),u,v,u*u,u*v,v*v,u**3,u*u*v,u*v*v,v**3],-1))(x/W*2-1,y/H*2-1);B=base(X,Y);C=np.zeros((10,2))
    def forte(i,s):
        l=cv2.GaussianBlur(cv2.cvtColor(i,cv2.COLOR_RGB2LAB).astype(np.float32),(0,0),s);g=np.maximum.reduce([p*np.hypot(cv2.Sobel(l[...,k],cv2.CV_32F,1,0),cv2.Sobel(l[...,k],cv2.CV_32F,0,1)) for k,p in ((0,1),(1,1.3),(2,1.3))]);return np.minimum(g/(cv2.GaussianBlur(g,(0,0),24)+4),4)
    for al,jan,s in ((18,120,2.6),(8,90,1.8),(5,72,1.4)):
        d=(B@C).astype(np.float32);a=forte(ref,s);b=forte(cv2.remap(pin,X+d[...,0],Y+d[...,1],cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT),s);J=jan//2;pts=[]
        for y in range(J+2,H-J-2,34):
            for x in range(J+2,W-J-2,34):
                _,v,_,(i,j)=cv2.minMaxLoc(cv2.matchTemplate(b[y-J:y+J,x-J:x+J],a[y-J+al:y+J-al,x-J+al:x+J-al],cv2.TM_CCOEFF_NORMED))
                if v>.45 and 0<i<2*al and 0<j<2*al:pts.append((x,y,i-al,j-al,v))
        x,y,i,j,p=np.array(pts,float).T;A=base(x,y);D=np.stack([i,j],1);q=p.copy()
        for _ in range(25):S=np.sqrt(q)[:,None];c=np.linalg.lstsq(np.vstack([A*S,np.eye(10)*.05]),np.vstack([D*S,np.zeros((10,2))]),rcond=None)[0];q=p/(1+(np.hypot(*(D-A@c).T)/1.5)**2)
        C+=c
    d=(B@C).astype(np.float32);return cv2.remap(pin,X+d[...,0],Y+d[...,1],cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
def ajusta(img):
    H,W=img.shape[:2];y=lambda v:(v-622)*K;l=lado[lado[:,1]>734];l=l[np.argsort(l[:,0])];pares=[]
    for r,q,m in ((*beira(img,tampa,9,5),None),(*beira(img,casco,8,6,peso=lambda r:(r[:,1]>y(728))+1e-3),lambda r:r[:,1]>y(730)),(*beira(img,trilho,7,5),None),(*beira(img,l,8,4,False,-2),lambda r:abs(np.arange(360)-180)<164)):
        m=np.ones(360,bool) if m is None else m(r);pares.append((r[m][::6],q[m][::6]))
    fixo=np.array([[x,v] for x in np.linspace(0,W,9) for v in (0,H)]+[[x,v] for x in (0,130,260,W-260,W-130,W) for v in np.linspace(120,H-120,5)],float)
    a=np.vstack([p[0] for p in pares]+[fixo]);b=np.vstack([p[1] for p in pares]+[fixo]);f=RBFInterpolator(a,b-a,kernel='thin_plate_spline',smoothing=12)
    gy,gx=np.mgrid[0:H+8:8,0:W+8:8];d=f(np.stack([gx.ravel(),gy.ravel()],1).astype(float)).reshape(*gx.shape,2).astype(np.float32);Y,X=np.mgrid[0:H,0:W].astype(np.float32)
    dx,dy=(cv2.remap(d[...,i],X/8,Y/8,cv2.INTER_CUBIC) for i in (0,1));return cv2.remap(img,X+dx,Y+dy,cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REFLECT)
def tampo(img,ref):   # o gerador acinzenta o vidro liso do SPIN: devolve o roxo do esboço, com forma, reflexo e paredes da pintura
    lab=lambda i:cv2.cvtColor((i/255).astype(np.float32),cv2.COLOR_RGB2LAB);M=mascara(P(tampa),img.shape[:2])+1e-4;macio=lambda z:np.dstack([borra(z[...,i]*M,4)/borra(M,4) for i in range(3)]);A,Es=lab(img),macio(lab(ref));As=macio(A);cor=lambda z:np.hypot(z[...,1],z[...,2])
    branco=suave(74,92,A[...,0])*(1-suave(14,40,cor(A)));k=borra(np.clip(M,0,1),1.2)*(1-branco)*(.35+.65*np.clip((cor(Es)-cor(As))/np.maximum(cor(Es),1),0,1))
    return (np.clip(cv2.cvtColor((A+(Es-As)*np.dstack([k*.72,k,k])).astype(np.float32),cv2.COLOR_LAB2RGB),0,1)*255).round().astype(np.uint8)
# ---- cortar
AA=4;suave=lambda a,b,v:(lambda t:t*t*(3-2*t))(np.clip((v-a)/(b-a),0,1));borra=lambda m,s:cv2.GaussianBlur(m,(0,0),s)
def mascara(q,forma):
    h,w=forma;m=np.zeros((h*AA,w*AA),np.uint8);cv2.fillPoly(m,[np.round((q+.5)*AA*16).astype(int)],255,cv2.LINE_AA,4);return cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def limpa(img,m,d):   # leva a cor de dentro da peça para a beira e para fora dela: some a franja do que estava atrás
    dentro=distance_transform_edt(m>.5)>d;i=distance_transform_edt(~dentro,return_distances=False,return_indices=True);k=borra(dentro.astype(np.float32),.9)[...,None];return img*k+borra(img[i[0],i[1]].astype(np.float32),.9)*(1-k)
def anda(m,x,y):return cv2.warpAffine(m,np.float32([[1,0,x*K],[0,1,y*K]]),m.shape[::-1])
def junta(rgb,m,s,cor=(10,8,24)):a=m+s*(1-m);return (rgb*m[...,None]+np.array(cor,np.float32)*(s*(1-m))[...,None])/np.maximum(a,1e-4)[...,None],a      # peça por cima da sombra dela, numa imagem só
def ouro_quente(img,alvo=72.,forca=.8,sat=1.5,luz=10.):   # o ouro da pintura puxa para o oliva e fica mais apagado que o dos aros do jogo: acerta matiz, cor e meio-tom, sem tocar no brilho nem no vidro
    l=cv2.cvtColor(np.clip(img/255,0,1).astype(np.float32),cv2.COLOR_RGB2LAB);L,a,b=l[...,0],l[...,1],l[...,2];C=np.hypot(a,b);h=np.degrees(np.arctan2(b,a));w=suave(6,18,C)*suave(40,62,h)*(1-suave(118,135,h));t=np.clip(L/100,0,1)
    h2=np.radians(h+np.where(h>alvo,(alvo-h)*forca,0)*w);C=C*(1+(sat-1)*w*(1-t**3));l[...,0]=L+luz*w*4*t*(1-t);l[...,1]=C*np.cos(h2);l[...,2]=C*np.sin(h2);return np.clip(cv2.cvtColor(l,cv2.COLOR_LAB2RGB),0,1)*255
def grava(nome,rgb,a,caixa,q=90):
    x0,y0,x1,y1=caixa;w,h=int(round(x1-x0)),int(round(y1-y0));f=cv2.warpAffine(np.dstack([np.clip(rgb,0,255)*a[...,None],a*255]).astype(np.float32),np.float32([[1,0,x0],[0,1,y0]]),(w,h),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    al=np.clip(f[...,3:],0,255);u=Image.fromarray(np.dstack([np.clip(np.where(al>0,f[...,:3]*255/np.maximum(al,1e-3),0),0,255),al]).round().astype(np.uint8));p=os.path.join(AQUI,nome);u.save(p,quality=q,method=6,alpha_quality=95);print(nome,u.size,os.path.getsize(p)//1024,'KB')
# unidades do jogo (botoes.css) -> pintura: SPIN em 277x195 e tecla em 132x120
SX=lambda x:(104.98-8+x*KX)*K;SY=lambda y:(655.12-622+y*KY)*K;TU=.6966*K;TX=lambda x,cx:(cx-8)*K+(x-66)*TU;TY=lambda y:(680-622)*K+y*TU
def corta_spin(img):
    H,W=img.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(np.float32);M=lambda q:mascara(q,(H,W));mt,ml,mb,tr=(M(P(q)) for q in (tampa,lado,casco,trilho));corpo=np.maximum(mt,ml)
    # aceso (girando, apertado): a luz nasce no meio do vidro e enche a peça
    def acende(v,cx,cy,rx,ry,f):d=np.exp(-(((X-SX(cx))/(rx*KX*K))**2+((Y-SY(cy))/(ry*KY*K))**2))[...,None];return 255*(1-(1-np.clip(v/255*1.16+.03,0,1))*(1-np.array([.88,.12,.96],np.float32)*d*f))
    t=limpa(img,mt,2.5);c=(SX(0),SY(-6),SX(277),SY(101));grava('roda-bt-tampa.webp',t,mt,c);grava('roda-bt-tampa-on.webp',acende(t,138,62,95,46,.62),mt,c)
    l=limpa(img,((corpo>.5)&(mt<.5))*1.,2.);c=(SX(0),SY(-6),SX(277),SY(137));grava('roda-bt-lado.webp',l,ml,c);grava('roda-bt-lado-on.webp',acende(l,138,128,120,30,.5),ml,c)
    # base: o ouro, com o vão escuro do encaixe onde estavam a tampa e o lado, e a sombra no piso (contato fino, mais uma mancha larga e fraca; luz do alto à esquerda)
    k=borra(corpo,1.)[...,None];v=np.clip((Y-SY(60))/(SY(143)-SY(60)),0,1)[...,None];base=limpa(img,mb*(1-corpo),2.5)*(1-k)+(np.array([26,6,44],np.float32)*(1-v)+np.array([64,18,70],np.float32)*v)*k
    y=(728-622)*K;som=lambda dx,dy,g,f:borra(anda(mb,dx,dy),g*K)*f*suave(y-6*K,y+2*K,Y);c=(SX(-26),SY(44),SX(303),SY(232));grava('roda-bt-base.webp',*junta(base,mb,1-(1-som(0,1.6,1.1,.62))*(1-som(2.5,6.,4.6,.42))),c)
    # trilho verde do SURE WIN: o mesmo encaixe com a sombra da pintura, e luz de esmeralda por dentro
    q=igual(trilho,720);q=P(q)-normal(P(q))*.35;l=borra(img,1.2).mean(-1);l/=max(1,np.percentile(l[tr>.9],96));d=np.exp(-(((X-SX(138.5))/(96*KX*K))**2+((Y-SY(168))/(13*KY*K))**2));v=np.clip(.10+l*.40+d*.42,0,1)
    grava('roda-bt-trilho-on.webp',np.stack([np.interp(v,[0,.25,.5,.75,1],z) for z in ((0,0,2,34,150),(30,78,138,200,250),(22,54,88,124,190))],-1),M(q),c)
def sinal(mais,forma,cx,cy=706.6,a=13.2,b=11.6,e=4.1,r=1.7):   # traço cheio, reto e centrado, de cantos macios
    H,W=forma;S=np.zeros((H*2,W*2),np.uint8)
    for x0,y0,x1,y1 in [(cx-a,cy-e*.94,cx+a,cy+e*.94)]+([(cx-e,cy-b,cx+e,cy+b)] if mais else []):
        q=[(X+r*np.cos(t),Y+r*np.sin(t)) for X,Y,g in ((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)) for t in np.radians(np.linspace(g,g+90,12))];cv2.fillPoly(S,[np.round(P(q)*32).astype(int)],255,cv2.LINE_AA,4)
    return cv2.resize(S,(W,H),interpolation=cv2.INTER_AREA).astype(np.float32)/255
def com_luz(v,m):   # o sinal é luz acesa dentro do vidro: miolo branco e nítido, clarão da cor do vidro em volta, um pouco mais para cima, e o reflexo dele no fundo do encaixe
    g=lambda x,s:borra(x,s*K);tela=lambda a,c,f:255-(255-a)*(1-np.clip(f,0,1)[...,None]*np.array(c,np.float32)/255);y=np.where(m.max(1)>.5)[0];meio=(y[0]+y[-1])/2
    v=v*(1-.34*np.clip(g(m,6.)*2.2,0,1)[...,None]);chao=cv2.warpAffine(m,np.float32([[1,0,0],[0,-.55,meio*1.55+15.5*K]]),m.shape[::-1])
    for c,f in (((0,84,255),g(m,8.)*2.1),((0,150,255),g(anda(m,0,-3.4),4.2)*1.5),((30,190,255),g(m,2.6)*1.25),((110,226,255),g(chao,1.5)*.42),((170,240,255),g(m,.9)*1.15)):v=tela(v,c,f)
    k=np.clip(g(m,.7)*2-1,0,1)[...,None];c=np.array([206,246,255],np.float32)*(1-k)+255*k;return v*(1-m[...,None])+c*m[...,None]
def corta_tecla(img,cx,l,nome,mais):
    H,W=img.shape[:2];Y,X=np.mgrid[0:H,0:W].astype(np.float32);u=np.clip(img,0,255).astype(np.uint8);ma=mascara(beira(u,aro(cx),10)[1],(H,W));md=mascara(beira(u,vidro(cx),8)[1],(H,W))
    fx,fy=P([cx,718.2]);rx,ry,RX=36.6*K,26.2*K,43*K;d=np.hypot((X-fx)/rx,(Y-fy)/ry);furo=mascara(P(elipse(cx,718.2,36.6,26.2)),(H,W))
    # atrás do vidro a pintura não tem aro: anda pela volta e emenda as duas pontas que aparecem, para quando o vidro desce
    tapa=(cv2.dilate((md>.02).astype(np.uint8),np.ones((9,9)))>0).astype(np.float32);ta=np.radians(np.arange(180,361));n=24;volta=np.zeros((n,181,3),np.float32)
    for j in range(n):
        f=1+(j+.5)/n*(RX/rx-1);xs,ys=((fx+rx*f*np.cos(ta)).astype(np.float32)[None],(fy+ry*f*np.sin(ta)).astype(np.float32)[None]);cor=cv2.remap(img.astype(np.float32),xs,ys,cv2.INTER_LINEAR)[0];ve=np.where(cv2.remap(tapa,xs,ys,cv2.INTER_LINEAR)[0]<.01)[0]
        volta[j]=np.stack([np.interp(np.arange(181),ve,cor[ve,k]) for k in range(3)],-1) if len(ve)>4 else cor
    graus=np.degrees(np.arctan2((Y-fy)/ry,(X-fx)/rx))%360-180;anel=(d>=.97)&(d<=RX/rx*1.03)&(tapa>0)&(Y<fy);r=np.where(anel[...,None],cv2.remap(volta,np.clip(graus,0,180).astype(np.float32),np.clip((d-1)/(RX/rx-1)*n-.5,0,n-1).astype(np.float32),cv2.INTER_LINEAR),img);r=limpa(r,ma,2.)
    t=np.clip((Y-fy+ry)/(2*ry),0,1)[...,None];k=borra(furo,.8)[...,None];r=r*(1-k)+(np.array([10,8,26],np.float32)*(1-t)+np.array([36,24,40],np.float32)*t)*k
    y=(735-622)*K;som=lambda dx,dy,g,f:borra(anda(ma,dx,dy),g*K)*f*suave(y-4*K,y+3*K,Y);c=(TX(-14,cx),TY(-8),TX(146,cx),TY(146));grava(f'roda-bt-aro-{l}.webp',*junta(r,ma,1-(1-som(0,1.5,1.,.62))*(1-som(2.4,5.,4.2,.42))),c)
    grava(f'roda-bt-beira-{l}.webp',r,ma*(1-furo)*np.clip(Y-fy+.5,0,1),c)      # a frente do aro passa por cima do vidro que desce
    v=limpa(img,md,2.);c=(TX(8,cx),TY(-4),TX(124,cx),TY(96));grava(f'roda-bt-vidro-{nome}.webp',com_luz(v,sinal(mais,(H,W),cx)),md,c)
    if mais:grava('roda-bt-vidro-liso.webp',v,md,c)      # limite da aposta: sem sinal, com o cadeado por cima
if __name__=='__main__':
    le=lambda f:np.array(Image.open(f).convert('RGB'))
    if sys.argv[1:2]==['nova']:ref=le(os.path.join(AQUI,'esboco.webp'));Image.fromarray(tampo(ajusta(assenta(ref,le(sys.argv[2]))),ref)).save(os.path.join(AQUI,'pintura.webp'),quality=96,method=6)
    img=ouro_quente(le(os.path.join(AQUI,'pintura.webp')).astype(np.float32));corta_spin(img);corta_tecla(img,61,'e','menos',False);corta_tecla(img,329,'d','mais',True)
