
# Junta as camadas num atlas só (escala 640) e grava onde cada peça vive no desenho.
import pickle, json, sys
import numpy as np, cv2
from pathlib import Path
from PIL import Image
from scipy import ndimage as nd
from limpo import espelha
S=Path(__file__).resolve().parents[3]/'work/king-em-camadas'; OUT=Path(__file__).resolve().parents[1]
C,aux=pickle.load(open(S/'camadas.pkl','rb')); N=1280
# King limpo (limpo.py): corpo sem o braço do cetro e sem trevo, rosto sem marfins. Braço, capa e forro são um desenho só, o do lado direito de quem olha; o motor faz os do outro lado no espelho
LP=np.load(S/'limpo.npz'); C['corpo']=(LP['corpo'],LP['corpoA']); C['rosto']=(LP['rosto'],LP['rostoA'])
for n in ('caido','aberto','erguido','sCaido'): C[n+'D']=C.pop(n)
MALHA=dict(orelhaE=13,orelhaD=13,forroD=15,capaD=11,corpo=19,sCaidoD=0,caidoD=12,abertoD=12,erguidoD=12,sGola=15,gola=15,sRosto=14,branco=11,irisE=0,irisD=0,palpebra=7,palpebraBaixo=0,rosto=11,sorriso=9,triste=9,aberta=9,susto=0,sobrancelhaE=0,sobrancelhaD=0,sTromba=9,tromba=8,coroa=0)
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
    for n in quais: al=np.maximum(al,espelha(C[n[:-1]][1]) if n[-1]=='*' else C[n][1])   # com *, a peça no espelho
    return cv2.resize(cv2.GaussianBlur(al,(0,0),18),(160,160),interpolation=cv2.INTER_AREA)*.38
tronco=('forroD*','forroD','capaD*','capaD','corpo','gola','rosto','tromba','coroa'); sem=silhueta(tronco); com=silhueta(tronco+('caidoD',))
# cada braço tem a sombra dele, que some quando ele levanta
for nome,q in (('sombraE',silhueta(('orelhaE',))),('sombraD',silhueta(('orelhaD',))),('sombra',sem),('sombraBracoD',(1-(1-com)/(1-sem)).clip(0,1))):
    ys,xs=np.where(q>.004); x0,x1,y0,y1=max(xs.min()-1,0),min(xs.max()+2,160),max(ys.min()-1,0),min(ys.max()+2,160)
    pecas.append(dict(nome=nome,x=int(x0*4),y=int(y0*4),w=int((x1-x0)*4),h=int((y1-y0)*4),passo=0 if nome=='sombraBracoD' else 40 if nome=='sombra' else 26,esc=4,im=np.dstack([np.broadcast_to(np.float32([18,28,44]),(y1-y0,x1-x0,3)),q[y0:y1,x0:x1]*255])))
