# Rico Robot em peças, a partir da pintura aprovada (frente de pelúcia, 1448x1264): tronco com barriga, dois braços, borda média da cabeça, textura do cristal e reflexo.
# A pintura veio com uma luz própria (creme da esquerda, azul da direita, sombra embaixo). Ela sai daqui, e o jogo ilumina o boneco conforme a cidade (dono, 01/01/2027): cor lisa do pelo numa folha, volume e sombra de contato noutra (rico-volume).
# Uso: python pecas.py <pintura.png, sem o miolo do vidro e sem cabeça> <pasta de saída>. Parado, tronco + braços remontam a pintura: a diferença sai no fim.
import cv2,json,os,sys,numpy as np
A=os.path.dirname(os.path.abspath(__file__));O=cv2.imread(sys.argv[1],-1);S=sys.argv[2];H,W=O.shape[:2];EIXO=723.5
y,x=np.mgrid[0:H,0:W].astype(np.float32);b,g,r,a=[O[...,i].astype(np.float32) for i in range(4)]
# Barriga: o creme ligado ao meio do corpo. O fio claro da beira do braço fica de fora porque não encosta nela.
creme=((r-g<62)&(a>200)&(y>605)).astype(np.uint8);creme=cv2.morphologyEx(creme,cv2.MORPH_OPEN,np.ones((5,5)));_,l=cv2.connectedComponents(creme);bar=np.uint8(l==l[850,724])
bar=cv2.morphologyEx(bar,cv2.MORPH_CLOSE,np.ones((25,25)));bar=cv2.GaussianBlur(bar.astype(np.float32),(0,0),3.2);bar=np.clip((bar-.5)*3+.5,0,1)
# Cor do pelo sem a luz: divide pelo borrão local e devolve a cor média da peça. As dobras escuras (polegar, pescoço) ficam; os clarões da beira, não.
def borra(v,m,q):
 w=cv2.GaussianBlur(m,(0,0),q)+1e-4;return cv2.GaussianBlur(v*(m[...,None] if v.ndim==3 else m),(0,0),q)/(w[...,None] if v.ndim==3 else w)
def semluz(img,m,cor,q=9,dobra=.55):
 f=img[...,:3].astype(np.float32);p=borra(f,m,q);lum=p.mean(2);larga=borra(lum,m,46);k=np.clip(lum/np.maximum(larga,1),0,1)**dobra
 return np.clip(f/np.maximum(p,1)*np.float32(cor)*k[...,None],0,255)
