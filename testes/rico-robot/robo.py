# Rico Robot (TESTE, fora do jogo): da pintura do gerador às quatro expressões recortadas. python robo.py <pasta de saída>
import cv2, numpy as np, pathlib, sys
AQUI=pathlib.Path(__file__).resolve().parent; SAI=pathlib.Path(sys.argv[1]); SAI.mkdir(parents=True,exist_ok=True); SS=4
def recorta(pintura):
    """tira o boneco do fundo cinza liso; beirada com transparência medida e sem cinza sobrando"""
    im=pintura.astype(np.float32); h,w=im.shape[:2]
    # o fundo muda devagar de claridade: estima um plano pelas bordas
    yy,xx=np.mgrid[0:h,0:w]; m=np.zeros((h,w),bool); m[:14]=1; m[:,:10]=1; m[:,-10:]=1; m[-8:]=0
    A=np.c_[np.ones(m.sum()),xx[m]/w,yy[m]/h,(xx[m]/w)**2,(yy[m]/h)**2]; B=np.stack([np.linalg.lstsq(A,im[...,c][m],rcond=None)[0] for c in range(3)],1)
    fundo=(np.stack([np.ones((h,w)),xx/w,yy/h,(xx/w)**2,(yy/h)**2],-1)@B).astype(np.float32)
    d=np.abs(im-fundo).max(-1); hsv=cv2.cvtColor((im/255).astype(np.float32),cv2.COLOR_BGR2HSV); sat=hsv[...,1]
    cand=((d<26)|((sat<.10)&(yy>h*.80))).astype(np.uint8)          # cinza do fundo e a sombra do chão
    n,lab=cv2.connectedComponents(cand,connectivity=4); borda=set(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]].tolist())-{0}
    fora=np.isin(lab,list(borda)); 
    # vão entre as pernas e outros buracos de cinza grandes
    for i in range(1,n):
        if i in borda: continue
        a=(lab==i); 
        if a.sum()>400 and (d[a]<14).mean()>.85 and sat[a].mean()<.08: fora|=a
    dentro=(~fora).astype(np.uint8); dentro=cv2.morphologyEx(dentro,cv2.MORPH_OPEN,np.ones((3,3),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(dentro); dentro=(lab==1+np.argmax(st[1:,4])).astype(np.uint8)
    # beirada: cor de dentro mais perto, e quanto dela há em cada ponto
    cheio=cv2.erode(dentro,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(7,7))); faixa=(cv2.dilate(dentro,np.ones((5,5),np.uint8))>0)&(cheio==0)
    _,rot=cv2.distanceTransformWithLabels((1-cheio).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); ys,xs=np.nonzero(cheio); mapa=np.zeros(rot.max()+1,int); mapa[rot[ys,xs]]=np.arange(len(ys)); perto=mapa[rot]; F=im[ys[perto],xs[perto]]
    num=((im-fundo)*(F-fundo)).sum(-1); den=((F-fundo)**2).sum(-1)+1e-3; al=np.clip(num/den,0,1); alpha=np.where(cheio>0,1,np.where(faixa,al,0)).astype(np.float32); alpha=np.clip((alpha-.06)/.90,0,1)
    cor=np.where((faixa&(alpha<.98))[...,None],F,im); out=np.dstack([np.clip(cor,0,255),alpha*255]).astype(np.uint8); return out
def doura(im):
    """o dourado da pintura (esverdeado) vira o dourado do jogo, medido por claridade na roda e nas coroas do teste (31/12/2026)"""
    X=[0,62,74,86,98,110,122,134,146,158,170,182,194,206,218,230,242,255]; C=np.array([(40,14,0),(132,43,1),(143,54,3),(160,66,1),(173,78,1),(188,91,1),(200,105,1),(212,119,1),(222,134,2),(233,149,3),(242,164,5),(249,181,11),(250,196,32),(251,210,68),(251,224,103),(251,235,140),(251,243,172),(255,250,232)],np.float32)[:,::-1]
    r=im[...,:3]; H,W=r.shape[:2]; h=cv2.cvtColor(r,cv2.COLOR_BGR2HSV); yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.hypot((xx-416)/172.5,(yy-269.3)/178)
    m=((h[...,0]>9)&(h[...,0]<42)&(h[...,1]>38)&(im[...,3]>40)&(d>1.0)).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8)); n,lab,st,_=cv2.connectedComponentsWithStats(m)
    for i in range(1,n):
        if st[i,4]<300: m[lab==i]=0
    k=cv2.GaussianBlur(m.astype(np.float32),(0,0),1.1)[...,None]; l=r.astype(np.float32)@np.array([.114,.587,.299],np.float32); novo=np.stack([np.interp(l,X,C[:,i]) for i in range(3)],-1)
    return np.dstack([np.clip(r*(1-k)+novo*k,0,255).astype(np.uint8),im[...,3]])
