# corpo inteiro atrás da roda e as mãos na frente, na silhueta da frontal aprovada
import cv2,numpy as np,sys
S='/tmp/claude-0/s/542196066524/scratchpad/';sys.path.insert(0,S+'rr')
from junta import rosto
def camadas(arte,nome,n='parado',f=1.12):
    b=rosto(arte,n,724,248,150*f if n!='hoje' else 150);cv2.imwrite(S+f'mat/{nome}-corpo.png',b)
    p=b.copy();y,x=np.mgrid[0:1264,0:1448];k=np.clip((y-690)/14,0,1)*((x<409)|(x>1039));p[...,3]=(p[...,3]*k).astype(np.uint8);cv2.imwrite(S+f'mat/{nome}-patas.png',p)
if __name__=='__main__':camadas(cv2.imread(S+'rr/vazio.png',-1),'pelucia')
