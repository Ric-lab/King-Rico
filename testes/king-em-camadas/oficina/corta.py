# Separa o King aprovado em camadas, a 1280 px. Nada é redesenhado: cada camada leva os pixels da pose aprovada
# e só ganha pintura onde outra peça a escondia.
from pathlib import Path
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import splu
S=Path(__file__).resolve().parents[3]/'work/king-em-camadas'; N=1280
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)

def pose(n):
    p=np.load(S/f'p-{n}.npz'); return {k:(p[k].astype(np.float32) if p[k].ndim==3 else p[k].astype(np.float32)/255) for k in p.files}

def suave_(v): v=np.clip(v,0,1); return v*v*(3-2*v)

def curva(pts,passo=12):
    """Catmull-Rom fechada pelos pontos."""
    p=np.float32(pts); n=len(p); out=[]
    for i in range(n):
        a,b,c,d=p[i-1],p[i],p[(i+1)%n],p[(i+2)%n]
        for t in np.linspace(0,1,passo,endpoint=False):
            out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return np.float32(out)

def forma(pts,macio=1.2,liso=True):
    im=np.zeros((N*2,N*2),np.uint8); q=curva(pts) if liso else np.float32(pts)
    cv2.fillPoly(im,[np.round(q*2*16).astype(np.int32)],255,cv2.LINE_AA,4)
    im=cv2.resize(im,(N,N),interpolation=cv2.INTER_AREA).astype(np.float32)/255
    return cv2.GaussianBlur(im,(0,0),macio) if macio else im

def pinta(rgb,sei,alvo):
    """Continua a cor de `sei` por dentro de `alvo`, sem quina (superfície lisa)."""
    alvo=alvo&~sei; l,k=nd.label(alvo)      # ilha sem vizinho pintado não tem de onde tirar cor: fica como está
    if k:
        toca=np.unique(l[cv2.dilate(sei.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_CROSS,(3,3)))>0]); alvo=np.isin(l,toca[toca>0])
    idx=-np.ones((N,N),np.int64); ys,xs=np.where(alvo); n=len(ys)
    if not n: return rgb
    idx[ys,xs]=np.arange(n); L=[];C=[];V=[]; B=np.zeros((n,3)); diag=np.zeros(n)
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
        y2,x2=ys+dy,xs+dx; ok=(y2>=0)&(y2<N)&(x2>=0)&(x2<N); y3,x3=y2.clip(0,N-1),x2.clip(0,N-1)
        a=ok&(idx[y3,x3]>=0); L.append(np.arange(n)[a]); C.append(idx[y3,x3][a]); V.append(-np.ones(a.sum())); diag+=a
        s=ok&sei[y3,x3]; B[s]+=rgb[y3[s],x3[s]]; diag+=s
    M=coo_matrix((np.concatenate(V+[np.maximum(diag,1e-6)]),(np.concatenate(L+[np.arange(n)]),np.concatenate(C+[np.arange(n)]))),(n,n)).tocsc()
    out=rgb.copy(); out[ys,xs]=splu(M).solve(B); return out

cresce=lambda m,r: cv2.dilate(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))>0
encolhe=lambda m,r: cv2.erode(m.astype(np.uint8),cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,2*r+1)))>0
macia=lambda m,s: cv2.GaussianBlur(m.astype(np.float32),(0,0),s)
maior=lambda m: (lambda l,n: l==1+np.argmax(nd.sum(m,l,range(1,n+1))) if n else m)(*nd.label(m))

CABECA=[(522,262),(509,282),(497,304),(487,326),(481,351),(478,376),(475,398),(472,414),(461,422),(450,435),(442,451),(438,470),(438,486),(442,507),(452,527),(466,545),(481,558),(498,570),(520,582),(545,594),(570,604),(595,610),(622,614),(650,615),(680,613),(706,609),(732,602),(757,593),(782,580),(800,567),(817,557),(832,540),(845,521),(852,501),(854,479),(849,457),(840,439),(827,424),(813,415),(809,398),(804,376),(800,351),(793,326),(784,304),(771,283),(759,265),(748,245),(725,226),(690,214),(645,210),(600,213),(562,224),(538,242)]
TROMBA=[(612,424),(600,437),(593,452),(589,470),(589,489),(594,507),(602,529),(613,551),(622,570),(635,592),(647,611),(662,628),(678,641),(697,650),(717,654),(739,653),(757,647),(770,639),(782,628),(789,615),(791,603),(788,590),(780,578),(768,571),(755,569),(742,571),(731,579),(724,588),(718,579),(714,568),(712,556),(711,542),(713,526),(716,507),(717,489),(714,470),(707,452),(698,437),(686,424),(668,416),(650,413),(630,416)]

def beirada(rgb,pts):
    """Aperta o contorno até onde a cor da peça começa de verdade e tira da beirada o que era do fundo (gola vermelha, ouro, sombra)."""
    q=curva(pts); az=cv2.GaussianBlur(rgb,(0,0),.7); tg=np.roll(q,-2,0)-np.roll(q,2,0); n=np.stack([-tg[:,1],tg[:,0]],-1)/np.maximum(np.hypot(*tg.T),1e-3)[:,None]
    centro=forma(pts)>.5; lado=np.mean([centro[int(y+4*b),int(x+4*a)] for (x,y),(a,b) in zip(q,n)]); n=n if lado>.5 else -n
    ts=np.arange(-3,7.01,.5); am=np.stack([nd.map_coordinates(az[...,2],[q[:,1]+t*n[:,1],q[:,0]+t*n[:,0]],order=1) for t in ts],-1); g=np.gradient(am,axis=1); k=g.argmax(1); f=np.clip((g.max(1)-4)/10,0,1); d=np.where(f>0,ts[k]+.6,0)
    w=lambda v:nd.gaussian_filter1d(v,5,mode='wrap'); d=(w(d*f)/np.maximum(w(f),.05)*np.clip(w(f)*3,0,1)).clip(0,5); nova=forma(q+n*d[:,None],.8,False); sei=encolhe(nova>.5,2)
    cor=pinta(rgb,sei,cresce(nova>.01,4)); r=cor[...,0:1]; perto=np.clip((9-nd.distance_transform_edt(nova>.5))/6,0,1)[...,None]; limpa=np.concatenate([r,np.maximum(cor[...,1:2],r*.40),np.maximum(cor[...,2:],r*1.10)],-1); return cor*(1-perto)+limpa*perto,nova

def cores(rgb,a):
    r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
    ouro=(r-b>45)&(g>b*1.05)&(r>g)&(r>95); verm=(r>g*2.1)&(r>b*1.7)&(r>48); azul=(b>r+22)&(b>g+8)&(b>60)
    return ouro&(a>.4),verm&(a>.4),azul&(a>.4)


