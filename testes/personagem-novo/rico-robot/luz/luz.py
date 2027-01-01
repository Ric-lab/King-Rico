import cv2,sys,numpy as np
S='/tmp/claude-0/s/542196066524/scratchpad/';sys.path.insert(0,S+'bola')
from borda import cabeca,patas
from prova import vidro
q,cx,cy,r=vidro('cristal-2.png');f=q.astype(np.float32)/255;br=np.clip((f.min(2)-.78)/.15,0,1)[...,None]
# azul dos botões de menos e mais, fundo o bastante para a luz do rosto aparecer
az=np.dstack([f[...,0]**1.25*.93,f[...,1]**2.7*.60,f[...,2]**3.2*.42]);az=az*(1-br)+f*br
l=cv2.cvtColor(az.astype(np.float32),cv2.COLOR_BGR2GRAY)[...,None];l=np.clip((l-.08)/.5,0,1);esc,med,cla=[np.array(c)/255. for c in ((6,52,140),(14,140,240),(150,236,255))];ou=np.where(l<.5,esc+(med-esc)*l*2,med+(cla-med)*(l*2-1));ou=ou*(1-br)+f*br
V={'azul':az,'ouro':ou};V={k:((v*255).clip(0,255).astype(np.uint8),cx,cy,r) for k,v in V.items()};L=[]
for n in ('h1','h2','h3','h4'):
    o=cabeca(188,n,V['ouro' if n=='h4' else 'azul']);cv2.imwrite(S+f'bola/{n}-corpo.png',o);cv2.imwrite(S+f'bola/{n}-patas.png',patas(o));k=o[...,3:]/255.;L.append(np.uint8(o[...,:3]*k+np.full_like(o[...,:3],(92,58,74))*(1-k))[10:490,484:964])
cv2.imwrite(S+'bola/v.png',np.vstack([np.hstack(L[:2]),np.hstack(L[2:])]))
