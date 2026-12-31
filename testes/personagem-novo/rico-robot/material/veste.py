# material pintado + silhueta, vidro e rosto da frontal aprovada. veste.py nome...
import cv2,numpy as np,sys
from scipy import ndimage as nd
S='/tmp/claude-0/s/542196066524/scratchpad/';sys.path.insert(0,S+'rr');sys.path.insert(0,S+'mat')
from junta import rosto
from poe import camadas
O=cv2.imread(S+'rr/vazio.png',-1);AL=O[...,3];y,x=np.mgrid[0:1264,0:1448]
def veste(n):
    g=cv2.imread(S+f'mat/{n}.png');g=cv2.copyMakeBorder(g,3,3,0,0,cv2.BORDER_REPLICATE);g=cv2.resize(g,(1448,1264),interpolation=cv2.INTER_LANCZOS4)
    f=g.astype(int);branco=(f.min(2)>226)&(f.max(2)-f.min(2)<22);fora,_=nd.label(branco);k=set(np.unique(np.r_[fora[0],fora[-1],fora[:,0],fora[:,-1]]))-{0};vao=np.isin(fora,list(k))
    # o vão sob a cabeça e entre braço e corpo também é fundo; a beirada recebe a cor de dentro
    ruim=nd.binary_dilation(vao|(AL<20),iterations=8);i=nd.distance_transform_edt(ruim,return_distances=False,return_indices=True);h=g[i[0],i[1]].astype(np.float32);h=np.where(ruim[...,None],cv2.GaussianBlur(h,(0,0),1.2),g)
    d=np.hypot(x-724,y-248);v=np.clip((157-d)/4,0,1)[...,None];h=h*(1-v)+O[...,:3]*v
    return np.dstack([h.clip(0,255).astype(np.uint8),AL])
if __name__=='__main__':
    L=[]
    for n in sys.argv[1:]:
        a=veste(n);camadas(a,n);b=cv2.imread(S+f'mat/{n}-corpo.png',-1);k=b[...,3:]/255.;fd=np.full_like(b[...,:3],(92,58,74));L.append(np.uint8(b[...,:3]*k+fd*(1-k))[:,170:1278])
    o=np.hstack(L);cv2.imwrite(S+'mat/v.png',cv2.resize(o,None,fx=.68,fy=.68,interpolation=cv2.INTER_AREA))
