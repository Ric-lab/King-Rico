# mesma cabeça (raio 220) com o anel rosa da pintura afinado: raio do vidro escolhido, relevo e brilho do anel guardados
import cv2,numpy as np,sys
S='/tmp/claude-0/s/542196066524/scratchpad/';sys.path.insert(0,S+'bola')
y,x=np.mgrid[0:1264,0:1448].astype(np.float32);X,Y=723.5,247.5;d=np.hypot(x-X,y-Y)+1e-6
base=cv2.imread(S+'mat/gemalilas-corpo.png',-1);V=cv2.imread(S+'rr/vazio.png')
def cabeca(rg,n='parado',vidro=None,esc=1.0):
    # anel: [156,220] da pintura vai para [rg,220]
    s=np.where(d>=rg,156+(d-rg)*(64/(220-rg)),156);s=np.where(d>220,d,s);m=(X+(x-X)*s/d,Y+(y-Y)*s/d);an=cv2.remap(base[...,:3],m[0].astype(np.float32),m[1].astype(np.float32),cv2.INTER_LANCZOS4).astype(np.float32)
    if vidro is None:k=153/rg;v=cv2.remap(V,(X+.5+(x-X)*k).astype(np.float32),(Y+.5+(y-Y)*k).astype(np.float32),cv2.INTER_CUBIC)
    else:
        g,cx,cy,r=vidro;k=(r-1)/rg;v=cv2.remap(g,(cx+(x-X)*k).astype(np.float32),(cy+(y-Y)*k).astype(np.float32),cv2.INTER_LANCZOS4 if k<1.3 else cv2.INTER_AREA)
    v=v.astype(np.float32)
    if n=='premio':
        u=v.clip(0,255).astype(np.uint8);h=cv2.cvtColor(u,cv2.COLOR_BGR2HSV).astype(np.float32);l=h[...,2]/255;t=h[...,1]/255;v=np.dstack([255*np.clip(l*(1-t*.93),0,1),255*np.clip(l*(1-t*.32),0,1),255*np.clip(l*1.06,0,1)])
    # sombra curta do anel sobre o vidro, para ele parecer encaixado
    v*=(1-.42*np.clip((d-(rg-13))/13,0,1)**1.6)[...,None]
    f=cv2.imread(S+f'rr/rosto-{n}.png',-1).astype(np.float32);f[...,:3]*=f[...,3:]/255;k=esc*rg/600*1.06;f=cv2.warpAffine(f,np.float32([[k,0,X-600*k],[0,k,Y+rg*.03-600*k]]),(1448,1264),flags=cv2.INTER_AREA)
    v=v*(1-f[...,3:]/255)+f[...,:3];g=np.clip(rg+.8-d,0,1)[...,None];o=an*(1-g)+v*g;c=(d<222)[...,None]
    r=np.where(c,o,base[...,:3]);return np.dstack([r,base[...,3]]).clip(0,255).astype(np.uint8)
def patas(o):
    p=o.copy();k=np.clip((y-690)/14,0,1)*((x<409)|(x>1039));p[...,3]=(p[...,3]*k).astype(np.uint8);return p
if __name__=='__main__':
    for nome,rg in (('fina',203),('media',188),('larga',156)):
        o=cabeca(rg);cv2.imwrite(S+f'bola/{nome}-corpo.png',o);cv2.imwrite(S+f'bola/{nome}-patas.png',patas(o))