OLHO_E=[(529,392),(532,376),(539,364),(550,354),(570,348.5),(588,352),(600,361),(607,374),(610.5,390),(608.5,405),(602,418),(591,427.5),(574,433),(556,430),(541,423),(532.5,412)]
OLHO_D=[(681.5,391),(685,371),(695,357),(717,348.5),(738,353.5),(752,365),(760,383),(760.5,400),(756.5,413),(746,423),(730,430),(714,432),(699,426.5),(688,415.5),(682.5,404)]
IRIS=((580,391),(709.8,391)); R_IRIS=29.3
B_CAI=[(814,690),(818,714),(838,745),(855,775),(863,798),(882,825),(899,848),(907,864),(911,887),(916,914),(919,937),(928,951),(942,958),(955,953),(963,941),(967,946),(978,963),(993,973),(1007,968),(1019,954),(1026,958),(1040,960),(1058,949),(1066,926),(1066,897),(1053,857),(1030,814),(999,764),(969,729),(953,713),(938,694),(915,668),(890,652),(860,648),(828,655)]
B_ABRE=[(810,690),(812,706),(824,730),(840,756),(854,780),(872,797),(902,817),(913,828),(930,842),(958,854),(972,862),(985,861),(1000,854),(1016,848),(1040,841),(1052,833),(1061,817),(1077,806),(1085,784),(1081,768),(1069,757),(1056,750),(1044,742),(1053,734),(1060,717),(1058,703),(1046,690),(1022,687),(1008,691),(997,694),(966,697),(952,697),(934,682),(912,664),(888,652),(860,648),(828,655)]
B_SOBE=[(845,748),(827,717),(812,690),(806,670),(810,647),(823,617),(840,587),(857,563),(871,545),(866,527),(864,510),(866,493),(874,480),(887,473),(896,472),(900,461),(910,447),(927,439),(947,436),(963,438),(977,447),(990,455),(1003,461),(1016,471),(1027,486),(1036,495),(1043,510),(1047,527),(1047,536),(1039,547),(1034,562),(1024,580),(1006,595),(993,603),(986,613),(973,636),(956,660),(940,680),(920,699),(909,709),(900,712),(880,723),(860,736)]
FUNDO=np.float32([120,150,190])
# borda de dentro de cada lado da capa: onde a barra dourada começa, continuando por trás da barriga e do braço
BARRA_D=[(836,640),(838,690),(843,740),(850,800),(857,860),(862,900),(865,940),(867,960),(869,980),(871,1000),(874,1020),(877,1040),(882,1060),(887,1080),(893,1100),(901,1120),(910,1140),(921,1160),(936,1180),(949,1192),(962,1212)]
BARRA_E=[(456,640),(453,690),(449,740),(443,800),(436,860),(431,900),(428,940),(426,960),(424,980),(421,1000),(418,1020),(415,1040),(411,1060),(406,1080),(399,1100),(391,1120),(381,1140),(368,1160),(351,1180),(339,1192),(326,1212)]

def sobre(base,cam):
    """Junta camadas (rgb, alfa) de trás para a frente, com alfa pré-multiplicado."""
    c,a=base
    for r,k in cam:
        k=k[...,None]; c=r*k+c*(1-k); a=k[...,0]+a*(1-k[...,0])
    return c,a

def espelha(im,eixo):
    M=np.float32([[-1,0,2*eixo],[0,1,0]]); return cv2.warpAffine(im,M,(N,N),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)

def rosto(rgb,cab,tro,coroa,extra=None):
    """Rosto sem tromba e sem coroa: a pele continua por trás."""
    fora=(cresce(tro>.02,13)&(yy>452)|cresce(tro>.02,3)&(yy>428)|cresce(tro>.02,30)&(yy>548))|cresce(coroa,11)|cresce((rgb[...,0]>rgb[...,2]*1.25)&(yy>560),3)
    if extra is not None: fora|=extra
    sei=(cab>.97)&~fora
    return pinta(rgb,sei,cresce(cab>.01,4))

def branco(rgb,formas,alvo):
    """O olho sem a íris. Longe dela, os pixels do desenho; onde ela estava, o mesmo sombreado da beirada, visto do resto do olho."""
    out=rgb.copy()
    for pts,(ix,iy) in zip(formas,IRIS):
        f=forma(pts,.9)>.5; d=nd.distance_transform_edt(f)-nd.distance_transform_edt(~f); cy,cx=nd.center_of_mass(f); ang=np.arctan2(yy-cy,xx-cx); iris=np.hypot(xx-ix,yy-iy)
        sei=(d>-7)&(iris>R_IRIS+7); ds,an,co=d[sei],ang[sei],rgb[sei]; zona=(d>-6)&(iris<R_IRIS+16); ys,xs=np.where(zona); novo=np.zeros((len(ys),3),np.float32)
        for i in range(0,len(ys),256):   # a cor de quem está à mesma distância da beirada, com mais peso para o vizinho
            y,x=ys[i:i+256],xs[i:i+256]; da=np.angle(np.exp(1j*(ang[y,x][:,None]-an[None]))); dd=d[y,x][:,None]-ds[None]; w=np.exp(-(da/.8)**2-(dd/1.4)**2)+1e-9*np.exp(-(dd/9.)**2)+1e-30; novo[i:i+256]=(w@co)/w.sum(1,keepdims=True)
        fundo=np.clip((d[ys,xs]-4)/12,0,1)[:,None]; fundo=fundo*fundo*(3-2*fundo); novo=novo*(1-fundo)+np.float32([243,241,243])*fundo   # do meio para dentro é branco e pronto
        im=np.zeros_like(rgb); im[ys,xs]=novo; k=zona.astype(np.float32); im=cv2.GaussianBlur(im,(0,0),1.3)/np.maximum(cv2.GaussianBlur(k,(0,0),1.3),1e-3)[...,None]
        m=(np.clip((R_IRIS+15-iris)/8,0,1)*np.clip((d+6)/3,0,1))[...,None]; out=out*(1-m)+im*m
    return pinta(out,np.maximum(*[forma(p,.9) for p in formas])>.02,alvo) if alvo is not None else out

