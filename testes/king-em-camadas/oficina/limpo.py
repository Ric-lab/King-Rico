# King mais limpo (dono, 31/12: "acho o king rico mt poluído. Cetro, coroa, capa, marfins, orelhas, tromba, roxo, e trevo na barriga"). O desenho é o mesmo; daqui saem as peças sem o que foi tirado:
#   corpo  sem o braço do cetro (o lado de lá é o de cá, espelhado) e sem o trevo;  rosto  sem os marfins.
# O que ficava por baixo é pintado por conta, continuando a pele em volta. Grava work/king-em-camadas/limpo.npz.
import pickle
import numpy as np, cv2
from pathlib import Path
from scipy import ndimage as nd, sparse as sp
from scipy.sparse.linalg import splu
S=Path(__file__).resolve().parents[3]/'work/king-em-camadas'; N=1280; MEIO=323.5
yy,xx=np.mgrid[0:N,0:N].astype(np.float32); ux,uy=xx/2,yy/2
suave_=lambda v:(lambda t:t*t*(3-2*t))(np.clip(v,0,1))
def espelha(c): return cv2.remap(np.asarray(c,np.float32),(2*MEIO*2-xx).astype(np.float32),yy,cv2.INTER_LINEAR)
def tapa(c,buraco,curva=.5):
    """Tapa `buraco` continuando a pele em volta. `curva` 0 estica a cor da beirada como película; 1 continua também a inclinação dela, como uma bola."""
    ys,xs=np.where(buraco); y0,y1,x0,x1=ys.min()-6,ys.max()+7,xs.min()-6,xs.max()+7; b=buraco[y0:y1,x0:x1]; im=cv2.GaussianBlur(c[y0:y1,x0:x1],(0,0),1.6); h,w=b.shape; n=h*w
    e=np.ones(n); A=sp.diags([-4*e,e[:-1],e[:-1],e[:-w],e[:-w]],[0,1,-1,w,-w],format='csr'); d=b.ravel(); M=(1-curva)*-A+curva*(A@A)*.9; i=np.where(d)[0]; f=np.where(~d)[0]; X=im.reshape(n,3).astype(np.float64); X[i]=splu(M[i][:,i].tocsc()).solve(-(M[i][:,f]@X[f])); novo=X.reshape(h,w,3).astype(np.float32)
    grao=c-cv2.GaussianBlur(c,(0,0),2.2); fonte=grao[y0:y1,x0:x1]*(~nd.binary_dilation(b,iterations=6))[...,None]; g=np.random.default_rng(5).normal(0,1,(h,w,1)).astype(np.float32); g=cv2.GaussianBlur(g,(0,0),1.1)[...,None]; g*=np.clip(fonte.std(),.6,1.6)/max(g.std(),1e-3)
    k=np.clip(cv2.GaussianBlur(nd.binary_dilation(b,iterations=2).astype(np.float32),(0,0),1.4),0,1); k=np.maximum(k,b)[...,None]; s=c.copy(); s[y0:y1,x0:x1]=c[y0:y1,x0:x1]*(1-k)+(novo+g)*k; return s.astype(np.float32)
if __name__=="__main__":
    C,_=pickle.load(open(S/'camadas.pkl','rb')); c,a=[np.asarray(v,np.float32) for v in C['corpo']]; lum=lambda v:v@np.float32([.3,.59,.11])
    # trevo: as folhas são mais escuras que a barriga; o que se vê entre elas já é a barriga
    zona=((ux-MEIO)/60)**2+((uy-420)/58)**2<1; y=lum(cv2.GaussianBlur(c,(0,0),1.2)); perto=cv2.GaussianBlur(np.where(zona,0,y)*(a>.98),(0,0),40)/np.maximum(cv2.GaussianBlur(((~zona)&(a>.98)).astype(np.float32),(0,0),40),1e-3)
    folha=nd.binary_opening(zona&(y<perto-9),iterations=2); folha=nd.binary_dilation(nd.binary_closing(np.pad(folha,40),iterations=26)[40:-40,40:-40],iterations=11); corpo=tapa(c,folha,.12)
    # do meio para o lado do cetro vale o lado de cá, espelhado; a emenda fica no meio da barriga, larga e macia
    ce,ae=espelha(corpo),espelha(a); k=suave_((MEIO-ux)/44+.5)[...,None]; corpo=corpo*(1-k)+ce*k; alfa=a*(1-k[...,0])+ae*k[...,0]
    # marfins: creme sobre roxo; a beirada sai com o contorno, a dobra e a sombra deles, para a bochecha não ficar com marca
    r,ra=[np.asarray(v,np.float32) for v in C['rosto']]; q=cv2.GaussianBlur(r,(0,0),1.0); creme=(q[...,1]>q[...,2]*.74)&(q[...,0]>70)&(ra>.9)&(uy>212)&(uy<272)&(np.abs(ux-MEIO)>42)&(np.abs(ux-MEIO)<92); creme=nd.binary_dilation(nd.binary_opening(creme,iterations=2),iterations=17); rosto=r
    for l in (-1,1): m=creme&(l*(ux-MEIO)>0)&(ra>.97); ys,xs=np.where(m); print('marfim',l,xs.min()/2,xs.max()/2,ys.min()/2,ys.max()/2); rosto=tapa(rosto,m,.10)
    r_,q=nd.label(alfa>.02); alfa*=nd.binary_dilation(r_==1+np.argmax(nd.sum(alfa>.02,r_,range(1,q+1))),iterations=3)   # só o corpo: pontinho solto não
    np.savez(S/'limpo.npz',corpo=corpo,corpoA=alfa.astype(np.float32),rosto=rosto,rostoA=ra)