im=doura(recorta(cv2.imread(str(AQUI/'pintura.png')))); cv2.imwrite(str(SAI/'robo.png'),im)
# daqui para baixo: tira o rosto pintado do vidro e desenha o de cada momento, maior, no mesmo acabamento; o vidro muda de cor pela claridade
rgb=im[...,:3].copy(); H,W=rgb.shape[:2]; CX,CY=419,272
m=np.zeros((H,W),np.uint8)
for x,y,a,b in [(362,260.5,27,30),(477.5,258.5,28,30)]: cv2.ellipse(m,(int(x*16),int(y*16)),(int(a*16),int(b*16)),0,0,360,255,-1,shift=4)
cv2.ellipse(m,(424,288),(43,27),0,-14,194,255,34)
limpo=cv2.inpaint(rgb,m,9,cv2.INPAINT_TELEA); mole=cv2.GaussianBlur(limpo,(0,0),7); k=cv2.GaussianBlur((cv2.dilate(m,np.ones((5,5),np.uint8))/255.).astype(np.float32),(0,0),3)[...,None]; limpo=(limpo*(1-k)+mole*k)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); t=np.deg2rad(86.96); dx,dy=xx-416,yy-269.3; u=(dx*np.cos(t)+dy*np.sin(t))/(345.2/2-1.5); v=(-dx*np.sin(t)+dy*np.cos(t))/(355.8/2-1.5); r=np.hypot(u,v); vidro=np.clip((1-r)*172/2.5+.5,0,1)[...,None]
G={'ouro':[(0,(40,14,0)),(.30,(176,84,0)),(.62,(255,176,28)),(.86,(255,232,120)),(1,(255,253,236))],'rubi':[(0,(40,0,8)),(.30,(158,0,30)),(.62,(250,52,56)),(.86,(255,160,140)),(1,(255,244,240))],'verde':[(0,(0,34,18)),(.30,(0,120,66)),(.62,(32,214,122)),(.86,(160,255,205)),(1,(240,255,247))],'rosa':[(0,(46,0,34)),(.30,(176,0,104)),(.62,(255,72,166)),(.86,(255,178,222)),(1,(255,244,251))]}
def tinge(cor):
    if not cor: return limpo
    L=(limpo@np.array([.18,.52,.30],np.float32))/255.; L=np.clip((L-.10)/.80,0,1); p,c=zip(*G[cor]); novo=np.stack([np.interp(L,p,[q[i] for q in c]) for i in (2,1,0)],-1); return limpo*(1-vidro)+novo*vidro