def volume(m): # incha o contorno como um balão: a altura é a raiz da solução de Poisson
 from scipy.sparse import coo_matrix;from scipy.sparse.linalg import spsolve
 q=cv2.resize(m,(W//2,H//2),interpolation=cv2.INTER_AREA)>.5;n=int(q.sum());ix=-np.ones(q.shape,int);ix[q]=np.arange(n);yy,xx=np.nonzero(q);li=[np.arange(n)];co=[np.arange(n)];va=[np.full(n,4.)]
 for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):v=ix[yy+dy,xx+dx];o=v>=0;li.append(np.arange(n)[o]);co.append(v[o]);va.append(np.full(o.sum(),-1.))
 u=np.zeros(q.shape,np.float32);u[q]=spsolve(coo_matrix((np.concatenate(va),(np.concatenate(li),np.concatenate(co)))).tocsc(),np.ones(n));h=cv2.GaussianBlur(1.55*np.sqrt(u),(0,0),2.2)
 gy,gx=np.gradient(h);N=np.dstack([-gx,gy,np.ones_like(h)]);N/=np.linalg.norm(N,axis=2)[...,None] # x para a direita, y para cima
 return cv2.resize(N,(W,H),interpolation=cv2.INTER_LINEAR)
ROSA,CREME=(172,128,238),(226,214,236) # azul, verde, vermelho
mr=(a/255)*(1-bar);mb=(a/255)*bar;N=volume(mr);nb=np.dstack([(x-724)/318,(850-y)/300,np.zeros_like(x)]);k=np.maximum(1,np.hypot(nb[...,0],nb[...,1])*1.02);nb[...,:2]/=k[...,None];nb[...,2]=np.sqrt(np.clip(1-(nb[...,:2]**2).sum(2),0,1));N=N*(1-bar[...,None])+nb*bar[...,None]
pele=semluz(O,mr,ROSA)*(1-bar[...,None])+semluz(O,mb,CREME)*bar[...,None]
# Sombra de contato: a cabeça em cima dos ombros, e o rosa em cima da barriga.
cab=np.hypot(x-723.5,y-247.5)-220;oc=1-.42*np.exp(-np.clip(cab,0,None)/26);d=cv2.distanceTransform(np.uint8(mr<.5),cv2.DIST_L2,5);oc*=1-bar*.45*np.exp(-d/20)
O=np.dstack([pele,a]).clip(0,255).astype(np.uint8);V=np.dstack([oc*255,N[...,1]*127.5+127.5,N[...,0]*127.5+127.5]).clip(0,255).astype(np.uint8) # grava em azul, verde, vermelho = sombra, y, x
# Eixo do braço, do ombro à ponta da mão.
P=np.float32([[640,552],[600,547],[530,538],[455,556],[388,600],[333,664],[303,735],[292,800],[289,862]])
def curva(P,n=400):
 Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]);o=[]
 for i in range(1,len(Q)-2):
  for t in np.linspace(0,1,60,endpoint=False):
   p0,p1,p2,p3=Q[i-1:i+3];o.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
 o.append(P[-1]);o=np.float32(o);d=np.r_[0,np.cumsum(np.hypot(*np.diff(o,axis=0).T))];u=np.linspace(0,d[-1],n);return np.c_[np.interp(u,d,o[:,0]),np.interp(u,d,o[:,1])],d[-1]
C,L=curva(P)
def braco(lado):
 X=x if lado<0 else 2*EIXO-x;k=np.zeros((H,W),np.float32)+1e9;s=np.zeros((H,W),np.float32)
 m=(X<700)&(y>400)&(y<900);px=np.c_[X[m],y[m]]
 from scipy.spatial import cKDTree
 dd,i=cKDTree(C).query(px);s[m]=i/(len(C)-1)*L;k[m]=dd
 raiz=np.clip((s-26)/34,0,1);raiz=raiz*raiz*(3-2*raiz)
 al=a*(k<121)*raiz*(1-bar)*np.clip((665-X)/8,0,1);_,l,st,_=cv2.connectedComponentsWithStats((al>90).astype(np.uint8));um=cv2.dilate(cv2.morphologyEx(np.uint8(l==1+st[1:,4].argmax()),cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13))),np.ones((5,5))) # só o braço, sem os fios da beira da barriga
 return al*um,(k<121)*(s>72)*(1-bar)
al=[braco(-1),braco(1)]
cobre=sum(c for _,c in al) # onde o braço cobre por inteiro, o tronco sai: ali aparece o fundo quando ele levanta
rosa=(1-bar)*np.clip(1-np.uint8(cobre>.9),0,1);ta=a*np.maximum(rosa,bar);_,l,st,_=cv2.connectedComponentsWithStats((ta>40).astype(np.uint8));ta=ta*cv2.dilate(np.uint8(l==1+st[1:,4].argmax()),np.ones((3,3)));ta[y>800]=0
def peca(al,cx):x0,y0,x1,y1=cx;return np.dstack([O[y0:y1,x0:x1,:3],al[y0:y1,x0:x1].clip(0,255).astype(np.uint8)])
K=.72;caixas={'tronco':[400,436,1048,800],'esq':[186,428,670,860],'dir':[778,428,1262,860]};im={'tronco':peca(ta,caixas['tronco']),'esq':peca(al[0][0],caixas['esq']),'dir':peca(al[1][0],caixas['dir'])}
def menor(q,w,h): # encolhe com a transparência já multiplicada, para a beira não escurecer
 f=q.astype(np.float32);f[...,:3]*=f[...,3:]/255;f=cv2.resize(f,(w,h),interpolation=cv2.INTER_AREA);f[...,:3]/=np.maximum(f[...,3:]/255,1e-3);return f.clip(0,255).astype(np.uint8)
