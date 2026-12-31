"""Mede o que faz um cenário funcionar (POR-QUE-FUNCIONA.md), nas fotos de so-a-arte.cjs.

    python testes/slot-na-roleta/arte/medir.py paris,fuji,circus /tmp/arte-
"""
import sys

import cv2
import numpy as np

nomes=sys.argv[1].split(',')
pref=sys.argv[2]
# caixas (x0,y0,x1,y1) na arte 863x1823, medidas no olho sobre as cenas limpas
esq,dir_=(52,190,285,520),(585,190,812,520)
def lab(p): return cv2.cvtColor((p.astype('float32')/255),cv2.COLOR_BGR2LAB)
def recorte(a,b): return a[b[1]:b[3],b[0]:b[2]]
print('lugar        | detalhe esq dir chao | L esq dir col | C esq | dist.cor lado x coluna | esq x dir | quentes% frias% | massas esq dir | chao esq x dir')
for n in nomes:
    im=cv2.imread(f'{pref}{n}.png')
    L=lab(im)
    g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY).astype('float32')
    fino=np.abs(g-cv2.GaussianBlur(g,(0,0),3))
    det=lambda b: recorte(fino,b).mean()
    med=lambda b: recorte(L,b).reshape(-1,3)
    col=np.vstack([L[200:900,4:44].reshape(-1,3),L[200:900,819:859].reshape(-1,3)])
    e,d=med(esq),med(dir_); C=np.hypot(e[:,1],e[:,2]).mean()
    mc=np.linalg.norm(np.vstack([e,d]).mean(0)-col.mean(0))
    ed=np.linalg.norm(e.mean(0)-d.mean(0))
    hsv=cv2.cvtColor(im[0:620],cv2.COLOR_BGR2HSV); h,s=hsv[...,0]*2.,hsv[...,1]
    k=s>50; q=((h<70)|(h>335))&k; f=((h>150)&(h<300))&k
    # massas: quantas manchas de cor sobram apertando os olhos (tela reduzida a 1/12 e 5 cores)
    def massas(b):
        p=recorte(im,b); p=cv2.GaussianBlur(p,(0,0),7)[::6,::6]; z=lab(p).reshape(-1,3).astype('float32')
        cv2.setRNGSeed(3); _,r,c=cv2.kmeans(z,5,None,(3,40,.2),4,cv2.KMEANS_PP_CENTERS); r=r.reshape(p.shape[:2]); t=0
        for j in range(5):
            _,_,st,_=cv2.connectedComponentsWithStats((r==j).astype('uint8')); t+=(st[1:,4]>12).sum()
        return t, np.ptp(c[:,0])
    me,md=massas(esq),massas(dir_)
    ce,cd=(L[640:880,x0:x1].reshape(-1,3).mean(0) for x0,x1 in ((60,280),(590,800)))
    print(f"{n:12s} | {det(esq):5.1f} {det(dir_):5.1f} {recorte(fino,(60,640,800,880)).mean():5.1f} | {e[:,0].mean():3.0f} {d[:,0].mean():3.0f} {col[:,0].mean():3.0f} | {C:3.0f} | {mc:4.0f} | {ed:4.0f} | {q.mean()*100:3.0f} {f.mean()*100:3.0f} | {me[0]:2d} ({me[1]:.0f}) {md[0]:2d} ({md[1]:.0f}) | {np.linalg.norm(ce-cd):4.0f}")