# peças pintadas (pintado.py): o forro da capa aberta, num retângulo que o motor estica do corpo até a barra dourada, e o braço da mão na boca, já no lugar e no tamanho do desenho
PT=np.load(S/'pintado.npz'); f=PT['forro']; pecas.append(dict(nome='asaD',x=0,y=0,w=f.shape[1],h=f.shape[0],passo=9,im=np.dstack([tom(f),np.full(f.shape[:2],255.,np.float32)])))
E,PX,PY=PT['escala'],*PT['canto']; lb,ab=[int(np.ceil(v*E)) for v in PT['a'].shape[::-1]]
def leva(v): return cv2.warpAffine(v.astype(np.float32),np.float32([[E,0,PX-np.floor(PX)],[0,E,PY-np.floor(PY)]]),(lb+2,ab+2),flags=cv2.INTER_AREA if E>1 else cv2.INTER_LINEAR)
suaviza=lambda v:cv2.GaussianBlur(v.astype(np.float32),(0,0),.5)   # reduz sem serrilhar
for nome,al in (('bracoU',PT['a']),('maoU',PT['af'])):
    a=leva(suaviza(al)); c=tom(leva(suaviza(PT['cor']))); ys,xs=np.where(a>.012); x0,x1,y0,y1=max(xs.min()-2,0),min(xs.max()+3,a.shape[1]),max(ys.min()-2,0),min(ys.max()+3,a.shape[0])
    pecas.append(dict(nome=nome,x=int(np.floor(PX))+int(x0),y=int(np.floor(PY))+int(y0),w=int(x1-x0),h=int(y1-y0),passo=9,im=np.dstack([c[y0:y1,x0:x1],a[y0:y1,x0:x1]*255])))
    if nome=='bracoU':   # a sombra dele na barriga, na gola e no queixo
        q=np.pad(a,28); q=cv2.GaussianBlur(q,(0,0),6.5); q=cv2.resize(q[:q.shape[0]//4*4,:q.shape[1]//4*4],None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)*.66
        pecas.append(dict(nome='sBraco',x=int(np.floor(PX))-28,y=int(np.floor(PY))-28,w=q.shape[1]*4,h=q.shape[0]*4,passo=20,esc=4,im=np.dstack([np.broadcast_to(np.float32([26,4,30]),q.shape+(3,)),q*255])))
# verso das orelhas (verso.py) e a sombra que ele faz no rosto
VS=np.load(S/'verso.npz')
for l in 'ED':
    c,a=meia(VS['cor'+l],VS['al'+l]); ys,xs=np.where(a>.012); x0,x1,y0,y1=max(xs.min()-2,0),min(xs.max()+3,640),max(ys.min()-2,0),min(ys.max()+3,640); pecas.append(dict(nome='verso'+l,x=int(x0),y=int(y0),w=int(x1-x0),h=int(y1-y0),passo=11,im=np.dstack([c[y0:y1,x0:x1],a[y0:y1,x0:x1]*255])))
    q=cv2.resize(cv2.GaussianBlur(VS['al'+l],(0,0),13),(160,160),interpolation=cv2.INTER_AREA)*.62; ys,xs=np.where(q>.004); x0,x1,y0,y1=max(xs.min()-1,0),min(xs.max()+2,160),max(ys.min()-1,0),min(ys.max()+2,160)
    pecas.append(dict(nome='sVerso'+l,x=int(x0*4),y=int(y0*4),w=int((x1-x0)*4),h=int((y1-y0)*4),passo=20,esc=4,im=np.dstack([np.broadcast_to(np.float32([26,4,30]),(y1-y0,x1-x0,3)),q[y0:y1,x0:x1]*255])))
# empacota: cada peça, da mais alta para a mais baixa, no primeiro vão livre de cima para baixo
L,G=1024,4; cheio=np.zeros((3000//G,L//G),bool); ordem=sorted(pecas,key=lambda p:-p['im'].shape[0]); fim=0
for p in ordem:
    h,w=p['im'].shape[:2]; gh,gw=-(-(h+4)//G),-(-(w+4)//G); s=np.pad(cheio.cumsum(0).cumsum(1),((1,0),(1,0))); livre=(s[gh:,gw:]-s[:-gh,gw:]-s[gh:,:-gw]+s[:-gh,:-gw])==0; gy,gx=np.argwhere(livre)[0]
    cheio[gy:gy+gh,gx:gx+gw]=True; p['u'],p['v']=int(gx*G+2),int(gy*G+2); fim=max(fim,(gy+gh)*G)
H=int(np.ceil(fim/16)*16); at=np.zeros((H,L,4),np.float32)
for p in ordem:
    h,w=p['im'].shape[:2]; b=np.pad(p['im'],((2,2),(2,2),(0,0)),mode='edge'); at[p['v']-2:p['v']+h+2,p['u']-2:p['u']+w+2]=b
Image.fromarray(at.clip(0,255).astype(np.uint8)).save(OUT/'king-atlas.webp',quality=92,alpha_quality=95,method=6)
dados=dict(largura=L,altura=H,pecas={p['nome']:[p['x'],p['y'],p['w'],p['h'],p['u'],p['v'],p['passo']]+([p['esc']] if 'esc' in p else []) for p in pecas})
x,y,w,h,u,v,passo=dados['pecas']['gola']; k=402-x; dados['pecas']['golaP']=[x+k,y,w-k,h,u+k,v,8]   # a ponta da gola outra vez, por cima do ombro: os mesmos pixels da gola
(OUT/'king.json').write_text(json.dumps(dados,separators=(',',':')))
print('atlas',L,H,(OUT/'king-atlas.webp').stat().st_size//1024,'KB; json',(OUT/'king.json').stat().st_size//1024,'KB; memória',L*H*4/1e6,'MB')
f=Image.new('RGB',(L,H),(120,150,190)); im=Image.open(OUT/'king-atlas.webp'); f.paste(im,(0,0),im); f.save(S/'v-atlas.png')
