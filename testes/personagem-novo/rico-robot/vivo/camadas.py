# camadas do boneco: corpo, mãos, anel, textura do cristal e reflexo
import cv2,numpy as np,sys,hashlib
S='/tmp/claude-0/s/542196066524/scratchpad/';D=S+'vivo/';U='/root/.claude/uploads/a6ea5849-0399-5263-8504-e2adb7472e6a/'
h=lambda f:hashlib.sha256(cv2.imread(f,-1).tobytes()).hexdigest()[:12]
print('mesmas imagens de antes:',h(U+'06e56cce-image.png')==h(U+'7ffdf2e3-image.png'),h(U+'a57113a7-image.png')==h(U+'a1a64df3-image.png'))
O=cv2.imread(S+'rr/vazio.png',-1);C=cv2.imread(U+'06e56cce-image.png',-1)
y,x=np.mgrid[0:1264,0:1448].astype(np.float32);X,Y=723.5,247.5;d=np.hypot(x-X,y-Y)+1e-6
b=O.copy();b[...,3]=np.where((y>440)&(d>221.5),b[...,3],0);cv2.imwrite(D+'corpo.png',b)
p=b.copy();k=np.clip((y-690)/14,0,1)*((x<409)|(x>1039));p[...,3]=(p[...,3]*k).astype(np.uint8);cv2.imwrite(D+'maos.png',p)
# anel de pelúcia médio (188 a 220): pelo da cabeça inteira (vista de costas), volume de tubo e sombra do encaixe
f=C[...,:3].astype(np.float32);t=np.clip((d-188)/32,0,1);luz=((X-x)*.55+(Y-y)*.85)/d  # luz de cima à esquerda
tubo=np.sqrt(np.clip(1-(2*t-1)**2,0,1));lado=(1-2*t)*-luz  # dentro do anel a luz pega do lado oposto
m=.80+.24*tubo+.13*lado;m*=1-.40*np.exp(-((d-188)/5.5)**2);a=f*m[...,None];r=np.dstack([a,C[...,3]*np.clip(d-187.2,0,1)*np.clip(221.5-d,0,1)]).clip(0,255).astype(np.uint8);cv2.imwrite(D+'anel.png',r[20:476,496:952])
# textura de dentro do cristal (só claridade) e o reflexo parado
g=cv2.imread(S+'bola/cristal-2.png');sys.path.insert(0,S+'bola')
from prova import vidro
q,cx,cy,R=vidro('cristal-2.png',0);f=q.astype(np.float32)/255;n=512;v,u=np.mgrid[0:n,0:n].astype(np.float32);uu=(u-n/2+.5)/(n/2);vv=(v-n/2+.5)/(n/2);s=cv2.remap(f,(cx+uu*R).astype(np.float32),(cy+vv*R).astype(np.float32),cv2.INTER_LINEAR)
mn=s.min(2);br=np.clip((mn-.80)/.12,0,1)*np.clip(1-(s.max(2)-mn)/.14,0,1)*((uu+vv)<-.35)*(vv<-.05);br=cv2.GaussianBlur(br.astype(np.float32),(0,0),1.1)
lum=s[...,1]*.55+s[...,2]*.45;mk=np.uint8(cv2.dilate((br>.08).astype(np.uint8),np.ones((9,9)))*255);l8=cv2.inpaint(np.uint8(lum*255),mk,7,cv2.INPAINT_TELEA).astype(np.float32)/255
o=cv2.remap(O[...,:3].astype(np.float32)/255,(724+uu*150).astype(np.float32),(248+vv*150).astype(np.float32),cv2.INTER_LINEAR);of=o[...,1]*.5+o[...,2]*.5;mk=np.uint8(((uu+vv)<-.5)&(of>.62))*255;of=cv2.inpaint(np.uint8(of.clip(0,1)*255),mk,9,cv2.INPAINT_TELEA).astype(np.float32)/255
fio=np.clip((l8-cv2.GaussianBlur(l8,(0,0),14))*3.2,0,1);nev=cv2.GaussianBlur(of,(0,0),2.2);nev=(nev-nev.min())/(np.percentile(nev,99)-nev.min())
cv2.imwrite(D+'textura.png',np.dstack([np.zeros_like(fio),fio,nev.clip(0,1)])*255);cv2.imwrite(D+'reflexo.png',np.dstack([np.full((n,n,3),255.),br*235]).astype(np.uint8))
w=np.full((456,456,3),(150,90,60),np.float32);al=r[20:476,496:952,3:]/255.;w=w*(1-al)+r[20:476,496:952,:3]*al;cv2.imwrite(D+'v.png',np.hstack([cv2.resize(w,(512,512)),cv2.imread(D+'textura.png').astype(np.float32),np.repeat((br*255)[...,None],3,2)]))

# limpeza da textura e do reflexo
import cv2,numpy as np
D='/tmp/claude-0/s/542196066524/scratchpad/vivo/';t=cv2.imread(D+'textura.png');r=cv2.imread(D+'reflexo.png',-1);n=512;v,u=np.mgrid[0:n,0:n];uu=(u-255.5)/256;vv=(v-255.5)/256;R=np.hypot(uu,vv)
m=cv2.dilate((r[...,3]>20).astype(np.uint8),np.ones((27,27)));m=((m>0)|((uu+vv)<-.72)).astype(np.float32);m=cv2.GaussianBlur(m,(0,0),5);t[...,1]=(t[...,1]*(1-m)*np.clip((.93-R)/.05,0,1)).astype(np.uint8);cv2.imwrite(D+'textura.png',t)
al=r[...,3].astype(np.float32);keep=np.zeros((n,n),np.uint8);_,l,st,_=cv2.connectedComponentsWithStats((al>60).astype(np.uint8));[keep.__setitem__(l==i,1) for i in range(1,len(st)) if st[i,4]>900 and R[l==i].max()<.97]
keep=cv2.GaussianBlur(cv2.dilate(keep,np.ones((3,3))).astype(np.float32),(0,0),.8);r[...,3]=(al*keep.clip(0,1)).astype(np.uint8);cv2.imwrite(D+'reflexo.png',r)
