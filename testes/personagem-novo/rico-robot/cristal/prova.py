import cv2,numpy as np,sys,os
S='/tmp/claude-0/s/542196066524/scratchpad/';sys.path.insert(0,S+'bola')
from borda import cabeca,patas
def clarao(a):
    # tira o clarão perto da boca: cor de volta dele, com transição larga
    y,x=np.mgrid[0:a.shape[0],0:a.shape[1]];m=np.uint8(np.hypot((x-500)/78,(y-595)/66)<1)*255;q=cv2.GaussianBlur(cv2.inpaint(a,m,5,cv2.INPAINT_TELEA),(0,0),9).astype(np.float32);k=cv2.GaussianBlur(m,(0,0),11).astype(np.float32)[...,None]/255
    return (a*(1-k)+q*k).clip(0,255).astype(np.uint8)
def vidro(arq,g=1.75):
    a=cv2.imread(S+'bola/'+arq);a=clarao(a) if arq=='cristal-2.png' else a;f=a.astype(int);m=((f.min(2)<238)|(f.max(2)-f.min(2)>14)).astype(np.uint8);m=cv2.morphologyEx(m,cv2.MORPH_OPEN,np.ones((5,5)));c,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE);(cx,cy),r=cv2.minEnclosingCircle(max(c,key=cv2.contourArea))
    q=a.astype(np.float32)/255
    if g:
        sat=(q.max(2)-q.min(2));br=np.clip((q.min(2)-.80)/.17,0,1)*np.clip(1-sat/.13,0,1);e=np.dstack([q[...,0]**(g*.42),q[...,1]**(g*1.05),q[...,2]**(g*1.6)]);q=e*(1-br[...,None])+q*br[...,None]
    return (q*255).clip(0,255).astype(np.uint8),cx,cy,r-3
if __name__=='__main__':
    L=[]
    for arq,g in (('cristal-2.png',1.75),('cristal-2.png',2.6),('jogo-2.png',0)):
        if not os.path.exists(S+'bola/'+arq):continue
        v=vidro(arq,g)
        o=cabeca(188,'parado',v);k=o[...,3:]/255.;L.append(np.uint8(o[...,:3]*k+np.full_like(o[...,:3],(92,58,74))*(1-k))[10:490,480:970])
    cv2.imwrite(S+'bola/v.png',np.hstack(L))
