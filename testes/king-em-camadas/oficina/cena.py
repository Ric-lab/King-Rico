import numpy as np
from PIL import Image
from pathlib import Path
T=Path(__file__).resolve().parents[1]; D=str(T.parents[1]/'work/king-em-camadas')+'/'; L=lambda n: np.asarray(Image.open(D+f'cena-{n}.png').convert('RGB')).astype(np.float32)
c,p,b=L('c'),L('p'),L('b'); a=np.clip(1-(b-p).mean(-1)/255,0,1); a=np.where(a<.02,0,np.where(a>.98,1,a)); cor=np.clip(p/np.maximum(a[...,None],.02),0,255); print('coberto',a.mean(),'tamanho',c.shape)
Image.fromarray(np.dstack([cor,a*255]).astype(np.uint8)).save(T/'cena-frente.webp',quality=84,alpha_quality=90,method=6); Image.fromarray(c.astype(np.uint8)).save(T/'cena-fundo.webp',quality=82,method=6)
f=Image.new('RGB',(c.shape[1],c.shape[0]),(255,0,200)); q=Image.open(T/'cena-frente.webp'); f.paste(q,(0,0),q); f.resize((390,440)).save(D+'v-cena.png')
