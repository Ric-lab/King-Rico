# compara a silhueta da pintura com a da frontal aprovada
import cv2,numpy as np,sys
S='/tmp/claude-0/s/542196066524/scratchpad/mat/'
ref=cv2.imread('/tmp/claude-0/s/542196066524/scratchpad/rr/vazio.png',-1)[...,3];R=cv2.resize(ref,(832,726),interpolation=cv2.INTER_AREA)[3:723]>127
L=[]
for n in sys.argv[1:]:
    a=cv2.imread(S+n+'.png');g=a.astype(int);f=~((g.min(2)>232)&(g.max(2)-g.min(2)<16));f=cv2.morphologyEx(f.astype(np.uint8),cv2.MORPH_OPEN,np.ones((3,3)))>0
    c,_=cv2.findContours(R.astype(np.uint8),cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE);b=a.copy();cv2.drawContours(b,c,-1,(0,160,0),1);print(n,'coincide',round((f&R).sum()/(f|R).sum(),4));L.append(b)
cv2.imwrite(S+'v.png',np.hstack(L))
