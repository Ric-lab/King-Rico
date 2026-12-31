import cv2,numpy as np,sys
D='/tmp/claude-0/s/542196066524/scratchpad/rr/'
def rosto(im,n,cx,cy,r,gira=0):
    """Põe o rosto no vidro (centro e raio em pontos da imagem); o vidro muda de cor no prêmio."""
    y,x=np.mgrid[0:im.shape[0],0:im.shape[1]];d=np.hypot(x-cx,y-cy);k=np.clip((r*1.035-d)/5,0,1)[...,None];b=im[...,:3].astype(np.float32)
    if n=='premio':
        h=cv2.cvtColor(im[...,:3],cv2.COLOR_BGR2HSV).astype(np.float32);v=h[...,2]/255;s=h[...,1]/255;o=np.dstack([255*np.clip(v*(1-s*.93),0,1),255*np.clip(v*(1-s*.32),0,1),255*np.clip(v*1.06,0,1)]);b=b*(1-k)+o*k
    f=cv2.imread(D+f'rosto-{n}.png',-1);f=cv2.resize(f,None,fx=r*2/1200,fy=r*2/1200,interpolation=cv2.INTER_AREA);t=f.shape[0]
    if gira:M=cv2.getRotationMatrix2D((t/2,t/2),gira,1);f=cv2.warpAffine(f,M,(t,t))
    y0,x0=int(cy-t/2),int(cx-t/2);q=b[y0:y0+t,x0:x0+t];a=f[...,3:].astype(np.float32)/255;b[y0:y0+t,x0:x0+t]=q*(1-a)+f[...,:3]*a
    return np.dstack([np.clip(b,0,255).astype(np.uint8)]+([im[...,3]] if im.shape[2]==4 else []))
if __name__=='__main__':
    v=cv2.imread(D+'vazio.png',-1);L=[]
    for n in ('parado','suspense','premio'):
        o=rosto(v,n,724,248,150);cv2.imwrite(D+f'oficial-{n}.png',o);a=o[...,3:]/255.;L.append(np.uint8(o[...,:3]*a+255*(1-a))[15:485,490:960])
    cv2.imwrite(D+'v.png',np.hstack(L))
