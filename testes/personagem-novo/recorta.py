# personagem com as patas na mesa, fundo branco. python recorta.py entrada saida mesa(y onde começa a mesa)  -> saida-corpo.png (até a mesa) e saida-patas.png (dedos que passam na frente), no quadro inteiro
import sys, cv2, numpy as np
from scipy import ndimage as nd
a=cv2.imread(sys.argv[1]); h,w=a.shape[:2]; mesa=int(sys.argv[3]); f=a.astype('f4')
sat=f.max(2)-f.min(2); claro=(f.min(2)>222)&(sat<34); m,n=nd.label(claro[:mesa]); toca=set(np.unique(np.r_[m[0],m[:,0],m[:,-1]]))-{0}; fora=np.zeros((h,w),bool); fora[:mesa]=np.isin(m,list(toca))
gc=np.full((h,w),cv2.GC_PR_FGD,np.uint8); dist=nd.distance_transform_edt(~fora); gc[dist>9]=1; gc[(dist<=4)]=2; gc[nd.binary_erosion(fora,iterations=2)]=0; gc[mesa:]=0
cv2.grabCut(a,gc,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK); q=((gc==1)|(gc==3)); m,n=nd.label(q); q=m==(np.argmax(nd.sum(q,m,range(1,n+1)))+1); q=nd.binary_fill_holes(q)
q=nd.binary_erosion(q,iterations=1); al=np.clip(cv2.GaussianBlur(q.astype('f4'),(0,0),1.1),0,1); al[mesa:]=0
c=np.where(al[...,None]>.05,(f-(1-al[...,None])*255)/np.maximum(al[...,None],.05),f).clip(0,255)
dentro=nd.binary_erosion(q,iterations=4); idx=nd.distance_transform_edt(~dentro,return_indices=True)[1]; perto=f[idx[0],idx[1]]; t=np.clip(nd.distance_transform_edt(q)/7,0,1)[...,None]; c=np.where(q[...,None],c*(.35+.65*t)+perto*(.65-.65*t),perto)
cv2.imwrite(sys.argv[2]+'-corpo.png',np.dstack([c,al*255]).astype(np.uint8))
esc=(f.max(2)<150)&((f[...,2]-f[...,0])<46); esc[:mesa-46]=False; m,n=nd.label(esc); tam=nd.sum(esc,m,range(1,n+1)); lim=[i+1 for i in range(n) if tam[i]>250 and (nd.find_objects(m)[i][0].stop>mesa+6)]; d=np.isin(m,lim); d=nd.binary_closing(d,iterations=4); d=nd.binary_fill_holes(d); y0=np.arange(h)[:,None]
d&=q|(y0>=mesa); ad=np.clip(cv2.GaussianBlur(d.astype('f4'),(0,0),.9),0,1); cv2.imwrite(sys.argv[2]+'-patas.png',np.dstack([f,ad*255]).astype(np.uint8)); print(q.any(0).nonzero()[0][[0,-1]],q.any(1).nonzero()[0][[0,-1]],[nd.find_objects(m)[i-1] for i in lim])