def alinha(M,Ma,R,Ra,fora):
    """Leva a capa da pose de braço erguido para o lugar exato da capa do desenho parado (as duas são arte aprovada)."""
    g=lambda r,a: cv2.cvtColor((r*a[...,None]+128*(1-a[...,None])).clip(0,255).astype(np.uint8),cv2.COLOR_RGB2GRAY)
    fl=cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM).calc(g(M,Ma),g(R,Ra),None)
    ok=(Ma>.5)&(M[...,0]>M[...,2]*1.5)&(M[...,0]>40)&(yy>690)&(xx>820)&~fora&(np.hypot(fl[...,0],fl[...,1])<14)
    X=lambda x,y: np.stack([np.ones_like(x),x,y,x*y,y*y],-1); A=X((xx[ok]-950)/150,(yy[ok]-1000)/200); w=np.ones(len(A))
    for _ in range(6): co=np.linalg.lstsq(A*w[:,None],fl[ok]*w[:,None],rcond=None)[0]; r=np.hypot(*(fl[ok]-A@co).T); w=1/(1+(r/1.2)**2)
    F=X((xx-950)/150,((yy-1000)/200).clip(-1.1,1.2))@co; mx,my=(xx+F[...,0]).astype(np.float32),(yy+F[...,1]).astype(np.float32); print('capa alinhada, sobra mediana',round(float(np.median(r)),2),'px')
    return cv2.remap(R,mx,my,cv2.INTER_CUBIC).clip(0,255),cv2.remap(Ra,mx,my,cv2.INTER_LINEAR).clip(0,1)

def capas(rgb,a,barra,sinal,braco,cunha):
    """Corta um lado da capa em pano (barra dourada e vermelho, que balança) e forro (o escuro de trás, que quase não anda). Devolve também a máscara do que não é capa."""
    por=lambda p: np.interp(yy[:,0],np.float32(p)[:,1],np.float32(p)[:,0])[:,None]
    lado=(xx-por(barra))*sinal                                   # px para fora da barra
    perto=(xx>800) if sinal>0 else (xx<490)
    capa=(a>.35)&(rgb[...,0]>rgb[...,2]*1.5)&(rgb[...,0]>30)&(yy>690)&perto&(cunha|(yy>750)|(sinal<0)); capa=nd.binary_closing(maior(nd.binary_opening(capa,iterations=2)),iterations=3)
    corpo=(a>.02)&~capa&perto; solto=1-np.clip(macia(capa,1.1)*1.5-.25,0,1)
    # pano: tudo o que está da barra para fora, mais um pouco escondido atrás da barriga e do braço
    seiP=encolhe(capa,3)&(lado>1)&~cresce(braco&~capa,7); esc=cresce(capa&(lado>0),60 if sinal>0 else 170)&corpo&(lado>-6)&((braco&cunha)|(lado<22)&~braco); alvoP=(cresce(capa&(lado>-6),3)|esc)&~seiP; topo=esc&braco&(cresce(capa,46)&~cresce(capa,40)); tinta=np.where((lado<30)[...,None],np.float32([96,52,6]),np.float32([84,2,10]))
    panoC=pinta(np.where(topo[...,None],tinta,rgb),seiP|topo,alvoP&~topo); cheio=(capa|esc)&(lado>-3); panoA=np.clip((lado+1.)/1.6,0,1)*np.clip((macia(cheio,3.2)-.5)*3.6+.5,0,1)
    if sinal>0:   # o fio entre a barriga e o ouro trazia o brilho roxo da barriga: com a capa aberta ele aparecia como mancha
        ouro_=por([(847.5,738),(850.5,750),(853.5,760),(856.5,780),(859.5,792),(861.5,803),(863.5,815),(865,828),(866.5,842),(867.5,855),(868.5,868),(869.5,880),(870,892),(870,910)]); fio=np.clip((ouro_-xx)/2.2+.5,0,1)*np.clip((yy-740)/16,0,1)*np.clip((904-yy)/26,0,1); panoC=panoC*(1-fio[...,None])+np.float32([48,1,5])*fio[...,None]
    # forro: o que está da barra para dentro, espelhado para baixo do pano; em cima ele segue escuro até o ombro
    seiF=encolhe(capa,3)&(lado<-4)&(yy>930); mx=(xx-2*lado*sinal).astype(np.float32); my=yy.astype(np.float32); esp=cv2.remap(np.where(seiF[...,None],rgb,0).astype(np.float32),mx,my,cv2.INTER_LINEAR); espA=cv2.remap(seiF.astype(np.float32),mx,my,cv2.INTER_NEAREST)>.5
    espS=cv2.remap(np.where((capa&(lado<0)),a,0).astype(np.float32),mx,my,cv2.INTER_LINEAR)>.5; atrasP=(lado>=-5)&(lado<64)&encolhe(capa|esc|corpo,8)&(yy>690)&((yy<1140)|(espS&(yy<1194-.62*lado)))
    atras=cresce(capa|(esc&(lado<8)),44)&corpo&(lado<3)&(lado>-92)&(yy>690); vista=capa&(lado<4); sei2=seiF|(espA&atrasP&(lado>3)); ancora=(yy<880)&(np.abs(lado-10)<3)&(yy>690); base=np.where((espA&(lado>-5))[...,None],esp,rgb); base=np.where(ancora[...,None],np.float32([62,3,10])*np.clip((yy-640)/260,.35,1)[...,None],base)
    toda=nd.binary_fill_holes(nd.binary_closing(vista|atras|atrasP,iterations=6)&(yy>690)); forroC=pinta(base,sei2|ancora,cresce(toda,3)&~sei2&~ancora); forroA=np.where(cresce(vista,2)&~cresce(corpo|(lado>2),1),a,macia(toda,.9))
    resto=macia(cresce(maior((a>.5)&~capa&perto),3),.8); return (panoC,np.clip(panoA,0,1)),(forroC,np.clip(forroA,0,1)),np.minimum(solto,resto),capa