folha=np.zeros((652,808,4),np.uint8);D={'eixo':EIXO,'braco':[[round(float(v),1) for v in p] for p in curva(P,13)[0]],'largo':121,'pecas':{}}
vol=np.zeros((652,808,3),np.uint8);vol[:]=(255,128,128)
def poe(n,q,X,Y,cx):
 w,h=q.shape[1],q.shape[0];folha[Y:Y+h,X:X+w]=q;D['pecas'][n]={'folha':[X,Y,w,h],'caixa':cx}
 if n!='anel':
  v=V[cx[1]:cx[3],cx[0]:cx[2]].copy();fora=O[cx[1]:cx[3],cx[0]:cx[2],3]<128;_,i=cv2.distanceTransformWithLabels(np.uint8(fora),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL);tab=np.zeros((i.max()+1,3),np.uint8);tab[i[~fora]]=v[~fora];v=tab[i];vol[Y:Y+h,X:X+w]=cv2.resize(v,(w,h),interpolation=cv2.INTER_AREA) # a beira repete para fora: sem risco no contorno
for n,X,Y in (('tronco',2,2),('esq',2,336),('dir',354,336)):q=im[n];poe(n,menor(q,round(q.shape[1]*K),round(q.shape[0]*K)),X,Y,caixas[n])
an=cv2.imread(A+'/anel.png',-1);n=an.shape[0];yy,xx=np.mgrid[0:n,0:n].astype(np.float32);rr=np.hypot(xx-n/2+.5,yy-n/2+.5)*456/n;ma=an[...,3]/255.;lz=semluz(an,np.float32(ma),ROSA,8,0) # a borda guarda só a sombra de dentro, igual na volta toda
an=np.dstack([lz*(1-.55*np.exp(-np.clip(rr-187,0,None)/7))[...,None],an[...,3]]).clip(0,255).astype(np.uint8);poe('anel',menor(an,328,328),474,2,[496,20,952,476])
D['folha']=[folha.shape[1],folha.shape[0]]
cv2.imwrite(S+'/rico-robot.png',folha);tx=cv2.resize(cv2.imread(A+'/textura.png'),(256,256),interpolation=cv2.INTER_AREA);rf=cv2.resize(cv2.imread(A+'/reflexo.png',-1)[...,3],(256,256),interpolation=cv2.INTER_AREA);tx[...,0]=rf
cv2.imwrite(S+'/rico-cristal.png',tx);json.dump(D,open(S+'/rico-robot.json','w'),separators=(',',':'))
from PIL import Image
cv2.imwrite(S+'/rico-volume.png',cv2.resize(vol,(404,326),interpolation=cv2.INTER_AREA));Image.open(S+'/rico-volume.png').save(S+'/rico-volume.webp',quality=90,method=6);Image.open(S+'/rico-robot.png').save(S+'/rico-robot.webp',quality=88,alpha_quality=92,method=6);Image.open(S+'/rico-cristal.png').save(S+'/rico-cristal.webp',quality=86,method=6)
t=np.zeros((H,W,4),np.float32)
for A_ in (ta,al[0][0],al[1][0]):k=A_/255.;t[...,3]=k+t[...,3]*(1-k);
d=np.abs(t[...,3]-a/255.)[(y<795)];print('comprimento',round(float(L)),'diferença da pintura: máx',round(float(d.max()),3),'pontos acima de 0,1:',int((d>.1).sum()),{f:os.path.getsize(S+'/'+f)//1024 for f in ('rico-robot.webp','rico-volume.webp','rico-cristal.webp')})
