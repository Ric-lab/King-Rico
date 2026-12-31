import cv2,sys,numpy as np
S='/tmp/claude-0/s/542196066524/scratchpad/';sys.path.insert(0,S+'bola')
from borda import cabeca,patas
from prova import vidro
v=vidro('cristal-2.png');q,cx,cy,r=v;f=q.astype(np.float32)/255;l=f.max(2,keepdims=True);e=np.dstack([f[...,0]**1.5*.80,f[...,1]**3.0*.62,f[...,2]**3.2*.5]);br=np.clip((f.min(2)-.78)/.15,0,1)[...,None];esc=((e*(1-br)+f*br)*255).clip(0,255).astype(np.uint8);L=[]
for n in ('r1','r2','r3','r4'):
    o=cabeca(188,n,(esc,cx,cy,r) if n=='r4' else v);cv2.imwrite(S+f'bola/{n}-corpo.png',o);cv2.imwrite(S+f'bola/{n}-patas.png',patas(o));k=o[...,3:]/255.;L.append(np.uint8(o[...,:3]*k+np.full_like(o[...,:3],(92,58,74))*(1-k))[10:490,484:964])
cv2.imwrite(S+'bola/v.png',np.vstack([np.hstack(L[:2]),np.hstack(L[2:])]))