def linha(pontos,larg,macio=1.):
    im=np.zeros((N*4//4,N),np.uint8); q=np.float32(pontos); t=np.linspace(0,1,80)
    from scipy.interpolate import make_interp_spline
    u=np.linspace(0,1,len(q)); c=make_interp_spline(u,q,k=min(3,len(q)-1))(t)
    cv2.polylines(im,[np.round(c*16).astype(np.int32)],False,255,larg,cv2.LINE_AA,4); return cv2.GaussianBlur(im.astype(np.float32)/255,(0,0),macio)

# Mão na boca (roer a unha): mão fechada e antebraço da pose de susto aprovada, espelhados para as unhas ficarem para cima. O desenho mostra o antebraço de frente,
# curto; aqui só a parte lisa dele é alongada. COTOVELO e UNHA são o lugar final, em unidades do desenho: king-camadas.mjs usa os mesmos números em ROI.
B_ROI=[(769,680.7),(760.6,682.1),(752.7,689.3),(745.6,697.1),(741.3,705),(739.4,714.3),(739.9,722.9),(742.7,730.7),(747.5,737),(750.6,741),(751.3,746.4),(754.1,754.3),(759.9,760.7),(766.3,765),(772.7,767),(775.6,769.5),(778.4,774.3),(784.9,780.7),(793.4,784.3),(800.6,783.8),(807.2,783),(813.4,788.6),(822,794.3),(831,798.4),(836.3,802.4),(840.6,807.9),(847.7,816.4),(857.7,824.3),(870.6,830),(882,833.6),(893.4,835.4),(904.9,835.7),(916.3,834),(926.3,831.4),(933.5,828),(940.6,822.1),(949.1,813.6),(957.7,800.7),(962,787.1),(963.9,772.9),(962.7,764.3),(959.9,752.9),(955.6,741.4),(950.6,734.3),(942.7,728.4),(933.4,721.4),(922,715.7),(909.1,711.6),(897.7,705.6),(887.7,701.6),(882,699.6),(877.7,696),(869.1,689.3),(859.1,682.9),(849.1,676.4),(839.1,672.1),(829.1,668.6),(819.1,666),(809.1,665.4),(799.1,666.4),(789.1,669.3),(780.6,673.6),(774.1,677.9)]
COTOVELO,UNHA,DOBRA_ROI=(442,376),(356,284),.12
def roendo(su,caido):
    from scipy.interpolate import LinearNDInterpolator
    E,D,T,L0,L1,PU,PONTA=np.float64([905,776]),np.float64([-.878,-.479]),np.float64([-.479,.878]),-14.,42.,np.float64([43.9,-3.]),np.float64([746,736])   # cotovelo, eixo e atravessado do antebraço, trecho liso, punho e ponta da unha no desenho de susto
    rgb,al=su['corpo'],su['corpo_a']; fm=forma(B_ROI,1.); sei=encolhe(fm>.5,2)&(al>.95); cor=pinta(rgb,sei,cresce(fm>.02,3)); s0=(xx-E[0])*D[0]+(yy-E[1])*D[1]; t0=(xx-E[0])*T[0]+(yy-E[1])*T[1]
    def frente(p,mais):
        g=lambda s:(lambda u: s+mais*(.55*u*u*(3-2*u)+.45*u))(np.clip((s-L0)/(L1-L0),0,1))
        r=p-E; s,t=g(r@D),r@T; w=(g(PU[0]),PU[1]); k=suave_((s-(w[0]-30))/60)*DOBRA_ROI; c,n=np.cos(k),np.sin(k); return np.stack([w[0]+(s-w[0])*c-(t-w[1])*n,w[1]+(s-w[0])*n+(t-w[1])*c],-1)
    alvo=np.subtract(UNHA,COTOVELO)*2.; lo,hi=0.,300.
    for _ in range(40): m=(lo+hi)/2; lo,hi=(m,hi) if np.hypot(*frente(PONTA,m))<np.hypot(*alvo) else (lo,m)
    f=frente(PONTA,lo); g=np.arctan2(alvo[1],alvo[0])-np.arctan2(f[1],f[0])
    # espelhada, a luz viria de baixo: a cor lisa da pele e a de cada unha são desviradas, e só as dobras dos dedos continuam onde estavam
    unha=encolhe(cresce((fm>.5)&(cor[...,0]>cor[...,2]*.98)&(cor[...,1]>cor[...,2]*.80)&(cor.sum(-1)>270),3),1)&(s0>60); pele=((fm>.5)&~cresce(unha,2)).astype(np.float32); den=np.maximum(cv2.GaussianBlur(pele,(0,0),12),1e-3)[...,None]
    P=cv2.GaussianBlur(cor.astype(np.float32)*pele[...,None],(0,0),12)/den; mx,my=[(q-2*(t0-3)*T[i]).astype(np.float32) for i,q in enumerate((xx,yy))]; R=cv2.GaussianBlur((cv2.remap(P,mx,my,cv2.INTER_LINEAR)/np.maximum(P,4)).clip(.40,2.6),(0,0),5); lisa=cor*R
    lz=lambda c:c@np.float32([.3,.55,.15]); y=lz(cor)
    def tons(z,Y):   # só as cores que o desenho tem naquela parte, da sombra à luz
        f=np.linspace(np.percentile(y[z],2),np.percentile(y[z],99),17); c=[nd.gaussian_filter1d([np.median(cor[z&(np.abs(y-v)<7)][:,ch]) for v in f],1.) for ch in range(3)]; return np.stack([np.interp(Y,f,q) for q in c],-1)
    lisa=tons(encolhe(pele>0,3),lz(lisa))
    A=g+DOBRA_ROI; cima=-(np.sin(A)*D+np.cos(A)*T); l,k=nd.label(unha)   # para onde fica o alto da tela, no desenho de susto
    for q in range(1,k+1):
        z=l==q
        if z.sum()<300: continue
        v=(xx*cima[0]+yy*cima[1]); a0,a1=np.percentile(v[z],[1,99]); u=((v-a0)/(a1-a0)).clip(0,1); b=np.linspace(0,1,13); prof=np.stack([np.interp(b,(b[1:]+b[:-1])/2,[np.median(cor[z&(u>=b[i])&(u<=b[i+1])][:,ch]) for i in range(12)]) for ch in range(3)],-1); prof=nd.gaussian_filter1d(prof,1.2,axis=0)
        w=np.clip(macia(cresce(z,1),1.2),0,1)[...,None]; novo=tons(encolhe(unha,3),lz(cor*np.stack([np.interp(1-u,b,prof[:,ch])/np.interp(u,b,prof[:,ch]) for ch in range(3)],-1))); lisa=lisa*(1-w)+novo*w
    cor=lisa.clip(0,255).astype(np.float32); liso=np.clip(np.minimum((s0-L0)/14,(L1-4-s0)/10),0,1)[...,None]; cor=cor*(1-liso)+cv2.GaussianBlur(cor,(0,0),2.6)*liso   # o grão da pele, esticado, viraria risco
    ys,xs=np.mgrid[655:848,728:976]; p=np.stack([xs,ys],-1).reshape(-1,2).astype(np.float64); q=frente(p,lo); X=COTOVELO[0]*2+q[:,0]*np.cos(g)-q[:,1]*np.sin(g); Y=COTOVELO[1]*2+q[:,0]*np.sin(g)+q[:,1]*np.cos(g)
    x0,x1,y0,y1=int(X.min())-2,int(X.max())+3,int(Y.min())-2,int(Y.max())+3; gy,gx=np.mgrid[y0:y1,x0:x1]; inv=LinearNDInterpolator(np.stack([X,Y],-1),p)(np.stack([gx,gy],-1).reshape(-1,2)).reshape(y1-y0,x1-x0,2); inv=np.where(np.isfinite(inv),inv,-50).astype(np.float32)
    c=np.zeros((N,N,3),np.float32); a=np.zeros((N,N),np.float32); c[y0:y1,x0:x1]=cv2.remap(cor,inv[...,0],inv[...,1],cv2.INTER_CUBIC).clip(0,255); a[y0:y1,x0:x1]=cv2.remap(fm,inv[...,0],inv[...,1],cv2.INTER_LINEAR).clip(0,1); print('antebraço alongado em',round(lo/2,1),'unidades')
    m=pose('master')['corpo']; grao=(m-cv2.GaussianBlur(m,(0,0),3.)).mean(-1)[775:895,744:822]; gr=np.tile(np.concatenate([np.concatenate([grao,grao[:,::-1]],1),np.concatenate([grao[::-1],grao[::-1,::-1]],1)],0),(6,9))[:N,:N]   # a pele da barriga dá o grão ao trecho alongado
    ax,ay=np.subtract(UNHA,COTOVELO)/np.hypot(*np.subtract(UNHA,COTOVELO)); s1=(xx-COTOVELO[0]*2)*ax+(yy-COTOVELO[1]*2)*ay; c=(c+(gr*np.clip(np.minimum((s1+30)/30,(130-s1)/30),0,1))[...,None]*1.1).clip(0,255)
    # braço de cima: o do King parado, acabando redondo no cotovelo, que fica atrás do antebraço
    cc,ca=caido; dx,dy=xx-918,yy-762; return (c,a),(cc,ca*np.where(dx*.485+dy*.875>0,np.clip(54.5-np.hypot(dx,dy),0,1),1))

def tudo():
    P={n:pose(n) for n in ('master','land','sad','look','blink','happy','cheerRise','surprised')}
    m=P['master']; rgb,a=m['corpo'],m['corpo_a']; ouro,verm,azul=cores(rgb,a); C={}
    reg=lambda x0,y0,x1,y1:(xx>x0)&(xx<x1)&(yy>y0)&(yy<y1)
    coroa=(ouro|(azul&(np.hypot(xx-643,yy-207)<34)))&reg(470,0,800,272); coroa=nd.binary_fill_holes(cv2.morphologyEx(maior(coroa).astype(np.uint8),cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))>0)
    gola=((ouro|verm)&reg(340,545,955,742))|(np.hypot(xx-647,yy-667)<50); gola=maior(nd.binary_opening(gola,iterations=2)); gola=nd.binary_fill_holes(cv2.morphologyEx(gola.astype(np.uint8),cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(13,13)))>0)
    cab,tro=forma(CABECA),forma(TROMBA)
    # tromba: nasce aos poucos entre os olhos
    corT,aT=beirada(rgb,TROMBA); C['tromba']=(corT,aT*np.clip((yy-416)/44,0,1)*a)
    k=np.clip(macia(coroa,1.1)*1.5-.12,0,1); longe=nd.distance_transform_edt(~coroa); faixa=np.clip(1-(longe-1)/9,0,1)*(cab>.5)*(yy>236); C['coroa']=(rgb,np.maximum(k,faixa)*a)
    # rosto: sem sobrancelha, sem risco da boca, sem tromba, com os olhos vazados
    escuro=rgb.max(-1)<118
    sob=cresce(escuro&reg(515,272,770,328),5); risco=cresce(linha([(556,511),(568,523),(582,533),(598,541),(615,545)],7,.1)>.1,8)|cresce(linha([(748,511),(738,522),(726,532),(711,541)],7,.1)>.1,8)
    olhos=np.maximum(forma(OLHO_E,.9),forma(OLHO_D,.9))
    liso=rosto(rgb,cab,tro,coroa,sob|risco|cresce(olhos>.05,3))
    base=rosto(rgb,cab,tro,coroa,sob|risco)
    limpo=branco(rgb,(OLHO_E,OLHO_D),None); beira=np.clip(macia(cresce(olhos>.02,3),1.2),0,1)[...,None]; C['rosto']=(base*(1-beira)+np.where((np.minimum(*[np.hypot(xx-x,yy-y) for x,y in IRIS])<R_IRIS+9)[...,None],limpo,base)*beira,cab*(1-olhos))   # sem o azul da íris na beirada
    # sobrancelhas e boca fechada: o que o desenho tem a mais que a pele lisa
    for lado,x0,x1 in (('E',510,612),('D',672,775)):
        r=reg(x0,266,x1,332)&encolhe(cab>.99,6); al=np.clip((base.sum(-1)-rgb.sum(-1))/np.maximum(base.sum(-1)-190,40),0,1)
        al=np.where(r,np.clip((al-.06)/.80,0,1),0); al=al*cresce(maior(al>.5),4); nucleo=(al>.9)&r; near=nd.distance_transform_edt(~nucleo,return_distances=False,return_indices=True)
        C['sobrancelha'+lado]=(rgb[near[0],near[1]],al)
    C['sorriso']=(np.broadcast_to(np.float32([56,17,74]),rgb.shape).copy(),np.clip(linha([(555,510),(566,522),(581,532),(598,540),(616,545),(660,548),(700,544),(712,541),(726,532),(738,522),(749,510)],3,1.0)*1.12,0,.95))
    # olhos: o branco inteiro, a íris solta e as pálpebras
    alvo=cresce(olhos>.02,4); C['branco']=(branco(rgb,(OLHO_E,OLHO_D),alvo),macia(alvo,1.)*(olhos>-1))
    for lado,(cx,cy) in zip('ED',IRIS):
        d=np.hypot(xx-cx,yy-cy); C['iris'+lado]=(pinta(rgb,d<R_IRIS-.4,d<R_IRIS+5),np.clip((R_IRIS+.6-d)/1.6,0,1))
    fe=P['blink']['corpo']; C['palpebra']=(fe,macia(cresce(olhos>.02,3),.8))
    # boca aberta (pose de festa): o lado escondido pela tromba vem do outro lado da própria boca
    la=P['land']['corpo']; cabL=cab.copy(); f=cresce(tro>.02,3)&(yy>428); EIXO=652.5
    esp=espelha(la,EIXO); fesp=espelha(f.astype(np.float32),EIXO)>.01
    queixo=forma([(545,500),(552,520),(562,548),(574,575),(590,596),(612,611),(640,618),(670,618),(700,610),(722,596),(736,575),(748,548),(757,520),(762,500),(740,498),(700,500),(652,502),(605,500),(570,498)],1.5)
    dentro=(queixo>.5)|(cab>.97)
    cheio=np.where((f&~fesp)[...,None],esp,la); sei=dentro&~(f&fesp)&~cresce(coroa,5)
    borda=nd.distance_transform_edt(~f); mis=np.clip(1-(borda-1)/22,0,1)*(xx>EIXO)*(yy>500)*dentro; cheio=cheio*(1-mis[...,None])+esp*mis[...,None]
    for y in range(480,622):   # o meio: liga um lado ao outro acompanhando a curva do lábio
        xs=np.where(f[y]&fesp[y])[0]
        if len(xs)<3: continue
        x0,x1=xs[0]-1,xs[-1]+1; t=(xs-x0)/(x1-x0); b=5.5*4*t*(1-t)*np.clip((y-505)/20,0,1); yy2=np.clip(y-b,0,N-1); y0=yy2.astype(int); fr=(yy2-y0)[:,None]
        L=la[y0,x0]*(1-fr)+la[np.minimum(y0+1,N-1),x0]*fr; R=cheio[y0,x1]*(1-fr)+cheio[np.minimum(y0+1,N-1),x1]*fr; cheio[y,xs]=L*(1-t[:,None])+R*t[:,None]
    difm=np.abs(cv2.GaussianBlur(cheio,(0,0),1.2)-cv2.GaussianBlur(base,(0,0),1.2)).max(-1)
    zona=maior(nd.binary_opening((difm>13)&reg(530,492,772,622)&dentro,iterations=1)); zona=nd.binary_fill_holes(cresce(zona,5))&dentro
    C['aberta']=(cheio,macia(encolhe(zona,2),3.)*np.maximum(cab,np.clip(queixo*1.3,0,1)))
    # boca triste: só o risco, tirado da pose triste e fechado por trás da tromba
    C['triste']=(C['sorriso'][0],np.clip(linha([(556,551),(563,544),(574,538),(588,537),(603,540),(630,545),(660,547),(690,544),(714,540),(727,537),(739,543),(746,551)],3,1.0)*1.12,0,.95))
    # susto: a boca em "o", encaixada pela posição das presas
    su=P['surprised']['corpo']; e=(776-520)/(771-523.); M=np.float32([[1/e,0,523-520/e],[0,1/e,474-478/e]]); su=cv2.warpAffine(su,M,(N,N),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)
    fo=cresce(tro>.02,4)&(yy>428); eo=617.; so=espelha(su,eo); feo=espelha(fo.astype(np.float32),eo)>.01
    oval=np.hypot((xx-eo)/37,(yy-566)/40); chO=np.where((fo&~feo)[...,None],so,su); m2=fo&feo
    chO=pinta(chO,(oval<1.25)&~m2,cresce(m2&(oval<1.2),1)); C['susto']=(chO,np.clip((1-oval)/.16,0,1))
    # gola: o lado que a tromba cobre é o espelho do outro
    g=np.clip(macia(gola,1.1)*1.5-.12,0,1); fg=cresce(tro>.02,10); eg=espelha(rgb,647); egm=espelha(gola.astype(np.float32),647)>.5
    wg=(np.clip(macia(cresce(tro>.02,14),5)*1.9-.45,0,1)*egm)[...,None]; corg=eg*wg+rgb*(1-wg); cheia=gola|(egm&fg)|(espelha(gola.astype(np.float32),647)>.5)&cresce(tro>.02,14)
    pesc=forma([(478,552),(520,586),(560,606),(592,632),(647,650),(702,632),(734,606),(774,586),(816,552),(770,540),(647,545),(524,540)],0)>.5; seig=encolhe(cheia,2)&~((cab>.02)&~fg)&~(fg&~egm)
    seig&=~((corg[...,2]>corg[...,1]*1.35)&(corg[...,2]>corg[...,0]*.62)&(np.hypot(xx-647,yy-667)>50))
    corg=pinta(corg*1.,seig,cresce(cheia|pesc,3)); corg=np.where((pesc&~seig)[...,None],corg*np.clip(.35+(yy-548)/130,.3,1)[...,None],corg)
    # aro da pedra: o trecho que a tromba cobre continua a cor do aro de um lado ao outro, na mesma distância do centro; a pedra fica com o próprio desenho
    cx,cy=647.,667.; rr=np.hypot(xx-cx,yy-cy); th=np.degrees(np.arctan2(yy-cy,xx-cx)); T0,T1=-118.,34.; u=np.clip((th-T0)/(T1-T0),0,1); po=lambda g:np.stack([cv2.remap(cv2.GaussianBlur(rgb,(0,0),.6)[...,c],(cx+rr*np.cos(np.radians(g))).astype(np.float32),(cy+rr*np.sin(np.radians(g))).astype(np.float32),cv2.INTER_LINEAR) for c in range(3)],-1)
    q0=np.mean([po(T0-v) for v in (0,4,8,12)],0); q1=np.mean([po(T1+v) for v in (0,4,8,12)],0); s_=suave_(u)[...,None]; aro=q0*(1-s_)+q1*s_
    ka=(np.clip((rr-26.5)/2.5,0,1)*np.clip((50.5-rr)/2,0,1)*np.clip((th-T0)/16,0,1)*np.clip((T1-th)/16,0,1))[...,None]; corg=corg*(1-ka)+aro*ka
    kp=(np.clip((28-rr)/2.5,0,1)*(1-np.clip(macia(cresce(tro>.02,3),1.2),0,1)))[...,None]; corg=corg*(1-kp)+rgb*kp
    C['gola']=(corg,np.maximum(np.clip(macia(cheia,1.1)*1.5-.12,0,1),macia(pesc&cresce(cheia,40),1.2)))
    # orelhas: seguem por trás da cabeça, da coroa e da gola
    pele=(rgb[...,2]>rgb[...,1]+18)&(rgb[...,0]<rgb[...,2]*1.35); limpa=~cresce(cab>.02,3)&~cresce(coroa,4)&~cresce(cheia,4)
    for lado,sinal in (('E',-1),('D',1)):
        lado_ok=((xx-646)*sinal>0); vista=lado_ok&(yy>150)&(yy<634)&(a>.5)&limpa&pele
        if lado=='E': vista&=~((xx>330)&(yy>616))
        vista=maior(vista); ponta=np.abs(xx-646)
        tras=forma([(646+sinal*q[0],q[1]) for q in ((150,214),(118,236),(96,262),(110,330),(120,420),(120,520),(130,590),(190,606),(236,612),(262,600),(230,540),(240,430),(220,320),(190,240))],0)>.5
        cheiaO=vista|(tras&lado_ok); C['orelha'+lado]=(pinta(rgb,encolhe(vista,2),cresce(cheiaO,4)),np.where(cresce(vista,3)&~cresce(tras,1),a*macia(cresce(vista,2),1.),macia(cheiaO,1.1))*np.where(cresce(tras,3),1,np.clip(a*1.,0,1)))
    # corpo: sem o braço solto (a pose de braço erguido, alinhada, mostra o que há atrás dele) e completo por baixo da gola
    cr=P['cheerRise']; bc=forma(B_CAI); fb=bc>.02; W,Wa=alinha(rgb,a,cr['corpo'],cr['corpo_a'],cresce(fb,16)); perto=nd.distance_transform_edt(~fb); t=np.clip((46-perto)/22,0,1)*(yy>690)*np.clip((xx-768)/26,0,1)
    bs=forma(B_SOBE)>.02; corpo=rgb*(1-t[...,None])+W*t[...,None]; ca=np.where(t>0,np.where(t>=1,Wa,np.maximum(a*(1-t)+Wa*t,0)),a); ca=np.where((yy<=690)&fb,1,ca)
    tampa=cresce(cheia,5)|(cresce(cheia,13)&(xx>690)&(xx<812)&(yy<735))|(cab>.02)|(tro>.02)|cresce(coroa,5)|(fb&(yy<=700))|(cresce(bs,3)&(xx>790)); acima=(yy<634)&(xx>352)|(yy<640)
    ombro=forma([(352,712),(372,676),(420,650),(520,640),(647,640),(774,640),(846,650),(860,690),(850,730),(838,768),(834,800),(700,800),(430,800),(380,760)],0)>.5
    seic=(ca>.97)&~tampa&~acima; alvoC=(cresce(ombro,4)|cresce(seic,1))&~seic
    peleC=(corpo[...,2]>corpo[...,1]+18)&(corpo[...,0]<corpo[...,2]*1.35); inteiro=pinta(corpo,seic&(peleC|(yy>760)),alvoC&(yy<810)); ca=np.where(acima&~ombro,0,np.maximum(ca*~(cresce(bs,2)&(xx>790)&~ombro)*~(cresce(cheia,5)&~ombro&(yy<742)),macia(ombro&(yy<790),1.)))
    ca=ca*~((xx>330)&(xx<470)&(yy<664)&~ombro)
    # capa: cada lado vira pano e forro, e o corpo fica sem ela
    bracoD=cresce(bs,4)&(xx>790)&(yy<770); cunha=forma([(836,640),(838,690),(848,760),(930,760),(912,706),(899,668),(880,650),(858,646)],0,False)>.5   # o que sobe por trás do braço, até o ombro
    cunhaE=forma([(300,905),(331,862),(341,836),(352,812),(366,776),(382,738),(398,704),(414,682),(440,674),(470,674),(470,905)],0,False)>.5
    for lado,barra,sinal,arte,al,br_ in (('D',BARRA_D,1,corpo,np.where(bracoD&(yy>640),1,np.where(yy>690,np.maximum(ca,Wa*(t>=1)),0)),bracoD),('E',BARRA_E,-1,rgb,a,(yy<850)&(xx<490))):
        pano,forro,solto,cp=capas(arte,al,barra,sinal,br_,cunha if sinal>0 else cunhaE); C['capa'+lado],C['forro'+lado]=pano,forro; perto_=cresce(cp,4); sem=(cp|perto_)&~ombro
        inteiro=pinta(inteiro,~cresce(cp,2)&(ca>.9),cresce(cp,2)&cresce((ca>.5)&~cp,5)); ca=np.where((xx>812 if sinal>0 else xx<478)&(yy>690)&~(ombro&(yy<760)),ca*solto,ca)
    C['corpo']=(inteiro,np.clip(ca,0,1))
    # braço solto: caído, aberto e erguido, com o ombro por baixo da gola
    for nome,q,pts in (('caido',m,B_CAI),('aberto',P['happy'],B_ABRE),('erguido',cr,B_SOBE)):
        fm=forma(pts)
        if nome=='erguido': dx,dy=xx-872,yy-684; d_=dx*.441-dy*.898; fm=fm*(1-(1-suave_((68+3*np.maximum(d_,0)-np.hypot(dx,dy))/16))*suave_((yy-664)/22))   # a raiz do braço acaba em arco em volta do ombro: girando, não mostra quina
        co=cores(q['corpo'],q['corpo_a']); cob=cresce((co[0]&(q['corpo'][...,2]<110)|co[1])&(yy<745),4) if nome!='erguido' else np.zeros((N,N),bool)
        dedao=(nome=='aberto')&(xx>995)&(yy<760); cob&=~dedao   # a ponta do polegar é creme: fica como no desenho
        capa_=(nome!='erguido')&co[1]&(yy>745)&(nd.distance_transform_edt(fm>.5)<14); capa_=cresce(capa_,2)   # lasca da capa vermelha encostada nos dedos sai do braço
        sei=(q['corpo_a']>.9)&~cob&~capa_&cresce(fm>.02,1)&((yy>745)|dedao|(q['corpo'][...,2]>q['corpo'][...,0]*.9)&(q['corpo'].max(-1)>70)|(nome=='erguido')); C[nome]=(pinta(q['corpo'],sei,cresce(fm>.02,2)),fm*np.where(dedao,q['corpo_a'],np.where(cob|(yy<700)&(nome!='erguido'),1,q['corpo_a']))*(1-macia(capa_,1.)))
    C['mao'],C['bracoC']=roendo(P['surprised'],C['caido'])
    # cajado inteiro, com a sombra dele no corpo e os dedos na frente
    verm=(m['dedos'][...,0]>m['dedos'][...,2]*1.45)&(m['dedos'][...,0]>m['dedos'][...,1]*2.2)&(yy>826)&(xx>326); m['dedos_a']=m['dedos_a']*(1-macia(cresce(verm,2),.8))   # pingo da capa que veio junto com os dedos
    sm=m['sombra']*(a>.5); ca_,al_=sobre((np.zeros((N,N,3),np.float32),np.zeros((N,N),np.float32)),[(np.zeros((N,N,3),np.float32),sm),(m['cajado'],m['cajado_a']),(m['dedos'],m['dedos_a'])])
    C['cajado']=(ca_/np.maximum(al_[...,None],1e-3),al_)
    fundo=(np.zeros((N,N,3),np.float32),np.zeros((N,N),np.float32)); lum=lambda c:c@np.float32([.3,.55,.15])
    RF=sobre(fundo,[(rgb,a),(np.zeros_like(rgb),sm),(m['cajado'],m['cajado_a']),(m['dedos'],m['dedos_a'])])[0]
    def sombra(nome,antes,raio,teto=.8):
        b,ba=sobre(fundo,[C[k] for k in antes]); al=C[nome][1]; d=nd.distance_transform_edt(al<.5); k=np.clip(1-lum(RF)/np.maximum(lum(b),1),0,teto)*(ba>.97)*(a>.97)
        if nome=='caido':   # na capa a sombra é vinho, na barriga é roxa; é o que o desenho aprovado tem
            pano_=cv2.GaussianBlur((np.maximum(C['capaD'][1],C['forroD'][1])*(C['corpo'][1]<.5)).astype(np.float32),(0,0),2.5)[...,None]; cor=np.float32([52,0,2])*pano_+np.float32([26,4,30])*(1-pano_); dif=b-cor; k=np.clip(((b-RF)*dif).sum(-1)/np.maximum((dif**2).sum(-1),400),0,.92)*(ba>.97)*(a>.97)
        val=(d>1)&(ba>.97)&(a>.97)&(d<raio+4); num=cv2.GaussianBlur((k*val).astype(np.float32),(0,0),2.2); den=cv2.GaussianBlur(val.astype(np.float32),(0,0),2.2); k=num/np.maximum(den,1e-3)*(den>.02)
        near=nd.distance_transform_edt(~((d>1)&(d<4)&(ba>.97)),return_distances=False,return_indices=True); dentro=cv2.GaussianBlur(k[near[0],near[1]],(0,0),5)*macia(ba>.97,1.5)
        k=np.where(d<2,dentro,k)*np.clip(1-(d-raio*.35)/(raio*.65),0,1)*(nd.distance_transform_edt(al>.5)<max(26,raio))
        if nome=='caido': return cor.astype(np.float32),np.clip(k,0,.92).astype(np.float32)
        return np.broadcast_to(np.float32([26,4,30]),rgb.shape).copy(),np.clip(k,0,teto).astype(np.float32)
    ros=['branco','irisE','irisD','rosto','sorriso']; fdo=['orelhaE','orelhaD','forroE','forroD','capaE','capaD','corpo','cajado']
    C['sCaido']=sombra('caido',fdo,64); pc=C['capaD'][0]; f=np.clip(cv2.GaussianBlur(C['sCaido'][1],(0,0),4)/.3,0,1)*np.clip((pc[...,1]/np.maximum(pc[...,0],1)-.34)/.14,0,1); pc[...,1]*=1-.10*f; pc[...,2]*=1-.55*f   # o brilho claro do ouro, debaixo da sombra, ficava cinza
    C['sGola']=sombra('gola',fdo+['sCaido','caido'],26); k=sombra('rosto',fdo+['caido','sGola','gola'],24)[1]*(1-np.clip(macia(cresce(tro>.02,28),6),0,1)); C['gola']=(C['gola'][0]*(1-k[...,None])+np.float32([26,4,30])*k[...,None],C['gola'][1])   # o fio de sombra do queixo é da gola
    C['sTromba']=sombra('tromba',fdo+['caido','sGola','gola']+ros,30)
    k=C['sTromba'][1]; k=np.minimum(k,cv2.GaussianBlur(k,(0,0),7)*1.3); q=np.clip((yy-585)/35,0,1)[...,None]; C['sTromba']=(C['sTromba'][0]*(1-q)+np.float32([48,8,4])*q,k*np.clip((yy-440)/40,0,1))   # lisa: ela anda com a tromba, e qualquer detalhe do lugar de origem viraria mancha
    d=nd.distance_transform_edt(C['rosto'][1]<.5); C['sRosto']=(C['sTromba'][0],(.55*np.clip(1-d/30,0,1)**1.4*np.clip((yy-545)/30,0,1)).astype(np.float32))   # sombra do queixo na gola: só aparece quando a cabeça desce
    # pálpebra: a de cima leva os cílios; a de baixo só aparece com o olho fechado
    X=np.float32([521,545,570,595,613]); base_c=lambda x,x0,x1,yb,f: yb+f*(1-np.clip((x-(x0+x1)/2)/((x1-x0)/2),-1,1)**2)
    lin=np.where(xx<646,base_c(xx,521,613,403,19),base_c(xx,674,765,403,19)); fe,pa=C.pop('palpebra')
    C['palpebra']=(fe,pa*np.clip((lin+2.5-yy)/2.5,0,1)); C['palpebraBaixo']=(fe,pa*np.clip((yy-lin+3)/2.5,0,1))
    C['_']=dict(cab=cab,tro=tro,coroa=coroa,gola=gola,cheia=cheia,base=base,olhos=olhos,liso=liso)
    return P,C

