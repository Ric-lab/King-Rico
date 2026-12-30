
# Junta as camadas num atlas só (escala 640) e grava onde cada peça vive no desenho.
import pickle, json, sys
import numpy as np, cv2
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd
S=Path(__file__).resolve().parents[3]/'work/king-em-camadas'; OUT=Path(__file__).resolve().parents[1]
C,aux=pickle.load(open(S/'camadas.pkl','rb')); N=1280
MALHA=dict(orelhaE=13,orelhaD=13,corpo=17,cajado=0,sCaido=0,caido=12,aberto=12,erguido=12,sGola=15,gola=15,sRosto=14,branco=11,irisE=0,irisD=0,palpebra=7,palpebraBaixo=0,rosto=11,sorriso=9,triste=9,aberta=9,susto=0,sobrancelhaE=0,sobrancelhaD=0,sTromba=9,tromba=8,coroa=0)
def tom(c):   # o mesmo contraste e a mesma saturação que o jogo aplica hoje por filtro
    c=(c-127.5)*1.05+127.5; k=1.04; M=np.float32([[.213+.787*k,.715-.715*k,.072-.072*k],[.213-.213*k,.715+.285*k,.072-.072*k],[.213-.213*k,.715-.715*k,.072+.928*k]]); return (c.clip(0,255)@M.T).clip(0,255)
def meia(rgb,a):
    p=cv2.resize((rgb*a[...,None]).astype(np.float32),(640,640),interpolation=cv2.INTER_AREA); q=cv2.resize(a.astype(np.float32),(640,640),interpolation=cv2.INTER_AREA); return tom(p/np.maximum(q[...,None],1e-3)),q
pecas=[]
for n,passo in MALHA.items():
    c,a=meia(*[np.asarray(v,np.float32) for v in C[n]]); ys,xs=np.where(a>.012); x0,x1,y0,y1=max(xs.min()-2,0),min(xs.max()+3,640),max(ys.min()-2,0),min(ys.max()+3,640)
    near=nd.distance_transform_edt(a<.04,return_distances=False,return_indices=True); c=c[near[0],near[1]]
    pecas.append(dict(nome=n,x=int(x0),y=int(y0),w=int(x1-x0),h=int(y1-y0),passo=passo,im=np.dstack([c[y0:y1,x0:x1],a[y0:y1,x0:x1]*255])))
# sombra solta do King inteiro (hoje é um filtro do navegador): silhueta borrada, pequena
def silhueta(quais):
    al=np.zeros((N,N),np.float32)
    for n in quais: al=np.maximum(al,C[n][1])
    return cv2.resize(cv2.GaussianBlur(al,(0,0),18),(160,160),interpolation=cv2.INTER_AREA)*.38
tronco=('corpo','cajado','gola','rosto','tromba','coroa'); sem=silhueta(tronco); com=silhueta(tronco+('caido',))
# o braço solto tem a sombra dele, que some quando ele levanta; as duas juntas dão a sombra inteira
for nome,q in (('sombraE',silhueta(('orelhaE',))),('sombraD',silhueta(('orelhaD',))),('sombra',sem),('sombraBraco',(1-(1-com)/(1-sem)).clip(0,1))):
    ys,xs=np.where(q>.004); x0,x1,y0,y1=max(xs.min()-1,0),min(xs.max()+2,160),max(ys.min()-1,0),min(ys.max()+2,160)
    pecas.append(dict(nome=nome,x=int(x0*4),y=int(y0*4),w=int((x1-x0)*4),h=int((y1-y0)*4),passo=0 if nome in ('sombra','sombraBraco') else 26,esc=4,im=np.dstack([np.broadcast_to(np.float32([18,28,44]),(y1-y0,x1-x0,3)),q[y0:y1,x0:x1]*255])))
# empacota em prateleiras
L=1024; x=y=alt=0; ordem=sorted(pecas,key=lambda p:-p['im'].shape[0])
for p in ordem:
    h,w=p['im'].shape[:2]
    if x+w+4>L: x,y,alt=0,y+alt,0
    p['u'],p['v']=x+2,y+2; x+=w+4; alt=max(alt,h+4)
H=int(np.ceil((y+alt)/16)*16); at=np.zeros((H,L,4),np.float32)
for p in ordem:
    h,w=p['im'].shape[:2]; b=np.pad(p['im'],((2,2),(2,2),(0,0)),mode='edge'); at[p['v']-2:p['v']+h+2,p['u']-2:p['u']+w+2]=b
Image.fromarray(at.clip(0,255).astype(np.uint8)).save(OUT/'king-atlas.webp',quality=92,alpha_quality=95,method=6)
# quanto cada ponto do corpo é capa (balança) e quanto é pele (não balança)
rgb,a=C['corpo']; capa=(a>.4)&(rgb[...,0]>rgb[...,2]*1.5)&(rgb[...,0]>40)&(np.mgrid[0:N,0:N][0]>760); capa=nd.binary_opening(nd.binary_closing(capa,iterations=4),iterations=3); pele=(a>.4)&~capa
d=np.clip((nd.distance_transform_edt(~pele)-6)/70,0,1); near=nd.distance_transform_edt(a<.4,return_distances=False,return_indices=True); d=d[near[0],near[1]]
pc=next(p for p in pecas if p['nome']=='corpo'); nx,ny=max(1,round(pc['w']/pc['passo'])),max(1,round(pc['h']/pc['passo'])); gx=pc['x']+np.arange(nx+1)*pc['w']/nx; gy=pc['y']+np.arange(ny+1)*pc['h']/ny
pesos=[round(float(d[min(int(Y*2),N-1),min(int(X*2),N-1)]),2) for Y in gy for X in gx]
dados=dict(largura=L,altura=H,pecas={p['nome']:[p['x'],p['y'],p['w'],p['h'],p['u'],p['v'],p['passo']]+([p['esc']] if 'esc' in p else []) for p in pecas},capa=pesos)
(OUT/'king.json').write_text(json.dumps(dados,separators=(',',':')))
print('atlas',L,H,(OUT/'king-atlas.webp').stat().st_size//1024,'KB; json',(OUT/'king.json').stat().st_size//1024,'KB; memória',L*H*4/1e6,'MB')
f=Image.new('RGB',(L,H),(120,150,190)); im=Image.open(OUT/'king-atlas.webp'); f.paste(im,(0,0),im); f.save(S/'v-atlas.png')