def camada(): return np.zeros((H*SS//1,W*SS,4),np.float32)[int((CY-150)*SS):int((CY+150)*SS),int((CX-150)*SS):int((CX+150)*SS)].copy()
def mancha(c,forma,cor,al=1,mole=0):
    b=np.zeros(c.shape[:2],np.uint8); forma(b); a=b.astype(np.float32)/255.
    if mole: a=cv2.GaussianBlur(a,(0,0),mole*SS)
    a=(a*al)[...,None]; c[...,:3]=c[...,:3]*(1-a)+np.array(cor[::-1],np.float32)*a; c[...,3:]=c[...,3:]*(1-a)+255*a
P=lambda x,y:(int((x+150)*SS*16),int((y+150)*SS*16)); R=lambda v:int(v*SS*16)
def elipse(x,y,a,b,g=0): return lambda m:cv2.ellipse(m,P(x,y),(R(a),R(b)),g,0,360,255,-1,cv2.LINE_AA,4)
def traco(pts,e): 
    q=np.array([P(*p) for p in pts],np.int32)
    def f(m):
        cv2.polylines(m,[q],False,255,int(e*SS),cv2.LINE_AA,4)
        for p in (q[0],q[-1]): cv2.circle(m,tuple(int(v) for v in p),R(e/2),255,-1,cv2.LINE_AA,4)
    return f
def forma(pts): return lambda m:cv2.fillPoly(m,[np.array([P(*p) for p in pts],np.int32)],255,cv2.LINE_AA,4)
def olho(c,x,y,a,b,ox=0,oy=0,corpo=(14,20,32)):
    mancha(c,elipse(x,y+1.5,a+3,b+3),(200,245,255),.30,2.2); mancha(c,elipse(x,y,a,b),(5,8,14)); mancha(c,elipse(x,y,a*.88,b*.89),corpo,1,.6); mancha(c,elipse(x+ox*.5,y+b*.52,a*.58,b*.30),(38,128,170),.75,2.4)
    mancha(c,elipse(x+a*.24+ox,y-b*.44+oy,a*.25,a*.25),(255,255,255),1,.3); mancha(c,elipse(x-a*.38+ox,y-b*.50+oy,a*.15,a*.12),(190,215,245),.75,.6)
arco=lambda x0,x1,y,f,n=40:[(x0+(x1-x0)*i/n,y+f*(1-(2*i/n-1)**2)) for i in range(n+1)]
def linha(c,pts,e): mancha(c,traco([(x,y+e*.55) for x,y in pts],e),(205,248,255),.55,.8); mancha(c,traco(pts,e),(6,10,20))
def rosto(nome):
    c=camada()
    if nome=='parado': olho(c,-74,-14,32,36); olho(c,74,-14,32,36); linha(c,arco(-55,55,56,25),8)
    if nome=='suspense': olho(c,-72,-8,37,42,0,30); olho(c,72,-8,37,42,0,30); mancha(c,elipse(0,75,17,20),(205,248,255),.4,1.5); mancha(c,elipse(0,73,16,19),(6,10,20)); mancha(c,elipse(0,83,9,7),(180,40,70),.9,1)
    if nome=='premio':
        for s in (-1,1): linha(c,arco(s*74-34,s*74+34,4,-38),12)
        b=arco(-62,62,42,6)+arco(-62,62,42,66)[::-1]; mancha(c,forma([(x,y+4) for x,y in b]),(255,255,255),.35,2); mancha(c,forma(b),(26,6,18)); 
        lng=np.zeros(c.shape[:2],np.uint8); forma(b)(lng); d=camada(); mancha(d,elipse(0,104,38,26),(240,70,110)); a=d[...,3:]/255*(lng[...,None]/255.); c[...,:3]=c[...,:3]*(1-a)+d[...,:3]*a
        dn=camada(); mancha(dn,forma(arco(-52,52,45,5)+arco(-48,48,57,5)[::-1]),(255,255,255)); a=dn[...,3:]/255*(lng[...,None]/255.); c[...,:3]=c[...,:3]*(1-a)+dn[...,:3]*a
    if nome=='vilao':
        for s in (-1,1): olho(c,s*72,-4,33,37,-8,4); linha(c,[(s*(112-i*2.0),-62-i*.55+ (i/20)**2*2) for i in range(31)][::1],9)
        linha(c,[(-52+i*2.6,66+7*np.sin(i/40*np.pi*4)) for i in range(41)],8)
    return c
def monta(nome,cor,sai):
    base=tinge(cor).astype(np.float32); c=rosto(nome); c=cv2.resize(c,(300,300),interpolation=cv2.INTER_AREA); a=c[...,3:]/255; y0,x0=CY-150,CX-150; q=base[y0:y0+300,x0:x0+300]; cp=np.where(a>0,c[...,:3]/np.maximum(a,1e-3)*1,0); cp=np.clip(cp,0,255)
    # a cor já vem somada por cima de preto transparente: desfaz para não escurecer a beirada
    base[y0:y0+300,x0:x0+300]=q*(1-a)+c[...,:3]*1.0
    cv2.imwrite(str(SAI/sai),np.dstack([np.clip(base,0,255),im[...,3]]).astype(np.uint8))
for n,c,s in [('parado','','robo-parado.png'),('suspense','','robo-suspense.png'),('premio','ouro','robo-premio.png'),('vilao','rubi','robo-vilao.png')]: monta(n,c,s)