ORDEM=('orelhaE','orelhaD','forroE','forroD','capaE','capaD','corpo','cajado','sCaido','caido','sGola','gola','branco','irisE','irisD','rosto','sorriso','sobrancelhaE','sobrancelhaD','sTromba','tromba','coroa')
if __name__=='__main__':
    import pickle; P,C=tudo(); aux=C.pop('_'); pickle.dump((C,aux),open(S/'camadas.pkl','wb'))
    im=np.broadcast_to(FUNDO,(N,N,3)).astype(np.float32).copy(); a=np.ones((N,N),np.float32)
    m=P['master']; ref,_=sobre((im,a),[(m['corpo'],m['corpo_a']),(np.zeros((N,N,3),np.float32),m['sombra']),(m['cajado'],m['cajado_a']),(m['dedos'],m['dedos_a'])]); c,_=sobre((im,a),[C[k] for k in ORDEM])
    d=np.abs(cv2.GaussianBlur(c,(0,0),1.)-cv2.GaussianBlur(ref,(0,0),1.)).max(-1); al=m['corpo_a']; print('diferença média no King',d[al>.5].mean(),'acima de 24:',(d>24).mean()*100,'%')
    v=np.concatenate([c,np.dstack([np.clip(d*5,0,255)]*3)],1); Image.fromarray(v.clip(0,255).astype(np.uint8)).crop((140,140,2400,960)).resize((1130,410),Image.LANCZOS).save(S/'v-parado.png')
    cam=lambda ks: sobre((im,a),[C[k] for k in ks])[0]
    ros=['branco','irisE','irisD']; f=['orelhaE','orelhaD','forroE','forroD','capaE','capaD','corpo','cajado']; g=['sGola','gola']; t=['sobrancelhaE','sobrancelhaD','sTromba','tromba','coroa']
    casos=[f+['aberto']+g+ros+['rosto','aberta']+t, f+g+ros+['rosto','aberta']+t+['erguido'], f+['sCaido','caido']+g+ros+['palpebraBaixo','palpebra','rosto','triste']+t, f+['sCaido','caido']+g+ros+['rosto','susto']+t]
    v=np.concatenate([cam(k)[170:900,300:1110] for k in casos],1); Image.fromarray(v.clip(0,255).astype(np.uint8)).resize((1944,438),Image.LANCZOS).save(S/'v-casos.png')
    z=np.concatenate([x[320:450,500:800] for x in (c,ref)],1); Image.fromarray(z.clip(0,255).astype(np.uint8)).resize((1500,325),Image.LANCZOS).save(S/'v-perto.png')
