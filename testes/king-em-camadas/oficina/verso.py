# O verso das orelhas: a única peça que falta para ele fechar as orelhas na frente do rosto. O contorno é o da orelha aprovada e a cor sai da pele do rosto.
# A orelha dobra como cortina: presa na lateral da cabeça, dá a volta e passa por cima do olho. `dobra` é a mesma conta que o motor faz (king-camadas.mjs).
import sys, pickle
from pathlib import Path
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
from corta import S,N,suave_
from pintado import tons
AQUI=Path(__file__).resolve().parent/'pintado'
DOBRADA=np.float32([(112,46),(124,53),(140,64),(158,73),(182,79),(206,84),(226,92),(244,97),(262,97),(282,90),(304,80),(330,72)])   # onde ela dobra: altura e distância do meio do rosto
PARA,VOLTA,FECHA,OLHAR,SOBCOROA=(.9578,-.2873),32.,2.52,900.,134.   # para que lado a orelha sai da dobra; em quantas unidades dá a volta; ângulo fechada (rad); distância de quem olha; altura em que o alto dela se esconde debaixo da coroa
def dobra(x,y,l,f=1.):
    """Leva um ponto da orelha aberta para onde ele fica com a orelha dobrada `f` (0 aberta, 1 fechada). Devolve também o ângulo dela ali e a distância até a dobra."""
    d=np.zeros_like(x)
    for _ in range(12): d=(l*(x-323)-np.interp(y-PARA[1]*d,DOBRADA[:,0],DOBRADA[:,1]))/PARA[0]
    s=np.linspace(0,210,211); a=FECHA*f*suave_(s/VOLTA); X=np.r_[0,np.cumsum((np.cos(a[1:])+np.cos(a[:-1]))/2)]; Z=np.r_[0,np.cumsum((np.sin(a[1:])+np.sin(a[:-1]))/2)]
    q=np.clip(d,0,210); k=1+np.interp(q,s,Z)/OLHAR; m=np.where(d>0,np.interp(q,s,X)-q,0); Y=205+(y+PARA[1]*m-205)*k; return 323+l*(l*(x-323)+PARA[0]*m)*k,Y+np.where(d>0,.9*f*np.maximum(0,SOBCOROA-Y),0),np.interp(q,s,a),d

def verso(C,l):
    """Pintura por conta: folha lisa e gorda, com a beirada arredondada, iluminada de cima na posição fechada."""
    cor,al=C['orelhaE' if l<0 else 'orelhaD']; yy,xx=np.mgrid[0:N,0:N].astype(np.float32)/2; m=al>.5; X,Y,ang,d=dobra(xx,yy,l); nx,ny=PARA
    borda=nd.distance_transform_edt(m)/2; h=15.*np.sqrt(np.clip(1-(1-np.clip(borda/34.,0,1))**2,0,1))   # a beirada enrola para trás
    rx,ry=xx-(323+l*70),yy-176; r=np.hypot(rx,ry); th=np.arctan2(ry,l*rx); h+=3.2*np.sin(th*4.4+.2)*suave_((r-40)/70)*suave_((th+.35)/.5)   # dobras macias, que saem da raiz
    h+=9.*np.exp(-((d-86)/44)**2); h=cv2.GaussianBlur(np.where(m,h,0).astype(np.float32),(0,0),4.)/np.maximum(cv2.GaussianBlur(m.astype(np.float32),(0,0),4.),.05)
    hx=cv2.Sobel(h,cv2.CV_32F,1,0,ksize=3)/8*2*l; hy=cv2.Sobel(h,cv2.CV_32F,0,1,ksize=3)/8*2; hq=hx*nx+hy*ny; ha=-hx*ny+hy*nx; c_,s_=np.cos(ang),np.sin(ang)
    vx=nx*s_-hq*nx*c_+ha*ny; vy=ny*s_-hq*ny*c_-ha*nx; vz=-c_-hq*s_; q=np.sqrt(vx*vx+vy*vy+vz*vz); vx,vy,vz=vx/q,vy/q,vz/q
    luz=np.clip(-.22*vx-.62*vy+.75*vz,0,1); brilho=np.clip(-.12*vx-.50*vy+.86*vz,0,1)**22; v=np.clip((luz-.10)/.86,0,1)**1.2; Yl=62+104*v+32*brilho
    Yl*=1-.38*suave_((158-Y)/30); Yl*=1-.34*np.clip(1-(d-VOLTA*.45)/26,0,1)   # sombra da coroa, e a volta que vira para o lado
    ros,ra=C['rosto']; z=(ra>.98)&(ros[...,2]>ros[...,0]*1.05)&(ros[...,2]>ros[...,1]*1.3); c=tons(ros,z,Yl,1,99.6)
    fio=np.exp(-((borda-2.)/1.7)**2)*.42*suave_((d-60)/40); c=c*(1-fio[...,None])+np.float32([232,176,244])*fio[...,None]   # a luz de beirada que o desenho tem em volta dele
    n=nd.distance_transform_edt(~nd.binary_erosion(m,iterations=2),return_distances=False,return_indices=True); return c[n[0],n[1]].astype(np.float32),al.astype(np.float32)

if __name__=='__main__':
    C,_=pickle.load(open(S/'camadas.pkl','rb')); saida={}
    for nome,l in (('E',-1),('D',1)): saida['cor'+nome],saida['al'+nome]=verso(C,l)
    np.savez(S/'verso.npz',**{k:v.astype(np.float32) for k,v in saida.items()})
    f=np.float32([120,150,190]); v=[saida['cor'+n]*saida['al'+n][...,None]+f*(1-saida['al'+n][...,None]) for n in 'ED']; Image.fromarray(np.concatenate([v[0][150:660,140:560],v[1][150:660,730:1150]],1).clip(0,255).astype(np.uint8)).save(S/'v-verso.png')
